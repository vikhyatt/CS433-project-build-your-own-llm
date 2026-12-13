"""PT19-E2 MetaMathQA selection rule: select-only, verified multi-digit calculations. No model training."""
import unittest
from scripts.pt19_sft_arith_filter import calculations, multidigit_arith


def conv(answer):
    return {"messages": [{"role": "user", "content": "q"}, {"role": "assistant", "content": answer}]}


class ArithFilterTests(unittest.TestCase):
    def test_keeps_correct_multidigit(self):
        self.assertTrue(multidigit_arith(conv("So the total is $25 + $15.20 + $6.80 = $47.\nThen 16 * $47 = $752.")))
        self.assertTrue(multidigit_arith(conv("He has 126 + 390 = 516 marbles.")))
        self.assertTrue(multidigit_arith(conv("The cost is 30 * $1,000 = $30,000 in total.")))

    def test_rejects_small_only_or_wrong(self):
        self.assertFalse(multidigit_arith(conv("She has 3 + 4 = 7 apples.")))                     # not multi-digit
        self.assertFalse(multidigit_arith(conv("126 + 390 = 516 and 20 * 30 = 500.")))           # one wrong calculation
        self.assertFalse(multidigit_arith(conv("No calculation here.")))

    def test_numbers_with_commas_and_units_are_whole(self):
        self.assertEqual(calculations("2000 * 20 = 40,000 square feet"), [(True, True)])
        self.assertEqual(calculations("60 * 8 = 480 minutes"), [(True, False)])

    def test_algebra_and_continued_expressions_are_ignored(self):
        self.assertEqual(calculations("$2500 * 0.8 = $250 * x"), [])
        self.assertEqual(calculations("60 - 20 = 4x + 20 - 20"), [])
        self.assertEqual(calculations("x + 12 - 12 = 66"), [])
        self.assertEqual(calculations("so 1/4 x 3 x 14 = 10.5 cups"), [])

    def test_precedence(self):
        self.assertEqual(calculations("$1050 + $25 * 4 = $1150"), [(True, True)])

    def test_document_is_not_modified(self):
        d = conv("126 + 390 = 516")
        before = repr(d)
        multidigit_arith(d)
        self.assertEqual(repr(d), before)


if __name__ == "__main__":
    unittest.main()
