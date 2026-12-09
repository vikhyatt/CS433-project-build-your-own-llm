"""PT10-F1 FineMath selection rule (select-only; documents are never modified).

Keeps FineMath pages that contain several explicit, worked numeric calculations such as
"12 x 4 = 48", "3/4 * 20 = 15" or "$45 - $12.50 = $32.50" (motivation: Lee et al. 2023, step-by-step
arithmetic examples teach small transformers arithmetic far better than bare answers; the PT08 failure
analysis shows the model cannot add or subtract 2-3 digit numbers). Rule-based: data_flops = 0.
"""
import re

_NUM = r"\$?-?\d[\d,]*(?:\.\d+)?%?"
_OP = r"(?:[+\-*/×÷x]|\\times|\\div|\\cdot)"
CALC = re.compile(rf"(?<![\w.]){_NUM}\s*{_OP}\s*{_NUM}(?:\s*{_OP}\s*{_NUM})*\s*=\s*{_NUM}")
MIN_CALCULATIONS = 2  # sample of 1,000 FineMath-4+ pages: keeps ~15% of pages / ~19% of text


def count_calculations(text):
    return len(CALC.findall(text))


def worked_calculation(document, record=None):
    """Keep a page with at least MIN_CALCULATIONS explicit worked numeric calculations."""
    return count_calculations(document) >= MIN_CALCULATIONS


def not_worked_calculation(document, record=None):
    """Exact complement of worked_calculation, so the two FineMath sources never share a page."""
    return not worked_calculation(document, record)
