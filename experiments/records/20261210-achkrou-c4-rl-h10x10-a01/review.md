# 20261210-achkrou-c4-rl-h10x10-a01

Status: awaiting independent scientific review. Execution: executed (Slurm job 5266019, COMPLETED 0:0,
50 min 43 s, one L40S, commit `b74e2385838a09a7bed9e5183f7a712a046993d1`, recipe
`configs/experiments/20261210-achkrou-c4-rl-h10x10.json`). Campaign 4 Run 1; study plan
`experiments/studies/rl_pt10f1_20261210.md`.

- **Control and exact changes:** start = `20261210-pretraining-pt15-f1-a01` step 768 (amoussi; SFT768 with
  the exact control recipe on the PT10-F1 base), evaluated in this same job. Only change: one native RL
  stage, fixed `scripts/chat_rl.py`/`nanochat/rl.py`, `--math-tokens=10000000 --code-tokens=10000000
  --save-every=100`. Hypothesis: RL raises calculator use and math accuracy, and code execution accuracy.
- **Integrity and invariants checked (admission + post-run):** fixed RL/engine/execution/exclusion files
  byte-identical to the executed native-RL smoke; parent raw SHA256
  `44f5f036ab3bf11484fe745282324b53631008769646ce1c7e86b1ff1ca3ea05` and meta
  `7048dc77…`; ledger = PT10-F1 `base_train` (uid `3e4a01e5…`, random init, 5176 steps) → control SFT768
  with control SFT fingerprints; tokenizer `a0ad5a34…`; RL problem fingerprints gsm8k `e03f6abf…`,
  tinygsm `063b14eb…`, mbpp `8261ef1a…` (equal to the earlier native RL ledgers) with fixed specs and
  exclusions. Final ledger = parent stages + one `rl` stage; architecture unchanged. Archive: 51 files
  verified (scratch, not a durable backup).
- **Starting-checkpoint re-evaluation:** identical to amoussi's saved outputs (0 output drifts, 0
  correctness flips over 638), so 36.2594% holds on this setup.
- **Selected checkpoint:** final budget-exhaustion step 426 (`rl:20261210-achkrou-c4-rl-h10x10-a01:426`),
  SHA256 `41a43ce02cf6df513a79a26fb5ea81e4ac0e0104ed3d91d3a7dd2b63ff9eb95b`. Preselected; no validation reselection.
- **Results (official, 638 problems, batch 256, default solver):**

| Checkpoint | Arith /200 | GSM8K /147 | PyMath /200 | MBPP /91 | Math | Code | Final |
|---|---:|---:|---:|---:|---:|---:|---:|
| start (PT15-F1 SFT768) | 49 | 48 | 145 | 14 | 28.58 | 43.94 | 36.26 |
| RL h10x10 step 426 | 48 | 58 | 145 | 12 | 31.73 | 42.84 | **37.29** |

  Δ final +1.03 (within ~1.5-point noise); math +3.15 (GSM8K +10), code −1.10 (MBPP −2).
- **Tool use / outputs (raw capture):** calculator calls per subset (Arith/GSM8K/PyMath/MBPP): start
  0/5/0/0 (GSM8K: 2 outputs with a call, 1 correct), RL 0/2/0/0 (1 output with a call, 0 correct). Mean
  completion tokens start 85.9/120.6/133.8/109.5 → RL 66.2/101.3/126.1/37.7; 512-token hits 6/2/0/6 →
  3/0/0/0. MBPP static audit: direct literal returns 0 → 11/91, 9 of them equal the visible test's
  expected value (for example `def add_pairwise(test_tup): return (6, 12, 15, 18)`), syntax-valid 81 → 89.
- **Training rewards:** math mean 0.399 (first 40 math steps) → 0.512 (last 40); code 0.218 → 0.434. Code
  reward partly reflects the visible-test shortcut that vagrawal's hybrid50 diagnosis found.
- **Compute:** C_pretrain 2.100013e18, C_SFT 3.115939e17, C_RL 2.106e16 (0.70%), C_total
  2.432663e18 (81.09% of B); C_data 0. Actual tokens: math 10,026,620, code 10,045,963.
- **Limitations:** one run and one evaluation; no training seed; greedy evaluation; the +1.03 is within
  noise. A call count is not proof that the calculator result was used. Start and RL are both
  unreviewed amoussi lineage.
- **Conclusion and next action:** the hypothesis' mechanism is not supported: RL did not unlock calculator
  use (0 calls on Arithmetic) and Arithmetic did not move. GSM8K gained without tools, with shorter
  outputs. Code RL began to teach the MBPP visible-answer shortcut. Preregistered branch: final within
  ±1.5 and tool calls near zero → Run 2 `m20` (2e7 math, 0 code).
- **Reviewer and date:** none yet (awaiting independent review).
