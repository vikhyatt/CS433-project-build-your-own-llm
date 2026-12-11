"""Two-stage native SFT mixture admission for six-source 768-step mixture candidates.

Stage A, ``screen``: replay the exact, unmodified ``sft_data_generator_bos_bestfit`` (parsed from
scripts/chat_sft.py by ``sft_scale_study.audit_packing``) for every candidate in a committed
candidates file, on CPU with CUDA hidden, several candidates in parallel. Every candidate gets a
machine-readable PASS/FAIL proof bound to the staged SFT-source trees, tokenizer tree, loader code
hashes and fixed loader configuration. Candidate failures are evidence, not a stage failure; the
stage fails only on infrastructure errors or when a declared validator self-test expectation
(``expect`` / ``expect_unique_rows``) is not met.

Stage B, ``admit``: inside a training attempt and before ``scripts.chat_sft``, accept only a
hash-pinned PASS proof whose mixture, horizon, loader configuration, code hashes, staged data and
tokenizer equal the current attempt, whose recipe trains with the fixed control flags, and whose
first ``PREFIX_STEPS`` consumed (source, row) stream is reproduced by a fresh native replay.

``check``: post-run execution audit (``sft_coverage_study.check``, unchanged) plus a fixed-flag
check of the final checkpoint metadata.

Kuma's QOS rejects GPU-free jobs (QOSMinGRES), so Stage A runs in a one-GPU allocation that never
initialises CUDA; it performs no training and reserves the GPU only for the short screening job.
"""
import os

os.environ["CUDA_VISIBLE_DEVICES"] = ""  # before any torch import: this module never uses a GPU

import argparse
import hashlib
import json
import math
import multiprocessing
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from scripts.experiments import ROOT, digest, tree_hash
from scripts.sft_coverage_study import LIMITS, check as execution_check

SCHEMA = "sft-mixture-proof/v1"
PARENT = "20261201-vagrawal-webmathcode-01-data-a02"
PARENT_STEP = 5176
STEPS = 768
PREFIX_STEPS = 8
SOURCES = tuple(LIMITS)
# Must equal the constants sft_scale_study.audit_packing passes to the native generator.
LOADER_CONFIG = {"max_seq_len": 1024, "row_capacity": 1025, "device_batch_size": 32,
                 "grad_accum_steps": 16, "world_size": 1, "batch_size": 512, "buffer_size": 100}
LOADER_FILES = ("scripts/chat_sft.py", "tasks/common.py", "tasks/registry.py", "tasks/customjson.py",
                "nanochat/datapipe.py", "nanochat/tokenizer.py", "scripts/sft_scale_study.py",
                "scripts/sft_coverage_study.py", "scripts/sft_mixture_screen.py")
# Control 20261203-vagrawal-coverage768-01-sft-a01 chat_sft flags, fixed for this mixture study.
FIXED_SFT = {"source": "base", "model-tag": PARENT, "model-step": str(PARENT_STEP), "load-optimizer": "1",
             "num-iterations": str(STEPS), "max-seq-len": "1024", "batch-size": "512",
             "device-batch-size": "32", "embedding-lr": "0.3", "unembedding-lr": "0.008",
             "matrix-lr": "0.02", "init-lr-frac": "0.8", "warmup-ratio": "0.0", "warmdown-ratio": "0.5",
             "final-lr-frac": "0.0", "eval-every": "200", "eval-tokens": "5242880", "val-every": "0",
             "val-max-problems": "400", "val-suite": "data/val", "save-every": "25", "device-type": "cuda"}
OFFICIAL_EVAL = {"suite": "data/val", "families": "math,code", "max-problems": "-1", "batch-size": "256",
                 "data-flops": "0", "device-type": "cuda"}


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def declared_limits(override):
    """The team's per-source presentation limits, with an explicitly declared override (a documented deviation from
    the 2-copy cap, e.g. {"gsm8k_full": 4, "mbpp_full": 8}). Only raises limits of the six sources, to integers."""
    limits = dict(LIMITS)
    for name, value in (override or {}).items():
        if name not in LIMITS or not isinstance(value, int) or value < LIMITS[name]:
            raise ValueError(f"Invalid declared limit override {name}={value!r}")
        limits[name] = value
    return limits


