# 20261209-achkrou-six-source-8331-768-a01 — Six-source mixture inspired by 8:3:3:1 (failed packing gate)

Status: **awaiting independent scientific review**. Execution: **failed**.

## Experiment identity

- ID `20261209-achkrou-six-source-8331-768-a01`; owner `achkrou`; track SFT.
- Recipe `backup/achkrou-before-warmdown-reset:configs/experiments/achkrou-six-source-8331-768-v1.json` (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `509ef3a2007da456d00e44a07d4f0d95709216b3` (branch: `backup/achkrou-before-warmdown-reset`).
- Slurm job 5250863, `cs-433/l40s/academic`, 1×L40S, elapsed 00:09:15.
- Recorder start/finish (UTC): 2026-12-09T19:42:24 / 2026-12-09T19:50:40.
- Archive `/scratch/achkrou/cs433-llm/archives/20261209-achkrou-six-source-8331-768-a01`; artifact-index SHA256 `d783267999826503aed935ecf444a82428bced61934a06da49f766bb69b8e418`; storage policy scratch.

## Hypothesis

An adjusted six-source SFT mixture inspired by the earlier 8:3:3:1 experiments may improve the official validation score while preserving MetaMathQA and Magicoder coverage.

## Changes from the selected control

- Control: `20261203-vagrawal-coverage768-01-sft-a01`.
- Mixture → `gsm8k_full:2,mbpp_full:0.75,tinygsm_full:0.75,metamathqa_full:1,magicoder_full:1,smoltalk_full:0.25`.
- Recorded change note: Adjust GSM8K, MBPP, TinyGSM and SmolTalk epoch weights.
- Recorded change note: Keep MetaMathQA and Magicoder at one epoch each.
- Recorded change note: Keep parent checkpoint, optimizer, 768 steps, learning rates, batch sizes and evaluation unchanged.
- Recorded change note: Require fresh packing and coverage admission.
- Recorded change note: Add candidate-specific native CPU packing admission and final execution audit; record observed source shares.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261201-vagrawal-webmathcode-01-data-a02`, `model-step=5176`, `load-optimizer=1`, `mixture=gsm8k_full:2,mbpp_full:0.75,tinygsm_full:0.75,metamathqa_full:1,magicoder_full:1,smoltalk_full:0.25`, `num-iterations=768`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
- Evaluation flags: `--model=sft:{run_id} --suite=data/val --families=math,code --max-problems=-1 --batch-size=256 --data-flops=0 --device-type=cuda`.
- Input `data/sft` sha256 `d9c362e6971b3e25…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `tokenizer` sha256 `a0ad5a347ebb1097…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `audit/catalog_capacity.json` sha256 `9d9396ff1c5f0b36…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `audit/coverage_allocation.json` sha256 `0ce73846ee01817d…` from `20261203-vagrawal-coverage-01-prep-a01`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/model_005176.pt` sha256 `ab6064868abedc1a…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/meta_005176.json` sha256 `8614801abec61ea3…` from `20261201-vagrawal-webmathcode-01-data-a02`.
- Input `base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/optim_005176_rank0.pt` sha256 `6d6d4ba1c3297af5…` from `20261201-vagrawal-webmathcode-01-data-a02`.

## Validation

- Recorded stages: `budget`, `budget-detail`, `flops`, `packing-proof`, `sft`, `evaluate`, `execution-audit`.
- Execution status `failed`; error: `RuntimeError: Stage packing-proof failed with exit code 1`.
- Archive integrity: `scripts.experiments verify` checked 41 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

- No official evaluation was run: **no score exists for this attempt**.

## Interpretation and conclusion

Failed (correctly) in the `packing-proof` stage before any policy update: `ValueError: Coverage policy violation: metamathqa_full row 22316 exceeds 1 presentations`. Root cause: these weights cut the finite pool to roughly 280M positions against ~394M needed for 768×512×1024, so the native generator wrapped before declaring exhaustion. Genuine capacity failure; no training, no score. The failure was reproduced by the 2026-12-10 screening self-test.

## Limitations

No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
