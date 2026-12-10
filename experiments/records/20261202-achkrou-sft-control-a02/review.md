# 20261202-achkrou-sft-control-a02 — Baseline SFT reproduction (era-A control)

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261202-achkrou-sft-control-a02`; owner `achkrou`; track SFT.
- Recipe `sft/local-experiments:configs/experiments/achkrou-sft-control-v1.json` (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `d58d4efadc6b97aee872a304c2cfbec3879e4cd5` (branch: `sft/balanced-mixture-v1`, `sft/code-mixture-v1`, `sft/kuma-baseline`, `sft/local-experiments`, `sft/math-heavy-v1`, `sft/math-mixture-v1`).
- Slurm job 5168413, `cs-433/l40s/academic`, 1×L40S, elapsed 00:09:12.
- Recorder start/finish (UTC): 2026-12-01T23:20:09 / 2026-12-01T23:29:14.
- Archive `/home/achkrou/cs433-llm/archives/20261202-achkrou-sft-control-a02`; artifact-index SHA256 `1a4a59964067cdd7483a575d182923f7be66ccf8cd9efa6f5e02b1e7e14ea671`; storage policy home (legacy).
- W&B run id `q6ik0jxu` (local telemetry under the run log; credentials not recorded).

## Hypothesis

Reproduce the baseline SFT procedure from the exact pretrained baseline-04 checkpoint and optimizer state.

## Changes from the selected control

- Control: `20261130-vagrawal-baseline-04-baseline-a01`.
- None: same parent, mixture `gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1`, one epoch (85 steps) and evaluation as baseline-04 SFT.
- Recorded change note: Reuse exact baseline-04 pretrained checkpoint at step 2520.
- Recorded change note: Import tokenizer and four SFT datasets without rebuilding.
- Recorded change note: Remove pretraining execution; preserve its FLOPs in the parent ledger.
- Recorded change note: Keep baseline SFT hyperparameters and evaluation settings unchanged.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261130-vagrawal-baseline-04-baseline-a01`, `model-step=2520`, `load-optimizer=1`, `mixture=gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1`, `num-iterations=-1`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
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
- Archive integrity: `scripts.experiments verify` checked 42 indexed files (2026-12-10). This is artifact integrity only, not scientific validity.

## Results

| Subset | Correct | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 10/200 | 5.00% | 6 |
| GSM8K Easy | 5/147 | 3.40% | 2 |
| Python Math | 38/200 | 19.00% | 39 |
| MBPP Easy | 0/91 | 0.00% | 0 |

- **Official final score 6.8503%** (equal-weight mean of the four subset accuracies); families math 4.20%, code 9.50%.
- Change vs control `20261130-vagrawal-baseline-04-baseline-a01` (5.9651%): +0.8852pp.
- Change vs own reproduction `20261202-achkrou-sft-control-a02` (6.8503%): -0.0000pp.
- Evaluated checkpoint: latest saved SFT step 85 (loaded by `scripts.evaluate --model=sft:<id>`), model SHA256 `b86e0d2922bdb9d39f711dca76cd5a9c27080857819a754614cf314a2e2120ca`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed. 6.8503% vs the recorded baseline-04 SFT 5.9651% with identical configuration: the +0.885pp difference is run-to-run nondeterminism, not a treatment effect. Used as the era-A control for the four-source mixture runs.

## Limitations

Era-A lineage: 85-step SFT of the 2520-step baseline-04 pretraining model (35.23% B), four legacy sources (gsm8k/mbpp/tinygsm/smoltalk). Not comparable with the 768-step coverage-first control. Single run; the identical-configuration pair baseline-04 (5.965%) / control-a02 (6.850%) shows ~0.9pp run-to-run spread from GPU nondeterminism alone, and the 8:4:2:1 pair math-a01/local-repeat-a01 differs by 0.39pp. All selection used the 638 official validation problems.
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
