# 20261202-achkrou-sft-code-a01

## Status
- **Owner:** achkrou
- **Execution:** executed; Slurm job `5169834` completed (exit `0:0`)
- **Integrity:** passed
- **Scientific review:** awaiting review
- **Control:** `20261202-achkrou-sft-control-a02`

## Hypothesis and changes
Test whether increasing MBPP sampling weight improves coding performance.

- **Control mixture:** `gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1`
- **New mixture:** `gsm8k:4,mbpp:12,tinygsm:1,smoltalk:1`
- **Fixed:** Baseline-04 pretrained checkpoint at step 2520, optimizer policy, learning rates, evaluation protocol, and 85 SFT steps.

## Checkpoint and provenance
- **Parent model:** `20261130-vagrawal-baseline-04-baseline-a01`, step 2520
- **Selected checkpoint:** `model_000085.pt` (final step 85)
- **SHA256:** `4e872c5479ce6e517b58b2c644ec057f1ec3931ec91ecbc0f7c89425fbfe0a49`
- **Inputs:** Eight hash-pinned imported artifacts
- **Optimizer:** Pretrained momentum buffers loaded; learning rates reset
- **Data:** Same SFT source identifiers as the control; independent manifest review pending

## Effective training
- **Steps:** 85; **tokens:** 44,564,480
- **Batch:** 512 global / 32 device / 16 accumulation
- **GPU:** 1 NVIDIA L40S; **precision:** BF16
- **Attention:** PyTorch SDPA fallback
- **Learning rates:** embedding 0.3, unembedding 0.008, matrix 0.02
- **Schedule:** initial fraction 0.8, warmup 0, warmdown 0.5, final 0
- **Validation BPB:** 0.43454

## Full evaluation (638 problems)

| Subset | Correct / Total | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 5/200 | 2.50% | 5.00% |
| GSM8K Easy | 5/147 | 3.40% | 3.40% |
| Python Math | 33/200 | 16.50% | 19.00% |
| MBPP Easy | 3/91 | 3.30% | 0.00% |

- **Math family:** 2.9507%
- **Code family:** 9.8984%
- **Final score:** **6.4245%**
- **Control:** 6.8503% (−0.4258 percentage points)
- **Math-focused experiment:** 10.2501% (−3.8255 percentage points)

Evaluation used the official `data/val` suite, temperature 0, one sample per problem, maximum 512 new tokens, and unchanged evaluation code. The tracked validation-suite fingerprint was `221fa6488e823568a3392348dada4505256619bc382b20c9a8d1801761c33ff8`. Full individual outputs remain in the experiment archive.

## Compute and GPU cost
- **Inherited pretraining:** `1.0224174872553062e18` FLOPs
- **SFT:** `3.448630413361152e16` FLOPs
- **RL / data FLOPs:** 0
- **Total lineage:** `1.0569037913889178e18` FLOPs
- **Budget usage:** 35.23% — within budget
- **Slurm job:** `5169834`, completed
- **GPU allocation:** 1 L40S for 00:10:05
- **GPU-hours:** 0.1681
- **Training-loop duration:** approximately 4.23 minutes

## Findings and limitations
**Observation:** MBPP Easy improved from 0% to 3.30%, but Arithmetic and Python Math decreased. The overall score fell from 6.8503% to 6.4245%.

**Interpretation:** Increasing MBPP sampling weight did not improve overall performance in this run. Small subsets and stochastic training make the observed differences inconclusive without repeated runs or uncertainty analysis.

**Next:** Complete independent review and compare per-question errors across all three SFT configurations before selecting another experiment.

**Reviewer:** Pending
**Review date:** Pending