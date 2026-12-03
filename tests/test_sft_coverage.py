import unittest
import json
from pathlib import Path
import tempfile
from unittest.mock import patch
from scripts.audit_sft_coverage import code_properties, require_full_catalog
from scripts.sft_coverage_study import LIMITS, MIXTURE, DESIGNS, PREP, CONTROL, recipe, indexed_input
from scripts.experiments import ROOT, tree_hash, inventory


class CoverageTests(unittest.TestCase):
    def test_only_two_small_sources_have_bounded_repetition(self):
        self.assertEqual({s for s,n in LIMITS.items() if n>1},{'gsm8k_full','mbpp_full'})
        self.assertTrue(all(n in (1,2) for n in LIMITS.values()))

    def test_sealed_index_input_hash_matches_actual_file_and_directory(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);folder=root/'base/tokenizer';folder.mkdir(parents=True)
            (folder/'example.bin').write_bytes(b'fixed input')
            (root/'artifacts.json').write_text(json.dumps(inventory(root)))
            for rel in ['base/tokenizer','base/tokenizer/example.bin']:
                self.assertEqual(indexed_input(root,rel)['sha256'],tree_hash(root/rel))

    def test_redo_recipes_preserve_official_evaluation_and_reuse_only_base_parents(self):
        with tempfile.TemporaryDirectory() as d:
            archive=Path(d)/PREP;archive.mkdir()
            config=json.loads((ROOT/'configs/experiments/20261203-vagrawal-coverage-01-prep.json').read_text())
            (archive/'run.json').write_text(json.dumps(dict(id=PREP,status='executed',recipe=config)))
            (archive/'source_hashes.json').write_text('{}')
            (archive/'metrics').mkdir()
            (archive/'metrics/coverage_allocation.json').write_text(json.dumps(dict(mixture=MIXTURE,packing={'768':{}})))
            (archive/'metrics/catalog_capacity.json').write_text('{}')
            for folder in ['base/data/sft','base/tokenizer']:
                p=archive/folder;p.mkdir(parents=True);(p/'example.bin').write_bytes(b'evidence')
            (archive/'artifacts.json').write_text(json.dumps(inventory(archive)))
            control=json.loads((ROOT/'experiments/records'/CONTROL/'recipe.json').read_text())
            official=next(s for s in control['stages'] if s['name']=='evaluate')
            for kind,(steps,parent,pstep,_) in DESIGNS.items():
                p=Path(d)/parent;p.mkdir(exist_ok=True)
                folder=p/'base/base_checkpoints'/parent;folder.mkdir(parents=True,exist_ok=True)
                for file in [f'model_{pstep:06d}.pt',f'meta_{pstep:06d}.json',f'optim_{pstep:06d}_rank0.pt']:
                    (folder/file).write_bytes(b'base parent')
                (p/'artifacts.json').write_text(json.dumps(inventory(p)))
                out=Path(d)/(kind+'.json')
                with patch('scripts.sft_coverage_study.verify'):
                    recipe(kind,archive,out)
                value=json.loads(out.read_text());stage=next(s for s in value['stages'] if s['name']=='sft')
                self.assertEqual(next(s for s in value['stages'] if s['name']=='evaluate'),official)
                self.assertIn('--num-iterations='+str(steps),stage['args'])
                self.assertIn('--model-step='+str(pstep),stage['args'])
                self.assertIn('--model-tag='+parent,stage['args'])
                self.assertIn('--mixture='+MIXTURE,stage['args'])
                self.assertFalse(any('chatsft_checkpoints' in i['source'] for i in value['inputs']))
                self.assertFalse(any(s['module']=='scripts.base_train' for s in value['stages']))
                changed={'model-tag','model-step','num-iterations','mixture'}
                old=next(s for s in control['stages'] if s['name']=='sft')['args']
                self.assertEqual([a for a in stage['args'] if a[2:].split('=')[0] not in changed],
                                 [a for a in old if a[2:].split('=')[0] not in changed])

    def test_full_catalog_gate_rejects_cap_even_if_all_raw_rows_were_read(self):
        m=dict(kind='sft',spec=dict(registry='magicoder',max_docs=20),
               counts=dict(raw=30,empty=0,filtered=0,duplicates=0,contaminated=0,train=20,val=10))
        with self.assertRaises(ValueError): require_full_catalog(m)

    def test_full_catalog_gate_requires_complete_disposition_of_input_rows(self):
        m=dict(kind='sft',spec=dict(registry='magicoder'),
               counts=dict(raw=30,empty=1,filtered=2,duplicates=3,contaminated=4,train=18,val=2))
        require_full_catalog(m)
        m['counts']['train']=17
        with self.assertRaises(ValueError): require_full_catalog(m)

    def test_inspects_code_without_executing_it(self):
        result=code_properties('```python\nimport os\ndef f(x):\n    return x+1\n```')
        self.assertTrue(result['parseable'])
        self.assertEqual(result['imports'],['os'])
        self.assertEqual(result['functions'],1)

    def test_rejects_incomplete_python_as_syntax_proxy(self):
        self.assertFalse(code_properties('```python\ndef f(:\n```')['parseable'])

    def test_literal_template_is_only_literal_normalization(self):
        a=code_properties('def f():\n return 3')
        b=code_properties('def f():\n return 8')
        self.assertEqual(a['template_sha256'],b['template_sha256'])
        self.assertNotEqual(a['template_sha256'],code_properties('def g():\n return 3')['template_sha256'])


if __name__=='__main__':unittest.main()
