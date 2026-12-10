# 20261203-achkrou-local-longer-a02 — Longer SFT (120 steps), attempt 2 (failed)

Status: **awaiting independent scientific review**. Execution: **failed**.

## Experiment identity

- ID `20261203-achkrou-local-longer-a02`; owner `achkrou`; track SFT.
- Recipe `sft/local-experiments:configs/experiments/achkrou-local-longer-v1.json` (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `6f1f04d5172acd28893194ca27d44030434fcdfc` (branch: `sft/local-experiments`).
- Slurm job 5189380, `cs-433/l40s/academic`, 1×L40S, elapsed 00:08:37.
- Recorder start/finish (UTC): 2026-12-03T20:40:21 / 2026-12-03T20:48:51.
- Archive `/home/achkrou/cs433-llm/archives/20261203-achkrou-local-longer-a02`; artifact-index SHA256 `3d9e5813b752ed66015e9be7a4599e2a4b06612e3dde1722d8041c382e840cd7`; storage policy home (legacy).
- W&B run id `ra6z6lef` (local telemetry under the run log; credentials not recorded).

## Hypothesis

Test whether longer SFT improves the best observed mixture.

## Changes from the selected control

- Control: `20261202-achkrou-sft-math-a01`.
- As `-a01`, commit 6f1f04d ("Delete for space").
- Recorded change note: Test SFT mixture gsm8k:8,mbpp:4,tinygsm:2,smoltalk:1 for 120 steps.
- Recorded change note: Keep the original pretrained checkpoint, optimizer policy, learning rates, model architecture and evaluation protocol.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261130-vagrawal-baseline-04-baseline-a01`, `model-step=2520`, `load-optimizer=1`, `mixture=gsm8k:8,mbpp:4,tinygsm:2,smoltalk:1`, `num-iterations=120`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
- Evaluation flags: `--model=sft:{run_id} --suite=data/val --families=math,code --max-problems=-1 --batch-size=256 --data-flops=0 --device-type=cuda`.
- Input `base_checkpoints/20261130-vagrawal-baseline-04-baseline-a01/model_002520.pt` sha256 `11d803f304105be3…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Input `base_checkpoints/20261130-vagrawal-baseline-04-baseline-a01/optim_002520_rank0.pt` sha256 `1df1e4f2f933cc1c…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Input `base_checkpoints/20261130-vagrawal-baseline-04-baseline-a01/meta_002520.json` sha256 `fc0fceea055e9434…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Input `tokenizer` sha256 `a0ad5a347ebb1097…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Input `data/sft/gsm8k` sha256 `4d076e19012b64c6…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Input `data/sft/mbpp` sha256 `4f41c444a429bf40…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Input `data/sft/tinygsm` sha256 `7e03f50f9b7187d8…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Input `data/sft/smoltalk` sha256 `2207d47bda805586…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Budget stage declared C_pretrain 1.022e18 (2520 steps) + C_SFT 3.449e16 (85 steps) = 1.057e18 (35.23% B); C_data 0.

## Validation

- Recorded stages: `budget`, `budget-detail`, `flops`, `sft`, `evaluate`.
- Execution status `failed`; error: `RuntimeError: Stage sft failed with exit code 1`.
- Archive integrity: `scripts.experiments verify` checked 39 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

- No official evaluation was run: **no score exists for this attempt**.

## Interpretation and conclusion

A first submission under this ID (job 5189331) failed in 1 s on the recorder clean-tree check before creating an attempt directory. This recorded attempt (job 5189380) then failed during `sft` with the same checkpoint-write / disk-quota error after saving step 100. No evaluation.

## Limitations

No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
