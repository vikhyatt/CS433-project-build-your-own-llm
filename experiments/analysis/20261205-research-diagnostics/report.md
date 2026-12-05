# Research diagnostic study — 5 December 2026

Owner: vagrawal. Status: all three diagnostic studies executed, including the
likelihood retry; archives and downloaded evidence reconciled. Independent
scientific review pending. No new policy updates or candidate promotion.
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

The control's native validation BPB decreases from 0.5610 before SFT to 0.3461,
0.3357,0.3050 and0.2889 at updates 200/400/600/768. The longer recipe reaches
0.2788 at 1109; the75%-parent model reaches 0.2776. Thus the new coverage-first
runs do **not** show the held-out-loss deterioration previously seen with the
old capped pools. Do not carry that old overfitting diagnosis into this study.
These BPBs come from native held-out mixtures; matched fixed-batch source probes
below confirm that every source continues improving.

More SFT previously helped materially from384 to768, but another 341 updates
produce only+0.071pp overall at+4.61 budget points. That is weak support for
further blind scaling. The long model gains 56 individual problems and loses 51;
it does not simply preserve all old skills and add new ones. MBPP goes13→9,
while arithmetic28→33, GSM49→50 and Python-math134→137. These descriptive
changes do not identify interference causally.

The768 and1109 recipes also have different LR annealing horizons: a common
update number is not necessarily a common LR. Therefore intermediate full-suite
checkpoint evaluations were executed before interpreting early stopping, instability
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

We executed exact same-batch held-out FineWeb/FineMath/CodeParrot likelihood probes
across four parents, plus common SFT-source probes (measurements below). A lower code-domain loss with
unchanged MBPP would indicate modeling/transfer mismatch, rather than no learning.
A flat domain loss would give stronger evidence against merely extending that
pretraining recipe. Neither observation alone identifies the optimal model size.

