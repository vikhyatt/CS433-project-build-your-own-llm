"""Run one immutable recipe with mandatory online W&B and Slurm failure forwarding."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys

from scripts.experiments import ROOT, SLUG, git, load_recipe, now, write_json, export
from scripts.kuma_storage import archive_run, mirror_checkpoints, require_home_space, GIB


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recipe", required=True)
    parser.add_argument("--id", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--telemetry", required=True)
    parser.add_argument("--archive", required=True, help="Archive root; scratch copies are temporary and not backed up")
    parser.add_argument("--archive-policy", choices=("home", "scratch"), default="home")
    args = parser.parse_args()
    if not SLUG.fullmatch(args.id):
        raise ValueError("Invalid attempt ID")
    if os.environ.get("SLURM_JOB_ACCOUNT") != "cs-433" or os.environ.get("SLURM_JOB_PARTITION") != "l40s":
        raise ValueError("Kuma jobs must run under cs-433 on l40s")
    if args.archive_policy == "scratch" and not Path(args.archive).resolve().is_relative_to(Path(args.output).resolve().parent):
        raise ValueError("Scratch archive must be under the active scratch project root")
    recipe = load_recipe(args.recipe)
    if git("status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Commit source and recipe before launching")
    run_dir = Path(args.output).resolve() / args.id
    telemetry = Path(args.telemetry).resolve() / args.id
    if run_dir.exists() or telemetry.exists():
        raise FileExistsError("An attempt ID may never be reused")
    telemetry.mkdir(parents=True)
    env = os.environ.copy()
    env["KUMA_ARCHIVE_POLICY"] = args.archive_policy
    for key in ("WANDB_RUN_ID", "WANDB_RESUME", "WANDB_NAME", "WANDB_SWEEP_ID"):
        env.pop(key, None)
    env.update(WANDB_MODE="online", WANDB_RUN_GROUP=args.id, WANDB_DIR=str(telemetry),
               WANDB_RUN=args.id, PYTHONUNBUFFERED="1")
    # Credentials stay in the login environment/netrc, never in committed recipes.
    import wandb
    dashboard = wandb.init(project="cs433-experiments", name=args.id, group=args.id,
                           job_type=recipe["track"], mode="online", dir=str(telemetry),
                           config={"recipe": recipe, "commit": git("rev-parse", "HEAD"),
                                   "slurm_job_id": os.environ["SLURM_JOB_ID"],
                                   "archive_policy": args.archive_policy, "archive_root": str(Path(args.archive).resolve())})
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
        reserve = 2 if recipe["track"] == "smoke" else 24
        if any(s["module"] == "scripts.base_train" for s in recipe["stages"]):
            reserve = 32
        if args.archive_policy == "home":
            require_home_space(Path(args.archive), reserve * GIB)
        else:
            from scripts.kuma_storage import preflight
            preflight(Path(args.telemetry).resolve().parent, Path(args.output).resolve().parent,
                      policy="scratch")
        if received:
            raise RuntimeError("Cancelled before recorder launch")
        child = subprocess.Popen([sys.executable, "-m", "scripts.experiments", "run",
                                  "--recipe", args.recipe, "--id", args.id,
                                  "--output", args.output, "--nproc", "1"], cwd=ROOT, env=env)
        while True:
            try:
                code = child.wait(timeout=60)
                break
            except subprocess.TimeoutExpired:
                if args.archive_policy == "home":
                    mirror_checkpoints(run_dir, args.archive)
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
                         "metrics/final.json", "metrics/final_outputs.jsonl", "metrics/source_allocation.json"):
                path = run_dir / name
                if path.exists():
                    evidence.add_file(str(path), name=name)
            dashboard.log_artifact(evidence)
        dashboard.summary["exit_code"] = code
    except BaseException as exc:
        code = 1
        dashboard.summary["wrapper_error"] = f"{type(exc).__name__}: {exc}"
        if child is not None and child.poll() is None:
            child.send_signal(signal.SIGTERM)
            child.wait()
        raise
    finally:
        if (run_dir / "artifacts.json").exists():
            try:
                target = archive_run(run_dir, args.archive, args.archive_policy)
                dashboard.summary["verified_archive"] = str(target)
                dashboard.summary["durable_backup"] = args.archive_policy == "home"
                compact_root = Path(args.telemetry).resolve().parent / "records"
                export(argparse.Namespace(run_dir=str(target), uri=target.as_uri()), record_root=compact_root)
                dashboard.summary["compact_home_record"] = str(compact_root / args.id)
            except Exception as exc:
                code = code or 1
                dashboard.summary["archive_error"] = str(exc)
                print(f"ARCHIVE VERIFICATION FAILED: {exc}. Scratch evidence retained at {run_dir}", file=sys.stderr)
        dashboard.summary["exit_code"] = code
        write_json(telemetry / "job.json", {"exit_code": code, "signals": received,
                                            "finished_at": now(), "dashboard": dashboard.url})
        dashboard.finish(exit_code=code)
    raise SystemExit(code)


if __name__ == "__main__":
    main()
