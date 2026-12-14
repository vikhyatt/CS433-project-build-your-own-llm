# 20261210-achkrou-c5-rl-rep48m20-a01

Status: awaiting independent scientific review. Execution: executed (Slurm job 5270728, COMPLETED 0:0, 28 min 44 s,
one L40S, commit `c2be1a7`, recipe `configs/experiments/20261210-achkrou-c5-rl-rep48m20.json`, spec
`configs/studies/20261210-achkrou-c5-rl-v1.json`). Campaign 5 Run 3, preregistered fallback step: math-only native
RL on the Run 2 SFT checkpoint; study plan [calcmask_20261210.md](../../studies/calcmask_20261210.md).

- **Control and exact changes:** start `20261210-achkrou-c5-rep48-a01` step 768 (33.5515%); one native RL stage
  with the frozen campaign-4 m20 arguments `--math-tokens=20000000 --code-tokens=0 --save-every=100`. Fixed RL files
  identical to the executed native-RL smoke; RL problems reused (fingerprint gsm8k `e03f6abf…`). Only the starting
  checkpoint differs from campaign-4 m20 (start PT15-F1 SFT, 36.26%).
- **Integrity:** admission PASS (parent raw SHA256 `b7a54642…`, meta `2da8deeb…`, ledger PT10-F1 `base_train` +
  rep48 `sft`, tokenizer, RL fingerprints/specs/exclusions, planned 2.4325e18). Final ledger `base_train`, `sft`,
  `rl`; C_total **2.4324853e18** (81.08% of B). Archive scratch only.
- **Selected checkpoint:** final budget-exhaustion step 420, SHA256
  `c12a67f9f26c8707ac13c97c61ceb0485dc90fe6808593f373d6bd2d78f93fd0`.
- **Training reward (math):** first 40 steps 0.431 → last 40 steps 0.576.
- **Results (official, 638 problems, batch 256, default solver):**

| Checkpoint | Arith /200 | GSM8K /147 | PyMath /200 | MBPP /91 | Math | Code | Final |
|---|---:|---:|---:|---:|---:|---:|---:|
| start rep48 (Run 2) | 47 | 50 | 138 | 7 | 28.76 | 38.35 | 33.55 |
| **RL m20 on rep48** | **68** | **65** | **139** | **5** | **39.11** | 37.50 | **38.30** |
| campaign-4 m20 / m20r (start PT15-F1) | 51 / 50 | 56 / 59 | 154 / 152 | 14 / 14 | 31.80 / 32.57 | 46.19 / 45.69 | 38.99 / 39.13 |

- **Versus start:** +4.75 points; 73 problems gained, 38 lost. Math family +10.35 (Arithmetic +21, GSM8K +15); code
  flat to slightly lower (MBPP 7 → 5).
- **Tool use / outputs:** calculator calls 1/1/0/0 (the single Arithmetic call gave a correct answer). At `" ="` in
  Arithmetic answers: 180 occurrences, 179 followed by digits, 1 by a call. Mean completion tokens
  36.1/108.0/132.6/191.3; 512-token hits 0/1/0/22. MBPP static audit: 68/91 syntax-valid, 67 define the required
  function; the MBPP length and 512-limit hits grew (start 166.9 tokens, 14 hits).
- **Reading:** 38.30 is 0.76 below the campaign-4 m20 mean 39.06 (within noise), so not a new best. It is the
  highest math family score measured in this project (Arithmetic 68/200, GSM8K 65/147), with much shorter Arithmetic
  answers, but the rep48 SFT's weaker code limits the total. RL gain from this start (+4.75) is larger than from
  PT15-F1 (+2.80). One run; no replicate (Run 4 skipped by the preregistered rule).
