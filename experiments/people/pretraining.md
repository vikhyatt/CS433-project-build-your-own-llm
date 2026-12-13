# Pretraining contributor summary

Owner: **amoussi** (works on pretraining, and since 2026-12-09 also SFT integration experiments).
Scope: pretraining architecture and optimization; see [ownership contract](../baseline.md).
Last updated: 2026-12-10 (PT15). Status of every result below: **personal exploration, not yet reviewed by a teammate**.
Earlier work (PT01-PT06, Phase 1 setup) is summarized on branch `pretraining/pt-experiments`.

## Current findings

- **Best recipe so far: PT10-F1 base + R0's SFT (PT15-F1), 36.26 and 36.62 in two independent runs (mean 36.44), at 80.39% of B.**
  The R0 recipe averages 32.97 over its two runs (R0 34.36, S4 31.57): +3.5 points, above the ~3-point run-to-run noise.
  The gain is where F1 was designed to act: arithmetic 49 and 56/200 vs 37 and 30 for the R0 recipe; GSM8K, Python math and
  MBPP unchanged. F1 only changes the FineMath part of pretraining: pages with >= 2 worked calculations upweighted.
- Training noise is large: PT09-S4 repeats the R0 recipe with the same seed and scored 31.57% (2.79 points below R0).
  Single-run differences under ~3 points are treated as noise; recipes are compared on the mean of two runs.
- Lower base validation bpb does not reliably give a higher final score (PT08-R1; PT10-P1/P2 after SFT).
- Longer d12 pretraining (PT15-P1, 98% of B) and a d14 base (PT12-C) do not beat R0.
- The SFT model never opens the calculator on arithmetic (0/200 in every model tested), although it gets 179/200 when the
  call is forced. SFT-side levers (GSM8K dose, token weight, removing MetaMathQA) did not fix this; removing MetaMathQA
  cost 10 points (PT13). Arithmetic is a pretraining skill here, and F1 improved it.
