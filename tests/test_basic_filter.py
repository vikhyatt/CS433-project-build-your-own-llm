import random
import unittest
from filters.basic_web_v1 import keep, rejection_reason
from scripts.pretrain_data_study import rows_from_lengths

class BasicFilterTests(unittest.TestCase):
    def test_language_boundary_and_no_rewrite(self):
        doc='A short explanation of multiplication.'
        self.assertFalse(keep(doc,{'language_score':.8999}))
        self.assertTrue(keep(doc,{'language_score':.9}))
        self.assertEqual(doc,'A short explanation of multiplication.')
    def test_severe_long_line_repetition_and_short_line_exception(self):
        line='This is a repeated navigation or advertising line.'
        self.assertEqual(rejection_reason('\n'.join([line]*4),{'language_score':.99}),'repeated_line_characters_above_0.3')
        self.assertTrue(keep('1\n1\n1\n2\n3',{'language_score':.99}))
    def test_missing_or_invalid_metadata_fails_closed(self):
        with self.assertRaises(KeyError):keep('text',{})
        for score in [float('nan'),float('inf'),-1,2,'0.99']:
            with self.assertRaises(ValueError):keep('text',{'language_score':score})
    def test_length_audit_matches_original_bestfit_choices(self):
        rng=random.Random(433);batches=[[rng.randint(1,2500) for _ in range(16)] for _ in range(100)]
        original=iter(batches);buf=[];capacity=65;size=30
        def reference():
            while True:
                position=0
                while position<capacity:
                    while len(buf)<size:buf.extend(next(original))
                    remaining=capacity-position
                    fits=[(n,i) for i,n in enumerate(buf) if n<=remaining]
                    if fits:
                        best=max(n for n,i in fits);index=next(i for n,i in fits if n==best)
                        position+=buf.pop(index)
                    else:buf.pop(min(range(len(buf)),key=lambda i:buf[i]));position=capacity
                yield capacity-1
        a=reference();b=rows_from_lengths(iter(batches),capacity=capacity,buffer_size=size)
        for _ in range(700):self.assertEqual(next(a),next(b))
        # Same refill/crop decisions must consume the same residual batch count.
        self.assertEqual(list(original),list(b.gi_frame.f_locals['batches']))

if __name__=='__main__':unittest.main()
