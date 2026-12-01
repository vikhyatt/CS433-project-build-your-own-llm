"""Independent row-content and source-allocation checks; no model training."""
from collections import Counter
import unittest
from unittest.mock import patch
from nanochat.compute_mixture import compute_mixture_loader
from nanochat.dataloader import tokenizing_distributed_data_loader_with_state_bos_bestfit as legacy


class Tokenizer:
    def get_bos_token_id(self):return 0
    def encode(self,docs,prepend,num_threads):return [[prepend]+list(doc) for doc in docs]


def batches(name,split,resume,size):
    for epoch in range(1,10000):
        code=1 if name=='short' else 2
        docs=[[code]*(1 if name=='short' else 17)]*4
        yield docs,dict(pq_idx=0,rg_idx=0,epoch=epoch)


class ComputeMixtureTests(unittest.TestCase):
    def test_row_content_matches_actual_compute_shares_despite_document_lengths(self):
        with patch('nanochat.dataloader._source_batches',side_effect=batches):
            gen=compute_mixture_loader(Tokenizer(),7,8,[('short',4),('long',3)],device='cpu',max_source_epochs=0,buffer_size=2)
            observed=Counter()
            for _ in range(11):
                x,y,state=next(gen)
                for row in y.tolist():
                    labels=set(row)-{0}
                    self.assertEqual(len(labels),1)
                    observed['short' if labels=={1} else 'long']+=8
                self.assertEqual(sum(state['batch_source_tokens'].values()),56)
            self.assertEqual(dict(observed),state['packed_tokens'])
            self.assertEqual(observed['short'],44*8)
            self.assertEqual(observed['long'],33*8)

    def test_single_source_rows_match_original_packing_exactly(self):
        with patch('nanochat.dataloader._source_batches',side_effect=batches):
            a=legacy(Tokenizer(),3,8,'train',[('long',1)],device='cpu',buffer_size=2)
            b=compute_mixture_loader(Tokenizer(),3,8,[('long',1)],device='cpu',max_source_epochs=0,buffer_size=2)
            for _ in range(5):
                ax,ay,_=next(a);bx,by,_=next(b)
                self.assertEqual(ax.tolist(),bx.tolist());self.assertEqual(ay.tolist(),by.tolist())

    def test_prefetched_tokens_can_be_excluded_from_consumption(self):
        with patch('nanochat.dataloader._source_batches',side_effect=batches):
            g=compute_mixture_loader(Tokenizer(),2,8,[('short',1),('long',1)],device='cpu',max_source_epochs=0,buffer_size=2)
            consumed=Counter()
            for _ in range(3):
                _,_,state=next(g);consumed.update(state['batch_source_tokens'])
            _,_,prefetch=next(g)
            self.assertEqual(sum(consumed.values()),48)
            self.assertEqual(sum(prefetch['packed_tokens'].values()),64)

    def test_repeat_exception_only_applies_to_named_source(self):
        with patch('nanochat.dataloader._source_batches',side_effect=batches):
            g=compute_mixture_loader(Tokenizer(),1,8,[('long',1)],device='cpu',max_source_epochs=1,repeat_sources=('long',),buffer_size=2)
            for _ in range(12):next(g)
            g=compute_mixture_loader(Tokenizer(),1,8,[('short',1)],device='cpu',max_source_epochs=1,buffer_size=2)
            with self.assertRaisesRegex(RuntimeError,'refusing repeated'):
                for _ in range(12):next(g)

    def test_unknown_repeat_exception_is_rejected(self):
        g=compute_mixture_loader(Tokenizer(),1,8,[('long',1)],device='cpu',repeat_sources=('missing',))
        with self.assertRaises(ValueError):next(g)

class SourceAllocationAuditTests(unittest.TestCase):
    def fixture(self):
        counts={'a':16,'b':16}
        return dict(step=2,batch_size=2,max_seq_len=8,source_tokens_consumed=counts,
                    compute_ledger=dict(stages=[dict(stage='base_train',tokens=32,flops=3200,source_tokens=dict(counts),mixture_unit='packed',init_from=None)]))

    def test_audit_writer_creates_missing_metrics_directory(self):
        import json
        import tempfile
        from pathlib import Path
        from scripts.check_source_allocation import write_audit
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'metrics/source_allocation.json'
            write_audit(path,{'completed_steps':100})
            self.assertEqual(json.loads(path.read_text()),{'completed_steps':100})

    def test_source_flops_sum_to_measured_pretraining_term(self):
        from scripts.check_source_allocation import audit_checkpoint
        result=audit_checkpoint(self.fixture(),{'a':1,'b':1},2,2,8)
        self.assertEqual(result['source_flops'],{'a':1600,'b':1600})

    def test_prefetch_contamination_is_rejected(self):
        from scripts.check_source_allocation import audit_checkpoint
        meta=self.fixture();meta['source_tokens_consumed']['a']+=8
        with self.assertRaisesRegex(ValueError,'completed optimization'):
            audit_checkpoint(meta,{'a':1,'b':1},2,2,8)

    def test_wrong_compute_allocation_is_rejected(self):
        from scripts.check_source_allocation import audit_checkpoint
        meta=self.fixture();meta['source_tokens_consumed']={'a':32,'b':0};meta['compute_ledger']['stages'][0]['source_tokens']={'a':32,'b':0}
        with self.assertRaisesRegex(ValueError,'target'):
            audit_checkpoint(meta,{'a':1,'b':1},2,2,8)


if __name__=='__main__':unittest.main()
