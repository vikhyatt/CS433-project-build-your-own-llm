# 20261210-achkrou-mixture-t080s090-a01 — tiny080-smol090 (H5: chat share near ~57% is the sensitive axis)

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261210-achkrou-mixture-t080s090-a01`; owner `achkrou`; track SFT.
- Recipe [`configs/experiments/achkrou-mixture-tiny080-smol090-v1.json`](../../../configs/experiments/achkrou-mixture-tiny080-smol090-v1.json) (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `9f4c395b599be17bd120f3d282c5bdbd1cf878ae` (branch: `sft/coverage768-achkrou`).
- Slurm job 5259962, `cs-433/l40s/academic`, 1×L40S, elapsed 00:58:45.
- Recorder start/finish (UTC): 2026-12-10T06:02:38 / 2026-12-10T06:50:31.
- Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-t080s090-a01`; artifact-index SHA256 `2e530df59f3de8c44af4ace046c43d959960009d32529c8056bee69f49ab8db0`; storage policy scratch.
- W&B run id `24t0cshz` (local telemetry under the run log; credentials not recorded).

## Hypothesis

H5: chat share near the control level (~57-58%) is the sensitive axis; arms that moved SmolTalk share away from it (50.2, 53.1, 54.6, 60.0, 62.6%) all scored 27.3-31.2%, while the one constant-chat arm (tiny070-smol080) matched the control-mixture replicate mean. At chat 58.13%, a milder TinyGSM->MetaMath/Magicoder/GSM8K/MBPP reallocation (TinyGSM 25.87, MetaMath 10.39, Magicoder 5.09) is predicted neutral-to-positive.

## Changes from the selected control

- Control: `20261203-vagrawal-coverage768-01-sft-a01`.
- `tinygsm_full` 1 → 0.8 and `smoltalk_full` 1 → 0.9 (SmolTalk 58.13%).
- Recorded change note: SFT mixture only: gsm8k_full:2,mbpp_full:2,tinygsm_full:0.8,metamathqa_full:1,magicoder_full:1,smoltalk_full:0.9 (control gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1).
- Recorded change note: Realized occupied-position shares from the pinned Stage A proof: gsm8k_full 0.495%, magicoder_full 5.090%, mbpp_full 0.028%, metamathqa_full 10.390%, smoltalk_full 58.126%, tinygsm_full 25.871%.
- Recorded change note: Parent checkpoint, optimizer loading, architecture, LRs/schedule, batch, context, 768 steps and official evaluation unchanged.
- Recorded change note: Packing admission: hash-pinned Stage A proof checked against code/data/tokenizer identity, recipe flags and a fresh native prefix replay.
- Recorded change note: Prediction: Score within the control-mixture replicate range (30.64-32.17) or above; below 29.8 (one replicate SD under the lowest replicate) contradicts H5.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261201-vagrawal-webmathcode-01-data-a02`, `model-step=5176`, `load-optimizer=1`, `mixture=gsm8k_full:2,mbpp_full:2,tinygsm_full:0.8,metamathqa_full:1,magicoder_full:1,smoltalk_full:0.9`, `num-iterations=768`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
- Evaluation flags: `--model=sft:{run_id} --suite=data/val --families=math,code --max-problems=-1 --batch-size=256 --data-flops=0 --device-type=cuda`.
- Input `data/sft` sha256 `d9c362e6971b3e25…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `tokenizer` sha256 `a0ad5a347ebb1097…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/model_005176.pt` sha256 `ab6064868abedc1a…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/meta_005176.json` sha256 `8614801abec61ea3…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/optim_005176_rank0.pt` sha256 `6d6d4ba1c3297af5…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `audit/screen/tiny080-smol090.json` sha256 `f1d2df1499a40ac4…` from `20261210-achkrou-mixture-screen-03-a01`.
- Cumulative compute (protocol audit): 2.4116e+18 FLOPs (80.39% of 3e18); C_data 0. Budget log: C_pretrain 2.100e18 (5176 steps), C_SFT 3.116e17 (768 steps).

## Validation

- Recorded stages: `budget`, `budget-detail`, `flops`, `packing-admission`, `sft`, `evaluate`, `execution-audit`.
- Execution status `executed`.
- Native 768-step packing proof (occupied target positions): gsm8k_full 0.495%, mbpp_full 0.028%, tinygsm_full 25.871%, metamathqa_full 10.390%, magicoder_full 5.090%, smoltalk_full 58.126%.
- `packing-admission` passed: pinned proof re-checked (status, mixture, horizon, loader config, limits, fixed SFT flags + official evaluation, code/data/tokenizer identity), and an 8-step native prefix replay reproduced the proof digest.
- Execution audit (`sft_coverage_study.check`) passed. Unique rows / presentations / max per row: gsm8k_full 6745/10995/2; mbpp_full 422/686/2; tinygsm_full 421091/421091/1; metamathqa_full 180818/180818/1; magicoder_full 29443/29443/1; smoltalk_full 321196/321196/1. Limits: GSM8K/MBPP ≤2, others ≤1.
- Archive integrity: `scripts.experiments verify` checked 140 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

| Subset | Correct | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 30/200 | 15.00% | 28 |
| GSM8K Easy | 43/147 | 29.25% | 49 |
| Python Math | 125/200 | 62.50% | 134 |
| MBPP Easy | 14/91 | 15.38% | 13 |

- **Official final score 30.5341%** (equal-weight mean of the four subset accuracies); families math 22.13%, code 38.94%.
- Change vs control `20261203-vagrawal-coverage768-01-sft-a01` (32.1548%): -1.6207pp.
- Selected checkpoint: preselected final SFT step 768, model SHA256 `9625f708a0be14f9803f399830ff4458ec027b41297ee608ccb48f16afc04a1f`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed; 30.5341% (−1.62pp), above the predeclared 29.8 falsification bound, 0.11pp below the lowest control replicate. H5 not contradicted; no improvement. MBPP 14, Python Math 125.

## Limitations

Single training run evaluated once on the 638 official validation problems (binomial SE on the overall score ≈1.7pp). Any mixture change reshuffles the whole native training order (TaskMixture seed 42); three same-share control-mixture runs scored 32.15/32.17/30.64 (SD≈0.88pp), and order alone moved GSM8K by up to 13/147. Candidates in the 2026-12-10 search were chosen adaptively using earlier validation scores (selection bias).
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
