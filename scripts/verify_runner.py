"""Static verification of runs/experiment.sh against the recorded lineage of the submission candidate (CPU, no data).

Runs the runner with DRY_RUN=1 and no other environment override, parses every command it would execute and checks:
  1. every training/data command equals, flag by flag, the command recorded in the recipe of the attempt that produced
     that lineage stage, and the values the checkpoint itself recorded (user_config / compute ledger);
     only run/checkpoint naming flags may differ (model-tag, output-tag, run, model, output, save-outputs);
  2. every file the runner references exists in the repository;
  3. the candidate's ledger chain (base_train -> sft -> rl) and its data fingerprints are consistent with the
     committed manifests of every lineage source;
  4. the executed code differs from this commit only in the documented, default-off files, and protected files are
     identical (experiments/report/reproducibility.md explains each difference).
Inputs are committed files only: experiments/report/lineage/ (unchanged copies of amoussi's recipes, run records,
checkpoint metadata and manifests) and experiments/records/20261210-achkrou-c4-rl-m20r-a01/.
Exit code 0 = PASS. Writes nothing unless --report is given.

    python -m scripts.verify_runner [--report experiments/report/verify_runner.json]
"""
import argparse
import hashlib
import json
import math
import os
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIN = ROOT / "experiments/report/lineage"
PT = LIN / "20261209-pretraining-pt10-f1-a01"
SFT = LIN / "20261210-pretraining-pt15-f1-a01"
SFTDATA = LIN / "20261209-pretraining-pt08-r0-a01"
RL = ROOT / "experiments/records/20261210-achkrou-c4-rl-m20r-a01"
RL_META = RL / "base/chatrl_checkpoints/20261210-achkrou-c4-rl-m20r-a01/meta_000418.json"
CANDIDATE_SHA256 = "ef939a2a4c5eb3be225f3293f4da950269c7d720d9c0eb66cb2bea69f1d2977d"
NAMING = {"model-tag", "output-tag", "run", "model", "output", "save-outputs"}
# Executed files that differ from this commit; each difference is a default-off option or harness code, see
# experiments/report/reproducibility.md ("Code used by the runner").
DOCUMENTED_CODE_DIFFS = {
    "scripts/base_train.py": "amoussi PT08 --anneal-* options (default off; not passed by the runner)",
    "nanochat/compute_mixture.py": "amoussi PT08 mixture phases (default None = original rule)",
    "scripts/chat_sft.py": "amoussi PT12 --tool-start-weight (default 1.0 = original loss call)",
    "scripts/experiments.py": "recorder module allowlist only",
    "scripts/sft_scale_study.py": "team audit harness, not called by the runner",
    "scripts/rl_campaign.py": "achkrou admission/evaluation harness (--spec), not called by the runner",
    "scripts/sft_mixture_screen.py": "achkrou admission harness, not called by the runner",
}
PROTECTED = ["scripts/evaluate.py", "scripts/prepare_data.py", "scripts/tok_train.py", "scripts/chat_rl.py",
             "solvers/default.py", "nanochat/compute.py", "nanochat/inference.py", "nanochat/engine.py",
             "nanochat/execution.py", "nanochat/datapipe.py", "nanochat/tokenizer.py", "nanochat/optim.py",
             "nanochat/rl.py", "nanochat/rl_exclude.json", "tasks/eval_suite.py"]


def read(p):
    return json.loads(Path(p).read_text())


def dry_run_commands():
    env = {"PATH": os.environ["PATH"], "HOME": os.environ.get("HOME", "/tmp"), "DRY_RUN": "1"}
    out = subprocess.run(["bash", "runs/experiment.sh"], cwd=ROOT, env=env, capture_output=True, text=True, check=True)
    cmds = []
    for line in out.stdout.splitlines():
        if line.startswith("+ "):
            words = shlex.split(line[2:])
            if words[:2] == ["python", "-m"]:
                cmds.append((words[2], words[3:]))
            elif words[0] == "torchrun":
                i = words.index("-m"); rest = [w for w in words[i + 2:] if w != "--"]
                cmds.append((words[i + 1], rest))
            else:
                cmds.append((words[0], words[1:]))
    return cmds


def flags(args):
    """--key=value, --key value and bare --key (True)."""
    out, i = {}, 0
    while i < len(args):
        a = args[i]
        if not a.startswith("--"):
            raise ValueError(f"positional argument {a!r}")
        k, eq, v = a[2:].partition("=")
        if not eq:
            if i + 1 < len(args) and not args[i + 1].startswith("--"):
                v = args[i + 1]; i += 1
            else:
                v = True
        if k in out:
            raise ValueError(f"duplicate flag {k}")
        out[k] = v
        i += 1
    return out


