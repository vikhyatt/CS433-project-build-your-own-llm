"""Scientific invariants: equal compute, shared-parent contrast and unchanged text."""
import copy
import json
from pathlib import Path
import tempfile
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
