"""Recorder integration checks using tiny subprocesses, never model training."""
import argparse
import ast
import contextlib
import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

from scripts import experiments as exp

REPO = exp.ROOT


class RecorderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "repo"
        self.root.mkdir()
        (self.root / "scripts").mkdir()
        (self.root / ".gitignore").write_text("__pycache__/\n")
        # Allowed module name, trivial independent implementation in an isolated checkout.
        (self.root / "scripts/plan_budget.py").write_text(
            "import os, pathlib, sys\n"
            "p = pathlib.Path(os.environ['NANOCHAT_BASE_DIR']) / 'marker.txt'\n"
            "p.write_text('stage executed')\n"
            "print('diagnostic subprocess')\n"
            "if '--fail' in sys.argv: sys.exit(7)\n")
        self.recipe = {"version": 1, "owner": "tester", "track": "smoke",
                       "hypothesis": "Test recorder", "control": "test only",
                       "changes": [], "selection_rule": "no model", "inputs": [],
                       "stages": [self.stage("first")]}
        self.recipe_path = self.root / "recipe.json"
        self.save_recipe()
        self.git("init", "-q")
        self.git("add", ".")
        self.commit()
        self.root_patch = patch.object(exp, "ROOT", self.root)
        self.root_patch.start()
        self.addCleanup(self.root_patch.stop)
        self.probe_patch = patch.object(exp, "probe", return_value={"test_fixture": True})
        self.probe_patch.start()
        self.addCleanup(self.probe_patch.stop)
        self.args = argparse.Namespace(command="run", recipe=str(self.recipe_path),
                                       id="attempt-01", output=str(Path(self.temp.name) / "archive"), nproc=1)
        self.run_dir = Path(self.args.output) / self.args.id

    def stage(self, name, args=None):
        return dict(name=name, module="scripts.plan_budget", distributed=False, args=args or [])

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, check=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def commit(self):
        self.git("-c", "user.name=Recorder Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "isolated test fixture")

    def save_recipe(self):
        self.recipe_path.write_text(json.dumps(self.recipe))

    def update_recipe(self):
        self.save_recipe()
        self.git("add", "recipe.json")
        self.commit()

    def test_execution_export_integrity_and_no_overwrite(self):
        exp.run(self.args)
        record = json.loads((self.run_dir / "run.json").read_text())
        self.assertEqual(record["status"], "executed")
        self.assertEqual(record["stages"][0]["exit_code"], 0)
        self.assertTrue((self.run_dir / "source.tar").stat().st_size > 0)
        exp.verify(self.run_dir)
        with self.assertRaises(FileExistsError):
            exp.run(self.args)
        (self.root / "experiments/records").mkdir(parents=True)
        exp.export(argparse.Namespace(run_dir=str(self.run_dir), uri="test://archive/attempt-01"))
        self.assertIn("awaiting review", (self.root / "experiments/records/attempt-01/review.md").read_text())
        (self.run_dir / "base/marker.txt").write_text("tampered")
        with self.assertRaisesRegex(ValueError, "missing or changed"):
            exp.verify(self.run_dir)

    def test_failed_scratch_attempt_exports_small_evidence_outside_checkout(self):
        self.recipe["stages"] = [self.stage("first", ["--fail"])]
        self.update_recipe()
        with patch.dict("os.environ", {"KUMA_ARCHIVE_POLICY": "scratch"}):
            with self.assertRaises(RuntimeError):
                exp.run(self.args)
        home_records = Path(self.temp.name) / "home/records"
        exp.export(argparse.Namespace(run_dir=str(self.run_dir), uri=self.run_dir.as_uri()), record_root=home_records)
        compact = home_records / self.args.id
        self.assertEqual(json.loads((compact / "run.json").read_text())["status"], "failed")
        locator = json.loads((compact / "archive.json").read_text())
        self.assertFalse(locator["durable_backup"])
        self.assertFalse((self.root / "experiments/records").exists())
        self.assertFalse((compact / "base/marker.txt").exists())

    def test_failure_seals_evidence_and_skips_remaining_stages(self):
        self.recipe["stages"] = [self.stage("first", ["--fail"]), self.stage("never")]
        self.update_recipe()
        with self.assertRaisesRegex(RuntimeError, "exit code 7"):
            exp.run(self.args)
        record = json.loads((self.run_dir / "run.json").read_text())
        self.assertEqual(record["status"], "failed")
        self.assertEqual(record["stages"][0]["exit_code"], 7)
        self.assertFalse((self.run_dir / "logs/never.log").exists())
        exp.verify(self.run_dir)

    def test_dirty_checkout_rejected_before_output_creation(self):
        (self.root / "untracked.py").write_text("# new file")
        with self.assertRaisesRegex(ValueError, "dirty"):
            exp.run(self.args)
        self.assertFalse(self.run_dir.exists())

    def test_import_hash_mismatch_fails_before_any_stage(self):
        parent = Path(self.temp.name) / "parent"
        parent.mkdir()
        (parent / "weights").write_bytes(b"saved bytes")
        self.recipe["inputs"] = [dict(source=str(parent), destination="tokenizer", sha256="0" * 64,
                                      producer_run="parent", uri="test://parent")]
        self.update_recipe()
        with self.assertRaisesRegex(ValueError, "Input hash mismatch"):
            exp.run(self.args)
        self.assertEqual(json.loads((self.run_dir / "run.json").read_text())["stages"], [])
        exp.verify(self.run_dir)

    def test_verified_parent_is_copied_and_isolated(self):
        parent = Path(self.temp.name) / "parent"
        parent.mkdir()
        (parent / "tokenizer.bin").write_bytes(b"fixed tokenizer")
        self.recipe["inputs"] = [dict(source=str(parent), destination="tokenizer", sha256=exp.tree_hash(parent),
                                      producer_run="parent", uri="test://parent")]
        self.update_recipe()
        exp.run(self.args)
        (parent / "tokenizer.bin").write_bytes(b"changed source after run")
        self.assertEqual((self.run_dir / "base/tokenizer/tokenizer.bin").read_bytes(), b"fixed tokenizer")
        exp.verify(self.run_dir)

    def test_single_file_import_preserves_name_and_bytes(self):
        source = Path(self.temp.name)/'allocation.json'
        source.write_text('{"fixture": true}')
        self.recipe['inputs'] = [dict(source=str(source),destination='audit/prior_code/allocation.json',
            sha256=exp.tree_hash(source),producer_run='test-fixture',uri='test://fixture')]
        self.update_recipe()
        exp.run(self.args)
        target = self.run_dir/'base/audit/prior_code/allocation.json'
        self.assertEqual(exp.tree_hash(target),exp.tree_hash(source))
        self.assertEqual(target.read_bytes(),source.read_bytes())
        exp.verify(self.run_dir)

    def test_input_preflight_rejects_raw_file_hash(self):
        source = Path(self.temp.name) / 'weights.pt'
        source.write_bytes(b'checkpoint fixture')
        self.recipe['inputs'] = [dict(source=str(source), destination='model/weights.pt',
            sha256=exp.digest(source), producer_run='fixture', uri='test://fixture')]
        self.save_recipe()
        with self.assertRaisesRegex(ValueError, 'not a raw file SHA256'):
            exp.check_inputs([self.recipe_path])
        self.assertFalse(self.run_dir.exists())

    def test_input_preflight_accepts_recorder_tree_hash(self):
        source = Path(self.temp.name) / 'weights.pt'
        source.write_bytes(b'checkpoint fixture')
        self.recipe['inputs'] = [dict(source=str(source), destination='model/weights.pt',
            sha256=exp.tree_hash(source), producer_run='fixture', uri='test://fixture')]
        self.save_recipe()
        result = exp.check_inputs([self.recipe_path, self.recipe_path])
        self.assertEqual(result['unique_sources'], 1)
        self.assertTrue(all(r['all_input_tree_hashes_match'] for r in result['recipes']))

    def test_single_file_rename_rejected_before_attempt_creation(self):
        source = Path(self.temp.name)/'allocation.json'
        source.write_text('{"fixture": true}')
        self.recipe['inputs'] = [dict(source=str(source),destination='audit/prior_code_capacity.json',
            sha256=exp.tree_hash(source),producer_run='test-fixture',uri='test://fixture')]
        self.update_recipe()
        with self.assertRaisesRegex(ValueError,'preserve basename'):
            exp.run(self.args)
        self.assertFalse(self.run_dir.exists())

    def test_remote_file_rename_detected_from_producer_index(self):
        record = self.root/'experiments/records/test-producer'
        record.mkdir(parents=True)
        (record/'artifacts.json').write_text(json.dumps({'metrics/allocation.json':dict(bytes=2,sha256='a'*64)}))
        self.recipe['inputs'] = [dict(source='/unmounted/archives/test-producer/metrics/allocation.json',
            destination='audit/renamed.json',sha256='a'*64,producer_run='test-producer',uri='test://fixture')]
        self.save_recipe()
        with self.assertRaisesRegex(ValueError,'preserve basename'):
            exp.load_recipe(self.recipe_path)

    def test_nested_input_destinations_rejected_before_copying(self):
        self.recipe['inputs'] = [dict(source='/remote/'+str(i),destination=dest,
            sha256='a'*64,producer_run='test-fixture',uri='test://fixture')
            for i,dest in enumerate(['audit/allocation.json','audit'])]
        self.save_recipe()
        with self.assertRaisesRegex(ValueError,'Overlapping input destinations'):
            exp.load_recipe(self.recipe_path)

    def test_paths_and_training_gates(self):
        self.recipe["inputs"] = [dict(source="anything", destination="../escape", sha256="0" * 64,
                                      producer_run="parent", uri="test://parent")]
        self.save_recipe()
        with self.assertRaisesRegex(ValueError, "destination"):
            exp.load_recipe(self.recipe_path)
        self.recipe["inputs"] = []
        self.recipe["stages"][0]["module"] = "scripts.base_train"
        self.save_recipe()
        with self.assertRaisesRegex(ValueError, "budget and FLOP"):
            exp.load_recipe(self.recipe_path)


class ReferenceTests(unittest.TestCase):
    def test_reference_flags_match_real_parsers_and_distributed_launch(self):
        recipe = exp.load_recipe(REPO / "configs/experiments/team_baseline_v1.json")
        for stage in recipe["stages"]:
            source = ast.parse((REPO / (stage["module"].replace(".", "/") + ".py")).read_text())
            options = {arg.value for node in ast.walk(source)
                       if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                       and node.func.attr == "add_argument"
                       for arg in node.args if isinstance(arg, ast.Constant) and isinstance(arg.value, str)}
            for arg in stage["args"]:
                self.assertIn(arg.split("=", 1)[0], options)
        cmds = exp.commands(recipe, "example", Path("/tmp/archive/example"), 2)
        pretrain = next(c for c in cmds if c["name"] == "pretrain")["argv"]
        self.assertIn("--nproc_per_node=2", pretrain)
        self.assertIn("--model-tag=example", pretrain)
        self.assertIn("--", pretrain)
        evaluation = next(c for c in cmds if c["name"] == "evaluate")["argv"]
        self.assertNotIn("torch.distributed.run", evaluation)
        self.assertIn("--batch-size=256", evaluation)

    def test_nominal_budget_gate_rejects_over_budget_plan(self):
        fake = types.ModuleType("scripts.plan_budget")
        fake.cost = lambda plan: dict(total=3.01e18, budget=3e18)
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / "plan.json"
            plan.write_text("{}")
            with patch.dict(sys.modules, {"scripts.plan_budget": fake}), \
                    patch.object(sys, "argv", ["experiment_budget", "--plan", str(plan)]), \
                    contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(SystemExit, "exceeds nominal"):
                    runpy.run_path(str(REPO / "scripts/experiment_budget.py"), run_name="__main__")


if __name__ == "__main__":
    unittest.main()
