import copy
import json
import unittest

from scripts.experiments import ROOT, load_recipe
from scripts import rl_campaign as rc


class RLCampaignTests(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads(rc.SPEC.read_text())

    def parent_meta(self):
        lin = self.spec['parent_lineage']
        base = dict(uid=lin['base_uid'], stage='base_train', model_tag=lin['base_model_tag'], step=5176,
                    init_from=None, flops=2.100013061124391e+18)
        sft = dict(stage='sft', parent=lin['sft_parent'], mixture=lin['sft_mixture'], step=768,
                   model_tag=self.spec['parent'], data={'sft': dict(lin['sft_data'])}, flops=3.115939008778076e+17)
        return dict(compute_ledger=dict(stages=[base, sft], train_flops=lin['train_flops']))

    def test_arms_plans_and_budget(self):
        from scripts.plan_budget import cost
        for arm, a in self.spec['arms'].items():
            plan = rc.plan_for(self.spec, arm)
            self.assertEqual(plan['train'][:2], self.spec['parent_plan']['train'])
            self.assertEqual(plan['train'][-1]['math_tokens'], a['math_tokens'])
            self.assertLess(cost(plan)['total'], 3e18)
        self.assertAlmostEqual(cost(self.spec['parent_plan'])['total'], self.spec['parent_lineage']['train_flops'],
                               delta=1e6)

    def test_frozen_args(self):
        args = rc.expected_rl_args(self.spec, 'h10x10')
        rc.validate_training_args(args, self.spec, 'h10x10')
        for bad in (args + ['--temperature=0.5'], args[:-1], [a.replace('10000000', '20000000') for a in args]):
            with self.assertRaises(ValueError):
                rc.validate_training_args(bad, self.spec, 'h10x10')
        self.assertEqual(rc.domains(self.spec, 'm20'), ['gsm8k'])
        self.assertEqual(rc.domains(self.spec, 'c20'), ['tinygsm', 'mbpp'])

    def test_parent_lineage_accepts_exact_and_rejects_changes(self):
        rc.check_parent_lineage(self.parent_meta(), self.spec)
        for mutate in (lambda m: m['compute_ledger']['stages'][0].update(uid='x'),
                       lambda m: m['compute_ledger']['stages'][0].update(init_from='base:other:1'),
                       lambda m: m['compute_ledger']['stages'][1].update(mixture='gsm8k_full:1'),
                       lambda m: m['compute_ledger']['stages'][1]['data']['sft'].update(gsm8k_full='0' * 64),
                       lambda m: m['compute_ledger'].update(train_flops=1.0),
                       lambda m: m['compute_ledger']['stages'].append({'stage': 'rl'})):
            meta = self.parent_meta()
            mutate(meta)
            with self.assertRaises((ValueError, KeyError)):
                rc.check_parent_lineage(meta, self.spec)

    def test_fixed_files_match_native_smoke(self):
        rc.check_fixed_files(self.spec)

    def test_tool_metrics(self):
        raw = [dict(id='a', completion_token_ids=[1, rc.PYTHON_START, 5, rc.PYTHON_END, 2], completion_tokens=5,
                    inferred_stop_reason='terminal_token'),
               dict(id='b', completion_token_ids=[1] * 512, completion_tokens=512, inferred_stop_reason='token_limit'),
               dict(id='c', completion_token_ids=[rc.PYTHON_START, 3], completion_tokens=2,
                    inferred_stop_reason='terminal_token')]
        out = [dict(id='a', family='math', subset='arithmetic', correct=True),
               dict(id='b', family='math', subset='arithmetic', correct=False),
               dict(id='c', family='code', subset='mbpp_easy', correct=False)]
        m = rc.tool_metrics(raw, out)
        self.assertEqual(m['math/arithmetic']['tool_calls'], 1)
        self.assertEqual(m['math/arithmetic']['correct_with_call'], 1)
        self.assertEqual(m['math/arithmetic']['token_limit_hits'], 1)
        self.assertEqual(m['code/mbpp_easy']['unclosed_calls'], 1)
        self.assertIsNone(m['math/gsm8k_easy']['share_correct_with_call'])
        with self.assertRaises(ValueError):
            rc.tool_metrics(raw[:2], out)

    def test_recipes_are_consistent(self):
        found = 0
        for path in sorted((ROOT / 'configs/experiments').glob('20261210-achkrou-c4-rl-*.json')):
            recipe = load_recipe(path)
            names = [s['name'] for s in recipe['stages']]
            admit = [s for s in recipe['stages'] if s['name'] == 'admission'][0]
            arm = admit['args'][admit['args'].index('--arm') + 1] if '--arm' in admit['args'] else \
                [a.split('=', 1)[1] for a in admit['args'] if a.startswith('--arm=')][0]
            native = [s for s in recipe['stages'] if s['module'] == 'scripts.chat_rl']
            self.assertEqual(len(native), 1)
            rc.validate_training_args(native[0]['args'], self.spec, arm)
            self.assertLess(names.index('admission'), names.index('rl'))
            self.assertLess(names.index('rl'), names.index('official-evaluation'))
            for item in recipe['inputs']:
                self.assertEqual(item['source'].rstrip('/').split('/')[-1], item['destination'].rstrip('/').split('/')[-1])
            found += 1
        self.assertGreaterEqual(found, 1)


if __name__ == '__main__':
    unittest.main()
