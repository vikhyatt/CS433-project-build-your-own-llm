# 20261202-achkrou-sft-balanced-a01

**Owner:** achkrou
**Execution:** executed; Slurm job `5175427` COMPLETED (`0:0`); all five stages exited 0
**Archive integrity:** passed
**Scientific review:** awaiting independent review
**Control:** `20261202-achkrou-sft-math-a01`

## Hypothesis and exact change
A more balanced GSM8K/MBPP mixture could retain the math-focused model's Python Math and GSM8K gains while improving other code outcomes. Change only SFT mixture weights from `gsm8k:8,mbpp:4,tinygsm:2,smoltalk:1` to `gsm8k:6,mbpp:6,tinygsm:2,smoltalk:1`. The original SFT control was `gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1`. Keep the parent checkpoint, optimizer-loading policy, architecture, learning rates, 85 SFT steps, and evaluation configuration fixed.

## Checkpoint, lineage, and settings
- **Parent:** `base:20261130-vagrawal-baseline-04-baseline-a01:2520` (same as other SFT runs).
- **Selected output:** `base/chatsft_checkpoints/20261202-achkrou-sft-balanced-a01/model_000085.pt`, final SFT step 85 (final-checkpoint selection).
- **Checkpoint SHA256:** `ac6bb8823669101827e6034726d0584ece4594d18eb2bdde52ef4ef695712ddb` (792,761,399 bytes).
- **Tokenizer/model/input provenance:** eight imported inputs in frozen recipe; same four SFT dataset identifiers observed as other runs. Independent comparison with imported input hash manifest remains pending.
- **SFT dataset ledger fingerprints:** GSM8K `041b5f20507a8f447a021ada64493c105b7c96fd91b3abf44a9832dcd827b3ab`; MBPP `b141a30b4cec0defb7fec941a2a3d7422d151e35770f4956205a0cedae0f0bb5`; TinyGSM `43de51a8a38ac33bfb14b5d566c893bc031a7ac620902ba3e3d7d7c81ec7f29a`; SmolTalk `68317451f44f37d45d52f12f55f98c65e91dac25763859561b9896b30c74a0bb`.
- **Model:** 12 layers, width 768, six attention heads, sequence length 1024, vocab 32768; BF16, one NVIDIA L40S, PyTorch SDPA fallback.
- **Training:** 85 steps, 44,564,480 tokens; global batch 512, device batch 32, gradient accumulation 16. Pretrained optimizer momentum restored; LRs reset. Embedding LR 0.3, unembedding LR 0.008, matrix LR 0.02; initial LR fraction 0.8, no warmup, warmdown 0.5, final LR fraction 0.
- **Final validation BPB:** 0.4435902; **peak GPU memory:** 15,894.21 MiB; training-loop time approximately 4.17 minutes.

## Official evaluation (638 questions)

| Subset | Balanced correct/total | Balanced accuracy | Math-focused control |
| --- | ---: | ---: | ---: |
| Arithmetic | 2/200 | 1.0000% | 2.0000% |
| GSM8K Easy | 3/147 | 2.0408% | 6.8027% |
| Python Math | 48/200 | 24.0000% | 30.0000% |
| MBPP Easy | 1/91 | 1.0989% | 2.1978% |

- **Math family:** 1.5204%; **code family:** 12.5495%; **official final score:** **7.0349%**.
- **Versus math-focused control:** −3.2152 percentage points (10.2501% to 7.0349%).
- **Versus original control:** +0.1846 pp (6.8503% to 7.0349%).
- **Versus code-focused experiment:** +0.6104 pp (6.4245% to 7.0349%).
- **Evaluation:** `data/val`; 638 problems, 1 sample, temperature 0, top-k 50, maximum 512 new tokens, `math_aggregation=first`, `code_selection=first`, `data_flops=0`. Exact suite hash not present in the supplied evidence; confirm it against the archived evaluation manifest.
- **Outputs archive:** `/home/achkrou/cs433-llm/archives/20261202-achkrou-sft-balanced-a01/`, including `metrics/final.json` and evaluation outputs. Archive integrity verification not yet evidenced here.

## Compute budget and exploration cost
- **Inherited pretraining:** `1.0224174872553062e18` FLOPs.
- **New SFT:** `3.448630413361152e16` FLOPs.
- **RL:** 0; **data FLOPs:** 0.
- **Total model lineage:** `1.0569037913889178e18` FLOPs = **35.2301% of `3e18` budget**; within budget.
- **Slurm job:** `5175427`, `00:09:19` elapsed, one L40S = **0.1553 allocated GPU-hours**. Exploration accounting is per attempt; inherited pretraining FLOPs are not an extra new job cost.

## Findings, limitations, next action
**Observation:** The balanced mixture scored 7.0349%, below the math-focused control on all four subsets and 3.2152 pp lower overall. Although it narrowly exceeded the original control, it did not meet its hypothesis of retaining the best run's math/code performance.

**Limitations:** Single run per mixture; small subsets, especially MBPP (91 questions); repeated use of the same validation suite; no paired per-question significance tests or independent-seed replications. Differences are descriptive, not proof of a causal mixture effect. Exact suite hash and formal source-manifest cross-check remain to be reviewed.

**Next action:** Independently review integrity and provenance; inspect paired per-question outcomes, and replicate the current best `20261202-achkrou-sft-math-a01` under a predeclared seed before further mixture tuning.

**Reviewer:** pending
**Review date:** pending
