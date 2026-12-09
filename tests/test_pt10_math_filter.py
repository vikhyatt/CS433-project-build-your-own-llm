import unittest
from scripts.pt10_math_filter import count_calculations, worked_calculation, not_worked_calculation


class MathFilterTests(unittest.TestCase):
    def test_counts_worked_calculations(self):
        self.assertEqual(count_calculations("He buys 3 x 4 = 12 apples, then 12 + 5 = 17. Total $45 - $12.50 = $32.50."), 3)
        self.assertEqual(count_calculations(r"We have $3 \times 4 = 12$."), 1)

    def test_ignores_pages_without_explicit_results(self):
        self.assertEqual(count_calculations("Let x be a prime. Then x + 1 is even. See theorem 2.3."), 0)

    def test_split_is_an_exact_partition(self):
        for doc in ["1 + 1 = 2 and 2 + 2 = 4", "only 1 + 1 = 2", "no numbers here"]:
            self.assertNotEqual(worked_calculation(doc, {}), not_worked_calculation(doc, {}))


if __name__ == "__main__":
    unittest.main()
