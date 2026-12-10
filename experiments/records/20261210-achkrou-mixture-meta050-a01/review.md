# 20261210-achkrou-mixture-meta050-a01 — meta050 (H4: MetaMath share harmful)

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261210-achkrou-mixture-meta050-a01`; owner `achkrou`; track SFT.
- Recipe [`configs/experiments/achkrou-mixture-meta050-v1.json`](../../../configs/experiments/achkrou-mixture-meta050-v1.json) (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `af4eb22f22f99160acd6aeb157cc558a9e66e3b0` (branch: `sft/coverage768-achkrou`).
- Slurm job 5259713, `cs-433/l40s/academic`, 1×L40S, elapsed 00:58:53.
- Recorder start/finish (UTC): 2026-12-10T03:44:29 / 2026-12-10T04:32:34.
- Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-meta050-a01`; artifact-index SHA256 `8af3932ec291995db6f7430fef5913d5bed177a7b005183a4433bb8470600afb`; storage policy scratch.
- W&B run id `alj878ux` (local telemetry under the run log; credentials not recorded).

## Hypothesis

H4: MetaMath share is mildly harmful at the control level (all three arms that raised it scored below control). Halving the MetaMath weight lowers its realized share 9.19->4.82% while every other source scales up proportionally (~+4.9% relative), so relative balance among the remaining sources is preserved.

## Changes from the selected control

- Control: `20261203-vagrawal-coverage768-01-sft-a01`.
- Only `metamathqa_full` 1 → 0.5.
- Recorded change note: SFT mixture only: gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:0.5,magicoder_full:1,smoltalk_full:1 (control gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1).
- Recorded change note: Realized occupied-position shares from the pinned Stage A proof: gsm8k_full 0.456%, magicoder_full 4.709%, mbpp_full 0.026%, metamathqa_full 4.823%, smoltalk_full 59.967%, tinygsm_full 30.019%.
- Recorded change note: Parent checkpoint, optimizer loading, architecture, LRs/schedule, batch, context, 768 steps and official evaluation unchanged.
- Recorded change note: Packing admission: hash-pinned Stage A proof checked against code/data/tokenizer identity, recipe flags and a fresh native prefix replay.
- Recorded change note: Prediction: Score at or above control (32.15%), with GSM8K and Arithmetic not falling by more than evaluation noise; a drop >2pp falsifies H4.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261201-vagrawal-webmathcode-01-data-a02`, `model-step=5176`, `load-optimizer=1`, `mixture=gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:0.5,magicoder_full:1,smoltalk_full:1`, `num-iterations=768`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
- Evaluation flags: `--model=sft:{run_id} --suite=data/val --families=math,code --max-problems=-1 --batch-size=256 --data-flops=0 --device-type=cuda`.
- Input `data/sft` sha256 `d9c362e6971b3e25…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `tokenizer` sha256 `a0ad5a347ebb1097…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/model_005176.pt` sha256 `ab6064868abedc1a…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/meta_005176.json` sha256 `8614801abec61ea3…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/optim_005176_rank0.pt` sha256 `6d6d4ba1c3297af5…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `audit/screen/meta050.json` sha256 `50a5b17ebbeed087…` from `20261210-achkrou-mixture-screen-02-a01`.
- Cumulative compute (protocol audit): 2.4116e+18 FLOPs (80.39% of 3e18); C_data 0. Budget log: C_pretrain 2.100e18 (5176 steps), C_SFT 3.116e17 (768 steps).

## Validation

- Recorded stages: `budget`, `budget-detail`, `flops`, `packing-admission`, `sft`, `evaluate`, `execution-audit`.
- Execution status `executed`.
- Native 768-step packing proof (occupied target positions): gsm8k_full 0.456%, mbpp_full 0.026%, tinygsm_full 30.019%, metamathqa_full 4.823%, magicoder_full 4.709%, smoltalk_full 59.967%.
- `packing-admission` passed: pinned proof re-checked (status, mixture, horizon, loader config, limits, fixed SFT flags + official evaluation, code/data/tokenizer identity), and an 8-step native prefix replay reproduced the proof digest.
- Execution audit (`sft_coverage_study.check`) passed. Unique rows / presentations / max per row: gsm8k_full 6546/10148/2; mbpp_full 409/644/2; tinygsm_full 487956/487956/1; metamathqa_full 83908/83908/1; magicoder_full 27229/27229/1; smoltalk_full 330494/330494/1. Limits: GSM8K/MBPP ≤2, others ≤1.
- Archive integrity: `scripts.experiments verify` checked 140 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

| Subset | Correct | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 15/200 | 7.50% | 28 |
| GSM8K Easy | 32/147 | 21.77% | 49 |
| Python Math | 131/200 | 65.50% | 134 |
| MBPP Easy | 13/91 | 14.29% | 13 |

- **Official final score 27.2636%** (equal-weight mean of the four subset accuracies); families math 14.63%, code 39.89%.
- Change vs control `20261203-vagrawal-coverage768-01-sft-a01` (32.1548%): -4.8912pp.
- Selected checkpoint: preselected final SFT step 768, model SHA256 `1ce2c5532a017d742a0f84ee54f9028abfd3b41d832d22ebd4c7bfd895b5d3ac`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed; 27.2636% (−4.89pp; ~5 order-SDs below the control-mixture mean), the lowest 768-step score. GSM8K 32/147, Arithmetic 15/200. H4 falsified by the predeclared >2pp rule: MetaMath supports GSM8K/Arithmetic.

## Limitations

Single training run evaluated once on the 638 official validation problems (binomial SE on the overall score ≈1.7pp). Any mixture change reshuffles the whole native training order (TaskMixture seed 42); three same-share control-mixture runs scored 32.15/32.17/30.64 (SD≈0.88pp), and order alone moved GSM8K by up to 13/147. Candidates in the 2026-12-10 search were chosen adaptively using earlier validation scores (selection bias).
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
