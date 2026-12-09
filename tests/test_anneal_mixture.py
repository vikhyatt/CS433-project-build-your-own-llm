"""PT08: phase (annealing) schedule of the packed compute-mixture loader; no model training."""
from collections import Counter
import unittest
from unittest.mock import patch
from nanochat.compute_mixture import compute_mixture_loader
from tests.test_compute_mixture import Tokenizer, batches


def rows(state):
    return Counter(state['batch_source_tokens'])


class AnnealMixtureTests(unittest.TestCase):
    def test_no_phases_is_identical_to_original_rule(self):
        with patch('nanochat.dataloader._source_batches', side_effect=batches):
            a = compute_mixture_loader(Tokenizer(), 7, 8, [('short', 4), ('long', 3)], device='cpu', max_source_epochs=0, buffer_size=2)
            b = compute_mixture_loader(Tokenizer(), 7, 8, [('short', 4), ('long', 3)], device='cpu', max_source_epochs=0, buffer_size=2,
                                       phases=[(0, [('short', 4), ('long', 3)])])
            for _ in range(9):
                ax, ay, sa = next(a); bx, by, sb = next(b)
                self.assertEqual(ay.tolist(), by.tolist())
                self.assertEqual(sa['packed_tokens'], sb['packed_tokens'])

    def test_each_phase_follows_its_own_weights(self):
        # 10 rows of 8 tokens per batch; switch after 5 batches (400 tokens).
        with patch('nanochat.dataloader._source_batches', side_effect=batches):
            g = compute_mixture_loader(Tokenizer(), 10, 8, [('short', 1), ('long', 1)], device='cpu', max_source_epochs=0, buffer_size=2,
                                       phases=[(0, [('short', 8), ('long', 2)]), (400, [('short', 2), ('long', 8)])])
            early, late = Counter(), Counter()
            for i in range(10):
                _, _, state = next(g)
                (early if i < 5 else late).update(rows(state))
            self.assertEqual(early['short'], 320); self.assertEqual(early['long'], 80)
            self.assertEqual(late['short'], 80); self.assertEqual(late['long'], 320)

    def test_resume_keeps_phase_counters(self):
        with patch('nanochat.dataloader._source_batches', side_effect=batches):
            phases = [(0, [('short', 8), ('long', 2)]), (400, [('short', 2), ('long', 8)])]
            g = compute_mixture_loader(Tokenizer(), 10, 8, [('short', 1), ('long', 1)], device='cpu', max_source_epochs=0, buffer_size=2, phases=phases)
            for _ in range(7):
                _, _, state = next(g)
            ref = [next(g)[2]['batch_source_tokens'] for _ in range(3)]
            g2 = compute_mixture_loader(Tokenizer(), 10, 8, [('short', 1), ('long', 1)], device='cpu', max_source_epochs=0, buffer_size=2,
                                        phases=phases, resume_state_dict=state)
            got = [next(g2)[2]['batch_source_tokens'] for _ in range(3)]
            self.assertEqual(ref, got)

    def test_phase_with_unknown_source_is_rejected(self):
        g = compute_mixture_loader(Tokenizer(), 1, 8, [('long', 1)], device='cpu', phases=[(0, [('other', 1)])])
        with self.assertRaises(ValueError):
            next(g)


if __name__ == '__main__':
    unittest.main()
