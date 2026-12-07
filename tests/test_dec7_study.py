import copy
import unittest
from pathlib import Path
from scripts.experiments import ROOT, load_recipe, commands
from scripts.python_contract_study import contract_features, choose
from scripts.mixture_sweep import spec

class StudyTests(unittest.TestCase):
    def test_contract_is_evidence_not_semantics(self):
        good=contract_features('Implement def f(x):','def f(x):\n return x+1')
        self.assertTrue(good['strong']); self.assertEqual(good['score'],4)
        self.assertFalse(contract_features('', 'def f(x):\n return 3')['strong'])
        self.assertFalse(contract_features('', 'bad python !')['parseable'])
        self.assertIsNone(contract_features('', 'def f(x):\n return x')['explicit_names_match'])

    def test_selection_stratified_deterministic_coverage(self):
        rows=[dict(hash=f'{i:04}',length=100,stratum=128,truncated=False,
            features=dict(score=i%4)) for i in range(100)]
        selected=choose(rows);self.assertEqual(len(selected),85)
        self.assertEqual(selected,choose(list(reversed(rows))))
        self.assertTrue(all(f'{i:04}' in selected for i in range(100) if i%4==3))
        with self.assertRaises(ValueError): choose(rows[:1])

    def test_mixtures_budget_and_frozen_smoke(self):
        s=spec()
        for name,w in s['mixtures'].items():
            self.assertEqual(sum(w.values()),70)
            self.assertIn(w['fineweb']/70,[.2,.3])
            self.assertEqual(load_recipe(ROOT/s['smoke_recipe'])['track'],'smoke')
        self.assertEqual(s['mixtures']['more_code']['finemath'],20)
        self.assertEqual(s['mixtures']['more_math']['codeparrot'],10)
        for p in (ROOT/'configs/experiments').glob('20261207-*.json'):
            r=load_recipe(p); expanded=commands(r,'test',Path('/tmp/test'),1)
            self.assertEqual(len(expanded),len(r['stages']))
            self.assertFalse(any('RESOLVED' in a for c in expanded for a in c['argv']))

if __name__=='__main__': unittest.main()
