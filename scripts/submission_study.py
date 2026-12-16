"""Prepare and audit the matched GSM8K finishing comparison."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

from scripts.experiments import write_json
from scripts.pt23_gsm_filter import short_solution

ALIASES = {"short": "gsm_submission_short", "general": "gsm_submission_general"}
COMMON = ",gsm8k_full:1,mbpp_full:4,tinygsm_full:0.04"


def conversation_hash(document):
    encoded = json.dumps(document, sort_keys=True, ensure_ascii=False).encode()
    return sha256(encoded).hexdigest()


def read_rows(path):
    with path.open() as stream:
        return [json.loads(line) for line in stream]


@lru_cache(maxsize=2)
def selection(arm):
    from nanochat.common import get_base_dir

    path = Path(get_base_dir()) / "selection" / f"{arm}.json"
    return frozenset(json.loads(path.read_text()))


def keep_short(document, record):
    return conversation_hash(document) in selection("short")


def keep_general(document, record):
    return conversation_hash(document) in selection("general")


def prepare(base, tokenizer):
    full = base / "data/sft/gsm8k_full"
    train = read_rows(full / "train.jsonl")
    validation = {conversation_hash(row) for row in read_rows(full / "val.jsonl")}
    targets = Counter()
    candidates = defaultdict(list)
    short = set()
    for row in train:
        key = conversation_hash(row)
        if key in validation:
            raise ValueError("Canonical GSM8K training and validation overlap")
        tokens, _ = tokenizer.render_conversation(row, max_tokens=1025)
        bucket = len(tokens) // 64
        order = sha256(f"20261214:{key}".encode()).hexdigest()
        candidates[bucket].append((order, key))
        if short_solution(row):
            short.add(key)
            targets[bucket] += 1
    general = {key for bucket, count in targets.items() for _, key in sorted(candidates[bucket])[:count]}
    if not short or len(general) != len(short) or short == general:
        raise ValueError("Inadequate matched GSM8K selection")
    selection_dir = base / "selection"
    selection_dir.mkdir()
    for name, hashes in (("short", short), ("general", general)):
        write_json(selection_dir / f"{name}.json", sorted(hashes))
    return {"matched_count_before_alias_split": len(short), "shared_rows": len(general & short),
            "length_buckets_64_tokens": dict(sorted(targets.items()))}


def audit(base, tokenizer):
    from scripts.sft_scale_study import audit_packing

    full = base / "data/sft/gsm8k_full"
    canonical = {conversation_hash(row) for row in read_rows(full / "train.jsonl")}
    report = {}
    for arm, alias in ALIASES.items():
        directory = base / "data/sft" / alias
        train = read_rows(directory / "train.jsonl")
        val = read_rows(directory / "val.jsonl")
        hashes = {conversation_hash(row) for row in train + val}
        if hashes != selection(arm) or hashes - canonical:
            raise ValueError(f"{alias} does not reproduce its frozen canonical-training subset")
        limits = {alias: 12, "gsm8k_full": 1, "mbpp_full": 4, "tinygsm_full": 1}
        report[arm] = {"train": len(train), "alias_internal_val": len(val),
                       "train_with_one_or_two_calls": sum(short_solution(row) for row in train),
                       "packing": audit_packing(alias + ":12" + COMMON, tokenizer,
                                                horizons=(60, 120), source_shares={},
                                                coverage_limits=limits, batch_size=64)}
    if report["short"]["train"] != report["general"]["train"]:
        raise ValueError("Matched aliases differ in realized training cardinality")
    for horizon in ("60", "120"):
        shares = []
        for arm, alias in ALIASES.items():
            occupied = report[arm]["packing"][horizon]["occupied_position_shares"]
            if set(occupied) != {alias, "gsm8k_full", "mbpp_full", "tinygsm_full"}:
                raise ValueError(f"A source is missing in {arm} at step {horizon}")
            shares.append({"selection": occupied[alias], **{k: v for k,v in occupied.items() if k != alias}})
        if max(abs(shares[0][source] - shares[1][source]) for source in shares[0]) > .05:
            raise ValueError(f"Matched occupied shares differ by over five percentage points at {horizon}")
    return report


def main():
    from nanochat.common import get_base_dir
    from nanochat.tokenizer import get_tokenizer

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "audit"))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    output = (prepare if args.action == "prepare" else audit)(Path(get_base_dir()), get_tokenizer())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    write_json(args.output, output)


if __name__ == "__main__":
    main()
