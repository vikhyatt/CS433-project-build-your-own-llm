# 20261203-achkrou-local-mbpp3-tinygsm4-a01 — Mixture 8:3:4:1, attempt 1 (failed)

Status: **awaiting independent scientific review**. Execution: **failed**.

## Experiment identity

- ID `20261203-achkrou-local-mbpp3-tinygsm4-a01`; owner `achkrou`; track SFT.
- Recipe `sft/local-experiments:configs/experiments/achkrou-local-mbpp3-tinygsm4-v1.json` (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `ca6fd9506c72605f3ae00321b86395a7dd0ff83a` (branch: `sft/local-experiments`).
- Slurm job 5190410, `cs-433/l40s/academic`, 1×L40S, elapsed 00:00:37.
- Recorder start/finish (UTC): 2026-12-03T22:11:14 / 2026-12-03T22:11:49.
- Archive `/home/achkrou/cs433-llm/archives/20261203-achkrou-local-mbpp3-tinygsm4-a01`; artifact-index SHA256 `81322d7a88febb0e0bc4cb907ed7b8260890fcdc093f2a1dadcab4e653e998de`; storage policy home (legacy).

## Hypothesis

Increasing TinyGSM sampling weight from 3 to 4 improves the official evaluation score relative to the best observed 8:3:3:1 configuration.

## Changes from the selected control

- Control: `20261203-achkrou-local-mbpp3-tinygsm3-a01`.
- Mixture → `gsm8k:8,mbpp:3,tinygsm:4,smoltalk:1`; 85 steps.
- Recorded change note: Change SFT mixture from gsm8k:8,mbpp:3,tinygsm:3,smoltalk:1 to gsm8k:8,mbpp:3,tinygsm:4,smoltalk:1.
- Recorded change note: Keep 85 SFT steps, pretrained checkpoint, optimizer loading, learning rates, architecture, and evaluation unchanged.
- Recorded change note: Save only the final checkpoint to reduce disk usage.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261130-vagrawal-baseline-04-baseline-a01`, `model-step=2520`, `load-optimizer=1`, `mixture=gsm8k:8,mbpp:3,tinygsm:4,smoltalk:1`, `num-iterations=85`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=85`.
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
- Execution status `failed`; error: `OSError: [Errno 122] Disk quota exceeded: '/home/vagrawal/cs433-llm/archives/20261130-vagrawal-baseline-04-baseline-a01/base/base_checkpoints/20261130-vagrawal-baseline-04-baseline-a01/optim_002520_rank0.pt' -> '/home/ac`.
- Archive integrity: `scripts.experiments verify` checked 8 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

- No official evaluation was run: **no score exists for this attempt**.

## Interpretation and conclusion

Failed at input staging: `OSError: [Errno 122] Disk quota exceeded` while copying the parent checkpoint from `/home/vagrawal/cs433-llm/archives/...`. No training.

## Limitations

No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