def parse_limit_overrides(pairs):
    out = {}
    for pair in pairs or []:
        key, sep, value = pair.partition("=")
        if not sep or key in out or not value.isdigit():
            raise ValueError(f"Invalid declared limit override: {pair!r}")
        out[key] = int(value)
    declared_limits(out)
    return out


def parse_mixture(spec, limits=None):
    """Exactly the six sources, each once, with 0 < epoch weight <= its presentation limit."""
    limits = LIMITS if limits is None else limits
    weights = {}
    for part in spec.split(","):
        name, separator, epochs = part.rpartition(":")
        if not separator or name not in LIMITS:
            raise ValueError(f"Unknown or malformed source: {part}")
        if name in weights:
            raise ValueError(f"Duplicate source: {name}")
        value = float(epochs)
        if not (math.isfinite(value) and 0 < value <= limits[name]):
            raise ValueError(f"Invalid epoch weight for {name}: {value}; maximum {limits[name]}")
        weights[name] = value
    if set(weights) != set(LIMITS):
        raise ValueError(f"Missing required sources: {sorted(set(LIMITS) - set(weights))}")
    return weights


def base_dir():
    value = os.environ.get("NANOCHAT_BASE_DIR")
    if not value:
        raise ValueError("NANOCHAT_BASE_DIR is not set; run through the recorder")
    return Path(value)


def identity():
    """Identity of everything that determines the consumed stream, in the current attempt."""
    base = base_dir()
    data = {}
    for name in SOURCES:
        root = base / "data/sft" / name
        data[name] = {"tree_sha256": tree_hash(root), "fingerprint": read(root / "manifest.json")["fingerprint"],
                      "pool_rows": sum(1 for line in (root / "train.jsonl").open("rb") if line.strip())}
    return {"code_sha256": {p: digest(ROOT / p) for p in LOADER_FILES},
            "tokenizer_tree_sha256": tree_hash(base / "tokenizer"), "sft_sources": data}


class StreamHasher:
    """Digest of the consumed (step, source, row) sequence, overall and for the first steps."""

    def __init__(self, prefix_steps, count_rows=False):
        self.prefix_steps, self.full, self.prefix = prefix_steps, hashlib.sha256(), hashlib.sha256()
        self.microbatches = 0
        self.rows = {} if count_rows else None  # source -> Counter(row -> presentations), only when requested

    def __call__(self, step, identities):
        line = json.dumps([step, identities], separators=(",", ":")).encode()
        self.full.update(line)
        if step <= self.prefix_steps:
            self.prefix.update(line)
        self.microbatches += 1
        if self.rows is not None:
            from collections import Counter
            for name, row in identities:
                self.rows.setdefault(name, Counter())[json.dumps(row)] += 1

    def histogram(self):
        """Per source: {presentations: number of rows presented that many times}."""
        from collections import Counter
        return {name: {str(k): v for k, v in sorted(Counter(c.values()).items())} for name, c in self.rows.items()}


def replay(mixture, steps, prefix_steps=PREFIX_STEPS, limits=None):
    """Native replay; raises on exhaustion, zero supervision, accounting or coverage failure."""
    from nanochat.tokenizer import get_tokenizer
    from scripts.sft_scale_study import audit_packing
    declared = limits is not None and limits != LIMITS
    hasher = StreamHasher(prefix_steps, count_rows=declared)
    report = audit_packing(mixture, get_tokenizer(), horizons=(steps,),
                           source_shares={name: 0.0 for name in SOURCES}, coverage_limits=LIMITS if limits is None else limits,
                           share_tolerance=None, on_microbatch=hasher)
    if hasher.microbatches != steps * LOADER_CONFIG["grad_accum_steps"]:
        raise ValueError("Observed microbatch count does not equal the training horizon")
    stream = {"prefix_steps": prefix_steps, "prefix_sha256": hasher.prefix.hexdigest(),
              "full_sha256": hasher.full.hexdigest(), "microbatches": hasher.microbatches}
    if declared:
        stream["presentation_histogram"] = hasher.histogram()
    return report, stream


