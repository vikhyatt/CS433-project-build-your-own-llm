"""Guard the paper against inconsistent measurements and broken uncertainty ranges."""
import copy
import json
from pathlib import Path
import unittest

from experiments.report.build_figures import validate
from experiments.final_handoff.reproduce_paired_comparisons import percentile_interval

ROOT = Path(__file__).resolve().parents[1]


class ReportEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.metric = json.loads((ROOT / 'experiments/report/parent_results.json').read_text())['f1']

    def test_recorded_parent_is_accepted(self):
        self.assertIs(validate(self.metric), self.metric)

    def test_noninteger_correct_count_is_rejected_even_with_matching_macro(self):
        metric = copy.deepcopy(self.metric)
        metric['summary']['subsets']['math/arithmetic']['accuracy'] += .001
        metric['summary']['families']['math'] += .0005
        metric['summary']['final_score'] += .00025
        with self.assertRaisesRegex(ValueError, 'integer numerator'):
            validate(metric)

    def test_changed_decoding_is_not_an_official_comparison(self):
        self.metric['config']['num_samples'] = 8
        with self.assertRaisesRegex(ValueError, 'Evaluation settings'):
            validate(self.metric)

    def test_inconsistent_family_score_is_rejected(self):
        self.metric['summary']['families']['code'] = .9
        with self.assertRaisesRegex(ValueError, 'family score'):
            validate(self.metric)

    def test_budget_fraction_must_match_the_ledger(self):
        self.metric['budget']['fraction_of_budget'] = .7
        with self.assertRaisesRegex(ValueError, 'Budget fraction'):
            validate(self.metric)

    def test_nonfinite_or_negative_stage_cost_is_rejected(self):
        for value in [float('nan'), -1]:
            with self.subTest(value=value):
                self.metric['budget']['rl_flops'] = value
                with self.assertRaisesRegex(ValueError, 'stage FLOPs'):
                    validate(self.metric)

    def test_original_10000_sample_interval_is_preserved(self):
        self.assertEqual(percentile_interval(list(reversed(range(10000)))), [249, 9749])

    def test_interval_uses_the_actual_resample_count(self):
        self.assertEqual(percentile_interval(list(range(1000))), [24, 974])
        self.assertEqual(percentile_interval(list(range(40))), [0, 38])

    def test_undersized_bootstrap_is_rejected(self):
        with self.assertRaises(ValueError):
            percentile_interval([0] * 39)


if __name__ == '__main__':
    unittest.main()
