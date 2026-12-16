import copy
import json
from pathlib import Path
import unittest
from tests.submission_checks import assert_submission_and_historical_boundary

from scripts.experiments import ROOT, load_recipe
from scripts.rl_study import SPEC, plan_for, validate_final, validate_training_args
from scripts.sft_followup_study import assert_native_sources


class RLStudyTests(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads(SPEC.read_text())

    def test_four_arms_have_equal_total_budgets_within_dose(self):
        self.assertEqual(set(self.spec['arms']), {'math10', 'hybrid10', 'math50', 'hybrid50'})
        for design, arm in self.spec['arms'].items():
            self.assertEqual(sum(arm.values()), 10000000 if design.endswith('10') else 50000000)
            plan = plan_for(self.spec, design)
            self.assertEqual(plan['train'][:2], self.spec['parent_plan']['train'])
            self.assertEqual(plan['train'][-1]['math_tokens'], arm['math_tokens'])

    def test_all_recipes_fix_parent_native_arguments_and_gates(self):
        for design in self.spec['arms']:
            recipe = load_recipe(ROOT / f'configs/experiments/20261205-vagrawal-rl-{design}-01.json')
            native = [s for s in recipe['stages'] if s['module'] == 'scripts.chat_rl']
            self.assertEqual(len(native), 1)
            validate_training_args(native[0]['args'], self.spec, design)
            self.assertEqual(recipe['stages'][0]['name'], 'smoke-gate')
            self.assertEqual(recipe['stages'][-1]['name'], 'official-evaluation')
            bad = native[0]['args'] + ['--temperature=0.5']
            with self.assertRaises(ValueError):
                validate_training_args(bad, self.spec, design)
            for item in recipe['inputs']:
                if item['source'].endswith(('.pt', '.json')):
                    self.assertEqual(Path(item['source']).name, Path(item['destination']).name)

    def test_final_requires_both_budgets_exact_ancestry_and_nominal_compute(self):
        parent = dict(model_config={'n_layer': 12}, compute_ledger=dict(stages=[{'uid': 'parent'}], train_flops=100))
        arm = dict(math_tokens=100, code_tokens=50)
        final = dict(model_config=parent['model_config'], compute_ledger=dict(stages=[{'uid': 'parent'},
                     dict(stage='rl', step=3, math_tokens=110, code_tokens=55, flops=20)], train_flops=120))
        validate_final(final, parent, arm)
        for field, value in [('math_tokens', 99), ('code_tokens', 49), ('flops', float('nan'))]:
            bad = copy.deepcopy(final); bad['compute_ledger']['stages'][-1][field] = value
            with self.assertRaises(ValueError):
                validate_final(bad, parent, arm)
        bad = copy.deepcopy(final); bad['compute_ledger']['stages'][0]['uid'] = 'other'
        with self.assertRaises(ValueError):
            validate_final(bad, parent, arm)
        bad = copy.deepcopy(final); bad['compute_ledger']['train_flops'] = 4e18
        with self.assertRaises(ValueError):
            validate_final(bad, parent, arm)

    def test_zero_code_means_no_code_and_no_cross_arm_resume(self):
        for design in ['math10', 'math50']:
            self.assertEqual(self.spec['arms'][design]['code_tokens'], 0)
        recipes = [load_recipe(ROOT / f'configs/experiments/20261205-vagrawal-rl-{d}-01.json') for d in self.spec['arms']]
        self.assertTrue(all(r['inputs'] == recipes[0]['inputs'] for r in recipes))
        self.assertEqual(self.spec['parent_step'], 768)

    def test_submission_identity_and_historical_admission_boundary(self):
        assert_submission_and_historical_boundary(self)

    def test_all_input_producers_executed_including_smoke_cache(self):
        names = [self.spec['smoke_recipe']] + [
            f'configs/experiments/20261205-vagrawal-rl-{d}-01.json' for d in self.spec['arms']]
        for name in names:
            for item in load_recipe(ROOT / name)['inputs']:
                producer = json.loads((ROOT / 'experiments/records' / item['producer_run'] / 'run.json').read_text())
                self.assertEqual(producer['status'], 'executed', item['producer_run'])

    def test_shared_smoke_has_provided_pipeline_then_native_rl(self):
        r = load_recipe(ROOT / self.spec['smoke_recipe'])
        self.assertEqual(r['stages'][-2]['module'], 'scripts.kuma_smoke')
        self.assertEqual(r['stages'][-1]['args'][0], 'smoke-rl')
        self.assertFalse(any('chatsft_checkpoints' in i['destination'] for i in r['inputs']))


if __name__ == '__main__':
    unittest.main()
