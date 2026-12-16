"""PT26 selection rule for TinyGSM (select-only; conversations are never modified; rule-based, data_flops 0).

Motivation (PT25 arm short, F1, raw answers): 49 of the 64 wrong python_math answers are on two kinds of stories,
"start unknown" (had some, lost or got N, now M: how many at first?) and "change unknown" (had N, some moved, now M: how
many moved?), mostly the right numbers with + and - swapped. TinyGSM (written by a model) has few such stories, and part
of their solutions make the same mistake. This rule keeps a story only if a simple reading of the text (each amount is
gained or lost, according to the verb of its clause) gives the same answer as its program.

The rule only reads the text and evaluates the program's plain + and - (no exec, no model, no validation data).
"""
import ast
import re

WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
NUMBER = re.compile(r"\$?\d[\d,]*(?:\.\d+)?|\b(?:" + "|".join(WORDS) + r")\b", re.I)
# anything that makes the story more than adding and taking away
COMPLEX = re.compile(r"%|\d/\d|\d-\w|\b(?:percent|half|halves|thirds?|quarters?|fourth|fifth|sixth|tenth|twice|doubled?|triple[ds]?|times|each|"
                     r"every|per|average|equal|equally|evenly|dozens?|than|as many|as much)\b", re.I)
START = re.compile(r"\b(?:initially|originally|at first|at the start|(?:in|at) the beginning|to begin with|to start with|"
                   r"start(?:ed)? (?:out )?with|beg[iua]n with|before)\b", re.I)
END = re.compile(r"\b(?:now|left|remain(?:s|ed|ing)?|end(?:s|ed)? up|still)\b", re.I)
ASK = re.compile(r"\bhow (?:many|much)\b", re.I)
SOME = re.compile(r"\b(?:some|a few)\b", re.I)
MOVED = re.compile(r"\bdid\b(?!.*\b(?:have|has|had|owe|make|bake)\b)", re.I)  # asks for the amount that moved, not for a stock
LOSS = re.compile(r"\b(?:giv(?:es?|en|ing)|gave|los(?:es?|t|ing)|eat(?:s|en|ing)?|ate|sells?|sold|selling|spen(?:ds?|t|ding)|donat(?:e[sd]?|ing)|"
                  r"us(?:e[sd]|ing)|broke|breaks?|threw|throws?|removed?|takes?|took|taken|lends?|lent|drop(?:s|ped)|paid|pays|shared?|popped|"
                  r"flew|costs?|withdrew|withdrawing|shelves|stocks|organizes|dispenses|sorts|puts away|left)\b", re.I)
GAIN = re.compile(r"\b(?:buys?|bought|finds?|found|receive[sd]?|gets?|got|w[io]ns?|earn(?:s|ed)?|collect(?:s|ed)?|add(?:s|ed)?|"
                  r"pick(?:s|ed)|bak(?:es?|ed)|made|makes|joined|arrived?|came|entered|deposit(?:s|ed)|more)\b", re.I)
GIVEN = re.compile(r"\b(?:gives?|gave|giving) (?:him|her|them|me)\b", re.I)
CLAUSE = re.compile(r"(?<=[.?!;])\s+|,\s+(?:and |but |then |so )?|\s+(?:and|but|then|while|so)\s+", re.I)


def numbers(text):
    """The numbers of a text, in order ('$1,200' -> 1200, 'three' -> 3)."""
    out = []
    for m in NUMBER.findall(text):
        out.append(float(WORDS[m.lower()]) if m.lower() in WORDS else float(m.replace("$", "").replace(",", "")))
    return out


def program_result(code):
    """Value returned by a program that only uses numbers, + and -; None for any other program."""
    try:
        functions = [n for n in ast.parse(code).body if isinstance(n, ast.FunctionDef)]
    except (SyntaxError, ValueError):
        return None
    if len(functions) != 1:
        return None
    env = {}

    def value(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return float(node.value)
        if isinstance(node, ast.Name) and node.id in env:
            return env[node.id]
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)):
            left, right = value(node.left), value(node.right)
            return left + right if isinstance(node.op, ast.Add) else left - right
        raise ValueError("not plain arithmetic")

    try:
        for node in functions[0].body:
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                continue  # docstring
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                env[node.targets[0].id] = value(node.value)
            elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name):
                env[node.target.id] = value(ast.BinOp(left=node.target, op=node.op, right=node.value))
            elif isinstance(node, ast.Return) and node.value is not None:
                return value(node.value)
            else:
                return None
    except ValueError:
        return None
    return None


def direction(clause):
    """+1 if the clause describes a gain, -1 a loss, 0 if unclear."""
    if GIVEN.search(clause):
        return 1
    gain, loss = bool(GAIN.search(clause)), bool(LOSS.search(clause))
    return 0 if gain == loss else (1 if gain else -1)


def story_kind(question):
    """(kind, expected answer) of an adding / taking-away story whose start or one change is unknown, or (None, None)."""
    sentences = [s for s in re.split(r"(?<=[.?!])\s+", question.strip()) if s]
    if len(sentences) < 2 or COMPLEX.search(question) or not ASK.search(sentences[-1]) or numbers(sentences[-1]):
        return None, None
    story, ask = " ".join(sentences[:-1]), sentences[-1]
    amounts, verb = [], 0  # (amount, direction, clause); a clause without its own verb inherits the previous direction
    for clause in CLAUSE.split(story):
        found = numbers(clause)
        verb = direction(clause) or (verb if not (GAIN.search(clause) or LOSS.search(clause)) else 0)
        if len(found) > 1:
            return None, None
        if found:
            amounts.append((found[0], verb, clause))
    if not 2 <= len(amounts) <= 6 or not END.search(amounts[-1][2]):
        return None, None  # the last amount must be the final one
    final = amounts[-1][0]
    if START.search(ask):
        moves = amounts[:-1]
        if any(sign == 0 for _, sign, _ in moves):
            return None, None
        return "start", final - sum(x * sign for x, sign, _ in moves)
    if SOME.search(story) and MOVED.search(ask):
        moves = amounts[1:-1]
        if any(sign == 0 for _, sign, _ in moves):
            return None, None
        return "change", abs(amounts[0][0] + sum(x * sign for x, sign, _ in moves) - final)
    return None, None


def unknown_start_or_change(conversation, record=None):
    """Keep 'start unknown' / 'change unknown' stories whose program gives the answer read from the text."""
    user, answer = (m["content"] for m in conversation["messages"][-2:])
    if not isinstance(user, str) or not isinstance(answer, str):
        return False
    kind, expected = story_kind(user.split("\n", 1)[-1])  # the first line is the fixed instruction
    if kind is None or expected <= 0:
        return False
    code = re.fullmatch(r"```python\n(.*)\n```", answer, re.S)
    result = program_result(code.group(1)) if code else None
    return result is not None and abs(result - expected) < 1e-6
