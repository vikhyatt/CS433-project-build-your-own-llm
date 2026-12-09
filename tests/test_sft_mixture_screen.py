"""Tiny-fixture tests of the two-stage SFT mixture admission (no real data, tokenizer or GPU)."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import sft_mixture_screen as screen
from scripts.sft_scale_study import audit_packing, pipeline_row_identity
from scripts.sft_coverage_study import LIMITS

CONTROL = "gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1"


class StubTokenizer:
    """Deterministic length-from-content renderer; mask supervises all but the first 10 tokens."""

    def __init__(self, supervise=True):
        self.supervise = supervise

    def get_bos_token_id(self):
        return 0

    def render_conversation(self, conversation, max_tokens):
        n = min(max_tokens, 40 + len(conversation["messages"][1]["content"]))
        mask = [0] * 10 + [int(self.supervise)] * (n - 10)
        return [1] * n, mask


class Fixture:
    def __init__(self, rows):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        for i, name in enumerate(LIMITS):
            root = self.base / "data/sft" / name
            root.mkdir(parents=True)
            with (root / "train.jsonl").open("w") as f:
                for r in range(rows[name]):
                    f.write(json.dumps({"question": f"{name} {r}", "answer": "y" * (50 + (r * 37 + i * 11) % 400)}) + "\n")
            (root / "manifest.json").write_text(json.dumps({"fingerprint": f"fp-{name}"}))
        (self.base / "tokenizer").mkdir()
        (self.base / "tokenizer/tokenizer.pkl").write_bytes(b"stub")
        self.env = mock.patch.dict(os.environ, {"NANOCHAT_BASE_DIR": str(self.base)})

    def __enter__(self):
        self.env.start()
        return self

    def __exit__(self, *exc):
        self.env.stop()
        self.tmp.cleanup()


def run_audit(mixture, steps, tokenizer=None):
    return audit_packing(mixture, tokenizer or StubTokenizer(), horizons=(steps,),
                         source_shares={n: 0.0 for n in LIMITS}, coverage_limits=LIMITS, share_tolerance=None)


ROWS = {"gsm8k_full": 300, "mbpp_full": 40, "tinygsm_full": 3000, "metamathqa_full": 1500,
        "magicoder_full": 600, "smoltalk_full": 3000}


class ParseTests(unittest.TestCase):
    def test_accepts_control_and_rejects_invalid_specs(self):
        self.assertEqual(screen.parse_mixture(CONTROL)["gsm8k_full"], 2.0)
        bad = [CONTROL.replace("metamathqa_full:1", "metamathqa_full:1.5"),     # above limit
               CONTROL.replace("smoltalk_full:1", "smoltalk_full:0"),           # absent source
               CONTROL.replace(",smoltalk_full:1", ""),                         # missing source
               CONTROL + ",smoltalk_full:0.5",                                   # duplicate
               CONTROL.replace("mbpp_full", "mbpp"),                             # unknown
               CONTROL.replace("smoltalk_full:1", "smoltalk_full:nan")]
        for spec in bad:
            with self.assertRaises(ValueError, msg=spec):
                screen.parse_mixture(spec)


class IdentityTests(unittest.TestCase):
    def test_duplicate_and_fractional_views_map_to_physical_rows(self):
        with Fixture(ROWS):
            from tasks.registry import build_sft_mixture
            train, _, _ = build_sft_mixture("gsm8k_full:2,mbpp_full:1.5,tinygsm_full:0.5,"
                                            "metamathqa_full:1,magicoder_full:1,smoltalk_full:1")
            gsm = [t for t in train.tasks if Path(getattr(t, "filepath", getattr(getattr(t, "task", None), "filepath", ""))).parent.name == "gsm8k_full"]
            self.assertEqual(len(gsm), 2)
            self.assertEqual(pipeline_row_identity(gsm[0], 17), pipeline_row_identity(gsm[1], 17))
            views = [t for t in train.tasks if hasattr(t, "task")]
            self.assertEqual({len(v) for v in views}, {20, 1500})  # 0.5 x 40 MBPP, 0.5 x 3000 TinyGSM
            for v in views:
                name, row = pipeline_row_identity(v, len(v) - 1)
                self.assertEqual(row, len(v) - 1)
                self.assertIn(name, ("mbpp_full", "tinygsm_full"))


class ReplayTests(unittest.TestCase):
    def test_valid_mixture_passes_independent_checks(self):
        with Fixture(ROWS):
            report = run_audit(CONTROL, 2)["2"]
            weights = screen.parse_mixture(CONTROL)
            screen.independent_checks(report, 2, weights, ROWS)
            for name, cov in report["coverage"].items():
                # consumed presentations, never the reader's prefetched buffer
                self.assertEqual(cov["presentations"], report["per_source"][name]["conversations"])
                self.assertLessEqual(cov["max_presentations"], LIMITS[name])
            self.assertAlmostEqual(sum(report["occupied_position_shares"].values()), 1.0)

    def test_stream_digest_is_deterministic(self):
        with Fixture(ROWS):
            digests = []
            for _ in range(2):
                h = screen.StreamHasher(1)
                audit_packing(CONTROL, StubTokenizer(), horizons=(2,), source_shares={n: 0.0 for n in LIMITS},
                              coverage_limits=LIMITS, share_tolerance=None, on_microbatch=h)
                digests.append((h.prefix.hexdigest(), h.full.hexdigest(), h.microbatches))
            self.assertEqual(digests[0], digests[1])
            self.assertEqual(digests[0][2], 32)

    def test_too_small_pool_is_rejected(self):
        small = {k: max(2, v // 10) for k, v in ROWS.items()}
        with Fixture(small):
            with self.assertRaises(ValueError) as ctx:
                run_audit(CONTROL, 2)
            self.assertRegex(str(ctx.exception), "exhausted|Coverage policy violation")

    def test_limit_one_source_repeat_is_rejected(self):
        # Pool just below one step: the generator wraps before consumption reaches the pool size.
        with Fixture({k: v // 4 for k, v in ROWS.items()}):
            with self.assertRaises(ValueError):
                run_audit(CONTROL, 2)

    def test_zero_supervision_is_rejected(self):
        with Fixture(ROWS):
            with self.assertRaisesRegex(ValueError, "zero-supervision"):
                run_audit(CONTROL, 1, StubTokenizer(supervise=False))

    def test_share_tolerance_default_still_enforced(self):
        with Fixture(ROWS):
            with self.assertRaisesRegex(ValueError, "deviates"):
                audit_packing(CONTROL, StubTokenizer(), horizons=(1,), source_shares={n: 0.0 for n in LIMITS},
                              coverage_limits=LIMITS)

    def test_independent_checks_catch_tampering(self):
        with Fixture(ROWS):
            report = run_audit(CONTROL, 1)["1"]
        weights = screen.parse_mixture(CONTROL)
        for mutate in (lambda r: r["coverage"]["tinygsm_full"].update(max_presentations=2),
                       lambda r: r["coverage"]["magicoder_full"].update(presentations=1),
                       lambda r: r["totals"].update(padding_positions=r["totals"]["padding_positions"] + 1),
                       lambda r: r["per_source"].pop("mbpp_full")):
            tampered = json.loads(json.dumps(report))
            mutate(tampered)
            with self.assertRaises((ValueError, KeyError)):
                screen.independent_checks(tampered, 1, weights, ROWS)


class AdmissionTests(unittest.TestCase):
    def test_recipe_flags_must_equal_fixed_control(self):
        args = [f"--{k}={v}" for k, v in screen.FIXED_SFT.items()] + [f"--mixture={CONTROL}",
                                                                       "--output-tag={run_id}", "--run=x"]
        ev = [f"--{k}={v}" for k, v in screen.OFFICIAL_EVAL.items()] + ["--model=sft:{run_id}"]
        recipe = {"stages": [{"name": "packing-admission", "module": "scripts.sft_mixture_screen",
                              "args": ["admit"]},
                             {"name": "sft", "module": "scripts.chat_sft", "args": args},
                             {"name": "evaluate", "module": "scripts.evaluate", "args": ev}]}
        with tempfile.TemporaryDirectory() as d:
            run = Path(d)
            (run / "recipe.json").write_text(json.dumps(recipe))
            screen.check_recipe(run, CONTROL, 768)
            for old, new in (("--init-lr-frac=0.8", "--init-lr-frac=1.0"), (f"--mixture={CONTROL}", "--mixture=x")):
                changed = json.loads(json.dumps(recipe))
                changed["stages"][1]["args"] = [new if a == old else a for a in args]
                (run / "recipe.json").write_text(json.dumps(changed))
                with self.assertRaises(ValueError):
                    screen.check_recipe(run, CONTROL, 768)


if __name__ == "__main__":
    unittest.main()
