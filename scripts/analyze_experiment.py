"""Audit a full official evaluation and generate an evidence-based handoff report."""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
from scripts.experiments import ROOT, digest, verify


def audit(result, outputs, suite):
    expected = {x["id"]: x for x in suite}
    by_id = {x["id"]: x for x in outputs}
    if len(expected) != len(suite) or len(by_id) != len(outputs) or set(by_id) != set(expected):
        raise ValueError("Missing, extra or duplicate problem IDs")
    counts, wins = Counter(), Counter()
    diagnostics = defaultdict(Counter)
    for row in outputs:
        item = expected[row["id"]]
        if (row["family"], row["subset"]) != (item["family"], item["subset"]) or type(row["correct"]) is not bool:
            raise ValueError("Problem group or correctness schema differs from official suite")
        key = f"{row['family']}/{row['subset']}"
        counts[key] += 1
        wins[key] += row["correct"]
        if not row["correct"]:
            text = row["output"]
            diagnostics[key]["incorrect"] += 1
            diagnostics[key]["empty_output"] += not text.strip()
            diagnostics[key]["missing_extracted_answer"] += row.get("extracted") is None or row.get("extracted") == ""
            diagnostics[key]["over_allowance"] += bool(row.get("over_allowance"))
            if row["family"] == "math":
                diagnostics[key]["no_hash_answer_marker"] += "####" not in text
            else:
                diagnostics[key]["no_code_fence"] += "```" not in text
    summary = result["summary"]
    if summary["num_problems"] != len(suite) or set(summary["subsets"]) != set(counts):
        raise ValueError("Aggregate evaluation has missing subsets or wrong problem count")
    for key, n in counts.items():
        if summary["subsets"][key]["n"] != n or not math.isclose(summary["subsets"][key]["accuracy"], wins[key] / n, abs_tol=1e-12):
            raise ValueError(f"Aggregate accuracy/count mismatch: {key}")
    families = {f: sum(wins[k] / counts[k] for k in counts if k.startswith(f + "/")) /
                sum(k.startswith(f + "/") for k in counts) for f in ("math", "code")}
    for f, score in families.items():
        if not math.isclose(summary["families"][f], score, abs_tol=1e-12):
            raise ValueError("Family score differs from unweighted subset mean")
    if not math.isclose(summary["final_score"], sum(families.values()) / 2, abs_tol=1e-12):
        raise ValueError("Final score differs from equal family mean")
    return counts, wins, diagnostics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir")
    parser.add_argument("--output", required=True, help="Write outside the sealed raw attempt")
    args = parser.parse_args()
    run_dir = Path(args.run_dir).resolve()
    target = Path(args.output).resolve()
    if target == run_dir or run_dir in target.parents:
        raise ValueError("Do not modify a sealed raw archive")
    verify(run_dir)
    record = json.loads((run_dir / "run.json").read_text())
    if record["status"] != "executed":
        raise ValueError("Cannot claim a completed result from an unsuccessful attempt")
    result = json.loads((run_dir / "metrics/final.json").read_text())
    outputs = [json.loads(line) for line in (run_dir / "metrics/final_outputs.jsonl").read_text().splitlines()]
    source_hashes = json.loads((run_dir / "source_hashes.json").read_text())
    suite = []
    for path in sorted((ROOT / "data/val").glob("*.jsonl")):
        if source_hashes.get(path.relative_to(ROOT).as_posix()) != digest(path):
            raise ValueError("Analysis suite differs from the training/evaluation source snapshot")
        suite.extend(json.loads(line) for line in path.read_text().splitlines() if line.strip())
    counts, wins, diagnostics = audit(result, outputs, suite)
    if len(suite) != 638:
        raise ValueError("Expected the official 638-problem validation suite")
    budget = result["budget"]
    terms = [budget[k] for k in ("pretrain_flops", "sft_flops", "rl_flops")]
    if not all(math.isfinite(v) and v >= 0 for v in terms) or not math.isclose(sum(terms), budget["total_flops"], rel_tol=1e-10):
        raise ValueError("Invalid budget accounting")
    if not budget["within_budget"] or budget["total_flops"] > 3e18:
        raise ValueError("Result exceeds the nominal team budget")
    metas = list((run_dir / "base/chatsft_checkpoints" / record["id"]).glob("meta_*.json"))
    if not metas:
        raise ValueError("No selected SFT checkpoint metadata")
    meta_path = max(metas, key=lambda p: int(p.stem.split("_")[1]))
    meta = json.loads(meta_path.read_text())
    if not math.isclose(meta["compute_ledger"]["train_flops"], budget["total_flops"], rel_tol=1e-10):
        raise ValueError("Evaluation budget differs from selected checkpoint lineage")
    model = meta_path.with_name(meta_path.name.replace("meta_", "model_").replace(".json", ".pt"))
    lines = [f"# Analysis: {record['id']}", "", "Mechanical integrity/score audit passed. Independent scientific review: pending.",
             "", f"Commit: `{record['commit']}`. Final score: **{100 * result['summary']['final_score']:.3f}%**.",
             f"Selected SFT step: {meta['step']}; model SHA256: `{digest(model)}`.", "",
             "| Subset | Correct / n | Accuracy (%) |", "| --- | --- | --- |"]
    for key in sorted(counts):
        lines.append(f"| {key} | {wins[key]} / {counts[key]} | {100*wins[key]/counts[key]:.3f} |")
    lines += ["", "| Budget term | FLOPs |", "| --- | --- |"]
    for key in ("pretrain_flops", "sft_flops", "rl_flops", "total_flops", "data_flops"):
        lines.append(f"| {key} | {budget[key]:.6e} |")
    lines += ["", "## Error indicators", "",
              "These counts describe solver-normalized saved outputs, not raw generations. The official solver extracts code (removing fences) and normally reduces math to a final answer; absent fences and missing reasoning cannot diagnose generation formatting or reasoning quality. Missing extracted answers remain observable.", ""]
    for key in sorted(diagnostics):
        lines.append(f"- {key}: " + ", ".join(f"{k}={v}" for k,v in diagnostics[key].items()))
    lines += ["", "## Next decision", "",
              "1. Inspect representative incorrect outputs alongside the saved extracted answers. Separate wrong reasoning, incomplete generation, invalid code and formatting symptoms; do not infer a need for more math/code data from accuracy alone.",
              "2. Inspect pretraining validation loss and per-source epoch counters in `logs/pretrain.log`. One endpoint cannot establish saturation.",
              "3. Compare the predeclared 2x-exposure experiment with this baseline at identical evaluation and SFT settings. It changes training duration and compute; it does not measure a data-quality gain at equal compute.",
              "4. Use both results to choose the next fixed-token data-mixture comparison. Keep SFT fixed for this data study.", ""]
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("x") as f:
        f.write("\n".join(lines))
    print(target)


if __name__ == "__main__":
    main()
