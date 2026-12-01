"""Check that a data-only guard rejects repeated documents before encoding them."""
import unittest
from unittest.mock import patch
from nanochat.dataloader import tokenizing_distributed_data_loader_with_state_bos_bestfit


class Tokenizer:
    def __init__(self):self.encoded=[]
    def get_bos_token_id(self):return 0
    def encode(self, docs, prepend, num_threads):
        self.encoded.extend(docs)
        return [[prepend,int(d)] for d in docs]


class SourceEpochGuardTests(unittest.TestCase):
    def loader(self, limit):
        tokenizer=Tokenizer()
        batches=iter([(['1'],dict(pq_idx=0,rg_idx=0,epoch=1)),(['2'],dict(pq_idx=0,rg_idx=0,epoch=2))])
        with patch('nanochat.dataloader._source_batches',return_value=batches):
            loader=tokenizing_distributed_data_loader_with_state_bos_bestfit(tokenizer,1,1,'train',[('web',1.0)],device='cpu',buffer_size=1,max_source_epochs=limit)
            first=next(loader)
            self.assertEqual(first[1].item(),1)
            if limit:
                with self.assertRaisesRegex(RuntimeError,'refusing repeated'):
                    next(loader)
                self.assertEqual(tokenizer.encoded,['1'])
            else:
                second=next(loader)
                self.assertEqual(tokenizer.encoded,['1','2'])
                self.assertEqual(second[1].item(),2)

    def test_first_pass_only_stops_before_second_pass_encoding(self):self.loader(1)
    def test_default_retains_existing_multi_epoch_behavior(self):self.loader(0)

    def test_validation_can_cycle_with_first_pass_guard(self):
        tokenizer=Tokenizer()
        batches=iter([(['1'],dict(epoch=1)),(['2'],dict(epoch=2))])
        with patch('nanochat.dataloader._source_batches',return_value=batches), patch('nanochat.dataloader.list_parquet_files',return_value=['fixture']):
            loader=tokenizing_distributed_data_loader_with_state_bos_bestfit(tokenizer,1,1,'val',[('web',1.0)],device='cpu',buffer_size=1,max_source_epochs=1)
            next(loader)
            self.assertEqual(next(loader)[1].item(),2)
            self.assertEqual(tokenizer.encoded,['1','2'])


if __name__=='__main__':unittest.main()
