# 20261202-achkrou-sft-math-a01

## Status
- **Owner:** achkrou
- **Execution:** executed (Slurm job `5169447`, exit `0:0`)
- **Scientific review:** awaiting review
- **Archive integrity:** passed
- **Control:** `20261202-achkrou-sft-control-a02`

## Hypothesis and changes
Test whether increasing the mathematical SFT sampling weights improves performance.

- **Control mixture:** `gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1`
- **New mixture:** `gsm8k:8,mbpp:4,tinygsm:2,smoltalk:1`
- **Iterations:** Explicitly set to 85, matching the control's actual 85 steps.
- **Unchanged:** Pretrained checkpoint, optimizer policy, learning rates, architecture, evaluation protocol.

## Checkpoint and provenance
- **Parent:** `20261130-vagrawal-baseline-04-baseline-a01`, step 2520
- **Selected checkpoint:** `model_000085.pt`, step 85
- **SHA256:** `b8a7c76addaa3674f20ab58b2c99f9210f6af5fe4f84e5632da2c2332a71ecb4`
- **Selection rule:** Final SFT checkpoint, predeclared.
- **Inputs:** Eight hash-pinned imports, including checkpoint, optimizer, tokenizer and four SFT sources.
- **Optimizer:** Pretrained momentum buffers successfully loaded; learning rates reset.
- **Data provenance:** Same four SFT source fingerprints as the control in the checkpoint ledger; manifest cross-check pending independent review.

## Effective training settings
- **Steps:** 85; **tokens:** 44,564,480
- **Batch:** 512 global / 32 device / 16 accumulation
- **World size:** 1; **GPU:** NVIDIA L40S
- **Precision:** BF16; **attention:** PyTorch SDPA fallback
- **Learning rates:** embedding 0.3, unembedding 0.008, matrix 0.02
- **LR schedule:** initial fraction 0.8, warmup 0, warmdown 0.5, final 0
- **Validation BPB:** 0.45186

## Full evaluation (638 problems)

| Subset | Correct / Total | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 4/200 | 2.00% | 5.00% |
| GSM8K Easy | 10/147 | 6.80% | 3.40% |
| Python Math | 60/200 | 30.00% | 19.00% |
| MBPP Easy | 2/91 | 2.20% | 0.00% |

- **Math family:** 4.4014%
- **Code family:** 16.0989%
- **Final score:** **10.2501%**
- **Control score:** 6.8503%
- **Difference:** **+3.3998 percentage points**

Evaluation used `data/val`, temperature 0, one sample, max 512 new tokens, and the unchanged official evaluation implementation. The tracked validation-suite recorder hash was `221fa6488e823568a3392348dada4505256619bc382b20c9a8d1801761c33ff8`.

## Compute and resource usage
- **Inherited pretraining:** `1.0224174872553062e18` FLOPs
- **New SFT:** `3.448630413361152e16` FLOPs
- **RL / data FLOPs:** 0
- **Total lineage:** `1.0569037913889178e18` FLOPs
- **Budget:** 35.23% of `3e18` (passed)
- **Slurm job:** `5169447` — COMPLETED
- **Elapsed:** 00:09:17 on one L40S
- **GPU-hours:** **0.1547**
- **SFT training-loop time:** approximately 4.17 minutes

## Observations and interpretation
**Observation:** The final score increased by 3.40 percentage points relative to the SFT reproduction. GSM8K Easy, Python Math and MBPP Easy improved, while Arithmetic decreased.

**Interpretation:** Reweighting the SFT mixture is a plausible explanation, but the comparison is based on one run per configuration. The gain is not yet established as statistically reliable or causal.

**Limitations:** Small validation subsets, possible run-to-run variability, and no confidence interval or paired significance analysis. Validation overfitting remains a concern.

**Next action:** Complete independent scientific review, inspect per-question changes, and evaluate a controlled follow-up mixture.

**Reviewer:** Pending
**Review date:** Pending