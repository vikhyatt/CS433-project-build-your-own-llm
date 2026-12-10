import unittest

from scripts.pt16_math_filter import count_word_problems, word_problem, calc_not_wp, rest_not_wp

WP = ("One side of the triangle is 6 cm, the other is 2 cm longer. Find the length of the third side if its perimeter "
      "is 24. How long is the second side? The second side is 6 + 2 = 8 cm.")
CALC_ONLY = "We compute 12 x 4 = 48 and then 48 + 2 = 50. No question is asked here."
QUESTION_NO_SOLUTION = "Tom has 3 apples and buys 5 more. How many apples does he have? Try it yourself."
PLAIN = "Let x be a prime number. Then x + 1 is even."


class WordProblemFilterTests(unittest.TestCase):
    def test_detects_worked_word_problem(self):
        self.assertEqual(count_word_problems(WP), 1)
        self.assertTrue(word_problem(WP))

    def test_requires_a_worked_solution(self):
        self.assertFalse(word_problem(QUESTION_NO_SOLUTION))

    def test_requires_numbers_in_the_statement(self):
        self.assertFalse(word_problem("How many ways are there? We get 2 + 2 = 4."))

    def test_buckets_are_an_exact_partition(self):
        for doc in [WP, CALC_ONLY, QUESTION_NO_SOLUTION, PLAIN]:
            self.assertEqual(sum([word_problem(doc), calc_not_wp(doc), rest_not_wp(doc)]), 1, doc)
        self.assertTrue(calc_not_wp(CALC_ONLY))
        self.assertTrue(rest_not_wp(PLAIN))


if __name__ == "__main__":
    unittest.main()
