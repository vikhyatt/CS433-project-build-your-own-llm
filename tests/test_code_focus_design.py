"""Scientific separation checks for the three authorized experiment templates."""
import json
from pathlib import Path
import unittest

from scripts.experiments import ROOT, load_recipe


def stage(recipe, name):
    return next(s for s in recipe['stages'] if s['name'] == name)


class CodeFocusDesignTests(unittest.TestCase):
    def test_pretraining_only_changes_mixture(self):
        reference = load_recipe(ROOT / 'experiments/records/20261201-vagrawal-webmathcode-01-data-a02/recipe.json')
        new = load_recipe(ROOT / 'configs/experiments/20261202-vagrawal-codefocus-01-template.json')
        normalize = lambda args: [a for a in args if not a.startswith('--mixture=')]
        self.assertEqual(normalize(stage(reference, 'pretrain')['args']), normalize(stage(new, 'pretrain')['args']))
        for name in ['sft', 'evaluate']:
            self.assertEqual(stage(reference, name), stage(new, name))
        self.assertFalse(any('checkpoints' in i['destination'] for i in new['inputs']))

    def test_sft_changes_only_mixture_against_matched_horizon(self):
        for steps in [384, 768]:
            new = load_recipe(ROOT / f'configs/experiments/20261202-vagrawal-python-{steps}-template.json')
            control = load_recipe(ROOT / 'experiments/records' / new['control'] / 'recipe.json')
            normalize = lambda args: [a for a in args if not a.startswith('--mixture=')]
            self.assertEqual(normalize(stage(control, 'sft')['args']), normalize(stage(new, 'sft')['args']))
            self.assertEqual(stage(control, 'evaluate'), stage(new, 'evaluate'))
            self.assertEqual(control['inputs'], new['inputs'])
            self.assertNotIn('scripts.base_train', [s['module'] for s in new['stages']])

    def test_plans_match_training_geometry_and_ancestry(self):
        for kind, steps in [('codefocus',85),('python384',384),('python768',768)]:
            plan = json.loads((ROOT / f'configs/plans/20261202-{kind}-v1.json').read_text())
            self.assertEqual([s['steps'] for s in plan['train']], [5176, steps])
            self.assertEqual([s['batch_size'] for s in plan['train']], [512,512])
            self.assertEqual(plan['models']['policy']['max_seq_len'], 1024)
            self.assertLess(sum(s['steps'] for s in plan['train']) * 405721225101312, 3e18)
        allocation = json.loads((ROOT / 'configs/allocations/20261202-codefocus-v1.json').read_text())
        self.assertEqual(allocation['source_weights'], {'fineweb':3,'finemath':2,'codeparrot':2})

    def test_target_shares_cover_all_sources_and_preserve_chat(self):
        shares = json.loads((ROOT / 'configs/sft/20261202-python-focus-v1.json').read_text())
        self.assertEqual(set(shares), {'gsm8k','mbpp','tinygsm_scale','metamathqa','magicoder','smoltalk'})
        self.assertAlmostEqual(sum(shares.values()),1)
        self.assertAlmostEqual(shares['smoltalk'],.2)
        self.assertAlmostEqual(shares['magicoder']+shares['mbpp']+shares['tinygsm_scale'],.5)


if __name__ == '__main__':
    unittest.main()