- Exploration compute: not yet totalled (each attempt's ledger is in its record).

## Experiment history

Official full evaluation (638 problems, second FINAL SCORE block). Per task: correct / n (accuracy). Final score = mean of the
four task accuracies, counted from each attempt's `metrics/final_outputs.jsonl` on Kuma (`/scratch/amoussi/cs433-llm/attempts/<id>/`).

| Attempt | What changed | Control | Arithmetic (n=200) | GSM8K easy (n=147) | Python math (n=200) | MBPP easy (n=91) | **Final** | Lineage FLOPs (% of B) | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pt08-r0-a01 | d12 'both' mixture reference (pretrain 5176 + SFT768); bpb .8463 | Vikhyat 33.75 | 37 (18.5%) | 53 (36.1%) | 135 (67.5%) | 14 (15.4%) | **34.36** | 80.39 | Reference for PT09-PT13 |
| pt08-r1-a01 | MobileLLM deep-thin 24x576; bpb .8424 | R0 | 31 (15.5%) | 40 (27.2%) | 135 (67.5%) | 13 (14.3%) | **31.12** | 80.43 | Not better |
| pt08-r2-a01 | SmolLM2-style end-of-training annealing; bpb .8553 | R0 | 20 (10.0%) | 45 (30.6%) | 143 (71.5%) | 10 (11.0%) | **30.78** | 80.39 | Not better |
| pt08-r3-a01 | deep-thin + annealing; bpb .8486 | R0 | 31 (15.5%) | 42 (28.6%) | 144 (72.0%) | 16 (17.6%) | **33.41** | 80.43 | Within noise |
| pt09-s1-a01 | SFT-only from R0 base, gsm8k_full:8 | S4 | — | — | — | — | FAILED at submit (missing output-dir argument, before the recorder ran) | — | Retried as a02 |
| pt09-s1-a02 | same as s1-a01 | S4 | 40 (20.0%) | 47 (32.0%) | 120 (60.0%) | 8 (8.8%) | **30.19** | 80.39 | No dose effect |
| pt09-s2-a01 | gsm8k_full:16 | S4 | 29 (14.5%) | 44 (29.9%) | 137 (68.5%) | 11 (12.1%) | **31.25** | 80.39 | No dose effect |
| pt09-s3-a01 | gsm8k_full:32 | S4 | 43 (21.5%) | 45 (30.6%) | 138 (69.0%) | 8 (8.8%) | **32.48** | 80.39 | No dose effect |
| pt09-s4-a01 | gsm8k_full:2 (= R0 recipe, noise reference) | R0 | 30 (15.0%) | 47 (32.0%) | 141 (70.5%) | 8 (8.8%) | **31.57** | 80.39 | Training noise: -2.79 vs identical R0 |
| pt10-p1-a01 | d12 pretraining-only, 6480 steps; bpb .8372 | R0 | — | — | — | — | no SFT yet | 87.6 (pretrain) | SFT in PT15-P1 |
| pt10-p2-a01 | d14 pretraining-only, 4150 steps; bpb .8336 (best) | P1, R0 | — | — | — | — | no SFT yet | 82.6 (pretrain) | Base for PT12 |
| pt10-p3-a01 | d16 pretraining-only, 2715 steps; bpb .8432 | P1, R0 | — | — | — | — | no SFT yet | 76.4 (pretrain) | Undertrained; deprioritized |
| pt10-f1-a01 | d12, FineMath worked-calculation pages upweighted; bpb .8577 (mixture differs) | R0 | — | — | — | — | no SFT yet | 70.0 (pretrain) | SFT in PT15-F1 |
| pt12-c-a01 | P2 d14 base + unchanged control SFT768 | R0, S4 | 36 (18.0%) | 58 (39.5%) | 139 (69.5%) | 6 (6.6%) | **33.39** | 97.94 | d14 not better than R0 (R0-C +0.97, CI [-2.57,+4.51]) |
| pt12-w4-a01 | P2 base + 4x loss weight on supervised `<\|python_start\|>` | PT12-C | 37 (18.5%) | 51 (34.7%) | 132 (66.0%) | 8 (8.8%) | **32.00** | 97.94 | No effect (-1.39 vs C, CI [-4.47,+1.67]) |
| pt12-w16-a01 | same, 16x | PT12-C | 32 (16.0%) | 64 (43.5%) | 144 (72.0%) | 7 (7.7%) | **34.81** | 97.94 | Within noise (+1.42 vs C, CI [-1.35,+4.23]) |
| 20261210-…-pt13-a-a01 | R0 base + control SFT768 **without MetaMathQA** (gsm8k 2x) | R0, S4 | 17 (8.5%) | 8 (5.4%) | 137 (68.5%) | 13 (14.3%) | **24.18** | 80.39 | MetaMathQA removal hurts math: -10.18 vs R0 (CI [-13.59,-6.73]); GSM calculator use 1 -> 52/147 |
| 20261210-…-pt13-b-a01 | R0 base + SFT768 without MetaMathQA, gsm8k 8x | PT13-A, PT09-S1 | 14 (7.0%) | 19 (12.9%) | 137 (68.5%) | 10 (11.0%) | **24.85** | 80.39 | -9.51 vs R0 (CI [-13.03,-5.99]); GSM calculator use 88/147 |
| 20261210-…-pt13-a2-a01 | Replicate of PT13-A (same recipe file `20261210-pretraining-pt13-a.json`, separate run, not a retry) | PT13-A | 16 (8.0%) | 19 (12.9%) | 133 (66.5%) | 9 (9.9%) | **24.33** | 80.39 | Replicates A: -10.03 vs R0 (CI [-13.46,-6.66]); GSM calculator use 55/147 |
| 20261210-…-pt13-b2-a01 | Replicate of PT13-B (same recipe file `20261210-pretraining-pt13-b.json`, separate run, not a retry) | PT13-B | 14 (7.0%) | 15 (10.2%) | 135 (67.5%) | 11 (12.1%) | **24.20** | 80.39 | Replicates B: -10.16 vs R0 (CI [-13.78,-6.57]); GSM calculator use 88/147 |
| 20261210-…-pt15-p1-a01 | SFT-only (R0's SFT768) on the saved PT10-P1 base (d12, 6480 pretraining steps) | R0, S4 | 28 (14.0%) | 47 (32.0%) | 145 (72.5%) | 12 (13.2%) | **32.91** | 98.02 | Longer d12 pretraining does not help: -1.44 vs R0 (CI [-4.75,+2.02]) |
| 20261210-…-pt15-p1r-a01 | Replicate of PT15-P1 (same recipe `20261210-pretraining-pt15-p1.json`, separate run) | PT15-P1 | 30 (15.0%) | 58 (39.5%) | 147 (73.5%) | 6 (6.6%) | **33.64** | 98.02 | Replicate: -0.72 vs R0 (CI [-4.26,+2.75]); P1 mean 33.28 |
| 20261210-…-pt15-f1-a01 | SFT-only (R0's SFT768) on the saved PT10-F1 base (worked-calculation FineMath upweighted) | R0, S4 | 49 (24.5%) | 48 (32.7%) | 145 (72.5%) | 14 (15.4%) | **36.26** | 80.39 | **Best recipe so far**: +1.90 vs R0 (CI [-1.57,+5.41]); arithmetic 49 vs 37 |
| 20261210-…-pt15-f1r-a01 | Replicate of PT15-F1 (same recipe `20261210-pretraining-pt15-f1.json`, separate run) | PT15-F1 | 56 (28.0%) | 52 (35.4%) | 142 (71.0%) | 11 (12.1%) | **36.62** | 80.39 | Replicate: +2.26 vs R0 (CI [-1.04,+5.66]); arithmetic 56 vs 37 (McNemar p=0.001); F1 mean 36.44 vs R0-recipe mean 32.97 |
| 20261210-…-pt16-a-a01 | F1 with worked-calculation dose 24 (FineMath 8 rest / 24 calc), full pipeline; bpb .8640 | F1 (mean 36.44) | 44 (22.0%) | 62 (42.2%) | 132 (66.0%) | 11 (12.1%) | **35.57** | 80.39 | -0.69 vs F1 (CI [-4.36,+2.89]); arithmetic did not rise (44 vs 49/56): no dose-response. finemath_calc reached epoch 2 (repeated pages, contrary to the plan's ~0.35-pass estimate) |
| 20261210-…-pt16-c-a01 | F1 data at d14, 4150 steps, full pipeline; bpb .8459 | F1 | 41 (20.5%) | 60 (40.8%) | 141 (70.5%) | 14 (15.4%) | **36.80** | 97.94 | +0.54 vs F1 (CI [-3.05,+4.14]); ties F1 at +18% of B |
| 20261210-…-pt16-d-a01 | F1 data at d12, 6480 steps, CodeParrot kept at F1's absolute tokens, full pipeline; bpb .8541 | F1 | 39 (19.5%) | 61 (41.5%) | 140 (70.0%) | 11 (12.1%) | **35.77** | 98.02 | -0.49 vs F1 (CI [-4.42,+3.37]); longer training no gain; finemath_calc reached epoch 2 |
| 20261210-…-pt16-f-a01 | F1 totals with FineMath worked word problems upweighted (wp 8 / calcx 8 / restx 16), full pipeline; bpb .8429 | F1 | 42 (21.0%) | 46 (31.3%) | 143 (71.5%) | 8 (8.8%) | **33.15** | 80.39 | -3.11 vs F1 (CI [-6.59,+0.46]); GSM8K not improved (46 vs 48/52): hypothesis not supported. finemath_wp reached epoch 2 |

**PT16 summary (2026-12-10):** none of the four F1 follow-ups beats F1 (36.26 / 36.62); all are within ~3 points of it
(training noise). Pattern seen in A, C and D (each p≈0.08-0.10, not significant alone): GSM8K up (60-62 vs 48/52),
arithmetic down (39-44 vs 49/56), final flat. Extra budget (bigger model C, longer training D) bought nothing measurable,
so F1 at 80.39% of B remains the recommended recipe. Val bpb is measured on each run's own mixture, so bpb is not
comparable across PT16 mixtures. The "FINAL SCORE" values 36.83/36.83/39.15/34.09 in sft.log are the 400-problem
in-SFT check, not official scores.

Attempt IDs above omit the `20261209-pretraining-` prefix (PT13, PT15, PT16: `20261210-pretraining-`). Paired comparisons (McNemar per task, bootstrap on the final score)
from `paired.py`; they ignore training noise (~3 points between identical runs).

### Diagnostics (read-only, not official scores, no training)

Jobs `diagall` 5252562 and `pt12calc` on Kuma; outputs in `~/cs433-llm/diag/` and `/scratch/amoussi/cs433-llm/diag/soups/`.
Scripts (`pt08_calc_probe.py`, `pt12_calc_oracle.py`, `soup.py`, `soups.sh`, `paired.py`) are kept outside the repo.

**Model soups** (uniform weight average of two SFT checkpoints of the R0 base, official evaluation, 90.77% of B):

| Soup | Arithmetic | GSM8K easy | Python math | MBPP easy | **Final** | Mean of its two ingredients |
| --- | --- | --- | --- | --- | --- | --- |
| R0 + S4 | 38 (19.0%) | 51 (34.7%) | 140 (70.0%) | 13 (14.3%) | **34.49** | 32.97 |
| S3 + S4 | 36 (18.0%) | 48 (32.7%) | 136 (68.0%) | 14 (15.4%) | **33.51** | 32.03 |
| S1 + S3 | 37 (18.5%) | 44 (29.9%) | 124 (62.0%) | 10 (11.0%) | **30.36** | 31.34 |

Each soup is within ~1.5 points of its ingredients' mean: no clear gain from averaging.

**Calculator use** (answers that open `<|python_start|>`, greedy re-generation):

| Model | Arithmetic: correct / calculator used | GSM8K easy: correct / calculator used |
| --- | --- | --- |
| R0 | 36 / 0 | 54 / 1 |
| S4 (gsm8k 2x) | 33 / 0 | 47 / 1 |
| S1 (8x) | 44 / 0 | 48 / 9 |
| S2 (16x) | 28 / 0 | 43 / 12 |
| S3 (32x) | 45 / 0 | 47 / 11 |
| PT12-C (d14) | 35 / 0 | 59 / 2 |
| PT12-W4 | 38 / 0 | 51 / 4 |
| PT12-W16 | 32 / 0 | 62 / 7 |
| PT13-A (no MetaMathQA) | 16 / 0 | 10 / 52 (6 correct) |
| PT13-A2 (replicate) | 14 / 0 | 18 / 55 (8 correct) |
| PT13-B (no MetaMathQA, GSM8K 8x) | 14 / 0 | 19 / 88 (16 correct) |
| PT13-B2 (replicate) | 13 / 0 | 14 / 88 (8 correct) |

**Forced-calculator oracle** (`<|python_start|>` injected as the first answer token; not an allowed inference change):

| Model | Arithmetic normal -> forced | GSM8K easy normal -> forced |
| --- | --- | --- |
| R0 | 36 -> **179/200** | 54 -> 45/147 |
| S3 | 45 -> **150/200** | 47 -> 27/147 |

The model completes calculator calls on arithmetic correctly but never decides to open one; forcing a call as the very first
token hurts word problems, which need reasoning first.

**What the model writes instead** (R0 outputs):
- Arithmetic, `What is 50 minus 11?`: "To find 50 minus 11, we need to follow the order of operations, which is often remembered
  by the acronym PEMDAS..." -> wrong (chat style, no calculator).
- GSM8K: "16 * $0.03 = $3.2 ... $12.48 - $3.2 = $9.2" -> computed in the text, no calculator, wrong (MetaMathQA style).

**PT13 result (2026-12-10):** removing MetaMathQA is the first intervention with a clear, replicated effect, and it is
negative: four runs all at 24.2-24.9 (R0 34.36), math collapses (arithmetic ~15/200, GSM8K 8-19/147) while code is unchanged.
It confirms that MetaMathQA suppressed calculator use on GSM problems (1 -> 52-88/147), but MetaMathQA also carries most of
the math skill, and calculator use alone does not produce correct answers. Arithmetic calculator use stays 0/200.

**Original hypothesis behind PT13** (interpretation, partly refuted by PT13): GSM8K is the only SFT source with calculator calls (0.43% of SFT positions). MetaMathQA is
GSM-only in our mixture (adapter default `gsm_only=True`): GPT-3.5-written GSM-style solutions that always compute inline, at
9.19% of positions, ~20x more. Next: PT13 = R0 SFT recipe without MetaMathQA (one-pass check done: control768 uses ~69% of each source).
TinyGSM (29% of positions) is not removed: its adapter renders every row in the `python_math` evaluation format
(`solution()` code answer), so it trains the best-scoring task and does not teach inline hand computation in plain answers.

**R0 failure taxonomy** (2026-12-10; official outputs for code, greedy re-generation for math text; diagnostic only):
- Arithmetic (37/200 official): 3-digit plus/minus 0/68; subtraction with a negative result 0/24; 2-digit plus 10/39,
  minus 6/37, times 12/43; small parenthesized expressions 9/13. Most wrong 3-digit sums are within 20% of the answer
  (digit/carry slips); some answers switch operation (e.g. "126 plus 390 ... multiplied ... 5040").
- GSM8K easy (54/147 in re-generation): 81 wrong final answers (plan or arithmetic errors), 12 without a final-answer marker.
- MBPP easy: 72 of 77 failures define the correct function name and run but fail the tests; 5 syntax/no code.
- Python math: 63 of 65 failures have the right `solution()` but compute the wrong value; 2 syntax.
- No format/extraction bucket worth targeting: the failures are capability (multi-digit arithmetic, reasoning, code logic).

**F1 failure diagnosis** (2026-12-10; diagnostic only):
- Calculator use unchanged (arithmetic 0/200, GSM8K 1-4/147): F1's gain is hand arithmetic.
- 3-digit addition/subtraction: many wrong answers have a wrong units digit (no carry needed) or the wrong length, i.e.
  magnitude guessing rather than digit-wise computation. The fixed tokenizer splits numbers into 1-2 digit chunks from the
  left (`126` -> `12|6`), so operand digits do not align by place value (cf. Singh & Strouse 2024, Tokenization counts).
- GSM8K: wrong inline calculations fall from 29% (R0) to 24% / 19% (F1 / F1r), but accuracy is flat: failures without
  any arithmetic slip rise from 49 to 58 / 65. GSM8K is now limited mainly by planning, not arithmetic.
- Correct answer written then overwritten: rare (arithmetic 3-4, GSM8K 13-16 wrong answers).
- Answer style varies between SFT runs of the same base (PEMDAS template in 63 vs 129 of 200 arithmetic answers) without
  tracking accuracy (F1r has more PEMDAS answers and more correct ones).
- Pretraining data: F1 read each worked-calculation page at most once (finemath_calc epoch 1); the pool has 844,989 pages /
  6.64B characters (~1.7-1.9B tokens, estimated), of which F1 used ~0.62B. CodeParrot was read 3 times (epoch 3).

**PT16 word-problem filter check** (2,000-page FineMath-4+ sample from the public datasets API; `scripts/pt16_math_filter.py`):
a page qualifies if a question cue ("how many", "how much", ...) has >= 2 numbers in the preceding 300 characters and a
worked calculation in the following 600. Keeps 3.2% of pages / 5.2% of text; 9 of 10 hand-checked pages were worked word
problems (a looser first rule had ~4/8 precision and was discarded). 56 of its 65 pages also satisfy the F1 rule.
Capacity audit (F1 log): FineWeb, finemath_rest and finemath_calc stay in their first pass (finemath_calc ~0.35 pass);
CodeParrot ~3 passes, so PT16 does not oversample code (code selection deprioritized for that reason).

**PT17 calculator reachability under RL sampling** (2026-12-10, Slurm 5267204, `pt17_calc_reach.py`, diagnostic only;
greedy accuracies reproduce the official counts: R0 37/53, F1 49/48, PT16-A 44/62 on arithmetic/GSM8K):

| Model | Subset | p(`<|python_start|>`) at 1st answer token / in top-50 | Best answer position in top-50 / top-5 | Calc samples (T=1, top-50, x16) | Accuracy with / without calc |
|---|---|---|---|---|---|
| R0 | arithmetic | 2.9e-10 / 0 of 200 | 173 / 12 | 8/3200 (0.2%) | 0/8 vs 7.4% |
| F1 | arithmetic | 1.1e-8 / 0 of 200 | 197 / 33 | 6/3200 (0.2%) | 1/6 vs 11.7% |
| A | arithmetic | 8.7e-10 / 0 of 200 | 194 / 32 | 11/3200 (0.3%) | 1/11 vs 11.4% |
| R0 | GSM8K | 1.9e-8 / 0 of 147 | 146 / 141 | 225/2352 (9.6%) | 8.0% vs 22.2% |
| F1 | GSM8K | 2.6e-8 / 0 of 147 | 147 / 144 | 208/2352 (8.8%) | 12.0% vs 21.9% |
| A | GSM8K | 1.0e-8 / 0 of 147 | 147 / 140 | 202/2352 (8.6%) | 9.4% vs 25.4% |

Observations: the calculator is never in the top 50 at the first answer token (the position where forcing it gives ~90% on
arithmetic), so top-k 50 sampling cannot open it there. Mid-answer it is reachable but rare on arithmetic (0.2-0.3% of
samples) and not more accurate. On GSM8K ~9% of samples call it, with LOWER pooled accuracy (8-12% vs 22-25%).
Within-problem check (problems with both calculator and non-calculator samples; mean accuracy difference calc - no calc):
GSM8K R0 -12.2 (99 problems), F1 -6.8 (94), A -12.3 (95); arithmetic R0 -15.8 (8), F1 +3.3 (6), A -4.0 (10; too few
problems to conclude). So the GSM8K penalty is not only a harder-problem effect.
Interpretation: RL with the fixed GSM8K problems/rewards has no positive signal for the
calculator but a negative one on GSM8K; consistent with Vikhyat's math RL calculator fraction falling 5.5% -> 0.8%
(`experiments/records/20261205-vagrawal-rl-collapse-01-diagnostic-a02/metrics/fixed_probes.json`).

**Packing waste audit** (2026-12-10; from `dataloader_state_dict` encoded vs packed tokens in each base checkpoint's metadata;
read counts include the ~1000-document prefetch buffer, negligible at this scale). The original best-fit packing
(`nanochat/dataloader.py`) crops a document to fill a row and discards the rest; documents longer than a row are only ever
used through such crops. Share of read tokens never trained on:

| Run | FineWeb | FineMath rest | FineMath calc | CodeParrot |
|---|---|---|---|---|
| R0 | 34.1% | 55.4% (all FineMath) | — | 82.4% (epoch 3) |
| F1 | 34.1% | 51.5% | **70.3%** | **82.4%** (epoch 3) |
| PT16-A / C / D | 34.1% | 51.6 / 51.5 / 51.6% | 70.3% (epoch 2 / 1 / 2) | 82.4% |
| PT16-F | 34.1% | 51.6% | 68.9% (wp 71.9%) | 82.4% |

Observation: F1's model saw mostly the beginnings of worked-calculation pages and of code files; CodeParrot's 3 passes
repeat the same file beginnings. This also explains why PT16-A/D reached finemath_calc epoch 2 (my ~0.35-pass estimate
counted trained tokens only). **PT18-PACK** (`configs/experiments/20261210-pretraining-pt18-pack.json`, not yet run):
F1 recipe + `--keep-doc-tails=1` (long documents split into row-sized pieces, cropped remainders kept; text unchanged,
validation packing unchanged). Tests: `tests/test_pack_keep_tails.py` (98.7% vs 38.6% of document tokens reach rows on
toy data).

**PT19 SFT-only follow-ups on the saved PT10-F1 base** (built 2026-12-10, not yet run; each changes one thing vs PT15-F1):
- E1 `20261210-pretraining-pt19-e1-mbpp16.json`: mbpp_full:16 (was 2; MBPP is ~0.024% of SFT positions). Target MBPP.
- E2 `20261210-pretraining-pt19-e2-arith.json`: + metamathqa_arith:2, MetaMathQA answers with >= 1 program-verified correct
  multi-digit calculation and no wrong one (`scripts/pt19_sft_arith_filter.py`, tests `tests/test_pt19_sft_arith_filter.py`;
  keeps 79/309 = 25.6% of GSM-derived rows, 21.2% of their text, on a public-API sample; 0 false "wrong" flags after fixes).
  SFT data rebuilt with `configs/data/20261210-pt19-sft-arith.json`. Target arithmetic.
- E3 `20261210-pretraining-pt19-e3-curve.json`: --save-every=128 + official evaluation at steps 128-640 (diagnostic) and 768
  (third F1 SFT replicate). Target: best SFT step per task.

## Handoff

- Known: R0 is the best completed final score on this branch (34.36); noise ~3 points; d14 is the best base by bpb.
- Inconclusive: whether d14 improves the final score; whether the calculator decision can be taught (PT12, diagnostics).
- Next: PT13 (SFT without MetaMathQA); SFT follow-ups for P1/F1 if budget allows.
- Blockers / missing: records not yet exported; independent review pending.
