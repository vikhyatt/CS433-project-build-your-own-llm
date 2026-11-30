# Data contributor summary

Owner: **Vikhyat Agrawal**. Stable owner slug: `vagrawal`.
Scope: pretraining data; see [ownership contract](../baseline.md).
Last updated: 2026-11-30. No training result has been measured yet.

## Current findings

No measured findings. Shared control: pending first verified baseline.
Best supported variant: none. Exploration compute / GPU-hours: not measured.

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
W&B. Next: 2x pretraining exposure, conditional on baseline findings. No scores
or training-quality conclusions are available until those jobs finish.

Submission snapshot: [launch receipt](../launches/20261130-vagrawal-baseline-01.json).
Smoke `5134410` and dependent baseline `5134411` were accepted by Slurm on
2026-11-30 at source `9df2ffd`. No completed result was available at submission.
