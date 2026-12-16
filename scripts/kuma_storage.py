"""Quota checks and verified home backups for scratch-backed Kuma attempts."""
from __future__ import annotations

import argparse
import datetime as dt
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

from scripts.experiments import digest, inventory, now, verify, write_json

GIB = 2**30
_QUOTA_DEBIT = {"bytes": 0, "last_write": 0.0}


def snapshot_home_bytes(snapshot_path, max_age=180):
    data = json.loads(Path(snapshot_path).read_text())
    timestamp = dt.datetime.fromisoformat(data["query_started_at"]).timestamp()
    age = time.time() - timestamp
    if data.get("version") != 1 or data["user"] != getpass.getuser() or data["filesystem"] != "shome" or not -5 <= age <= max_age:
        raise RuntimeError("Home quota snapshot has wrong identity or is stale; refresh the frontend publisher")
    # A snapshot that started after our last completed write has accounted for it.
    if timestamp > _QUOTA_DEBIT["last_write"]:
        _QUOTA_DEBIT["bytes"] = 0
    return max(0, int(data["available_bytes"]) - _QUOTA_DEBIT["bytes"])


def _charge_home(count):
    _QUOTA_DEBIT["bytes"] += count
    _QUOTA_DEBIT["last_write"] = time.time()


def query_home_quota():
    return subprocess.run(["/usr/lpp/mmfs/bin/mmlsquota", "-u", getpass.getuser(),
                           "--block-size", "K", "-Y", "shome"],
                          check=True, capture_output=True, text=True, timeout=45).stdout


def parse_home_quota(output):
    lines = output.splitlines()
    header = next(line.split(":") for line in lines if line.startswith("mmlsquota:user:HEADER:"))
    row = next(line.split(":") for line in lines
               if line.startswith("mmlsquota:user:") and not line.startswith("mmlsquota:user:HEADER:"))
    values = dict(zip(header, row))
    limit = int(values["blockLimit"])
    if limit == 0:
        return None
    return max(0, limit - int(values["blockUsage"]) - int(values["blockInDoubt"])) * 1024


def available_home_bytes(path):
    try:
        remaining = parse_home_quota(query_home_quota())
    except (OSError, subprocess.SubprocessError) as exc:
        # Compute nodes deny access to /var/mmfs/gen/mmsdrfs. Never bypass that
        # restriction: read fresh quota metadata published by the frontend.
        snapshot = os.environ.get("KUMA_QUOTA_SNAPSHOT")
        if not snapshot:
            detail = getattr(exc, "stderr", None) or str(exc)
            raise RuntimeError(f"Cannot query home quota and no frontend snapshot is configured: {detail}") from exc
        remaining = snapshot_home_bytes(snapshot)
    physical = shutil.disk_usage(path).free
    return min(physical, remaining) if remaining is not None else physical


def require_home_space(path, needed):
    free = available_home_bytes(path)
    if free < needed:
        raise RuntimeError(f"Home quota has {free/GIB:.2f} GiB available; need {needed/GIB:.2f} GiB")
    print(f"Home quota headroom: {free/GIB:.2f} GiB; required {needed/GIB:.2f} GiB", flush=True)


def require_scratch_metadata_space(home_root):
    """Retain the 2 GiB home guard when SCITAS quota reporting is unavailable."""
    needed = 2 * GIB
    try:
        free = available_home_bytes(home_root)
    except (OSError, RuntimeError, ValueError, KeyError, StopIteration) as exc:
        # The filesystem applies the user's actual quota to this short-lived
        # allocation. A sparse truncate would not demonstrate free space.
        print(f"Live quota unavailable ({exc}); checking a temporary {needed/GIB:.0f} GiB allocation", flush=True)
        with tempfile.TemporaryFile(dir=home_root) as allocation:
            os.posix_fallocate(allocation.fileno(), 0, needed)
            os.fsync(allocation.fileno())
            stat = os.fstat(allocation.fileno())
            if stat.st_size != needed or stat.st_blocks * 512 < needed:
                raise RuntimeError("Could not verify the required physical home allocation")
        print(f"Verified and released {needed/GIB:.0f} GiB of quota-backed space for scratch-mode metadata", flush=True)
        return
    if free < needed:
        raise RuntimeError(f"Home quota has {free/GIB:.2f} GiB available; need {needed/GIB:.2f} GiB")
    print(f"Home quota headroom: {free/GIB:.2f} GiB; required {needed/GIB:.2f} GiB", flush=True)


def preflight(home_root, run_root, reserve_gib=50, policy="home"):
    if policy not in {"home", "scratch"}:
        raise ValueError("Unknown archive policy")
    home_root, run_root = Path(home_root), Path(run_root)
    if policy == "scratch":
        require_scratch_metadata_space(home_root)
    else:
        require_home_space(home_root, reserve_gib * GIB)
    free = shutil.disk_usage(run_root).free
    if free < 100 * GIB:
        raise RuntimeError(f"Scratch filesystem has only {free/GIB:.2f} GiB free")
    # Free filesystem bytes do not prove that a directory/fileset can allocate
    # new files. Probe each writable destination before launching the recorder.
    for name in ("attempts", "archives", "tmp", "cache"):
        directory = run_root / name
        directory.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="admission-probe-", dir=directory) as temporary:
            with (Path(temporary) / "allocation").open("wb") as stream:
                stream.write(b"\0" * 4096)
                stream.flush()
                os.fsync(stream.fileno())
    print(f"Scratch shared filesystem free: {free/GIB:.1f} GiB; destination writes passed", flush=True)


