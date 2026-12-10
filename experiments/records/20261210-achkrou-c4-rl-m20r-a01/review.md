# 20261210-achkrou-c4-rl-m20r-a01

Status: awaiting independent scientific review. Execution: executed (Slurm job 5267192, COMPLETED 0:0,
28 min 26 s, one L40S, commit `c6f045acd10087e585242f22d24ed82341556569`). Campaign 4 Run 3: the
preregistered confirmation repeat of the best configuration so far (`m20`), with the **same recipe file**
`configs/experiments/20261210-achkrou-c4-rl-m20.json` under a new attempt ID. (The recipe's hypothesis
text still says "Run 2"; it is unchanged so the configuration is byte-identical.)

- **Control and exact changes:** start `20261210-pretraining-pt15-f1-a01` step 768 (36.2594%); one native
  RL stage `--math-tokens=20000000 --code-tokens=0`. Identical to Run 2 `20261210-achkrou-c4-rl-m20-a01`.
- **What a repeat measures:** native RL uses fixed rollout seeds per problem and step and a fixed problem
  order, so this repeat differs from Run 2 only through GPU numerical nondeterminism. Rewards already
  differed at step 2 (0.309 vs 0.324) and the runs drifted apart, but this is not seed variance.
- **Integrity:** same admission/post-run checks as Run 2 passed; final ledger = parent + one `rl` stage
  (math 20,023,105 tokens, code 0). Archive 39 files verified (scratch, not a durable backup).
- **Selected checkpoint:** final step 418 (`rl:20261210-achkrou-c4-rl-m20r-a01:418`), SHA256
  `ef939a2a4c5eb3be225f3293f4da950269c7d720d9c0eb66cb2bea69f1d2977d`. Preselected.
- **Results (official, 638 problems, batch 256, default solver):**

| Checkpoint | Arith /200 | GSM8K /147 | PyMath /200 | MBPP /91 | Math | Code | Final |
|---|---:|---:|---:|---:|---:|---:|---:|
| start | 49 | 48 | 145 | 14 | 28.58 | 43.94 | 36.26 |
| Run 2 m20 | 51 | 56 | 154 | 14 | 31.80 | 46.19 | 38.99 |
| Run 3 m20 repeat | 50 | 59 | 152 | 14 | 32.57 | 45.69 | **39.13** |

  m20 mean of 2 = 39.06 (+2.80 vs start; +2.62 vs the mean of amoussi's two SFT runs, 36.44). Run 2 and
  Run 3 disagree on 52/638 problems yet land 0.14 points apart. Versus start: 57 gained, 38 lost.
- **Tool use / outputs:** calculator calls 0/3/0/0 (2 GSM8K outputs with a call, 0 correct). Mean
  completion tokens 60.9/104.9/130.7/92.8; 512-token hits 2/1/0/4. MBPP: 0 direct literal returns.
- **Training reward:** math 0.412 (first 40 steps) → 0.567 (last 40). C_RL 2.1013e16; C_total 2.432620e18
  (81.09%); C_data 0.
- **Limitations:** two runs are not statistical significance, and nondeterminism-only repeats likely
  understate true training variance. Same single start checkpoint for both.
- **Conclusion:** the m20 gain replicates (38.99, 39.13); the mechanism is not calculator use. Next:
  optional Run 4 dose test `m30` (rationale in the study plan, written before submission).
- **Reviewer and date:** none yet (awaiting independent review).

- **Durable backup (added 2026-12-10 after the run):** `/home/achkrou/cs433-llm/backups/20261210-achkrou-c4-rl-m20r-a01/` in home (backed up by SCITAS), read-only.
  Contains `model_000418.pt` (SHA256 `ef939a2a4c5eb3be225f3293f4da950269c7d720d9c0eb66cb2bea69f1d2977d`, verified against the scratch archive), its meta/ledger,
  tokenizer, recipe, run/artifact indexes and evaluation outputs. The scratch archive is unchanged.