def independent_checks(packing, steps, weights, pools, limits=None):
    limits = LIMITS if limits is None else limits
    """Re-derive the admission conditions from the report instead of trusting the observer alone."""
    totals, per_source, coverage = packing["totals"], packing["per_source"], packing["coverage"]
    compute = steps * LOADER_CONFIG["batch_size"] * LOADER_CONFIG["max_seq_len"]
    if totals["compute_positions"] != compute:
        raise ValueError("Compute positions do not equal steps x batch x context")
    if sum(c["target_positions"] for c in per_source.values()) + totals["padding_positions"] != compute:
        raise ValueError("Source target positions + padding do not equal compute positions")
    if sum(c["supervised_positions"] for c in per_source.values()) != totals["supervised_positions"]:
        raise ValueError("Per-source supervised positions do not sum to the loss-mask total")
    if set(per_source) != set(SOURCES) or set(coverage) != set(SOURCES):
        raise ValueError("A required source is absent from the consumed stream")
    shares = packing["occupied_position_shares"]
    if abs(sum(shares.values()) - 1) > 1e-9:
        raise ValueError("Occupied-position shares do not sum to one")
    for name in SOURCES:
        c, cov = per_source[name], coverage[name]
        if c["conversations"] <= 0 or c["supervised_positions"] <= 0 or shares[name] <= 0:
            raise ValueError(f"{name} has no supervised consumed conversations")
        # Coverage counts identities per consumed microbatch; per_source counts packed renders.
        if cov["presentations"] != c["conversations"]:
            raise ValueError(f"{name}: coverage presentations disagree with packed conversations")
        if cov["max_presentations"] > limits[name] or cov["limit"] != limits[name]:
            raise ValueError(f"Coverage policy violation: {name}")
        available = min(limits[name], math.ceil(weights[name])) * pools[name]
        if cov["unique_rows"] > pools[name] or cov["presentations"] > available:
            raise ValueError(f"{name}: consumed more rows than its declared epoch views contain")


def source_table(packing, weights, pools):
    rows = {}
    for name in SOURCES:
        c, cov = packing["per_source"].get(name, {}), packing["coverage"].get(name, {})
        rows[name] = {"epoch_weight": weights[name], "pool_rows": pools[name],
                      "occupied_share": packing["occupied_position_shares"].get(name),
                      "conversations": c.get("conversations"), "target_positions": c.get("target_positions"),
                      "supervised_positions": c.get("supervised_positions"),
                      "unique_rows": cov.get("unique_rows"),
                      "unique_pool_fraction": cov.get("unique_rows", 0) / pools[name],
                      "repeated_presentations": cov.get("repeated_presentations"),
                      "max_presentations": cov.get("max_presentations"), "first_repeat": cov.get("first_repeat")}
    return rows


def screen_one(candidate, steps, ident):
    """Worker: a complete proof dict for one candidate; never raises for candidate failures."""
    limits = declared_limits(candidate.get("limits_override"))
    proof = {"schema": SCHEMA, "candidate": candidate["name"], "mixture": candidate["mixture"], "steps": steps,
             "purpose": candidate.get("purpose", ""), "loader_config": LOADER_CONFIG, "limits": limits,
             "identity": ident, "status": "FAIL"}
    if limits != LIMITS:  # recorded only when declared, so default proofs keep their previous form
        proof["declared_limits_override"] = candidate["limits_override"]
    try:
        weights = parse_mixture(candidate["mixture"], limits)
        report, stream = replay(candidate["mixture"], steps, limits=limits)
        packing = report[str(steps)]
        pools = {n: ident["sft_sources"][n]["pool_rows"] for n in SOURCES}
        independent_checks(packing, steps, weights, pools, limits)
        proof.update(status="PASS", packing=report, stream=stream, sources=source_table(packing, weights, pools))
    except Exception as e:  # candidate-level failure is recorded evidence
        proof["failure"] = {"type": type(e).__name__, "message": str(e),
                            "traceback_tail": traceback.format_exc().splitlines()[-6:]}
    return proof