def _closed_torch_file(path):
    # torch.save's ZIP central directory is written last. Never copy an open save.
    try:
        with zipfile.ZipFile(path) as archive:
            return bool(archive.namelist())
    except (OSError, zipfile.BadZipFile):
        return False


def _copy_checkpoint_file(source, target):
    before = source.stat()
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".checkpoint-", dir=target.parent)
    temp = Path(name)
    try:
        with os.fdopen(fd, "wb") as out, source.open("rb") as inp:
            shutil.copyfileobj(inp, out, length=8 * 1024 * 1024)
            out.flush()
            os.fsync(out.fileno())
        after = source.stat()
        if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
            raise RuntimeError(f"Checkpoint changed while copying: {source}")
        expected = digest(source)
        if digest(temp) != expected:
            raise RuntimeError(f"Checkpoint copy hash mismatch: {source}")
        shutil.copystat(source, temp)
        temp.replace(target)
        _charge_home(after.st_size)
        return {"bytes": after.st_size, "mtime_ns": after.st_mtime_ns, "sha256": expected}
    finally:
        temp.unlink(missing_ok=True)


def mirror_checkpoints(run_dir, archive_root):
    run_dir, archive_root = Path(run_dir), Path(archive_root)
    if not run_dir.exists():
        return
    receipts = archive_root.parent / "archive_receipts"
    receipts.mkdir(parents=True, exist_ok=True)
    receipt = receipts / f"{run_dir.name}.checkpoints.json"
    copied = json.loads(receipt.read_text()) if receipt.exists() else {}
    for folder in ("base_checkpoints", "chatsft_checkpoints", "chatrl_checkpoints"):
        for meta in sorted((run_dir / "base" / folder).glob("*/meta_*.json")):
            try:
                json.loads(meta.read_text())
            except (ValueError, OSError):
                continue
            step = meta.stem.removeprefix("meta_")
            files = [meta.with_name(f"model_{step}.pt"), meta,
                     meta.with_name(f"optim_{step}_rank0.pt")]
            if not all(p.is_file() for p in files) or not all(_closed_torch_file(p) for p in (files[0], files[2])):
                continue
            pending = []
            for source in files:
                rel = source.relative_to(run_dir).as_posix()
                target = archive_root / run_dir.name / rel
                st = source.stat()
                known = copied.get(rel, {})
                if known.get("bytes") == st.st_size and known.get("mtime_ns") == st.st_mtime_ns and target.exists():
                    continue
                pending.append((source, target, rel))
            if pending:
                require_home_space(archive_root, sum(p.stat().st_size for p, _, _ in pending) + 2 * GIB)
                for source, target, rel in pending:
                    copied[rel] = _copy_checkpoint_file(source, target)
                write_json(receipt, copied)
                print(f"Backed up checkpoint {meta.parent.name}:{step} to home", flush=True)


