# 20261210-achkrou-mixture-order0999-a01 — order-smol0999 (control-mixture order replicate 1)

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261210-achkrou-mixture-order0999-a01`; owner `achkrou`; track SFT.
- Recipe [`configs/experiments/achkrou-mixture-order-smol0999-v1.json`](../../../configs/experiments/achkrou-mixture-order-smol0999-v1.json) (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `82cadbfaedd0991e8d3877968ad2cd758e98245e` (branch: `sft/coverage768-achkrou`).
- Slurm job 5259102, `cs-433/l40s/academic`, 1×L40S, elapsed 00:58:23.
- Recorder start/finish (UTC): 2026-12-10T01:24:15 / 2026-12-10T02:11:51.
- Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-order0999-a01`; artifact-index SHA256 `245818ba85fccfd7d459c2d5e298624007d1835487885de81b3844c7e8365f3c`; storage policy scratch.
- W&B run id `xb1mxazw` (local telemetry under the run log; credentials not recorded).

## Hypothesis

Noise calibration (predeclared second run): smoltalk_full 0.999 keeps every source share within 0.03pp of control (TinyGSM 28.674, SmolTalk 57.151) but changes the native seed-42 shuffle of the whole concatenated pool, so it measures how much of the observed ~3pp spread between mixture arms is training-order variance rather than mixture effect.

## Changes from the selected control

- Control: `20261203-vagrawal-coverage768-01-sft-a01`.
- Only `smoltalk_full` 1 → 0.999: realized shares within 0.03pp of control, different native training order.
- Recorded change note: SFT mixture only: gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:0.999 (control gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1).
- Recorded change note: Realized occupied-position shares from the pinned Stage A proof: gsm8k_full 0.435%, magicoder_full 4.518%, mbpp_full 0.024%, metamathqa_full 9.199%, smoltalk_full 57.151%, tinygsm_full 28.674%.
- Recorded change note: Parent checkpoint, optimizer loading, architecture, LRs/schedule, batch, context, 768 steps and official evaluation unchanged.
- Recorded change note: Packing admission: hash-pinned Stage A proof checked against code/data/tokenizer identity, recipe flags and a fresh native prefix replay.
- Recorded change note: Prediction: Score within about +-2pp of 32.15 if mixture effects are real and order noise small; a large drop would indicate the control is a favourable draw.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261201-vagrawal-webmathcode-01-data-a02`, `model-step=5176`, `load-optimizer=1`, `mixture=gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:0.999`, `num-iterations=768`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
- Evaluation flags: `--model=sft:{run_id} --suite=data/val --families=math,code --max-problems=-1 --batch-size=256 --data-flops=0 --device-type=cuda`.
- Input `data/sft` sha256 `d9c362e6971b3e25…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `tokenizer` sha256 `a0ad5a347ebb1097…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/model_005176.pt` sha256 `ab6064868abedc1a…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/meta_005176.json` sha256 `8614801abec61ea3…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/optim_005176_rank0.pt` sha256 `6d6d4ba1c3297af5…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `audit/screen/order-smol0999.json` sha256 `c94f4f3b70fff8f2…` from `20261210-achkrou-mixture-screen-01-a02`.
- Cumulative compute (protocol audit): 2.4116e+18 FLOPs (80.39% of 3e18); C_data 0. Budget log: C_pretrain 2.100e18 (5176 steps), C_SFT 3.116e17 (768 steps).

## Validation

- Recorded stages: `budget`, `budget-detail`, `flops`, `packing-admission`, `sft`, `evaluate`, `execution-audit`.
- Execution status `executed`.
- Native 768-step packing proof (occupied target positions): gsm8k_full 0.435%, mbpp_full 0.024%, tinygsm_full 28.674%, metamathqa_full 9.199%, magicoder_full 4.518%, smoltalk_full 57.151%.
- `packing-admission` passed: pinned proof re-checked (status, mixture, horizon, loader config, limits, fixed SFT flags + official evaluation, code/data/tokenizer identity), and an 8-step native prefix replay reproduced the proof digest.
- Execution audit (`sft_coverage_study.check`) passed. Unique rows / presentations / max per row: gsm8k_full 6355/9652/2; mbpp_full 399/601/2; tinygsm_full 466224/466224/1; metamathqa_full 160046/160046/1; magicoder_full 26141/26141/1; smoltalk_full 315373/315373/1. Limits: GSM8K/MBPP ≤2, others ≤1.
- Archive integrity: `scripts.experiments verify` checked 140 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

| Subset | Correct | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 27/200 | 13.50% | 28 |
| GSM8K Easy | 46/147 | 31.29% | 49 |
| Python Math | 148/200 | 74.00% | 134 |
| MBPP Easy | 9/91 | 9.89% | 13 |

- **Official final score 32.1707%** (equal-weight mean of the four subset accuracies); families math 22.40%, code 41.95%.
- Change vs control `20261203-vagrawal-coverage768-01-sft-a01` (32.1548%): +0.0159pp.
- Selected checkpoint: preselected final SFT step 768, model SHA256 `13d9e997ec1f1d4bdb447bf6f71cffe778108bc01242319741a862677346627f`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed; 32.1707% (+0.02pp). Python Math +14 and MBPP −4 vs control from order alone. Same mixture as the control: not a mixture improvement and not promoted.

## Limitations

Single training run evaluated once on the 638 official validation problems (binomial SE on the overall score ≈1.7pp). Any mixture change reshuffles the whole native training order (TaskMixture seed 42); three same-share control-mixture runs scored 32.15/32.17/30.64 (SD≈0.88pp), and order alone moved GSM8K by up to 13/147. Candidates in the 2026-12-10 search were chosen adaptively using earlier validation scores (selection bias).
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