The architecture has 110,100,912 parameters under the repository's scaling
convention, but 286,261,730 total parameters. Parent 70% sees 2,713,714,688 positions,
about 24.65 per scaling parameter or 9.48 per total parameter. With this large
embedding contribution, quoting an unqualified tokens/parameter number is
misleading. Chinchilla studies compute-efficient language-model loss across
model sizes and data budgets; it does not predict an accuracy ceiling or an
optimal pretraining:SFT split for this benchmark. We have only one architecture
and cannot fit a compute frontier from these runs. [Hoffmann et al.](https://arxiv.org/abs/2203.15556)

SmolLM2 also demonstrates that strong small-model performance can involve
training far beyond compute-optimal token/parameter ratios, with careful data
staging. Its1.7B/~11T-token regime is vastly different from this assignment and
cannot forecast our score. It reinforces why a Chinchilla-style rule of thumb
is not a maximum attainable accuracy. [SmolLM2](https://arxiv.org/abs/2502.02737).

### Matched-likelihood measurements (successful retry)

Job 5210168 executed all 11 saved weight probes without parameter mutation.
[Exact measurements](../../records/20261205-vagrawal-likelihood-02-diagnostic-a01/metrics/matched_likelihood.json). Exact
input/target batch hashes match across weights for each probe. All four parents
also share the same original source fingerprints and held-out parquet SHA256s;
this is not a changed-validation-pool comparison.

| Parent | FineWeb BPB | FineMath BPB | CodeParrot BPB |
|---|---:|---:|---:|
|70%,40/20/10|1.01076|0.73722|0.48747|
|74.99%,same mixture|1.00818|0.73486|0.48558|
|83.85%,more FineMath|1.01431|0.70489|0.49258|
|70%,30/20/20|1.02956|0.73690|0.42180|

The extra code parent really did improve code-domain modeling: CodeParrot BPB
falls about13.5%. Yet its stronger coverage-first SFT final does not improve
MBPP (11 vs13 correct) or overall accuracy (30.16% vs32.15%). This is concrete
evidence of a transfer/objective mismatch, not evidence that the added code was
ignored. More FineMath likewise improves its domain BPB but changes the mixture;
it is not a pure-duration causal estimate. Extending70%→74.99% gives only small
held-out loss gains, about0.25–0.39% relative across the three sources.

Matched assistant-token NLL, nats/target, on identical internal-heldout examples:

| SFT source | Control768 | Same-parent1109 |75%-parent1109|
|---|---:|---:|---:|
|GSM8K|0.69464|0.67481|0.67943|
|MBPP|0.64977|0.63320|0.62258|
|TinyGSM|0.12866|0.12211|0.12260|
|MetaMath|0.19533|0.17735|0.17689|
|Magicoder|0.47291|0.45594|0.45752|
|SmolTalk|1.14708|1.10862|1.10365|

Longer SFT improves **every one of these six matched-source losses**, not merely
chat at the expense of code loss. Control200→400→600→768 also improves all six.
Thus the current evidence does not support a simple source-level validation-loss
overfitting explanation. Teacher-forced token likelihood is improving while
end-to-end greedy problem solving stagnates. A wrong operator, sign, return type
or boundary condition can fail a whole problem despite low loss on its many
boilerplate/copying tokens. That mechanism fits the observed programs, although
only a controlled intervention can establish which change improves it.

These source probes are small (64 actually seen train rows/source; up to128
held-out rows, all if fewer), possibly length-biased, and not a population
train-vs-validation gap estimate. Cross-source absolute NLLs are not comparable
difficulty scales. No changed-selection model is evaluated against a potentially
overlapping original holdout. Same-source comparisons use byte-identical batches.

The parent optimizer contains17 state entries and Adam counters at5176. Its
AdamW betas/weight decays match the native setup; Muon decay is near zero
(2.579e-8). Native SFT restores fresh group LRs after loading and then applies
`init_lr_frac`; there is no evidence that SFT accidentally used the parent's
near-annealed LR. Other group metadata/counters and moments are inherited.
A reset is an optional controlled ablation, not a diagnosed bug or urgent fix.


## What currently fails?

Control subset counts: arithmetic28/200; GSM49/147; Python-math134/200;
MBPP13/91. It can often express executable arithmetic in Python, while direct
number generation and general Python function semantics remain much weaker.
These task sets are not paired identical questions, so this difference alone is
not proof that execution would solve each failed direct-math problem.

Every one of 270 failed math outputs has a parseable extracted number. All200
Python-math outputs have valid syntax and the required function. Among78 MBPP
failures,75 have valid syntax and the required function; only 3 fail that basic
interface/syntax check. Even eliminating all3 would add at most0.824 overall
points if nothing else changed. Wrong parseable numbers can still be extraction
failures, and valid Python can still fail through runtime errors or missing
semantics: the completed raw/sandbox traces below distinguish those mechanisms.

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

### Concrete failure examples

These are static inspections of original saved programs, not repaired/rescored
answers. `python_math/smjqv5PrRHuGja3W` and `python_math/dYliK9JVJhRcFXeU`
reverse the required subtraction when inferring a removed quantity.
`python_math/G9VT3QxYYjKNmEpt` subtracts a removed amount instead of reconstructing
the initial amount. This is relation/direction selection, not Python syntax.
`mbpp_easy/37` uses ordinary comparisons to quicksort a mixed string/integer list;
`mbpp_easy/265` returns the first n individual elements instead of the requested
list of n-sized chunks. `mbpp_easy/339` implements a max-like branch that matches
the single displayed equal-endpoint example without solving the general divisor
problem. Original sandbox replay confirms the mixed-type sort raises TypeError and the
other cited programs fail full tests. No repair was evaluated.

## Saved-checkpoint trajectories and sequence failures

All 8 intermediate evaluations use the unchanged official solver, full638,
oneGPU,batch256,greedy/max512. Original selected finals remain authoritative.

| Recipe | Update: overall % (arithmetic/GSM/Python-math/MBPP correct) |
|---|---|
|Control768|200:19.25 (8/19/107/6);400:23.97 (23/32/112/6);600:29.28 (25/40/135/9);768:32.15 (28/49/134/13)|
|Same-parent1109|600:26.66 (20/32/130/9);800:28.55 (20/46/126/9);1000:32.76 (32/53/136/10);1109:32.23 (33/50/137/9)|
|75%-parent1109|600:24.12 (14/32/120/7);1000:33.40 (25/50/139/16);1109:31.51 (32/48/135/9)|

There is no hidden early high-performing checkpoint in this sampled grid.
The control keeps improving to its preselected final. Longer recipes peak
slightly before their finals, but declines are inconclusive:1000→1109 is-0.535pp
[-3.404,2.345] for the70% parent and-1.888pp [-4.859,1.062] for the75% parent.
The best retrospective33.40% point does not establish an improvement over32.15%
and is not a newly selected final model. [Paired trajectory statistics](trajectory_comparisons.json).
No comparison here proves an LR optimum or absence of a peak between saved points.

All 7 modern full raw replays match original outputs and correctness on every
problem:4466/4466 outputs, zero drift. The2037 original code programs reproduce
all original pass/fail outcomes in the native sandbox. [Full aggregate diagnostics](failure_summary.json).

| Model | MBPP pass/91 | MBPP wrong-result assertions | MBPP TypeErrors | MBPP token-limit failures |
|---|---:|---:|---:|---:|
|Control768|13|58|13|5|
|Same-parent1109|9|50|16|8|
|75%-parent1109|9|52|14|15|
|Code-heavy+coverage768|11|54|17|3|
|Complete Magicoder768|11|55|17|6|

Categories can overlap with the token-limit column. Control Python-math has 64
wrong-result AssertionErrors,1 TypeError and1 NameError among 66 failures.
Of13 control MBPP TypeErrors,8 concern incorrect numbers of function arguments;
others include mixed-type comparison, unhashable lists and incompatible operand
or index types. This is a combination of API-contract following and semantics,
not merely missing Python syntax.21 programs pass the displayed MBPP test, but
only 13 pass the full tests:8 fail to generalize beyond the shown example.

Control token-limit failures are 6 arithmetic, 3 GSM, 1 Python-math and 5 MBPP.
Even if every one became correct without other changes, the macro-score gain
would be only2.759pp: it cannot by itself explain the gap to40%. Increasing the
official decode cap is forbidden anyway. Longer models have more code cap hits
and occasional whitespace loops despite lower teacher-forced loss. That is a
sequence-generation failure worth monitoring, not proof of global loss overfitting.

Only3 arithmetic and17 GSM failures contain the reference number somewhere in
the raw text; its presence is not proof that answer extraction alone caused a
failure (it can be an input/intermediate quantity).84/98 failed GSM answers even
contain the expected `####` convention. Direct arithmetic examples instead name
the right operation but compute it incorrectly, in short fluent answers: e.g.
`arithmetic/2dm-1411` and `arithmetic/3da-1885`. A wall of incoherent text or a
universal final-answer-format problem is not the principal observed mechanism.

### Native calculator skill is rarely used

[Tool audit](tool_use_audit.json): original GSM train SHA256 is checked against
its sealed record.7009/7100 conversations contain native calculator parts,
22554 calculator calls in total. Yet control greedy replay emits no calculator
calls across 347 math problems. The unchanged tokenizer supervises calculator-call tokens/expressions and masks
external calculator outputs; source inspection finds no universal tool-call
masking defect. GSM occupies only 0.434% of SFT positions in the
current mixture; the other model families make at most a few math tool calls.

In the native training-problem sampling probe,30/512 GSM completions invoke,
close and receive calculator output; only 3 of those are rewarded correct.
Overall178/512 samples are correct. Thus the behavior exists but is rare and
currently unreliable. Calling a calculator cannot repair a wrongly chosen
expression or reasoning plan. These observational rates do not establish that
upweighting tools will help, and the small tool-conditioned sample is selected.

This motivates a targeted test of **retaining correct native tool-call behavior**
and selecting the right arithmetic expression, using only existing unchanged
catalog conversations. First measure loss on the genuine call/expression spans
and inspect train-only examples/target masks. Then isolate a bounded source-weight
or SFT-objective intervention, with coverage/repeats and compute explicitly
controlled. Do not add tool hints to evaluation prompts, edit adapters/engine,
create arithmetic training text, or assume raw CodeParrot exposure teaches this
skill. Such an objective change would be an SFT/integration study, not data-only.

## Is RL worth testing?

The read-only native reward probe completed without updates. It uses 32 source
problems each from GSM8K, TinyGSM and MBPP,16 samples/problem,temperature 1,
top-k 50,max 256, unmodified native problem stream/exclusions/rewards. These problems may have been seen during SFT. This is
training-catalog diagnosis, not held-out performance; greedy256 also differs
from official512 evaluation. No sampled answers become training data.

| Source | Greedy256 solved | Any correct in16 | Mixed reward groups | All-zero groups | Sample success rate |
|---|---:|---:|---:|---:|---:|
| GSM8K |19/32|26/32|26/32|6/32|34.77%|
| TinyGSM |15/32|22/32|22/32|10/32|28.13%|
| MBPP |8/32|8/32|8/32|24/32|2.15%|

There are 8 GSM,7 TinyGSM and3 MBPP problems that greedy misses but at least one
sample solves. Conversely, greedy can solve a problem while all16 high-temperature
samples miss; the code any-correct count is not a superset of greedy successes.
The48/64 math-content groups (GSM plus TinyGSM) with mixed rewards provide
direct evidence of a usable relative-reward signal; general Python MBPP has
only 8/32 such groups and much sparser successes. Native CLI domains matter:
`--math-tokens` trains GSM8K only (26/32 mixed); `--code-tokens` trains the fixed
TinyGSM+MBPP stream (30/64 mixed). TinyGSM is mathematical content rendered as
Python, not part of the native math-token stream. A math-led pilot therefore
means emphasizing GSM8K, not reallocating TinyGSM outside its fixed domain.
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

1. Keep the current control and avoid another broad mixture/compute sweep.
   The completed diagnostics support investigating sequence-level task correctness
   and API/tool behavior; they do not diagnose an architectural ceiling.
2. Highest-priority objective test: design one bounded
   native RL pilot from the control768 parent, recording math/code token budgets
   and exact parent step. Use the fixed algorithm, catalog, exclusion, sampler
   and rewards. Preserve original full-suite greedy evaluation and report all
   four subsets, not just rewarded math. For a concrete initial design, 10M native math tokens and 0 code tokens
   cost an estimated 1.045e16 FLOPs (0.348%B), bringing the control lineage to
   about 80.735%B. This is a cost estimate, not an actual ledger or result; native
   rollout padding/step overshoot must be checked. It isolates GSM reward training;
   a later equal-token math/code allocation contrast would test the other stream.
   This study has not launched RL training.
3. Test SFT optimization separately from data selection: a same-parent768
   global-LR-scale ablation (`init_lr_frac`0.8→0.4, other flags fixed) is a cleaner first test than changing LR, batching
   and mixture together. A separate optimizer-reset study can test the native
   `load_optimizer` flag if metadata/matched diagnostics warrant it. These cross
   the original data-only track and must be declared as SFT/integration studies.
4. For data-only work, prioritize the measured function-call contract, operator
   direction/sign and native calculator-retention defects. Audit train-only
   solution behaviors rather than literal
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

Jobs 5210146 (trajectories),5210148 (RL readiness) and corrected5210168
(matched losses) all COMPLETED/0:0. Initial 5210147 failed admission and is retained.
Initial immutable source62e23b5; retry0eafcf9; every job cs-433/l40s/academic,
oneGPU8CPU,2h limit. No protected/native source, tokenizer, solver, dataset text
or policy weight was changed. Each executed study passed a2-problem inference
smoke; no new full training smoke was run because no policy training changed.
9 research-wrapper and9 recorder checks passed for the retry. No independent
reviewer/sign-off is available; status remains awaiting scientific review.

W&B execution dashboards: [trajectory/raw replay](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/mmo8d567),
[matched likelihood retry](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/5rlmb9y3),
[RL readiness](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/j1em8l75).
Local indexed metrics/archives remain authoritative. Queue was empty at final
live reconciliation; no policy-training job was submitted.

[Slurm accounting](accounting.txt):1478+737+367+463 allocated seconds,
**0.845833 GPUh** including failed admission. All policy training increments=0.
These are study exploration costs, not a lifetime project exploration total.
Destination scratch archives were fully verified by the wrapper. Their compact
indexes/anchors and128 downloaded compact/raw metric files for completed studies
were rechecked locally, plus16 RL compact and27 failed-attempt compact files in
prior downloads. Original25 output/log cohorts contribute57 separately checked
files. Scratch is user-approved temporary storage, not a backed-up archive.
Raw completions and weights remain outside Git; compact records and aggregate
analyses are committed. All 65 file-input raw hashes/sizes reconcile across original producer index, recipe inventory hash and destination index. All score/count/budget fractions are reconciled; original
final selections and the80.386899%B reference ledger are unchanged.

### Matched-likelihood admission failure and correction

Job 5210147 failed before any inference/update: the recipe renamed the imported
optimizer to `p70.pt`, but the recorder's file-input inventory hash includes its
basename. The copied bytes were not admitted under the new name. The failed archive
index confirms raw SHA256 `e9cc347948081efd33bbb94a013d52669d5c4d85c40f65b18a27af94a8e62f4d`
and byte count1246165237 match the original exactly: this was not data corruption. Preserve
attempt01 and its archive; do not call this a scientific failure or data loss.
The new likelihood02 recipe preserves `optim_005176_rank0.pt` and reads a
version2 study specification containing only this path correction. Fresh
immutable retry 5210168 executed successfully, with a regression check for file-input basenames.
The existing trajectory and RL job checkouts remain untouched.

Reproduce saved-output analysis using downloaded archive files and inventory:
`MPLCONFIGDIR=/tmp/cs433-mpl python -m scripts.analyze_research_evidence --evidence <verified-evidence-root> --out <fresh-output-dir> --plot`.
The script verifies each downloaded output/log against the corresponding Git
record's artifact index; raw data need not be committed. Plot and JSON are derived
artifacts. Probe specifications and original/failure recipes are immutable.
