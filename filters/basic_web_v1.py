"""Conservative FineWeb selection v1: English confidence and severe line repetition."""
from collections import Counter
import math

LANGUAGE_MIN = .9
REPEATED_CHARACTER_MAX = .3
MIN_REPEATED_LINE_LENGTH = 20


def rejection_reason(document, record):
    score = record['language_score']
    if not isinstance(score, (int, float)) or not math.isfinite(score) or not 0 <= score <= 1:
        raise ValueError('FineWeb language_score must be finite and between zero and one')
    if score < LANGUAGE_MIN:
        return 'language_score_below_0.9'
    # Compare stripped lines only for selection. Return the original text untouched.
    lines = [line.strip() for line in document.splitlines() if line.strip()]
    total = sum(map(len, lines))
    counts = Counter(line for line in lines if len(line) >= MIN_REPEATED_LINE_LENGTH)
    duplicated = sum((n - 1) * len(line) for line, n in counts.items())
    if total and duplicated / total > REPEATED_CHARACTER_MAX:
        return 'repeated_line_characters_above_0.3'
    return None


def keep(document, record):
    return rejection_reason(document, record) is None
