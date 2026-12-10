# 20261210-achkrou-mixture-t070s080-a01 — tiny070-smol080 (H3: constant chat, TinyGSM → curated sources)

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261210-achkrou-mixture-t070s080-a01`; owner `achkrou`; track SFT.
- Recipe [`configs/experiments/achkrou-mixture-tiny070-smol080-v1.json`](../../../configs/experiments/achkrou-mixture-tiny070-smol080-v1.json) (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `c0c87621310e1bf59ecbd893a8e01ecb2fd66f86` (branch: `sft/coverage768-achkrou`).
- Slurm job 5259463, `cs-433/l40s/academic`, 1×L40S, elapsed 00:58:22.
- Recorder start/finish (UTC): 2026-12-10T02:25:20 / 2026-12-10T03:12:53.
- Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-t070s080-a01`; artifact-index SHA256 `035f8a6b65974ab61c2a6b1e9507f8b175fee9c6d6714aa50206d9a7e78351d8`; storage policy scratch.
- W&B run id `y1sy270a` (local telemetry under the run log; credentials not recorded).

## Hypothesis

H3: at constant chat share (SmolTalk 57.19% vs 57.18%), reallocate 3.6pp of TinyGSM share to MetaMath (+2.3), Magicoder (+1.1), GSM8K and MBPP. Earlier arms confounded TinyGSM share with SmolTalk share; this isolates the TinyGSM-vs-curated-math/code trade.

## Changes from the selected control

- Control: `20261203-vagrawal-coverage768-01-sft-a01`.
- `tinygsm_full` 1 → 0.7 and `smoltalk_full` 1 → 0.8 (SmolTalk share held at 57.19%).
- Recorded change note: SFT mixture only: gsm8k_full:2,mbpp_full:2,tinygsm_full:0.7,metamathqa_full:1,magicoder_full:1,smoltalk_full:0.8 (control gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1).
- Recorded change note: Realized occupied-position shares from the pinned Stage A proof: gsm8k_full 0.548%, magicoder_full 5.634%, mbpp_full 0.032%, metamathqa_full 11.509%, smoltalk_full 57.187%, tinygsm_full 25.090%.
- Recorded change note: Parent checkpoint, optimizer loading, architecture, LRs/schedule, batch, context, 768 steps and official evaluation unchanged.
- Recorded change note: Packing admission: hash-pinned Stage A proof checked against code/data/tokenizer identity, recipe flags and a fresh native prefix replay.
- Recorded change note: Prediction: If TinyGSM tokens drive arithmetic/PythonMath, those fall (as in tiny070); if the chat share drove tiny070's drop, the score stays near control and MBPP/GSM8K may rise. Order noise alone moves subsets by up to 7pp.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261201-vagrawal-webmathcode-01-data-a02`, `model-step=5176`, `load-optimizer=1`, `mixture=gsm8k_full:2,mbpp_full:2,tinygsm_full:0.7,metamathqa_full:1,magicoder_full:1,smoltalk_full:0.8`, `num-iterations=768`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
- Evaluation flags: `--model=sft:{run_id} --suite=data/val --families=math,code --max-problems=-1 --batch-size=256 --data-flops=0 --device-type=cuda`.
- Input `data/sft` sha256 `d9c362e6971b3e25…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `tokenizer` sha256 `a0ad5a347ebb1097…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/model_005176.pt` sha256 `ab6064868abedc1a…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/meta_005176.json` sha256 `8614801abec61ea3…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/optim_005176_rank0.pt` sha256 `6d6d4ba1c3297af5…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `audit/screen/tiny070-smol080.json` sha256 `c44735da4590b554…` from `20261210-achkrou-mixture-screen-01-a02`.
- Cumulative compute (protocol audit): 2.4116e+18 FLOPs (80.39% of 3e18); C_data 0. Budget log: C_pretrain 2.100e18 (5176 steps), C_SFT 3.116e17 (768 steps).

## Validation

- Recorded stages: `budget`, `budget-detail`, `flops`, `packing-admission`, `sft`, `evaluate`, `execution-audit`.
- Execution status `executed`.
- Native 768-step packing proof (occupied target positions): gsm8k_full 0.548%, mbpp_full 0.032%, tinygsm_full 25.090%, metamathqa_full 11.509%, magicoder_full 5.634%, smoltalk_full 57.187%.
- `packing-admission` passed: pinned proof re-checked (status, mixture, horizon, loader config, limits, fixed SFT flags + official evaluation, code/data/tokenizer identity), and an 8-step native prefix replay reproduced the proof digest.
- Execution audit (`sft_coverage_study.check`) passed. Unique rows / presentations / max per row: gsm8k_full 6955/12189/2; mbpp_full 438/777/2; tinygsm_full 408438/408438/1; metamathqa_full 200394/200394/1; magicoder_full 32621/32621/1; smoltalk_full 315903/315903/1. Limits: GSM8K/MBPP ≤2, others ≤1.
- Archive integrity: `scripts.experiments verify` checked 140 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

| Subset | Correct | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 37/200 | 18.50% | 28 |
| GSM8K Easy | 48/147 | 32.65% | 49 |
| Python Math | 139/200 | 69.50% | 134 |
| MBPP Easy | 5/91 | 5.49% | 13 |

- **Official final score 31.5369%** (equal-weight mean of the four subset accuracies); families math 25.58%, code 37.50%.
- Change vs control `20261203-vagrawal-coverage768-01-sft-a01` (32.1548%): -0.6179pp.
- Selected checkpoint: preselected final SFT step 768, model SHA256 `124b0397540f5f8c05f57478dc51e5d561c40b1d0a70af9db3bd4d988f077a78`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed; 31.5369% (−0.62pp), at the control-mixture replicate mean. Arithmetic 37 (highest), MBPP 5 (lowest). H3 not supported; no detectable effect.

## Limitations

Single training run evaluated once on the 638 official validation problems (binomial SE on the overall score ≈1.7pp). Any mixture change reshuffles the whole native training order (TaskMixture seed 42); three same-share control-mixture runs scored 32.15/32.17/30.64 (SD≈0.88pp), and order alone moved GSM8K by up to 13/147. Candidates in the 2026-12-10 search were chosen adaptively using earlier validation scores (selection bias).
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
