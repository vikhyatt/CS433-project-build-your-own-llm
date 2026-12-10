# 20261209-achkrou-coverage768-lr10-a02 — Coverage768 SFT with init_lr_frac 1.0

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261209-achkrou-coverage768-lr10-a02`; owner `achkrou`; track SFT.
- Recipe `backup/achkrou-before-warmdown-reset:configs/experiments/achkrou-coverage768-lr10-v1.json` (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `c9cb4b763a85616ef59ba28b57d055f36ca2c4f0` (branch: `backup/achkrou-before-warmdown-reset`).
- Slurm job 5249512, `cs-433/l40s/academic`, 1×L40S, elapsed 01:00:10.
- Recorder start/finish (UTC): 2026-12-09T16:38:07 / 2026-12-09T17:27:25.
- Archive `/scratch/achkrou/cs433-llm/archives/20261209-achkrou-coverage768-lr10-a02`; artifact-index SHA256 `bd028575e4f53a7194687ee136b49af9466309f4417ed11bf160b81c7d5b5e3f`; storage policy scratch.
- W&B run id `xhgzewm1` (local telemetry under the run log; credentials not recorded).

## Hypothesis

A higher initial LR fraction of 1.0 may improve 768-step coverage-first SFT performance.

## Changes from the selected control

- Control: `20261203-vagrawal-coverage768-01-sft-a01`.
- Only `--init-lr-frac` 0.8 → 1.0; parent, data, mixture, 768 steps, batch, schedule and evaluation as the control. `-a01` (job 5248629) failed in 16 s in kuma_run storage preflight (`storage/home-quota.json` missing) before creating an attempt directory; this is the retry.
- Recorded change note: Change only --init-lr-frac from 0.8 to 1.0.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261201-vagrawal-webmathcode-01-data-a02`, `model-step=5176`, `load-optimizer=1`, `mixture=gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1`, `num-iterations=768`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=1.0`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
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
| Arithmetic | 23/200 | 11.50% | 28 |
| GSM8K Easy | 43/147 | 29.25% | 49 |
| Python Math | 142/200 | 71.00% | 134 |
| MBPP Easy | 11/91 | 12.09% | 13 |

- **Official final score 30.9599%** (equal-weight mean of the four subset accuracies); families math 20.38%, code 41.54%.
- Change vs control `20261203-vagrawal-coverage768-01-sft-a01` (32.1548%): -1.1949pp.
- Selected checkpoint: preselected final SFT step 768, model SHA256 `7e8e3931794c30bd43ed32757a706da0b89493dbaad74ee8ff264b1950ec5246`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed; 30.9599%, −1.19pp vs control. Python Math rose (142 vs 134), Arithmetic (23 vs 28) and GSM8K (43 vs 49) fell. Within the later-measured order-noise range; no evidence that a higher initial LR helps.

## Limitations

Single training run evaluated once on the 638 official validation problems (binomial SE on the overall score ≈1.7pp). Any mixture change reshuffles the whole native training order (TaskMixture seed 42); three same-share control-mixture runs scored 32.15/32.17/30.64 (SD≈0.88pp), and order alone moved GSM8K by up to 13/147. Candidates in the 2026-12-10 search were chosen adaptively using earlier validation scores (selection bias).
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
