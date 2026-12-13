"""PT19-E2 SFT selection rule for MetaMathQA (select-only; conversations are never modified; rule-based, data_flops 0).

multidigit_arith keeps a conversation if its assistant answer contains at least one CORRECT multi-digit calculation
and no incorrect one. A calculation is a written chain "a op b [op c ...] = r" with op in + - * x × (e.g.
"$25 + $15.20 + $6.80 = $47", "16 * 47 = 752"); it is checked by a program. Multi-digit means: addition/subtraction
with an operand or result >= 100, or multiplication with two operands >= 10. Division and expressions with
parentheses are ignored (neither counted nor rejected).

Motivation (PT13/F1 audits): MetaMathQA is the SFT source that carries arithmetic (removing it cost ~10 points,
arithmetic 37 -> 14-16/200), while 3-digit addition/subtraction stays at 0/68 in R0 and is the largest arithmetic
failure bucket. Upweighting verified multi-digit worked answers targets exactly that bucket.
"""
import re

NUM = r"\$?\d[\d,]*(?:\.\d+)?"
CHAIN = re.compile(rf"(?<![\w.,(/^$])({NUM}(?:\s*[-+*x×]\s*{NUM})+)\s*=\s*({NUM})(?![\d,]*\d)(?![.,]?\d)(?![A-Za-z(])(?!\s*[-+*/^(x×]\s*[\w$(])(?!\s*%)")
PRE_OPERATOR = re.compile(r"([-+*/×=^(]|(?<![A-Za-z])[A-Za-z])\s*$")  # an operator or a one-letter variable
TOKEN = re.compile(rf"{NUM}|[-+*x×]")


def _num(s):
    return float(s.replace("$", "").replace(",", ""))


def _evaluate(expr):
    """Left-to-right with * before +/- (standard precedence). Returns (value, ops, operands)."""
    toks = TOKEN.findall(expr)
    vals, ops = [_num(toks[0])], []
    for op, v in zip(toks[1::2], toks[2::2]):
        ops.append("*" if op in "*x×" else op)
        vals.append(_num(v))
    terms, signs = [vals[0]], []
    for op, v in zip(ops, vals[1:]):
        if op == "*":
            terms[-1] *= v
        else:
            signs.append(op)
            terms.append(v)
    total = terms[0]
    for s, t in zip(signs, terms[1:]):
        total = total + t if s == "+" else total - t
    return total, ops, vals


def calculations(text):
    """[(correct, multidigit)] for every checkable chain in text."""
    out = []
    for m in CHAIN.finditer(text):
        if PRE_OPERATOR.search(text[max(0, m.start() - 4):m.start()]):
            continue  # the chain continues an expression to its left (e.g. "x + 12 - 12 = ..."): not checkable alone
        try:
            value, ops, vals = _evaluate(m.group(1))
            result = _num(m.group(2))
        except (ValueError, IndexError):
            continue
        correct = abs(value - result) <= 1e-6 * max(1.0, abs(result))
        addsub = any(o in "+-" for o in ops) and max(vals + [abs(result)]) >= 100
        mult = any(o == "*" for o in ops) and sum(v >= 10 for v in vals) >= 2
        out.append((correct, addsub or mult))
    return out


def multidigit_arith(document, record=None):
    """Standard pipeline filter hook: keep conversations with >= 1 correct multi-digit calculation and no wrong one."""
    text = "\n".join(m["content"] for m in document["messages"] if m["role"] == "assistant" and isinstance(m["content"], str))
    calcs = calculations(text)
    return bool(calcs) and all(c for c, _ in calcs) and any(c and md for c, md in calcs)
