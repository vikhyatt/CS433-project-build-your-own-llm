"""PT26 TinyGSM selection rule: select-only, story and program must agree. No model training."""
import copy
import unittest
from scripts.pt26_tinygsm_filter import program_result, story_kind, unknown_start_or_change


def conv(question, *lines):
    code = "def solution() -> int:\n    \"\"\"\n    story\n    \"\"\"\n" + "\n".join("    " + line for line in lines) + "\n    return result"
    return {"messages": [{"role": "user", "content": "Write a Python function.\n" + question},
                         {"role": "assistant", "content": f"```python\n{code}\n```"}]}


LOST = "Ann had some pens. She lost 7 of them. She now has 3 pens left. How many pens did Ann originally have?"
FOUND = "Ann has a box of coins. She found 12 more coins. She now has 56 coins. How many coins did Ann have at first?"
GAVE = "Ann had 40 cards. She gave some to her brother. Now she has 24 cards. How many cards did she give to her brother?"


class TinyGSMFilterTests(unittest.TestCase):
    def test_keeps_correct_programs(self):
        self.assertTrue(unknown_start_or_change(conv(LOST, "lost = 7", "now = 3", "result = now + lost")))
        self.assertTrue(unknown_start_or_change(conv(FOUND, "found = 12", "now = 56", "result = now - found")))
        self.assertTrue(unknown_start_or_change(conv(GAVE, "start = 40", "now = 24", "result = start - now")))

    def test_rejects_swapped_signs(self):
        self.assertFalse(unknown_start_or_change(conv(LOST, "lost = 7", "now = 3", "result = lost - now")))
        self.assertFalse(unknown_start_or_change(conv(FOUND, "found = 12", "now = 56", "result = now + found")))
        self.assertFalse(unknown_start_or_change(conv(GAVE, "start = 40", "now = 24", "result = now - start")))

    def test_several_changes(self):
        q = "Ann has some eggs. She gives 3 eggs to Bob and then buys 10 eggs. She now has 20 eggs. How many eggs did she have at the beginning?"
        self.assertEqual(story_kind(q), ("start", 13.0))

    def test_rejects_other_stories(self):
        self.assertEqual(story_kind("Ann has 10 pens. She loses 4 pens. How many pens does Ann have left?"), (None, None))
        self.assertEqual(story_kind("Ann had some pens. She lost half of them. She now has 3 left. How many did she have at first?"), (None, None))

    def test_only_plain_programs_are_evaluated(self):
        self.assertIsNone(program_result("def solution():\n    result = 2 * 3\n    return result"))
        self.assertIsNone(program_result("import os\ndef solution():\n    return os.getpid()"))
        self.assertIsNone(program_result("not python ("))

    def test_does_not_modify(self):
        c = conv(LOST, "lost = 7", "now = 3", "result = now + lost")
        before = copy.deepcopy(c)
        unknown_start_or_change(c)
        self.assertEqual(c, before)


if __name__ == "__main__":
    unittest.main()
