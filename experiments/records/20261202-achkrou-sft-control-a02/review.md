# 20261202-achkrou-sft-control-a02

# SFT Control Reproduction — Review

## Status
- **Attempt:** `20261202-achkrou-sft-control-a02`
- **Owner:** `achkrou`
- **Control:** `20261130-vagrawal-baseline-04-baseline-a01`
- **Execution:** executed
- **Integrity:** passed (42 files)
- **Scientific review:** awaiting review

## Hypothesis and setup
Reproduce the baseline SFT procedure using the same pretrained d12 checkpoint (step 2520), optimizer, tokenizer, datasets, and hyperparameters. No intentional training changes were made.

- **Selected checkpoint:** `model_000085.pt` (step 85)
- **SHA256:** `b86e0d2922bdb9d39f711dca76cd5a9c27080857819a754614cf314a2e2120ca`
- **Parent model/optimizer:** Imported with verified recorder fingerprints; independent comparison with control SHA256 pending
- **Tokenizer fingerprint:** `a0ad5a347ebb10977544a8249fa345f9814c0048dc2f6a708f8d7eed60c696db`
- **SFT mixture:** `gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1`
- **Data provenance:** All four imported directories passed hash verification; ledger-to-manifest comparison pending

## Effective training settings
- **Steps:** 85
- **Batch:** 512 global / 32 device / 16 accumulation
- **World size:** 1; **GPU:** L40S; **Precision:** BF16
- **Attention:** PyTorch SDPA fallback
- **Optimizer:** Pretrained momentum buffers loaded; learning rates reset
- **LRs:** embedding 0.3, unembedding 0.008, matrix 0.02
- **Schedule:** initial 0.8, warmup 0, warmdown 0.5, final 0
- **Validation BPB:** 0.4338

## Evaluation (638 problems)

| Subset | Correct / Total | Accuracy |
|---|---:|---:|
| Arithmetic | 10/200 | 5.00% |
| GSM8K Easy | 5/147 | 3.40% |
| Python Math | 38/200 | 19.00% |
| MBPP Easy | 0/91 | 0.00% |

**Math family:** 4.20%
**Code family:** 9.50%
**Final score:** 6.8503%
**Baseline-04:** 5.9653%
**Difference:** +0.885 percentage points

## Compute and cost
- **Pretraining FLOPs (inherited):** `1.022417e18`
- **SFT FLOPs:** `3.448630e16`
- **Total FLOPs:** `1.056904e18` (35.23% of budget)
- **RL FLOPs:** 0
- **Slurm job:** `5168413` — COMPLETED
- **GPU-hours:** 0.1533 (1 L40S, 9m12s)

## Findings and limitations
**Observation:** The reproduction scored 6.85%, slightly above the baseline's 5.97%, mainly due to higher math accuracy.

**Interpretation:** No intentional SFT settings changed, so this difference cannot be attributed to an improved method. Small evaluation subsets and run-to-run variability make the difference inconclusive.

**Next:** Complete independent provenance review, then test a controlled SFT mixture change using the same pretrained checkpoint.
