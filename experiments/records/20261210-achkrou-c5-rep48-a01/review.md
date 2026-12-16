# 20261210-achkrou-c5-rep48-a01

Status: awaiting independent scientific review. Execution: executed (Slurm job 5270088, COMPLETED 0:0, 59 min 34 s,
one L40S, commit `516e95d`, recipe `configs/experiments/20261210-achkrou-c5-rep48.json`). Campaign 5 Run 2, the
preregistered fallback after Run 1 gave A = 0 Arithmetic calls; study plan
[calcmask_20261210.md](../../studies/calcmask_20261210.md).

- **Control and exact changes:** amoussi's PT15-F1 control recipe (36.2594% / replicate 36.6155%) with the SFT
  mixture changed to `gsm8k_full:4,mbpp_full:8,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1`
  (control `gsm8k_full:2,mbpp_full:2,…`). No mask, no loss weight. Parent, data, tokenizer, plan, steps, batch, LRs,
  schedule, optimizer loading and evaluation unchanged; real W&B run name.
- **Declared deviation:** presentation limits gsm8k_full 4 and mbpp_full 8 per row, above the team's 2-copy cap,
  passed only as explicit `--limit-override` and recorded in `metrics/mixture_packing.json`. Every other limit
  (1 copy) and every accounting check unchanged; the post-run check is a read-only copy of
  `sft_coverage_study.check` with the declared limits (`metrics/final_protocol_audit.json`).
- **Packed stream (768 steps):** occupied shares gsm8k 0.870 / mbpp 0.101 / tinygsm 28.514 / metamath 9.148 /
  magicoder 4.485 / smoltalk 56.883% (control 0.434 / 0.024 / 28.656 / 9.194 / 4.513 / 57.178). Unique rows:
  gsm8k 7,014/7,100, mbpp 446/446, tinygsm 463,982, metamath 159,295, magicoder 25,940, smoltalk 314,278 (max 1
  presentation each). **Per-row presentation histograms:** GSM8K {1: 623, 2: 1,988, 3: 2,902, 4: 1,501} rows;
  MBPP {1: 1, 2: 4, 3: 23, 4: 63, 5: 128, 6: 124, 7: 78, 8: 25} rows. Repeated presentations: GSM8K 12,295, MBPP
  2,014.
- **Integrity:** ledger PT10-F1 `base_train` + one `sft` stage (parent `base:20261209-pretraining-pt10-f1-a01:5176`,
  mixture as above, step 768); SFT fingerprints equal the control; C_total **2.4116070e18** (80.39%). Execution
  audit PASS with declared limits. Raw capture reproduced the official outputs (0 drift, 0 flips). Archive scratch
  only.
- **Selected checkpoint:** final step 768 (preselected), SHA256
  `b7a546426fe756bce3ce8a72a4f2c3ecd05416437ed895340d1354644ca0ffbe` (meta `2da8deeb…`).
- **Results (official, 638 problems, batch 256, default solver):**

| Checkpoint | Arith /200 | GSM8K /147 | PyMath /200 | MBPP /91 | Math | Code | Final |
|---|---:|---:|---:|---:|---:|---:|---:|
| control pt15-f1 / f1r (amoussi) | 49 / 56 | 48 / 52 | 145 / 142 | 14 / 11 | — | — | 36.26 / 36.62 |
| calcmask Run 1 | 36 | 52 | 150 | 12 | 26.69 | 44.09 | 35.39 |
| **rep48 Run 2** | **47** | **50** | **138** | **7** | 28.76 | 38.35 | **33.55** |

- **Tool use / outputs:** calculator calls 0/12/0/0 (1 GSM8K output with calls, not correct). At `" ="` in
  Arithmetic answers: 582 occurrences, 577 followed by digits, 0 by a call. Mean completion tokens
  77.2/132.1/135.7/166.9; 512-token hits 5/4/1/14.
- **MBPP:** no copying of training solutions (0 exact, 0 with token-Jaccard ≥ 0.9; maximum 0.83). Static shortcut
  audit: 78/91 syntax-valid, 76 define the required function, 1 ignores all arguments; repetition heuristic 4.
- **Reading:** 2.89 below the control mean (outside the ~1.5 band), driven by code (MBPP 12.5 → 7, Python Math
  143.5 → 138); GSM8K unchanged (50). More GSM8K/MBPP repetition did not unlock calls and hurt code. One run.
