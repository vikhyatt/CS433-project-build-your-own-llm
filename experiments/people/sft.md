# SFT contributor summary

**Owner:** achkrou
**Last updated:** 2026-12-02
**Track:** SFT and Evaluation

## Research question
Can changing SFT data mixtures improve mathematical reasoning and coding accuracy under the project's compute budget?

## Current findings
The first controlled mixture experiment achieved **10.2501%**, compared with **6.8503%** for the SFT reproduction control (+3.3998 percentage points).

Increasing GSM8K and TinyGSM sampling weights improved GSM8K Easy (+3.40 pp), Python Math (+11.00 pp), and MBPP Easy (+2.20 pp), but decreased Arithmetic (−3.00 pp).

Both completed experiments used the same pretrained model at step 2520 and 85 SFT steps, with identical reported FLOPs. The results are promising but require independent review and uncertainty analysis.

## Experiment history

| Attempt | Change | Final score | Outcome |
|---|---|---:|---|
| `20261201-achkrou-sft-control-a01` | Baseline SFT reproduction | N/A | Failed: W&B authentication |
| `20261202-achkrou-sft-control-a02` | Baseline SFT mixture `4:8:1:1` | 6.8503% | Executed; review pending |
| `20261202-achkrou-sft-math-a01` | Math-focused mixture `8:4:2:1` | **10.2501%** | Executed; review pending |

## Comparison

| Subset | Control | Math-focused |
|---|---:|---:|
| Arithmetic | 5.00% | 2.00% |
| GSM8K Easy | 3.40% | 6.80% |
| Python Math | 19.00% | 30.00% |
| MBPP Easy | 0.00% | 2.20% |
| **Final score** | **6.8503%** | **10.2501%** |

## Compute and cost
Both successful runs used:
- **SFT steps:** 85
- **New SFT FLOPs per run:** `3.448630e16`
- **Total lineage FLOPs per model:** `1.056904e18` (35.23% of budget)
- **GPU-hours:** control 0.1533; math-focused 0.1547
- **Successful-run GPU-hours combined:** 0.3081
- **Total exploration GPU-hours:** Pending failed `a01` allocation accounting

## Next experiment
Investigate the unexpected improvement in coding alongside the drop in Arithmetic. Inspect per-question results and test another predeclared mixture using the same parent checkpoint, optimizer settings, compute target and evaluation protocol.

## Handoff
The SFT reproduction and first mixture ablation are complete. The best observed result is **10.2501%** from `20261202-achkrou-sft-math-a01`, using checkpoint `model_000085.pt`.

Scientific review is pending. Complete provenance checks, verify the archive, review individual successes and failures, and avoid claiming a statistically reliable gain without uncertainty analysis.