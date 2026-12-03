# SFT completeness, parent transfer and 90% scaling

Owner: Vikhyat Agrawal (`vagrawal`). Authorized 2026-12-02. These are four unique
model experiments: the user's repeated references to the three recommendations
do not authorize duplicate copies. No combined chat+code filter or LR experiment
is included. Prior findings: [code-focus analysis](../analysis/20261202-codefocus-results/report.md).

## Frozen comparisons

Control: `20261201-vagrawal-sftscale-768-sft-a02`, final step 768, overall 25.9511%,
awaiting independent review. Original parent is Web/Math/Code step 5176; code-heavy
parent is `20261202-vagrawal-codefocus-01-data-a01`, pretraining step 5176. Import
model, metadata and all single-GPU optimizer shards from their sealed inventories.
Their old 85-step SFT descendants are not ancestors of any new SFT run.

| Kind / attempt ID | Treatment versus balanced control | Track | P/S steps | Cumulative %B |
|---|---|---|---|---:|
| chat / `20261202-vagrawal-chatcomplete-01-sft-a03` | Only SmolTalk whole-conversation selection; preserve 46K training cap and nominal occupied share | SFT | 5176/768 | 80.3869 |
| code / `20261202-vagrawal-codecomplete-01-sft-a03` | Only Magicoder whole-conversation selection; preserve 20K training cap and nominal occupied share | SFT | 5176/768 | 80.3869 |
| codeparent / `20261202-vagrawal-codeparent-01-sft-a03` | Only pretraining parent changes to code-heavy; exact original SFT mixture and stream | Integration/parent transfer | 5176/768 | 80.3869 |
| scale90 / `20261202-vagrawal-scale90-01-integration-a03` | Fresh native 75% pretraining +15% SFT; original source proportions and unique pools | Integration/scaling | 5545/1109 | 89.9890 |

Per update: 512 sequences ×1024 positions ×773851824 FLOPs/position =
405721225101312 FLOPs. Existing-parent experiments add 3.115939e17 FLOPs each.
Scale90 pretraining costs 2.249724e18 (74.990806%B); SFT costs 4.499448e17
(14.998161%B), total 2.699669e18. Nominal limits apply without spending tolerance.

Interpret 40–20–10 as proportions 4:2:1 when pretraining grows to 75%: actual
target contributions are approximately 42.852/21.426/10.713%B. Original four
FineWeb shards, 32 FineMath shards and all ten CodeParrot catalog exports remain
fixed. FineWeb/FineMath must stay first-pass; CodeParrot can repeat only after
full traversal. The scaled job checks FineWeb first-pass capacity before training
and reuses demonstrated longer math/code prefixes with unchanged loaders. Stop
on insufficient capacity; do not silently change shards, mixture or guards.

## Selection policy and SFT source balance

Use the standard pipeline filter hook only. A conversation must end with an
assistant message, its full fixed-tokenizer rendering must fit within 1025
tokens (1024 shifted model positions), and at least one supervised target must
survive. Never truncate/repair/rewrite the source, split off turns or manufacture
EOS. Tokenize at 1026 to distinguish an exact-fit conversation from a longer one;
the original renderer performs the work unchanged. No model selection calls;
`data_flops=0`.

Build `smoltalk_complete` and `magicoder_complete` separately using exact archived
raw catalog caches through `scripts.prepare_data`. The pipeline refills caps
after filtering, deduplication/decontamination and split; require exactly 46K/20K
train rows. New aliases make changes explicit; unchanged sources preserve exact
manifests. Selection changes source holdouts and example-length distribution,
so native validation bpb is not automatically comparable.

Original occupied SFT shares: GSM 4.432133%, MBPP 0.221607%, TinyGSM 22.160665%,
MetaMath 31.024931%, Magicoder 22.160665%, chat 20%. Preserve the exact original
epoch weights for every unchanged source in each selection treatment. Recalibrate
only the selected source to its original nominal token allocation. The original
CPU best-fit generator must complete 768 updates and reproduce source shares
within max(0.05 percentage points, 5% of the source target), with padding and
assistant targets counted separately. No silent cap reduction.

Code-parent treatment uses the exact original epoch weights, including ordering.
Long SFT keeps the same unique six-source pools and physical shares, but requires
a larger finite epoch pool with 20% headroom above 1109 steps. This changes stream
shuffle/repetitions and the normalized LR horizon; document it rather than call
this a pure duration or iso-total allocation ablation.

## Shared infrastructure and gates

One versioned study config contains four designs and references a standard data
config containing the two allowed selection specs. One orchestration module reuses the existing epoch solver, exact-generator
CPU packing audit and measured control stage commands. One shared sbatch file
serves preparation and all four models. Only resolved hash-pinned execution
recipes are generated, in each worker's isolated checkout, then committed before
the recorder runs; do not create four copied training implementations/templates.

