# 20261210-achkrou-c4-rl-m30-a01

Status: awaiting independent scientific review. Execution: executed (Slurm job 5267391, COMPLETED 0:0,
43 min 32 s, one L40S, commit `3a1e1400004b615c883848ab0ebef8abcf5f90c6`, recipe
`configs/experiments/20261210-achkrou-c4-rl-m30.json`). Campaign 4 Run 4 (optional dose test; rationale
written in `experiments/studies/rl_pt10f1_20261210.md` before submission).

- **Control and exact changes:** start `20261210-pretraining-pt15-f1-a01` step 768 (36.2594%); one native
  RL stage `--math-tokens=30000000 --code-tokens=0`. Versus m20 (Runs 2–3, mean 39.06) only the math
  budget changes (2e7 → 3e7), which also stretches the fixed linear LR decay.
- **Integrity:** same admission and post-run ledger checks passed (math 30,002,438 tokens, code 0);
  archive 43 files verified (scratch, not a durable backup).
- **Selected checkpoint:** final step 621, SHA256
  `623c5d857df3bf0a1b9dd38953c387ca048b1e4f22ce829e3533e5357ead6ea3`. Preselected (not a candidate).
- **Results (official, 638 problems):**

| Checkpoint | Arith /200 | GSM8K /147 | PyMath /200 | MBPP /91 | Math | Code | Final |
|---|---:|---:|---:|---:|---:|---:|---:|
| start | 49 | 48 | 145 | 14 | 28.58 | 43.94 | 36.26 |
| m20 mean (Runs 2–3) | 50.5 | 57.5 | 153 | 14 | 32.19 | 45.94 | 39.06 |
| Run 4 m30 step 621 | 46 | 53 | 21 | 8 | 29.53 | 9.65 | **19.59** |

- **What broke (output inspection):** code generation degenerated although no code RL was run.
  Python-math 145 → 21: 47/200 outputs hit the 512-token limit (start 0), and others are malformed
  (for example "```pyble", "escescesc…" loops, or invented non-Python text). MBPP syntax-valid 38/91
  (start 81), 30 token-limit hits, whitespace runaways. Math only slightly lower than m20 (GSM8K 53,
  Arithmetic 46). Calculator calls 0/3/0/5 (none correct). Overall mean completion length 123.7 tokens
  (m20 99.0, start 112.3); 512-token hits 86/638 (m20 7, start 14). No MBPP literal-return shortcut.
- **Training reward:** the math reward plateaued at about 0.55–0.59 from step ~100 onward (50-step means
  0.417, 0.514, 0.565, 0.574, … 0.548). The extra 1e7 tokens bought no further reward while the
  untrained code behaviour drifted. This matches vagrawal's math50 collapse (Python-math 0/200) on a
  sister base.
- **Compute:** C_RL 3.190e16 (1.06%); C_total 2.443507e18 (81.45% of B); C_data 0.
- **Limitations:** one run; the point between 2e7 and 3e7 where code collapses is not located.
- **Conclusion and next action:** over-dosed. Preregistered reading (more than 1.5 below the m20 mean, with
  format breakage) → stop the ladder. Run 5 is not used. Math-only RL at 2e7 sits about 1e7 tokens
  below a collapse; do not scale math RL further on this start.
- **Reviewer and date:** none yet (awaiting independent review).
