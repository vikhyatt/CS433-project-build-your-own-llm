import unittest
from scripts.sft_scale_study import epoch_weight, SOURCES, CoverageCounter

class AllocationTests(unittest.TestCase):
    def test_coverage_counts_consumed_rows_and_rejects_large_source_repetition(self):
        c=CoverageCounter({'large':1,'small':2})
        c.observe('large',3,1);c.observe('small',7,1);c.observe('small',7,2)
        s=c.summary()
        self.assertEqual(s['large']['unique_rows'],1)
        self.assertEqual(s['small']['repeated_presentations'],1)
        self.assertEqual(s['small']['first_repeat'],dict(step=2,unique_rows_so_far=1))
        with self.assertRaises(ValueError):c.observe('large',3,3)
        with self.assertRaises(ValueError):c.observe('small',7,3)
    def test_full_epochs_and_prefix_map_to_standard_reader(self):
        lengths=[100,20,80]
        for target in [10,100,150,200,250,399,600]:
            weight, tokens=epoch_weight(lengths,target)
            full=int(weight);prefix=int((weight-full)*len(lengths))
            self.assertEqual(tokens,full*sum(lengths)+sum(lengths[:prefix]))
            self.assertGreaterEqual(tokens,target)
            self.assertLessEqual(tokens-target,max(lengths))
    def test_all_sources_have_positive_finite_shares(self):
        self.assertEqual(len(SOURCES),6)
        self.assertAlmostEqual(sum(SOURCES.values()),1.)
        self.assertTrue(all(0<v<1 for v in SOURCES.values()))
    def test_empty_source_fails_closed(self):
        with self.assertRaises(ValueError):epoch_weight([],100)
        with self.assertRaises(ValueError):epoch_weight([0],100)

if __name__=='__main__':unittest.main()
