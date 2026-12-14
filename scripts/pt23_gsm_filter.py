"""PT23 selection rules for GSM8K (select-only; conversations are never modified; rule-based, data_flops 0).

Motivation (PT21 raw answers, arm hi): an arithmetic answer with a calculator call is right 92% of the time at step 60
(57/62), without one 21% (29/138). Calls are rare on subtraction (4/70), and with more training the model adds extra
steps after a correct result (19 of 79 answers with a call wrong at step 120). Short GSM8K solutions show "compute once,
then stop"; solutions with a subtraction call show the call after "a - b =".
"""
import re

SUBTRACTION = re.compile(r"^\s*[\d.,]+\s*-\s*[\d.,]+\s*$")


def calculator_calls(conversation):
    """The expressions of the calculator calls of the assistant's answer."""
    content = conversation["messages"][-1]["content"]
    return [] if isinstance(content, str) else [p["text"] for p in content if p.get("type") == "python"]


def short_solution(conversation, record=None):
    """Keep solutions with one or two calculator calls."""
    return 1 <= len(calculator_calls(conversation)) <= 2


def short_subtraction(conversation, record=None):
    """Keep solutions with one to three calculator calls, at least one of them a plain 'a - b'."""
    calls = calculator_calls(conversation)
    return 1 <= len(calls) <= 3 and any(SUBTRACTION.match(c) for c in calls)
