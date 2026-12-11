"""Optional SFT loss mask on written-out inline arithmetic results (campaign 5, achkrou).

Used by scripts/chat_sft.py only with --mask-inline-results=1. With the default (0) chat_sft never imports this
module, so default training is unchanged.

What it does: in rows of the declared sources (by default metamathqa_full and smoltalk_full), within supervised
assistant text, the tokens of a number that directly follows an arithmetic expression and "=" get loss-mask 0.
Example: in "90 * 37 = 3330" the tokens of "3330" are excluded from the loss; "=" and the following space stay
supervised, because that is the shared context where GSM8K training continues with <|python_start|>.

The training text, the token ids, the packing and the data fingerprints are unchanged: only render_conversation's
per-token loss mask is edited, after rendering. Masked positions become ignore_index targets, so they are excluded
from both the cross-entropy sum and the supervised-token count (the denominator of the mean loss and of
--tool-call-weight's normalization).

Detection works on the bytes of the supervised tokens (special tokens split segments) and maps byte spans back to
token positions. A token is masked iff it starts and ends inside the number span (if one token straddles the whole
number, that token), so a token merging a leading space with "$", or a trailing "%)", keeps its supervision. Rules (see is_arithmetic_lhs / find_result_spans):
- "=" is a plain equals sign (not ==, <=, >=, !=, =>, :=, +=, -=, *=, /=).
- Right side: optional spaces, then a number: optional "$" (or "\\$"), optional sign, digits with optional thousands
  commas and decimals, optional "/digits" fraction, optional "%"; not followed by a letter, digit or "_".
- Left side: the last clause of the line before "=" (split at : ; ? ! and ". " / ", "), cut at the previous "=".
  After mapping \\times \\cdot \\div \\frac, x/X between numbers and × ÷ − to operators and dropping words of two or
  more letters (units and narration, e.g. "4 boxes x $3.50 per box", plus "a"/"I" before a word), it must consist only of numbers, operators,
  brackets, "$", "%" and spaces, contain a digit and a binary operator, and start with a digit, bracket, "$" or a
  signed number. Any single letter left (a variable: x, y, J, k) rejects it, so algebra such as "2x + 3 = 11",
  "y = 5" and code assignments such as "x = 5" are never masked. If the piece is a bare number, a chain
  "a + b = c = d" is followed back to its expression, so both c and d are masked.
- Never masked: final-answer text ("#### N", and from "answer is" or "answer:" to the end of the line), \\boxed{...}, anything inside ``` code fences
  or inline `code`, and tokens that are not supervised.
"""
import bisect
import os
import re

DEFAULT_SOURCES = ("metamathqa_full", "smoltalk_full")

_NUMBER = re.compile(rb"(?:\\?\$)?(?:-|\xe2\x88\x92)?(?:\\?\$)?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:/\d+)?%?")
_CLAUSE_SPLIT = re.compile(rb"[\n:;?!]|[.,](?=\s)")
_LATEX_OP = re.compile(rb"\\(times|cdot|div|dfrac|tfrac|frac|left|right)(?![A-Za-z])")
_LATEX_REPL = {b"times": b" * ", b"cdot": b" * ", b"div": b" / "}
_TIMES_X = re.compile(rb"(?<=[0-9)%$/])( *)[xX](?= *[0-9($])")
_BINARY_OP = re.compile(rb"[+*/^]|[0-9)%] *- *[0-9($]")
_LHS_START = re.compile(rb"[0-9(\[{$]|- *[0-9$(]")
_BARE_NUMBER = re.compile(rb"\$?-?\$?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?")
_FINAL_LINE = re.compile(rb"####[^\n]*|(?i:answer)(?: is|:)[^\n]*")
_FENCE = re.compile(rb"```.*?(?:```|\Z)", re.S)
_INLINE_CODE = re.compile(rb"`[^`\n]+`")
_MAX_LHS = 240


