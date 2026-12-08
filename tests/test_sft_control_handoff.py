import json
import unittest
from scripts.experiments import ROOT
from scripts.render_sft_control import render

class ControlHandoffTests(unittest.TestCase):
    def test_original_parent_renders_exact_executed_control(self):
        recipe=json.loads((ROOT/'experiments/records/20261203-vagrawal-coverage768-01-sft-a01/recipe.json').read_text())
        expected=next(s for s in recipe['stages'] if s['name']=='sft')
        self.assertEqual(render('20261201-vagrawal-webmathcode-01-data-a02',5176),expected)

    def test_new_parent_changes_only_parent_identity_and_step(self):
        original=render('original',5176);other=render('other-parent',5545)
        diffs=[(a,b) for a,b in zip(original['args'],other['args']) if a!=b]
        self.assertEqual(diffs,[('--model-tag=original','--model-tag=other-parent'),('--model-step=5176','--model-step=5545')])
        self.assertIn('--load-optimizer=1',other['args'])
        self.assertIn('--init-lr-frac=0.8',other['args'])
        self.assertIn('--output-tag={run_id}',other['args'])
        for tag,step in [('../bad',10),('good',0),('good',-1)]:
            with self.assertRaises(ValueError):render(tag,step)

if __name__=='__main__':unittest.main()
