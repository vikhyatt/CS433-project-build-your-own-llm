# 20261210-achkrou-mixture-smoke-a02 — Provided smoke gate for the mixture search

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261210-achkrou-mixture-smoke-a02`; owner `achkrou`; track SFT.
- Recipe [`configs/experiments/kuma_smoke_v1.json`](../../../configs/experiments/kuma_smoke_v1.json) (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `19a415fb0a78349ee046ad84e69d9c94bbd39c8d` (branch: `sft/coverage768-achkrou`).
- Slurm job 5253268, `cs-433/l40s/academic`, 1×L40S, elapsed 00:04:08.
- Recorder start/finish (UTC): 2026-12-09T23:48:54 / 2026-12-09T23:52:42.
- Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-smoke-a02`; artifact-index SHA256 `b3822e4dfb7bd708a421f6bfc66acd559b861706d1b22083beef19659aef04a5`; storage policy scratch.

## Hypothesis

Verify Kuma l40s environment, data access, training, evaluation, submission packaging and W&B before baseline compute.

## Changes from the selected control

- Control: `none: diagnostic tiny-model run, never a submission candidate`.
- Provided smoke at commit 19a415f. `-a01` (job 5252869) failed in 16 s in storage preflight (stale home-quota snapshot) before creating a recorder run; the publisher was restarted.

## Reproducibility


## Validation

- Recorded stages: `smoke`.
- Execution status `executed`.
- Archive integrity: `scripts.experiments verify` checked 52 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

- No official evaluation was run: **no score exists for this attempt**.

## Interpretation and conclusion

Executed; not a quality result.

## Limitations

No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
