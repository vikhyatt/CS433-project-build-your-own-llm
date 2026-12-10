# 20261210-achkrou-c4-rl-m20-a01

Status: awaiting independent scientific review. Execution: executed (Slurm job 5266733, COMPLETED 0:0,
30 min 32 s, one L40S, commit `8d975f8196b5e266f58d81f6ea2690ec47580f2c`, recipe
`configs/experiments/20261210-achkrou-c4-rl-m20.json`). Campaign 4 Run 2; study plan
`experiments/studies/rl_pt10f1_20261210.md`.

- **Control and exact changes:** same start as Run 1, `20261210-pretraining-pt15-f1-a01` step 768
  (36.2594%, re-evaluated identically in Run 1's job). Only change: one native RL stage,
  `--math-tokens=20000000 --code-tokens=0`. Chosen by the preregistered branch "Run 1 within ±1.5 and
  tool calls near zero" (adapted from 4e7 to 2e7 math because of vagrawal's math50 collapse).
- **Integrity:** same admission as Run 1 (fixed files, parent SHA256/meta, full PT10-F1 → SFT768 ledger,
  tokenizer, gsm8k RL fingerprint `e03f6abf…`/spec/exclusions, frozen arguments, planned budget); the
  final ledger = parent stages + one `rl` stage (math 20,005,898 tokens, code 0); architecture unchanged.
  Archive 39 files verified (scratch, not a durable backup).
- **Selected checkpoint:** final step 421 (`rl:20261210-achkrou-c4-rl-m20-a01:421`), SHA256
  `e89764fb465ef6d039e093756187fd1a505af8e420ca46f427acaac973a03a08`. Preselected.
- **Results (official, 638 problems, batch 256, default solver):**

| Checkpoint | Arith /200 | GSM8K /147 | PyMath /200 | MBPP /91 | Math | Code | Final |
|---|---:|---:|---:|---:|---:|---:|---:|
| start (PT15-F1 SFT768) | 49 | 48 | 145 | 14 | 28.58 | 43.94 | 36.26 |
| Run 1 h10x10 | 48 | 58 | 145 | 12 | 31.73 | 42.84 | 37.29 |
| Run 2 m20 step 421 | 51 | 56 | 154 | 14 | 31.80 | 46.19 | **38.99** |

  Δ vs start +2.74 (math +3.22, code +2.25). Per-problem churn vs start: 55 problems gained, 36 lost
  (Run 1: 56 gained, 49 lost), so single-run differences carry large problem-level noise.
- **Tool use / outputs:** calculator calls (Arith/GSM8K/PyMath/MBPP) 0/7/0/0, 3 GSM8K outputs with a
  call and 0 of them correct (start 0/5/0/0). Mean completion tokens 62.5/108.7/130.3/94.6 (start
  85.9/120.6/133.8/109.5); 512-token hits 1/2/0/4 (start 6/2/0/6). MBPP static audit: 0 direct literal
  returns (no visible-answer shortcut), 85/91 syntax-valid.
- **Training reward:** math mean 0.415 (first 40 steps) → 0.570 (last 40).
- **Compute:** C_RL 2.1000e16 (0.70%); C_total 2.432607e18 (81.09% of B); C_data 0.
- **Limitations:** one run; native RL rollouts use fixed per-problem/step seeds and a fixed problem order,
  so a repeat differs only through GPU numerical nondeterminism. Python-math gained without code RL, so
  part of the change may be noise; the +2.74 needs the Run 3 replicate. Unreviewed amoussi lineage.
- **Conclusion and next action:** best configuration so far, and above the start by more than the
  ~1.5-point noise guide, but not via calculator use (tool calls still near zero, Arithmetic +2). The
  mechanism in the hypothesis remains unsupported; the score gain is real only if it replicates.
  Preregistered next step: Run 3 = exact repeat of `m20` from the same start (new attempt ID
  `20261210-achkrou-c4-rl-m20r-a01`, same recipe file).
- **Reviewer and date:** none yet (awaiting independent review).

- **Durable backup (added 2026-12-10 after the run):** `/home/achkrou/cs433-llm/backups/20261210-achkrou-c4-rl-m20-a01/` in home (backed up by SCITAS), read-only.
  Contains `model_000421.pt` (SHA256 `e89764fb465ef6d039e093756187fd1a505af8e420ca46f427acaac973a03a08`, verified against the scratch archive), its meta/ledger,
  tokenizer, recipe, run/artifact indexes and evaluation outputs. The scratch archive is unchanged.
