"""Shared inputs for the report scripts (achkrou, campaign 8). Committed inputs only:
experiments/report/data/outputs/*.jsonl.gz (per-problem official outputs, SOURCES.sha256 gives their origin),
experiments/records/*/ (records, reviews, ledgers), experiments/report/lineage/ and data/val/ (the validation suite)."""
import gzip
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "experiments/report"
DATA = OUT / "data"
SUBSETS = ["arithmetic", "gsm8k_easy", "python_math", "mbpp_easy"]
FAMILY = {"arithmetic": "math", "gsm8k_easy": "math", "python_math": "code", "mbpp_easy": "code"}
B = 3e18

# Key checkpoints: label -> (outputs file, description, owner, record/evidence)
CHECKPOINTS = {
    "control_vagrawal": ("Control SFT768 on the 40/20/10 base (vagrawal)", "vagrawal", "20261203-vagrawal-coverage768-01-sft-a01"),
    "control_order0999": ("Control-mixture replicate, order only (achkrou)", "achkrou", "20261210-achkrou-mixture-order0999-a01"),
    "control_ordertiny": ("Control-mixture replicate, order only (achkrou)", "achkrou", "20261210-achkrou-mixture-ordertiny-a01"),
    "pt10f1_sft_f1": ("PT10-F1 + control SFT768 (amoussi)", "amoussi", "20261210-pretraining-pt15-f1-a01"),
    "pt10f1_sft_f1r": ("PT10-F1 + control SFT768, replicate (amoussi)", "amoussi", "20261210-pretraining-pt15-f1r-a01"),
    "rl_h10x10": ("RL 1e7 math + 1e7 code on PT15-F1 (achkrou)", "achkrou", "20261210-achkrou-c4-rl-h10x10-a01"),
    "rl_m20": ("RL 2e7 math on PT15-F1 (achkrou)", "achkrou", "20261210-achkrou-c4-rl-m20-a01"),
    "rl_m20r": ("RL 2e7 math on PT15-F1, replicate = submission candidate (achkrou)", "achkrou", "20261210-achkrou-c4-rl-m20r-a01"),
    "rl_m30": ("RL 3e7 math on PT15-F1 (achkrou)", "achkrou", "20261210-achkrou-c4-rl-m30-a01"),
    "pt16d_sft": ("PT16-D (full-budget F1) + control SFT768 (amoussi)", "amoussi", "20261210-pretraining-pt16-d-a01"),
    "pt16d_rl": ("RL 2e7 math on PT16-D SFT (achkrou)", "achkrou", "20261211-achkrou-c7-rl-pt16d-a01"),
    "c5_calcmask": ("Control SFT on PT10-F1 + inline-result mask + 4x call weight (achkrou)", "achkrou", "20261210-achkrou-c5-calcmask-a01"),
    "c5_rep48": ("SFT GSM8K x4 / MBPP x8 on PT10-F1 (achkrou)", "achkrou", "20261210-achkrou-c5-rep48-a01"),
    "c5_rl-rep48m20": ("RL 2e7 math on rep48 (achkrou)", "achkrou", "20261210-achkrou-c5-rl-rep48m20-a01"),
}


def outputs(label):
    rows = [json.loads(l) for l in gzip.open(DATA / "outputs" / f"{label}.jsonl.gz", "rt")]
    assert len(rows) == 638 and len({r["id"] for r in rows}) == 638, label
    return {r["id"]: r for r in rows}


def suite():
    rows = {}
    for f in ("math_val.jsonl", "code_val.jsonl"):
        for line in (ROOT / "data/val" / f).read_text().splitlines():
            if line.strip():
                r = json.loads(line); rows[r["id"]] = r
    return rows


def scores(rows):
    """Official aggregation: subset accuracy; family = mean of its subsets; final = mean of the two families."""
    acc = {s: sum(r["correct"] for r in rows.values() if r["subset"] == s) / sum(r["subset"] == s for r in rows.values())
           for s in SUBSETS}
    fam = {f: sum(acc[s] for s in SUBSETS if FAMILY[s] == f) / 2 for f in ("math", "code")}
    return acc, fam, (fam["math"] + fam["code"]) / 2


def counts(rows):
    return {s: sum(r["correct"] for r in rows.values() if r["subset"] == s) for s in SUBSETS}


def write_json(path, obj):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1) + "\n")
