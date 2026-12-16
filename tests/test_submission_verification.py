"""Check final source pins and reject unsafe package payloads without loading weights."""
import hashlib
import io
import json
from pathlib import Path
import tarfile
import tempfile
import subprocess
import unittest

from scripts.verify_submission import check_archive, check_sources, digest


class SubmissionVerificationTests(unittest.TestCase):
    def test_verification_card_is_in_the_git_export(self):
        from scripts.verify_submission import CARD, ROOT
        subprocess.run(['git', 'ls-files', '--error-unmatch', str(CARD.relative_to(ROOT))],
                       cwd=ROOT, stdout=subprocess.DEVNULL, check=True)

    def test_current_submission_source_identity(self):
        self.assertGreater(check_sources()['protected_files'], 20)

    def test_source_corruption_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'fixed.py').write_bytes(b'original')
            card = {'protected_files': {'fixed.py': digest(root / 'fixed.py')}, 'recipe_files': {}}
            check_sources(root, card)
            (root / 'fixed.py').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'source mismatch'):
                check_sources(root, card)

    def test_tar_traversal_is_rejected_before_extraction(self):
        with tempfile.TemporaryDirectory() as temporary:
            archive = Path(temporary) / 'bad.tar'
            with tarfile.open(archive, 'w') as stream:
                entry = tarfile.TarInfo('../escape');entry.size = 3
                stream.addfile(entry, io.BytesIO(b'bad'))
            card = {'package': {'bytes': archive.stat().st_size, 'sha256': digest(archive), 'files': {}}}
            with self.assertRaisesRegex(ValueError, 'Unsafe archive'):
                check_archive(archive, card)
