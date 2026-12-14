"""Uniform weight average ("model soup", Wortsman et al. 2022) of checkpoints that share one pretraining run.

Writes a normal checkpoint directory (model, meta, tokenizer) that scripts.evaluate and scripts.make_submission can
load. The result is ONE model. No training happens here, but every ingredient must be paid for: the compute ledger is the
union of the ingredients' ledgers (a stage shared by several ingredients, same uid, counts once).

  python -m scripts.soup --out=DIR --tokenizer=BASE/tokenizer CKPT_DIR[:STEP] CKPT_DIR[:STEP] [...]

The step of an ingredient defaults to its last one (RL runs end at different steps). The soup is saved as step 0.
"""
import argparse
import hashlib
import json
import os
import shutil

import torch

STEP = 0


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def resolve(spec):
    """(directory, step) of 'DIR' or 'DIR:STEP'."""
    head, _, tail = spec.rpartition(":")
    if head and tail.isdigit():
        return head, int(tail)
    steps = [int(f[6:-3]) for f in os.listdir(spec) if f.startswith("model_") and f.endswith(".pt")]
    if not steps:
        raise FileNotFoundError(f"No checkpoint in {spec}")
    return spec, max(steps)


def average(models):
    """Mean of the state dicts, computed in float32 and stored in the original dtype."""
    for m in models[1:]:
        if set(m) != set(models[0]):
            raise ValueError("Ingredients have different parameters")
    out = {}
    for name, first in models[0].items():
        if first.is_floating_point():
            out[name] = (sum(m[name].float() for m in models) / len(models)).to(first.dtype)
        elif all(torch.equal(m[name], first) for m in models):
            out[name] = first
        else:
            raise ValueError(f"Non-float tensor {name} differs")
    return out


def union_ledger(metas):
    """Every training stage of every ingredient, shared stages once."""
    stages, seen = [], set()
    for meta in metas:
        for stage in meta["compute_ledger"]["stages"]:
            if stage["uid"] not in seen:
                seen.add(stage["uid"])
                stages.append(stage)
    return {"stages": stages, "train_flops": float(sum(s["flops"] for s in stages))}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", required=True)
    parser.add_argument("--tokenizer", required=True, help="tokenizer directory, copied into the soup")
    parser.add_argument("ingredients", nargs="+")
    args = parser.parse_args()
    if len(args.ingredients) < 2:
        raise ValueError("A soup needs at least two ingredients")
    models, metas, record = [], [], []
    for spec in args.ingredients:
        directory, step = resolve(spec)
        path = os.path.join(directory, f"model_{step:06d}.pt")
        state = torch.load(path, map_location="cpu")
        models.append({k.removeprefix("_orig_mod."): v for k, v in state.items()})
        with open(os.path.join(directory, f"meta_{step:06d}.json"), encoding="utf-8") as f:
            metas.append(json.load(f))
        record.append({"dir": os.path.abspath(directory), "step": step, "model_sha256": sha256(path)})
        print(f"ingredient {directory} step {step} sha256 {record[-1]['model_sha256'][:16]}")
    if any(m["model_config"] != metas[0]["model_config"] for m in metas):
        raise ValueError("Ingredients have different model configs")
    bases = [[s["uid"] for s in m["compute_ledger"]["stages"] if s["stage"] == "base_train"] for m in metas]
    if not bases[0] or any(b != bases[0] for b in bases):
        raise ValueError(f"Ingredients do not share one pretraining run: {bases}")
    os.makedirs(args.out, exist_ok=False)
    meta = dict(metas[0], step=STEP, val_bpb=None, compute_ledger=union_ledger(metas),
                soup={"method": "uniform weight average", "ingredients": record})
    torch.save(average(models), os.path.join(args.out, f"model_{STEP:06d}.pt"))
    with open(os.path.join(args.out, f"meta_{STEP:06d}.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    shutil.copytree(args.tokenizer, os.path.join(args.out, "tokenizer"))
    flops = meta["compute_ledger"]["train_flops"]
    print(f"soup of {len(models)} written to {args.out}: {flops:.4e} training FLOPs ({flops / 3e18:.2%} of B)")


if __name__ == "__main__":
    main()
