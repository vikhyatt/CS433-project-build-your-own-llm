"""runs/experiment.sh must match the recorded lineage of the submission candidate (scripts/verify_runner.py)."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RunnerMatchesLineage(unittest.TestCase):

    def test_verify_runner_passes(self):
        out = subprocess.run([sys.executable, "-m", "scripts.verify_runner"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout[-3000:] + out.stderr[-2000:])

    def test_tiny_mode_is_opt_in(self):
        text = (ROOT / "runs/experiment.sh").read_text()
        self.assertIn('if [ "${REPRO_SCALE:-}" = "tiny" ]; then', text)
        self.assertIn("PT_ITERS=5176\n", text)


if __name__ == "__main__":
    unittest.main()
