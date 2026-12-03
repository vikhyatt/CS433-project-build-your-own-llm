# SFT contributor summary

**Owner:** achkrou

**Last updated:** 2026-12-03

**Track:** SFT and Evaluation

## Research question

Can supervised fine-tuning data mixtures improve mathematical reasoning and code generation while respecting the compute budget?

## Current findings

Five SFT variants used the same d12 pretrained model (step 2520), pretrained optimizer momentum, 85 SFT steps and equal recorded training FLOPs. The **math-focused mixture (`8:4:2:1`) remains best observed at 10.2501%**. Increasing GSM8K weight to `10:4:2:1` reduced the score to **6.7850%** (−3.4651 pp); further GSM8K upweighting did not improve results. Code-focused and balanced variants also scored below the math-focused model.

All comparisons are exploratory single runs on the same 638-problem suite. Independent scientific review, replicated training and per-question analysis are pending.

## Experiment history

| Attempt | Mixture / change | Final score | Outcome |
| --- | --- | ---: | --- |
| `20261201-achkrou-sft-control-a01` | Initial baseline reproduction | N/A | Failed: W&B authentication; GPU accounting pending |
| `20261202-achkrou-sft-control-a02` | `4:8:1:1` | 6.8503% | Executed; review pending |
| `20261202-achkrou-sft-math-a01` | `8:4:2:1` | **10.2501%** | Executed; review pending |
| `20261202-achkrou-sft-code-a01` | `4:12:1:1` | 6.4245% | Executed; review pending |
| `20261202-achkrou-sft-balanced-a01` | `6:6:2:1` | 7.0349% | Executed; review pending |
| `20261203-achkrou-sft-math-heavy-a01` | `10:4:2:1` | 6.7850% | Executed, verified (42 files); review pending |

Mixture order: GSM8K / MBPP / TinyGSM / SmolTalk.

## Evaluation comparison

| Subset | Control | Math-focused | Code-focused | Balanced | Math-heavy |
| --- | ---: | ---: | ---: | ---: | ---: |
| Arithmetic | 5.0000% | 2.0000% | 2.5000% | 1.0000% | 0.5000% |
| GSM8K Easy | 3.4014% | 6.8027% | 3.4014% | 2.0408% | 5.4422% |
| Python Math | 19.0000% | 30.0000% | 16.5000% | 24.0000% | 19.0000% |
| MBPP Easy | 0.0000% | 2.1978% | 3.2967% | 1.0989% | 2.1978% |
| **Final score** | **6.8503%** | **10.2501%** | **6.4245%** | **7.0349%** | **6.7850%** |

## Compute and exploration cost

Each successful SFT experiment used 85 steps and 44,564,480 tokens, consuming `3.448630413361152e16` new SFT FLOPs. Each model's total **lineage** compute including shared inherited pretraining was `1.0569037913889178e18` FLOPs (**35.23% of the 3e18 budget**). The inherited pretraining should not be counted five times as new work.

| Completed attempt | Slurm allocation | GPU-hours |
| --- | --- | ---: |
| Control | 00:09:12 | 0.1533 |
| Math-focused | 00:09:17 | 0.1547 |
| Code-focused | 00:10:05 | 0.1681 |
| Balanced | 00:09:19 | 0.1553 |
| Math-heavy | 00:16:54 | 0.2817 |
| **Total completed SFT runs** | **00:54:47** | **0.9131** |

**Total exploration GPU-hours:** at least 0.9131; failed initial W&B attempt and any other unrecorded allocations remain to be accounted for.

## Next experiment and handoff

Best observed model: `20261202-achkrou-sft-math-a01`, checkpoint `model_000085.pt`, **10.2501%**. Archive verification for the math-heavy attempt passed (42 files); independent scientific review is pending. Prefer a controlled-seed repeat of `8:4:2:1` and paired per-problem error analysis over further tuning on the same validation suite. Keep the parent checkpoint, optimizer policy, compute target and evaluation settings fixed.
