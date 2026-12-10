# 20261210-achkrou-mixture-tiny070-a01 — tiny070, attempt 1 (failed at staging)

Status: **awaiting independent scientific review**. Execution: **failed**.

## Experiment identity

- ID `20261210-achkrou-mixture-tiny070-a01`; owner `achkrou`; track SFT.
- Recipe [`configs/experiments/achkrou-mixture-tiny070-v1.json`](../../../configs/experiments/achkrou-mixture-tiny070-v1.json) (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `38305e603b255ddd495494849078a045fedaaf13` (branch: `sft/coverage768-achkrou`).
- Slurm job 5255031, `cs-433/l40s/academic`, 1×L40S, elapsed 00:01:47.
- Recorder start/finish (UTC): 2026-12-10T00:20:05 / 2026-12-10T00:20:47.
- Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-tiny070-a01`; artifact-index SHA256 `f548d7bf7ba4b54b6479696b52f75aec5064d02f6b4e56f20b644ef5493883f7`; storage policy scratch.

## Hypothesis

H1: TinyGSM's 28.7% occupied share is excessive. Both completed arms that raised it (more-TinyGSM 35.7% -> 28.77%, SmolTalk0.9 30.4% -> 29.39%) scored below control. Lowering TinyGSM to 0.7 epochs (21.9% share) gives SmolTalk 62.6% and raises MetaMath/Magicoder/GSM8K/MBPP shares slightly.

## Changes from the selected control

- Control: `20261203-vagrawal-coverage768-01-sft-a01`.
- Mixture `...tinygsm_full:0.7...` (recipe v1).
- Recorded change note: SFT mixture only: gsm8k_full:2,mbpp_full:2,tinygsm_full:0.7,metamathqa_full:1,magicoder_full:1,smoltalk_full:1 (control gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1).
- Recorded change note: Realized occupied-position shares from the pinned Stage A proof: gsm8k_full 0.480%, magicoder_full 4.926%, mbpp_full 0.027%, metamathqa_full 10.057%, smoltalk_full 62.564%, tinygsm_full 21.946%.
- Recorded change note: Parent checkpoint, optimizer loading, architecture, LRs/schedule, batch, context, 768 steps and official evaluation unchanged.
- Recorded change note: Packing admission: hash-pinned Stage A proof checked against code/data/tokenizer identity, recipe flags and a fresh native prefix replay.
- Recorded change note: Prediction: Overall at or above control; arithmetic/GSM8K/MBPP flat or up; Python Math is the main risk (TinyGSM is Python arithmetic). Any |diff| < ~2pp is within single-run noise.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261201-vagrawal-webmathcode-01-data-a02`, `model-step=5176`, `load-optimizer=1`, `mixture=gsm8k_full:2,mbpp_full:2,tinygsm_full:0.7,metamathqa_full:1,magicoder_full:1,smoltalk_full:1`, `num-iterations=768`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
- Evaluation flags: `--model=sft:{run_id} --suite=data/val --families=math,code --max-problems=-1 --batch-size=256 --data-flops=0 --device-type=cuda`.
- Input `data/sft` sha256 `d9c362e6971b3e25…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `tokenizer` sha256 `a0ad5a347ebb1097…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/model_005176.pt` sha256 `ab6064868abedc1a…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/meta_005176.json` sha256 `8614801abec61ea3…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/optim_005176_rank0.pt` sha256 `6d6d4ba1c3297af5…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `audit/mixture_proof.json` sha256 `9220d2d993c5a0df…` from `20261210-achkrou-mixture-screen-01-a02`.

## Validation

- Recorded stages: `budget`, `budget-detail`, `flops`, `packing-admission`, `sft`, `evaluate`, `execution-audit`.
- Execution status `failed`; error: `ValueError: Copied input hash mismatch: /scratch/achkrou/cs433-llm/attempts/20261210-achkrou-mixture-tiny070-a01/base/audit/mixture_proof.json`.
- Archive integrity: `scripts.experiments verify` checked 36 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

- No official evaluation was run: **no score exists for this attempt**.

## Interpretation and conclusion

Failed at input staging before any stage: `ValueError: Copied input hash mismatch` for `base/audit/mixture_proof.json`. Root cause: single-file `tree_hash` includes the file name and recipe v1 renamed the proof. Recipe bug, no training. Retried with recipe v2 as `-a02`.

## Limitations

No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
