"""Run one immutable recipe with mandatory online W&B and Slurm failure forwarding."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys

from scripts.experiments import ROOT, SLUG, git, load_recipe, now, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recipe", required=True)
    parser.add_argument("--id", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--telemetry", required=True)
    args = parser.parse_args()
    if not SLUG.fullmatch(args.id):
        raise ValueError("Invalid attempt ID")
    if os.environ.get("SLURM_JOB_ACCOUNT") != "cs-433" or os.environ.get("SLURM_JOB_PARTITION") != "l40s":
        raise ValueError("Kuma jobs must run under cs-433 on l40s")
    recipe = load_recipe(args.recipe)
    if git("status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Commit source and recipe before launching")
    run_dir = Path(args.output).resolve() / args.id
    telemetry = Path(args.telemetry).resolve() / args.id
    if run_dir.exists() or telemetry.exists():
        raise FileExistsError("An attempt ID may never be reused")
    telemetry.mkdir(parents=True)
    env = os.environ.copy()
    for key in ("WANDB_RUN_ID", "WANDB_RESUME", "WANDB_NAME", "WANDB_SWEEP_ID"):
        env.pop(key, None)
    env.update(WANDB_MODE="online", WANDB_RUN_GROUP=args.id, WANDB_DIR=str(telemetry),
               WANDB_RUN=args.id, PYTHONUNBUFFERED="1")
    # Credentials stay in the login environment/netrc, never in committed recipes.
    import wandb
    dashboard = wandb.init(project="cs433-experiments", name=args.id, group=args.id,
                           job_type=recipe["track"], mode="online", dir=str(telemetry),
                           config={"recipe": recipe, "commit": git("rev-parse", "HEAD"),
                                   "slurm_job_id": os.environ["SLURM_JOB_ID"]})
    write_json(telemetry / "dashboard.json", {"url": dashboard.url, "id": dashboard.id,
                                              "entity": dashboard.entity, "started_at": now()})
    child = None
    received = []

    def stop(signum, frame):
        received.append(signum)
        if child is not None and child.poll() is None:
            child.send_signal(signal.SIGTERM)

    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGUSR1):
        signal.signal(sig, stop)
    code = 1
    try:
        if received:
            raise RuntimeError("Cancelled before recorder launch")
        child = subprocess.Popen([sys.executable, "-m", "scripts.experiments", "run",
                                  "--recipe", args.recipe, "--id", args.id,
                                  "--output", args.output, "--nproc", "1"], cwd=ROOT, env=env)
        code = child.wait()
        if received:
            code = code or 130
        if (run_dir / "run.json").exists():
            record = json.loads((run_dir / "run.json").read_text())
            dashboard.summary["execution_status"] = record["status"]
            for stage in record["stages"]:
                if "seconds" in stage:
                    dashboard.summary[f"seconds/{stage['name']}"] = stage["seconds"]
            metrics = run_dir / "metrics/final.json"
            if metrics.exists():
                result = json.loads(metrics.read_text())
                dashboard.summary["validation/final_percent"] = 100 * result["summary"]["final_score"]
                for name, item in result["summary"]["subsets"].items():
                    dashboard.summary[f"validation/{name}/percent"] = 100 * item["accuracy"]
                    dashboard.summary[f"validation/{name}/n"] = item["n"]
                for name, value in result["budget"].items():
                    dashboard.summary[f"budget/{name}"] = value
            evidence = wandb.Artifact(args.id, type="experiment-evidence", metadata={"execution_exit_code": code})
            for name in ("run.json", "recipe.json", "artifacts.json", "environment.json", "events.jsonl",
                         "metrics/final.json", "metrics/final_outputs.jsonl"):
                path = run_dir / name
                if path.exists():
                    evidence.add_file(str(path), name=name)
            dashboard.log_artifact(evidence)
        dashboard.summary["exit_code"] = code
        write_json(telemetry / "job.json", {"exit_code": code, "signals": received,
                                            "finished_at": now(), "dashboard": dashboard.url})
    finally:
        dashboard.finish(exit_code=code)
    raise SystemExit(code)


if __name__ == "__main__":
    main()
