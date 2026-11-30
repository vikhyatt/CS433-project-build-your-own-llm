"""Create an immutable training recipe from hash-verified prepared baseline assets."""
from __future__ import annotations
import argparse
import copy
import json
from pathlib import Path
from scripts.experiments import ROOT, digest, load_recipe, tree_hash, verify


def make_recipe(prepared_run, design="baseline", control=None, prepared_archive=None):
    prepared_run = Path(prepared_run).resolve()
    verify(prepared_run)
    record = json.loads((prepared_run / "run.json").read_text())
    durable_uri = prepared_run.as_uri()
    if prepared_archive is not None:
        prepared_archive = Path(prepared_archive).resolve()
        verify(prepared_archive)
        if digest(prepared_archive / "artifacts.json") != digest(prepared_run / "artifacts.json"):
            raise ValueError("Prepared home archive does not match the scratch source")
        durable_uri = prepared_archive.as_uri()
    standard_prep = load_recipe(ROOT / "configs/experiments/kuma_prepare_baseline_v1.json")
    if record["status"] != "executed" or record["recipe"]["stages"] != standard_prep["stages"] or record["recipe"]["inputs"]:
        raise ValueError("Expected completed baseline data/tokenizer preparation")
    hashes = json.loads((prepared_run / "source_hashes.json").read_text())
    for name in ("configs/data/baseline.json", "nanochat/datapipe.py", "scripts/prepare_data.py",
                 "nanochat/tokenizer.py", "scripts/tok_train.py", "data/val/math_val.jsonl", "data/val/code_val.jsonl"):
        if hashes.get(name) != digest(ROOT / name):
            raise ValueError(f"Prepared assets were produced with different source: {name}")
    expected = json.loads((ROOT / "configs/data/baseline.json").read_text())
    data = prepared_run / "base/data"
    for kind, specs in (("pretrain", expected["pretrain"]), ("sft", expected["sft"])):
        for name, spec in specs.items():
            manifest = data / ("sft" if kind == "sft" else "") / name / "manifest.json"
            item = json.loads(manifest.read_text())
            if item["spec"] != spec:
                raise ValueError(f"Source {name} differs from baseline")
    recipe = copy.deepcopy(load_recipe(ROOT / "configs/experiments/team_baseline_v1.json"))
    recipe["owner"] = "vagrawal"
    recipe["changes"] = ["Operational instrumentation only: online W&B, hash-pinned prepared assets, and periodic pretraining checkpoints every 250 steps; baseline training hyperparameters and final-checkpoint selection unchanged."]
    recipe["inputs"] = []
    for name in ("data", "tokenizer"):
        source = prepared_run / "base" / name
        recipe["inputs"].append(dict(source=str(source), destination=name, sha256=tree_hash(source),
                                     producer_run=record["id"], uri=durable_uri))
    recipe["stages"] = [s for s in recipe["stages"] if s["name"] not in ("data", "tokenizer")]
    for stage in recipe["stages"]:
        stage["args"] = [f"--run={{run_id}}-{stage['name']}" if a == "--run=dummy" else a
                         for a in stage["args"]]
        if stage["name"] == "pretrain":
            stage["args"] = ["--save-every=250" if a == "--save-every=-1" else a for a in stage["args"]]
    if design == "web-2x":
        if control is None:
            raise ValueError("The scaling experiment requires the completed baseline control")
        control = Path(control).resolve()
        verify(control)
        prior = json.loads((control / "run.json").read_text())
        result = json.loads((control / "metrics/final.json").read_text())
        if prior["status"] != "executed" or result["summary"]["num_problems"] != 638 or not result["budget"]["within_budget"]:
            raise ValueError("Baseline control must have a completed full evaluation and valid budget")
        recipe.update(track="data", control=prior["id"],
                      hypothesis="At fixed architecture, corpus bytes and SFT procedure, doubling pretraining exposure improves full validation accuracy; compare loss and source repetition to assess saturation.",
                      changes=["Pretraining steps 2520 -> 5040, tokens 1,321,205,760 -> 2,642,411,520; same LR schedule rule over a longer horizon. More compute; not an iso-FLOP data-quality comparison."])
        for stage in recipe["stages"]:
            stage["args"] = [a.replace("configs/plans/team_baseline_v1.json", "configs/plans/kuma_web_2x_v1.json")
                             .replace("--num-iterations=2520", "--num-iterations=5040")
                             .replace("--model-step=2520", "--model-step=5040") for a in stage["args"]]
    elif design != "baseline":
        raise ValueError("Unknown design")
    # This also rejects a recipe accidentally targeting a different fixed tokenizer.
    return recipe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared-run", required=True)
    parser.add_argument("--prepared-archive", help="Verified durable archive for replay/input discovery")
    parser.add_argument("--design", choices=("baseline", "web-2x"), default="baseline")
    parser.add_argument("--control-run")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    recipe = make_recipe(args.prepared_run, args.design, args.control_run, args.prepared_archive)
    with Path(args.out).open("x") as f:
        json.dump(recipe, f, indent=2)
        f.write("\n")
    print(args.out)


if __name__ == "__main__":
    main()
