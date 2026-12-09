"""Scientific invariants: equal compute, shared-parent contrast and unchanged text."""
import copy
import io
import json
from pathlib import Path
import tempfile
import tarfile
import subprocess
import shutil
import unittest
from unittest.mock import patch

from scripts import budget95_study as study
from scripts.budget95_sft import occurrence_order
from scripts.experiments import ROOT, load_recipe, inventory, tree_hash, commands
from scripts.sft_coverage_study import indexed_input
from scripts.sft_followup_study import CONTROL, PARENT, STEP_FLOPS


class Budget95Tests(unittest.TestCase):
    def setUp(self):
        self.spec = study.shared.SPEC

    def tearDown(self):
        study.shared.SPEC = self.spec

    def test_all_five_equal_cost_and_code_cap(self):
        s = study.specification()
        candidates = {k:d for k,d in s['designs'].items() if k!='shared-parent'}
        self.assertEqual(len(candidates),5)
        for k,d in candidates.items():
            a = study.allocation(k,818176)
            self.assertEqual(d['pretraining_steps']+d['sft_steps'],7024)
            self.assertLessEqual(a['cumulative_flops'],2.85e18)
            self.assertGreater(a['cumulative_flops'],2.849e18)
            self.assertEqual(sum(a['source_weights'].values()),d['pretraining_steps']*512)
            self.assertEqual(a['source_weights']['codeparrot'],818176)
            self.assertGreater(a['source_weights']['finemath'],a['source_weights']['fineweb'])
            plan = study.read(ROOT/d['plan'])
            self.assertEqual([v['steps'] for v in plan['train']],[d['pretraining_steps'],d['sft_steps']])
        self.assertEqual(study.allocation('repeat-native',818176),study.allocation('unique-first',818176))
        self.assertLess(abs(study.allocation('math85',818176)['source_budget_percent']['fineweb']-14),.0001)

    def test_occurrence_layers_preserve_multiset_and_stability(self):
        # Different positions can be duplicate views of the same physical source row.
        original = [4,2,6,1,0,5,3,7]
        keys = ['a','b','a','b','c','a','d','c']
        ordered, counts = occurrence_order(original,lambda p:keys[p])
        self.assertEqual(ordered,[4,2,6,1,0,3,7,5])
        self.assertCountEqual(ordered,original)
        self.assertEqual(original,[4,2,6,1,0,5,3,7])
        self.assertEqual(counts,dict(a=3,b=2,c=2,d=1))
        self.assertEqual(len({keys[p] for p in ordered[:4]}),4)

    def test_checkpointed_smoke_has_a_likelihood_value_before_saving(self):
        args = dict(a[2:].split('=',1) for a in study.order_smoke_args('regression-smoke'))
        self.assertGreater(int(args['eval-every']),0)
        self.assertGreater(int(args['save-every']),0)
        self.assertLessEqual(int(args['eval-every']),int(args['save-every']))
        self.assertGreaterEqual(int(args['eval-tokens']),
                                int(args['device-batch-size'])*int(args['max-seq-len']))
        self.assertEqual(args['val-every'],'-1')  # no official-suite scoring in tiny smoke

    def test_real_indexed_file_handoff_rejects_renames(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/'fixture';root.mkdir()
            file = root/'metrics/allocation.json';file.parent.mkdir();file.write_text('{}')
            (root/'artifacts.json').write_text(json.dumps(inventory(root)))
            with self.assertRaisesRegex(ValueError,'preserve basename'):
                indexed_input(root,'metrics/allocation.json','audit/prior_code_capacity.json')
            i = indexed_input(root,'metrics/allocation.json','audit/prior_code/allocation.json')
            self.assertEqual(i['sha256'],tree_hash(file))

    def test_full_generated_recipe_matrix_with_real_index_and_hashes(self):
        # Explicit test-only bytes: no scientific artifacts, model loads or training.
        spec = study.specification()
        with tempfile.TemporaryDirectory() as tmp:
            prep,parent = Path(tmp)/'prep-fixture',Path(tmp)/'parent-fixture'
            def fixture(root,relative,value):
                p = root/relative;p.parent.mkdir(parents=True,exist_ok=True)
                p.write_text(json.dumps(value))
            fixture(prep,'metrics/allocation.json',dict(designs={k:study.allocation(k,818176) for k in spec['designs']}))
            fixture(prep,'metrics/proof_reuse.json',dict(test_fixture=True))
            for kind,d in spec['designs'].items():
                fixture(prep,'metrics/packing-'+kind+'.json',dict(mixture=','.join(f'{n}:{v*d["copies"]}' for n,v in study.LIMITS.items())))
            for source in ('fineweb','finemath','codeparrot'):
                fixture(prep,'base/data/'+source+'/manifest.json',dict(test_fixture=True))
            for suffix,end in [('model','.pt'),('meta','.json'),('optim','_rank0.pt')]:
                fixture(parent,f'base/base_checkpoints/{spec["shared_parent_id"]}/{suffix}_005545'+end,dict(test_fixture=True))
            for root in (prep,parent):
                (root/'artifacts.json').write_text(json.dumps(inventory(root)))
            for kind in spec['designs']:
                with patch.object(study,'proof_archive',return_value=prep),patch.object(study,'sealed_producer',return_value=parent):
                    recipe = study.build_recipe(kind)
                path = Path(tmp)/(kind+'.json');path.write_text(json.dumps(recipe))
                loaded = load_recipe(path)
                expanded = commands(loaded,'fixture-'+kind,Path(tmp)/kind,1)
                self.assertEqual(len(expanded),len(recipe['stages']))
                for item in recipe['inputs']:
                    if Path(item['source']).is_relative_to(Path(tmp)):
                        self.assertEqual(item['sha256'],tree_hash(item['source']))
                        if Path(item['source']).is_file():
                            self.assertEqual(Path(item['source']).name,Path(item['destination']).name)

    def test_current_gate_recipes_have_valid_import_layouts(self):
        s = study.specification()
        for name in ('smoke_recipe','pt_prep_recipe'):
            self.assertTrue(load_recipe(ROOT/s[name])['stages'])

    def test_unique_first_denominator_uses_only_real_active_catalog_sources(self):
        profiles = study.read(ROOT/'experiments/records/20261203-vagrawal-coverage-01-prep-a01/metrics/catalog_capacity.json')['sources']
        self.assertGreater(len(profiles),len(study.LIMITS))
        expected = sum(profiles[s]['counts']['documents'] for s in study.LIMITS)
        self.assertEqual(expected,1417378)
        report = dict(coverage={s:dict(unique_rows=profiles[s]['counts']['documents'],
            max_presentations=2,first_repeat=None) for s in study.LIMITS})
        limits = {s:2*n for s,n in study.LIMITS.items()}
        self.assertEqual(study.validate_coverage(report,profiles,limits,True,
            dict(unique_rows=expected-99,step=1000)),expected)
        with self.assertRaisesRegex(ValueError,'Global unique-first order violated'):
            study.validate_coverage(report,profiles,limits,True,dict(unique_rows=expected-101,step=1000))
        report['coverage']['magicoder_full']['max_presentations']=3
        with self.assertRaisesRegex(ValueError,'Row-copy limit exceeded'):
            study.validate_coverage(report,profiles,limits,True,None)

    def test_recovery_with_actual_passed_records_and_original_source(self):
        spec=study.specification(); record=ROOT/'experiments/records'/spec['recovery_producer']
        source=subprocess.check_output(['git','show','395c11f:scripts/budget95_study.py'],cwd=ROOT)
        for invalidate in (False,True):
            with tempfile.TemporaryDirectory() as tmp:
                run=Path(tmp)/'fixture';recovered=run/'base/audit/recovered';recovered.mkdir(parents=True)
                for rel in ('metrics/allocation.json','metrics/packing-pt-heavy.json','metrics/packing-balanced.json','metrics/packing-repeat-native.json','run.json','source_hashes.json'):
                    shutil.copy2(record/rel,recovered/Path(rel).name)
                with tarfile.open(recovered/'source.tar','w') as archive:
                    info=tarfile.TarInfo('scripts/budget95_study.py');info.size=len(source)
                    archive.addfile(info,io.BytesIO(source))
                (run/'recipe.json').write_text(json.dumps(study.read(ROOT/spec['pt_prep_recipe'])))
                profile=run/'base/audit/catalog_capacity.json';profile.parent.mkdir(exist_ok=True)
                shutil.copy2(ROOT/'experiments/records/20261203-vagrawal-coverage-01-prep-a01/metrics/catalog_capacity.json',profile)
                if invalidate:
                    original=study.read(recovered/'run.json')
                    next(s for s in original['stages'] if s['name']=='packing-balanced')['exit_code']=1
                    (recovered/'run.json').write_text(json.dumps(original))
                # Unit test skips GPU smoke/data-directory checks; all source AST,
                # real record hashes, stage outcomes, recipe and quota checks run.
                with patch.object(study.shared,'fresh_smoke'),patch.object(study.shared,'identities'):
                    if invalidate:
                        with self.assertRaisesRegex(ValueError,'did not pass'):study.recover_proofs(run)
                        self.assertFalse((run/'metrics/allocation.json').exists())
                    else:
                        study.recover_proofs(run)
                        for name in ('allocation.json','packing-pt-heavy.json','packing-balanced.json','packing-repeat-native.json'):
                            self.assertEqual((run/'metrics'/name).read_bytes(),(record/'metrics'/name).read_bytes())
                        self.assertEqual(study.read(run/'metrics/proof_reuse.json')['producer'],spec['recovery_producer'])

    def test_only_declared_native_flags_change_and_shared_parent_imports(self):
        spec = study.specification()
        control = load_recipe(ROOT/'experiments/records'/CONTROL/'recipe.json')
        parent = load_recipe(ROOT/'experiments/records'/PARENT/'recipe.json')
        get = lambda r,n:next(st for st in r['stages'] if st['name']==n)
        inputs = []

        def fake_input(archive,rel,destination=None):
            inputs.append(rel)
            return dict(source='/tmp/'+rel,destination=destination or rel.removeprefix('base/'),sha256='a'*64,producer_run='prep',uri='file:///tmp')

        for kind,d in spec['designs'].items():
            def checked(archive,rel):
                if rel=='metrics/allocation.json':
                    return dict(designs={k:study.allocation(k,818176) for k in spec['designs']})
                return dict(mixture=','.join(f'{n}:{v*d["copies"]}' for n,v in study.LIMITS.items()))
            with patch.object(study,'proof_archive',return_value=Path('/tmp/prep')),patch.object(study,'sealed_producer',return_value=Path('/tmp/parent')),patch.object(study,'checked_json',side_effect=checked),patch.object(study,'indexed_input',side_effect=fake_input):
                r = study.build_recipe(kind)
            if kind=='shared-parent':
                self.assertNotIn('sft',[st['name'] for st in r['stages']])
                self.assertNotIn('evaluate',[st['name'] for st in r['stages']])
                continue
            self.assertEqual(get(r,'evaluate'),get(control,'evaluate'))
            actual = get(r,'sft')['args'][1:]
            allowed = ('--mixture=','--model-tag=','--model-step=','--num-iterations=')
            self.assertEqual([a for a in actual if not a.startswith(allowed)],
                             [a for a in get(control,'sft')['args'] if not a.startswith(allowed)])
            if kind in ('repeat-native','unique-first'):
                self.assertNotIn('pretrain',[st['name'] for st in r['stages']])
                self.assertIn('--model-tag='+spec['shared_parent_id'],actual)
                self.assertTrue(any('optim_005545_rank0.pt' in p for p in inputs))
            else:
                allowed_pt = ('--mixture=','--num-iterations=','--max-source-epochs=','--repeat-sources=')
                self.assertEqual([a for a in get(r,'pretrain')['args'] if not a.startswith(allowed_pt)],
                                 [a for a in get(parent,'pretrain')['args'] if not a.startswith(allowed_pt)])
                self.assertIn('--max-source-epochs=2',get(r,'pretrain')['args'])
                self.assertIn('--repeat-sources=',get(r,'pretrain')['args'])


if __name__=='__main__':
    unittest.main()
