# SFT contributor summary

**Owner:** achkrou

**Last updated:** 2026-12-02

**Track:** SFT and Evaluation

## Research question
Can changing SFT dataset mixtures improve mathematical reasoning and code generation while respecting the compute budget?

## Current findings
Three SFT configurations were evaluated using the same pretrained d12 checkpoint at step 2520 and 85 SFT steps.

The **math-focused mixture achieved the best observed final score of 10.2501%**, compared with 6.8503% for the control and 6.4245% for the code-focused mixture.

Increasing MBPP weight improved MBPP Easy slightly but decreased overall performance. The math-focused mixture improved GSM8K Easy and Python Math, although Arithmetic accuracy declined.

All comparisons are preliminary; independent scientific review and uncertainty analysis remain pending.

## Experiment history

| Attempt | Mixture / Change | Final score | Outcome |
|---|---|---:|---|
| `20261201-achkrou-sft-control-a01` | Baseline reproduction | N/A | Failed: W&B authentication |
| `20261202-achkrou-sft-control-a02` | `4:8:1:1` | 6.8503% | Executed, review pending |
| `20261202-achkrou-sft-math-a01` | `8:4:2:1` | **10.2501%** | Executed, review pending |
| `20261202-achkrou-sft-code-a01` | `4:12:1:1` | 6.4245% | Executed, review pending |

Mixture order: GSM8K / MBPP / TinyGSM / SmolTalk.

## Evaluation comparison

| Subset | Control | Math-focused | Code-focused |
|---|---:|---:|---:|
| Arithmetic | 5.00% | 2.00% | 2.50% |
| GSM8K Easy | 3.40% | 6.80% | 3.40% |
| Python Math | 19.00% | 30.00% | 16.50% |
| MBPP Easy | 0.00% | 2.20% | 3.30% |
| **Final score** | **6.8503%** | **10.2501%** | **6.4245%** |

## Compute and cost
Each successful experiment used:
- **SFT steps:** 85
- **New SFT FLOPs:** `3.448630e16`
- **Total lineage FLOPs:** `1.056904e18` (35.23% of budget)
- **Parent checkpoint:** baseline-04, step 2520
- **GPU:** 1 NVIDIA L40S

Allocated GPU-hours:
- Control: 0.1533
- Math-focused: 0.1547
- Code-focused: 0.1681
- **Successful runs combined:** 0.4761 GPU-hours
- **Total exploration GPU-hours:** Pending failed `a01` allocation accounting

## Next experiment
Investigate why the math-focused configuration improved Python Math while the code-focused configuration did not. Compare per-question outputs, consider repeated runs, and predeclare the next controlled SFT experiment.

## Handoff
The SFT pipeline is operational. The best observed model is `20261202-achkrou-sft-math-a01`, with a final score of **10.2501%**.

Complete independent provenance reviews and uncertainty analysis before making a statistically reliable improvement claim. Preserve the same pretrained starting checkpoint and official evaluation settings for further comparisons.