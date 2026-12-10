# 20261210-achkrou-mixture-screen-03-a01 — Mixture screening batch 3 (validation only)

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261210-achkrou-mixture-screen-03-a01`; owner `achkrou`; track SFT.
- Recipe [`configs/experiments/achkrou-mixture-screen-03-v1.json`](../../../configs/experiments/achkrou-mixture-screen-03-v1.json) (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `b74a03b30341263db0574702381df6008dc63872` (branch: `sft/coverage768-achkrou`).
- Slurm job 5259850, `cs-433/l40s/academic`, 1×L40S, elapsed 00:13:45.
- Recorder start/finish (UTC): 2026-12-10T04:45:24 / 2026-12-10T04:58:24.
- Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-screen-03-a01`; artifact-index SHA256 `c54ec621ee35c38b5ecb3137ab183109195fe22eee73e361158bb7cf272b4539`; storage policy scratch.

## Hypothesis

Stage A screening only (no training): native CPU replay of the unchanged SFT packer decides which six-source mixtures can sustain 768 updates under the per-row presentation limits, and records realized occupied-position shares. Includes validator self-tests against the recorded control and smoltalk0.9 proofs and known-invalid fixtures.

## Changes from the selected control

- Control: `20261203-vagrawal-coverage768-01-sft-a01`.
- No training. Control and exhaust self-tests, two order replicates, two MetaMath-up/constant-chat candidates.
- Recorded change note: No policy training or evaluation.
- Recorded change note: Screens configs/screens/20261210-achkrou-mixture-screen-03.json with CUDA hidden.
- Recorded change note: Inputs are the control's hash-pinned SFT sources and tokenizer.

## Reproducibility

- Input `data/sft` sha256 `d9c362e6971b3e25…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `tokenizer` sha256 `a0ad5a347ebb1097…` from `20261203-vagrawal-coverage-01-prep-a01`.

## Validation

- Recorded stages: `screen`.
- Execution status `executed`.
- Archive integrity: `scripts.experiments verify` checked 41 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

- No official evaluation was run: **no score exists for this attempt**.

## Interpretation and conclusion

Executed. Self-tests behaved as expected; all four candidates PASS.

## Limitations

No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
