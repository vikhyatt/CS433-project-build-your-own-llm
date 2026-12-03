# 20261203-achkrou-sft-math-heavy-a01

**Owner:** achkrou
**Execution:** executed; Slurm job `5188004` COMPLETED (exit `0:0`)
**Archive integrity:** passed (`verify`: 42 files)
**Scientific review:** awaiting independent review
**Control:** `20261202-achkrou-sft-math-a01`

## Hypothesis and exact change

Increasing GSM8K sampling beyond the best observed math-focused mixture would improve official evaluation without reducing code performance.

- Control: `gsm8k:8,mbpp:4,tinygsm:2,smoltalk:1`
- Tested: `gsm8k:10,mbpp:4,tinygsm:2,smoltalk:1`
- Held fixed: original parent checkpoint, optimizer loading, 85 SFT steps, architecture, learning rates, and evaluation protocol.
- Recipe: `configs/experiments/achkrou-sft-math-heavy-v1.json`; eight imported inputs.

## Provenance and checkpoint

- Parent: `base:20261130-vagrawal-baseline-04-baseline-a01:2520` (pretrained model, step 2520).
- Pretrained momentum buffers loaded; learning rates reset for SFT.
- Selected artifact: `base/chatsft_checkpoints/20261203-achkrou-sft-math-heavy-a01/model_000085.pt`.
- Selection rule: final checkpoint at predeclared step 85, not selected by validation performance.
- Model SHA256: `cef1db51e8bd358e08401e7a656e9b8678fe6e3036d109dd45eb31e67b427e7b` (792,761,399 bytes).
- Data ledger fingerprints (unchanged source datasets): GSM8K `041b5f20507a8f447a021ada64493c105b7c96fd91b3abf44a9832dcd827b3ab`; MBPP `b141a30b4cec0defb7fec941a2a3d7422d151e35770f4956205a0cedae0f0bb5`; TinyGSM `43de51a8a38ac33bfb14b5d566c893bc031a7ac620902ba3e3d7d7c81ec7f29a`; SmolTalk `68317451f44f37d45d52f12f55f98c65e91dac25763859561b9896b30c74a0bb`.
- Eight imported input hash pins are present; independent validation of their manifest correspondence remains pending.

## Effective training

- Architecture: 12 layers, embedding width 768, 6 attention heads, vocabulary 32768, context length 1024.
- Steps: **85**; SFT tokens: **44,564,480**.
- Global batch 512; device batch 32; gradient accumulation 16; world size 1.
- NVIDIA L40S, BF16, PyTorch SDPA fallback (FlashAttention3 unavailable).
- Embedding / unembedding / matrix learning rates: `0.3 / 0.008 / 0.02`.
- LR schedule: initial fraction 0.8, warmup ratio 0, warmdown ratio 0.5, final fraction 0.
- Final validation BPB: **0.45773**. Peak GPU memory: **15,894.21 MiB**; training-loop time: **4.30 minutes**.

## Full official evaluation (638 problems)

| Subset | Correct / Total | This run | Math-focused control |
| --- | ---: | ---: | ---: |
| Arithmetic | 1 / 200 | 0.5000% | 2.0000% |
| GSM8K Easy | 8 / 147 | 5.4422% | 6.8027% |
| Python Math | 38 / 200 | 19.0000% | 30.0000% |
| MBPP Easy | 2 / 91 | 2.1978% | 2.1978% |

- **Math family:** 2.9711%; **Code family:** 10.5989%.
- **Final score:** **6.7850%** vs **10.2501%** control (**−3.4651 percentage points**).
- Evaluation settings: `data/val`, 1 sample, temperature 0, top-k 50, 512 max new tokens, first answer selection for math and code. Suite fingerprint should be checked against the archived input manifest before attesting to its hash.
- Full responses and scored predictions: experiment archive `~/cs433-llm/archives/20261203-achkrou-sft-math-heavy-a01/`; compact evidence: `experiments/records/20261203-achkrou-sft-math-heavy-a01/`.

## Compute and GPU-hours

- `C_pretrain = 1.0224174872553062e18` FLOPs (inherited).
- `C_SFT = 3.448630413361152e16` FLOPs (new training).
- `C_RL = 0`; `C_data = 0`.
- `C_total = 1.0569037913889178e18` FLOPs, **35.2301% of 3e18**; budget check passed.
- Job `5188004`: 1 L40S for **00:16:54** (1,014 seconds), **0.2817 allocated GPU-hours**. This is wall-clock GPU allocation, not just the 4.30-minute training loop.

## Findings, limitations and next action

**Observation:** Increasing GSM8K sampling from 8 to 10 decreased overall accuracy from 10.2501% to 6.7850%. Arithmetic, GSM8K Easy and Python Math decreased; MBPP Easy was unchanged. The predeclared hypothesis was **not supported by this run**.

**Limitations:** Only one run per mixture; small evaluation subsets, stochastic optimization and potential validation-set selection bias. Comparisons are descriptive and not a statistically verified causal effect. Per-problem transition/error analysis remains pending. The longer GPU allocation than earlier runs is not explained by training-loop time alone.

**Next action:** Independently review provenance, inspect paired errors and run a controlled-seed repeat of the `8:4:2:1` best-observed configuration before further mixture optimization.

**Reviewer:** Pending
**Review date:** Pending
