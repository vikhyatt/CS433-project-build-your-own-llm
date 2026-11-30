"""Quota checks and verified home backups for scratch-backed Kuma attempts."""
from __future__ import annotations

import argparse
import getpass
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

from scripts.experiments import digest, inventory, now, verify, write_json

GIB = 2**30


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
    result = subprocess.run(["/usr/lpp/mmfs/bin/mmlsquota", "-u", getpass.getuser(),
                             "--block-size", "K", "-Y", "shome"],
                            check=True, capture_output=True, text=True, timeout=45)
    remaining = parse_home_quota(result.stdout)
    physical = shutil.disk_usage(path).free
    return min(physical, remaining) if remaining is not None else physical


def require_home_space(path, needed):
    free = available_home_bytes(path)
    if free < needed:
        raise RuntimeError(f"Home quota has {free/GIB:.2f} GiB available; need {needed/GIB:.2f} GiB")
    print(f"Home quota headroom: {free/GIB:.2f} GiB; required {needed/GIB:.2f} GiB", flush=True)


def preflight(home_root, run_root, reserve_gib=50):
    home_root, run_root = Path(home_root), Path(run_root)
    require_home_space(home_root, reserve_gib * GIB)
    free = shutil.disk_usage(run_root).free
    if free < 100 * GIB:
        raise RuntimeError(f"Scratch filesystem has only {free/GIB:.2f} GiB free")
    print(f"Scratch shared filesystem free: {free/GIB:.1f} GiB", flush=True)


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


def archive_run(run_dir, archive_root):
    """Copy a sealed run, deduplicating imported data against its prepared parent."""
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
    require_home_space(archive_root, needed + 2 * GIB)
    subprocess.run(args + locations, check=True, env=env)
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
               "full_rsync_checksum_verified": True, "raw_hashes": raw_hashes}
    write_json(receipt_dir / f"{run_dir.name}.json", receipt)
    print(f"Verified durable home archive: {target}", flush=True)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("preflight")
    p.add_argument("--home-root", required=True)
    p.add_argument("--run-root", required=True)
    p.add_argument("--reserve-gib", type=float, default=50)
    p = sub.add_parser("archive")
    p.add_argument("run_dir")
    p.add_argument("--archive-root", required=True)
    args = parser.parse_args()
    if args.command == "preflight":
        preflight(args.home_root, args.run_root, args.reserve_gib)
    else:
        archive_run(args.run_dir, args.archive_root)


if __name__ == "__main__":
    main()
