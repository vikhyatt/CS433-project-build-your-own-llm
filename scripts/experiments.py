"""Dependency-free experiment execution and evidence capture. See experiments/README.md."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r"[a-z0-9][a-z0-9_-]{0,95}\Z")
MODULES = {"scripts.f1_study", "scripts.budget95_study", "scripts.budget95_sft", "scripts.codecap_study", "scripts.mixture_sweep", "scripts.python_contract_study", "scripts.reasoning_audit", "scripts.sft_lr_study", "scripts.calculator_span_audit", "scripts.rl_collapse_probe", "scripts.rl_study", "scripts.research_diagnostics", "scripts.sft_selection_study", "scripts.prepare_data", "scripts.tok_train", "scripts.plan_budget", "scripts.experiment_budget",
           "scripts.check_flops", "scripts.base_train", "scripts.chat_sft",
           "scripts.chat_rl", "scripts.evaluate", "scripts.make_submission", "scripts.kuma_smoke", "scripts.check_source_allocation", "scripts.capture_eval", "scripts.code_forensics", "scripts.sft_forensics", "scripts.sft_scale_study", "scripts.pretrain_data_study", "scripts.code_focus_study", "scripts.audit_sft_coverage", "scripts.probe_domain_likelihood", "scripts.sft_quality_study", "scripts.sft_coverage_study", "scripts.sft_followup_study"}
MODULES.add("scripts.submission_study")
MODULES.add("scripts.experiments")
MODULES.update({"scripts.verify_submission", "scripts.submission_smoke"})
ENV_KEYS = ("NANOCHAT_DTYPE", "OMP_NUM_THREADS", "PYTHONHASHSEED", "CUDA_VISIBLE_DEVICES",
            "CUBLAS_WORKSPACE_CONFIG", "HF_HUB_OFFLINE", "WANDB_MODE", "WANDB_ENTITY",
            "WANDB_PROJECT", "WANDB_RUN_GROUP", "WANDB_DIR", "WANDB_BASE_URL",
            "SLURM_JOB_ID", "SLURM_JOB_NODELIST", "SLURM_JOB_ACCOUNT", "SLURM_JOB_PARTITION",
            "SLURM_CPUS_PER_TASK", "SLURM_JOB_QOS", "PYTHONUNBUFFERED", "HF_HOME",
            "UV_CACHE_DIR", "UV_PROJECT_ENVIRONMENT", "KUMA_HOME_ROOT", "KUMA_RUN_ROOT",
            "KUMA_ARCHIVE_ROOT", "KUMA_ARCHIVE_POLICY", "KUMA_QUOTA_SNAPSHOT", "TORCHINDUCTOR_CACHE_DIR", "TRITON_CACHE_DIR", "CUDA_CACHE_PATH",
            "XDG_CACHE_HOME", "WANDB_CACHE_DIR", "WANDB_DATA_DIR", "TMPDIR", "UV_LINK_MODE")


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def inventory(path):
    """Stable relative names, sizes and hashes; reject links to mutable external files."""
    path = Path(path)
    if not path.exists() or path.is_symlink():
        raise ValueError(f"Missing artifact or symlink: {path}")
    paths = sorted(path.rglob("*")) if path.is_dir() else [path]
    result = {}
    for p in paths:
        if p.is_symlink():
            raise ValueError(f"Symlinks are not archival artifacts: {p}")
        if p.is_file():
            name = p.relative_to(path).as_posix() if path.is_dir() else p.name
            result[name] = {"bytes": p.stat().st_size, "sha256": digest(p)}
    return result


def tree_hash(path):
    return hashlib.sha256(json.dumps(inventory(path), sort_keys=True).encode()).hexdigest()


def write_json(path, data):
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w") as f:
        json.dump(data, f, indent=2, allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def validate_input_layout(inputs):
    """Reject impossible imports before creating an attempt or copying bulk data.

    A single-file tree hash includes its basename. Use a local source or the
    producer's compact index to determine its type without reading model weights.
    Unknown remote inputs retain the recorder's full runtime integrity checks.
    """
    destinations = []
    indexes = {}
    for item in inputs:
        source, dest = Path(item['source']), Path(item['destination'])
        for previous in destinations:
            # A later ancestor already exists because copying its child creates
            # the parent. A later child can be valid if the parent lacks it;
            # retain the recorder's destination-exists check for that case.
            if dest == previous or dest in previous.parents:
                raise ValueError(f'Overlapping input destinations: {previous} and {dest}')
        destinations.append(dest)
        is_file = source.is_file()
        if not source.exists():
            producer = item['producer_run']
            index_path = ROOT/'experiments/records'/producer/'artifacts.json'
            if producer not in indexes:
                indexes[producer] = json.loads(index_path.read_text()) if index_path.is_file() else {}
            if producer in source.parts:
                position = len(source.parts)-1-list(reversed(source.parts)).index(producer)
                relative = '/'.join(source.parts[position+1:])
                is_file = relative in indexes[producer]
        if is_file and source.name != dest.name:
            raise ValueError(f'Single-file input must preserve basename for tree hash: {source.name} -> {dest.name}; change only its destination directory')


def load_recipe(path):
    recipe = json.loads(Path(path).read_text())
    required = {"version", "owner", "track", "hypothesis", "control", "changes",
                "selection_rule", "stages", "inputs"}
    if set(recipe) != required or recipe["version"] != 1:
        raise ValueError(f"Recipe v1 requires exactly: {sorted(required)}")
    if not SLUG.fullmatch(recipe["owner"]) or recipe["track"] not in {
        "baseline", "data", "pretraining", "sft", "integration", "smoke"}:
        raise ValueError("Invalid owner or track")
    for field in ("hypothesis", "control", "selection_rule"):
        if not isinstance(recipe[field], str) or not recipe[field].strip():
            raise ValueError(f"Missing {field}")
    if not isinstance(recipe["changes"], list) or not isinstance(recipe["inputs"], list):
        raise ValueError("changes and inputs must be lists")
    if not recipe["stages"]:
        raise ValueError("No stages")
    names = set()
    for stage in recipe["stages"]:
        if set(stage) != {"name", "module", "distributed", "args"}:
            raise ValueError("Each stage needs name, module, distributed and args")
        if not SLUG.fullmatch(stage["name"]) or stage["name"] in names:
            raise ValueError("Stage names must be unique slugs")
        names.add(stage["name"])
        if stage["module"] not in MODULES or type(stage["distributed"]) is not bool:
            raise ValueError("Unsupported module or distributed setting")
        if not isinstance(stage["args"], list) or not all(isinstance(a, str) for a in stage["args"]):
            raise ValueError("args must be a list of strings (no shell commands)")
    for item in recipe["inputs"]:
        if set(item) != {"source", "destination", "sha256", "producer_run", "uri"}:
            raise ValueError("Inputs need source, destination, sha256, producer_run, uri")
        dest = Path(item["destination"])
        if dest.is_absolute() or ".." in dest.parts or not dest.parts:
            raise ValueError("Input destination must be inside the fresh base directory")
        if not re.fullmatch(r"[a-f0-9]{64}", item["sha256"]):
            raise ValueError("Inputs require an exact tree hash")
    validate_input_layout(recipe['inputs'])
    training = {"scripts.base_train", "scripts.chat_sft", "scripts.chat_rl", "scripts.budget95_sft"}
    modules = [s["module"] for s in recipe["stages"]]
    if any(m in training for m in modules):
        first = min(i for i, m in enumerate(modules) if m in training)
        if "scripts.experiment_budget" not in modules[:first] or "scripts.check_flops" not in modules[:first]:
            raise ValueError("Training requires budget and FLOP-check stages first")
    return recipe


def check_inputs(recipe_paths):
    """Validate the recorder's actual input hash convention before submission."""
    checked = {}
    report = []
    for recipe_path in recipe_paths:
        recipe = load_recipe(recipe_path)
        for item in recipe["inputs"]:
            source = item["source"]
            if source not in checked:
                checked[source] = tree_hash(source)
            if checked[source] != item["sha256"]:
                raise ValueError(f"Input tree hash mismatch in {recipe_path}: {source}; "
                                 "use scripts.experiments hash, not a raw file SHA256")
        report.append({"recipe": str(recipe_path), "inputs": len(recipe["inputs"]),
                       "all_input_tree_hashes_match": True})
    return {"recipes": report, "unique_sources": len(checked), "hashes": checked}


