import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from scripts.download_submission import download


class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.output = Path(self.temporary.name) / 'package.tar'
        self.payload = b'checksum-protected archive'
        self.package = {'bytes': len(self.payload), 'sha256': hashlib.sha256(self.payload).hexdigest(),
                        'download_url': 'https://example.invalid/model'}

    def test_verified_download_is_atomic_and_existing_match_needs_no_network(self):
        download(self.output, self.package, lambda *a, **k: io.BytesIO(self.payload))
        self.assertEqual(self.output.read_bytes(), self.payload)
        self.assertFalse(self.output.with_name('package.tar.part').exists())
        download(self.output, self.package, lambda *a, **k: self.fail('Already verified file must not download'))

    def test_incorrect_download_is_not_published(self):
        with self.assertRaisesRegex(ValueError, 'checksum/size'):
            download(self.output, self.package, lambda *a, **k: io.BytesIO(b'bad'))
        self.assertFalse(self.output.exists())
        self.assertFalse(self.output.with_name('package.tar.part').exists())

    def test_existing_other_file_is_preserved(self):
        self.output.write_bytes(b'original')
        with self.assertRaises(FileExistsError):
            download(self.output, self.package)
        self.assertEqual(self.output.read_bytes(), b'original')
