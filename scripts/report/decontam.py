"""Decontamination evidence for the submission lineage (rubric B/C).

    python -m scripts.report.decontam [--flagged FLAGGED.jsonl --log DECON.log]   -> experiments/report/data/decontam.json

1. Pipeline decontamination per source: counts.contaminated / decontamination.removed from the committed lineage
   manifests (experiments/report/lineage/manifests/*), the 13/8-gram rule of nanochat/datapipe.py against data/val.
2. Independent re-check: scripts/decontaminate.py (unchanged) run on the exact SFT train.jsonl files and the RL gsm8k
   problems the candidate was trained on (paths recorded in the output); its flagged-pair report is summarised here.
3. Rule 2 ("any benchmark datasets are forbidden"): every source registry in the lineage is a catalog registry;
   none is a benchmark suite (data/val pools: arithmetic, gsm8k_easy, mawps, python_math, mbpp_easy).
4. nanochat/rl_exclude.json (course staff): RL problem keys overlapping the evaluation pools, dropped by the pipeline.
"""
import argparse
import glob
import json
from collections import Counter
from pathlib import Path

from scripts.report.common import ROOT, DATA, write_json

# registry names of the catalog in scripts/prepare_data.py (pretraining registry + _sft_registry); RL problems come from gsm8k
CATALOG = {"fineweb", "finemath", "codeparrot", "gsm8k", "mbpp", "tinygsm", "metamathqa", "magicoder", "smoltalk"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--flagged", default=None, help="jsonl report written by scripts.decontaminate --report")
    ap.add_argument("--log", default=None, help="stdout of that scripts.decontaminate run")
    ap.add_argument("--inputs", default=None, help="file holding the comma-separated --jsonl inputs of that run")
    args = ap.parse_args()
    out = dict(method=__doc__.strip(), pipeline={}, registries={})
    for p in sorted(glob.glob(str(ROOT / "experiments/report/lineage/manifests/*/*/manifest.json"))):
        m = json.loads(Path(p).read_text())
        key = f"{m['kind']}/{m['name']}"
        out["pipeline"][key] = dict(manifest=str(Path(p).relative_to(ROOT)), counts=m["counts"],
                                    ngram=m["decontamination"].get("ngram"), ngram_short=m["decontamination"].get("ngram_short"),
                                    removed=m["decontamination"].get("removed"), fingerprint=m["fingerprint"],
                                    example_eval_items=sorted({i for e in m["decontamination"].get("examples", []) for i in e["eval_items"]}))
        out["registries"][key] = m["spec"].get("registry")
    out["all_registries_in_catalog"] = all(r in CATALOG for r in out["registries"].values())
    ex = json.loads((ROOT / "nanochat/rl_exclude.json").read_text())
    out["rl_exclude"] = dict(about=ex["about"], pool_sizes=ex["pools"], ngram=ex["ngram"],
                             excluded_keys_per_source={k: len(v) for k, v in ex["sources"].items()})
    if args.flagged:
        pairs = [json.loads(l) for l in Path(args.flagged).read_text().splitlines() if l.strip()]
        out["recheck"] = dict(
            tool="scripts/decontaminate.py --suite data/val --jsonl <inputs> (n=13, n_short=8 defaults)",
            inputs=Path(args.inputs).read_text().strip().split(",") if args.inputs else "not recorded",
            log_tail=Path(args.log).read_text().strip().splitlines()[-12:] if args.log else "not recorded",
            flagged_pairs=len(pairs),
            flagged_per_input=dict(Counter(Path(str(p.get("source", p.get("path", "?")))).parent.name for p in pairs)),
            flagged_eval_subsets=dict(Counter(str(i).split("/")[0] for p in pairs for i in (p.get("eval_items") or [p.get("item")]))),
            examples=pairs[:5])
    else:
        out["recheck"] = "not recorded"
    write_json(DATA / "decontam.json", out)
    for k, v in out["pipeline"].items():
        print(f"{k}: raw {v['counts'].get('raw')} contaminated {v['counts'].get('contaminated')} train {v['counts'].get('train')}")
    print("catalog only:", out["all_registries_in_catalog"], "| rl_exclude:", out["rl_exclude"]["excluded_keys_per_source"])
    if isinstance(out["recheck"], dict):
        print("recheck flagged pairs:", out["recheck"]["flagged_pairs"], out["recheck"]["flagged_per_input"])


if __name__ == "__main__":
    main()
