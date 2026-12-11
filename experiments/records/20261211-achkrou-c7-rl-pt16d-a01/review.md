# 20261211-achkrou-c7-rl-pt16d-a01

Status: awaiting independent scientific review. Execution: executed (Slurm job 5271763, COMPLETED 0:0, 28 min 27 s,
one L40S, commit `527a93c`, recipe `configs/experiments/20261211-achkrou-c7-rl-pt16d.json`, spec
`configs/studies/20261211-achkrou-c7-rl-pt16d-v1.json`). Campaign 7 main RL; study
[fullbudget_pt10f1_20261211.md](../../studies/fullbudget_pt10f1_20261211.md).

- **Control and exact changes:** parent amoussi's `20261210-pretraining-pt16-d-a01` control SFT step 768 (35.7711%;
  base = F1 data, d12, 6480 steps, CodeParrot at F1's absolute tokens). One native RL stage with the frozen campaign-4
  m20 arguments `--math-tokens=20000000 --code-tokens=0 --save-every=100`. Only the starting checkpoint differs from
  campaign-4 m20/m20r (PT10-F1 5176 steps + control SFT).
- **Integrity:** admission PASS (fixed RL files identical to the executed native-RL smoke; parent raw SHA256
  `e0fa8edc…57257`, meta `1e4b68a6…87763`; ledger `base_train` 6480 uid `417e5188…` + control `sft` 768;
  tokenizer `a0ad5a34…`; RL fingerprint gsm8k `e03f6abf…`; planned 2.96156e18). Final ledger `base_train`, `sft`, `rl`;
  **C_total 2.9615102e18 (98.72% of B)**. Raw capture is a fresh capture (no reference; as in campaign 4).
- **Selected checkpoint:** final budget-exhaustion step 419, SHA256
  `44c4ce5c32a6905d50c381ee7d717e0033e14d285dea631e945e6a5b2a66683e`. Backup
  `~/cs433-llm/backups/20261211-achkrou-c7-rl-pt16d-a01/` (18/18 SHA256 OK). Archive scratch.
- **Training reward (math):** first 40 steps 0.427 → last 40 steps 0.591 (campaign-4 m20: similar rise).
- **Results (official, 638 problems, batch 256, default solver):**

| Checkpoint | Arith /200 | GSM8K /147 | PyMath /200 | MBPP /91 | Math | Code | Final | C_total %B |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| PT16-D control SFT (amoussi, parent) | 39 | 61 | 140 | 11 | — | — | 35.77 | 98.02 |
| **RL m20 on PT16-D** | **59** | **62** | **126** | **10** | 35.84 | 36.99 | **36.42** | 98.72 |
| PT10-F1 control SFT f1 / f1r (amoussi) | 49 / 56 | 48 / 52 | 145 / 142 | 14 / 11 | — | — | 36.26 / 36.62 | 80.39 |
| RL m20 / m20r on PT10-F1 (campaign 4) | 51 / 50 | 56 / 59 | 154 / 152 | 14 / 14 | 31.80 / 32.57 | 46.19 / 45.69 | 38.99 / 39.13 | 81.09 |

- **Versus parent:** +0.65 points (62 problems gained, 56 lost). Arithmetic +20, GSM8K +1, Python Math −14,
  MBPP −1. Versus campaign-4 mean 39.06: −2.64 (outside the ~1.5 band).
- **Tool use / outputs:** calculator calls 0/5/0/0 (1 GSM8K output with calls, not correct). Mean completion tokens
  68.1/108.7/132.3/84.8; 512-token hits 0/1/0/3. MBPP static audit: 90/91 syntax-valid, 89 define the required function.
- **Reading:** the longer pretraining did not carry through. The parent SFT was already 0.67 below the PT10-F1 SFT
  mean, and RL added +0.65 here versus +2.80 on PT10-F1, because Python Math fell 14 problems while Arithmetic rose 20.
  One run; RL on PT10-F1 reproduced within 0.14 points, so a 2.6-point gap is unlikely to be RL noise alone, but SFT
  variance (~3 points in amoussi's runs) is not measured for PT16-D.
