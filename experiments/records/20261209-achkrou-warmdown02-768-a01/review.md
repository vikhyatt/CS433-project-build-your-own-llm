# 20261209-achkrou-warmdown02-768-a01 — Coverage768 SFT with warmdown ratio 0.2

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261209-achkrou-warmdown02-768-a01`; owner `achkrou`; track SFT.
- Recipe `backup/achkrou-old-mixture-work:configs/experiments/achkrou-warmdown02-768-v1.json` (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `17fe20940e73b8c5f5e23d39fa06c2246f53bab9` (branch: `backup/achkrou-old-mixture-work`).
- Slurm job 5251100, `cs-433/l40s/academic`, 1×L40S, elapsed 00:57:57.
- Recorder start/finish (UTC): 2026-12-09T20:17:32 / 2026-12-09T21:04:46.
- Archive `/scratch/achkrou/cs433-llm/archives/20261209-achkrou-warmdown02-768-a01`; artifact-index SHA256 `f27ba1d6475e03aa292dccdfd07d19854ee897d83da08bd54845b38deb7bc38b`; storage policy scratch.
- W&B run id `xwuz9s6s` (local telemetry under the run log; credentials not recorded).

## Hypothesis

Reducing the SFT warmdown ratio from 0.5 to 0.2 may improve final model accuracy by maintaining a higher learning rate for longer.

## Changes from the selected control

- Control: `20261203-vagrawal-coverage768-01-sft-a01`.
- Only `--warmdown-ratio` 0.5 → 0.2; everything else as the control.
- Recorded change note: Change only the SFT warmdown ratio from 0.5 to 0.2.
- Recorded change note: Keep the original parent checkpoint and optimizer, six-source mixture, batch, 768 steps, learning rates, data, tokenizer and official evaluation unchanged.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261201-vagrawal-webmathcode-01-data-a02`, `model-step=5176`, `load-optimizer=1`, `mixture=gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1`, `num-iterations=768`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.2`, `final-lr-frac=0.0`, `save-every=25`.
- Evaluation flags: `--model=sft:{run_id} --suite=data/val --families=math,code --max-problems=-1 --batch-size=256 --data-flops=0 --device-type=cuda`.
- Input `data/sft` sha256 `d9c362e6971b3e25…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `tokenizer` sha256 `a0ad5a347ebb1097…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `audit/catalog_capacity.json` sha256 `9d9396ff1c5f0b36…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `audit/coverage_allocation.json` sha256 `0ce73846ee01817d…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/model_005176.pt` sha256 `ab6064868abedc1a…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/meta_005176.json` sha256 `8614801abec61ea3…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/optim_005176_rank0.pt` sha256 `6d6d4ba1c3297af5…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Cumulative compute (protocol audit): 2.4116e+18 FLOPs (80.39% of 3e18); C_data 0. Budget log: C_pretrain 2.100e18 (5176 steps), C_SFT 3.116e17 (768 steps).

## Validation

- Recorded stages: `budget`, `budget-detail`, `flops`, `sft`, `evaluate`, `execution-audit`.
- Execution status `executed`.
- Execution audit (`sft_coverage_study.check`) passed. Unique rows / presentations / max per row: gsm8k_full 6351/9643/2; mbpp_full 398/600/2; tinygsm_full 465922/465922/1; metamathqa_full 159963/159963/1; magicoder_full 26116/26116/1; smoltalk_full 315525/315525/1. Limits: GSM8K/MBPP ≤2, others ≤1.
- Archive integrity: `scripts.experiments verify` checked 139 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

| Subset | Correct | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 21/200 | 10.50% | 28 |
| GSM8K Easy | 49/147 | 33.33% | 49 |
| Python Math | 129/200 | 64.50% | 134 |
| MBPP Easy | 14/91 | 15.38% | 13 |

- **Official final score 30.9295%** (equal-weight mean of the four subset accuracies); families math 21.92%, code 39.94%.
- Change vs control `20261203-vagrawal-coverage768-01-sft-a01` (32.1548%): -1.2253pp.
- Selected checkpoint: preselected final SFT step 768, model SHA256 `53cc38a3431833e8bb63068610142082e69b912d5ba21d66f22835486452153c`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed; 30.9295%, −1.23pp vs control. MBPP 14 (best of the 768-step runs alongside tiny080-smol090) but Arithmetic 21. No evidence that a shorter warmdown helps.

## Limitations

Single training run evaluated once on the 638 official validation problems (binomial SE on the overall score ≈1.7pp). Any mixture change reshuffles the whole native training order (TaskMixture seed 42); three same-share control-mixture runs scored 32.15/32.17/30.64 (SD≈0.88pp), and order alone moved GSM8K by up to 13/147. Candidates in the 2026-12-10 search were chosen adaptively using earlier validation scores (selection bias).
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