def archive_run(run_dir, archive_root, policy="home"):
    """Verify a sealed archive; home is backed up, scratch is explicitly temporary."""
    if policy not in {"home", "scratch"}:
        raise ValueError("Unknown archive policy")
    run_dir, archive_root = Path(run_dir).resolve(), Path(archive_root).resolve()
    verify(run_dir)
    record = json.loads((run_dir / "run.json").read_text())
    if record["status"] == "running":
        raise ValueError("A running attempt cannot be marked fully archived")
    archive_root.mkdir(parents=True, exist_ok=True)
    target = archive_root / run_dir.name
    target.mkdir(exist_ok=True)
    # Content checksums prevent false matches when two runs create same-size
    # metadata within the filesystem/rsync timestamp resolution.
    args = ["rsync", "-aHc"]
    if policy == "scratch":
        if run_dir.stat().st_dev != archive_root.stat().st_dev:
            raise ValueError("Scratch archive and sealed source must share a filesystem")
        # Sealed source is immutable: hardlinks avoid a redundant bulk copy.
        args.append(f"--link-dest={run_dir}")
    for item in record["recipe"].get("inputs", []):
        candidate = archive_root / item["producer_run"]
        if (candidate / "artifacts.json").is_file():
            args.append(f"--link-dest={candidate}")
            break
    locations = [str(run_dir) + "/", str(target) + "/"]
    env = {**os.environ, "LC_ALL": "C"}
    # Conservatively reserve imported-data bytes too. Some openrsync versions try
    # to create link-dest hardlinks during a dry run before parent dirs exist.
    preview_args = [arg for arg in args if not arg.startswith("--link-dest=")]
    preview = subprocess.run(preview_args + ["--dry-run", "--stats"] + locations,
                             text=True, capture_output=True, check=True, env=env)
    match = re.search(r"Total transferred file size:\s*([\d,]+) (?:bytes|B)\b", preview.stdout)
    if match is None:
        raise RuntimeError("Cannot determine backup storage requirement from rsync")
    needed = int(match.group(1).replace(",", ""))
    if policy == "home":
        require_home_space(archive_root, needed + 2 * GIB)
    elif shutil.disk_usage(archive_root).free < needed + 2 * GIB:
        raise RuntimeError("Insufficient shared scratch capacity for sealed archive")
    subprocess.run(args + locations, check=True, env=env)
    if policy == "home":
        _charge_home(needed)
    check = subprocess.run(["rsync", "-aHcni", *locations], check=True,
                           text=True, capture_output=True, env=env)
    if check.stdout.strip():
        raise RuntimeError(f"Backup differs from scratch source: {check.stdout}")
    verify(target)
    raw = run_dir / "base/raw"
    raw_hashes = inventory(raw) if raw.exists() else {}
    if raw.exists() and inventory(target / "base/raw") != raw_hashes:
        raise RuntimeError("Raw data backup hashes differ")
    receipt_dir = archive_root.parent / "archive_receipts"
    receipt_dir.mkdir(exist_ok=True)
    receipt = {"source": str(run_dir), "archive": str(target), "verified_at": now(),
               "artifact_index_sha256": digest(target / "artifacts.json"),
               "full_rsync_checksum_verified": True, "raw_hashes": raw_hashes,
               "storage_policy": policy, "durable_backup": policy == "home"}
    write_json(receipt_dir / f"{run_dir.name}.json", receipt)
    print(f"Verified {'durable home' if policy == 'home' else 'temporary scratch'} archive: {target}", flush=True)
    return target


def serve_quota(home_root, interval=30, max_hours=96):
    """Lightweight frontend metadata publisher; no model/data computation."""
    import fcntl
    import socket
    storage = Path(home_root) / "storage"
    storage.mkdir(parents=True, exist_ok=True)
    with (storage / "quota-publisher.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return  # One publisher per personal project, even with several jobs.
        write_json(storage / "quota-publisher.json", {"pid": os.getpid(), "host": socket.gethostname(),
                   "started_at": now(), "interval_seconds": interval, "max_hours": max_hours})
        started = time.monotonic()
        last_jobs = started
        while time.monotonic() - started < max_hours * 3600:
            try:
                began = now()
                output = query_home_quota()
                available = parse_home_quota(output)
                if available is None:
                    available = shutil.disk_usage(home_root).free
                write_json(storage / "home-quota.json", {"version": 1, "user": getpass.getuser(),
                           "filesystem": "shome", "query_started_at": began, "published_at": now(),
                           "available_bytes": available, "quota_output_sha256": hashlib.sha256(output.encode()).hexdigest()})
                queue = subprocess.run(["squeue", "-h", "-u", getpass.getuser()],
                                       text=True, capture_output=True, check=True, timeout=30)
                if queue.stdout.strip():
                    last_jobs = time.monotonic()
                elif time.monotonic() - last_jobs > 600:
                    break
            except Exception as exc:
                print(f"{now()} quota refresh failed: {exc}", file=sys.stderr, flush=True)
            time.sleep(interval)


def start_publisher(home_root):
    storage = Path(home_root) / "storage"
    storage.mkdir(parents=True, exist_ok=True)
    with (storage / "quota-publisher.log").open("a") as log:
        subprocess.Popen([sys.executable, "-m", "scripts.kuma_storage", "serve-quota",
                          "--home-root", str(home_root)], stdin=subprocess.DEVNULL,
                         stdout=log, stderr=log, start_new_session=True)
    for _ in range(120):
        try:
            free = snapshot_home_bytes(storage / "home-quota.json", max_age=60)
            print(f"Frontend quota publisher ready: {free/GIB:.2f} GiB available", flush=True)
            return
        except (OSError, ValueError, KeyError, RuntimeError):
            time.sleep(0.25)
    raise RuntimeError("Frontend quota publisher did not produce a fresh snapshot; inspect its log")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("preflight")
    p.add_argument("--home-root", required=True)
    p.add_argument("--run-root", required=True)
    p.add_argument("--reserve-gib", type=float, default=50)
    p.add_argument("--policy", choices=("home", "scratch"), default="home")
    p = sub.add_parser("archive")
    p.add_argument("run_dir")
    p.add_argument("--archive-root", required=True)
    p.add_argument("--policy", choices=("home", "scratch"), default="home")
    for command in ("start-publisher", "serve-quota"):
        p = sub.add_parser(command)
        p.add_argument("--home-root", required=True)
    args = parser.parse_args()
    if args.command == "preflight":
        preflight(args.home_root, args.run_root, args.reserve_gib, args.policy)
    elif args.command == "archive":
        archive_run(args.run_dir, args.archive_root, args.policy)
    elif args.command == "start-publisher":
        start_publisher(args.home_root)
    else:
        serve_quota(args.home_root)


if __name__ == "__main__":
    main()
