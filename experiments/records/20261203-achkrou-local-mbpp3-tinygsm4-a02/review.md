# 20261203-achkrou-local-mbpp3-tinygsm4-a02 — Mixture 8:3:4:1 (executed on scratch)

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261203-achkrou-local-mbpp3-tinygsm4-a02`; owner `achkrou`; track SFT.
- Recipe `sft/local-experiments:configs/experiments/achkrou-local-mbpp3-tinygsm4-v1.json` (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `ca6fd9506c72605f3ae00321b86395a7dd0ff83a` (branch: `sft/local-experiments`).
- Slurm job 5190514, `cs-433/l40s/academic`, 1×L40S, elapsed 00:10:10.
- Recorder start/finish (UTC): 2026-12-03T22:23:52 / 2026-12-03T22:33:58.
- Archive `/scratch/achkrou/cs433-llm/archives/20261203-achkrou-local-mbpp3-tinygsm4-a02`; artifact-index SHA256 `7e408827b3519698caad00ae343fd8afc8dd30dfa5d51b5eff577a6dd1cb4906`; storage policy home (legacy).
- W&B run id `lrogsmyd` (local telemetry under the run log; credentials not recorded).

## Hypothesis

Increasing TinyGSM sampling weight from 3 to 4 improves the official evaluation score relative to the best observed 8:3:3:1 configuration.

## Changes from the selected control

- Control: `20261203-achkrou-local-mbpp3-tinygsm3-a01`.
- Mixture → `gsm8k:8,mbpp:3,tinygsm:4,smoltalk:1`; 85 steps.
- Recorded change note: Change SFT mixture from gsm8k:8,mbpp:3,tinygsm:3,smoltalk:1 to gsm8k:8,mbpp:3,tinygsm:4,smoltalk:1.
- Recorded change note: Keep 85 SFT steps, pretrained checkpoint, optimizer loading, learning rates, architecture, and evaluation unchanged.
- Recorded change note: Save only the final checkpoint to reduce disk usage.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261130-vagrawal-baseline-04-baseline-a01`, `model-step=2520`, `load-optimizer=1`, `mixture=gsm8k:8,mbpp:3,tinygsm:4,smoltalk:1`, `num-iterations=85`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=85`.
- Evaluation flags: `--model=sft:{run_id} --suite=data/val --families=math,code --max-problems=-1 --batch-size=256 --data-flops=0 --device-type=cuda`.
- Input `base_checkpoints/20261130-vagrawal-baseline-04-baseline-a01/model_002520.pt` sha256 `11d803f304105be3…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Input `base_checkpoints/20261130-vagrawal-baseline-04-baseline-a01/optim_002520_rank0.pt` sha256 `1df1e4f2f933cc1c…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Input `base_checkpoints/20261130-vagrawal-baseline-04-baseline-a01/meta_002520.json` sha256 `fc0fceea055e9434…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Input `tokenizer` sha256 `a0ad5a347ebb1097…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Input `data/sft/gsm8k` sha256 `4d076e19012b64c6…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Input `data/sft/mbpp` sha256 `4f41c444a429bf40…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Input `data/sft/tinygsm` sha256 `7e03f50f9b7187d8…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Input `data/sft/smoltalk` sha256 `2207d47bda805586…` from `20261130-vagrawal-baseline-04-baseline-a01`.
- Budget stage declared C_pretrain 1.022e18 (2520 steps) + C_SFT 3.449e16 (85 steps) = 1.057e18 (35.23% B); C_data 0.

## Validation

- Recorded stages: `budget`, `budget-detail`, `flops`, `sft`, `evaluate`.
- Execution status `executed`.
- Archive integrity: `scripts.experiments verify` checked 33 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

| Subset | Correct | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 3/200 | 1.50% | 6 |
| GSM8K Easy | 7/147 | 4.76% | 2 |
| Python Math | 52/200 | 26.00% | 39 |
| MBPP Easy | 1/91 | 1.10% | 0 |

- **Official final score 8.3402%** (equal-weight mean of the four subset accuracies); families math 3.13%, code 13.55%.
- Change vs control `20261130-vagrawal-baseline-04-baseline-a01` (5.9651%): +2.3751pp.
- Change vs own reproduction `20261202-achkrou-sft-control-a02` (6.8503%): +1.4899pp.
- Evaluated checkpoint: latest saved SFT step 85 (loaded by `scripts.evaluate --model=sft:<id>`), model SHA256 `7d9eac06ce2e0095da071e4a68a4d9a1145fbf46a0e9b985095c8b5f58403e4f`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed (job 5190514, scratch archive); 8.3402%, −2.34pp vs 8:3:3:1. **Attempt-ID reuse:** an earlier job 5190458 used the same ID with output under home `archives/` and failed in 2 s at `git archive` (exit 128); that failed evidence (5 files) is preserved at `/home/achkrou/cs433-llm/archives/20261203-achkrou-local-mbpp3-tinygsm4-a02`. The project rule is never to reuse an attempt ID; this record is the scratch execution.

## Limitations

Era-A lineage: 85-step SFT of the 2520-step baseline-04 pretraining model (35.23% B), four legacy sources (gsm8k/mbpp/tinygsm/smoltalk). Not comparable with the 768-step coverage-first control. Single run; the identical-configuration pair baseline-04 (5.965%) / control-a02 (6.850%) shows ~0.9pp run-to-run spread from GPU nondeterminism alone, and the 8:4:2:1 pair math-a01/local-repeat-a01 differs by 0.39pp. All selection used the 638 official validation problems.
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
