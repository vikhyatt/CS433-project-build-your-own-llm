# 20261203-achkrou-local-tinygsm-up-a01 — TinyGSM up: 8:4:3:1

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261203-achkrou-local-tinygsm-up-a01`; owner `achkrou`; track SFT.
- Recipe `sft/local-experiments:configs/experiments/achkrou-local-tinygsm-up-v1.json` (matched to the recorded `recipe.json` by parsed-JSON equality).
- Source commit `a51230403695c39b9be2e7801ddc195c02c4d56a` (branch: `sft/local-experiments`).
- Slurm job 5188965, `cs-433/l40s/academic`, 1×L40S, elapsed 00:09:13.
- Recorder start/finish (UTC): 2026-12-03T19:38:23 / 2026-12-03T19:47:26.
- Archive `/home/achkrou/cs433-llm/archives/20261203-achkrou-local-tinygsm-up-a01`; artifact-index SHA256 `8776757a4359ea09c952fb7a510d869159f4c9880875bd92c12a4f7ea7841d63`; storage policy home (legacy).
- W&B run id `jy05g0n0` (local telemetry under the run log; credentials not recorded).

## Hypothesis

Test increased TinyGSM sampling weight.

## Changes from the selected control

- Control: `20261202-achkrou-sft-math-a01`.
- Mixture → `gsm8k:8,mbpp:4,tinygsm:3,smoltalk:1`; 85 steps.
- Recorded change note: Test SFT mixture gsm8k:8,mbpp:4,tinygsm:3,smoltalk:1 for 85 steps.
- Recorded change note: Keep the original pretrained checkpoint, optimizer policy, learning rates, model architecture and evaluation protocol.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261130-vagrawal-baseline-04-baseline-a01`, `model-step=2520`, `load-optimizer=1`, `mixture=gsm8k:8,mbpp:4,tinygsm:3,smoltalk:1`, `num-iterations=85`, `max-seq-len=1024`, `batch-size=512`, `device-batch-size=32`, `embedding-lr=0.3`, `unembedding-lr=0.008`, `matrix-lr=0.02`, `init-lr-frac=0.8`, `warmup-ratio=0.0`, `warmdown-ratio=0.5`, `final-lr-frac=0.0`, `save-every=25`.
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
| Arithmetic | 4/200 | 2.00% | 6 |
| GSM8K Easy | 13/147 | 8.84% | 2 |
| Python Math | 54/200 | 27.00% | 39 |
| MBPP Easy | 2/91 | 2.20% | 0 |

- **Official final score 10.0103%** (equal-weight mean of the four subset accuracies); families math 5.42%, code 14.60%.
- Change vs control `20261130-vagrawal-baseline-04-baseline-a01` (5.9651%): +4.0452pp.
- Change vs own reproduction `20261202-achkrou-sft-control-a02` (6.8503%): +3.1600pp.
- Evaluated checkpoint: latest saved SFT step 85 (loaded by `scripts.evaluate --model=sft:<id>`), model SHA256 `a8dc49fe46696b991a1f34bf3b041a30b6b8812aed7cbbcc457c4f3718051afa`.
- Running in-training validation accuracy is not the official score and is not used here.

## Interpretation and conclusion

Executed; 10.0103%, within the 8:4:2:1 pair (9.86/10.25). MBPP 2, Python Math 54.

## Limitations

Era-A lineage: 85-step SFT of the 2520-step baseline-04 pretraining model (35.23% B), four legacy sources (gsm8k/mbpp/tinygsm/smoltalk). Not comparable with the 768-step coverage-first control. Single run; the identical-configuration pair baseline-04 (5.965%) / control-a02 (6.850%) shows ~0.9pp run-to-run spread from GPU nondeterminism alone, and the 8:4:2:1 pair math-a01/local-repeat-a01 differs by 0.39pp. All selection used the 638 official validation problems.
No replicate of this exact configuration unless stated. Observations above come from the recorded JSON/logs; interpretations are the author's and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Do not treat `executed` or a verified archive as scientific approval.
