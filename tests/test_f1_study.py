import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import f1_study as study
from scripts.experiments import ROOT, inventory, load_recipe


class F1StudyTests(unittest.TestCase):
    def test_capacity_fallback_preserves_total_web_code_and_does_not_repeat_calc(self):
        original=study.allocate_scaled_rows(5863,818176)
        capped=study.allocate_scaled_rows(5863,818176,original['finemath_calc']-1536)
        self.assertEqual(sum(capped.values()),5863*512)
        self.assertEqual(capped['fineweb'],original['fineweb'])
        self.assertEqual(capped['codeparrot'],original['codeparrot'])
        self.assertEqual(capped['finemath_rest'],original['finemath_rest']+1536)
        self.assertEqual(capped['finemath_calc'],original['finemath_calc']-1536)
        with self.assertRaises(ValueError):study.allocate_scaled_rows(5863,818176,0)

    def test_sft_changes_only_parent_and_duration(self):
        original=json.loads((ROOT/'configs/sft/control_coverage768_v1.json').read_text())
        candidate=study.sft_stage('saved-f1',5176)
        a=dict(v[2:].split('=',1) for v in original['args'])
        b=dict(v[2:].split('=',1) for v in candidate['args'])
        self.assertEqual({k for k in a if a[k]!=b[k]},{'model-tag','model-step','num-iterations'})
        self.assertEqual(b['load-optimizer'],'1')
        self.assertEqual(b['num-iterations'],'1109')
        self.assertEqual(b['mixture'],study.MIXTURE)

    def test_all_plans_are_cumulative_and_rl_is_math_only(self):
        s=study.spec()
        for kind,path in s['plans'].items():
            p=json.loads((ROOT/path).read_text())
            expected=study.plan(5863 if kind.startswith('scaled') else 5176,kind.endswith('-rl'))
            if kind=='rebuild-pt':expected['train']=expected['train'][:1]
            self.assertEqual(p,expected)
            if kind!='rebuild-pt':self.assertEqual(p['train'][1]['steps'],1109)
            if kind.endswith('-rl'):
                self.assertEqual(p['train'][-1],dict(model='policy',stage='rl',math_tokens=20000000,code_tokens=0))
        self.assertLess((5863+1109)*study.STEP_FLOPS+2.1012874228195056e16,2.85e18)

    def test_wrong_ancestry_and_wrong_geometry_are_rejected(self):
        reference=json.loads((ROOT/'experiments/records'/study.CONTROL/'base/chatsft_checkpoints'/study.CONTROL/'meta_000768.json').read_text())
        meta=dict(model_config=reference['model_config'],compute_ledger=dict(train_flops=5176*study.STEP_FLOPS,
            stages=[dict(uid=study.spec()['f1_base_uid'],model_tag=study.spec()['f1_parent'],init_from=None,step=5176)]))
        study.validate_f1_parent(meta)
        for mutation in ('ancestor','geometry','cost'):
            bad=copy.deepcopy(meta)
            if mutation=='ancestor':bad['compute_ledger']['stages'][0]['init_from']='foreign'
            elif mutation=='geometry':bad['model_config']['n_layer']=14
            else:bad['compute_ledger']['train_flops']+=study.STEP_FLOPS
            with self.assertRaises(ValueError):study.validate_f1_parent(bad)

    def test_smoke_and_preparation_recipes_validate(self):
        for kind in ('smoke','prep'):
            load_recipe(ROOT/f'configs/experiments/20261212-vagrawal-f1-01-{kind}.json')

    def test_generated_recipe_matrix_uses_correct_parents_and_single_policy_stage(self):
        s=study.spec()
        with tempfile.TemporaryDirectory() as tmp:
            prep=Path(tmp)/s['prep_id'];parent=Path(tmp)/s['f1_parent']
            roots={s['prep_id']:prep,s['f1_parent']:parent}
            def fixture(root,relative,value):
                p=root/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value))
            for rel in ('base/data/sft/manifest.json','base/tokenizer/tokenizer.pkl',
                        'metrics/coverage_allocation.json','metrics/packing_admission.json'):
                fixture(prep,rel,dict(test_fixture=True))
            fixture(prep,'metrics/allocation.json',dict(weights=study.allocate_scaled_rows(5863,818176)))
            for source in ('fineweb','finemath_rest','finemath_calc','codeparrot'):
                fixture(prep,'base/data/'+source+'/manifest.json',dict(test_fixture=True))
            for suffix in ('model_005176.pt','meta_005176.json','optim_005176_rank0.pt'):
                fixture(parent,'base/base_checkpoints/'+s['f1_parent']+'/'+suffix,{})
            for kind in ('transfer-sft','scaled'):
                root=Path(tmp)/s['ids'][kind];roots[root.name]=root
                for suffix in ('model_001109.pt','meta_001109.json'):
                    fixture(root,'base/chatsft_checkpoints/'+root.name+'/'+suffix,{})
            problems=Path(tmp)/s['rl_problem_producer'];roots[problems.name]=problems
            fixture(problems,'base/data/rl/gsm8k/manifest.json',{})
            for root in roots.values():fixture(root,'artifacts.json',inventory(root))
            with patch.object(study,'producer',side_effect=lambda name:roots[name]):
                for kind in s['ids']:
                    recipe=study.build_recipe(kind)
                    path=Path(tmp)/(kind+'.json');path.write_text(json.dumps(recipe));load_recipe(path)
                    native=[st for st in recipe['stages'] if st['module'] in ('scripts.base_train','scripts.chat_sft','scripts.chat_rl')]
                    self.assertEqual(len(native),2 if kind=='scaled' else 1)
                    if kind.endswith('-rl'):
                        self.assertEqual(native[0]['module'],'scripts.chat_rl')
                        self.assertIn('--model-step=1109',native[0]['args'])
                        self.assertIn('--math-tokens=20000000',native[0]['args'])
                        self.assertIn('--code-tokens=0',native[0]['args'])
                    elif kind=='transfer-sft':
                        self.assertIn('--model-tag='+s['f1_parent'],native[0]['args'])
                        self.assertIn('--load-optimizer=1',native[0]['args'])
                    elif kind=='rebuild-pt':
                        self.assertIn('--repeat-sources=codeparrot,finemath_calc',native[0]['args'])
                    elif kind=='scaled':
                        self.assertIn('--repeat-sources=',native[0]['args'])
                        self.assertIn('--max-source-epochs=2',native[0]['args'])


if __name__=='__main__':unittest.main()
