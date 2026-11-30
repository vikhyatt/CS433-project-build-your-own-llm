"""Exercise real backup copies, raw-data integrity, quota gates and closed saves."""
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from scripts.experiments import digest, seal
from scripts.kuma_storage import GIB, archive_run, mirror_checkpoints, parse_home_quota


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


if __name__ == "__main__":
    unittest.main()