Fresh smoke attempt `20261202-vagrawal-sftquality-03-smoke-a01` runs the provided
full smoke plus small/d12 FLOP checks. Successful smoke gates shared preparation
`20261202-vagrawal-sftquality-02-prep-a02`, then the four independent jobs. The
scaled job's capacity gate is inside its own recorder, so an admission failure
there does not block the other three. Generated-recipe commits may differ; no
executable/config/lock/suite changes after smoke/preparation.

Use `cs-433/l40s/academic`, one GPU, eight CPUs. Expected new allocation: three
SFT runs ~0.8–1.3 GPU-hours each; scale90 ~6–8 hours; smoke ~5 minutes; preparation
~10–40 minutes depending on catalog filtering and CPU packing. Scheduling delay
is extra. Known previous windowed exploration allocation: 44.695 L40S GPU-hours,
not a full reconstruction of every historical FLOP. Record actual new use later.
No dependency sync/install in the shared pinned environment.

## Training/evaluation and failure contracts

Model d12/width768/6heads/context1024, global512/micro32/accum16, bf16/SDPA,
Muon/AdamW and all explicit original LR/schedule settings remain unchanged.
SFT loads optimizer moments; pretraining horizon affects native schedule and
inherited optimizer metadata. No optimizer reset or continuation from an SFT
sibling. The long parent starts randomly with its own native schedule.

Mandatory online W&B for every attempt. Bulk data/checkpoints/sealed archives
remain on user-authorized temporary scratch; telemetry and compact records go
to home/Git. Verify destination indexes and export even failures. Keep every
intermediate checkpoint. Final step is preselected, not the best validation peak.

Run unchanged official math+code evaluation, all638, one GPU, batch256, greedy
single512-token answer; save per-problem outputs. Verify actual updates, source
counts/reader epochs, finite losses, effective geometry/batches/optimizer loading,
source fingerprints against ancestor ledger, model hashes, cumulative stage FLOPs
and evaluation completeness. Record all four accuracies and uncertainty. Execution
is not scientific verification; independent review remains pending.

## Revision01 cancellation

The first six-job dependency chain (5180915–5180920) was cancelled after a final
contract check found study metadata sections were passed to the standard data
CLI. Revision02 separates data configuration from study metadata and adds a
regression check invoking the unchanged config validator. Preserve original
receipts and any smoke evidence; no full-size model training from revision01
may proceed. Active model attempts use suffix a02 and new smoke/preparation IDs.

Revision01 cancellation allocated35 GPU-seconds to smoke; preparation and all
model jobs allocated0. The recorder had not created an attempt directory; retain
Slurm logs and the cancellation receipt rather than invent a recorder export.
Revision02 source605f385 passes69 local and pinned checks; both nominal budgets
pass. [Active launch receipt](../launches/20261202-vagrawal-sftquality-02.json).

## Scheduler-warning retry, revision03

Smoke5180926 was interrupted after885 seconds: its30-minute request inherited
a15-minute warning (`SIGUSR1`, recorded signal10), and the wrapper deliberately
terminated the recorder. Both FLOP checks passed, but no full end-to-end smoke
success exists for revision02. Afterok cancelled preparation and all four model
jobs with0 allocation; no full-size model training ran. The wrapper verified40
archive files and exported the failed compact record.

Retry uses a one-hour smoke request, five-minute warning, and hash-pinned raw
task caches from the failed smoke to avoid repeated downloads. No smoke model
or tokenizer is imported into production. The generic smoke sbatch warning is
corrected to300 seconds. Preparation design stays unchanged but gets attempt
`20261202-vagrawal-sftquality-02-prep-a02`; model attempt suffixes become a03.
The recipe generator now accepts that exact successful retry ID explicitly; it
still requires the frozen preparation recipe and unchanged executable hashes.
All four scientific treatments, data caps/shares, horizons and budgets remain
unchanged.70 regression tests pass locally and in the pinned Kuma environment; new full smoke pending.

Retry submitted at source871fe38: smoke5181018 pending resources, prep5181019
and models5181020–5181023 afterok-gated.70 local/pinned checks and both nominal
budgets pass. Controller confirms smoke TimeLimit01:00:00.
[Revision03 receipt](../launches/20261202-vagrawal-sftquality-03.json). Known
prior windowed exploration allocation including the two failed/cancelled gates
is44.95056 L40S GPU-hours before revision03 starts; this is allocation, not GPU
utilization or a complete historical FLOP reconstruction.

## Completed gates and live model status, 23:43 CET

Smoke5181018 completed17m49s; prep5181019 completed51m25s, all stages exit0.
Local compact checks match18/20 indexed files respectively and both archive-index
anchors. These are infrastructure/admission results, not performance evidence.
Selected SmolTalk46K and Magicoder20K have0 clipped/zero-target training rows;
all four requested packing horizons/source shares admitted.

No new final evaluation exists: code-heavy-parent SFT5181022 at482/768, train
loss0.351469, native held-out bpb0.5614/0.3758/0.3924 at0/200/400; scale90
pretraining5181023 logged402/5545, loss3.092382, bpb3.630644->1.279274 at0->250.
All logged losses finite at the snapshot. Loss/bpb are not benchmark accuracy.

