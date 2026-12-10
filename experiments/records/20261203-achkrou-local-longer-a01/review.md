# 20261203-achkrou-local-longer-a01 — Longer SFT (120 steps) of 8:4:2:1, attempt 1 (failed)

Status: **awaiting independent scientific review**. Execution: **failed**.

## Experiment identity

- ID `20261203-achkrou-local-longer-a01`; owner `achkrou`; track SFT.
- Recipe `sft/local-experiments:configs/experiments/achkrou-local-longer-v1.json` (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `a51230403695c39b9be2e7801ddc195c02c4d56a` (branch: `sft/local-experiments`).
- Slurm job 5189181, `cs-433/l40s/academic`, 1×L40S, elapsed 00:03:59.
- Recorder start/finish (UTC): 2026-12-03T20:08:21 / 2026-12-03T20:12:17.
- Archive `/home/achkrou/cs433-llm/archives/20261203-achkrou-local-longer-a01`; artifact-index SHA256 `5a332ba7e1b195585239591562babd25c2e5ccf49bbf03939a54334ab2f59a22`; storage policy home (legacy).
- W&B run id `1uzt9fcx` (local telemetry under the run log; credentials not recorded).

## Hypothesis

Test whether longer SFT improves the best observed mixture.

## Changes from the selected control

- Control: `20261202-achkrou-sft-math-a01`.
- Mixture 8:4:2:1, `--num-iterations=120` (85 → 120).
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
- Archive integrity: `scripts.experiments verify` checked 30 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

- No official evaluation was run: **no score exists for this attempt**.

## Interpretation and conclusion

Failed during `sft` while saving checkpoints: `PytorchStreamWriter failed writing file` / `OSError: [Errno 122] Disk quota exceeded` (home quota). No evaluation. Note: the recipe kept the 85-step budget plan (`C_SFT 3.449e16`), so its declared budget did not match 120 steps.

## Limitations

No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
