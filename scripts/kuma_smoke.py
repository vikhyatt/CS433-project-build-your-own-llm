"""Run the repository's end-to-end smoke test inside a recorded diagnostic attempt."""
import argparse
import json
from pathlib import Path
import subprocess
from scripts.experiments import ROOT, git, load_recipe, verify

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--verify-run")
    p.add_argument("--recipe", default="configs/experiments/kuma_smoke_v1.json")
    args = p.parse_args()
    if args.verify_run:
        run = Path(args.verify_run)
        verify(run)
        record = json.loads((run / "run.json").read_text())
        if record["status"] != "executed" or record["commit"] != git("rev-parse", "HEAD") or record["recipe"] != load_recipe(ROOT / args.recipe):
            raise SystemExit("Require a successful smoke test at this exact source commit")
    else:
        subprocess.run(["bash", "runs/smoke_cpu.sh"], check=True)
