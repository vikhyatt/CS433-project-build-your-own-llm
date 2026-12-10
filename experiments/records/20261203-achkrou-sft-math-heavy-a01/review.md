# 20261203-achkrou-sft-math-heavy-a01 — Math-heavy four-source mixture 10:4:2:1

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261203-achkrou-sft-math-heavy-a01`; owner `achkrou`; track SFT.
- Recipe `sft/local-experiments:configs/experiments/achkrou-sft-math-heavy-v1.json` (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `06e6b1bdbdc3efcc253b5c25f9748f2083810415` (branch: `sft/local-experiments`, `sft/math-heavy-v1`).
- Slurm job 5188004, `cs-433/l40s/academic`, 1×L40S, elapsed 00:16:54.
- Recorder start/finish (UTC): 2026-12-03T17:04:52 / 2026-12-03T17:21:13.
- Archive `/home/achkrou/cs433-llm/archives/20261203-achkrou-sft-math-heavy-a01`; artifact-index SHA256 `4d34ba78b1707ae5a7620d49dcdcf5d5dc11ed02d75b5c32987cc9652293c706`; storage policy home (legacy).
- W&B run id `nus9f6kj` (local telemetry under the run log; credentials not recorded).

## Hypothesis

Increasing GSM8K sampling weight beyond the best observed math-focused mixture improves the official evaluation score without reducing code performance.

## Changes from the selected control

- Control: `20261202-achkrou-sft-math-a01`.
- Mixture → `gsm8k:10,mbpp:4,tinygsm:2,smoltalk:1`; 85 steps.
- Recorded change note: Change mixture from gsm8k:8,mbpp:4,tinygsm:2,smoltalk:1 to gsm8k:10,mbpp:4,tinygsm:2,smoltalk:1.
- Recorded change note: Keep 85 SFT steps, original pretrained checkpoint, optimizer loading, learning rates, architecture, and evaluation protocol unchanged.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261130-vagrawal-baseline-04-baseline-a01`, `model-step=2520`, `load-optimizer=1`, `mixture=gsm8k:10,mbpp:4,tinygsm:2,smoltalk:1`, `num-iterations=85`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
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
- Archive integrity: `scripts.experiments verify` checked 42 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

| Subset | Correct | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 1/200 | 0.50% | 6 |
| GSM8K Easy | 8/147 | 5.44% | 2 |
| Python Math | 38/200 | 19.00% | 39 |
| MBPP Easy | 2/91 | 2.20% | 0 |

- **Official final score 6.7850%** (equal-weight mean of the four subset accuracies); families math 2.97%, code 10.60%.
- Change vs control `20261130-vagrawal-baseline-04-baseline-a01` (5.9651%): +0.8199pp.
- Change vs own reproduction `20261202-achkrou-sft-control-a02` (6.8503%): -0.0654pp.
- Evaluated checkpoint: latest saved SFT step 85 (loaded by `scripts.evaluate --model=sft:<id>`), model SHA256 `cef1db51e8bd358e08401e7a656e9b8678fe6e3036d109dd45eb31e67b427e7b`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed; −3.47pp vs math-focused 8:4:2:1. Further GSM8K upweighting did not help.

## Limitations

Era-A lineage: 85-step SFT of the 2520-step baseline-04 pretraining model (35.23% B), four legacy sources (gsm8k/mbpp/tinygsm/smoltalk). Not comparable with the 768-step coverage-first control. Single run; the identical-configuration pair baseline-04 (5.965%) / control-a02 (6.850%) shows ~0.9pp run-to-run spread from GPU nondeterminism alone, and the 8:4:2:1 pair math-a01/local-repeat-a01 differs by 0.39pp. All selection used the 638 official validation problems.
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
