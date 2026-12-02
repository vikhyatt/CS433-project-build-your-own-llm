import copy
import unittest

from scripts.experiments import ROOT, load_recipe
from scripts.sft_quality_study import (CODE_PARENT, CONTROL, SPEC, STEP_FLOPS,
                                       build_recipe, fits_context, read)


class FakeTokenizer:
    def render_conversation(self, doc, max_tokens):
        n = min(doc['length'], max_tokens)
        return [0] * n, [0] + [int(doc.get('supervised', True))] * (n - 1)


class QualityTests(unittest.TestCase):
    def test_smoke_warning_leaves_training_time_at_short_walltime(self):
        script = (ROOT / 'runs/kuma/smoke.sbatch').read_text()
        self.assertIn('#SBATCH --signal=B:USR1@300', script)
        self.assertNotIn('#SBATCH --signal=B:USR1@900', script)

    def test_data_config_is_accepted_by_original_catalog_entrypoint(self):
        from scripts.prepare_data import build_config
        config = read(ROOT / read(SPEC)['data_config'])
        self.assertEqual(build_config(config, only={'__skip_all_sources__'}), {})
        self.assertEqual(set(config['sft']), {'smoltalk_complete', 'magicoder_complete'})

    def test_context_boundary_and_source_preservation(self):
        for length, keep in [(1024, True), (1025, True), (1026, False), (5000, False)]:
            doc = dict(messages=[dict(role='assistant', content='unchanged')], length=length)
            before = copy.deepcopy(doc)
            self.assertEqual(fits_context(doc, FakeTokenizer()), keep)
            self.assertEqual(doc, before)

    def test_empty_targets_and_unfinished_turn_are_rejected(self):
        self.assertFalse(fits_context(dict(messages=[dict(role='assistant')], length=10, supervised=False), FakeTokenizer()))
        self.assertFalse(fits_context(dict(messages=[dict(role='user')], length=10), FakeTokenizer()))

    def test_parent_experiment_keeps_exact_sft_arguments_except_parent(self):
        original = load_recipe(ROOT / 'experiments/records' / CONTROL / 'recipe.json')
        args = next(s['args'] for s in original['stages'] if s['name'] == 'sft')
        mix = next(a.split('=', 1)[1] for a in args if a.startswith('--mixture='))
        new = build_recipe('codeparent', {'designs': {'codeparent': {'mixture': mix}}})
        actual = next(s['args'] for s in new['stages'] if s['name'] == 'sft')
        self.assertEqual(actual, [a.replace('--model-tag=20261201-vagrawal-webmathcode-01-data-a02', '--model-tag=' + CODE_PARENT) for a in args])

    def test_quality_treatments_do_not_add_pretraining_or_change_horizon(self):
        for kind in ['chat', 'code']:
            recipe = build_recipe(kind)
            self.assertNotIn('scripts.base_train', [s['module'] for s in recipe['stages']])
            args = next(s['args'] for s in recipe['stages'] if s['name'] == 'sft')
            self.assertIn('--num-iterations=768', args)
            self.assertIn('--load-optimizer=1', args)

    def test_scaled_commands_and_budget_agree(self):
        recipe = build_recipe('scale90')
        plan = read(ROOT / 'configs/plans/20261202-scale90-v1.json')
        spec = read(SPEC)['designs']['scale90']
        pre = next(s['args'] for s in recipe['stages'] if s['name'] == 'pretrain')
        sft = next(s['args'] for s in recipe['stages'] if s['name'] == 'sft')
        self.assertIn('--num-iterations=5545', pre)
        self.assertIn('--model-step=5545', sft)
        self.assertIn('--num-iterations=1109', sft)
        self.assertEqual(plan['total_flops'], (spec['pretrain_steps'] + spec['sft_steps']) * STEP_FLOPS)
        self.assertLessEqual(plan['total_flops'], .9 * 3e18)
        self.assertEqual([s['steps'] for s in plan['train']], [5545, 1109])
        self.assertLess([s['name'] for s in recipe['stages']].index('pretraining-capacity'), [s['name'] for s in recipe['stages']].index('pretrain'))

    def test_official_evaluation_identical_across_designs(self):
        original = load_recipe(ROOT / 'experiments/records' / CONTROL / 'recipe.json')
        expected = next(s for s in original['stages'] if s['name'] == 'evaluate')
        for kind in read(SPEC)['designs']:
            self.assertEqual(next(s for s in build_recipe(kind)['stages'] if s['name'] == 'evaluate'), expected)


if __name__ == '__main__':
    unittest.main()
