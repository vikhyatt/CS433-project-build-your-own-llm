# Shared experiment index

No training experiments have been measured or registered yet. The reference
recipe is ready for review and execution; its existence is not evidence of a score.

| Attempt / evidence | Owner | Track | Control | Execution / review | Final score (%) | C_total / B | Conclusion |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [20261130-vagrawal-baseline-01-smoke-a01](records/20261130-vagrawal-baseline-01-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | diagnostic only | N/A | Small end-to-end smoke passed. |
| [20261130-vagrawal-baseline-01-prep-a01](records/20261130-vagrawal-baseline-01-prep-a01/review.md) | vagrawal | baseline preparation | none | interrupted / invalid | N/A | N/A | Shared course work quota full; no model training. |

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
