# 20261210-achkrou-mixture-tiny070-a02 — tiny070 (H1: TinyGSM share excessive)

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261210-achkrou-mixture-tiny070-a02`; owner `achkrou`; track SFT.
- Recipe [`configs/experiments/achkrou-mixture-tiny070-v2.json`](../../../configs/experiments/achkrou-mixture-tiny070-v2.json) (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `5df24b529888c0b6215ca691f8ae1eb0e2df0107` (branch: `sft/coverage768-achkrou`).
- Slurm job 5255207, `cs-433/l40s/academic`, 1×L40S, elapsed 00:58:43.
- Recorder start/finish (UTC): 2026-12-10T00:23:05 / 2026-12-10T01:11:04.
- Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-tiny070-a02`; artifact-index SHA256 `398503d4d19fc72333163d7816a2261ce38d3002a141a4e6fea5f5d991834dca`; storage policy scratch.
- W&B run id `jb12k3c0` (local telemetry under the run log; credentials not recorded).

## Hypothesis

H1: TinyGSM's 28.7% occupied share is excessive. Both completed arms that raised it (more-TinyGSM 35.7% -> 28.77%, SmolTalk0.9 30.4% -> 29.39%) scored below control. Lowering TinyGSM to 0.7 epochs (21.9% share) gives SmolTalk 62.6% and raises MetaMath/Magicoder/GSM8K/MBPP shares slightly.

## Changes from the selected control

- Control: `20261203-vagrawal-coverage768-01-sft-a01`.
- Only `tinygsm_full` 1 → 0.7.
- Recorded change note: SFT mixture only: gsm8k_full:2,mbpp_full:2,tinygsm_full:0.7,metamathqa_full:1,magicoder_full:1,smoltalk_full:1 (control gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1).
- Recorded change note: Realized occupied-position shares from the pinned Stage A proof: gsm8k_full 0.480%, magicoder_full 4.926%, mbpp_full 0.027%, metamathqa_full 10.057%, smoltalk_full 62.564%, tinygsm_full 21.946%.
- Recorded change note: Parent checkpoint, optimizer loading, architecture, LRs/schedule, batch, context, 768 steps and official evaluation unchanged.
- Recorded change note: Packing admission: hash-pinned Stage A proof checked against code/data/tokenizer identity, recipe flags and a fresh native prefix replay.
- Recorded change note: Prediction: Overall at or above control; arithmetic/GSM8K/MBPP flat or up; Python Math is the main risk (TinyGSM is Python arithmetic). Any |diff| < ~2pp is within single-run noise.
- Recorded change note: v2: identical to v1 except the pinned proof keeps its file name (tree_hash of a single file includes its name; v1 attempt a01 failed input staging before any stage).

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261201-vagrawal-webmathcode-01-data-a02`, `model-step=5176`, `load-optimizer=1`, `mixture=gsm8k_full:2,mbpp_full:2,tinygsm_full:0.7,metamathqa_full:1,magicoder_full:1,smoltalk_full:1`, `num-iterations=768`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
- Evaluation flags: `--model=sft:{run_id} --suite=data/val --families=math,code --max-problems=-1 --batch-size=256 --data-flops=0 --device-type=cuda`.
- Input `data/sft` sha256 `d9c362e6971b3e25…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `tokenizer` sha256 `a0ad5a347ebb1097…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/model_005176.pt` sha256 `ab6064868abedc1a…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/meta_005176.json` sha256 `8614801abec61ea3…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/optim_005176_rank0.pt` sha256 `6d6d4ba1c3297af5…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `audit/screen/tiny070.json` sha256 `9220d2d993c5a0df…` from `20261210-achkrou-mixture-screen-01-a02`.
- Cumulative compute (protocol audit): 2.4116e+18 FLOPs (80.39% of 3e18); C_data 0. Budget log: C_pretrain 2.100e18 (5176 steps), C_SFT 3.116e17 (768 steps).

## Validation

- Recorded stages: `budget`, `budget-detail`, `flops`, `packing-admission`, `sft`, `evaluate`, `execution-audit`.
- Execution status `executed`.
- Native 768-step packing proof (occupied target positions): gsm8k_full 0.480%, mbpp_full 0.027%, tinygsm_full 21.946%, metamathqa_full 10.057%, magicoder_full 4.926%, smoltalk_full 62.564%.
- `packing-admission` passed: pinned proof re-checked (status, mixture, horizon, loader config, limits, fixed SFT flags + official evaluation, code/data/tokenizer identity), and an 8-step native prefix replay reproduced the proof digest.
- Execution audit (`sft_coverage_study.check`) passed. Unique rows / presentations / max per row: gsm8k_full 6661/10647/2; mbpp_full 419/664/2; tinygsm_full 357589/357589/1; metamathqa_full 175294/175294/1; magicoder_full 28542/28542/1; smoltalk_full 346002/346002/1. Limits: GSM8K/MBPP ≤2, others ≤1.
- Archive integrity: `scripts.experiments verify` checked 140 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

| Subset | Correct | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 20/200 | 10.00% | 28 |
| GSM8K Easy | 49/147 | 33.33% | 49 |
| Python Math | 125/200 | 62.50% | 134 |
| MBPP Easy | 8/91 | 8.79% | 13 |

- **Official final score 28.6561%** (equal-weight mean of the four subset accuracies); families math 21.67%, code 35.65%.
- Change vs control `20261203-vagrawal-coverage768-01-sft-a01` (32.1548%): -3.4986pp.
- Selected checkpoint: preselected final SFT step 768, model SHA256 `b7b583f27d0316f058c488321f0be02428046963af82e5cff537664ab2227709`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed; 28.6561%, −3.50pp vs control (~3.4 order-SDs below the control-mixture mean). Arithmetic 20, Python Math 125, MBPP 8. H1 not supported.

## Limitations

Single training run evaluated once on the 638 official validation problems (binomial SE on the overall score ≈1.7pp). Any mixture change reshuffles the whole native training order (TaskMixture seed 42); three same-share control-mixture runs scored 32.15/32.17/30.64 (SD≈0.88pp), and order alone moved GSM8K by up to 13/147. Candidates in the 2026-12-10 search were chosen adaptively using earlier validation scores (selection bias).
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
