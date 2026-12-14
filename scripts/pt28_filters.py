"""PT28 selection rules for the finishing stage (select-only; conversations are never modified; rule-based, data_flops 0).

mbpp_clean: the tokenizer has no multi-space token, so a model must count the spaces of an indentation one by one. MBPP
programs start their body with 1, 2, 3, 4, 5, 6, 8 or 9 spaces or a tab. After RL, 17 of the 91 MBPP answers of PT25
`short` (F1) never stop printing spaces. This rule keeps the programs indented by multiples of four spaces only.

one_call: 16 of the 33 wrong arithmetic answers of the same model compute the right result, then add another step. This
rule keeps the GSM8K solutions with one calculator call whose output is the final answer ("compute once, then stop").
"""
import re


def clean_indentation(code):
    """True if no tab is used, every line starts with 0, 4, 8, 12 or 16 spaces, and no long run of spaces is inside a line."""
    if "\t" in code or re.search(r"\S {5,}", code):
        return False
    depths = [len(line) - len(line.lstrip(" ")) for line in code.split("\n") if line.strip()]
    return all(d % 4 == 0 and d <= 16 for d in depths)


def mbpp_clean(conversation, record=None):
    answer = conversation["messages"][-1]["content"]
    block = re.fullmatch(r"```python\n(.*)\n```", answer, re.S) if isinstance(answer, str) else None
    return block is not None and clean_indentation(block.group(1))


def number(text):
    try:
        return float(text.strip().replace(",", "").replace("$", ""))
    except ValueError:
        return None


def one_call(conversation, record=None):
    content = conversation["messages"][-1]["content"]
    if isinstance(content, str) or sum(p.get("type") == "python" for p in content) != 1:
        return False
    outputs = [number(p["text"]) for p in content if p.get("type") == "python_output"]
    final = number(content[-1]["text"].split("####")[-1]) if "####" in content[-1]["text"] else None
    return len(outputs) == 1 and None not in (outputs[0], final) and abs(outputs[0] - final) < 1e-6
