import unittest
from scripts.sft_scale_study import epoch_weight, SOURCES

class AllocationTests(unittest.TestCase):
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
