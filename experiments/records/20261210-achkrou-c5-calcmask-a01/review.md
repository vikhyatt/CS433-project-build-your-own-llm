# 20261210-achkrou-c5-calcmask-a01

Status: awaiting independent scientific review. Execution: executed (Slurm job 5268997, COMPLETED 0:0, 1 h 01 min,
one L40S, commit `9ee2aa7`, recipe `configs/experiments/20261210-achkrou-c5-calcmask.json`). Campaign 5 Run 1;
study plan [calcmask_20261210.md](../../studies/calcmask_20261210.md).

- **Control and exact changes:** amoussi's PT15-F1 control recipe (`20261210-pretraining-pt15-f1-a01` 36.2594%,
  replicate `-f1r` 36.6155%; same parent PT10-F1 step 5176 model/meta/optimizer tree hashes, data/sft tree
  `9ff7c530…`, tokenizer `a0ad5a34…`, plan, mixture `gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,
  magicoder_full:1,smoltalk_full:1`, 768 steps, batch 512/32, LRs 0.3/0.008/0.02, init 0.8, warmdown 0.5, optimizer
  loaded) plus `--mask-inline-results=1 --tool-call-weight=4.0`. `--run` is a real W&B name (not `dummy`).
- **Gates (all PASS, before any update):** budget/flops; packing screen + pinned-proof admission with the declared
  flags and parent override (occupied shares gsm8k 0.434 / mbpp 0.024 / tinygsm 28.656 / metamath 9.194 /
  magicoder 4.513 / smoltalk 57.178%, identical to the control); mask audit; mask identity (32 microbatches: mask
  off bit-identical to the control generator; mask on keeps inputs identical and removes 1,783 of 764,404
  supervised targets = 0.23%; fixed-batch loss control = off = 10.92765, masked 10.92570, masked + 4× calls
  11.47686).
- **Coverage (packed stream, max presentations):** gsm8k 6,351/7,100 rows (≤2), mbpp 398/446 (≤2), tinygsm
  465,922/679,132 (1), metamath 159,963/233,209 (1), magicoder 26,116/37,784 (1), smoltalk 315,525/459,707 (1).
- **Mask audit (full pass over each pool):** MetaMathQA 769,717 masked tokens = 2.05% of 37.6M supervised
  (522,184 spans); SmolTalk 269,034 = 0.104% of 258.1M (133,446 spans); GSM8K, MBPP, TinyGSM, Magicoder 0
  (source gating; sampled rows returned unchanged by identity). 0 masked non-numeric tokens, 0 masked tokens in
  final-answer text. Supervised `" = <number>"` occurrences: MetaMathQA 943,754 → 421,570, SmolTalk 450,739 →
  317,293, versus 22,554 GSM8K calculator calls per pass (ratio 61.8 → 32.8). What remains is mostly a number after
  a variable (`x = 5`, `Q1 = …`), kept on purpose. Examples with edge cases (decimals, money, percent, chained,
  negative, thousands, fractions, LaTeX, results left supervised in final answers and code) in
  [metrics/mask_examples.md](metrics/mask_examples.md). Known detector imprecisions seen in the examples: a minus
  sign merged with the preceding space stays supervised (`-48` masks `48`); one algebra line `3*26 = -2*(j - 2)`
  masked `2`; "the answer is …" exclusions also keep a few mid-solution results supervised.
- **Integrity:** ledger = PT10-F1 `base_train` (uid `3e4a01e5…`, 2.100013e18) + one `sft` stage, parent
  `base:20261209-pretraining-pt10-f1-a01:5176`; C_total **2.4116070e18** (80.39% of B), equal to the control.
  Data fingerprints equal the control ledger. Post-run execution audit PASS (768 finite steps, world size 1, bf16,
  SDPA, optimizer loaded, metadata flags `mask_inline_results=1`, `tool_call_weight=4.0`). Raw capture reproduced
  the official outputs exactly (0 drifted outputs, 0 flips). Archive scratch only (not a durable backup).
- **Selected checkpoint:** final step 768 (preselected), SHA256
  `3f6b4e51ad891ee7c811f0b2033e383f4bdc02ff24343f2cb142802dac2c7ef9`.
- **Results (official, 638 problems, batch 256, default solver):**

| Checkpoint | Arith /200 | GSM8K /147 | PyMath /200 | MBPP /91 | Math | Code | Final |
|---|---:|---:|---:|---:|---:|---:|---:|
| control pt15-f1 (amoussi) | 49 | 48 | 145 | 14 | 28.58 | 43.94 | 36.26 |
| control pt15-f1r (amoussi) | 56 | 52 | 142 | 11 | — | — | 36.62 |
| **calcmask Run 1** | **36** | **52** | **150** | **12** | 26.69 | 44.09 | **35.39** |

- **Calculator use:** calls per subset (A/G/P/M) **0/225/0/0**; GSM8K outputs with a call 78/147, of which 36
  correct (46%); control pt15-f1 0/5/0/0. At the decision point: in Arithmetic answers `" ="` occurs 913 times,
  followed by digits 902 times and by a call 0 times; in GSM8K answers 452 times, 204 followed by a call and 195 by
  digits. Mean completion tokens 119.9/140.3/133.6/122.1; 512-token hits 14/5/1/8. MBPP shortcut audit in
  `metrics/mbpp_shortcut_audit.json`.
- **Preregistered reading:** A = 0 < 10, so the calculator is **not** unlocked on Arithmetic; the mask track is
  concluded and the repetition fallback follows. Final 35.39 is 1.05 below the control mean 36.44 (within the ~1.5
  noise band). Arithmetic fell 52.5 → 36 (−8.25 subset points) while Python Math rose 143.5 → 150.
- **Interpretation (not a measurement):** removing the competing digits made calls frequent in GSM8K-formatted
  answers but did not transfer them to Arithmetic, whose answers follow the chat style ("To find 90 times 37 …
  90 * 37 = 2790") that never contained a call; the call is conditioned on GSM8K's answer format, not on `" = "`
  alone. Masking result digits in MetaMathQA/SmolTalk also removed practice in writing those results, a plausible
  cause of the Arithmetic drop. One run; not significant.
