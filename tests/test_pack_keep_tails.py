"""PACK: --keep-doc-tails packing keeps every document token; default packing unchanged. No model training."""
import unittest
from unittest.mock import patch
from nanochat.compute_mixture import compute_mixture_loader
from nanochat.dataloader import tokenizing_distributed_data_loader_with_state_bos_bestfit as loader
from tests.test_compute_mixture import Tokenizer, batches

BOS = 0


def unique_docs(lengths):
    """Source whose every token id is unique (1, 2, 3, ...), so lost or repeated tokens are visible."""
    def gen(name, split, resume, size):
        nxt = 1
        for epoch in range(1, 10000):
            docs = []
            for n in lengths:
                docs.append(list(range(nxt, nxt + n)))
                nxt += n
            yield docs, dict(pq_idx=0, rg_idx=0, epoch=epoch)
    return gen


def collect(keep_tails, lengths, steps=40, B=3, T=8, buffer_size=4):
    seen = []
    with patch('nanochat.dataloader._source_batches', side_effect=unique_docs(lengths)):
        g = loader(Tokenizer(), B, T, 'train', [('long', 1.0)], device='cpu', buffer_size=buffer_size, keep_tails=keep_tails)
        for _ in range(steps):
            x, y, _ = next(g)
            seen += [t for t in x.flatten().tolist() if t != BOS]
            last = y[:, -1].tolist()  # final target of each row is not in x
            seen += [t for t in last if t != BOS]
    return seen


class KeepTailsTests(unittest.TestCase):
    def test_no_token_lost_or_repeated_with_keep_tails(self):
        seen = collect(True, [3, 20, 30, 5])
        self.assertEqual(len(seen), len(set(seen)))          # nothing repeated
        hi = max(seen)
        coverage = len(set(seen)) / hi
        self.assertGreater(coverage, 0.9)                    # almost every token up to the newest one was trained on

    def test_original_packing_discards_long_document_tails(self):
        seen = collect(False, [3, 20, 30, 5])
        self.assertLess(len(set(seen)) / max(seen), 0.6)

    def test_rows_still_start_with_bos(self):
        with patch('nanochat.dataloader._source_batches', side_effect=unique_docs([3, 20, 30, 5])):
            g = loader(Tokenizer(), 3, 8, 'train', [('long', 1.0)], device='cpu', buffer_size=4, keep_tails=True)
            for _ in range(20):
                x, _, _ = next(g)
                self.assertTrue(all(r[0] == BOS for r in x.tolist()))

    def test_default_is_identical_to_original(self):
        with patch('nanochat.dataloader._source_batches', side_effect=batches):
            a = loader(Tokenizer(), 3, 8, 'train', [('long', 1)], device='cpu', buffer_size=2)
            b = loader(Tokenizer(), 3, 8, 'train', [('long', 1)], device='cpu', buffer_size=2, keep_tails=False)
            for _ in range(10):
                self.assertEqual(next(a)[1].tolist(), next(b)[1].tolist())

    def test_compute_mixture_passes_option(self):
        with patch('nanochat.dataloader._source_batches', side_effect=unique_docs([20, 30])):
            g = compute_mixture_loader(Tokenizer(), 4, 8, [('long', 1)], device='cpu', max_source_epochs=0,
                                       buffer_size=4, keep_tails=True)
            seen = []
            for _ in range(30):
                x, y, state = next(g)
                seen += [t for t in x.flatten().tolist() if t != BOS] + [t for t in y[:, -1].tolist() if t != BOS]
            self.assertEqual(len(seen), len(set(seen)))
            self.assertGreater(len(set(seen)) / max(seen), 0.9)


if __name__ == '__main__':
    unittest.main()