def commands(recipe, run_id, run_dir, nproc):
    values = {"run_id": run_id, "run_dir": str(run_dir),
              "base_dir": str(run_dir / "base"), "nproc": str(nproc)}
    result = []
    for stage in recipe["stages"]:
        argv = [sys.executable]
        if stage["distributed"] and nproc > 1:
            argv += ["-m", "torch.distributed.run", "--standalone", f"--nproc_per_node={nproc}"]
        argv += ["-m", stage["module"]]
        if stage["distributed"] and nproc > 1:
            argv += ["--"]
        argv += [a.format_map(values) for a in stage["args"]]
        result.append({"name": stage["name"], "argv": argv})
    return result


def probe(argv):
    try:
        p = subprocess.run(argv, cwd=ROOT, text=True, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=45)
        return {"exit_code": p.returncode, "output": p.stdout}
    except (OSError, subprocess.TimeoutExpired) as e:
        return {"unavailable": str(e)}


def run(args):
    recipe = load_recipe(args.recipe)
    if not SLUG.fullmatch(args.id) or args.nproc < 1:
        raise ValueError("Use a unique slug ID and positive GPU count")
    run_dir = Path(args.output).resolve() / args.id
    cmds = commands(recipe, args.id, run_dir, args.nproc)
    if args.command == "plan":
        print(json.dumps({"run_dir": str(run_dir), "commands": cmds}, indent=2))
        return
    # A fresh process per stage would otherwise inherit distributed launcher state.
    if any(k in os.environ for k in ("RANK", "LOCAL_RANK", "WORLD_SIZE")):
        raise ValueError("Launch the recorder once, outside torchrun")
    if git("status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Commit all source/config changes before a recorded run; working tree is dirty")
    try:
        recipe_rel = Path(args.recipe).resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        raise ValueError("The recipe must be inside the committed repository") from None
    tracked = git("ls-files", "-z").split("\0")
    if recipe_rel not in tracked:
        raise ValueError("The recipe must be tracked in Git")
    # Nothing may be silently overwritten, including a failed or interrupted attempt.
    run_dir.mkdir(parents=True, exist_ok=False)
    (run_dir / "logs").mkdir()
    (run_dir / "base").mkdir()
    env = os.environ.copy()
    env.update(NANOCHAT_BASE_DIR=str(run_dir / "base"), OMP_NUM_THREADS="1", PYTHONHASHSEED="0",
               PYTHONUNBUFFERED="1")
    metadata = {"version": 1, "id": args.id, "recipe": recipe, "commands": cmds,
                "commit": git("rev-parse", "HEAD"), "started_at": now(), "status": "running",
                "python": sys.version, "executable": sys.executable, "platform": platform.platform(),
                "host": platform.node(), "nproc": args.nproc,
                "environment": {k: env[k] for k in ENV_KEYS if k in env},
                "base_dir": env["NANOCHAT_BASE_DIR"], "stages": []}
    write_json(run_dir / "run.json", metadata)
    shutil.copy2(args.recipe, run_dir / "recipe.json")

    def event(data):
        with (run_dir / "events.jsonl").open("a") as f:
            f.write(json.dumps({"time": now(), **data}) + "\n")
            f.flush()
            os.fsync(f.fileno())

    def interrupted(signum, frame):
        raise KeyboardInterrupt(f"received signal {signum}")

    old_term = signal.signal(signal.SIGTERM, interrupted)
    try:
        event({"event": "started"})
        write_json(run_dir / "source_hashes.json", {
            p: digest(ROOT / p) for p in tracked if p and (ROOT / p).is_file()})
        with (run_dir / "source.tar").open("wb") as f:
            subprocess.run(["git", "archive", metadata["commit"]], cwd=ROOT, stdout=f, check=True)
        write_json(run_dir / "environment.json", {
            "packages": probe([sys.executable, "-m", "pip", "freeze", "--all"]),
            "uv_packages": probe(["uv", "pip", "freeze", "--python", sys.executable]),
            "gpu": probe(["nvidia-smi"]),
            "torch": probe([sys.executable, "-c", "import torch; print(torch.__version__); "
                            "print(torch.version.cuda); print(torch.__config__.show())"])})
        for item in recipe["inputs"]:
            if tree_hash(item["source"]) != item["sha256"]:
                raise ValueError(f"Input hash mismatch: {item['source']}")
            dest = run_dir / "base" / item["destination"]
            if dest.exists():
                raise ValueError(f"Overlapping input destination: {dest}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            if Path(item["source"]).is_dir():
                shutil.copytree(item["source"], dest)
            else:
                shutil.copy2(item["source"], dest)
            if tree_hash(dest) != item["sha256"]:
                raise ValueError(f"Copied input hash mismatch: {dest}")
            event({"event": "input_verified", **item})
        for cmd in cmds:
            stage = {**cmd, "started_at": now()}
            metadata["stages"].append(stage)
            write_json(run_dir / "run.json", metadata)
            event({"event": "stage_started", **cmd})
            start = time.monotonic()
            with (run_dir / "logs" / f"{cmd['name']}.log").open("w") as log:
                proc = subprocess.Popen(cmd["argv"], cwd=ROOT, env=env, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, start_new_session=True)
                try:
                    while block := proc.stdout.read1(65536):
                        log.write(block.decode("utf-8", errors="replace"))
                        log.flush()
                        sys.stdout.buffer.write(block)
                        sys.stdout.buffer.flush()
                    code = proc.wait()
                except BaseException:
                    os.killpg(proc.pid, signal.SIGTERM)
                    try:
                        proc.wait(timeout=20)
                    except subprocess.TimeoutExpired:
                        os.killpg(proc.pid, signal.SIGKILL)
                        proc.wait()
                    raise
                finally:
                    proc.stdout.close()
            stage.update(exit_code=code, finished_at=now(), seconds=time.monotonic() - start)
            event({"event": "stage_finished", **stage})
            if code:
                raise RuntimeError(f"Stage {cmd['name']} failed with exit code {code}")
        if git("rev-parse", "HEAD") != metadata["commit"] or git("status", "--porcelain"):
            raise RuntimeError("Source changed during execution; evidence is not reproducible")
        metadata["status"] = "executed"  # Scientific verification is a separate review.
    except BaseException as e:
        metadata.update(status="interrupted" if isinstance(e, KeyboardInterrupt) else "failed",
                        error=f"{type(e).__name__}: {e}")
        event({"event": metadata["status"], "error": metadata["error"]})
        raise
    finally:
        signal.signal(signal.SIGTERM, old_term)
        metadata["finished_at"] = now()
        write_json(run_dir / "run.json", metadata)
        event({"event": "finished", "status": metadata["status"]})
        seal(run_dir)


def seal(run_dir):
    # Full processed data, tokenizer, model + optimizer shards, logs and metrics.
    # Raw downloads are separately identified by the standard data manifests.
    files = {}
    for p in sorted(Path(run_dir).rglob("*")):
        rel = p.relative_to(run_dir)
        if rel.parts[:2] == ("base", "raw") or rel.as_posix() == "artifacts.json":
            continue
        if p.is_symlink():
            raise ValueError(f"Unexpected artifact symlink: {p}")
        if p.is_file():
            files[rel.as_posix()] = {"bytes": p.stat().st_size, "sha256": digest(p)}
    write_json(Path(run_dir) / "artifacts.json", files)


def verify(run_dir):
    run_dir = Path(run_dir)
    files = json.loads((run_dir / "artifacts.json").read_text())
    for name, expected in files.items():
        p = run_dir / name
        if Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError(f"Invalid artifact path: {name}")
        if not p.is_file() or p.is_symlink() or p.stat().st_size != expected["bytes"] or digest(p) != expected["sha256"]:
            raise ValueError(f"Artifact missing or changed: {name}")
    print(f"Verified {len(files)} files. This checks integrity, not scientific validity.")


def export(args, record_root=None):
    run_dir = Path(args.run_dir).resolve()
    verify(run_dir)
    record = json.loads((run_dir / "run.json").read_text())
    if not SLUG.fullmatch(record["id"]):
        raise ValueError("Invalid recorded ID")
    dest = (Path(record_root) if record_root is not None else ROOT / "experiments" / "records") / record["id"]
    dest.mkdir(parents=True, exist_ok=False)
    for name in ("run.json", "recipe.json", "environment.json", "source_hashes.json", "artifacts.json", "events.jsonl"):
        shutil.copy2(run_dir / name, dest / name)
    # Preserve small machine-readable evidence, with directory structure (no weights or outputs).
    for pattern in ("base/**/manifest.json", "base/**/meta_*.json", "metrics/*.json"):
        for p in run_dir.glob(pattern):
            target = dest / p.relative_to(run_dir)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)
    locator = {"uri": args.uri, "artifact_index_sha256": digest(run_dir / "artifacts.json")}
    policy = record.get("environment", {}).get("KUMA_ARCHIVE_POLICY")
    if policy is not None:
        locator.update(storage_policy=policy, durable_backup=policy == "home")
    write_json(dest / "archive.json", locator)
    (dest / "review.md").write_text(
        f"# {record['id']}\n\nStatus: awaiting review. Execution: {record['status']}.\n\n"
        "- Control and exact changes:\n- Integrity and baseline invariants checked:\n"
        "- Selected checkpoint (stage/tag/step, SHA256) and selection rule:\n"
        "- All four subset counts/accuracies, family scores, final score (0-100):\n"
        "- C_pretrain / C_SFT / C_RL / C_total, C_data, exploration cost:\n"
        "- Evaluation settings, suite hash, outputs archive, budget check:\n"
        "- Failures, limitations, uncertainty, error analysis:\n"
        "- Conclusion and next action:\n- Reviewer and date:\n")
    print(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("plan", "run"):
        p = sub.add_parser(name)
        p.add_argument("--recipe", required=True)
        p.add_argument("--id", required=True)
        p.add_argument("--output", required=True, help="Archive root, preferably durable shared storage")
        p.add_argument("--nproc", type=int, default=int(os.environ.get("NPROC", "1")))
    p = sub.add_parser("hash")
    p.add_argument("path")
    p = sub.add_parser("check-inputs", help="Hash all real recipe inputs before scheduling training")
    p.add_argument("--recipe", required=True, action="append")
    p.add_argument("--output")
    p = sub.add_parser("verify")
    p.add_argument("run_dir")
    p = sub.add_parser("export")
    p.add_argument("run_dir")
    p.add_argument("--uri", required=True, help="Durable archive URI visible to the team")
    p = sub.add_parser("recover", help="Seal a stopped run after SIGKILL/node loss; never use on a live job")
    p.add_argument("run_dir")
    p.add_argument("--reason", required=True)
    args = parser.parse_args()
    if args.command in {"run", "plan"}:
        run(args)
    elif args.command == "hash":
        print(tree_hash(args.path))
    elif args.command == "check-inputs":
        result = check_inputs(args.recipe)
        if args.output:
            Path(args.output).parent.mkdir(parents=True, exist_ok=True)
            write_json(Path(args.output), result)
        print(json.dumps(result, indent=2))
    elif args.command == "verify":
        verify(args.run_dir)
    elif args.command == "recover":
        run_dir = Path(args.run_dir)
        record = json.loads((run_dir / "run.json").read_text())
        if record["status"] != "running" or (run_dir / "artifacts.json").exists():
            raise ValueError("Recovery only applies to an unsealed running record")
        record.update(status="interrupted", finished_at=now(), recovery_reason=args.reason)
        write_json(run_dir / "run.json", record)
        seal(run_dir)
    else:
        export(args)


if __name__ == "__main__":
    main()
