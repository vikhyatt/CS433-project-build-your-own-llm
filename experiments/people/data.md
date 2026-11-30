# Data contributor summary

Owner: **Vikhyat Agrawal**. Stable owner slug: `vagrawal`.
Scope: pretraining data; see [ownership contract](../baseline.md).
Last updated: 2026-11-30. Baseline 20261130-vagrawal-baseline-04-baseline-a01 has been measured; independent review pending.

## Current findings

Measured baseline: `20261130-vagrawal-baseline-04-baseline-a01`. Shared control promotion awaits independent review.
Best supported variant: baseline only. See the linked analysis for training compute; record scheduler GPU-hours separately.

## Experiment history

| Attempt / review link | Hypothesis and changes | Control | Four subset scores / final (%) | New training FLOPs / lineage FLOPs | Outcome and next action |
| --- | --- | --- | --- | --- | --- |

## Handoff

- What is known, with evidence links:
- What failed or remains inconclusive:
- Next planned experiment and expected cost:
- Blockers, missing artifacts or checks:

Keep this file concise. Append history for every attempt, including failures;
link detailed reviews and archives. Record dates and uncertainty; don't replace
old results with the latest winner.

## Kuma plan

See [cluster runbook](../kuma.md) and [study plan](../studies/data_scaling_2026-11-30.md).
First: debug smoke, exact baseline data/tokenizer preparation, baseline model and
full official evaluation, all under `cs-433` / `l40s` / `academic` and logged to
W&B. Next: 2x pretraining exposure, conditional on baseline findings. The baseline's measured result and pending review are linked below.

Submission snapshot: [launch receipt](../launches/20261130-vagrawal-baseline-01.json).
Smoke `5134410` and dependent baseline `5134411` were accepted by Slurm on
2026-11-30 at source `9df2ffd`. No completed result was available at submission.

## Outcome update: 2026-11-30

- [Smoke evidence](../records/20261130-vagrawal-baseline-01-smoke-a01/review.md): passed in 4m48s; diagnostic cumulative training compute 1.984316178432e13 FLOPs.
- [Baseline preparation failure](../records/20261130-vagrawal-baseline-01-prep-a01/review.md): stopped after repeated disk-quota errors; shared course fileset is full. No baseline model trained or evaluated.
- Allocated exploration usage across these two jobs: 465 seconds = 0.129167 GPU-hours on one L40S. This includes setup and failed downloads.
- Storage selected and migrated; see the update below. The 2x exposure study remains unsubmitted.

## Storage migration: 2026-11-30

User selected personal home and scratch. Code, environment, Slurm logs, telemetry
and verified archives are under `/home/vagrawal/cs433-llm`; active data, checkpoints
and caches are under `/scratch/vagrawal/cs433-llm`. See the
[relocation map](../relocations/20261130-work-to-home-scratch.json) for the old smoke
and quota-interrupted attempt. Historical hashes and raw provenance are unchanged.
The retry uses a new pipeline ID and must pass a fresh smoke with the storage
profile. No full baseline score is available yet.

## Quota-check correction

The home/scratch retry smoke `5135091` failed before training; baseline `5135092`
was automatically cancelled. [Incident](../incidents/20261130-kuma-quota-check.md)
records the compute-node permission restriction and diagnostic job `5135215`.
The fix uses fresh frontend quota metadata. Next: a new smoke-gated baseline
attempt. Full scores and baseline checkpoint remain unavailable; 2x is unsubmitted.

## Corrected retry submission: 2026-11-30

[Submission receipt](../launches/20261130-vagrawal-baseline-03.json): source
`000b558`, smoke **5135945** pending priority; baseline **5135946** pending
`afterok:5135945`, as checked immediately after submission. These are queue states,
not completed training. Both request one L40S under `cs-433` / `academic`.
The 22 workflow/storage tests passed locally and in the pinned Kuma environment.
Home quota headroom was 72.84 GiB; the frontend quota publisher was started.
No full baseline metric is available. The 2x study remains unsubmitted.

## Baseline-03 outcome and baseline-04 design

- [Smoke](../records/20261130-vagrawal-baseline-03-smoke-a01/review.md) passed (job 5135945, 336 seconds).
- [Preparation](../records/20261130-vagrawal-baseline-03-prep-a01/review.md) succeeded; fixed-tokenizer and data hashes are pinned for reuse.
- [Baseline](../records/20261130-vagrawal-baseline-03-baseline-a01/review.md) stopped at prefill FLOP validation (-7.31% estimate error), before training. Job 5135946 allocated 2923 seconds including preparation.
- Cumulative allocated exploration time through baseline-03: 3739 seconds = 1.03861 GPU-hours; this includes failed jobs and preparation, not GPU utilization. Diagnostic training across smoke-01 and smoke-03 totals 3.968632356864e13 FLOPs; no baseline weights exist.
- Baseline-04 is a shared accounting correction, not a data ablation. Only prefill estimation changes; actual model operations, training estimate, all training/evaluation arguments, data and tokenizer stay fixed. Both official FLOP sizes and a fresh end-to-end smoke must pass before training.
- Estimated baseline training budget remains 1.0569037913889178e18 FLOPs (35.23%); admission reserves the existing eight-hour one-L40S job ceiling. Actual time remains unknown. No 2x job is authorized for automatic launch before baseline analysis.

## Measured baseline: 20261130-vagrawal-baseline-04-baseline-a01

[Audited result](../records/20261130-vagrawal-baseline-04-baseline-a01/analysis.md): final 5.965%; lineage training 1.056904e+18 FLOPs. Independent review pending.

Next: review the saved outputs, validation-loss trend and source repetition, then evaluate the predeclared 2x-exposure study.
