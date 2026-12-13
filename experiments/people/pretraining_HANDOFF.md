# Pretraining track (amoussi): full session handoff

Last updated: 2026-12-10, late evening. **Start here in a new session:** read this file first. Then read
`experiments/people/pretraining.md` (the results tables) and `AGENTS.md`.
Status of every result below: **personal exploration, not reviewed by a teammate**. Never write "verified".

---

## 0. Where we left off (read this first)

| Item | State on 2026-12-10, end of session |
|---|---|
| **PT18-PACK** (`20261210-pretraining-pt18-pack-a01`) | **Submitted by the user, running** from `~/cs433-llm/repo` at commit `9b1eaec`. Full pipeline, about 9 h. **Do not `git pull` in `~/cs433-llm/repo` until it ends.** |
| **PT19 E1 / E2 / E3** (SFT-only on the saved F1 base) | **Built, not committed, not submitted.** Recipes pass `scripts.experiments plan`; tests pass. Launch them from a second clone, `~/cs433-llm/repo2` (commands in §9). |
| Best recipe | **F1** = PT10-F1 base + R0's SFT768: 36.26 / 36.62 (mean 36.44) at 80.39% of B. |
| Target | The professor says the final score is the most important part of the grade. Another group reported just above 40%. We need about +3.6 points over F1. |
| Uncommitted files | `experiments/people/pretraining.md` (modified), `scripts/pt19_sft_arith_filter.py`, `tests/test_pt19_sft_arith_filter.py`, `configs/data/20261210-pt19-sft-arith.json`, `configs/experiments/20261210-pretraining-pt19-{e1-mbpp16,e2-arith,e3-curve}.json`, and this file. |

**Next actions, in order:**
1. User: commit and push the PT19 files (and this file), clone `repo2` on Kuma, and submit E1/E2/E3 (§9).
2. About 15 min after PT18 starts, check `Document tails: kept (PACK)` in `logs/pretrain.log`. Also check that the `epoch:` counters stay at 1 (CodeParrot included) for most of the run.
3. When the jobs end, collect the official scores and per-task counts (§9 commands). Run `paired.py` against F1 / F1r / R0, and fill the rows in `pretraining.md`.
4. If PACK helps: run a PACK replicate. Then try PACK combined with a stricter selection of calculation pages (program-verified equations; procedure words such as "carry", "borrow", "place value").
5. If an SFT change helps: replicate it, then stack it with the best base.
6. Final submission: rebuild the chosen recipe from scratch with `runs/experiment.sh` (it exists for F1; update it if the recipe changes). Evaluate the packaged model with defaults, export the records, and write the report.

---

## 1. Rules for working with me (the user)

