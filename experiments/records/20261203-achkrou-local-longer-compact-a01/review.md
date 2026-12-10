# 20261203-achkrou-local-longer-compact-a01 — Longer SFT (120 requested) with final-only checkpoint

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261203-achkrou-local-longer-compact-a01`; owner `achkrou`; track SFT.
- Recipe `sft/local-experiments:configs/experiments/achkrou-local-longer-compact-v1.json` (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `98c35d17a5d966c1e0f810fc6e828c53ff1e9525` (branch: `sft/local-experiments`).
- Slurm job 5189504, `cs-433/l40s/academic`, 1×L40S, elapsed 00:10:13.
- Recorder start/finish (UTC): 2026-12-03T20:54:55 / 2026-12-03T21:05:04.
- Archive `/home/achkrou/cs433-llm/archives/20261203-achkrou-local-longer-compact-a01`; artifact-index SHA256 `74d6a0ca25be1a0e18f8d2f5fb0c38e5929cfb626d39e5bfec8cea269d32ffb7`; storage policy home (legacy).
- W&B run id `21lypf10` (local telemetry under the run log; credentials not recorded).

## Hypothesis

Test whether 120 SFT steps improve the best observed math-focused mixture, saving only the final checkpoint to reduce storage usage.

## Changes from the selected control

- Control: `20261202-achkrou-sft-math-a01`.
- Mixture 8:4:2:1, `--num-iterations=120`, `--save-every=120` (save only the final checkpoint).
- Recorded change note: Use 120 SFT steps instead of 85.
- Recorded change note: Save checkpoints every 120 steps instead of 25.
- Recorded change note: Keep the original pretrained checkpoint, dataset mixture, optimizer policy, learning rates and evaluation unchanged.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261130-vagrawal-baseline-04-baseline-a01`, `model-step=2520`, `load-optimizer=1`, `mixture=gsm8k:8,mbpp:4,tinygsm:2,smoltalk:1`, `num-iterations=120`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=120`.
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
- Execution status `executed`.
- Archive integrity: `scripts.experiments verify` checked 33 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

| Subset | Correct | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 2/200 | 1.00% | 6 |
| GSM8K Easy | 7/147 | 4.76% | 2 |
| Python Math | 49/200 | 24.50% | 39 |
| MBPP Easy | 2/91 | 2.20% | 0 |

- **Official final score 8.1149%** (equal-weight mean of the four subset accuracies); families math 2.88%, code 13.35%.
- Change vs control `20261130-vagrawal-baseline-04-baseline-a01` (5.9651%): +2.1498pp.
- Change vs own reproduction `20261202-achkrou-sft-control-a02` (6.8503%): +1.2646pp.
- Evaluated checkpoint: latest saved SFT step 104 (loaded by `scripts.evaluate --model=sft:<id>`), model SHA256 `11a45f5e07911c5c6d463d6bcdea0eea54de277cb47440e7f78f33cf896c68fe`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed, but **training stopped at step 104 of 120** when the finite mixture was exhausted (`epoch: 2` at step 104 in the log); the LR schedule was sized for 120 steps, so warmdown ended at lrm≈0.27 rather than 0. Score 8.1149%, −2.14pp vs 8:4:2:1 at 85 steps. Confounded (shorter-than-requested horizon, truncated warmdown, and an undeclared budget: the plan still declared 85 SFT steps). Not a clean duration test.

## Limitations

Era-A lineage: 85-step SFT of the 2520-step baseline-04 pretraining model (35.23% B), four legacy sources (gsm8k/mbpp/tinygsm/smoltalk). Not comparable with the 768-step coverage-first control. Single run; the identical-configuration pair baseline-04 (5.965%) / control-a02 (6.850%) shows ~0.9pp run-to-run spread from GPU nondeterminism alone, and the 8:4:2:1 pair math-a01/local-repeat-a01 differs by 0.39pp. All selection used the 638 official validation problems.
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