def same_value(a, b):
    if a == b:
        return True
    try:
        return math.isclose(float(a), float(b), rel_tol=1e-12)
    except (TypeError, ValueError):
        return str(a) == str(b)


def stage(recipe, name):
    return next(s for s in read(recipe)["stages"] if s["name"] == name)


class Checks:
    def __init__(self):
        self.items = []

    def check(self, name, ok, detail=""):
        self.items.append(dict(check=name, ok=bool(ok), detail=detail))
        print(("PASS " if ok else "FAIL ") + name + (f": {detail}" if detail and not ok else ""), flush=True)


def compare(ch, label, runner_args, recorded_args, user_config=None, allowed_extra_config=None):
    r, e = flags(runner_args), flags(recorded_args)
    keys = (set(r) | set(e)) - NAMING
    diff = {k: (r.get(k), e.get(k)) for k in sorted(keys) if not same_value(r.get(k), e.get(k))}
    ch.check(f"{label}: runner flags == recorded recipe flags", not diff, json.dumps(diff))
    if user_config is not None:
        cfg_diff = {}
        for k in keys:
            ck = k.replace("-", "_")
            if ck in user_config and not same_value(r.get(k), user_config[ck]):
                cfg_diff[k] = (r.get(k), user_config[ck])
        extra = {k: v for k, v in user_config.items()
                 if k.replace("_", "-") not in r and k not in ("run", "model_tag", "output_tag", "device_type")}
        unexpected = {k: v for k, v in extra.items() if (allowed_extra_config or {}).get(k, object()) != v
                      and not (k in ("init_from",) and v is None)}
        ch.check(f"{label}: runner flags == checkpoint user_config", not cfg_diff, json.dumps(cfg_diff))
        ch.check(f"{label}: no recorded setting missing from the runner", not unexpected, json.dumps(unexpected))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--report")
    args = p.parse_args()
    ch = Checks()
    cmds = dry_run_commands()
    mods = [m for m, _ in cmds]
    expected_order = ["scripts.prepare_data", "scripts.tok_train", "scripts.prepare_data", "scripts.prepare_data",
                      "scripts.base_train", "scripts.chat_sft", "scripts.chat_rl", "mkdir", "scripts.evaluate",
                      "scripts.make_submission", "scripts.evaluate"]
    ch.check("runner stage order", mods == expected_order, str(mods))
    by = lambda i: cmds[i][1]
    text = (ROOT / "runs/experiment.sh").read_text()
    ch.check("runner starts with a bash shebang and set -e", text.startswith("#!/bin/bash") and "\nset -e\n" in text)
    ch.check("runner takes NPROC", 'NPROC="${NPROC:-1}"' in text)

    # 1. data and tokenizer
    compare(ch, "pretraining data", by(0), stage(PT / "recipe.json", "data-pretrain")["args"])
    compare(ch, "tokenizer", by(1), stage(PT / "recipe.json", "tokenizer")["args"])
    compare(ch, "SFT data", by(2), stage(SFTDATA / "recipe.json", "data-sft")["args"])
    ch.check("RL problems built with the fixed --rl path", by(3) == ["--rl"])
    # 2. training stages
    pt_meta, sft_meta, rl_meta = read(PT / "meta_005176.json"), read(SFT / "meta_000768.json"), read(RL_META)
    # fp8 / anneal-*: recorded at their default-off values (not runner flags; anneal-* exist only in amoussi's
    # base_train.py, where the default reproduces the team rule exactly; fp8 is off by default in both versions)
    compare(ch, "pretraining", by(4), stage(PT / "recipe.json", "pretrain")["args"], pt_meta["user_config"],
            allowed_extra_config={"fp8": False, "fp8_recipe": "tensorwise", "anneal_early_mixture": "",
                                  "anneal_late_mixture": "", "anneal_step": 0})
    compare(ch, "SFT", by(5), stage(SFT / "recipe.json", "sft")["args"], sft_meta["user_config"],
            allowed_extra_config={"tool_start_weight": 1.0})
    ch.check("SFT loads the step that pretraining produced", flags(by(5))["model-step"] == flags(by(4))["num-iterations"])
    compare(ch, "RL", by(6), stage(RL / "recipe.json", "rl")["args"])
    rl_stage = rl_meta["compute_ledger"]["stages"][-1]
    budget = float(flags(by(6))["math-tokens"])  # the ledger records sampled tokens: the budget plus the last step
    ch.check("RL token budget consistent with the candidate ledger",
             budget <= rl_stage["math_tokens"] <= 1.01 * budget and rl_stage["code_tokens"] == 0
             and float(flags(by(6))["code-tokens"]) == 0, f"{rl_stage['math_tokens']} / {rl_stage['code_tokens']}")
    ch.check("RL starts from the SFT final step", flags(by(6))["model-step"] == flags(by(5))["num-iterations"])
    # 3. evaluation and packaging
    official = stage(SFT / "recipe.json", "evaluate")["args"]
    compare(ch, "official evaluation", by(8), official)
    ch.check("evaluates the RL model", flags(by(8))["model"].startswith("rl:"))
    mk = flags(by(9))
    ch.check("packages the evaluated RL model", mk["model"] == flags(by(8))["model"] and mk["runner"] == "runs/experiment.sh")
    ch.check("graders' check on the package", "submission" in flags(by(10)))

    # 4. referenced files exist
    refs = [v for m, a in cmds if m.startswith("scripts.") for k, v in flags(a).items()
            if k in ("config", "mixture", "data-card") and v is not True]
    refs = [r for r in refs if r.endswith(".json")]
    missing = [r for r in refs if not (ROOT / r).is_file()]
    ch.check("every referenced config/mixture/data-card file is committed", not missing and refs, str(missing or refs))
    for spec in read(ROOT / "configs/data/20261209-pt10-f1.json")["pretrain"].values():
        if "filter" in spec:
            mod = spec["filter"].split(":")[0]
            ch.check(f"filter module {mod} is committed", (ROOT / (mod.replace(".", "/") + ".py")).is_file())

    # 5. ledger chain and data fingerprints
    stages = rl_meta["compute_ledger"]["stages"]
    ch.check("candidate ledger stages base_train -> sft -> rl", [s["stage"] for s in stages] == ["base_train", "sft", "rl"])
    base, sft, rl = stages
    pt_led = pt_meta["compute_ledger"]["stages"][0]
    ch.check("base stage == PT10-F1 checkpoint ledger", base["uid"] == pt_led["uid"] and base["step"] == 5176
             and same_value(base["flops"], pt_led["flops"]))
    sft_led = sft_meta["compute_ledger"]["stages"][-1]
    ch.check("sft stage == PT15-F1 checkpoint ledger", sft["uid"] == sft_led["uid"] and sft["step"] == 768
             and sft["mixture"] == flags(by(5))["mixture"] and sft["parent"] == f"base:{base['model_tag']}:5176")
    ch.check("rl stage parent == PT15-F1 step 768", rl["parent"] == f"sft:{sft['model_tag']}:768")
    total = sum(s["flops"] for s in stages)
    ch.check("ledger total == sum of stages and < 3e18", same_value(total, rl_meta["compute_ledger"]["train_flops"])
             and total < 3e18, f"{total:.6e}")
    mismatch = []
    for s in stages:
        for kind, fps in (s.get("data") or {}).items():
            for name, fp in fps.items():
                m = LIN / "manifests" / kind / name / "manifest.json"
                if not m.is_file() or read(m)["fingerprint"] != fp:
                    mismatch.append(f"{kind}/{name}")
    ch.check("every lineage data fingerprint == committed manifest", not mismatch, str(mismatch))
    sel = read(RL / "metrics/selected_checkpoint.json")
    ch.check("candidate checkpoint SHA256 recorded", sel["sha256"] == CANDIDATE_SHA256 and sel["step"] == 418)

    # 6. code executed vs this commit
    for label, hashes in (("pretraining", PT / "source_hashes.json"), ("SFT", SFT / "source_hashes.json"),
                          ("RL", RL / "source_hashes.json")):
        h = read(hashes)
        differ = sorted(f for f, d in h.items() if f.endswith(".py") and not f.startswith(("tests/", "experiments/"))
                        and (ROOT / f).is_file() and hashlib.sha256((ROOT / f).read_bytes()).hexdigest() != d)
        undocumented = [f for f in differ if f not in DOCUMENTED_CODE_DIFFS]
        ch.check(f"{label}: executed code differs only in documented files", not undocumented, str(undocumented))
        prot = [f for f in PROTECTED if f in h and hashlib.sha256((ROOT / f).read_bytes()).hexdigest() != h[f]]
        ch.check(f"{label}: protected files identical to the executed ones", not prot, str(prot))
        missing_used = [f for f in ("scripts/pt10_math_filter.py",) if f in h and not (ROOT / f).is_file()]
        ch.check(f"{label}: executed filter code is committed", not missing_used, str(missing_used))

    ok = all(i["ok"] for i in ch.items)
    print(f"\n{'PASS' if ok else 'FAIL'}: {sum(i['ok'] for i in ch.items)}/{len(ch.items)} checks", flush=True)
    if args.report:
        Path(args.report).write_text(json.dumps(dict(ok=ok, checks=ch.items, commands=[[m] + a for m, a in cmds]),
                                                indent=1) + "\n")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