def screen(args):
    spec = read(args.candidates)
    steps = spec["steps"]
    if spec.get("version") != 1 or steps != STEPS:
        raise ValueError("Candidates file must be version 1 with steps=768")
    names = [c["name"] for c in spec["candidates"]]
    if len(set(names)) != len(names) or not names:
        raise ValueError("Candidate names must be unique and non-empty")
    out = Path(args.run_dir) / "metrics/screen"
    ident = identity()
    write(out / "identity.json", ident)
    print("Identity:", json.dumps(ident, indent=1), flush=True)
    workers = max(1, min(len(names), args.workers))
    context = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(max_workers=workers, mp_context=context) as pool:
        futures = [pool.submit(screen_one, c, steps, ident) for c in spec["candidates"]]
        proofs = [f.result() for f in futures]
    summary, self_test_failures = [], []
    for candidate, proof in zip(spec["candidates"], proofs):
        write(out / f"{candidate['name']}.json", proof)
        expect = candidate.get("expect")
        if expect is not None and proof["status"] != expect.upper():
            self_test_failures.append(f"{candidate['name']}: expected {expect}, got {proof['status']}")
        if "expect_failure_substring" in candidate and candidate["expect_failure_substring"] not in \
                proof.get("failure", {}).get("message", ""):
            self_test_failures.append(f"{candidate['name']}: failure reason differs from the expected one")
        if "expect_unique_rows" in candidate:
            got = {n: s["unique_rows"] for n, s in proof.get("sources", {}).items()}
            if got != candidate["expect_unique_rows"]:
                self_test_failures.append(f"{candidate['name']}: unique rows {got} != recorded "
                                          f"{candidate['expect_unique_rows']}")
        summary.append({"candidate": candidate["name"], "mixture": candidate["mixture"], "status": proof["status"],
                        "expect": expect, "failure": proof.get("failure", {}).get("message"),
                        "occupied_shares": {n: s["occupied_share"] for n, s in proof.get("sources", {}).items()},
                        "unique_pool_fraction": {n: s["unique_pool_fraction"]
                                                 for n, s in proof.get("sources", {}).items()},
                        "proof_sha256": digest(out / f"{candidate['name']}.json")})
        line = f"{proof['status']:4s} {candidate['name']}: {candidate['mixture']}"
        if proof["status"] == "PASS":
            line += " | " + ", ".join(f"{n.removesuffix('_full')} {100 * s['occupied_share']:.3f}%"
                                       for n, s in proof["sources"].items())
        else:
            line += f" | {proof['failure']['type']}: {proof['failure']['message']}"
        print(line, flush=True)
    write(out / "summary.json", {"schema": SCHEMA, "candidates_file": args.candidates, "steps": steps,
                                 "self_test_failures": self_test_failures, "results": summary})
    if self_test_failures:
        raise SystemExit("Validator self-test failed:\n" + "\n".join(self_test_failures))
    print(f"Screened {len(summary)} candidates; all declared validator expectations met.", flush=True)


def flags(args):
    result = {}
    for a in args:
        if not a.startswith("--") or "=" not in a:
            raise ValueError(f"Unexpected argument form: {a}")
        key, value = a[2:].split("=", 1)
        if key in result:
            raise ValueError(f"Duplicate flag: {key}")
        result[key] = value
    return result