Selection jobs5181020/5181021 show `CANCELLED by0`, ReasonDependency, after
98/88 allocated seconds; no batch logs or recorder/model results were produced.
Both upstream gates succeeded. The underlying scheduler cancellation mechanism
is not established; do not invent a Python/training failure. Source871fe38
remains frozen. Only these two are retried as a04, jobs5181570/5181571, after
checking completed gate records. Their unchanged worker still verifies the exact
smoke commit and full sealed preparation/source hashes. No Slurm dependency is
placed on the already completed jobs. Existing running checkouts stay untouched.
[Receipt and timestamped snapshot](../launches/20261202-vagrawal-sftquality-04.json).

## Chat-only startup retry, 2026-12-03

Chat5181570/a04 again shows `CANCELLED by0`, elapsed112 seconds, ReasonNone,
ExitCode0:0, nodekl017. Its batch step is CANCELLED and extern COMPLETED; no
application log or recorder directory exists. Admin/System/Comment fields are
empty. Nodekl017 is MIXED+PLANNED, no failed/drained state or reason reported.
The exact cancellation mechanism is unknown. Earlier ReasonDependency fields
were scheduler metadata, not proof of an application/dependency-code defect.

Magicoder5181571 is PENDING Priority with Dependency(null), valid paths and the
original2-hour/one-GPU cs-433/l40s/academic request. Do not discard its priority
by restarting it merely because another job was cancelled. It is unchanged.

Only chat is resubmitted as a05, job5181659, a fresh checkout at source871fe38.
Both successful gate records are checked and the unchanged worker still verifies
the full smoke/preparation evidence before recording/training. No new scientific
recipe, data/optimizer/model change, unrecorded resume, node exclusion or stale
Slurm dependency is introduced. A bounded retry restores the authorized study;
root cancellation information would require cluster-side scheduler logs if it
recurs. [Receipt](../launches/20261203-vagrawal-sftquality-05.json).

## Code-parent result, 2026-12-03

Job5181022 completed all768 SFT steps, full638 evaluation, protocol audit and
archive verification,1h10m37s/exit0. [Review](../records/20261202-vagrawal-codeparent-01-sft-a03/review.md).
Overall25.9351% vs matched25.9511%; arithmetic7.00 vs11.50%, GSM25.85 vs27.21%,
Python61.00 vs58.50%, MBPP9.89 vs6.59%. Code gains offset by math regressions.
Overall paired-problem interval includes0; no training replicates. Final768
selected in advance; all artifacts retained and independent review pending.

## Overnight results and ENOSPC recovery, 2026-12-03

Scale90 job5181023 completed7h10m29s,5545pretraining+1109SFT, all stages0.
Arithmetic25/200, GSM44/147, Python106/200, MBPP6/91; overall25.5063%,
89.9889677%B. Both new parents/scaling experiments remain near the25.9511%
original balanced control. [Mechanical audit](../analysis/20261203-scale90-result.json),
paired-problem95% change interval[-3.939,+3.020]pp excludes training variation.

Magicoder completeness job5181571 reached768 updates, but its final internal
400-problem evaluation raised OSError28 creating`_program.py` under configured
scratch TMPDIR before the final checkpoint save. Latest stored snapshot750 is
not the predeclared768 result. Chat job5181659 saved768, then its full638
evaluation failed on the same temporary-file error. No completed official score
exists for either filter experiment. Do not report partial running accuracy.

Read-only checks now show113TiB available and10.5M free inodes, user quota0
(unlimited); TMPDIR15KiB. A new1.25MiB write/fsync probe passes. Failure-time
shared-filesystem capacity/metadata conditions are unknown; do not claim a
permanent repair or user-quota cause from these observations.

[Recovery receipt](../launches/20261203-vagrawal-sftquality-06.json):5183257
evaluates exact saved chat768 weights only, full original638/defaults, inherited
80.3869%B ledger unchanged. Imports manifests only (evaluation needs no training
text); full processed/raw data and optimizer remain in producer archive.
5183258 repeats the exact code768 SFT from the original pretraining parent;
failed750 is not an ancestor and no shortened/reset-schedule continuation is
substituted. This adds exploration compute, not a second SFT stage to the new
policy lineage. No model/data/optimizer/evaluator/source implementation changes.
Successful frozen-source smoke/data gates reused for identical executable files;
fresh attempts/output directories, online W&B and existing budget/storage guards.
Failure records, snapshots and archives preserved; no scientific sign-off.

### Recovered chat score

Evaluation-only5183257 completed4m20s, source checkpoint SHA identical to the
original preselected768, no policy updates: arithmetic18/200, GSM40/147,
Python118/200, MBPP4/91; overall24.9016%,80.3869%B. All638 saved outputs,
original768 training steps/runtime/ledger and source hashes checked. Paired-problem
95% difference interval[-4.545,+2.469]pp excludes training variance. No established
benefit/harm. Original failed record is preserved; combined training/evaluation
lineage explicit. [Review](../records/20261203-vagrawal-chatcomplete-eval-01-sft-a01/review.md).
Code retry5183258 remains RUNNING, unchanged768-step design.
