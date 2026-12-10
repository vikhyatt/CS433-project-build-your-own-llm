# 20261210-achkrou-mixture-screen-01-a02 — Mixture screening batch 1 (validation only)

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261210-achkrou-mixture-screen-01-a02`; owner `achkrou`; track SFT.
- Recipe [`configs/experiments/achkrou-mixture-screen-01-v1.json`](../../../configs/experiments/achkrou-mixture-screen-01-v1.json) (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `19a415fb0a78349ee046ad84e69d9c94bbd39c8d` (branch: `sft/coverage768-achkrou`).
- Slurm job 5252903, `cs-433/l40s/academic`, 1×L40S, elapsed 00:29:32.
- Recorder start/finish (UTC): 2026-12-09T23:47:51 / 2026-12-10T00:16:44.
- Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-screen-01-a02`; artifact-index SHA256 `fbf479718706742f169eeedd6982406a4eaf759191071f799618f1014d17c326`; storage policy scratch.

## Hypothesis

Stage A screening only (no training): native CPU replay of the unchanged SFT packer decides which six-source mixtures can sustain 768 updates under the per-row presentation limits, and records realized occupied-position shares. Includes validator self-tests against the recorded control and smoltalk0.9 proofs and known-invalid fixtures.

## Changes from the selected control

- Control: `20261203-vagrawal-coverage768-01-sft-a01`.
- No training. Native packing replay of 12 candidates (6 self-tests) with CUDA hidden. `-a01` (job 5252868) failed in 2 s before recorder start on the clean-tree check (log file untracked); no attempt directory.
- Recorded change note: No policy training or evaluation.
- Recorded change note: Screens configs/screens/20261210-achkrou-mixture-screen-01.json with CUDA hidden.
- Recorded change note: Inputs are the control's hash-pinned SFT sources and tokenizer.

## Reproducibility

- Input `data/sft` sha256 `d9c362e6971b3e25…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `tokenizer` sha256 `a0ad5a347ebb1097…` from `20261203-vagrawal-coverage-01-prep-a01`.

## Validation

- Recorded stages: `screen`.
- Execution status `executed`.
- Archive integrity: `scripts.experiments verify` checked 47 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

- No official evaluation was run: **no score exists for this attempt**.

## Interpretation and conclusion

Executed. Self-tests passed: control and smoltalk0.9 reproduced their recorded per-source unique rows exactly; 8331, exhaust, over-limit and missing-source fixtures failed for the expected reasons. All six exploratory candidates PASS.

## Limitations

No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
