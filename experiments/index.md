# Shared experiment index

A baseline has been measured. See the linked raw evidence and analysis; independent scientific review remains pending.

| Attempt / evidence | Owner | Track | Control | Execution / review | Final score (%) | C_total / B | Conclusion |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [20261130-vagrawal-baseline-04-smoke-a01](records/20261130-vagrawal-baseline-04-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | diagnostic | not applicable | Pipeline infrastructure phase. |
| [20261130-vagrawal-baseline-04-baseline-a01](records/20261130-vagrawal-baseline-04-baseline-a01/analysis.md) | vagrawal | baseline | none | executed / awaiting review | 5.965 | 0.3523 | Local baseline; inspect errors before scaling. |
| [20261130-vagrawal-baseline-01-smoke-a01](records/20261130-vagrawal-baseline-01-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | diagnostic only | N/A | Small end-to-end smoke passed. |
| [20261130-vagrawal-baseline-01-prep-a01](records/20261130-vagrawal-baseline-01-prep-a01/review.md) | vagrawal | baseline preparation | none | interrupted / invalid | N/A | N/A | Shared course work quota full; no model training. |
| [20261130-vagrawal-baseline-03-smoke-a01](records/20261130-vagrawal-baseline-03-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | N/A | N/A | End-to-end diagnostic passed; 5m36s. |
| [20261130-vagrawal-baseline-03-prep-a01](records/20261130-vagrawal-baseline-03-prep-a01/review.md) | vagrawal | prep | none | executed / awaiting review | N/A | N/A | Baseline data and default tokenizer prepared and archived. |
| [20261130-vagrawal-baseline-03-baseline-a01](records/20261130-vagrawal-baseline-03-baseline-a01/review.md) | vagrawal | baseline | none | failed / awaiting review | N/A | N/A | Prefill FLOP validation failed before training; no score. |
| [20261130-vagrawal-baseline-04-smoke-a01](records/20261130-vagrawal-baseline-04-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | diagnostic only | N/A | Corrected FLOP checks and full end-to-end smoke passed; 303 seconds. |

Append one linked row per attempt, including failures. Use `unknown` for missing
metrics and `diagnostic` for partial evaluations. Keep all four subset scores,
stage FLOPs, and selected checkpoint identity in the linked review. Add measured
numbers only from archived evidence. See [workflow](README.md).

## Launch snapshot: 2026-11-30

[Kuma submission receipt](launches/20261130-vagrawal-baseline-01.json): smoke job
`5134410` queued for priority; baseline pipeline `5134411` queued with
`afterok:5134410`. Source commit: `9df2ffd`. Both use `cs-433`, `l40s`, `academic`,
one GPU. This is a submission-time snapshot, not a live status or measured result.
The 2x exposure design has not been submitted. See [Kuma runbook](kuma.md).

## Home/scratch retry incident

Smoke `5135091` failed in quota preflight; dependent baseline `5135092` was
cancelled. See [failure evidence and correction](incidents/20261130-kuma-quota-check.md).
The migration is [checksum verified](migrations/20261130-work-to-home-scratch.json).
No baseline quality score exists yet.

## Corrected retry submission: 2026-11-30

[Submission receipt](launches/20261130-vagrawal-baseline-03.json): source
`000b558`, smoke **5135945** pending priority; baseline **5135946** pending
`afterok:5135945`, as checked immediately after submission. These are queue states,
not completed training. Both request one L40S under `cs-433` / `academic`.
The 22 workflow/storage tests passed locally and in the pinned Kuma environment.
Home quota headroom was 72.84 GiB; the frontend quota publisher was started.
No full baseline metric is available. The 2x study remains unsubmitted.

## Accounting correction retry

Baseline-04 reuses baseline-03 preparation and fixes only prefill accounting in
`nanochat/gpt.py`. Its smoke recipe adds official d4/256 and d12/1024 FLOP checks
before the original end-to-end smoke. No architecture, training FLOPs, stage
arguments, data or evaluation changes. See the [runbook](kuma.md).
No quality result exists yet; the retry is not a measured improvement.

## Baseline-04 FLOP checks

[Passing check evidence](checks/20261130-prefill-accounting/review.md):
d4/256 and d12/1024 official checks both report 0.00% error for training,
prefill and decode. Source `344f001`; 24 workflow tests passed locally and on
Kuma. [Submission receipt](launches/20261130-vagrawal-baseline-04.json)
records smoke job 5139186 and dependent baseline 5139187. Full smoke and training
status must be checked separately; these checks are not a quality result.

## Baseline-04 training started

Job **5139187** on `kl001` (`cs-433` / `l40s` / `academic`) passed budget and
full-architecture FLOP checks, then logged actual pretraining steps 0–2 with
finite losses 10.397865, 10.386414, 10.365295. Initial validation bpb: 3.319500.
This is an early execution snapshot, not a completed model or downstream score.
[Receipt](launches/20261130-vagrawal-baseline-04.json) and
[W&B](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/lpze5yqn).

## Baseline analysis and next scale study, 2026-12-01

[Detailed baseline assessment](analysis/20261201-baseline04/report.md),
[loss curves](analysis/20261201-baseline04/loss_curves.png), and
[lineage audit](analysis/20261201-baseline04/lineage_audit.json).
Final 5.965%, all 638 problems, budget 35.23%; independent review pending.
The 2x design uses a fresh 5040-step random-initialized model and the same data,
tokenizer and SFT procedure (planned 69.31% of B). User authorized temporary
scratch bulk retention; home/Git retain compact evidence and logs.
