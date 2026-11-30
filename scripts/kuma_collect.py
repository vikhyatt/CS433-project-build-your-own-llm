"""Export a finished baseline pipeline and update the data contributor's evidence trail."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from scripts.experiments import ROOT, SLUG, digest, export, verify


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pipeline-id", required=True)
    p.add_argument("--output-root", required=True)
    p.add_argument("--archive-root", required=True)
    p.add_argument("--prepared-run-id", help="Reuse an earlier recorded preparation attempt")
    args = p.parse_args()
    prepared_id = args.prepared_run_id or f"{args.pipeline_id}-prep-a01"
    if not SLUG.fullmatch(prepared_id):
        raise ValueError("Invalid preparation ID")
    if not SLUG.fullmatch(args.pipeline_id):
        raise ValueError("Invalid pipeline ID")
    for phase in ("smoke", "prep", "baseline"):
        run_id = prepared_id if phase == "prep" else f"{args.pipeline_id}-{phase}-a01"
        run_dir = Path(args.output_root).resolve() / run_id
        archive = Path(args.archive_root).resolve() / run_id
        verify(archive)
        if digest(archive / "artifacts.json") != digest(run_dir / "artifacts.json"):
            raise ValueError("Home archive does not match the scratch attempt")
        existing = ROOT / "experiments/records" / run_id
        if existing.exists():
            if digest(existing / "artifacts.json") != digest(archive / "artifacts.json"):
                raise ValueError("Existing compact record differs from the retained archive")
        else:
            export(argparse.Namespace(run_dir=str(run_dir), uri=archive.as_uri()))
    run_id = f"{args.pipeline_id}-baseline-a01"
    run_dir = Path(args.output_root).resolve() / run_id
    review = ROOT / "experiments/records" / run_id
    subprocess.run([sys.executable, "-m", "scripts.analyze_experiment", str(run_dir),
                    "--output", str(review / "analysis.md")], cwd=ROOT, check=True)
    result = json.loads((run_dir / "metrics/final.json").read_text())
    summary, budget = result["summary"], result["budget"]
    score = 100 * summary["final_score"]
    index = ROOT / "experiments/index.md"
    text = index.read_text().replace("No training experiments have been measured or registered yet. The reference\nrecipe is ready for review and execution; its existence is not evidence of a score.",
                                     "A baseline has been measured. See the linked raw evidence and analysis; independent scientific review remains pending.")
    lines = text.splitlines()
    pos = next(i for i, line in enumerate(lines) if line.startswith("| --- |")) + 1
    rows = []
    for phase in ("smoke", "prep"):
        phase_id = prepared_id if phase == "prep" else f"{args.pipeline_id}-{phase}-a01"
        if any(f"[{phase_id}]" in line for line in lines):
            continue
        rows.append(f"| [{phase_id}](records/{phase_id}/review.md) | vagrawal | {phase} | none | executed / awaiting review | diagnostic | not applicable | Pipeline infrastructure phase. |")
    rows.append(f"| [{run_id}](records/{run_id}/analysis.md) | vagrawal | baseline | none | executed / awaiting review | {score:.3f} | {budget['total_flops']/3e18:.4f} | Local baseline; inspect errors before scaling. |")
    lines[pos:pos] = rows
    index.write_text("\n".join(lines) + "\n")
    owner = ROOT / "experiments/people/data.md"
    owner.write_text(owner.read_text().replace("No training result has been measured yet.",
                     f"Baseline {run_id} has been measured; independent review pending.").replace(
                     "No measured findings. Shared control: pending first verified baseline.",
                     f"Measured baseline: `{run_id}`. Shared control promotion awaits independent review.").replace(
                     "Best supported variant: none. Exploration compute / GPU-hours: not measured.",
                     "Best supported variant: baseline only. See the linked analysis for training compute; record scheduler GPU-hours separately.").replace(
                     "No scores\nor training-quality conclusions are available until those jobs finish.",
                     "The baseline's measured result and pending review are linked below."))
    with owner.open("a") as f:
        f.write(f"\n## Measured baseline: {run_id}\n\n"
                f"[Audited result](../records/{run_id}/analysis.md): final {score:.3f}%; "
                f"lineage training {budget['total_flops']:.6e} FLOPs. Independent review pending.\n\n"
                "Next: review the saved outputs, validation-loss trend and source repetition, then evaluate the predeclared 2x-exposure study.\n")
    baseline = ROOT / "experiments/baseline.md"
    baseline.write_text(baseline.read_text().replace("Measured control run: **not run yet**.",
                        f"Measured control run: **{run_id} (executed; independent review pending)**."))
    print("Records exported; review and commit the compact evidence. No scientific sign-off was fabricated.")


if __name__ == "__main__":
    main()
