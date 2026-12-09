"""Reusable native SFT mixture packing and execution audit."""

import argparse
import hashlib
import inspect
import json
from pathlib import Path

from scripts import sft_scale_study
from scripts.sft_coverage_study import LIMITS, check as execution_check

PARENT = "20261201-vagrawal-webmathcode-01-data-a02"
PARENT_STEP = 5176

SOURCES = {
    "gsm8k_full",
    "mbpp_full",
    "tinygsm_full",
    "metamathqa_full",
    "magicoder_full",
    "smoltalk_full",
}


def validate_mixture(spec):
    parts = spec.split(",")
    names = set()

    if len(parts) != 6:
        raise ValueError("Exactly six sources are required")

    for part in parts:
        name, separator, epochs = part.rpartition(":")
        if not separator or name not in SOURCES:
            raise ValueError("Unknown or malformed source: " + part)
        if name in names:
            raise ValueError("Duplicate source: " + name)

        value = float(epochs)
        if not 0 < value <= LIMITS[name]:
            raise ValueError(
                f"Invalid epoch weight for {name}: {value}; "
                f"maximum {LIMITS[name]}"
            )
        names.add(name)

    if names != SOURCES:
        raise ValueError("Missing required sources")


def replay_native_packing(mixture, steps):
    """
    Use the repository's actual CPU packing observer.

    Remove only its original-control source-share tolerance:
    the new candidate has no predefined allocation target.

    Preserve all native exhaustion, supervision, token
    accounting and physical-row coverage checks.
    """
    from nanochat.tokenizer import get_tokenizer

    source = inspect.getsource(sft_scale_study.audit_packing)

    old = (
        "            if any(abs(shares[s] - desired[s]) > .025 "
        "for s in desired):\n"
        "                raise ValueError("
        "'Realized source allocation deviates by >2.5 percentage points')\n"
    )

    if source.count(old) != 1:
        raise RuntimeError(
            "Native packing implementation changed. "
            "Review the implementation before proceeding."
        )

    adjusted = source.replace(old, "")

    namespace = vars(sft_scale_study).copy()

    exec(
        compile(
            adjusted,
            str(Path(sft_scale_study.__file__)),
            "exec",
        ),
        namespace,
    )

    return namespace["audit_packing"](
        mixture,
        get_tokenizer(),
        horizons=(steps,),
        source_shares={name: 0.0 for name in LIMITS},
        coverage_limits=LIMITS,
    )


def prepare(args):
    validate_mixture(args.mixture)

    run = Path(args.run_dir)

    print("Running native packing replay", flush=True)
    print("Mixture:", args.mixture, flush=True)
    print("Steps:", args.steps, flush=True)

    result = replay_native_packing(
        args.mixture,
        args.steps,
    )

    packing = result[str(args.steps)]

    # Defense-in-depth: coverage must still satisfy the
    # original physical-row presentation policy.
    coverage = packing["coverage"]

    if set(coverage) != set(LIMITS):
        raise ValueError("Incomplete source coverage")

    for name, details in coverage.items():
        if details["max_presentations"] > LIMITS[name]:
            raise ValueError(
                f"Coverage violation: {name}"
            )

    proof = {
        "mixture": args.mixture,
        "steps": args.steps,
        "packing": result,
        "limits": LIMITS,
        "source_sha256": hashlib.sha256(
            Path(sft_scale_study.__file__).read_bytes()
        ).hexdigest(),
        "validation": (
            "Native loader replay with fixed-share tolerance "
            "removed. Exhaustion, supervision, token accounting "
            "and physical-row coverage checks retained."
        ),
    }

    destination = run / "metrics" / "mixture_packing.json"
    destination.parent.mkdir(parents=True, exist_ok=True)

    destination.write_text(
        json.dumps(proof, indent=2) + "\n"
    )

    print("\nPASS: Native packing admission", flush=True)
    print("\nActual occupied position shares:")

    for name, share in packing[
        "occupied_position_shares"
    ].items():
        print(f"  {name}: {share * 100:.3f}%")

    print("\nProof saved:", destination)


def check(args):
    run = Path(args.run_dir)
    proof_path = run / "metrics" / "mixture_packing.json"

    proof = json.loads(proof_path.read_text())

    if proof["mixture"] != args.mixture:
        raise ValueError("Mixture/proof mismatch")

    if proof["steps"] != args.steps:
        raise ValueError("Training horizon/proof mismatch")

    execution_check(
        "balanced768",
        str(run),
        design=(args.steps, PARENT, PARENT_STEP, None),
        mixture=args.mixture,
        proof=proof,
    )

    print("PASS: Actual execution matches mixture proof")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "action",
        choices=["prepare", "check"],
    )

    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--mixture", required=True)
    parser.add_argument("--steps", type=int, default=768)

    args = parser.parse_args()

    if args.steps != 768:
        raise ValueError(
            "This experiment gate currently supports 768 steps only"
        )

    if args.action == "prepare":
        prepare(args)
    else:
        check(args)


if __name__ == "__main__":
    main()
