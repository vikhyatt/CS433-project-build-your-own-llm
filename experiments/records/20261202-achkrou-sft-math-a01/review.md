# 20261202-achkrou-sft-math-a01 — Math-focused four-source mixture 8:4:2:1

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261202-achkrou-sft-math-a01`; owner `achkrou`; track SFT.
- Recipe `sft/local-experiments:configs/experiments/achkrou-sft-math-v1.json` (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `274d075d4b85dcb32220f9c8c48057c4541d6a6a` (branch: `sft/balanced-mixture-v1`, `sft/code-mixture-v1`, `sft/local-experiments`, `sft/math-heavy-v1`, `sft/math-mixture-v1`).
- Slurm job 5169447, `cs-433/l40s/academic`, 1×L40S, elapsed 00:09:17.
- Recorder start/finish (UTC): 2026-12-02T01:00:18 / 2026-12-02T01:09:27.
- Archive `/home/achkrou/cs433-llm/archives/20261202-achkrou-sft-math-a01`; artifact-index SHA256 `3c25a2d76eb533c0fcf9dec0bef2d62106aa7f646a72d6f794c3df13045c0d8e`; storage policy home (legacy).
- W&B run id `8p43x8jy` (local telemetry under the run log; credentials not recorded).

## Hypothesis

Increasing the relative sampling weight of mathematical instruction data improves arithmetic and GSM8K accuracy relative to the SFT control reproduction.

## Changes from the selected control

- Control: `20261202-achkrou-sft-control-a02`.
- Mixture `gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1` → `gsm8k:8,mbpp:4,tinygsm:2,smoltalk:1`; `--num-iterations=85` fixed.
- Recorded change note: Change SFT mixture from gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1 to gsm8k:8,mbpp:4,tinygsm:2,smoltalk:1.
- Recorded change note: Set explicit target of 85 SFT steps to control planned training compute; verify actual steps and data exhaustion in logs.
- Recorded change note: Keep pretrained checkpoint, optimizer-loading policy, learning rates, architecture, and evaluation unchanged.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261130-vagrawal-baseline-04-baseline-a01`, `model-step=2520`, `load-optimizer=1`, `mixture=gsm8k:8,mbpp:4,tinygsm:2,smoltalk:1`, `num-iterations=85`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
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
| Arithmetic | 4/200 | 2.00% | 6 |
| GSM8K Easy | 10/147 | 6.80% | 2 |
| Python Math | 60/200 | 30.00% | 39 |
| MBPP Easy | 2/91 | 2.20% | 0 |

- **Official final score 10.2501%** (equal-weight mean of the four subset accuracies); families math 4.40%, code 16.10%.
- Change vs control `20261130-vagrawal-baseline-04-baseline-a01` (5.9651%): +4.2850pp.
- Change vs own reproduction `20261202-achkrou-sft-control-a02` (6.8503%): +3.3998pp.
- Evaluated checkpoint: latest saved SFT step 85 (loaded by `scripts.evaluate --model=sft:<id>`), model SHA256 `b8a7c76addaa3674f20ab58b2c99f9210f6af5fe4f84e5632da2c2332a71ecb4`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed; +3.40pp vs control-a02, mainly Python Math (60 vs 38) and GSM8K (10 vs 5). Repeat `local-repeat-a01` gave 9.8649%, so the gain is larger than the observed same-config spread, but n=1 per arm.

## Limitations

Era-A lineage: 85-step SFT of the 2520-step baseline-04 pretraining model (35.23% B), four legacy sources (gsm8k/mbpp/tinygsm/smoltalk). Not comparable with the 768-step coverage-first control. Single run; the identical-configuration pair baseline-04 (5.965%) / control-a02 (6.850%) shows ~0.9pp run-to-run spread from GPU nondeterminism alone, and the 8:4:2:1 pair math-a01/local-repeat-a01 differs by 0.39pp. All selection used the 638 official validation problems.
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