def _boxed_spans(text):
    spans, start = [], text.find(b"\\boxed{")
    while start != -1:
        depth, i = 0, start + len(b"\\boxed")
        while i < len(text):
            if text[i:i + 1] == b"{":
                depth += 1
            elif text[i:i + 1] == b"}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        spans.append((start, i + 1))
        start = text.find(b"\\boxed{", i + 1)
    return spans


def excluded_spans(text):
    """Sorted, possibly overlapping (start, end) byte spans where nothing is masked."""
    spans = [m.span() for m in _FINAL_LINE.finditer(text)]
    spans += [m.span() for m in _FENCE.finditer(text)]
    spans += [m.span() for m in _INLINE_CODE.finditer(text)]
    spans += _boxed_spans(text)
    return sorted(spans)


def _inside(spans, a, b):
    """True if [a, b) intersects any span."""
    return any(s < b and a < e for s, e in spans)


def normalize_lhs(segment):
    """An arithmetic expression from one left-side segment, or None if it holds a variable or a foreign symbol.

    LaTeX \\times/\\cdot/\\div become * * /, \\frac{a}{b} becomes {a}/{b}; x/X between numbers becomes *;
    words of two or more letters (units, narration such as "boxes", "per", "ounces") are dropped. Any remaining
    single letter (a variable such as x, J or k), unknown LaTeX command or other symbol rejects the segment."""
    s = segment.replace(b"\\$", b"$").replace(b"\xc3\x97", b"*").replace(b"\xc3\xb7", b"/")
    s = s.replace(b"\xe2\x88\x92", b"-")
    s = _LATEX_OP.sub(lambda m: _LATEX_REPL.get(m.group(1), b" "), s).replace(b"}{", b"}/{")
    if b"\\" in s:
        return None
    s = re.sub(rb"(?<![A-Za-z0-9])[aAI](?= +[A-Za-z]{2,})", b" ", s)  # articles/"I" before a word: "a total of"
    s = re.sub(rb"[A-Za-z]{2,}", b" ", s)
    s = _TIMES_X.sub(lambda m: m.group(1) + b"*", s)
    if re.search(rb"[^0-9.,+\-*/^()\[\]{}$% \t]", s):
        return None  # single-letter variable, underscore, quote, unicode symbol, ...
    return s.strip()


def _valid(expr):
    return bool(expr) and re.search(rb"[0-9]", expr) and _BINARY_OP.search(expr) and _LHS_START.match(expr)


def is_arithmetic_lhs(line_prefix):
    """The arithmetic left side of an "=" whose preceding line text is line_prefix, or None.

    The left side is the last clause (split at newline, : ; ? ! and ". " / ", ") cut at the previous "=". If that
    piece is a bare number, the chain "a + b = c = d" is followed back to the expression that produced it."""
    clause = _CLAUSE_SPLIT.split(line_prefix[-_MAX_LHS:])[-1]
    segments = clause.split(b"=")
    expr = normalize_lhs(segments[-1])
    if expr is None:
        return None
    if _valid(expr):
        return expr
    if not _BARE_NUMBER.fullmatch(expr):
        return None
    for segment in reversed(segments[:-1]):
        prior = normalize_lhs(segment)
        if prior is None:
            return None
        if _valid(prior):
            return prior
        if not _BARE_NUMBER.fullmatch(prior):
            return None
    return None


