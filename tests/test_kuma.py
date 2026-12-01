"""Cheap checks for cluster resource requests and result-audit failure cases."""
import copy
from pathlib import Path
import unittest
from scripts.analyze_experiment import audit
from scripts.experiments import ROOT, load_recipe


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.suite, self.outputs, subsets = [], [], {}
        # Unequal subset sizes deliberately expose accidental pooled accuracy.
        for family, subset, n, wins in (("math", "arithmetic", 4, 2), ("math", "gsm8k_easy", 2, 0),
                                        ("code", "python_math", 3, 3), ("code", "mbpp_easy", 1, 0)):
            key = f"{family}/{subset}"
            subsets[key] = dict(n=n, accuracy=wins/n)
            for i in range(n):
                item = dict(id=f"{key}/{i}", family=family, subset=subset)
                self.suite.append(item)
                self.outputs.append({**item, "correct": i < wins, "output": "a diagnostic answer", "extracted": None})
        self.result = dict(summary=dict(num_problems=10, subsets=subsets,
                                       families=dict(math=0.25, code=0.5), final_score=0.375))

    def test_equal_subset_weighting_and_error_indicators(self):
        counts, wins, diagnostics = audit(self.result, self.outputs, self.suite)
        self.assertEqual(sum(counts.values()), 10)
        self.assertEqual(sum(wins.values()), 5)
        self.assertEqual(diagnostics["math/gsm8k_easy"]["missing_extracted_answer"], 2)

    def test_pooled_score_is_rejected(self):
        self.result["summary"]["final_score"] = 0.5
        with self.assertRaisesRegex(ValueError, "Final score"):
            audit(self.result, self.outputs, self.suite)

    def test_duplicate_and_missing_problem_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "problem IDs"):
            audit(self.result, self.outputs[:-1], self.suite)
        with self.assertRaisesRegex(ValueError, "problem IDs"):
            audit(self.result, self.outputs + [self.outputs[0]], self.suite)

    def test_changed_correctness_and_subset_rejected(self):
        rows = copy.deepcopy(self.outputs)
        rows[0]["correct"] = 1
        with self.assertRaisesRegex(ValueError, "correctness schema"):
            audit(self.result, rows, self.suite)
        rows = copy.deepcopy(self.outputs)
        rows[0]["subset"] = "other"
        with self.assertRaisesRegex(ValueError, "Problem group"):
            audit(self.result, rows, self.suite)


class ClusterContractTests(unittest.TestCase):
    def test_all_cluster_requests_use_user_account_partition_and_live_qos(self):
        for path in (ROOT / "runs/kuma").glob("*.sbatch"):
            script = path.read_text()
            for option in ("--account=cs-433", "--partition=l40s", "--qos=academic", "--gres=gpu:1"):
                self.assertIn(f"#SBATCH {option}", script, path.name)
            self.assertIn("#SBATCH --output=/home/vagrawal/cs433-llm/slurm/", script)
            self.assertNotIn("/work/cs-433/", script)

    def test_smoke_and_preparation_recipes_are_loadable(self):
        for name in ("kuma_smoke_v1", "kuma_prepare_baseline_v1"):
            recipe = load_recipe(ROOT / f"configs/experiments/{name}.json")
            self.assertEqual(recipe["owner"], "vagrawal")
        prep = load_recipe(ROOT / "configs/experiments/kuma_prepare_baseline_v1.json")
        self.assertEqual([s["module"] for s in prep["stages"]], ["scripts.prepare_data", "scripts.tok_train"])

    def test_accounting_retry_preserves_baseline_training_and_inputs(self):
        prior = load_recipe(ROOT / "configs/experiments/20261130-vagrawal-baseline-03-baseline.json")
        retry = load_recipe(ROOT / "configs/experiments/20261130-vagrawal-baseline-04-baseline.json")
        for field in ("inputs", "stages", "selection_rule", "track"):
            self.assertEqual(prior[field], retry[field], field)

    def test_accounting_smoke_checks_actual_baseline_before_training(self):
        recipe = load_recipe(ROOT / "configs/experiments/kuma_flops_smoke_v2.json")
        self.assertEqual([s["name"] for s in recipe["stages"]], ["flops-small", "flops-baseline", "smoke"])
        baseline = recipe["stages"][1]
        self.assertEqual(baseline["module"], "scripts.check_flops")
        self.assertIn("--depth=12", baseline["args"])
        self.assertIn("--max-seq-len=1024", baseline["args"])
        self.assertFalse(any(a.startswith("--tolerance") for stage in recipe["stages"] for a in stage["args"]))

    def test_twofold_exposure_changes_only_declared_stage_arguments(self):
        base = load_recipe(ROOT / "configs/experiments/20261130-vagrawal-baseline-04-baseline.json")
        scale = load_recipe(ROOT / "configs/experiments/20261201-vagrawal-web2x-01.json")
        self.assertEqual(scale["inputs"], base["inputs"])
        self.assertEqual(scale["selection_rule"], base["selection_rule"])
        self.assertEqual(scale["control"], "20261130-vagrawal-baseline-04-baseline-a01")
        for before, after in zip(base["stages"], scale["stages"]):
            expected = [a.replace("configs/plans/team_baseline_v1.json", "configs/plans/kuma_web_2x_v1.json").replace("--num-iterations=2520", "--num-iterations=5040").replace("--model-step=2520", "--model-step=5040") for a in before["args"]]
            self.assertEqual(expected, after["args"], before["name"])

    def test_unique_corpus_retains_fixed_tokenizer_source_and_only_expands_pretraining(self):
        import json
        baseline=json.loads((ROOT/'configs/data/baseline.json').read_text())
        expanded=json.loads((ROOT/'configs/data/20261201-fineweb8-v1.json').read_text())
        self.assertEqual(expanded['pretrain']['fineweb'],baseline['pretrain']['fineweb'])
        self.assertEqual(expanded['sft'],baseline['sft'])
        self.assertEqual(expanded['pretrain']['fineweb_expanded'],{'registry':'fineweb','num_shards':8})
        mixture=json.loads((ROOT/'configs/mixtures/20261201-fineweb8-v1.json').read_text())
        self.assertEqual(mixture['sources'],{'fineweb_expanded':1.0})
        smoke=load_recipe(ROOT/'configs/experiments/kuma_unique_smoke_v1.json')
        self.assertEqual(smoke['stages'][-1]['args'],['--max-source-epochs=1'])


if __name__ == "__main__":
    unittest.main()
