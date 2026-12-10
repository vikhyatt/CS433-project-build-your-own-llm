"""PT16-F FineMath selection rules (select-only; documents are never modified; rule-based, data_flops = 0).

Three mutually exclusive buckets, assigned in this order:
  word_problem      pages with at least one worked word problem: a question cue ("how many", "how much", ...)
                    with >= 2 numbers in the 300 characters before it (the problem statement) and an explicit worked
                    calculation (pt10 CALC pattern, e.g. "6 + 2 = 8") in the 600 characters after it (the solution)
  calc_not_wp       pages with >= 2 worked calculations (the F1 rule) that are not word-problem pages
  rest_not_wp       all other pages

Motivation: the F1 failure audit shows GSM8K and Python-math errors are now mostly wrong plans (which quantities to
combine), not arithmetic slips. Word problems with worked solutions connect a situation in words to the operations.
On a 2,000-page FineMath-4+ sample: word_problem keeps 3.2% of pages / 5.2% of text, 9 of 10 hand-checked pages were
word problems with worked solutions, and 56 of its 65 pages also satisfy the F1 rule.
"""
import re

from scripts.pt10_math_filter import CALC, count_calculations

QUESTION = re.compile(r"\b(how many|how much|how long|how far|how old|what is the total|find the total|what was the total)\b", re.I)
NUMBER = re.compile(r"(?<![\w.])\$?\d[\d,]*(?:\.\d+)?")
BEFORE, AFTER = 300, 600


def count_word_problems(text):
    """Number of worked word problems (question cues are counted at most once per 300 characters)."""
    n, last = 0, -10**9
    for m in QUESTION.finditer(text):
        if m.start() - last < BEFORE:
            continue
        before = text[max(0, m.start() - BEFORE):m.start()]
        after = text[m.end():m.end() + AFTER]
        if len(NUMBER.findall(before)) >= 2 and CALC.search(after):
            n += 1
            last = m.start()
    return n


def word_problem(document, record=None):
    return count_word_problems(document) >= 1


def calc_not_wp(document, record=None):
    return not word_problem(document) and count_calculations(document) >= 2


def rest_not_wp(document, record=None):
    return not word_problem(document) and count_calculations(document) < 2