def parse_extra(pairs):
    """Explicitly declared extra chat_sft flags (key=value), e.g. tool-call-weight=5.0. None/empty = no extras."""
    extra = {}
    for pair in pairs or []:
        key, sep, value = pair.partition("=")
        if not sep or not key or key in FIXED_SFT or key in {"mixture", "output-tag", "run"} or key in extra:
            raise ValueError(f"Invalid declared extra SFT flag: {pair!r}")
        extra[key] = value
    return extra


OVERRIDABLE = ("model-tag", "model-step", "save-every")


def parse_overrides(pairs):
    """Explicitly declared replacements of fixed control flags (key=value), limited to the parent identity and the
    checkpoint cadence, e.g. model-tag=<parent> model-step=5176 save-every=-1. None/empty = the pinned control."""
    out = {}
    for pair in pairs or []:
        key, sep, value = pair.partition("=")
        if not sep or key not in OVERRIDABLE or key in out or not value:
            raise ValueError(f"Invalid declared fixed-flag override: {pair!r}")
        out[key] = value
    return out


def fixed_sft(overrides=None):
    return {**FIXED_SFT, **(overrides or {})}


SFT_MODULES = ("scripts.chat_sft", "scripts.chat_sft_ablation")  # the ablation entry point only with declared extras


def check_recipe(run, mixture, steps, sft_extra=None, overrides=None):
    recipe = read(run / "recipe.json")
    modules = [s["module"] for s in recipe["stages"]]
    sft_modules = [m for m in modules if m in SFT_MODULES]
    if len(sft_modules) != 1 or modules.count("scripts.evaluate") != 1:
        raise ValueError("Expected exactly one SFT and one evaluation stage")
    sft_module = sft_modules[0]
    if sft_extra and sft_module != "scripts.chat_sft_ablation":
        raise ValueError("Declared extra SFT flags require scripts.chat_sft_ablation (chat_sft.py is the control)")
    names = [s["name"] for s in recipe["stages"]]
    admit = next(i for i, s in enumerate(recipe["stages"]) if s["module"] == "scripts.sft_mixture_screen"
                 and s["args"][:1] == ["admit"])
    if admit > modules.index(sft_module):
        raise ValueError("Admission must precede SFT")
    sft = flags(recipe["stages"][modules.index(sft_module)]["args"])
    expected = {**fixed_sft(overrides), "mixture": mixture, "num-iterations": str(steps), **(sft_extra or {})}
    extra = set(sft) - set(expected) - {"output-tag", "run"}
    if extra or any(sft.get(k) != v for k, v in expected.items()):
        raise ValueError(f"SFT flags differ from the fixed control configuration: {sorted(extra)} / "
                         f"{ {k: sft.get(k) for k, v in expected.items() if sft.get(k) != v} }")
    ev = flags(recipe["stages"][modules.index("scripts.evaluate")]["args"])
    if any(ev.get(k) != v for k, v in OFFICIAL_EVAL.items()) or ev.get("model") != "sft:{run_id}":
        raise ValueError("Evaluation differs from the official full-suite protocol")
    return names


