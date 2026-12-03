import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from scripts.experiments import ROOT,load_recipe
from scripts.sft_selection_study import (SPEC,features,row_hash,select_rows,describe,
    canonical_report,build_recipe)


class SelectionTests(unittest.TestCase):
    def row(self,i,template='a',complexity=0,known=True,length=100):
        return dict(hash=f'{i:064x}',length=length,supervised=length//2,response_length=length//2,
                    features=dict(parseable=known,template=template,tags=['lists'],complexity=[complexity,0,0,0,10]))

    def test_normalizes_literals_but_does_not_modify_original_text(self):
        text='def f(x):\n    return x + 1\n'
        original=text[:]
        self.assertEqual(features(text)['template'],features(text.replace('1','999'))['template'])
        self.assertEqual(text,original)
        self.assertFalse(features('This is an explanation, not Python.')['parseable'])

    def test_complexity_counts_portability_classes_recursion_and_nesting(self):
        p=features('import os\nimport numpy\nclass C: pass\ndef f(n):\n    if n:\n        for i in range(n):\n            f(n-1)\n')
        self.assertEqual(p['complexity'][:4],[1,1,1,2])
        self.assertGreater(p['complexity'][4],10)
        self.assertIn('conditionals',p['tags'])
        self.assertIn('loops',p['tags'])

    def test_row_identity_is_key_order_independent_but_preserves_source_text(self):
        a={'messages':[{'role':'assistant','content':'return 1'}]}
        b={'messages':[{'content':'return 1','role':'assistant'}]}
        self.assertEqual(row_hash(a),row_hash(b))
        b['messages'][0]['content']='return 2'
        self.assertNotEqual(row_hash(a),row_hash(b))

    def test_diversity_retains_unknown_and_rare_templates_without_row_replay(self):
        rows=[self.row(i,'dominant') for i in range(8)]
        rows += [self.row(10+i,'rare1') for i in range(2)]
        rows += [self.row(20+i,'rare2') for i in range(2)]
        rows += [self.row(30,known=False)]
        chosen=select_rows(rows,'diversity_code')
        self.assertIn(rows[-1]['hash'],chosen)
        self.assertTrue(all(r['hash'] in chosen for r in rows[8:12]))
        self.assertLess(sum(r['hash'] in chosen for r in rows[:8]),8)
        self.assertEqual(chosen,select_rows(list(reversed(rows)),'diversity_code'))
        self.assertGreaterEqual(describe(rows,chosen)['retained_tokens'],.8*describe(rows)['retained_tokens'])

    def test_complexity_preference_is_separate_from_diversity(self):
        rows=[self.row(i,template=str(i),complexity=i) for i in range(10)]
        chosen=select_rows(rows,'moderate_code')
        self.assertEqual(chosen,{r['hash'] for r in rows[:8]})
        self.assertEqual(chosen,select_rows(rows[::-1],'moderate_code'))

    def test_token_threshold_is_not_row_threshold(self):
        rows=[self.row(0,complexity=0,length=900),self.row(1,complexity=1,length=100)]
        chosen=select_rows(rows,'moderate_code')
        self.assertEqual(chosen,{rows[0]['hash']})
        with self.assertRaises(ValueError):select_rows([rows[0],rows[0]],'moderate_code')
        with self.assertRaises(ValueError):select_rows(rows,'unapproved')

    def test_alias_mapping_preserves_all_packing_counts_without_mutating_proof(self):
        report={'totals':{'compute_positions':4},'per_source':{'selected':{'conversations':3}},
                'occupied_position_shares':{'selected':1},'coverage':{'selected':{'unique_rows':3}}}
        old=copy.deepcopy(report);normalized=canonical_report(report,'selected')
        self.assertEqual(report,old)
        self.assertEqual(normalized['coverage']['magicoder_full']['unique_rows'],3)
        self.assertNotIn('selected',normalized['coverage'])

    def test_all_three_recipes_keep_parent_and_training_except_native_mixture(self):
        spec=json.loads(SPEC.read_text())
        control=load_recipe(ROOT/'experiments/records'/spec['control']/'recipe.json')
        original=next(s for s in control['stages'] if s['name']=='sft')
        index=json.loads((ROOT/'experiments/records'/spec['pool_producer']/'artifacts.json').read_text())
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);bundle={'designs':{}}
            for kind,d in spec['designs'].items():
                alias=d['source'];limits={alias if n=='magicoder_full' else n:v for n,v in __import__('scripts.sft_coverage_study',fromlist=['LIMITS']).LIMITS.items()}
                bundle['designs'][kind]={'mixture':','.join(f'{n}:{v}' for n,v in limits.items()),'limits':limits}
                if alias not in ('magicoder_full','magicoder_complete_full'):
                    for k,v in list(index.items()):
                        if k.startswith('base/data/sft/magicoder_full/'):
                            index[k.replace('/magicoder_full/','/'+alias+'/')]=v
            p=root/'metrics/selection_allocation.json';p.parent.mkdir();p.write_text(json.dumps(bundle))
            index['metrics/selection_allocation.json']={'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
            (root/'artifacts.json').write_text(json.dumps(index))
            for kind in spec['designs']:
                rec=build_recipe(kind,root);stage=next(s for s in rec['stages'] if s['name']=='sft')
                self.assertEqual([a for a in stage['args'] if not a.startswith('--mixture=')],
                                 [a for a in original['args'] if not a.startswith('--mixture=')])
                self.assertEqual(next(s for s in rec['stages'] if s['name']=='evaluate'),next(s for s in control['stages'] if s['name']=='evaluate'))
                self.assertEqual([i for i in rec['inputs'] if i['destination'].startswith('base_checkpoints/')],
                                 [i for i in control['inputs'] if i['destination'].startswith('base_checkpoints/')])
                dest=[i['destination'] for i in rec['inputs']]
                self.assertEqual(len(dest),len(set(dest)))
                self.assertEqual(len([x for x in dest if x.startswith('data/sft/')]),6)

    def test_preparation_has_fresh_smoke_standard_pipeline_and_current_replay(self):
        spec=json.loads(SPEC.read_text());prep=load_recipe(ROOT/spec['prep_recipe'])
        self.assertEqual([s['module'] for s in prep['stages']],['scripts.kuma_smoke','scripts.sft_selection_study','scripts.prepare_data','scripts.sft_selection_study'])
        self.assertNotIn('scripts.chat_sft',[s['module'] for s in prep['stages']])
        self.assertLess(spec['budget']['total_flops'],3e18)
        self.assertEqual(spec['sft_steps'],768)


if __name__=='__main__':unittest.main()
