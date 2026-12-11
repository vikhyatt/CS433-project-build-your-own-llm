"""Results tables for every achkrou run plus the teammate checkpoints the report compares with (rubric D).

    python -m scripts.report.tables     -> experiments/report/results_tables.md, experiments/report/data/inventory.json

Every value is read from committed records: experiments/records/<id>/{run.json, metrics/final.json, review.md,
base/*_checkpoints/<id>/meta_*.json} and experiments/report/lineage/ (amoussi's runs). Missing values print as
"not recorded". Scores: summary fractions x 100; counts = accuracy x n.
"""
import glob
import json
import re
from pathlib import Path

from scripts.report.common import ROOT, OUT, DATA, write_json

SUB = ["math/arithmetic", "math/gsm8k_easy", "code/python_math", "code/mbpp_easy"]
CAMPAIGN = [(r"20261201|20261202|20261203", "0 (early SFT, era A)"), (r"20261209-achkrou-(coverage768|warmdown|six-source|mixture-smoltalk)", "1 (SFT schedule/mixture, era B)"),
            (r"mixture|c2-", "1-2 (SFT mixture)"), (r"c4-", "4 (native RL)"), (r"c5-", "5 (calculator mask / fallback)"),
            (r"c7-", "7 (RL on full-budget base)")]
TEAM = {"20261203-vagrawal-coverage768-01-sft-a01": "experiments/report/data/outputs/control_vagrawal.jsonl.gz",
        "20261210-pretraining-pt15-f1-a01": "experiments/report/lineage/20261210-pretraining-pt15-f1-a01/final.json",
        "20261210-pretraining-pt15-f1r-a01": "experiments/report/lineage/20261210-pretraining-pt15-f1r-a01/final.json"}


def campaign(rid):
    for pat, name in CAMPAIGN:
        if re.search(pat, rid):
            return name
    return "not recorded"


def status_of(rec):
    text = (rec / "review.md").read_text() if (rec / "review.md").exists() else ""
    m = re.search(r"Status:\s*([^\n.]+)", text)
    return m.group(1).strip() if m else "not recorded"


def row_for(rec):
    rid = rec.name
    run = json.loads((rec / "run.json").read_text()) if (rec / "run.json").exists() else {}
    fin = rec / "metrics/final.json"
    s = json.loads(fin.read_text())["summary"] if fin.exists() else None
    metas = glob.glob(f"{rec}/base/*_checkpoints/{rid}/meta_*.json")
    meta = json.loads(Path(max(metas, key=lambda p: int(Path(p).stem.split("_")[1]))).read_text()) if metas else None
    sel = rec / "metrics/selected_checkpoint.json"
    sha = json.loads(sel.read_text()).get("sha256") if sel.exists() else None
    if sha is None and metas and (rec / "artifacts.json").exists():
        # the archived file hash of the final checkpoint of this attempt (artifact index written by the recorder)
        step = max(int(Path(p).stem.split("_")[1]) for p in metas)
        art = json.loads((rec / "artifacts.json").read_text())
        hit = [v for k, v in art.items() if k.endswith(f"_checkpoints/{rid}/model_{step:06d}.pt")]
        sha = (hit[0].get("sha256") if isinstance(hit[0], dict) else hit[0]) if hit else None
    arch = json.loads((rec / "archive.json").read_text()) if (rec / "archive.json").exists() else {}
    backup = Path.home() / "cs433-llm/backups" / rid
    return dict(
        archive=arch.get("uri", "not recorded"), archive_index_sha256=arch.get("artifact_index_sha256", "not recorded"),
        home_backup=str(backup) if backup.is_dir() else "none",
        branches=branches_with(f"experiments/records/{rid}/review.md"),
        id=rid, campaign=campaign(rid), commit=(run.get("commit") or "")[:7] or "not recorded",
        job=run.get("environment", {}).get("SLURM_JOB_ID", "not recorded (local or not exported)"),
        run_status=run.get("status", "not recorded"), review_status=status_of(rec),
        recipe=f"experiments/records/{rid}/recipe.json" if (rec / "recipe.json").exists() else "not recorded",
        counts={k: round(s["subsets"][k]["accuracy"] * s["subsets"][k]["n"]) for k in SUB} if s and all(k in s["subsets"] for k in SUB) else None,
        n={k: s["subsets"][k]["n"] for k in SUB} if s and all(k in s["subsets"] for k in SUB) else None,
        math=100 * s["families"]["math"] if s else None, code=100 * s["families"]["code"] if s else None,
        final=100 * s["final_score"] if s else None,
        c_total=meta["compute_ledger"]["train_flops"] if meta else None,
        step=meta and max(int(Path(p).stem.split("_")[1]) for p in metas),
        sha256=sha or "not recorded")


def fmt(v, f="{:.4f}"):
    return "not recorded" if v is None else f.format(v)


BRANCHES = ["sft/coverage768-achkrou", "sft/mixture-optimization-achkrou", "sft/arith-tool-achkrou", "rl/pt10f1-achkrou",
            "exp/calc-mask-achkrou", "pt/pt10f1-fullbudget-achkrou", "docs/report-achkrou"]


