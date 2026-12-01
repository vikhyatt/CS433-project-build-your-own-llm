# FineWeb-8 completed comparison, 2026-12-01

Run `20261201-vagrawal-fineweb8-01-data-a01`; control baseline-04. Execution and
mechanical checks passed; independent scientific review pending. Final selected
SFT step **85**, SHA256
`846400c64c7a47ca75897e16510128641d8d977b53a9ae8a56315f0ee8e317bf`.

| Metric | Baseline | FineWeb-8 | Change |
| --- | ---: | ---: | ---: |
| Arithmetic | 6/200 (3.00%) | 2/200 (1.00%) | -2.00 pp |
| GSM8K easy | 2/147 (1.36%) | 11/147 (7.48%) | +6.12 pp |
| Python math | 39/200 (19.50%) | 50/200 (25.00%) | +5.50 pp |
| MBPP easy | 0/91 (0%) | 0/91 (0%) | 0 pp |
| Official final score | 5.9651% | **8.3707%** | **+2.4056 pp** |
| Math family | 2.1803% | 4.2415% | +2.0612 pp |
| Code family | 9.7500% | 12.5000% | +2.7500 pp |
| Total FLOPs | 1.056904e18 | 2.079321e18 | 35.23% -> 69.31% of B |

Official final score averages subsets within families, then averages math/code;
it is not the raw fraction correct over 638 problems. All 638 saved answers and
aggregates were audited against the unchanged suite. Evaluation/solver settings,
model geometry, tokenizer, SFT data fingerprints, batch/context and optimizer
loading match control. BF16 and PyTorch SDPA fallback are recorded in logs.
Pretraining ledger: 5040 steps, 2642411520 positions, 2.044835e18 FLOPs, no parent
policy; SFT 85 steps, 44564480 padded positions, 3.448630e16 FLOPs. RL/data FLOPs 0.

## Revised interpretation: downstream compute benefit is inconclusive

The README reports baseline scores **8.87% and 5.95% at 35.2% of B**, explicitly
warning that repeated training can differ by a few percentage points. Our 8.37%
result at 69.31% of B is within those two reported baseline examples and 0.50 pp
below the headline. The +2.41 pp change versus our single 5.97% local baseline
does **not establish a repeatable downstream return on doubling compute**.
Calling it a successful scaling treatment would overstate the evidence. The
observations also do not establish that the true effect is zero or entirely noise.

Those two external baseline examples do not define a variance estimate or a
confidence interval. Their settings/hardware are not a locally matched replicated
control. Our problem-bootstrap interval below conditions on the two fixed models;
it excludes training variability and cannot resolve this objection. Lower loss on
an identical web holdout supports improved web modeling in these checkpoints,
but it does not establish a reliable gain on math/code tasks across training runs.

Record the data-scale outcome as **inconclusive on downstream benefit**, preserving
all measured scores and loss changes. Prioritize the already-running mixture
comparisons before deciding on additional pure-web compute. A robust scaling claim
would require a predeclared, repeated-training comparison at both budgets on the
same environment, with any training-seed control explicitly implemented/recorded
(the starter fixes a seed internally and exposes no training-seed CLI). Re-evaluating
one fixed checkpoint estimates neither training-run nor initialization variability.
No extra training jobs are authorized or launched by this interpretation update.

## What improved and what did not

Same web holdout content hash was verified. Final pretraining bpb fell from
baseline **1.015591** to **0.987182**. Within the new run it fell from 1.016884 at
step 4000 to 0.993495 at 4750, 0.987814 at 5000 and 0.987182 at 5040. Learning
continues late, with diminishing improvements; this does not establish the best
remaining compute allocation. All 5040 logged losses were finite and source epoch
remained 1 under the first-pass guard. SFT validation bpb ended at 0.4191 versus
baseline 0.433676 on the fixed SFT data.

Paired saved answers show Python-math gained 33 previously incorrect problems
and lost 22 previously correct ones; GSM gained 11 and lost 2; arithmetic gained
0 and lost 4. Hence gains are not uniform and earlier correct answers are not
necessarily retained. MBPP remained 0/91. Syntactically invalid code declined
from 20 to 18/200 for Python-math and 33 to 22/91 for MBPP. Syntax improvements
alone did not translate into MBPP test success. Remaining failures require
semantic/test inspection; missing raw reasoning or code fences cannot be inferred
from these solver-normalized outputs.

A descriptive paired stratified problem bootstrap (10000
resamples, analysis seed 0) gives an approximate 95% interval of **+0.22 to +4.60
percentage points** for the final-score difference. This concerns problem
resampling for these fixed checkpoints, **not training-run variance**. These are
single training runs, so repeatability/generalization remains unestablished.
The frozen validation suite itself has an exact measured score, not sampling noise.

The README headline is 8.87%; this run is 0.50 pp below it. It uses a changed corpus
and more compute than our baseline, so closeness is not an exact baseline
reproduction. Corpus size, exposure and absolute LR schedule changed together;
do not attribute the gain solely to unique data or claim equal-compute efficiency.

## Next decisions and running comparisons

The already-authorized mixtures target the remaining math/code weaknesses. Wait
for full evaluations before deciding whether math/code data improves transfer at
similar compute. Their FineWeb pool is four shards versus eight here, and the
code mixture has 71.15% total compute versus 69.31%, so interpret them as recipe
comparisons with disclosed differences. Keep baseline SFT/evaluation fixed.

Live training links (confirmed from each pretraining stage log):

- Job 5162778, web/math: https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-llm/runs/fs996d6j
- Job 5162779, web/math/code: https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-llm/runs/hzabzwev

## Evidence and reproduction

See [mechanical analysis](../../records/20261201-vagrawal-fineweb8-01-data-a01/analysis.md),
[raw archive locator](../../records/20261201-vagrawal-fineweb8-01-data-a01/archive.json),
and [comparison audit](comparison_audit.json). The completed archive was sealed
and verified by the runner; retained compact artifacts were rechecked against its
artifact index locally. Bulk data, all checkpoints/optimizer shards and saved
answers stay in the sealed scratch archive under the accepted temporary policy.

Recompute with `python -m scripts.compare_fineweb8 --control-outputs <baseline archive>/metrics/final_outputs.jsonl --inputs <variant archive> --out <fresh directory>`.
Input hashes and bootstrap details are preserved in the audit JSON. Slurm 5160635
completed in 24247 seconds (6.735278 allocated GPU-hours), including shared web
preparation and model phases. Source commit f728c39; code snapshot retained in
raw archive. Review status remains awaiting independent scientific review.
