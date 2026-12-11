"""Noise estimates for the report (rubric C): binomial standard errors, paired bootstrap over problems, replicate spread.

    python -m scripts.report.noise      -> experiments/report/data/noise.json

Binomial SE: subset sqrt(p(1-p)/n); family = 1/2 sqrt(sum over its 2 subsets); final = 1/4 sqrt(sum over 4 subsets)
(the official final score is the mean of the four subset accuracies). Paired bootstrap: 10,000 resamples, seed 0,
problems resampled with replacement WITHIN each subset (stratified, same indices for both checkpoints), 95% percentile
interval of the final-score difference B - A in points. Replicate spread: sample SD of runs of the same recipe.
"""
import math
import random
import statistics

from scripts.report.common import CHECKPOINTS, DATA, SUBSETS, FAMILY, outputs, scores, counts, write_json

SEED, N_BOOT = 0, 10_000
COMPARISONS = [
    ("control_vagrawal", "pt10f1_sft_f1", "control SFT (40/20/10 base) -> PT10-F1 SFT (pretraining change, amoussi)"),
    ("pt10f1_sft_f1", "rl_m20r", "PT10-F1 SFT -> RL 2e7 math (submission candidate)"),
    ("pt10f1_sft_f1", "rl_m20", "PT10-F1 SFT -> RL 2e7 math (first run)"),
    ("rl_m20r", "rl_m30", "RL 2e7 -> RL 3e7 math (collapse)"),
    ("pt10f1_sft_f1", "rl_h10x10", "PT10-F1 SFT -> RL 1e7 math + 1e7 code"),
    ("pt10f1_sft_f1", "pt16d_sft", "PT10-F1 SFT -> PT16-D SFT (longer pretraining, amoussi)"),
    ("rl_m20r", "pt16d_rl", "PT10-F1 lineage (RL) -> PT16-D lineage (RL)"),
    ("pt16d_sft", "pt16d_rl", "PT16-D SFT -> RL 2e7 math"),
    ("pt10f1_sft_f1", "c5_calcmask", "PT10-F1 SFT -> + inline-result mask + 4x call weight"),
    ("c5_rep48", "c5_rl-rep48m20", "rep48 SFT -> RL 2e7 math"),
]
REPLICATES = {
    "control mixture (3 runs; 2 differ only by sampling order)": ["control_vagrawal", "control_order0999", "control_ordertiny"],
    "PT10-F1 + control SFT (2 independent SFT runs)": ["pt10f1_sft_f1", "pt10f1_sft_f1r"],
    "RL 2e7 math from the same SFT checkpoint (2 runs; same seed, GPU nondeterminism only)": ["rl_m20", "rl_m20r"],
}


def binomial_se(rows):
    acc, fam, fin = scores(rows)
    n = {s: sum(r["subset"] == s for r in rows.values()) for s in SUBSETS}
    var = {s: acc[s] * (1 - acc[s]) / n[s] for s in SUBSETS}
    return dict(subsets={s: 100 * math.sqrt(var[s]) for s in SUBSETS},
                families={f: 100 * 0.5 * math.sqrt(sum(var[s] for s in SUBSETS if FAMILY[s] == f)) for f in ("math", "code")},
                final=100 * 0.25 * math.sqrt(sum(var.values())))


def paired_bootstrap(a, b, rng):
    ids = {s: sorted(i for i, r in a.items() if r["subset"] == s) for s in SUBSETS}
    assert all(set(ids[s]) == {i for i, r in b.items() if r["subset"] == s} for s in SUBSETS)
    xa = {s: [int(a[i]["correct"]) for i in ids[s]] for s in SUBSETS}
    xb = {s: [int(b[i]["correct"]) for i in ids[s]] for s in SUBSETS}
    obs = 25 * sum(sum(xb[s]) / len(xb[s]) - sum(xa[s]) / len(xa[s]) for s in SUBSETS)
    diffs = []
    for _ in range(N_BOOT):
        d = 0.0
        for s in SUBSETS:
            n = len(ids[s]); idx = [rng.randrange(n) for _ in range(n)]
            d += (sum(xb[s][k] for k in idx) - sum(xa[s][k] for k in idx)) / n
        diffs.append(25 * d)  # mean over 4 subsets, in points
    diffs.sort()
    lo, hi = diffs[int(0.025 * N_BOOT)], diffs[int(0.975 * N_BOOT) - 1]
    per_subset = {s: dict(gained=sum(1 for i in ids[s] if b[i]["correct"] and not a[i]["correct"]),
                          lost=sum(1 for i in ids[s] if a[i]["correct"] and not b[i]["correct"])) for s in SUBSETS}
    return dict(observed=obs, ci95=[lo, hi], p_le_0=sum(d <= 0 for d in diffs) / N_BOOT, per_subset=per_subset)


def main():
    rows = {lab: outputs(lab) for lab in CHECKPOINTS}
    report = dict(method=__doc__.strip(), seed=SEED, resamples=N_BOOT, checkpoints={}, comparisons=[], replicates={})
    for lab, r in rows.items():
        acc, fam, fin = scores(r)
        report["checkpoints"][lab] = dict(description=CHECKPOINTS[lab][0], record=CHECKPOINTS[lab][2], counts=counts(r),
                                          accuracy={s: 100 * acc[s] for s in SUBSETS},
                                          families={f: 100 * v for f, v in fam.items()}, final=100 * fin,
                                          se=binomial_se(r))
    rng = random.Random(SEED)
    for a, b, what in COMPARISONS:
        res = paired_bootstrap(rows[a], rows[b], rng)
        report["comparisons"].append(dict(a=a, b=b, what=what, **res))
        print(f"{what}: {res['observed']:+.2f} [{res['ci95'][0]:+.2f}, {res['ci95'][1]:+.2f}]", flush=True)
    for what, labs in REPLICATES.items():
        finals = [100 * scores(rows[l])[2] for l in labs]
        report["replicates"][what] = dict(runs=labs, finals=finals, mean=statistics.mean(finals),
                                          sd=statistics.stdev(finals), range=max(finals) - min(finals))
        print(f"{what}: {finals} mean {statistics.mean(finals):.2f} sd {statistics.stdev(finals):.2f}")
    write_json(DATA / "noise.json", report)


if __name__ == "__main__":
    main()
