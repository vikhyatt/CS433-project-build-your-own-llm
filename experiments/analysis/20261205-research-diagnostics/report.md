# Research diagnostic study — 5 December 2026

Owner: vagrawal. Status: saved-evidence analysis executed; three diagnostic jobs
submitted, live completion reconciled below. Independent scientific review pending.
Original candidate checkpoint selections and `working_reference_v2` remain fixed.
[Predeclared plan](plan.md), [study inputs](../../../configs/studies/20261205-research-diagnostics-v1.json),
[launch receipt](../../launches/20261205-vagrawal-research-01.json),
[machine-readable saved evidence](saved_evidence.json).

## Main interpretation

We have a plateau in **greedy task accuracy under our current recipes**, not
proof of an architectural or compute ceiling. The strongest supported historical
improvement is the coverage-first SFT procedure. Subsequent scaling and selection
changes have not established another improvement. However, current held-out
language loss keeps improving, most wrong programs are parseable, and there is
substantial problem-level turnover. These observations motivate studying the
training objective, optimization and reward signal before another mixture sweep.
There is no evidence that 40% is guaranteed, or that 32% is optimal.

## Evidence and uncertainty

All 25 saved output cohorts contain exactly the original 638 unique problem IDs.
Their output/log hashes were checked against sealed artifact indexes; all four
subset counts reconcile with official aggregate JSON. Raw evidence stays outside
Git. The official score is the equal mean of four subset accuracies, not pooled
correct/638. No rescoring repairs or solver changes were made.

| Contrast | Overall change, pp | Conditional paired 95% interval, pp |
|---|---:|---:|
| Old capped768 → coverage768 | +6.204 | [2.648,9.888] |
| Coverage384 → coverage768 | +6.775 | [3.435,10.150] |
| Control768 → same-parent1109 | +0.071 | [-2.904,3.061] |
| Control768 → complete Magicoder768 | +0.280 | [-2.865,3.491] |
| Control768 → code-heavy parent + coverage768 | -1.990 | [-5.244,1.256] |
| Same-parent1109 → 75% parent +1109 | -0.715 | [-3.955,2.520] |

Intervals use 20,000 paired, within-subset bootstrap resamples, analysis seed0.
They describe uncertainty over problems conditional on these fixed checkpoints;
there are no independent training replicates and no adaptive/multiple-comparison
correction. A non-significant result does not establish equivalence: the long-SFT
interval is not contained within a ±2pp equivalence margin. Earlier dashboards
used another bootstrap draw and differ slightly in interval endpoints. This is
not a change in measured score. Coverage-first also changed source proportions,
repeat counts and supervised-target density; its improvement is not an isolated
causal estimate of novelty alone.

![Paired task differences and held-out loss](saved-evidence.png)

## Does the model need more SFT?

The control's native validation BPB decreases from0.5610 before SFT to0.3461,
0.3357,0.3050 and0.2889 at updates200/400/600/768. The longer recipe reaches
0.2788 at1109; the75%-parent model reaches0.2776. Thus the new coverage-first
runs do **not** show the held-out-loss deterioration previously seen with the
old capped pools. Do not carry that old overfitting diagnosis into this study.
These BPBs come from native held-out mixtures; matched fixed-batch source probes
are needed to rule out evaluation-stream/sample differences.

More SFT previously helped materially from384 to768, but another341 updates
produce only+0.071pp overall at+4.61 budget points. That is weak support for
further blind scaling. The long model gains56 individual problems and loses51;
it does not simply preserve all old skills and add new ones. MBPP goes13→9,
while arithmetic28→33, GSM49→50 and Python-math134→137. These descriptive
changes do not identify interference causally.

The768 and1109 recipes also have different LR annealing horizons: a common
update number is not necessarily a common LR. Therefore intermediate full-suite
checkpoint evaluations were queued before claiming early stopping, instability
or saturation. They are retrospective diagnostics, not permission to replace the
preselected final checkpoint with the best validation point.

## Does the model need more pretraining?

