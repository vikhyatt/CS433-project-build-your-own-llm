# 20261210-achkrou-mixture-ordertiny-a01 — order-tiny0999 (control-mixture order replicate 2)

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261210-achkrou-mixture-ordertiny-a01`; owner `achkrou`; track SFT.
- Recipe [`configs/experiments/achkrou-mixture-order-tiny0999-v1.json`](../../../configs/experiments/achkrou-mixture-order-tiny0999-v1.json) (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `6ed477c1397ae1640f9b834fbb9768904e0e6e52` (branch: `sft/coverage768-achkrou`).
- Slurm job 5259871, `cs-433/l40s/academic`, 1×L40S, elapsed 00:58:12.
- Recorder start/finish (UTC): 2026-12-10T04:59:49 / 2026-12-10T05:47:18.
- Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-ordertiny-a01`; artifact-index SHA256 `64d059cd8bfd50e8727095d1a412f29a63860d8d9bdbc579f48069877c7e26cc`; storage policy scratch.
- W&B run id `jd8b8ciy` (local telemetry under the run log; credentials not recorded).

## Hypothesis

Noise calibration (predeclared after run 4): second order-only replicate of the control mixture. tinygsm weight 0.999 keeps realized shares within 0.02pp of control but reshuffles the whole native training order, estimating run-to-run spread of the official score at fixed mixture.

## Changes from the selected control

- Control: `20261203-vagrawal-coverage768-01-sft-a01`.
- Only `tinygsm_full` 1 → 0.999: shares within 0.02pp of control, different order.
- Recorded change note: SFT mixture only: gsm8k_full:2,mbpp_full:2,tinygsm_full:0.999,metamathqa_full:1,magicoder_full:1,smoltalk_full:1 (control gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1).
- Recorded change note: Realized occupied-position shares from the pinned Stage A proof: gsm8k_full 0.435%, magicoder_full 4.521%, mbpp_full 0.024%, metamathqa_full 9.193%, smoltalk_full 57.190%, tinygsm_full 28.637%.
- Recorded change note: Parent checkpoint, optimizer loading, architecture, LRs/schedule, batch, context, 768 steps and official evaluation unchanged.
- Recorded change note: Packing admission: hash-pinned Stage A proof checked against code/data/tokenizer identity, recipe flags and a fresh native prefix replay.
- Recorded change note: Prediction: Score within run-to-run noise of 32.15/32.17; its deviation from those two calibrates how large a mixture effect must be to be credible.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261201-vagrawal-webmathcode-01-data-a02`, `model-step=5176`, `load-optimizer=1`, `mixture=gsm8k_full:2,mbpp_full:2,tinygsm_full:0.999,metamathqa_full:1,magicoder_full:1,smoltalk_full:1`, `num-iterations=768`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
- Evaluation flags: `--model=sft:{run_id} --suite=data/val --families=math,code --max-problems=-1 --batch-size=256 --data-flops=0 --device-type=cuda`.
- Input `data/sft` sha256 `d9c362e6971b3e25…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `tokenizer` sha256 `a0ad5a347ebb1097…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/model_005176.pt` sha256 `ab6064868abedc1a…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/meta_005176.json` sha256 `8614801abec61ea3…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/optim_005176_rank0.pt` sha256 `6d6d4ba1c3297af5…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `audit/screen/order-tiny0999.json` sha256 `f93e8459c1fb2d39…` from `20261210-achkrou-mixture-screen-03-a01`.
- Cumulative compute (protocol audit): 2.4116e+18 FLOPs (80.39% of 3e18); C_data 0. Budget log: C_pretrain 2.100e18 (5176 steps), C_SFT 3.116e17 (768 steps).

## Validation

- Recorded stages: `budget`, `budget-detail`, `flops`, `packing-admission`, `sft`, `evaluate`, `execution-audit`.
- Execution status `executed`.
- Native 768-step packing proof (occupied target positions): gsm8k_full 0.435%, mbpp_full 0.024%, tinygsm_full 28.637%, metamathqa_full 9.193%, magicoder_full 4.521%, smoltalk_full 57.190%.
- `packing-admission` passed: pinned proof re-checked (status, mixture, horizon, loader config, limits, fixed SFT flags + official evaluation, code/data/tokenizer identity), and an 8-step native prefix replay reproduced the proof digest.
- Execution audit (`sft_coverage_study.check`) passed. Unique rows / presentations / max per row: gsm8k_full 6356/9653/2; mbpp_full 399/601/2; tinygsm_full 465706/465706/1; metamathqa_full 160086/160086/1; magicoder_full 26129/26129/1; smoltalk_full 315708/315708/1. Limits: GSM8K/MBPP ≤2, others ≤1.
- Archive integrity: `scripts.experiments verify` checked 140 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

| Subset | Correct | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 29/200 | 14.50% | 28 |
| GSM8K Easy | 36/147 | 24.49% | 49 |
| Python Math | 143/200 | 71.50% | 134 |
| MBPP Easy | 11/91 | 12.09% | 13 |

- **Official final score 30.6444%** (equal-weight mean of the four subset accuracies); families math 19.49%, code 41.79%.
- Change vs control `20261203-vagrawal-coverage768-01-sft-a01` (32.1548%): -1.5103pp.
- Selected checkpoint: preselected final SFT step 768, model SHA256 `27e2dcab0c840b5fd94d0ce7c4408e4a3fdd155e3c06fa9ff0ad5452463ee435`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed; 30.6444% (−1.51pp). GSM8K 36 vs 49 from order alone. With control and order-smol0999: mean 31.66, SD 0.88.

## Limitations

Single training run evaluated once on the 638 official validation problems (binomial SE on the overall score ≈1.7pp). Any mixture change reshuffles the whole native training order (TaskMixture seed 42); three same-share control-mixture runs scored 32.15/32.17/30.64 (SD≈0.88pp), and order alone moved GSM8K by up to 13/147. Candidates in the 2026-12-10 search were chosen adaptively using earlier validation scores (selection bias).
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
