# SFT contributor summary

**Owner:** achkrou

**Last updated:** 2026-12-02

**Track:** SFT and Evaluation

## Research question
Can changing SFT data mixtures improve mathematical reasoning and code generation while respecting the compute budget?

## Current findings
Four completed SFT variants started from the same d12 pretrained checkpoint at step 2520, loaded pretrained optimizer momentum, and ran 85 SFT steps with equal recorded training FLOPs. The **math-focused mixture (`8:4:2:1`) remains the best observed** at **10.2501%**, ahead of balanced (`6:6:2:1`, **7.0349%**), control (`4:8:1:1`, **6.8503%**) and code-focused (`4:12:1:1`, **6.4245%**).

Balanced SFT recovered some Python Math accuracy compared with the original control (24% vs 19%) but fell behind the math-focused experiment on all four subsets. Increasing code-data weight did not consistently improve the overall score. These single-run comparisons are descriptive; independent review and uncertainty analysis are pending.

## Experiment history

| Attempt | Mixture / change | Final score | Outcome |
| --- | --- | ---: | --- |
| `20261201-achkrou-sft-control-a01` | Initial baseline reproduction | N/A | Failed: W&B authentication; GPU accounting pending |
| `20261202-achkrou-sft-control-a02` | `4:8:1:1` | 6.8503% | Executed; awaiting review |
| `20261202-achkrou-sft-math-a01` | `8:4:2:1` | **10.2501%** | Executed; awaiting review |
| `20261202-achkrou-sft-code-a01` | `4:12:1:1` | 6.4245% | Executed; awaiting review |
| `20261202-achkrou-sft-balanced-a01` | `6:6:2:1` | 7.0349% | Executed; awaiting review |

Mixture order: GSM8K / MBPP / TinyGSM / SmolTalk.

## Evaluation comparison

| Subset | Control | Math-focused | Code-focused | Balanced |
| --- | ---: | ---: | ---: | ---: |
| Arithmetic | 5.0000% | 2.0000% | 2.5000% | 1.0000% |
| GSM8K Easy | 3.4014% | 6.8027% | 3.4014% | 2.0408% |
| Python Math | 19.0000% | 30.0000% | 16.5000% | 24.0000% |
| MBPP Easy | 0.0000% | 2.1978% | 3.2967% | 1.0989% |
| **Final score** | **6.8503%** | **10.2501%** | **6.4245%** | **7.0349%** |

## Compute and exploration cost
Each completed model has 85 SFT steps, 44,564,480 SFT tokens, `3.448630413361152e16` new SFT FLOPs and `1.0569037913889178e18` total lineage FLOPs (**35.23% of the 3e18 budget**). Each used one L40S and the same parent checkpoint; do not sum inherited pretraining FLOPs across alternative models as if retrained each time.

| Completed attempt | Slurm time | GPU-hours |
| --- | --- | ---: |
| Control | 00:09:12 | 0.1533 |
| Math-focused | 00:09:17 | 0.1547 |
| Code-focused | 00:10:05 | 0.1681 |
| Balanced | 00:09:19 | 0.1553 |
| **Total, completed SFT attempts** | **00:37:53** | **0.6314** |

**Total exploration GPU-hours:** at least 0.6314, plus the unmeasured failed W&B attempt and any other unrecorded allocated time.

## Next experiment and handoff
The current best observed model is `20261202-achkrou-sft-math-a01` (10.2501%), checkpoint `model_000085.pt`. Complete verification of the balanced archive, scientific review of all variants, paired per-question error analysis, and a controlled repeat of the best configuration before further searching across mixture weights. Do not treat the current ranking as statistically established from single runs.
