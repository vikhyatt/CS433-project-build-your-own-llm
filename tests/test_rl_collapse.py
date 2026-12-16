import ast
import json
import unittest
from tests.submission_checks import assert_submission_and_historical_boundary
from scripts.experiments import ROOT,load_recipe
from scripts.analyze_rl_curves import parse,rolling
from scripts.capture_eval import alignment_report
from scripts.rl_collapse_probe import exposure_class,SPEC
from scripts.sft_followup_study import assert_native_sources
from scripts.audit_rl_visible_answers import inspect_code


class CollapseTests(unittest.TestCase):
    def test_literal_shortcut_audit_distinguishes_general_code(self):
        visible=['assert f([1, 2]) == 2']
        shortcut=inspect_code('def f(xs):\n return 2','f',visible)
        self.assertTrue(shortcut['literal_matches_visible_expected'])
        self.assertTrue(shortcut['ignores_all_arguments'])
        general=inspect_code('def f(xs):\n return len(xs)','f',visible)
        self.assertFalse(general['direct_literal_return'])
        self.assertFalse(general['ignores_all_arguments'])
        self.assertFalse(inspect_code('def f(:','f',visible)['syntax_valid'])

    def test_log_steps_and_domain_updates_preserve_sparse_domains(self):
        text='Step 1 | math | mean reward 0.500 | math 5e+04/5e+07 code 0/0 tokens | 4s\nStep 2 | code | mean reward 0.250 | math 5e+04/5e+07 code 4e+04/5e+07 tokens | 10s\n'
        rows=parse(text);self.assertEqual(rows[1]['domain_update'],1)
        self.assertEqual(rows[1]['logged_tokens_this_update'],40000)
        self.assertEqual(rows[0]['counted_tokens_per_sequence'],50000/256)
        with self.assertRaises(ValueError):parse(text.replace('Step 2','Step 3'))
        with self.assertRaises(ValueError):parse(text.replace('0.500','1.500'))
        self.assertEqual(rolling([0,1,0],2),[0,.5,.5])

    def test_unconsumed_is_distinct_from_outside_training_split(self):
        mapping={'a':True,'b':False}
        self.assertEqual(exposure_class(mapping,'a'),'sft_seen')
        self.assertEqual(exposure_class(mapping,'b'),'sft_unconsumed_train')
        self.assertEqual(exposure_class(mapping,'c'),'outside_sft_train')

    def test_unknown_reference_never_claims_zero_replay_drift(self):
        row={'id':'x','output':'a','correct':True}
        report=alignment_report([row],None)
        self.assertFalse(report['reference_available']);self.assertIsNone(report['output_drift_ids'])
        same=alignment_report([row],{'x':row});self.assertEqual(same['correctness_flip_ids'],[])
        changed=alignment_report([row],{'x':dict(row,correct=False)})
        self.assertEqual(changed['correctness_flip_ids'],['x'])

    def test_read_only_recipe_prioritizes_requested_step500(self):
        r=load_recipe(ROOT/'configs/experiments/20261205-vagrawal-rl-collapse-01.json')
        self.assertEqual(r['stages'][2]['name'],'official-h500')
        self.assertFalse(any(s['module'] in ['scripts.chat_rl','scripts.chat_sft','scripts.base_train'] for s in r['stages']))
        for item in r['inputs']:
            if item['source'].endswith(('.pt','.json','.log','.jsonl')):
                from pathlib import Path
                self.assertEqual(Path(item['source']).name,Path(item['destination']).name)
            producer=json.loads((ROOT/'experiments/records'/item['producer_run']/'run.json').read_text())
            self.assertEqual(producer['status'],'executed')
        spec=json.loads(SPEC.read_text());self.assertEqual(spec['models']['h500']['step'],500)

    def test_worker_never_updates_a_policy_and_uses_native_rewards(self):
        text=(ROOT/'scripts/rl_collapse_probe.py').read_text();tree=ast.parse(text)
        calls=[n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)]
        for name in ['backward','step','train','save_checkpoint']:self.assertNotIn(name,calls)
        for symbol in ['rl.reward','rl.ProblemStream','rl.rollout_seed','rl.NUM_SAMPLES','rl.TEMPERATURE','rl.TOP_K']:
            self.assertIn(symbol,text)
        self.assertIn("MBPP(splits=('train','prompt','validation'))",text)

    def test_submission_identity_and_historical_admission_boundary(self):
        assert_submission_and_historical_boundary(self)


if __name__=='__main__':unittest.main()
