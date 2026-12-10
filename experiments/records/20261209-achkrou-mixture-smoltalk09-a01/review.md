# 20261209-achkrou-mixture-smoltalk09-a01 — SmolTalk 0.9

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261209-achkrou-mixture-smoltalk09-a01`; owner `achkrou`; track SFT.
- Recipe [`configs/experiments/achkrou-mixture-smoltalk09-v1.json`](../../../configs/experiments/achkrou-mixture-smoltalk09-v1.json) (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `985487e4d67651501be456fa318bdf000534fbf8` (branch: `sft/coverage768-achkrou`).
- Slurm job 5252136, `cs-433/l40s/academic`, 1×L40S, elapsed 01:06:10.
- Recorder start/finish (UTC): 2026-12-09T22:01:43 / 2026-12-09T22:57:08.
- Archive `/scratch/achkrou/cs433-llm/archives/20261209-achkrou-mixture-smoltalk09-a01`; artifact-index SHA256 `176d42d6bc714102664669e6ec544603b9ae6ad9201d32a8ca6e062c27d04430`; storage policy scratch.
- W&B run id `6rv64pbu` (local telemetry under the run log; credentials not recorded).

## Hypothesis

Reducing the finite SmolTalk source exposure from 1.0 to 0.9 may improve performance while preserving the other five SFT sources.

## Changes from the selected control

- Control: `20261203-vagrawal-coverage768-01-sft-a01`.
- Only `smoltalk_full` 1 → 0.9.
- Recorded change note: SmolTalk epoch weight 1.0 -> 0.9.
- Recorded change note: All other source weights unchanged.
- Recorded change note: Keep original checkpoint, optimizer, learning rates, 768 steps and official evaluation.
- Recorded change note: Use candidate-specific native packing admission.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261201-vagrawal-webmathcode-01-data-a02`, `model-step=5176`, `load-optimizer=1`, `mixture=gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:0.9`, `num-iterations=768`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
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

- Recorded stages: `budget`, `budget-detail`, `flops`, `packing-proof`, `sft`, `evaluate`, `execution-audit`.
- Execution status `executed`.
- Native 768-step packing proof (occupied target positions): gsm8k_full 0.463%, mbpp_full 0.026%, tinygsm_full 30.406%, metamathqa_full 9.757%, magicoder_full 4.774%, smoltalk_full 54.574%.
- `packing-proof` stage generated this proof in-job (native replay; capacity, supervision, token accounting and physical-row coverage checks; share tolerance removed).
- Execution audit (`sft_coverage_study.check`) passed. Unique rows / presentations / max per row: gsm8k_full 6574/10265/2; mbpp_full 408/642/2; tinygsm_full 494263/494263/1; metamathqa_full 169673/169673/1; magicoder_full 27591/27591/1; smoltalk_full 301037/301037/1. Limits: GSM8K/MBPP ≤2, others ≤1.
- Archive integrity: `scripts.experiments verify` checked 141 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

| Subset | Correct | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 29/200 | 14.50% | 28 |
| GSM8K Easy | 48/147 | 32.65% | 49 |
| Python Math | 121/200 | 60.50% | 134 |
| MBPP Easy | 9/91 | 9.89% | 13 |

- **Official final score 29.3858%** (equal-weight mean of the four subset accuracies); families math 23.58%, code 35.20%.
- Change vs control `20261203-vagrawal-coverage768-01-sft-a01` (32.1548%): -2.7690pp.
- Selected checkpoint: preselected final SFT step 768, model SHA256 `e52240becd11d7e94e54dda939b1704669528e21d2e6db54d9ca52ba09782450`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed; 29.3858%, −2.77pp vs control, about 2.6 order-SDs below the control-mixture mean. Python Math 121 vs 134. Reducing chat share (57.18 → 54.57%) did not help.

## Limitations

Single training run evaluated once on the 638 official validation problems (binomial SE on the overall score ≈1.7pp). Any mixture change reshuffles the whole native training order (TaskMixture seed 42); three same-share control-mixture runs scored 32.15/32.17/30.64 (SD≈0.88pp), and order alone moved GSM8K by up to 13/147. Candidates in the 2026-12-10 search were chosen adaptively using earlier validation scores (selection bias).
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