There is currently no reliable downstream benefit from the tested extra
pretraining. The closest existing parent contrast holds SFT1109 fixed and moves
pretraining70%→74.99%:32.2259%→31.5108%, with the wide paired interval above.
The historical83.85% parent also changes the FineMath mixture and is not a clean
pretraining-duration contrast. Increasing CodeParrot changes both exposure and
source balance, and that parent wraps the full allowed CodeParrot file catalog.
Its result cannot establish that all code-domain pretraining is ineffective.

We queued exact same-batch held-out FineWeb/FineMath/CodeParrot likelihood probes
across four parents, plus common SFT-source probes. A lower code-domain loss with
unchanged MBPP would indicate modeling/transfer mismatch, rather than no learning.
A flat domain loss would give stronger evidence against merely extending that
pretraining recipe. Neither observation alone identifies the optimal model size.

The architecture has110,100,912 parameters under the repository's scaling
convention, but286,261,730 total parameters. Parent70% sees2,713,714,688 positions,
about24.65 per scaling parameter or9.48 per total parameter. With this large
embedding contribution, quoting an unqualified tokens/parameter number is
misleading. Chinchilla studies compute-efficient language-model loss across
model sizes and data budgets; it does not predict an accuracy ceiling or an
optimal pretraining:SFT split for this benchmark. We have only one architecture
and cannot fit a compute frontier from these runs. [Hoffmann et al.](https://arxiv.org/abs/2203.15556)

## What currently fails?

Control subset counts: arithmetic28/200; GSM49/147; Python-math134/200;
MBPP13/91. It can often express executable arithmetic in Python, while direct
number generation and general Python function semantics remain much weaker.
These task sets are not paired identical questions, so this difference alone is
not proof that execution would solve each failed direct-math problem.

Every one of270 failed math outputs has a parseable extracted number. All200
Python-math outputs have valid syntax and the required function. Among78 MBPP
failures,75 have valid syntax and the required function; only3 fail that basic
interface/syntax check. Even eliminating all3 would add at most0.824 overall
points if nothing else changed. Wrong parseable numbers can still be extraction
failures, and valid Python can still fail through runtime errors or missing
semantics: fresh raw/sandbox traces distinguish those mechanisms.

Arithmetic is especially weak on3-digit addition/subtraction:1/35 and0/33;
negative-answer cases0/25. This pattern deserves a training-only audit of
numeric operations, sign handling and answer conventions. It is not evidence to
copy validation problems, create synthetic examples or alter the protected
solver. MBPP visible-input categories are overlapping, small proxy groups, not
an independently annotated difficulty scale.

Across the7 modern variants, an oracle choosing a correct model per problem
would solve58/200 arithmetic,91/147 GSM,188/200 Python-math and24/91 MBPP,
for52.82% macro accuracy. This is **not** an ensemble result, achievable single
model forecast or valid test-time policy. It shows that the same architecture
under different training paths already solves many problems missed by the
control. The much lower26.37% MBPP oracle also suggests a harder common weakness
there. These retrospective unions are selection-biased and do not prove a route
to40%.

## Is RL worth testing?

The read-only native reward probe completed without updates. It uses32 source
problems each from GSM8K, TinyGSM and MBPP,16 samples/problem,temperature1,
top-k50,max256, unmodified native problem stream/exclusions/rewards. This is
training-catalog diagnosis, not held-out performance; greedy256 also differs
from official512 evaluation. No sampled answers become training data.

| Source | Greedy256 solved | Any correct in16 | Mixed reward groups | All-zero groups | Sample success rate |
|---|---:|---:|---:|---:|---:|
| GSM8K |19/32|26/32|26/32|6/32|34.77%|
| TinyGSM |15/32|22/32|22/32|10/32|28.13%|
| MBPP |8/32|8/32|8/32|24/32|2.15%|

There are8 GSM,7 TinyGSM and3 MBPP problems that greedy misses but at least one
sample solves. Conversely, greedy can solve a problem while all16 high-temperature
samples miss; the code any-correct count is not a superset of greedy successes.
The48/64 math groups with mixed rewards provide direct evidence of a usable
relative-reward signal. Code has only8/32 such groups and much sparser successes.
All-zero/all-one groups have zero centered advantages in the fixed native
implementation. Thus a **small, controlled math-led native RL pilot** has a
stronger rationale now than another blind mixture sweep; large code-RL spend
has weaker support. It remains unknown whether updates improve official greedy
held-out accuracy or sacrifice other skills.

The probe observed8.095e13 native-equivalent sampled rollout FLOPs and340,081
native-equivalent sampled tokens. These are inference diagnostics, excluding
its separate greedy pass and all unrelated overhead. Policy-gradient FLOPs and
weight updates are both zero; inherited policy training ledger is unchanged.

RL literature supports testing the distinction between sampling existing
successful trajectories and learning new skills, without guaranteeing transfer
to our size/recipe. DeepSeek-R1 is at very different scale and uses a different
training program. Readiness is an empirical admission test, not an RL performance
prediction. [Yue et al.](https://arxiv.org/abs/2504.13837),
[DeepSeek-R1](https://arxiv.org/abs/2501.12948).

## Next decisions

1. Finish the queued checkpoint/raw and matched-likelihood diagnostics. Compare
   common-source held-out losses, original failure mechanisms and matched
   checkpoint trajectories before naming a cause. Keep all negative evidence.
2. If mixed math rewards remain valid after artifact review, design one bounded
   native RL pilot from the control768 parent, recording math/code token budgets
   and exact parent step. Use the fixed algorithm, catalog, exclusion, sampler
   and rewards. Preserve original full-suite greedy evaluation and report all
   four subsets, not just rewarded math. This study has not launched RL training.
3. Test SFT optimization separately from data selection: a same-parent768
   global-LR-scale ablation is a cleaner first test than changing LR, batching
   and mixture together. A separate optimizer-reset study can test the native
   `load_optimizer` flag if metadata/matched diagnostics warrant it. These cross
   the original data-only track and must be declared as SFT/integration studies.
4. For data-only work, audit train-only solution behaviors rather than literal
   AST uniqueness: arithmetic operation/sign coverage and Magicoder executable
   function semantics, dependencies, target-length distribution and returns.
   Keep full source text unchanged and quotas/capacity checked. Current AST
   singleton counts and import-based complexity are weak semantic-difficulty
   measures; their negative results do not rule out better selection.
5. Keep70%-parent+coverage768 as the reference. An optimal pretraining:SFT ratio
   requires a compute-matched allocation sweep after the SFT recipe is stable,
   not a ratio inferred from two unequal-total-budget runs. Independent training
   replicas or a fresh untouched final evaluation would be needed to establish
   that a small validation gain generalizes; repeated evaluation of the same
   weights cannot supply training variance.

## Execution and limitations

Jobs5210146/5210147/5210148 use cs-433/l40s/academic,1GPU8CPU,2h limits,
immutable source62e23b5. Native files/tokenizer remain unchanged. Every job
runs an inference-only smoke; the wrapper and recorder checks passed on Kuma.
Local offline paired-statistics direction/identity checks also pass. Diagnostic
storage is user-approved scratch with home compact exports, not a permanent
backup. Completion records, exact replay drift and final allocation GPU-hours
must be reconciled below before marking the whole study executed. No independent
reviewer is available, so scientific status remains awaiting review.


### Matched-likelihood admission failure and correction

Job5210147 failed before any inference/update: the recipe renamed the imported
optimizer to `p70.pt`, but the recorder's file-input inventory hash includes its
basename. The copied bytes were not admitted under the new name. Preserve
attempt01 and its archive; do not call this a scientific failure or data loss.
The new likelihood02 recipe preserves `optim_005176_rank0.pt` and reads a
version2 study specification containing only this path correction. A fresh
immutable retry is prepared, with a regression check for file-input basenames.
The existing trajectory and RL job checkouts remain untouched.

Reproduce saved-output analysis using downloaded archive files and inventory:
`MPLCONFIGDIR=/tmp/cs433-mpl python -m scripts.analyze_research_evidence --evidence <verified-evidence-root> --out <fresh-output-dir> --plot`.
The script verifies each downloaded output/log against the corresponding Git
record's artifact index; raw data need not be committed. Plot and JSON are derived
artifacts. Probe specifications and original/failure recipes are immutable.
