"""Exercise real backup copies, raw-data integrity, quota gates and closed saves."""
import json
import datetime as dt
import errno
import getpass
import os
from pathlib import Path
import shutil
import tempfile
from types import SimpleNamespace
import subprocess
import unittest
from unittest.mock import patch
import zipfile

from scripts.experiments import digest, seal
from scripts.kuma_storage import GIB, archive_run, mirror_checkpoints, parse_home_quota
from scripts import kuma_storage as storage


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.archives = self.root / "home/archives"
        self.archives.mkdir(parents=True)
        self.patch = patch("scripts.kuma_storage.available_home_bytes", return_value=200 * GIB)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def attempt(self, name, inputs=None):
        run = self.root / "scratch" / name
        run.mkdir(parents=True)
        (run / "run.json").write_text(json.dumps({"id": name, "status": "executed",
                                                   "recipe": {"inputs": inputs or []}}))
        (run / "base/data").mkdir(parents=True)
        (run / "base/data/doc.txt").write_text("immutable processed training document")
        return run

    def test_scratch_preflight_checks_destination_writes_even_with_free_bytes(self):
        run_root = self.root / "write-probe"
        with patch("scripts.kuma_storage.shutil.disk_usage",
                   return_value=shutil._ntuple_diskusage(1000*GIB, 0, 1000*GIB)), \
             patch("scripts.kuma_storage.require_scratch_metadata_space"), \
             patch("scripts.kuma_storage.tempfile.TemporaryDirectory",
                   side_effect=OSError(errno.ENOSPC, "No space left on device")):
            with self.assertRaises(OSError):
                storage.preflight(self.root / "home", run_root, policy="scratch")

    def test_quota_units_and_pending_allocations(self):
        report = "\n".join([
            "mmlsquota:user:HEADER:version:reserved:reserved:filesystemName:quotaType:id:name:blockUsage:blockQuota:blockLimit:blockInDoubt:blockGrace:",
            "mmlsquota:user:0:1:::shome:USR:290089:vagrawal:92683176:0:104857600:1024:none:"])
        self.assertEqual(parse_home_quota(report), (104857600 - 92683176 - 1024) * 1024)

    def test_only_complete_torch_saves_are_mirrored(self):
        run = self.attempt("checkpoint")
        folder = run / "base/base_checkpoints/checkpoint"
        folder.mkdir(parents=True)
        model = folder / "model_000250.pt"
        optim = folder / "optim_000250_rank0.pt"
        meta = folder / "meta_000250.json"
        meta.write_text('{"step":250}')
        model.write_bytes(b"unfinished save")
        with zipfile.ZipFile(optim, "w") as z:
            z.writestr("archive/data.pkl", "closed optimizer")
        mirror_checkpoints(run, self.archives)
        self.assertFalse((self.archives / run.name).exists())
        with zipfile.ZipFile(model, "w") as z:
            z.writestr("archive/data.pkl", "closed model")
        mirror_checkpoints(run, self.archives)
        for source in (model, optim, meta):
            target = self.archives / run.name / source.relative_to(run)
            self.assertEqual(digest(source), digest(target))

    def test_full_archive_includes_raw_data_and_rejects_corrupted_source(self):
        run = self.attempt("prep")
        (run / "base/raw").mkdir()
        (run / "base/raw/shard.parquet").write_bytes(b"raw source snapshot")
        seal(run)
        target = archive_run(run, self.archives)
        receipt = json.loads((self.root / "home/archive_receipts/prep.json").read_text())
        self.assertEqual(receipt["raw_hashes"]["shard.parquet"]["sha256"], digest(target / "base/raw/shard.parquet"))
        (run / "base/data/doc.txt").write_text("changed source")
        with self.assertRaisesRegex(ValueError, "missing or changed"):
            archive_run(run, self.archives)
        self.assertEqual((target / "base/data/doc.txt").read_text(), "immutable processed training document")

    def test_imported_processed_data_is_hardlinked_to_prepared_archive(self):
        prep = self.attempt("prep")
        seal(prep)
        archive_run(prep, self.archives)
        child = self.attempt("training", [{"producer_run": "prep"}])
        shutil.copy2(prep / "base/data/doc.txt", child / "base/data/doc.txt")
        seal(child)
        archive_run(child, self.archives)
        self.assertEqual(os.stat(self.archives / "prep/base/data/doc.txt").st_ino,
                         os.stat(self.archives / "training/base/data/doc.txt").st_ino)

    def test_insufficient_quota_stops_backup_before_copying_payload(self):
        run = self.attempt("limited")
        seal(run)
        with patch("scripts.kuma_storage.available_home_bytes", return_value=GIB):
            with self.assertRaisesRegex(RuntimeError, "Home quota"):
                archive_run(run, self.archives)
        self.assertFalse((self.archives / "limited/base/data/doc.txt").exists())

    def test_scratch_archive_is_temporary_and_does_not_consume_home_quota(self):
        run = self.attempt("scratch-sealed")
        seal(run)
        archives = self.root / "scratch/archives"
        with patch("scripts.kuma_storage.available_home_bytes", side_effect=AssertionError("Home quota must not gate bulk scratch archives")):
            target = archive_run(run, archives, policy="scratch")
        self.assertEqual((run / "base/data/doc.txt").stat().st_ino,
                         (target / "base/data/doc.txt").stat().st_ino)
        receipt = json.loads((archives.parent / "archive_receipts/scratch-sealed.json").read_text())
        self.assertFalse(receipt["durable_backup"])
        self.assertEqual(receipt["storage_policy"], "scratch")

    def test_scratch_archive_still_rejects_insufficient_capacity(self):
        run = self.attempt("scratch-full")
        seal(run)
        with patch("scripts.kuma_storage.shutil.disk_usage", return_value=shutil._ntuple_diskusage(100,99,1)):
            with self.assertRaisesRegex(RuntimeError, "scratch capacity"):
                archive_run(run, self.root / "scratch/archives", policy="scratch")


class QuotaSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "quota.json"
        self.data = dict(version=1, user=getpass.getuser(), filesystem="shome",
                         query_started_at=dt.datetime.now(dt.timezone.utc).isoformat(), available_bytes=20*GIB)
        self.path.write_text(json.dumps(self.data))
        self.debit = patch.dict(storage._QUOTA_DEBIT, {"bytes":0,"last_write":0.0}, clear=True)
        self.debit.start()
        self.addCleanup(self.debit.stop)

    def test_compute_permission_denial_uses_fresh_frontend_snapshot(self):
        error = subprocess.CalledProcessError(1, ["mmlsquota"], stderr="Permission denied: mmsdrfs")
        with patch.object(storage, "query_home_quota", side_effect=error), \
                patch.dict(os.environ, {"KUMA_QUOTA_SNAPSHOT":str(self.path)}):
            self.assertEqual(storage.available_home_bytes(self.path.parent), 20*GIB)

    def test_stale_or_other_users_snapshot_fails_closed(self):
        self.data["query_started_at"] = (dt.datetime.now(dt.timezone.utc)-dt.timedelta(minutes=5)).isoformat()
        self.path.write_text(json.dumps(self.data))
        with self.assertRaisesRegex(RuntimeError, "stale"):
            storage.snapshot_home_bytes(self.path)
        self.data["query_started_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
        self.data["user"] = "someone-else"
        self.path.write_text(json.dumps(self.data))
        with self.assertRaisesRegex(RuntimeError, "identity"):
            storage.snapshot_home_bytes(self.path)

    def test_backup_writes_are_debited_until_snapshot_catches_up(self):
        self.assertEqual(storage.snapshot_home_bytes(self.path), 20*GIB)
        storage._charge_home(3*GIB)
        self.assertEqual(storage.snapshot_home_bytes(self.path), 17*GIB)
        self.data["query_started_at"] = (dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=1)).isoformat()
        self.data["available_bytes"] = 17*GIB
        self.path.write_text(json.dumps(self.data))
        self.assertEqual(storage.snapshot_home_bytes(self.path), 17*GIB)
        self.assertEqual(storage._QUOTA_DEBIT["bytes"], 0)

    def test_scratch_receipts_can_use_a_real_allocation_when_quota_query_fails(self):
        with patch.object(storage, "available_home_bytes", side_effect=RuntimeError("stale")), \
                patch.object(os, "posix_fallocate", create=True) as allocate, \
                patch.object(os, "fsync"), \
                patch.object(os, "fstat", return_value=SimpleNamespace(st_size=2*GIB, st_blocks=2*GIB//512)):
            storage.require_scratch_metadata_space(self.path.parent)
        allocate.assert_called_once()
        self.assertEqual(allocate.call_args.args[1:], (0, 2*GIB))

    def test_scratch_receipts_refuse_kernel_quota_denial_and_live_low_quota(self):
        with patch.object(storage, "available_home_bytes", side_effect=RuntimeError("stale")), \
                patch.object(os, "posix_fallocate", side_effect=OSError(errno.EDQUOT, "quota"), create=True):
            with self.assertRaises(OSError) as error:
                storage.require_scratch_metadata_space(self.path.parent)
        self.assertEqual(error.exception.errno, errno.EDQUOT)
        with patch.object(storage, "available_home_bytes", return_value=GIB), \
                patch.object(os, "posix_fallocate", create=True) as allocate:
            with self.assertRaisesRegex(RuntimeError, "need 2.00 GiB"):
                storage.require_scratch_metadata_space(self.path.parent)
        allocate.assert_not_called()


if __name__ == "__main__":
    unittest.main()
