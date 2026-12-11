# Analysis (report material, rubric C)

Status of every experiment: **awaiting independent scientific review**. Each number is reproduced by a script in
`scripts/report/` from committed evidence:

| Script | Writes | Inputs |
|---|---|---|
| `python -m scripts.report.noise` | `data/noise.json` | `data/outputs/*.jsonl.gz` (official per-problem outputs) |
| `python -m scripts.report.errors` | `data/errors.json` | the same outputs + `data/val` (re-executes code answers in the official sandbox) |
| `python -m scripts.report.compute` | `data/compute.json` | checkpoint ledgers, `data/sacct_*.psv` |
| `python -m scripts.report.decontam` | `data/decontam.json` | lineage manifests, `nanochat/rl_exclude.json`, a `scripts/decontaminate.py` run |
| `python -m scripts.report.tables` | `results_tables.md`, `data/inventory.json` | `experiments/records/*` |
| `python -m scripts.report.figures` | `figures/*.{pdf,png}` | all of the above |

Every recomputed score equals the recorded official `final.json`. The code re-execution in `errors.py` reproduces the
official pass/fail on every item of all 8 checkpoints (0 mismatches).

## 1. Noise

- **Binomial standard error** of the final score, SE = ¼·√Σ p(1−p)/n over the four subsets: **1.54–1.76 points**
  for our checkpoints. The candidate m20r is 39.13 ± 1.75.
- **Paired bootstrap.** Problems are resampled within each subset, 10,000 times with seed 0, and the score difference
  is recomputed on the same problems. This is the right test because all checkpoints answer the same 638 problems.

