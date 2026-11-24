"""Fail before training if the declared plan exceeds the nominal project budget."""
import argparse
import json
import math
from scripts.plan_budget import cost


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", required=True)
    args = parser.parse_args()
    with open(args.plan) as f:
        plan = json.load(f)
    report = cost(plan)
    if not math.isfinite(report["total"]) or report["total"] <= 0:
        raise SystemExit("Plan must have finite positive training FLOPs")
    print(json.dumps({"planned_flops": report["total"], "budget_flops": report["budget"],
                      "within_nominal_budget": report["total"] <= report["budget"]}, indent=2))
    if report["total"] > report["budget"]:
        raise SystemExit("Plan exceeds nominal budget; revise it before training")


if __name__ == "__main__":
    main()
