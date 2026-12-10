# 20261201-achkrou-sft-control-a01 — Baseline SFT reproduction, attempt 1 (failed)

Status: **awaiting independent scientific review**. Execution: **failed**.

## Experiment identity

- ID `20261201-achkrou-sft-control-a01`; owner `achkrou`; track SFT.
- Recipe `sft/local-experiments:configs/experiments/achkrou-sft-control-v1.json` (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `d58d4efadc6b97aee872a304c2cfbec3879e4cd5` (branch: `sft/balanced-mixture-v1`, `sft/code-mixture-v1`, `sft/kuma-baseline`, `sft/local-experiments`, `sft/math-heavy-v1`, `sft/math-mixture-v1`).
- Slurm job 5168298, `cs-433/l40s/academic`, 1×L40S, elapsed 00:01:40.
- Recorder start/finish (UTC): 2026-12-01T23:08:13 / 2026-12-01T23:09:49.
- Archive `/home/achkrou/cs433-llm/archives/20261201-achkrou-sft-control-a01`; artifact-index SHA256 `cb758eecf9a89625ca5b52891c12ce711220dc494dcf940274e17df85e42f188`; storage policy home (legacy).

## Hypothesis

Reproduce the baseline SFT procedure from the exact pretrained baseline-04 checkpoint and optimizer state.

## Changes from the selected control

- Control: `20261130-vagrawal-baseline-04-baseline-a01`.
- None intended: reproduce baseline-04 SFT (`gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1`, one epoch) from its step-2520 model and optimizer.
- Recorded change note: Reuse exact baseline-04 pretrained checkpoint at step 2520.
- Recorded change note: Import tokenizer and four SFT datasets without rebuilding.
- Recorded change note: Remove pretraining execution; preserve its FLOPs in the parent ledger.
- Recorded change note: Keep baseline SFT hyperparameters and evaluation settings unchanged.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261130-vagrawal-baseline-04-baseline-a01`, `model-step=2520`, `load-optimizer=1`, `mixture=gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1`, `num-iterations=-1`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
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
- Archive integrity: `scripts.experiments verify` checked 27 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

- No official evaluation was run: **no score exists for this attempt**.

## Interpretation and conclusion

Failed in the `sft` stage after the budget/FLOP stages: `wandb.errors.errors.UsageError: No API key configured` (Slurm log `slurm-logs/sft-5168298.out`). Infrastructure failure, no training result. Retried as `-a02`.

## Limitations

No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
