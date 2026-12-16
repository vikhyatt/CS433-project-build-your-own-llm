import ast
import copy
import json
import unittest
from tests.submission_checks import assert_submission_and_historical_boundary
import tempfile
from pathlib import Path

from scripts.experiments import ROOT,load_recipe
from scripts.sft_lr_study import validate_scientific_diff,compare_groups
from scripts.calculator_span_audit import annotated,text_labels
from scripts.sft_followup_study import assert_native_sources
from scripts.analyze_calculator_spans import prefix_redundancy


class ByteTokenizer:
    enc=None
    def __init__(self):self.enc=self;self.special={}
    def encode(self,text):return list(text.encode())
    def encode_special(self,text):return self.special.setdefault(text,256+len(self.special))
    def get_bos_token_id(self):return self.encode_special('<|bos|>')
    def decode_single_token_bytes(self,token):return bytes([token])

# Use the unmodified native renderer as the independent comparison implementation.
node=next(n for n in ast.parse((ROOT/'nanochat/tokenizer.py').read_text()).body if isinstance(n,ast.ClassDef) and n.name=='RustBPETokenizer')
method=next(n for n in node.body if isinstance(n,ast.FunctionDef) and n.name=='render_conversation')
namespace={'copy':copy};exec(compile(ast.Module(body=[method],type_ignores=[]),'native-renderer','exec'),namespace)
ByteTokenizer.render_conversation=namespace['render_conversation']


class StudyTests(unittest.TestCase):
    def test_prefix_audit_preserves_unicode_inside_json_strings(self):
        doc={'messages':[{'role':'user','content':'Q'},{'role':'assistant','content':[{'type':'text','text':'2 + 3\u2028='},{'type':'python','text':'2+3'}]}]}
        with tempfile.TemporaryDirectory() as directory:
            for split in ['train','val']:(Path(directory)/(split+'.jsonl')).write_text(json.dumps(doc,ensure_ascii=False)+'\n')
            result=prefix_redundancy(directory)
            self.assertEqual(result['splits']['train']['counts']['expression_in_immediately_preceding_text'],1)

    def test_only_declared_learning_rate_argument_changes(self):
        r=load_recipe(ROOT/'configs/experiments/20261205-vagrawal-half-lr-01.json');validate_scientific_diff(r)
        for flag in ['batch-size','load-optimizer','mixture','warmdown-ratio']:
            bad=copy.deepcopy(r);s=next(s for s in bad['stages'] if s['name']=='sft');i=next(i for i,a in enumerate(s['args']) if a.startswith('--'+flag+'='));s['args'][i]='--'+flag+'=changed'
            with self.assertRaises(ValueError):validate_scientific_diff(bad)
        self.assertFalse(any(s['module'] in ['scripts.base_train','scripts.chat_rl'] for s in r['stages']))

    def test_effective_optimizer_groups_must_be_halved(self):
        a=[dict(kind='adamw',params=[0,1],betas=(.8,.9),lr=0.,initial_lr=.008)]
        b=copy.deepcopy(a);b[0]['initial_lr']=.004
        self.assertEqual(compare_groups(a,b)[0]['actual_initial_lr'],.004)
        b[0]['initial_lr']=0.
        with self.assertRaises(ValueError):compare_groups(a,b)
        b=copy.deepcopy(a);b[0]['initial_lr']=.004;b[0]['betas']=(.9,.99)
        with self.assertRaises(ValueError):compare_groups(a,b)

    def test_native_tool_call_and_external_output_masks(self):
        tok=ByteTokenizer();doc={'messages':[{'role':'user','content':'Calculate 12 / 60 * 50.'},{'role':'assistant','content':[{'type':'text','text':'Compute €: '},{'type':'python','text':'12/60*50'},{'type':'python_output','text':'10'},{'type':'text','text':'\n#### 10'}]}]}
        r=annotated(doc,tok);self.assertEqual(len(r['calls']),1)
        self.assertTrue(r['calls'][0]['complete_within_context'])
        for name,mask in zip(r['labels'],r['mask']):
            if name=='calculator_output':self.assertEqual(mask,0)
            if name in ['call_open','call_close','expression_operator','expression_other','final_answer']:self.assertEqual(mask,1)
        self.assertEqual(r['labels'].count('expression_operator'),2)
        self.assertIn('final_answer',r['labels'])
        cut=annotated(doc,tok,limit=r['calls'][0]['end']-1)
        self.assertFalse(cut['calls'][0]['complete_within_context'])

    def test_final_answer_labels_use_byte_offsets(self):
        tok=ByteTokenizer();text='€ result\n#### 12'
        labels=text_labels(text,tok.encode(text),tok)
        self.assertEqual(labels[-2:],['final_answer','final_answer'])
        self.assertEqual(labels[0],'reasoning_text')

    def test_audit_never_updates_policy_or_runs_python_contracts(self):
        tree=ast.parse((ROOT/'scripts/calculator_span_audit.py').read_text())
        attrs=[n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)]
        for name in ['backward','step','train','save_checkpoint']:self.assertNotIn(name,attrs)
        r=load_recipe(ROOT/'configs/experiments/20261205-vagrawal-calculator-spans-01.json')
        self.assertFalse(any(s['module'] in ['scripts.chat_sft','scripts.base_train','scripts.chat_rl'] for s in r['stages']))
        self.assertEqual(len([i for i in r['inputs'] if i['destination'].endswith('.pt')]),5)

    def test_submission_identity_and_historical_admission_boundary(self):
        assert_submission_and_historical_boundary(self)

if __name__=='__main__':unittest.main()