def admit(args):
    run = Path(args.run_dir)
    proof = read(args.proof)
    if proof.get("schema") != SCHEMA or proof.get("status") != "PASS":
        raise ValueError("Proof is not a passing sft-mixture-proof/v1")
    if proof["mixture"] != args.mixture or proof["steps"] != args.steps or args.steps != STEPS:
        raise ValueError("Mixture/horizon do not match the proof")
    limit_override = parse_limit_overrides(args.limit_override)
    limits = declared_limits(limit_override)
    parse_mixture(args.mixture, limits)
    if proof["loader_config"] != LOADER_CONFIG or proof["limits"] != limits:
        raise ValueError("Loader configuration or coverage limits differ from the proof")
    sft_extra = parse_extra(args.sft_extra)
    overrides = parse_overrides(args.fixed_override)
    check_recipe(run, args.mixture, args.steps, sft_extra, overrides)
    current = identity()
    if current != proof["identity"]:
        diff = [k for k in current if current[k] != proof["identity"].get(k)]
        raise ValueError(f"Current code/data/tokenizer identity differs from the proof: {diff}")
    _, stream = replay(args.mixture, proof["stream"]["prefix_steps"], proof["stream"]["prefix_steps"], limits)
    if stream["prefix_sha256"] != proof["stream"]["prefix_sha256"]:
        raise ValueError("Fresh native replay does not reproduce the proof's consumed stream prefix")
    packing = proof["packing"][str(args.steps)]
    independent_checks(packing, args.steps, parse_mixture(args.mixture, limits),
                       {n: current["sft_sources"][n]["pool_rows"] for n in SOURCES}, limits)
    admitted = {**proof, "admission": {"proof_sha256": digest(args.proof), "proof_path": str(args.proof),
                                       "prefix_replayed_steps": stream["prefix_steps"],
                                       "checks": ["schema/status", "mixture/horizon", "loader config/limits",
                                                  "recipe fixed SFT flags + official evaluation",
                                                  "code/data/tokenizer identity", "native prefix replay",
                                                  "independent accounting/coverage re-derivation"]}}
    if sft_extra:  # recorded only when declared, so default admissions write the same record as before
        admitted["admission"]["declared_sft_extra"] = sft_extra
    if overrides:  # likewise recorded only when declared
        admitted["admission"]["declared_fixed_overrides"] = overrides
    if limit_override:  # likewise recorded only when declared
        admitted["admission"]["declared_limits_override"] = limit_override
    write(run / "metrics/mixture_packing.json", admitted)
    print("PASS: pinned proof admitted for", args.mixture, flush=True)
    for name, s in proof["sources"].items():
        print(f"  {name}: {100 * s['occupied_share']:.3f}% occupied, unique {s['unique_rows']}/{s['pool_rows']}")


def declared_execution_check(run, steps, parent, pstep, mixture, proof, limits):
    """sft_coverage_study.check (unchanged, read-only) with the declared limits instead of the team cap: same
    cumulative-compute, lineage, horizon, model/mixture/optimizer, fingerprint, coverage, update-log, runtime and
    full-result checks, written to the same final_protocol_audit.json."""
    import re
    from nanochat.compute import ledger_from_meta
    from scripts.sft_coverage_study import STEP_FLOPS
    meta = read(run / "base/chatsft_checkpoints" / run.name / f"meta_{steps:06d}.json")
    prior = read(run / "base/base_checkpoints" / parent / f"meta_{pstep:06d}.json")
    before, after = ledger_from_meta(prior), ledger_from_meta(meta)
    expected = (pstep + steps) * STEP_FLOPS
    if not math.isclose(after["train_flops"], expected, rel_tol=1e-12) or before["train_flops"] != pstep * STEP_FLOPS:
        raise ValueError("Cumulative compute mismatch")
    if after["stages"][:-1] != before["stages"] or after["stages"][-1]["parent"] != f"base:{parent}:{pstep}":
        raise ValueError("Parent lineage mismatch")
    if meta["step"] != steps or meta["batch_size"] != 512 or meta["max_seq_len"] != 1024 or meta["device_batch_size"] != 32:
        raise ValueError("Actual horizon/batch/context mismatch")
    if (meta["model_config"] != prior["model_config"] or meta["user_config"]["mixture"] != mixture
            or meta["user_config"]["load_optimizer"] != 1):
        raise ValueError("Model/mixture/optimizer policy drift")
    fps = {s: read(run / "base/data/sft" / s / "manifest.json")["fingerprint"] for s in limits}
    if after["stages"][-1]["data"]["sft"] != fps:
        raise ValueError("SFT ledger mismatch")
    coverage = proof["packing"][str(steps)]["coverage"]
    if set(coverage) != set(limits) or any(c["max_presentations"] > limits[s] for s, c in coverage.items()):
        raise ValueError("Declared presentation limits failed")
    log = (run / "logs/sft.log").read_text()
    losses = re.findall(r"step (\d+) .*?\| loss: ([^ ]+)", log)
    if [int(s) for s, _ in losses] != list(range(1, steps + 1)) or any(not math.isfinite(float(v)) for _, v in losses):
        raise ValueError("Missing/nonfinite updates")
    for setting in ["Distributed world size: 1", "COMPUTE_DTYPE: torch.bfloat16", "using PyTorch SDPA fallback",
                    "Loaded optimizer state from pretrained checkpoint"]:
        if setting not in log:
            raise ValueError("Missing runtime proof: " + setting)
    result = read(run / "metrics/final.json")
    if (sorted(v["n"] for v in result["summary"]["subsets"].values()) != [91, 147, 200, 200]
            or not math.isclose(result["budget"]["total_flops"], expected, rel_tol=1e-12)):
        raise ValueError("Incomplete official result or incorrect budget")
    write(run / "metrics/final_protocol_audit.json", dict(
        steps=steps, parent=parent, parent_step=pstep, expected_cumulative_flops=expected,
        selected_checkpoint_sha256=digest(run / "base/chatsft_checkpoints" / run.name / f"model_{steps:06d}.pt"),
        coverage=coverage, declared_limits=limits, review_status="awaiting independent scientific review",
        limits_note="Declared deviation from the team's 2-copy cap; presentations measured by deterministic CPU "
                    "replay of the exact unchanged loader/inputs. Not an independent GPU scientific review."))


