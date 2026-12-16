import copy
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from tests.submission_checks import assert_submission_and_historical_boundary

from scripts.experiments import ROOT, load_recipe
from scripts.sft_scale_study import pipeline_row_identity, CoverageCounter
from scripts.sft_coverage_study import LIMITS
from scripts.sft_followup_study import (SPEC, CONTROL, TRANSFER_SPEC, resolve_epochs,
    validate_packing, build_recipe, assert_native_sources, transfer_recipe,
    validate_transfer_recipe, validate_transfer_proof)


class FollowupTests(unittest.TestCase):
    def test_transfer_changes_parent_only_in_native_sft_and_keeps_evaluation(self):
        control = load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json')
        transfer = transfer_recipe()
        before = next(s for s in control['stages'] if s['name']=='sft')
        after = next(s for s in transfer['stages'] if s['name']=='sft')
        self.assertEqual(before['module'],after['module'])
        self.assertEqual(before['distributed'],after['distributed'])
        diff = [(a,b) for a,b in zip(before['args'],after['args']) if a!=b]
        self.assertEqual(diff, [('--model-tag=20261201-vagrawal-webmathcode-01-data-a02',
                                '--model-tag=20261202-vagrawal-codefocus-01-data-a01')])
        self.assertEqual(len(before['args']),len(after['args']))
        self.assertEqual(next(s for s in control['stages'] if s['name']=='evaluate'),
                         next(s for s in transfer['stages'] if s['name']=='evaluate'))
        pools = lambda r:[i for i in r['inputs'] if not i['destination'].startswith('base_checkpoints/')]
        self.assertEqual(pools(control),pools(transfer))

    def test_transfer_rejects_undeclared_lr_horizon_or_data_changes(self):
        for prefix,value in [('--matrix-lr=','0.01'),('--num-iterations=','1109'),
                             ('--mixture=','magicoder_full:2')]:
            recipe = transfer_recipe()
            stage = next(s for s in recipe['stages'] if s['name']=='sft')
            stage['args'] = [prefix+value if a.startswith(prefix) else a for a in stage['args']]
            with self.assertRaises(ValueError):validate_transfer_recipe(recipe)
        recipe = transfer_recipe();recipe['inputs'][0]['sha256']='0'*64
        with self.assertRaises(ValueError):validate_transfer_recipe(recipe)

    def test_transfer_parents_are_pretraining_shards_not_old_sft(self):
        recipe = transfer_recipe(); parent = json.loads(TRANSFER_SPEC.read_text())['parent']
        inputs = [i for i in recipe['inputs'] if i['destination'].startswith('base_checkpoints/')]
        self.assertEqual(len(inputs),3)
        for item in inputs:
            self.assertEqual(item['producer_run'],parent)
            self.assertIn('/base_checkpoints/'+parent+'/',item['source'])
        names = [s['name'] for s in recipe['stages']]
        self.assertLess(names.index('fresh-smoke'),names.index('input-admission'))
        self.assertLess(names.index('input-admission'),names.index('sft'))
        self.assertLess(names.index('input-admission'),names.index('packing-proof'))
        self.assertLess(names.index('packing-proof'),names.index('sft'))
        self.assertLess(names.index('flops'),names.index('sft'))
        self.assertNotIn('scripts.base_train',[s['module'] for s in recipe['stages']])

    def test_transfer_plan_and_recorded_geometry_budget_match(self):
        spec=json.loads(TRANSFER_SPEC.read_text());plan=json.loads((ROOT/spec['plan']).read_text())
        reference=json.loads((ROOT/'configs/plans/20261201-sftscale-768.json').read_text())
        self.assertEqual({k:v for k,v in plan.items() if k!='note'},
                         {k:v for k,v in reference.items() if k!='note'})
        parent=spec['parent']
        meta=json.loads((ROOT/'experiments/records'/parent/'base/base_checkpoints'/parent/'meta_005176.json').read_text())
        self.assertEqual(meta['compute_ledger']['train_flops'],spec['inherited_pretraining_flops'])
        self.assertEqual(spec['cumulative_flops'],(5176+768)*405721225101312)
        self.assertLess(spec['cumulative_flops'],3e18)
        self.assertEqual(load_recipe(ROOT/spec['recipe']),transfer_recipe())

    def test_transfer_rejects_stale_observer_and_changed_exposure(self):
        from scripts.experiments import digest
        r=ROOT/'experiments/records/20261203-vagrawal-coverage-01-prep-a01'
        reference=json.loads((r/'metrics/coverage_allocation.json').read_text())
        profiles=json.loads((r/'metrics/catalog_capacity.json').read_text())['sources']
        proof=copy.deepcopy(reference)
        proof['observer_source_sha256']=digest(ROOT/'scripts/sft_scale_study.py')
        proof['training_source_sha256']=digest(ROOT/'scripts/chat_sft.py')
        validate_transfer_proof(proof,reference,profiles)
        stale_trainer=copy.deepcopy(proof);stale_trainer['training_source_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'trainer/tokenizer'):validate_transfer_proof(stale_trainer,reference,profiles)
        stale=copy.deepcopy(proof);stale['observer_source_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'observer'):validate_transfer_proof(stale,reference,profiles)
        changed=copy.deepcopy(proof)
        changed['packing']['768']['coverage']['magicoder_full']['unique_rows']-=1
        with self.assertRaisesRegex(ValueError,'different packed exposure'):
            validate_transfer_proof(changed,reference,profiles)

    def test_fractional_views_preserve_physical_identity(self):
        base=SimpleNamespace(start=0,step=1,filepath='/tmp/data/sft/magicoder_full/train.jsonl')
        prefix=SimpleNamespace(start=0,step=1,task=base)
        nested=SimpleNamespace(start=4,step=2,task=prefix)
        self.assertEqual(pipeline_row_identity(base,7),('magicoder_full',7))
        self.assertEqual(pipeline_row_identity(prefix,7),pipeline_row_identity(base,7))
        self.assertEqual(pipeline_row_identity(nested,3),('magicoder_full',10))
        counter=CoverageCounter({'magicoder_full':1})
        counter.observe(*pipeline_row_identity(base,7),1)
        with self.assertRaises(ValueError):counter.observe(*pipeline_row_identity(prefix,7),2)

    def test_fractional_epochs_do_not_sneak_repetition_into_large_sources(self):
        lengths={s:[100,200,300,400]*25 for s in LIMITS}
        shares={s:1/6 for s in LIMITS}
        mixture,nominal=resolve_epochs(lengths,shares,6*7000)
        for part in mixture.split(','):
            source,value=part.split(':');weight=float(value)
            self.assertLessEqual(weight,1)
            n=int((weight-int(weight))*len(lengths[source]))
            self.assertEqual(sum(lengths[source][:n]),nominal[source])
            self.assertGreaterEqual(nominal[source],7000)
        with self.assertRaises(ValueError):resolve_epochs(lengths,shares,6*30000)

    def test_invalid_shares_and_empty_lengths_fail_closed(self):
        lengths={s:[100,200] for s in LIMITS};shares={s:1/6 for s in LIMITS}
        bad=dict(shares);bad['magicoder_full']=0
        with self.assertRaises(ValueError):resolve_epochs(lengths,bad,100)
        empty=dict(lengths);empty['magicoder_full']=[]
        with self.assertRaises(ValueError):resolve_epochs(empty,shares,100)

    def test_submission_identity_and_historical_admission_boundary(self):
        assert_submission_and_historical_boundary(self)

    def test_exact_three_designs_and_nominal_budget_commands_agree(self):
        spec=json.loads(SPEC.read_text())
        self.assertEqual(set(spec['designs']),{'long1109','metacode768','tiny768'})
        control=load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json')
        original=next(s for s in control['stages'] if s['name']=='sft')
        for kind,design in spec['designs'].items():
            proof=dict(mixture='gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1')
            archive=ROOT/'experiments/records/20261203-vagrawal-coverage90-01-sft-a01' if kind=='long1109' else ROOT/'experiments/records/20261203-vagrawal-coverage-01-prep-a01'
            # The pure constructor only needs a sealed-index entry for its proof input.
            if kind!='long1109':
                from unittest.mock import patch
                with patch('scripts.sft_followup_study.indexed_input',return_value=control['inputs'][3]):
                    recipe=build_recipe(kind,proof,archive)
            else:recipe=build_recipe(kind,proof,archive)
            stage=next(s for s in recipe['stages'] if s['name']=='sft')
            self.assertEqual(stage['module'],'scripts.chat_sft')
            ignored={'num-iterations','mixture'}
            clean=lambda args:[a for a in args if a[2:].split('=',1)[0] not in ignored]
            self.assertEqual(clean(stage['args']),clean(original['args']))
            self.assertIn('--num-iterations='+str(design['steps']),stage['args'])
            self.assertEqual(next(s for s in recipe['stages'] if s['name']=='evaluate'),next(s for s in control['stages'] if s['name']=='evaluate'))
            self.assertFalse(any(s['module']=='scripts.base_train' for s in recipe['stages']))
            self.assertEqual([i for i in recipe['inputs'] if 'base_checkpoints' in i['destination']], [i for i in control['inputs'] if 'base_checkpoints' in i['destination']])
            self.assertFalse(any('chatsft_checkpoints' in i['source'] for i in recipe['inputs']))
            plan=json.loads((ROOT/design['plan']).read_text())
            self.assertEqual([(s['steps'],s['batch_size']) for s in plan['train']],[(5176,512),(design['steps'],512)])

    def test_actual_packing_gate_checks_horizon_and_share_drift(self):
        shares={s:1/6 for s in LIMITS};profiles={s:dict(counts=dict(documents=10)) for s in LIMITS}
        report=dict(totals=dict(compute_positions=768*512*1024),occupied_position_shares=dict(shares),coverage={s:dict(unique_rows=5,max_presentations=1,repeated_presentations=0) for s in LIMITS})
        validate_packing(report,shares,768,profiles)
        self.assertTrue(all(c['pool_coverage_fraction']==.5 for c in report['coverage'].values()))
        bad=copy.deepcopy(report);bad['occupied_position_shares']['magicoder_full']+=.02
        with self.assertRaises(ValueError):validate_packing(bad,shares,768,profiles)
        bad=copy.deepcopy(report);bad['coverage']['magicoder_full']['repeated_presentations']=1
        with self.assertRaises(ValueError):validate_packing(bad,shares,768,profiles)


if __name__=='__main__':unittest.main()
