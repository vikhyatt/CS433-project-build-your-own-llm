# 20261209-achkrou-six-source-smoke-a01 — Provided smoke gate for six-source 8331

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261209-achkrou-six-source-smoke-a01`; owner `achkrou`; track SFT.
- Recipe [`configs/experiments/kuma_smoke_v1.json`](../../../configs/experiments/kuma_smoke_v1.json) (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `509ef3a2007da456d00e44a07d4f0d95709216b3` (branch: `backup/achkrou-before-warmdown-reset`).
- Slurm job 5250811, `cs-433/l40s/academic`, 1×L40S, elapsed 00:05:20.
- Recorder start/finish (UTC): 2026-12-09T19:33:32 / 2026-12-09T19:38:24.
- Archive `/scratch/achkrou/cs433-llm/archives/20261209-achkrou-six-source-smoke-a01`; artifact-index SHA256 `5a519e9fa0fd9cf406bd1233443c6177efe109ca810e5dd78e4734395553b906`; storage policy scratch.

## Hypothesis

Verify Kuma l40s environment, data access, training, evaluation, submission packaging and W&B before baseline compute.

## Changes from the selected control

- Control: `none: diagnostic tiny-model run, never a submission candidate`.
- Provided smoke recipe at commit 509ef3a; not a quality result.

## Reproducibility


## Validation

- Recorded stages: `smoke`.
- Execution status `executed`.
- Archive integrity: `scripts.experiments verify` checked 52 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

- No official evaluation was run: **no score exists for this attempt**.

## Interpretation and conclusion

Executed.

## Limitations

No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