def check(args):
    run = Path(args.run_dir)
    proof = read(run / "metrics/mixture_packing.json")
    if "admission" not in proof or proof["mixture"] != args.mixture or proof["steps"] != args.steps:
        raise ValueError("Admitted proof missing or does not match")
    meta = read(run / "base/chatsft_checkpoints" / run.name / f"meta_{args.steps:06d}.json")
    config = meta["user_config"]
    overrides = parse_overrides(args.fixed_override)
    for key, value in {**fixed_sft(overrides), "mixture": args.mixture, **parse_extra(args.sft_extra)}.items():
        actual = config.get(key.replace("-", "_"))
        if str(actual) != value and not (isinstance(actual, (int, float)) and float(actual) == float(value)):
            raise ValueError(f"Final checkpoint metadata {key}={actual!r}, expected {value}")
    parent = overrides.get("model-tag", PARENT)
    parent_step = int(overrides.get("model-step", PARENT_STEP))
    limit_override = parse_limit_overrides(args.limit_override)
    if proof.get("admission", {}).get("declared_limits_override", {}) != limit_override:
        raise ValueError("Declared limit override differs from the admitted proof")
    if limit_override:
        declared_execution_check(run, args.steps, parent, parent_step, args.mixture, proof,
                                 declared_limits(limit_override))
        print("PASS: actual execution matches the admitted mixture proof (declared limits)", flush=True)
        return
    execution_check("balanced768", str(run), design=(args.steps, parent, parent_step, None),
                    mixture=args.mixture, proof=proof)
    print("PASS: actual execution matches the admitted mixture proof", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("screen")
    p.add_argument("--run-dir", required=True)
    p.add_argument("--candidates", required=True)
    p.add_argument("--workers", type=int, default=8)
    for name in ("admit", "check"):
        p = sub.add_parser(name)
        p.add_argument("--run-dir", required=True)
        p.add_argument("--mixture", required=True)
        p.add_argument("--steps", type=int, default=STEPS)
        p.add_argument("--sft-extra", action="append", default=None,
                       help="explicitly declared extra chat_sft flag key=value (repeatable); default: none")
        p.add_argument("--limit-override", action="append", default=None,
                       help="declared presentation limit above the team cap, source=n (repeatable); default: none")
        p.add_argument("--fixed-override", action="append", default=None,
                       help=f"declared replacement of a fixed flag in {OVERRIDABLE} as key=value (repeatable)")
        if name == "admit":
            p.add_argument("--proof", required=True)
    args = parser.parse_args()
    {"screen": screen, "admit": admit, "check": check}[args.command](args)


if __name__ == "__main__":
    main()
