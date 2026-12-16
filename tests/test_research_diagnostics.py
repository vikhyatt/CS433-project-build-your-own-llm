import ast
import json
import math
import unittest
from tests.submission_checks import assert_submission_and_historical_boundary
from scripts.experiments import ROOT,load_recipe
from scripts.research_diagnostics import reward_group,conversation_rows,SPEC
from scripts.sft_followup_study import assert_native_sources

class ResearchTests(unittest.TestCase):
    def test_paired_macro_statistics_preserve_direction_and_pairing(self):
        from scripts.analyze_research_evidence import paired
        left={f'{s}/{i}':dict(family='f',subset=s,correct=False) for s in 'abcd' for i in range(10)}
        right={k:dict(v,correct=True) for k,v in left.items()}
        for a,b,expected in [(left,right,100),(right,left,-100),(left,left,0)]:
            result=paired(a,b,resamples=100)
            self.assertEqual(result['change_pp'],expected)
            self.assertEqual(result['paired_bootstrap95_pp'],[expected,expected])
        self.assertTrue(paired(left,left,resamples=100)['equivalence_within2pp'])

    def test_all_zero_and_all_one_groups_have_no_relative_gradient_signal(self):
        for value in [0,1]:
            r=reward_group([value]*16)
            self.assertEqual(r['advantage_variance'],0)
            self.assertFalse(r['mixed'])
            self.assertEqual(r['mean_absolute_advantage'],0)
    def test_mixed_binary_rewards_report_exact_group_signal(self):
        r=reward_group([1]*3+[0]*13)
        self.assertTrue(r['mixed']);self.assertEqual(r['successes'],3)
        self.assertAlmostEqual(r['advantage_variance'],39/256)
        self.assertAlmostEqual(r['mean_absolute_advantage'],78/256)
        with self.assertRaises(ValueError):reward_group([])
        with self.assertRaises(ValueError):reward_group([.5])
    def test_probe_masks_padding_and_prompt_without_rewriting_conversation(self):
        class Tok:
            def render_conversation(self,doc,max_tokens):return [9,10,11,12],[0,0,1,1]
            def get_bos_token_id(self):return 9
        doc={'messages':[{'role':'user','content':'source text'}]};before=json.dumps(doc)
        x,y=conversation_rows(doc,Tok())
        self.assertEqual(len(x),1024);self.assertEqual(len(y),1024)
        self.assertEqual(y[:4],[-1,11,12,-1]);self.assertTrue(all(t==-1 for t in y[3:]))
        self.assertEqual(json.dumps(doc),before)
    def test_submission_identity_and_historical_admission_boundary(self):
        assert_submission_and_historical_boundary(self)
    def test_worker_contains_no_policy_update_or_checkpoint_save_calls(self):
        tree=ast.parse((ROOT/'scripts/research_diagnostics.py').read_text())
        calls=[n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)]
        self.assertNotIn('backward',calls);self.assertNotIn('step',calls);self.assertNotIn('train',calls)
        self.assertNotIn('save_checkpoint',(ROOT/'scripts/research_diagnostics.py').read_text())
    def test_recipes_are_read_only_and_checkpoint_steps_are_explicit(self):
        spec=json.loads(SPEC.read_text());self.assertEqual(len(spec['replay_models']),7)
        for name in ['trajectories','likelihood','rlreadiness']:
            r=load_recipe(ROOT/f'configs/experiments/20261205-vagrawal-{name}-01.json')
            self.assertFalse(any(s['module'] in ['scripts.chat_rl','scripts.chat_sft','scripts.base_train'] for s in r['stages']))
            self.assertEqual(r['stages'][0]['name'],'admission')
            self.assertEqual(r['stages'][1]['name'],'inference-smoke')
            dest=[i['destination'] for i in r['inputs']];self.assertEqual(len(dest),len(set(dest)))
            for item in r['inputs']:self.assertTrue(item['sha256'])
        self.assertEqual(spec['new_policy_training_flops'],0)
    def test_retry_preserves_file_basename_in_inventory_hash(self):
        from pathlib import Path
        recipe=load_recipe(ROOT/'configs/experiments/20261205-vagrawal-likelihood-02.json')
        for item in recipe['inputs']:
            if item['source'].endswith(('.pt','.json')):
                self.assertEqual(Path(item['source']).name,Path(item['destination']).name)
        spec=json.loads((ROOT/'configs/studies/20261205-research-diagnostics-v2.json').read_text())
        self.assertIn(spec['optimizer_inputs']['p70'],[item['destination'] for item in recipe['inputs']])
    def test_fixed_native_sampling_protocol_is_read_not_reimplemented(self):
        text=(ROOT/'scripts/research_diagnostics.py').read_text()
        for symbol in ['rl.NUM_SAMPLES','rl.MAX_NEW_TOKENS','rl.TEMPERATURE','rl.TOP_K','rl.reward','rl.rollout_seed','rl.ProblemStream','rl.PROBLEM_SOURCES']:
            self.assertIn(symbol,text)
        self.assertIn('temperature=0.',text) # Explicitly separate greedy256 diagnostic.

if __name__=='__main__':unittest.main()
