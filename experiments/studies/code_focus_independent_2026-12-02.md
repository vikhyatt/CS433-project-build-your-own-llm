# Independent Python-focused data and SFT experiments

Owner: Vikhyat Agrawal (`vagrawal`). Authorized 2026-12-02. Design version 1.
Status: submitted; fresh smoke completed4m31s exit0, preparation running, three
training jobs gated by successful preparation. No new measured performance. Independent
review pending. [Launch receipt](../launches/20261202-vagrawal-codefocus-01.json).

The README and the current project PDF were reread, including fixed tokenizer,
catalog/stage boundaries, unchanged evaluation, cumulative FLOPs, allowed data
repetition and protected-file rules. All protected, training/model/loader and
dependency-lock hashes remain identical to the measured control. No generated
training examples, rewritten text, teacher, external weights or RL are used.

## Three treatments and their exact controls

| Attempt | Track | Control | Treatment | Total budget |
|---|---|---|---|---:|
| `20261202-vagrawal-codefocus-01-data-a01` | data | `20261201-vagrawal-webmathcode-01-data-a02` | fresh pretraining30% web/20%math/20%code of total B; original SFT85 | 71.14998% |
| `20261202-vagrawal-python-384-sft-a01` | sft | `20261201-vagrawal-sftscale-384-sft-a02` | Python-focused six-source SFT384 from ORIGINAL pretraining5176 | 75.19367% |
| `20261202-vagrawal-python-768-sft-a01` | sft | `20261201-vagrawal-sftscale-768-sft-a02` | same new SFT stream,768 updates, same ORIGINAL parent | 80.38690% |

There are exactly three full-model experiments. A shared fresh smoke and a
preparation/admission job are additional diagnostic gates. The SFT experiments
do not use the new pretraining model and do not depend on its training job.
No combined-treatment run is authorized by this design. This measures each
pipeline separately; a later combined design would test interactions.

## Pretraining: one mixture change at matched compute

5176 updates, batch512, context1024, d12/width768/head128/full attention. Same
Muon/AdamW, LR/warmup/decay, bf16, SDPA fallback, one L40S and microbatch32 as the
control. Random initialization; no policy or optimizer checkpoint import. Exact
CLI differs from the control only in the copied mixture JSON path, whose weights
change4:2:1 to3:2:2. All original SFT and full evaluation arguments are identical.

Pretraining costs2.100013061124391e18 FLOPs (~70.000435% B); original SFT costs
3.448630413361152e16; cumulative2.1344993652580024e18. There is no planned use of
the5% tolerance. Approximate consumed positions:1.163B web,0.775B math,0.775B code,
rounded to source-homogeneous rows. Actual per-source counts must match within
one1024-position row and the inherited ledger must reconcile before acceptance.

Original source pools remain four FineWeb shards,32 FineMath shards and all ten
standard catalog CodeParrot export files. No filters or source rebuilding. Web
and math targets fit already demonstrated first-pass prefixes. CodeParrot has
470278 unique training documents: higher exposure likely repeats. Repetition is
allowed only for CodeParrot and only after the standard source reader exhausts
its full catalog train pool. The preparation audit reproduces best-fit/cropping
length decisions through the required packed positions plus one global batch
of headroom, requiring at most two code passes. It checks complete first-pass
document traversal. If capacity requires more, preparation fails and dependent
model jobs cannot launch; never silently change the design. Reader epochs include
prefetch/buffer effects and are not exact consumed-document epoch fractions.

Original85-step SFT uses GSM×4,MBPP×8,TinyGSM×1,SmolTalk×1, with the exact original
source fingerprints. The pretraining treatment's optimizer moments naturally
differ; loading them in SFT is the unchanged controlled procedure.

## SFT: change allocation, preserve parent and source pools

Both runs import the same original pretraining5176 model, metadata and rank0
optimizer SHA256 values in `configs/sft/20261201-parent-inputs.json`, plus the
fixed tokenizer. Old85-step SFT weights are not ancestors. Same one-GPU layout,
batch512/micro32/context1024, optimizer loading, explicit LRs, warmdown0.5,
checkpoint25 and evaluation settings as the matched-horizon controls.

| Source | Target share of occupied SFT positions | Fixed train documents |
|---|---:|---:|
| GSM8K | 5% | 7100 |
| MBPP | 0.3% | 446 |
| TinyGSM alias `tinygsm_scale` | 15% | 100000 |
| MetaMathQA | 25% | 100000 |
| Magicoder Python | 34.7% | 20000 |
| SmolTalk | 20% | 46000 |

Python-related50%, mathematical prose30%, chat20%. TinyGSM also supplies math.
These are occupied-position targets; padding is reported separately and charged
to compute. They are not raw example counts, assistant-only target percentages
or literal epoch weights. The original generator's complete384/768 CPU replay
must verify all sources, stream length, per-source positions, supervision masks
and padding before training. Each realized share must be within max(0.05 percentage
points,5% relative) of its target. The common deterministic shuffled pool includes
20% headroom above768; both horizons use identical weights and source ordering.
The finite mixture must not end early. Horizon changes normalized LR progress.

To isolate allocation, all source caps, selections, splits, text and fingerprints
remain identical to the existing six-source study. In particular, Magicoder is
kept at20K rather than expanding its unique pool simultaneously. That useful
coverage question is deferred to a separate experiment. MBPP remains a small
share because increasing its weight mostly repeats446 examples.

