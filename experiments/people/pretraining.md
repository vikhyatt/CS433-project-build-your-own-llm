# Pretraining contributor summary

Owner: **(your name)**. Stable owner slug: `pretraining`.
Scope: pretraining architecture/scale, optimizer setup, schedule/LRs, token budget; see
[ownership contract](../baseline.md). Data, SFT and evaluation stay as in the control.
Last updated: 2026-12-01. Status: **personal exploration**, not yet reviewed by a teammate. No run executed yet.

## Current findings

No measured findings. Earlier PP01–PP03 work ([preprocessing.md](preprocessing.md)) was FineWeb filtering, i.e. the
data track, not this one; it ended with three negative/closed results.

Control: a **Kuma L40S rerun** of `configs/experiments/team_baseline_v1b.json` (unchanged recipe, new attempt ID),
so that every PT run is compared on the same hardware. `20261129-team-baseline-01-a02` (RunPod A100, final 6.93,
pre-SFT val bpb 0.8411) is a cross-hardware reference only.

## Planned experiments (recipes ready, uncommitted)

| ID | Recipe | Change vs control | Pretrain FLOPs | Question | Expected |
| --- | --- | --- | --- | --- | --- |
| PT01 | [pt01_d14_fullbudget](../../configs/experiments/pt01_d14_fullbudget.json) | d14, 4,936 steps (2.59B tokens, ~1.37 passes) | 2.949e18 | Does using the full budget with a rebalanced d14 help? | high |
| PT02A | [pt02a_d12_fullbudget](../../configs/experiments/pt02a_d12_fullbudget.json) | d12, 7,309 steps (3.83B tokens, ~2 passes) | 2.966e18 | Same compute: more tokens instead of size? (only if PT01 helps) | medium |
| PT02B | [pt02b_d16_fullbudget](../../configs/experiments/pt02b_d16_fullbudget.json) | d16, 3,467 steps (1.82B tokens) | 2.928e18 | Same compute: more size instead of tokens? (only if PT01 helps) | medium |
| PT03 | [pt03_sqrt_cooldown](../../configs/experiments/pt03_sqrt_cooldown.json) | `--warmdown-shape=sqrt` | 1.02e18 | Does a 1−sqrt LR cooldown lower pre-SFT val bpb? | small |
| PT04 | [pt04_gradclip](../../configs/experiments/pt04_gradclip.json) | `--grad-clip=1.0` | 1.02e18 | Does gradient clipping lower pre-SFT val bpb? | small |

All five keep data, tokenizer, SFT and evaluation arguments identical to v1b (diffed argument by argument).
Budget gates pass (`within_nominal_budget: true`); FLOP checks pass at d14 and d16 (seq 256, as in v1b).
Run-to-run noise of the final score is ~3 points: PT03/PT04 are judged mainly on pre-SFT val bpb.

Source change: `scripts/base_train.py` (not protected) gains `--warmdown-shape {linear,sqrt}` and `--grad-clip`
(defaults keep the original behaviour; a 30-step CPU run without the flags gave identical losses). Clipping is
single-GPU only because gradients are averaged inside the protected optimizer.

## Experiment history

| Attempt / review link | Hypothesis and changes | Control | Four subset scores / final (%) | New training FLOPs / lineage FLOPs | Outcome and next action |
| --- | --- | --- | --- | --- | --- |

## Handoff

- Next: Kuma control run + PT01 (needs a commit on Kuma: the recorder refuses a dirty tree).
- Estimated time on one L40S (rough, from A100 numbers): control ~3–4 h, PT01 ~9–11 h, PT03/PT04 ~3–4 h each.
- Blockers: commit decision; check the `academic` QoS maximum wall time before submitting PT01.
