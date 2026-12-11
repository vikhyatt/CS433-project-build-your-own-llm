"""Compare a from-scratch rerun of runs/experiment.sh with the executed submission lineage (campaign 8, section 6).

    python -m scripts.report.compare_rerun --dir /scratch/$USER/cs433-llm/repro/<attempt> [--out experiments/report/data/rerun_<attempt>.json]

Checks (a FAIL in any of them is a hard stop; nothing is tuned to pass):
  1. data fingerprints: every rerun manifest (base/data/<name>/ for pretraining, base/data/<kind>/<name>/ for sft/rl) has the fingerprint and counts of
     the committed lineage manifest (experiments/report/lineage/manifests/<kind>/<name>/manifest.json): exact;
  2. tokenizer: tokenizer.pkl / token_bytes.pt SHA256 equal the PT10-F1 originals (hashes recorded below);
  3. ledger: per-stage FLOPs of the rerun's final RL checkpoint vs the candidate's meta_000418.json: pretraining and
     SFT within 1e-6 relative (deterministic token counts), RL within 1% (sampled tokens vary);
  4. score: rerun official outputs vs the candidate's (paired bootstrap, 10k, seed 0): reproduced if the 95% CI of the
     difference contains 0;
  5. no collapse: Python Math accuracy within 3 binomial SEs of the candidate's, and no subset below that bound;
  6. packaging: experiment.log contains "status: OK, within budget" from evaluate --submission and no WARNING line other
     than the Flash-Attention-3 fallback notice.
"""
import argparse
import gzip
import hashlib
import json
import math
import random
from pathlib import Path

from scripts.report.common import ROOT, SUBSETS, outputs, scores, counts, write_json
from scripts.report.noise import binomial_se, paired_bootstrap

LINEAGE = ROOT / "experiments/report/lineage/manifests"
CANDIDATE_META = ROOT / "experiments/records/20261210-achkrou-c4-rl-m20r-a01/base/chatrl_checkpoints/20261210-achkrou-c4-rl-m20r-a01/meta_000418.json"
# sha256sum of /scratch/amoussi/cs433-llm/attempts/20261209-pretraining-pt10-f1-a01/base/tokenizer/* (read 2026-12-11)
TOKENIZER = {"tokenizer.pkl": "38d623aecdf3741068dc96b41bb5c0bac837d480b99cb2c14268a7b0ce90e459",
             "token_bytes.pt": "39a41bced1efd7f665e37c213136951d540daf04b0300e1387d85881fa85b996"}
STAGE_TOL = {"base_train": 1e-6, "sft": 1e-6, "rl": 1e-2}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--rl-tag", default="d12_f1_rl")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    d = Path(args.dir)
    res = dict(dir=str(d), checks={})

    fp = {}
    for lin in sorted(LINEAGE.glob("*/*/manifest.json")):
        kind, name = lin.parts[-3], lin.parts[-2]
        # prepare_data writes pretraining sources to base/data/<name>/ and SFT/RL sources to base/data/<kind>/<name>/;
        # the committed lineage copies group pretraining sources under pretrain/ only for readability.
        new = d / "base/data" / (name if kind == "pretrain" else f"{kind}/{name}") / "manifest.json"
        a = json.loads(lin.read_text())
        if not new.exists():
            fp[f"{kind}/{name}"] = dict(ok=False, why="missing in rerun"); continue
        b = json.loads(new.read_text())
        fp[f"{kind}/{name}"] = dict(ok=a["fingerprint"] == b["fingerprint"] and a["counts"] == b["counts"],
                                    lineage=a["fingerprint"], rerun=b["fingerprint"], counts_equal=a["counts"] == b["counts"])
    res["checks"]["fingerprints"] = dict(ok=all(v["ok"] for v in fp.values()), sources=fp)

    tok = {f: dict(expected=h, rerun=sha256(d / "base/tokenizer" / f) if (d / "base/tokenizer" / f).exists() else None)
           for f, h in TOKENIZER.items()}
    res["checks"]["tokenizer"] = dict(ok=all(v["expected"] == v["rerun"] for v in tok.values()), files=tok)

    metas = sorted((d / "base/chatrl_checkpoints" / args.rl_tag).glob("meta_*.json"))
    if metas:
        new_led = json.loads(metas[-1].read_text())["compute_ledger"]
        old_led = json.loads(CANDIDATE_META.read_text())["compute_ledger"]
        stages = []
        for o, n in zip(old_led["stages"], new_led["stages"]):
            rel = abs(n["flops"] - o["flops"]) / o["flops"]
            stages.append(dict(stage=o["stage"], candidate=o["flops"], rerun=n["flops"], rel_diff=rel,
                               ok=o["stage"] == n["stage"] and rel <= STAGE_TOL[o["stage"]]))
        ok = len(old_led["stages"]) == len(new_led["stages"]) and all(s["ok"] for s in stages) and new_led["train_flops"] < 3e18
        res["checks"]["ledger"] = dict(ok=ok, stages=stages, rerun_total=new_led["train_flops"], candidate_total=old_led["train_flops"],
                                       rerun_step=int(metas[-1].stem.split("_")[1]))
    else:
        res["checks"]["ledger"] = dict(ok=False, why="no RL checkpoint metadata")

    out_file = d / "evidence" / f"{args.rl_tag}_outputs.jsonl"
    if out_file.exists():
        rows = {json.loads(l)["id"]: json.loads(l) for l in out_file.read_text().splitlines() if l.strip()}
        cand = outputs("rl_m20r")
        boot = paired_bootstrap(cand, rows, random.Random(0))
        acc_c, _, fin_c = scores(cand); acc_r, fam_r, fin_r = scores(rows)
        se_c = binomial_se(cand)
        res["checks"]["score"] = dict(ok=boot["ci95"][0] <= 0 <= boot["ci95"][1], candidate=100 * fin_c, rerun=100 * fin_r,
                                      rerun_counts=counts(rows), candidate_counts=counts(cand), **boot)
        low = {s: 100 * acc_c[s] - 3 * se_c["subsets"][s] for s in SUBSETS}
        res["checks"]["no_collapse"] = dict(ok=all(100 * acc_r[s] >= low[s] for s in SUBSETS),
                                            rerun_accuracy={s: 100 * acc_r[s] for s in SUBSETS}, lower_bound_3se=low)
    else:
        res["checks"]["score"] = res["checks"]["no_collapse"] = dict(ok=False, why=f"missing {out_file}")

    log = (d / "logs/experiment.log").read_text(errors="replace") if (d / "logs/experiment.log").exists() else ""
    # packaging/data warnings of make_submission / evaluate --submission ("WARNING data", "WARNING runner", empty ledger);
    # the Flash-Attention-3 fallback notice is hardware information (no FA3 on L40S; present in the original runs too)
    warn = [l for l in log.splitlines() if "WARNING" in l and "Flash Attention 3" not in l and "without FA3" not in l]
    res["checks"]["packaging"] = dict(ok="status: OK, within budget" in log and not warn,
                                      status_line=next((l for l in log.splitlines() if "status:" in l), None), warnings=warn[:20])
    res["ok"] = all(c["ok"] for c in res["checks"].values())
    if args.out:
        write_json(args.out, res)
    for k, c in res["checks"].items():
        print(f"{k:12s} {'PASS' if c['ok'] else 'FAIL'}", {kk: vv for kk, vv in c.items() if kk in ("why", "rerun", "candidate", "ci95", "status_line", "rerun_total")})
    print("ALL PASS" if res["ok"] else "SOME CHECK FAILED")


if __name__ == "__main__":
    main()