def branches_with(path):
    """achkrou branches (local refs) whose tip contains this path; '(pushed)' when origin has the same branch."""
    import subprocess
    out = []
    for b in BRANCHES:
        if subprocess.run(["git", "cat-file", "-e", f"{b}:{path}"], cwd=ROOT, capture_output=True).returncode == 0:
            pushed = subprocess.run(["git", "rev-parse", "--verify", "-q", f"origin/{b}"], cwd=ROOT, capture_output=True).returncode == 0
            out.append(b + (" (pushed)" if pushed else " (local)"))
    return out


def write_inventory(rows):
    L = ["# Inventory of achkrou experiments (generated by `python -m scripts.report.tables`; do not edit by hand)", "",
         "Status of every experiment: **awaiting independent scientific review**. `run status` is the recorder status "
         "(`executed` means the commands finished; it is not a scientific verification). Archives on scratch are not "
         "durable backups; home backups are listed where they exist. Branch list: achkrou branches whose tip holds the "
         "record (`docs/report-achkrou` consolidates all of them).", "",
         "| Attempt | Campaign | Job | Commit | Recipe | Run status | Step | Checkpoint SHA256 | Archive | Home backup | Branches |",
         "|---|---|---:|---|---|---|---:|---|---|---|---|"]
    for r in rows:
        br = "; ".join(b for b in r["branches"] if not b.startswith("docs/")) or "docs/report-achkrou only"
        L.append(f"| `{r['id']}` | {r['campaign']} | {r['job']} | `{r['commit']}` | `{r['recipe'].replace('experiments/records/', '')}` | "
                 f"{r['run_status']} | {r['step'] or '—'} | {('`' + r['sha256'][:12] + '…`') if r['sha256'] != 'not recorded' else 'not recorded'} | "
                 f"`{r['archive'].replace('file:///scratch/achkrou/cs433-llm/', 'scratch:')}` | {'yes' if r['home_backup'] != 'none' else 'no'} | {br} |")
    L += ["", "Full SHA256s, archive index hashes and backup paths: `data/inventory.json`."]
    (OUT / "inventory.md").write_text("\n".join(L) + "\n")


def main():
    rows = [row_for(Path(r)) for r in sorted(glob.glob(str(ROOT / "experiments/records/*achkrou*")))]
    write_json(DATA / "inventory.json", rows)
    write_inventory(rows)
    lines = ["# Results tables (generated by `python -m scripts.report.tables`; do not edit by hand)", "",
             "All achkrou records in `experiments/records/`. Counts Arithmetic/GSM8K/Python Math/MBPP out of 200/147/200/91 "
             "(full 638-problem official evaluation; a different n is printed when present). Campaign 0 used an older, smaller base and 85-step SFT: not comparable. "
             "Status: every experiment is awaiting independent scientific review.", "",
             "| Attempt | Campaign | Job | Commit | A/G/P/M | Math % | Code % | Final % | C_total | Step | Run status |",
             "|---|---|---:|---|---|---:|---:|---:|---:|---:|---|"]
    for r in rows:
        c = "/".join(str(r["counts"][k]) for k in SUB) if r["counts"] else "not recorded"
        if r["n"] and [r["n"][k] for k in SUB] != [200, 147, 200, 91]:
            c += " (n " + "/".join(str(r["n"][k]) for k in SUB) + ")"
        lines.append(f"| [`{r['id']}`](../records/{r['id']}/review.md) | {r['campaign']} | {r['job']} | `{r['commit']}` | {c} | "
                     f"{fmt(r['math'], '{:.2f}')} | {fmt(r['code'], '{:.2f}')} | {fmt(r['final'])} | {fmt(r['c_total'], '{:.4e}')} | "
                     f"{r['step'] or 'not recorded'} | {r['run_status']} |")
    lines += ["", "## Teammate checkpoints used as controls (from committed evidence)", "",
              "| Attempt | Owner | A/G/P/M | Final % | Source |", "|---|---|---|---:|---|"]
    from scripts.report.common import outputs, counts, scores
    for rid, label in (("20261203-vagrawal-coverage768-01-sft-a01", "control_vagrawal"), ("20261210-pretraining-pt15-f1-a01", "pt10f1_sft_f1"),
                       ("20261210-pretraining-pt15-f1r-a01", "pt10f1_sft_f1r"), ("20261210-pretraining-pt16-d-a01", "pt16d_sft")):
        rr = outputs(label); c = counts(rr)
        lines.append(f"| `{rid}` | {'vagrawal' if 'vagrawal' in rid else 'amoussi'} | {c['arithmetic']}/{c['gsm8k_easy']}/{c['python_math']}/{c['mbpp_easy']} | "
                     f"{100 * scores(rr)[2]:.4f} | `experiments/report/data/outputs/{label}.jsonl.gz` |")
    (OUT / "results_tables.md").write_text("\n".join(lines) + "\n")
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
