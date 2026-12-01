"""Run the repository's end-to-end smoke test inside a recorded diagnostic attempt."""
import argparse
import json
from pathlib import Path
import subprocess
from scripts.experiments import ROOT, git, load_recipe, verify

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--verify-run")
    p.add_argument("--max-source-epochs", type=int)
    p.add_argument("--mixture-unit", choices=("encoded", "packed"))
    p.add_argument("--reuse-environment", action="store_true")
    p.add_argument("--allocation-audit-output")
    p.add_argument("--recipe", default="configs/experiments/kuma_smoke_v1.json")
    args = p.parse_args()
    if args.verify_run:
        run = Path(args.verify_run)
        verify(run)
        record = json.loads((run / "run.json").read_text())
        if record["status"] != "executed" or record["commit"] != git("rev-parse", "HEAD") or record["recipe"] != load_recipe(ROOT / args.recipe):
            raise SystemExit("Require a successful smoke test at this exact source commit")
    else:
        command = ["bash", "runs/smoke_cpu.sh"]
        if args.reuse_environment:
            command.append("--reuse-environment")
        if args.mixture_unit is not None:
            command.append(f"--mixture-unit={args.mixture_unit}")
        if args.max_source_epochs is not None:
            command.append(f"--max-source-epochs={args.max_source_epochs}")
        subprocess.run(command, check=True)
        if args.mixture_unit == "packed":
            import os
            from scripts.check_source_allocation import audit_checkpoint
            from scripts.experiments import write_json
            if not args.allocation_audit_output:
                raise ValueError("Packed smoke requires a recorded allocation audit output")
            meta = json.loads((Path(os.environ["NANOCHAT_BASE_DIR"])/"base_checkpoints/smoke/meta_000100.json").read_text())
            write_json(Path(args.allocation_audit_output),audit_checkpoint(meta,{"finemath":0.8,"codeparrot":0.2},100,16,256))
