import copy
from pathlib import Path
import unittest
from scripts.codecap_study import quotas,code_capacity,HEADROOM_ROWS,ROW_FLOPS,specification
from scripts.experiments import ROOT,load_recipe,commands

class FakeTokenizer:
    def __init__(self):self.encoded=0
    def get_bos_token_id(self):return 0
    def encode(self,texts,**kwargs):
        if any(t=='third' for t in texts):raise AssertionError('Third epoch was encoded')
        self.encoded+=len(texts)
        return [range(1025) for _ in texts]

class CodeCapTests(unittest.TestCase):
    def setUp(self):
        from scripts.codecap_study import shared
        self.previous_spec=shared.SPEC

    def tearDown(self):
        from scripts.codecap_study import shared
        shared.SPEC=self.previous_spec

    def test_fixed_quotas_only_math_increases(self):
        d=quotas(800000);a,b=d['budget70'],d['budget75']
        self.assertEqual(a['source_weights']['codeparrot'],b['source_weights']['codeparrot'])
        self.assertEqual(a['source_weights']['fineweb'],b['source_weights']['fineweb'])
        self.assertEqual(b['source_weights']['finemath']-a['source_weights']['finemath'],369*512)
        self.assertLess(abs(a['source_budget_percent']['fineweb']-14),.0001)
        for item in d.values():
            self.assertEqual(sum(item['source_weights'].values()),item['pretraining_steps']*512)
            self.assertLess(item['cumulative_flops'],3e18)
        with self.assertRaises(ValueError):quotas(10_000_000)

    def test_no_third_pass_encoding_and_prefetch_reserve(self):
        tok=FakeTokenizer()
        def batches():
            for epoch in [1,2]:
                for _ in range(32):yield ['doc']*128,dict(epoch=epoch)
            yield ['third']*128,dict(epoch=3)
        d=code_capacity(batches(),tok,4096)
        self.assertEqual(tok.encoded,8192)
        self.assertEqual(d['maximum_allowed_code_epochs'],2)
        self.assertGreaterEqual(d['reserved_headroom_rows'],HEADROOM_ROWS)
        self.assertEqual(d['fixed_code_quota_rows']%512,0)
        self.assertLess(d['fixed_code_quota_rows'],d['completed_rows_before_third_refill'])
        with self.assertRaises(ValueError):code_capacity(batches(),FakeTokenizer(),4000)

    def test_only_declared_training_flags_change(self):
        from unittest.mock import patch
        from scripts import codecap_study as study
        from scripts.sft_followup_study import CONTROL,PARENT
        allocation=dict(designs=quotas(800000))
        def fake_input(archive,relative,destination=None):
            return dict(source='/tmp/archive/'+relative,destination=destination or relative.removeprefix('base/'),sha256='a'*64,producer_run='prep',uri='file:///tmp/archive')
        original=load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json')
        parent=load_recipe(ROOT/'experiments/records'/PARENT/'recipe.json')
        get=lambda recipe,name:next(s for s in recipe['stages'] if s['name']==name)
        for kind,steps in [('budget70',5176),('budget75',5545)]:
            with patch.object(study.shared,'prepared',return_value=Path('/tmp/archive')),patch.object(study,'checked_json',return_value=allocation),patch.object(study,'indexed_input',side_effect=fake_input):
                r=study.build_recipe(kind)
            expected=copy.deepcopy(get(original,'sft'))
            expected['args']=['--model-tag={run_id}' if a.startswith('--model-tag=') else '--model-step='+str(steps) if a.startswith('--model-step=') else a for a in expected['args']]
            self.assertEqual(get(r,'sft'),expected)
            self.assertEqual(get(r,'evaluate'),get(original,'evaluate'))
            allowed=('--mixture=','--num-iterations=','--max-source-epochs=','--repeat-sources=')
            self.assertEqual([a for a in get(r,'pretrain')['args'] if not a.startswith(allowed)],
                             [a for a in get(parent,'pretrain')['args'] if not a.startswith(allowed)])
            self.assertIn('--max-source-epochs=2',get(r,'pretrain')['args'])
            self.assertIn('--repeat-sources=',get(r,'pretrain')['args'])

    def test_frozen_recipes_expand_and_plans_match(self):
        s=specification()
        for path in [s['smoke_recipe'],s['pt_prep_recipe']]:
            r=load_recipe(ROOT/path);self.assertEqual(len(r['stages']),len(commands(r,'test',Path('/tmp/cap-test'),1)))
        r=load_recipe(ROOT/s['smoke_recipe'])
        self.assertIn('--max-source-epochs=2',r['stages'][-1]['args'])
        self.assertEqual(set(s['designs']),{'budget70','budget75'})

if __name__=='__main__':unittest.main()
