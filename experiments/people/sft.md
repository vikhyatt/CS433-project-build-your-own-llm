# SFT contributor summary

Owner for the explicitly authorized scaling study: **Vikhyat Agrawal**, slug `vagrawal`.
Scope: SFT data and optimization from the fixed base checkpoint; see [ownership contract](../baseline.md).
Last updated: 2026-12-01. Two six-source SFT scaling experiments authorized; revised to20% chat at user request.

## Current findings

[Study](../studies/sft_scaling_2026-12-01.md):384/768 SFT updates from the same
Web+Math+Code pretraining step5176, targeting75.1937%/80.3869% total budget.
All six catalog SFT sources;20% chat, five task-source proportions reduced proportionally; exact parent optimizer shared.
Original85-step control scored14.0598%, independent review pending. Prior
[answer/SFT audit](../analysis/20261201-answer-forensics/report.md) found semantic
failures and nominal chat-target dominance; this motivates reallocation but does
not prove its benefit. No new model-quality result. New mixture versus old control
is a joint mixture/duration change;384vs768 is the controlled scaling comparison.
Smoke and shared preparation (including exact CPU horizon/source audit) gate both
model jobs. Preserve full official638 evaluation, final-step selection and all
negative outcomes. Estimated runtime/storage and exact budget terms are in study.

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