def find_result_spans(text, stats=None):
    """(start, end) byte spans of inline results to mask in one supervised text segment.

    stats (optional dict) counts arithmetic results skipped only because they lie in an excluded span."""
    if b"=" not in text:
        return []
    excluded = excluded_spans(text)
    spans = []
    for eq in re.finditer(rb"=", text):
        p = eq.start()
        prev, nxt = text[p - 1:p], text[p + 1:p + 2]
        if prev in (b"=", b"<", b">", b"!", b":", b"+", b"-", b"*", b"/") or nxt in (b"=", b">"):
            continue
        q = p + 1
        while text[q:q + 1] in (b" ", b"\t"):
            q += 1
        num = _NUMBER.match(text, q)
        if not num:
            continue
        a, b = num.span()
        after = text[b:b + 1]
        if after and (after.isalnum() or after == b"_"):
            continue
        if text[b - 1:b] == b".":  # never end on a bare decimal point
            continue
        line_start = text.rfind(b"\n", 0, p) + 1
        if is_arithmetic_lhs(text[line_start:p]) is None:
            continue
        if _inside(excluded, p, b):
            if stats is not None:
                stats["excluded_results"] = stats.get("excluded_results", 0) + 1
                line_end = text.find(b"\n", b)
                stats.setdefault("excluded_examples", []).append(text[line_start:len(text) if line_end < 0 else line_end])
            continue
        spans.append((a, b))
    return spans


class InlineResultMasker:
    """Callable used by chat_sft's train loader: (dataset, index, ids, mask) -> mask with inline results masked."""

    def __init__(self, tokenizer, sources=DEFAULT_SOURCES):
        self.sources = frozenset(sources)
        self.token_bytes = [tokenizer.decode_single_token_bytes(i) for i in range(tokenizer.get_vocab_size())]
        self.special = set()
        for name in ("<|bos|>", "<|user_start|>", "<|user_end|>", "<|assistant_start|>", "<|assistant_end|>",
                     "<|python_start|>", "<|python_end|>", "<|output_start|>", "<|output_end|>"):
            try:
                self.special.add(tokenizer.encode_special(name))
            except Exception:
                pass
        self._source_cache = {}

    def source_of(self, dataset, index):
        """Source name (data/sft/<name>/train.jsonl directory) of dataset[index] for a registry TaskMixture."""
        position = int(dataset.order[index])
        j = int(bisect.bisect_right(dataset.starts, position)) - 1
        task = dataset.tasks[j]
        key = id(task)
        if key not in self._source_cache:
            inner = getattr(task, "task", task)  # TaskView wraps a CustomJSON
            self._source_cache[key] = os.path.basename(os.path.dirname(inner.filepath))
        return self._source_cache[key]

    def segments(self, ids, mask):
        """Maximal runs of supervised, non-special token positions."""
        run = []
        for i, (t, m) in enumerate(zip(ids, mask)):
            if m and t not in self.special:
                run.append(i)
            elif run:
                yield run
                run = []
        if run:
            yield run

    def mask_positions(self, ids, mask):
        """Token positions to mask (sorted list) and their result spans, for one rendered conversation."""
        positions, found = [], []
        for run in self.segments(ids, mask):
            pieces = [self.token_bytes[ids[i]] for i in run]
            text = b"".join(pieces)
            if b"=" not in text:
                continue
            spans = find_result_spans(text)
            if not spans:
                continue
            starts, offset = [], 0
            for piece in pieces:
                starts.append(offset)
                offset += len(piece)
            for a, b in spans:
                first = bisect.bisect_left(starts, a)
                last = bisect.bisect_left(starts, b)
                # tokens that start inside the span and end inside it; a trailing token such as "%)" that
                # straddles the end keeps its supervision (unless it is the only token of the number)
                inside = [k for k in range(first, last) if len(pieces[k])]
                chosen = [run[k] for k in inside if starts[k] + len(pieces[k]) <= b] or [run[k] for k in inside[:1]]
                positions.extend(chosen)
                found.append((text, a, b, chosen))
        return sorted(set(positions)), found

    def apply(self, ids, mask):
        positions, _ = self.mask_positions(ids, mask)
        if not positions:
            return mask
        mask = list(mask)
        for i in positions:
            mask[i] = 0
        return mask

    def __call__(self, dataset, index, ids, mask):
        if self.source_of(dataset, index) not in self.sources:
            return mask
        return self.apply(ids, mask)