New SFT training costs1.557969504389038e17 /3.115939008778076e17 FLOPs. Cumulative
costs include the full2.100013061124391e18 parent, once per lineage. No new
pretraining is performed for the SFT studies, so exploration accounting does not
charge these imported ancestors as newly executed training.

## Hypotheses, selection and interpretation

Raw code exposure may improve Python representations; general programming SFT
may improve problem-to-function translation, return types and edge cases. Neither
is guaranteed. Diagnostics show SFT768 still has73/85 MBPP failures due to wrong
results/runtime errors, with only five capped failures. That motivates the tests
but does not establish a unique causal bottleneck.

Preselect final original-SFT85 or new-SFT384/768, respectively. Retain all saved
checkpoints. Original official solver, all638 validation problems, one evaluation
GPU, batch256, greedy1/cap512; save every per-problem output. Report all four
counts/accuracies, family/final scores, actual lineage/source FLOPs and paired
stratified uncertainty against the matched control, including math regressions.
No posthoc best-step selection or validation-derived training examples. A useful
directional result can remain inconclusive; verified improvement needs independent
review and uncertainty/training-repeat caveats. Do not change the hypothesis
after seeing scores. New768 versus new384 tests horizon/schedule progress, while
each versus its old matched horizon tests only the mixture.

## Execution, validation and storage

All jobs: account `cs-433`, partition `l40s`, qos `academic`, oneGPU/eightCPUs.
Independent immutable checkout for every job; fresh attempt/base/archive paths;
shared pinned environment reused without sync/install. W&B mandatory online via
`scripts.kuma_run`; local logs, metrics and hashes remain authoritative. Home
stores code/telemetry/compact records; scratch stores data, checkpoints and sealed
archives under the user's accepted temporary retention through grading deadline.
Refresh home quota publisher and check scratch before launch; no old data deleted.

Fresh provided end-to-end smoke (tiny model only) plus actual d12 FLOP check must
pass at the source commit. CPU regression checks and expanded-command comparisons
must pass before submission. Model jobs use `afterok` dependencies and reverify the
smoke and sealed preparation, executable hashes, input identities and admission
proofs. They pin only the resolved recipe in their isolated checkout, print its
expanded plan, then invoke the recorder once outside torchrun. Generated recipes
are exported with each record; no executable source is edited by jobs.

Estimated allocations based on measured L40S history: pretraining treatment5–6.5
GPU-hours; SFT384 0.5–0.8; SFT768 0.9–1.3; smoke~0.1; CPU preparation on the
required GPU allocation~0.3–1.5, depending on code tokenization and archive I/O.
Thus estimated incremental study6.8–10.2 GPU-hours; scheduler limits are ceilings,
not expected runtime. New model-training FLOPs sum~2.602e18 across the three
experiments. Historical and actual allocated exploration usage is recorded in
the launch receipt, including failed/cancelled attempts when available.

After every attempt: destination archive verification, compact Git export, exact
selected step/SHA256, actual manifest/tokenizer/ledger/resolved optimizer/settings
and full score checks, review.md, contributor summaries and shared index. Failures
remain evidence; fresh attempt IDs for changes/restarts. No agent reviewer is
created; results stay awaiting review until independently reviewed.

Recipes: `configs/experiments/20261202-vagrawal-codefocus-01-{smoke,prep,template}.json`
and `20261202-vagrawal-python-{384,768}-template.json`. Slurm entrypoints:
`runs/kuma/code_focus_prepare.sbatch`, `runs/kuma/code_focus_train.sbatch` and the
existing `runs/kuma/smoke.sbatch`. The launch receipt records exact submitted jobs,
dependencies, source commit, frozen checkouts and effective walltimes.

## Submitted jobs and implementation evidence

Source commit `589eae88373416ef513fe8efdb50ab1f95680d2d`; isolated home checkouts
and exact dependencies in the receipt. Smoke5172549 -> preparation5172551 ->
pretraining5172552 /SFT3845172553 /SFT7685172555. All use cs-433/l40s/academic.
Scheduler state is a dated snapshot; inspect actual logs before claiming success.

57 tests passed locally and in the pinned cluster environment. All three
cumulative budget gates/planners and expanded plans passed; source import paths
exist. Protected files also have zero diff against `upstream/main`. The actual
architecture FLOP check and provided full smoke remain runtime dependency gates.
Estimated source allocations are not new model-quality results.

Executable changes are confined to observer/planning wrappers:
`sft_scale_study.py` accepts an explicit six-source target map while preserving
its old defaults; `code_focus_study.py` adds capacity/admission/recipe checks;
`experiments.py` whitelists that wrapper. New tests check factor separation,
geometry, ancestry and source targets. Slurm wrappers only pin resolved recipes
and invoke the existing recorder. No training/model/loader/protected files change.

Prior allocated exploration in the scheduler window from2026-11-29 is37.20167
L40S GPU-hours across29 allocated llm-prefixed jobs, including failures and
allocated cancellations. New allocations will be added after execution; imported
parent FLOPs are not newly executed exploration training. This is a windowed
scheduler accounting snapshot, not a claim that every historical allocation or
training FLOP has been independently reconstructed.

Fresh smoke5172549 subsequently completed4m31s/exit0. Both FLOP checks and the
complete provided pipeline passed;55 destination files reverified before
preparation5172551 started. [Smoke record](../records/20261202-vagrawal-codefocus-01-smoke-a01/review.md).
All three main training jobs remain pending preparation; no new quality scores.