| Comparison | Δ final | 95% CI | P(Δ ≤ 0) |
|---|---:|---|---:|
| control SFT → PT10-F1 SFT (amoussi's pretraining change) | +4.10 | [+0.63, +7.60] | 0.010 |
| PT10-F1 SFT → + RL 2e7 math (m20r, candidate) | +2.87 | [−0.04, +5.74] | 0.026 |
| PT10-F1 SFT → + RL 2e7 math (m20) | +2.74 | [−0.13, +5.68] | 0.030 |
| PT10-F1 SFT → + RL 1e7 math + 1e7 code | +1.03 | [−2.20, +4.26] | 0.266 |
| m20r → m30 (3e7 math) | −19.54 | [−22.71, −16.40] | 1.000 |
| PT10-F1 SFT → PT16-D SFT (longer pretraining) | −0.49 | [−4.32, +3.44] | 0.598 |
| PT16-D SFT → + RL 2e7 math | +0.65 | [−2.40, +3.74] | 0.336 |
| m20r → PT16-D + RL | −2.71 | [−6.21, +0.73] | 0.937 |
| PT10-F1 SFT → calc-mask SFT | −0.87 | [−4.17, +2.35] | 0.694 |
| rep48 SFT → + RL 2e7 math | +4.75 | [+1.75, +7.82] | 0.001 |

- **Training replicates.** These measure training noise, which the bootstrap does not.

  | Replicate set | Scores | Mean | SD |
  |---|---|---:|---:|
  | Control-mixture SFT, three runs (two differ only in sampling order) | 32.15 / 32.17 / 30.64 | 31.66 | 0.88 |
  | PT10-F1 + control SFT (PT15-F1 / F1r) | 36.26 / 36.62 | 36.44 | 0.25 |
  | RL 2e7 math, same start and seed (GPU nondeterminism only) | 38.99 / 39.13 | 39.06 | 0.10 |

  Within the control mixture, order alone moved GSM8K by 13 problems (36–49) and Python Math by 14 (134–148).
- **Interpretation.**
  - The pretraining change (PT10-F1) is the only clear gain at the 95% level.
  - RL 2e7 gives a consistent +2.7–2.9 points in two runs (one-sided p ≈ 0.03). Its two-sided CI touches 0.
  - All SFT mixture reductions and the calculator mask are within or below the control's replicate band.
  - Repeated evaluation of one checkpoint is not a training replicate: the official evaluation is greedy and
    deterministic.

## 2. Per-subset errors (`data/errors.json`)

Counts are out of 200 Arithmetic / 147 GSM8K / 200 Python Math / 91 MBPP.

**Arithmetic.** Correct per category (n per category in parentheses):

| Checkpoint | 1-digit composite (13) | 2-digit + (39) | 2-digit × (43) | 2-digit − (37) | 3-digit + (35) | 3-digit − (33) |
|---|---:|---:|---:|---:|---:|---:|
| control SFT | 6 | 6 | 9 | 6 | 1 | 0 |
| PT10-F1 SFT | 4 | 11 | 14 | 13 | 4 | 3 |
| RL m20r | 4 | 12 | 17 | 14 | 2 | 1 |
| PT16-D + RL | 9 | 17 | 16 | 13 | 3 | 1 |

- Three-digit operations are almost never right.
- Most wrong answers are close: "within a factor of 2" is 81 of 150 errors for m20r, and "off by ≤ 10" is 38. This
  is digit-level computation error, not misreading the task.
- No checkpoint calls the calculator on Arithmetic (0/200 everywhere; `figures/fig5_calculator`).

**GSM8K.**
- m20r gets 59/147. Of its 88 errors, 44 are "other wrong value" (wrong reasoning) and 27 are off by ≤ 10.
- RL improves GSM8K most (+22/−11 problems versus its start).

**Python Math.**
- m20r passes 152/200. Of its 48 failures, 47 are failed tests (wrong value) and 1 is a syntax error.
- RL adds 17 and loses 10 problems.

**MBPP.**

| Checkpoint | Pass | Failed tests | Runtime error | Syntax / empty / missing function |
|---|---:|---:|---:|---:|
| control | 13 | 58 | 17 | 3 |
| m20r | 14 | 54 | 18 | 5 |

- MBPP is the weakest subset (≤ 16% everywhere) and RL does not change it.
- The subset is only 91 problems. A difference of 3 problems is 3.3 subset points but only 0.8 final points.

**Lengths.** No official output hits the generation allowance in the checkpoints analysed (`lengths.over_allowance = 0`).

## 3. RL collapse at 3e7 math tokens (m30)

- m30 scores 19.59. Versus m20r, Python Math falls from 152 to 21: 133 problems lost, 2 gained.
- The m30 failures are **169/200 syntax / empty / missing-function** outputs. Math subsets barely move
  (Arithmetic 46, GSM8K 53).
- The RL reward is computed on GSM8K-style math only. It plateaus around 0.55–0.60 from step ~150 and does not
  signal the code collapse (`figures/fig6_rl_reward`; `data/rl_curves.json`, parsed from the sealed RL logs whose
  SHA256s it records).
- During the RL-time evaluation, m30's mean completion length on Python Math is 151 tokens (m20r: 131), with 47
  token-limit hits (m20r: 0). On MBPP it is 221 tokens (m20r: 93), with 30 hits (m20r: 4). Source:
  `experiments/records/*/metrics/tool_metrics.json`, `models.final`.
- **Interpretation.** Math-only RL drifts the shared output format until code answers stop being valid Python. This
  is consistent with vagrawal's 50M-token collapse. The safe dose for this start is around 2e7 math tokens.

## 4. MBPP visible-answer shortcut

- Our MBPP prompts show one test with its expected value, e.g. `assert add_pairwise((1, 5, 7, 8, 10)) == (6, 12, 15, 18)`.
- A shortcut answer ignores the input and returns that value: `def add_pairwise(test_tup): return (6, 12, 15, 18)`.
- **Count:** 10 cases in h10x10 (the only run with code RL), 0 correct. There are 0 cases in every other checkpoint,
  including the SFT start and all math-only RL runs.
- **Interpretation.** Code RL rewards passing the visible test. On the hidden tests this shortcut always fails. It
  is why later campaigns dropped code RL.

## 5. Trade-offs

- **Math vs code under RL.**
  - From PT10-F1 SFT, math-only RL 2e7 improves both families (Python Math +17/−10). Interpretation: Python Math
    is a math task written as code, so math reward transfers to it.
  - From PT16-D SFT, the same RL improves Arithmetic (+29/−9) but loses Python Math (+14/−28). The net gain is +0.65.
  - Longer pretraining (PT16-D, 87.64% of B in pretraining) gave no gain at SFT or after RL. Its lineage costs 98.72%
    of B against 81.09% for the candidate, which is 22% more compute (`data/compute.json`).
- **SFT mixture.** Less chat (SmolTalk 0.9) cost Python Math (121 vs 134). Halving MetaMath cost GSM8K (32 vs 49)
  and Arithmetic (15 vs 28). No reduction beat the control band.
- **Calculator mask.**
  - It raised GSM8K calculator calls from 5 to 225. Arithmetic calls stayed at 0, and Arithmetic fell (36 vs 49 at
    the start).
  - The net change is −0.87 (n.s.). Interpretation: masking competing digits does not create calculator calls in a
    context (bare arithmetic prompts) where the SFT data never demonstrates one.
- **Repetition vs RL.**
  - rep48 (GSM8K ×4, MBPP ×8) lowered the SFT score to 33.55.
  - RL then recovered to 38.30, with the highest Arithmetic (68) and GSM8K (65) of all runs, but Python Math 139
    and MBPP 5.
  - So it is not a better final model. It shows that RL gains depend on the SFT start.

## 6. Decontamination (`data/decontam.json`)

1. **Pipeline decontamination (standard `nanochat/datapipe.py`, 13-gram and 8-gram rule against `data/val`).**
   Removed documents per source of the submitted lineage, from the committed manifests:

   | Source | Removed |
   |---|---:|
   | finemath_calc | 35 |
   | finemath_rest | 14 |
   | mbpp_full | 5 |
   | smoltalk_full | 5 |
   | tinygsm_full | 1 |
   | RL gsm8k | 2 |
   | fineweb, codeparrot, gsm8k_full, metamathqa_full, magicoder_full | 0 |

   The manifests carry examples. For instance, mbpp_full rows matching `mbpp_easy/397` and `mbpp_easy/15` were
   removed.
2. **Independent re-check.** The unchanged `scripts/decontaminate.py` was run on the exact six SFT `train.jsonl`
   files and the RL problem file the candidate trained on. Their manifest fingerprints equal the lineage manifests.
   **Result: 0 flagged documents** out of 7,100 GSM8K, 446 MBPP, 679,132 TinyGSM, 233,209 MetaMathQA,
   37,784 Magicoder and 459,707 SmolTalk SFT rows, and 7,098 RL problems. The log and inputs are in
   `data/decontam_recheck/`, the summary in `decontam.json` under `recheck`. This is expected: the pipeline had
   already removed the matches with the same rule. The pretraining sources were not re-scanned (about 8.4M documents);
   their pipeline counts are in item 1.
3. **Rule 2 (no benchmark data).** Every source registry in the lineage is a catalog registry. The check passes
   (`all_registries_in_catalog: true`). The validation pools (arithmetic, gsm8k_easy, mawps, python_math,
   mbpp_easy) are never a training source.
4. **`nanochat/rl_exclude.json`** (course staff) drops RL problems that overlap the evaluation pools: 2 GSM8K,
   55 TinyGSM and 32 MBPP keys. The unchanged `prepare_data --rl` applies it.
5. **Hidden suite.** `rl_exclude.json` describes the pools as "the public datasets that both suites are drawn
   from". RL problems are therefore checked against the whole pools, hidden items included. The pipeline n-gram rule
   and our re-check compare against `data/val` only, so an overlap between pretraining/SFT text and a hidden item
   that is not in `data/val` cannot be detected by us ([`limitations.md`](limitations.md)).