- **No git writes by Claude.** Claude never branches, stages, commits or pushes; the user does. Claude gives the exact commands.
- Explain **step by step, in simple words**. Separate facts from interpretation. Never invent or guess results; mark missing evidence "unknown".
- Results are labelled **"personal exploration"**, never "verified".
- I own the **pretraining track**, and since 2026-12-09 I also run SFT integration experiments (solo; don't tell me to "ask the team").
- I usually type commands in **PowerShell** on the laptop. Bash loops must be run **on Kuma**, not in PowerShell. For bash on the laptop, use Git Bash.
- Kuma user: **amoussi** (`ssh amoussi@kuma.hpc.epfl.ch`, EPFL network or VPN).

**Project rules that constrain ideas** (README §8, AGENTS.md, TA rulings):
- No synthetic or generated data. No program rewriting source text. Filters may only *select* rows. Repetition and reweighting of catalog data are allowed.
- **Protected files, never edit:** `scripts/{evaluate,prepare_data,tok_train,chat_rl}.py`, `solvers/default.py`, `nanochat/{compute,inference,engine,execution,datapipe,tokenizer,optim,rl}.py`, `nanochat/rl_exclude.json`, `tasks/eval_suite.py`, `data/val/`, and the six catalog task adapters (gsm8k, mbpp, tinygsm, metamath, magicoder, smoltalk).
- Not protected (we changed them): `nanochat/dataloader.py`, `nanochat/compute_mixture.py`, `scripts/base_train.py`, `scripts/chat_sft.py`.
- Tokenizer is fixed (default `tok_train` on 4 FineWeb shards). Hash `a0ad5a…` is identical across all our runs and Vikhyat's.
- Budget: B = 3e18 FLOPs. The 5% tolerance is for measurement noise only.
- Choosing a checkpoint on the validation suite is allowed by the rules (this is why E3 is legitimate). Training on validation problems is not.
- **TA rulings (Giacomo, 2026-12-10; full text in §6):**
  - Converting inline computations into calculator calls: **forbidden**.
  - Fixing GSM8K calculator outputs (25 vs 25.0, 12.450000000000001): a **real bug, but don't fix it yourselves**; wait for a staff announcement.
  - MetaMathQA `gsm_only=False` (MATH rows): **forbidden**.
  - The **professor overrode the TA on grading: the score matters most.**

---

## 2. Environment, paths and how to read results

- **Laptop repo:** `C:\Users\hello\CS433-project-build-your-own-llm`.
  - Branch `pretraining/pt08-depth-anneal`, created from Vikhyat's `origin/handoff/sft-control-and-results-20261208`.
  - Its upstream points to *his* branch, so **always push with `git push -u origin pretraining/pt08-depth-anneal`**.
  - Older laptop work is in `git stash` ("laptop work before switching to v2"). Older PT01–PT06 work is on branch `pretraining/pt-experiments`.
- **Scripts outside the repo:** `C:\Users\hello\nanochat-preproc\`.
  - `paired.py`: McNemar per task and paired bootstrap on the final score. Also copied to Kuma `~/paired.py`.
  - `pt08_calc_probe.py`, `pt12_calc_oracle.py`, `soup.py`, `soups.sh`, `diag_all.sh`, `pt17_calc_reach.py`, `pt17_diag.sh`.
  - The older handoff, `HANDOFF.md` (PP01–PT12 era), is also there.
- **Kuma:**
  - Code: `~/cs433-llm/repo`, plus `~/cs433-llm/repo2` for parallel jobs (to create, §9).
  - Attempts: `/scratch/amoussi/cs433-llm/attempts/<attempt-id>/`, with `logs/*.log`, `metrics/final.json`, `metrics/final_outputs.jsonl` and `base/base_checkpoints/...`.
  - Slurm logs: `~/cs433-llm/slurm/<name>-<jobid>.out`.
  - Diagnostic outputs: `~/cs433-llm/diag/` (pt17 jsonl here); soups in `/scratch/amoussi/cs433-llm/diag/soups/`.
  - Scratch deletes files older than about 30 days (and can clean at 80% occupancy). Each full attempt is about 54 GB.
- **sbatch:** always `--account=cs-433 --partition=l40s --qos=academic --gres=gpu:1`. The wrapper `runs/kuma_recipe.sbatch <recipe> <attempt-id> <attempts-dir>` sets these. Use `--time=12:00:00` for full pipelines, about `03:00:00` for SFT-only runs.
- **Recorder:** `python -m scripts.experiments plan|run`; recipes live in `configs/experiments/`. **It refuses a dirty working tree.** Never reuse an attempt ID.
- **Reading scores:**
  - The **official score is in `metrics/final.json`** (`summary.final_score`, `summary.subsets[*].accuracy`, as fractions; multiply by 100 once). It is also the **last** FINAL SCORE block of the Slurm `.out`.
  - **Trap (my mistake on 2026-12-10):** `grep "FINAL SCORE" logs/*.log | tail -1` returns the **400-problem in-SFT check** from `sft.log` (`--val-max-problems=400`), not the official 638-problem score. That gave a fake "39.15" for PT16-D (official 35.77).
- Final score = mean of the 4 task accuracies:

  | Task | n | Points per problem |
  |---|---|---|
  | arithmetic | 200 | 0.125 |
  | gsm8k_easy | 147 | 0.17 |
  | python_math | 200 | 0.125 |
  | mbpp_easy | 91 | **0.275** |

- **Noise:** identical recipe and seed differ by about **3 points** (R0 34.36 vs PT09-S4 31.57: GPU nondeterminism). Compare recipes on the mean of 2 runs; single-run differences under about 3 points are noise. Re-evaluating one checkpoint is not a training replicate.
- **Val bpb** is measured on each run's own mixture, so it is **not comparable across runs with different mixtures**. Lower bpb did not reliably give a higher final score.

---

## 3. Chronological history (everything tried)

### Phase 0: preprocessing (PP01–PP03), late Nov 2026, data-track work, all closed
- PP01, rule-based FineWeb cleaning: negative (manual review 5–11/30 low-quality vs 20 required); not trained.
- PP02, keyword math/code relevance: not run (only 0.7% of tokens strongly relevant).
- PP03, FineWeb-Edu classifier top 50%: closed (check (c) failed, 16/30 informative).
- Team baseline a02 (RunPod): 6.93. Kuma control: 5.06.

### Phase 1: PT01–PT06 (Dec 2–3), baseline-scale pretraining on FineWeb only (branch `pretraining/pt-experiments`)

| Run | What changed | bpb | Final | Takeaway |
|---|---|---|---|---|
| PT01 | d14 | .9637 | 9.45 | |
| PT02B | d16 | .9626 | 10.76 | |
| PT02A | d12, 3.83B tokens | — | — | Failed (scratch write error) |
| PT03 | sqrt cooldown | — | — | No effect |
| PT04 | grad clip | — | — | No effect |
| PT05A | WD x1.55 | — | 7.84 | Automatic LR/WD already fine |
| PT05B | LR x1.25 | — | 9.11 | Automatic LR/WD already fine |
| PT06 | d14 budget curve | — | 6.91 at 50%, 9.62 at 70%, 9.45 at 100% | **~30% of B can be freed for SFT** |

PT07 (batch size; d14 on Vikhyat's mixture) was only proposed; it became PT08.

### Phase 2: on Vikhyat's 'both' recipe (d12, 70% B pretraining web/math/code 40/20/10 + coverage-first SFT768, 80.39% B)
Vikhyat's reference: 32.15% (best observed 33.75%). All per-task numbers are in `pretraining.md`. Summary:

| ID | What | Final | Takeaway |
|---|---|---|---|
| PT08-R0 | Rebuild of 'both' | **34.36** | Reference; reproduces Vikhyat |
| PT08-R1 | MobileLLM deep-thin 24x576 | 31.12 | not better |
| PT08-R2 | SmolLM2-style data annealing | 30.78 | not better |
| PT08-R3 | R1 + R2 | 33.41 | noise |
| PT09-S1/S2/S3 | SFT-only from R0 base, GSM8K dose 8x/16x/32x | 30.19 / 31.25 / 32.48 | no dose effect (S1-a01 failed at submit; a02 is the real run) |
| PT09-S4 | R0 recipe repeated | 31.57 | **noise reference: −2.79 vs identical R0** |
| PT10-P1 | d12, 6480 steps, pretraining only | bpb .8372 | SFT later in PT15-P1 |
| PT10-P2 | d14, 4150 steps | bpb .8336 (best bpb) | base for PT12 |
| PT10-P3 | d16, 2715 steps | bpb .8432 | undertrained, dropped |
| **PT10-F1** | **FineMath split by `scripts/pt10_math_filter.py`** (>= 2 worked calculations → `finemath_calc`, the rest → `finemath_rest`); mixture fineweb 14 / rest 16 / calc 16 / codeparrot 24 (`configs/mixtures/20261209-pt10-f1.json`) | bpb .8577 | **the winning base** |
| PT11 | Educational CodeParrot filter (model-scored) | — | proposed only, **never run** |
| PT12-C | P2 d14 base + control SFT | 33.39 | d14 not better |
| PT12-W4 / W16 | 4x / 16x loss weight on supervised `<\|python_start\|>` (`scripts/pt12_tool_loss.py`, `--tool-start-weight`) | 32.00 / 34.81 | no effect on calculator use |
| PT13-A / A2 | SFT without MetaMathQA | 24.18 / 24.33 | **−10 points, replicated**; GSM calculator use 1 → 52–55/147 |
| PT13-B / B2 | Without MetaMathQA, GSM8K 8x | 24.85 / 24.20 | calculator use 88/147, still wrong answers |
| PT14 | Calculator-output normalization, etc. | — | proposed only; PT14-A became TA question 2 (refused). Never run. |
| PT15-P1 / P1r | R0 SFT on the P1 base | 32.91 / 33.64 | longer d12 pretraining doesn't help |
| **PT15-F1 / F1r** | **R0 SFT on the F1 base** | **36.26 / 36.62** | **best; gain is arithmetic 49/56 vs 37 (McNemar p=0.001 for F1r)** |

Note: **F1 and F1r share ONE pretraining run** (PT10-F1); only the SFT was repeated. F1 has no pretraining replicate.

### Phase 3: PT16, F1 follow-ups (commit `1943b02`, full pipelines, all COMPLETED)

| Run | Change vs F1 | Budget | Arith | GSM8K | PyMath | MBPP | Final |
|---|---|---|---|---|---|---|---|
| F1 / F1r | — | 80.39 | 49 / 56 | 48 / 52 | 145 / 142 | 14 / 11 | 36.26 / 36.62 |
| A | worked-calculation dose 24 (FineMath 8 rest / 24 calc) | 80.39 | 44 | **62** | 132 | 11 | 35.57 |
| C | F1 data at d14, 4150 steps | 97.94 | 41 | **60** | 141 | 14 | 36.80 |
| D | d12, 6480 steps, CodeParrot capped at F1's absolute tokens | 98.02 | 39 | **61** | 140 | 11 | 35.77 |
| F | worked word problems upweighted (`scripts/pt16_math_filter.py`: wp 8 / calcx 8 / restx 16) | 80.39 | 42 | 46 | 143 | 8 | 33.15 |

Findings:
- None beats F1.
- C and D: about 18% more budget for nothing.
- A did not raise arithmetic. Contrary to my estimate of about 0.35 of a pass, **finemath_calc reached epoch 2**, so A tested "repeat calculation pages", not "more new pages".
- F, the only run designed for GSM8K, did **not** improve it.
- **Pattern in A, C and D:** GSM8K up (60–62 vs 48–52) and arithmetic down (39–44 vs 49–56); each p≈0.08–0.10. Three agreeing pretraining runs make the GSM8K gain "likely real". Because F1 has only one pretraining run, its 48–52 on GSM8K may itself be unlucky.
- Suggested but **not run:** an SFT replicate on PT16-A's base to check that GSM8K≈62 holds (about 45 min).

### Phase 4: calculator line of work (closed)
Earlier diagnostics (see `pretraining.md`, "Diagnostics"):
- The SFT model opens the calculator on **0/200 arithmetic** problems in every model.
- **Forcing `<|python_start|>` as the first answer token: R0 36 → 179/200, S3 45 → 150/200.** Forcing it hurts GSM8K (54 → 45).
- GSM8K is the only SFT source with calculator calls: 0.43% of SFT positions. MetaMathQA (9.19% of positions) always computes inline.

**PT17, calculator reachability under RL sampling** (Slurm 5267204; `pt17_calc_reach.py`; models R0, F1, PT16-A; greedy reproduces the official counts):
- At the first answer token, p(`<|python_start|>`) is about 1e-8 to 1e-10 and in the **top-50 for 0/200** problems.
  - RL samples with T=1.0, top_k=50 (`nanochat/rl.py`), so it can **never** try the calculator where it helps.
- Mid-answer on arithmetic: the calculator is opened in 0.2–0.3% of 3200 samples, and those samples are not more accurate.
- On GSM8K, about 9% of samples open it, with **lower** accuracy: 8–12% vs 22–25%.
  - Within-problem difference (same problem): R0 −12.2 (99 problems), F1 −6.8 (94), A −12.3 (95). So it is not a difficulty effect.
  - Arithmetic within-problem: too few problems (6–10) to conclude.
- This agrees with Vikhyat's RL diagnostic (`experiments/records/20261205-vagrawal-rl-collapse-01-diagnostic-a02/metrics/fixed_probes.json`): math RL calculator use fell from 5.5% to 0.8%.
- **Conclusion:** within the rules, neither SFT reweighting/loss weighting (PT09, PT12) nor RL (GSM8K-only problems, top-50) can teach the calculator. The data fixes were refused by the TA.
  - Only exception: if staff fix GSM8K's calculator outputs, rerun F1's SFT on the corrected data.
- Access check: `/scratch/vagrawal` is private (`drwxr-x---`), so we cannot read his RL checkpoints. `/work/cs-433` is the course-wide share; he did not use it. We don't need it: his metrics are in our repo.

### Phase 5: packing waste (found 2026-12-10, from another AI's hypothesis H2)
- `nanochat/dataloader.py` best-fit packing: when no document fits the rest of a 1024-token row, it crops the shortest document and **discards the remainder**. Documents longer than a row are only ever used through such crops.
- Our runs use `--mixture-unit=packed` (source-homogeneous rows; the counters measure trained tokens), so the other AI's "mixture counters are wrong" point **does not apply** to us. The waste does.
- Measured from `dataloader_state_dict` (encoded vs packed tokens) in each base checkpoint's metadata:

| Run | FineWeb | FineMath rest | FineMath calc | CodeParrot |
|---|---|---|---|---|
| R0 | 34.1% | 55.4% (all FineMath) | — | 82.4% (epoch 3) |
| F1 | 34.1% | 51.5% | **70.3%** (read 2.090B, trained 0.620B) | **82.4%** (read 5.277B, trained 0.930B, epoch 3) |
| PT16-A / C / D | 34.1% | 51.6 / 51.5 / 51.6% | 70.3% (epoch 2 / 1 / 2) | 82.4% (C: epoch 2) |
| PT16-F | 34.1% | 51.6% | calcx 68.9%, wp 71.9% (epoch 2) | 82.4% |

- Interpretation: F1's worked-calculation pages (average about 7,900 chars, roughly 2,000 tokens, longer than a row) were mostly seen as **beginnings** (the problem statement), not the worked calculations. CodeParrot's 3 "epochs" are the same file beginnings 3 times; function bodies are lost. This also explains epoch 2 in A, D and F.
- **PT18-PACK fix** (commit `9b1eaec`):
  - New flag `--keep-doc-tails=1` (default 0, so all old recipes are unchanged). It requires `--mixture-unit=packed`. The validation loader is unchanged, so bpb stays comparable to F1.
  - Long documents are cut into row-sized pieces (each continuation piece starts with BOS), and cropped remainders go back into the buffer. Text and tokenizer are unchanged.
  - Files: `nanochat/dataloader.py` (`keep_tails` in `tokenizing_distributed_data_loader_with_state_bos_bestfit`), `nanochat/compute_mixture.py` (passes it through), `scripts/base_train.py` (flag; prints `Document tails: kept (PACK)`).
  - Tests: `tests/test_pack_keep_tails.py` (5 tests; toy coverage 98.7% vs 38.6%).
  - Recipe: `configs/experiments/20261210-pretraining-pt18-pack.json`, identical to F1 (mixture 14/16/16/24, d12, 5176 steps, SFT768, 80.39% B) plus the flag. No extra FLOPs.
  - **Confound to remember:** PACK reads each source more slowly, so CodeParrot should no longer repeat and calc pages stay at 1 pass. PACK changes "how much of each document" *and* "how much repetition" together.

### Phase 6: PT19, SFT-only experiments on the saved PT10-F1 base (built, not yet run)
Each is a copy of `configs/experiments/20261210-pretraining-pt15-f1.json` (imports the F1 base by sha256) with one change:
- **E1** `20261210-pretraining-pt19-e1-mbpp16.json`: `mbpp_full:16` (was 2). MBPP is 446 training problems, about 0.024% of SFT positions. Target: MBPP, worth 0.275 points per problem.
  - Risk: the GSM8K dose (PT09) did nothing.
- **E2** `20261210-pretraining-pt19-e2-arith.json`: adds the source `metamathqa_arith:2`.
  - Selected MetaMathQA rows: the assistant text has >= 1 **program-verified correct multi-digit calculation** and no wrong one.
  - Filter: `scripts/pt19_sft_arith_filter.py:multidigit_arith`. Multi-digit means add/sub with an operand or result >= 100, or mult with >= 2 operands >= 10. An operator / one-letter-variable left-context check skips algebra.
  - Tests: `tests/test_pt19_sft_arith_filter.py`, 6 tests.
  - On a 309-row public datasets-server sample it keeps 79 rows (25.6%; 21.2% of text), with 0 false "wrong" flags after the fixes. The first versions mis-parsed "40,000", unit words and algebra such as "= 4x".
  - Its data-sft stage rebuilds SFT data with `configs/data/20261210-pt19-sft-arith.json` (the full-catalog config plus `metamathqa_arith`, `data_flops 0`).
  - **Check after the run:** in `data-sft.log`, the six original fingerprints must match R0's (e.g. metamathqa_full `bfe4304281d2`), and metamathqa_arith should have about 60k rows.
  - The dose of 2 extra copies was chosen, not swept.
- **E3** `20261210-pretraining-pt19-e3-curve.json`: `--save-every=128`, with an official evaluation at steps 128, 256, 384, 512 and 640 (`metrics/stepN.json`, `stepN_outputs.jsonl`) plus the final 768.
  - Gives the best step per task, and a **3rd SFT replicate of F1** at 768.
  - Caveat: choosing the best of 6 evaluations is optimistic, so replicate any non-768 step before adopting it.
  - Motivation: Vikhyat's 1109-step SFT gave no gain and MBPP fell from 13 to 9.

---

## 4. What we know (facts) vs what we think (interpretation)

**Facts**
- F1 (36.44 mean) beats the R0 recipe (32.97 mean) by +3.5. The gain is arithmetic.
- About ten variants since then (mixtures, d14, longer training, dose, word problems, soups, SFT dose/weights) all land within about 3 points of F1 or lower.
- Removing MetaMathQA costs about 10 points (replicated 4 times). MetaMathQA carries most of the math skill.
- The calculator is unreachable for RL at the first answer token, and penalised on GSM8K.
- Pretraining packing discarded 70% of read worked-calculation tokens and 82% of read CodeParrot tokens in F1.
- R0 failure taxonomy:
  - Arithmetic: 3-digit add/sub 0/68; negative results 0/24.
  - MBPP: 72 of 77 failures run but fail the tests (logic, not format).
  - Python math: 63/65 failures are the right function with a wrong value.
  - No format/extraction bucket worth targeting.
- F1 diagnosis:
  - Wrong units digit even when no carry is needed, and wrong answer length (magnitude guessing).
  - The tokenizer splits numbers into 1–2 digit chunks from the left, so digits are not aligned by place value.
  - GSM8K slips fall (29% → 24/19%), but failures with no arithmetic slip rise, so GSM8K is planning-limited.

**Interpretations (unproven)**
- The F1 gain may be limited by packing (the model saw mostly page beginnings). PACK tests this.
- A/C/D trade arithmetic for GSM8K. The cause is unknown; A and D re-read calc pages, C did not.
- MBPP may be under-supervised (0.024% of SFT) and harmed by code-file cropping in pretraining.

---

## 5. Already tried by Vikhyat (do not repeat; see `experiments/SUMMARY.md`)
- Coverage768 SFT control: 32.15.
- 1109-step SFT: no gain.
- Complete / diverse / moderate Magicoder selections and whole-fit SFT truncation variants: no gain (complete Magicoder768 32.44 vs 32.15).
- More MetaMath/Magicoder: 31.15.
- SFT `init_lr_frac` 0.4: 28.78.
- Native RL:

  | Run | Score |
  |---|---|
  | math10 | 31.71 |
  | hybrid10 | 32.20 |
  | math50 | collapsed, 5.35 |
  | hybrid50 | 27.63 |

  The MBPP reward rose through a shortcut (returning the visible test answer).
- Python-contract audit and Magicoder selection: no gain.
- Several PT mixtures: all within noise.

---

## 6. External input received

**TA email (Giacomo, reply to Sara, 2026-12-10)**
- On performance: no numeric expectation; report findings and ablations consistently.
- Suggestion: understand *why* tool calling fails. Measure the frequency and probability of `<|python_start|>` before and after RL; consider RL rollout temperature (a token that is never sampled cannot be promoted).
  - We answered this with PT17 plus Vikhyat's `fixed_probes.json`.
- Q1, convert computations to calculator calls: forbidden.
- Q2, GSM8K float outputs: a real inconsistency, raised to staff; don't fix it yourselves; watch for an announcement.
- Q3, MetaMathQA MATH rows: forbidden.

**Professor (asked by the user, 2026-12-10):** performance has the highest weight in the grade. Another group got just above 40%.

**Another AI's suggestions (2026-12-10) and their status**

| Proposal | Status |
|---|---|
| H2, packing waste | **Confirmed and measured**; PT18-PACK running |
| SFT-side truncation (`render_conversation(max_tokens=row_capacity)` can cut long answers) | Vikhyat tested complete-only / whole-fit Magicoder: no gain. **Not measured for MetaMathQA/TinyGSM in our runs** (possible gap) |
| "Mixture counters counted before cropping" | Does not apply (we use `--mixture-unit=packed`) |
| H1, arithmetic heuristics (carry/borrow) | Partly analysed (units-digit errors even without carry). A carry/borrow error table would help the report, not the score |
| H3, poor code supervision | Addressed by E1 (MBPP 16x) and indirectly by PACK |
| H4, difficulty mismatch | **Not tested** |
| pass@k on MBPP | Not done (cheap diagnostic, little score value) |
| RHO-loss / reference-model selection | Not done (heavy: score billions of tokens) |
| Equation survival rate after packing | Not computed directly; the token-level waste above is a proxy |

---

## 7. Possibly overlooked / open questions (check these later)
1. **F1 has no pretraining replicate.** F1/F1r share one base. A second PT10-F1 pretraining run would show how much of the +3.5 is base luck. PT16-A/C/D suggest F1-style data usually gives GSM8K≈60.
2. **PT16-A SFT replicate** (about 45 min) was suggested but not run.
3. **SFT packing waste and truncation in our own runs** were never measured per source (conversations cut by `row_capacity`, lost final answers). The pretraining audit only covers pretraining.
4. **PACK confound:** less repetition plus whole documents together. If PACK helps, a crop-only or repeat-only control would separate the two (costly, about 9 h).
5. The **E2 dose** (2 extra copies) and **E1 dose** (16x) are single points, not sweeps.
6. **GSM8K calculator-output bug:** if staff announce a fix, rerun F1's SFT. The calculator analysis might change.
7. **Exploration compute total** is not yet summed (each record has its ledger). Records are not exported to Git; independent review is pending.
8. `experiments/SUMMARY.md` and the shared index have not been updated with PT08–PT19.
9. The `pretraining.md` "Handoff" section at its bottom is stale (it still says R0 is best and PT13 is next); this file supersedes it.
10. Tokenizer digit chunking is a likely root cause of the arithmetic errors, but the tokenizer is fixed by the rules. Nothing to do except mention it in the report.
11. Scratch retention: attempts are about 54 GB each and auto-delete after about 30 days. Keep the F1 lineage (`pt10-f1-a01`, `pt15-f1*-a01`) and the final candidate until grading ends.

---

## 8. Summary paragraph (for the report)

Our current best model, F1, is a 12-layer transformer (about 110M parameters) trained from scratch with 80.4% of the 3e18
FLOP budget: 5,176 pretraining steps on FineWeb, FineMath and CodeParrot, then 768 SFT steps on all six catalog
post-training sources. The only difference from the team reference is pretraining data selection. A rule-based filter
splits FineMath into pages with at least two worked calculations and the rest, and gives the former a larger share.
F1 scores 36.26% and 36.62% (mean 36.44%) vs 32.97% for the reference. The gain is mainly arithmetic: 49–56/200 vs 37.
Performance has since plateaued. A larger model, longer pretraining, longer SFT, other mixtures, RL and weight averaging
all land within the ±3-point run-to-run noise. The weakest tasks are bare arithmetic (3-digit add/sub almost never
correct; the model guesses magnitudes) and MBPP (about 13%). Forcing the calculator raises arithmetic from about 20% to
90%, but within the rules it cannot be learned: GSM8K is the only source with calculator examples, rewriting is
forbidden, and RL can never sample the calculator at the first answer token and is penalised for it on GSM8K. We also found that
pretraining packing discarded 70% of the worked-calculation tokens and 82% of the code tokens that F1 read, which is
what PT18-PACK tests.

---

## 9. Commands for the next steps

**Laptop (PowerShell): commit the PT19 files.**
```powershell
cd C:\Users\hello\CS433-project-build-your-own-llm
git add scripts/pt19_sft_arith_filter.py tests/test_pt19_sft_arith_filter.py configs/data/20261210-pt19-sft-arith.json configs/experiments/20261210-pretraining-pt19-e1-mbpp16.json configs/experiments/20261210-pretraining-pt19-e2-arith.json configs/experiments/20261210-pretraining-pt19-e3-curve.json experiments/people/pretraining.md experiments/people/pretraining_HANDOFF.md
git commit -m "PT19: SFT-only follow-ups on the F1 base; session handoff"
git push -u origin pretraining/pt08-depth-anneal
```

**Kuma: create a second clone (never pull in `~/cs433-llm/repo` while PT18 runs).**
```bash
cd ~/cs433-llm && git clone -b pretraining/pt08-depth-anneal "$(git -C repo remote get-url origin)" repo2
cd repo2 && uv sync --frozen --extra gpu && git status --short && git log -1 --oneline
```
If `repo2` already exists: `cd ~/cs433-llm/repo2 && git fetch && git checkout pretraining/pt08-depth-anneal && git pull`.

**Kuma: submit PT19.**
```bash
cd ~/cs433-llm/repo2
for e in e1-mbpp16 e2-arith e3-curve; do
  sbatch --time=03:00:00 --job-name=pt19$e -o ~/cs433-llm/slurm/pt19$e-%j.out \
    runs/kuma_recipe.sbatch configs/experiments/20261210-pretraining-pt19-$e.json \
    20261210-pretraining-pt19-$e-a01 /scratch/amoussi/cs433-llm/attempts
done
squeue -u $USER
```

**Kuma: check PT18 health.**
```bash
A=/scratch/amoussi/cs433-llm/attempts/20261210-pretraining-pt18-pack-a01
grep -h "Document tails" $A/logs/pretrain.log
grep -h "epoch:" $A/logs/pretrain.log | tail -1
```

**Kuma: collect results (official scores from `final.json` and E3 step files).**
```bash
cd /scratch/amoussi/cs433-llm/attempts
for f in 20261210-pretraining-pt1[89]-*-a01/metrics/*.json; do python3 -c "import json,sys;s=json.load(open(sys.argv[1]))['summary'];print(sys.argv[1], round(100*s['final_score'],2), {k.split('/')[1]:round(100*v['accuracy'],1) for k,v in s['subsets'].items()})" $f; done
o=metrics/final_outputs.jsonl
python3 ~/paired.py F1=20261210-pretraining-pt15-f1-a01/$o F1r=20261210-pretraining-pt15-f1r-a01/$o R0=20261209-pretraining-pt08-r0-a01/$o \
  PACK=20261210-pretraining-pt18-pack-a01/$o E1=20261210-pretraining-pt19-e1-mbpp16-a01/$o \
  E2=20261210-pretraining-pt19-e2-arith-a01/$o E3=20261210-pretraining-pt19-e3-curve-a01/$o
```
Leave out any `X=...` whose job did not finish.

**Kuma: packing waste per source** (reads base-checkpoint metadata; run on PACK to confirm the discarded share fell):
```bash
cd /scratch/amoussi/cs433-llm/attempts
python3 - <<'EOF'
import json, glob
for m in sorted(glob.glob("*pt10-f1-a01/base/base_checkpoints/*/meta_*.json") + glob.glob("*pt18-pack-a01/base/base_checkpoints/*/meta_*.json")):
    d = json.load(open(m)); s = d["dataloader_state_dict"]
    enc, pk = s.get("encoded_tokens", s.get("tokens")), s.get("packed_tokens", {})
    print("==", m.split("/")[0])
    for k in enc:
        e, p = enc[k], pk.get(k, 0)
        print(f"  {k:16s} read {e/1e9:6.3f}B  trained {p/1e9:6.3f}B  discarded {100*(1-p/max(e,1)):5.1f}%  epoch {s['sources'][k]['epoch']}")
EOF
```
With PACK, "read" should be close to "trained" for every source. CodeParrot should stay at epoch 1.
