# Pretraining track (amoussi): full session handoff

Last updated: 2026-12-14. **Start here in a new session:** read this file first. Then read
`experiments/people/pretraining.md` (the results tables) and `AGENTS.md`.
Status of every result below: **personal exploration, not reviewed by a teammate**. Never write "verified".

---

## 0. Where we left off (read this first)

**Update (2026-12-14): `final-rebuild` (5311323) COMPLETED, 8:45, 49.77 (arithmetic 146, GSM8K 67, python_math 139, MBPP 10) at 81.19% of B.** The packaged submission gives the same score, no data problems. Copy (757 MB, identical) in `~/cs433-llm/final/submission-v1`. Open: team name in its data card, pretraining token counts not yet checked against the rebuild. The user reports that the TA asks for a higher performance, so two experiments are prepared (not run when this was written):
- **Diagnosis (PT25 `short` F1):** MBPP: 17 of 91 answers print spaces until the limit, 16 of them right after the `def` line. Each space is one token, and of 446 MBPP training programs only 176 use clean 4-space indentation (first indents of 1-9 spaces and tabs). Possible cause, not proven. Arithmetic: 16 of 33 errors compute the right result, then add a step. python_math: "start unknown" 8/25 and "did ..." questions 42/66. GSM8K: 72 of 82 errors are wrong plans.
- **PT27 (no training):** `runs/kuma_pt27_soup.sbatch` + `scripts/soup.py`: weight averages of the finished PT25/PT26 RL models. Primary `mix3` (short + unk12 + unk36) on F1 and F1r; secondary `all5` and `mix6` (both parents). Earlier two-model SFT soups gave no clear gain; averaging after RL is new.
- **PT28:** `configs/experiments/20261214-pretraining-pt28-clean-{f1,f1r}.json`, filters `scripts/pt28_filters.py`, data config `configs/data/20261214-pt28-clean.json`. Arm `cln`: PT26 `unk12` with only cleanly indented MBPP programs (180 train rows). Arm `clnone`: `cln` plus GSM8K solutions with one call whose output is the answer (245 rows).
- **PT28 results (2026-12-14/15, after RL, F1 / F1r): `cln` 51.19 / 49.65 (mean 50.42); `clnone` 51.98 / 49.88 (mean 50.93).** Both fail the rule; PT25 `short` (mean 51.19) stays. Counts arithmetic / GSM8K / python_math / MBPP: `cln` 171/67/143/2 and 157/65/143/4; `clnone` 153/69/147/10 and 143/65/150/8. Neither prediction held: clean MBPP programs did not raise MBPP, and the one-call rows did not raise arithmetic. MBPP answers that never end: 20 / 13 for `short`, 10 / 5 for `unk12`, 1 / 0 for `cln`, 1 / 2 for `clnone`. So clean indentation removes the space loops, but not the MBPP errors.
- **PT27 results (2026-12-14): `mix3` = 55.10 (F1) / 53.46 (F1r), mean 54.28, 82.8% of B. It PASSES the rule and is the new best recipe.** Counts arithmetic / GSM8K / python_math / MBPP: `mix3` 173/65/153/12 and 154/63/155/15; `all5` 54.82 (167/66/151/14) and 53.10 (159/66/154/10), 84.4% of B; `mix6` 54.36 (159/68/157/12), 95.6% of B. The mean of the three single models is 51.42 (F1) and 51.03 (F1r). All five averages beat every single model. F1 and F1r share one pretraining run. Outputs: `/scratch/amoussi/cs433-llm/diag/pt27-soup-01`.
- **Runner:** `runs/experiment.sh` now trains the three branches and averages them (checked by dry run only: branch arguments identical to PT25 `short` and PT26 `unk12` / `unk36`). Data card draft and plan `configs/plans/20261215-pt27-mix3.json` (83.1% of B, upper bound) updated. Next: tiny test, then the rebuild `final-rebuild-02`, then submission v2.
- **Rule for both:** adopt only if both parents score above 51.19, the mean is at least 52.2, and no subset collapses. A new recipe needs a new from-scratch rebuild (about 9 h): decide by 15 December evening.

**State (2026-12-13, after PT25): new best = finishing stage `short` + RL = 51.40 (F1) and 50.98 (F1r), mean 51.19, about 81.2% of B.** It passes the PT25 rule (mean > 50.0, no collapse) and is now the recipe of `runs/experiment.sh` and `experiments/report/data_card_draft.json`. Deadline: **17 December 2026**. Goal: 50% (class high reported by the user), reached on validation.

**PT25 results (after RL; single runs, all three jobs COMPLETED):**

| Arm | Run | Final | Arith | GSM8K | Py math | MBPP |
|---|---|---|---|---|---|---|
| **short** | F1 | **51.40** | 167 | 65 | 136 | 9 |
| **short** | F1r | **50.98** | 167 | 54 | 152 | 7 |
| w8 | F1 / F1r | 48.23 / 50.15 | 134 / 147 | 64 / 61 | 145 / 147 | 9 / 11 |
| both | F1 / F1r | 48.20 / 50.73 | 158 / 167 | 56 / 54 | 136 / 150 | 7 / 7 |
| short / w8 / both | C (d14) | 48.80 / 49.50 / 46.92 | 143 / 150 / 136 | 66 / 66 / 67 | 129 / 132 / 124 | 13 / 11 / 11 |

Means over F1 and F1r: short 51.19, both 49.47, w8 49.19, PT22 49.00. Before RL: short 43.73 / 46.69 / 44.18 (F1 / F1r / C), w8 46.05 / 45.80 / 43.57, both 43.50 / 46.29 / 46.85.
- The gain of `short` over PT22 is all arithmetic (167 / 167 against 130 / 138). GSM8K is lower (65 / 54 against 67 / 69) and MBPP slightly lower (9 / 7 against 11 / 9).
- The d14 model gives no gain: not used. The margin over the other arms is within single-run noise (about 3 points), and `short` was chosen on the validation suite, so expect somewhat less on the hidden one.

**PT25 `short` F1 raw answers (read 2026-12-13; files in `nanochat-preproc/pt25_f1/`, scripts `diag_pt25.py`, `diag2_pt25.py`; one run, categories by regex):**
- Arithmetic, 33 wrong: 16 computed the right result, then did an extra step; 11 made no calculator call; 6 other. With a call 160/182 right, without 7/18.
- GSM8K, 82 wrong: 72 have a call but the right result never appears (wrong plan), 8 computed it then changed it, 2 without a call. Longest third of the questions 9/49, the other two thirds 27/49 and 29/49.
- Python math, 64 wrong: 49 come from two question types (90 of the 200 problems): "had some, took/gave N, now M, how many at first?" 11/39 and "had N, some moved, now M, how many moved?" 30/51. 43 of these 49 use the right numbers with + and - swapped or the wrong sign. The other 110 problems: 95 right.
- MBPP, 82 wrong: 41 run and give a wrong result, 16 crash, 5 syntax errors, 20 never end (17 print spaces forever, 3 repeat code). The tokenizer has no multi-space token here: each space of indentation is one token. These space loops are 0 in PT15-F1 and R0, 1 / 4 in PT21 hi (steps 60 / 120), 15 in PT25 short before RL, 17 after. Cause unknown. Ruled out as the cause: MBPP row 649 (201 spaces in a row), which a local simulation of the mixture puts at about step 80 for `short`, after the step 60 we use. Space loops across PT22-PT25 (counted on Kuma): step 60 with the `short` mixture 13-17 on F1, F1r and C; with the full-GSM8K mixture (hi, w8) about 1 on F1 but 12 on F1r; step 120 4-6 for those. They barely change the score: after RL, d12 runs with 0-1 loops have MBPP 9 and 11, runs with 12-17 loops have 7, 7, 9, 9, 11 and 7. Decision: do not chase them.

**PT26 (written 2026-12-13, not run when this was written):** `configs/experiments/20261213-pretraining-pt26-unknown-{f1,f1r}.json`, data config `configs/data/20261213-pt26-tinygsm-unknown.json`, filter `scripts/pt26_tinygsm_filter.py` (tests `tests/test_pt26_tinygsm_filter.py`). PT25 `short` plus TinyGSM stories whose start or change is unknown **and** whose program agrees with the text (about a third of the simple ones disagree with our reading, partly wrong programs). Local run of the real pipeline on the TinyGSM shard: 142 selected, 4 duplicates, 0 contaminated, 132 train + 6 val. Arms `unk12` / `unk36` (weight 12 / 36, about 4 / 11 presentations), step 60, then the same RL. Metrics `{arm}_fin`, `{arm}_rl`.
- **Rule:** adopt an arm only if both parents score above 51.19, the mean is at least 52.2, and no subset collapses. Otherwise keep PT25 `short` (the recipe of `final-rebuild`).
- **PT26 results (2026-12-13, after RL, F1 / F1r): `unk12` 51.30 / 52.17 (mean 51.74); `unk36` 51.56 / 49.94 (mean 50.75); PT25 `short` was 51.40 / 50.98 (mean 51.19).** Neither arm passes the rule (`unk12` mean is below 52.2; `unk36` fails F1r), so PT25 `short` stays the final recipe. `unk12` python_math: 72.5 / 79.5 against 68.0 / 76.0 for `short`. The +0.55 mean gain is within run-to-run noise.
- `runner-tiny2` (5311920) COMPLETED, within budget, submission packaged, only Flash Attention warnings. `final-rebuild` (5311323) reported as running by the user on 2026-12-13.
- Submit from `repo2`, never from `repo` while `final-rebuild` runs.

**Submission**
- The runner passed its tiny test with the PT22 recipe (`runner-tiny`, job 5311240, 11:53, packaging and budget check fine). The `short` version adds one data command (`gsm8k_short`) and changes the finishing mixture; checked locally only (syntax, dry run, arguments equal PT25 `short`). It needs a new tiny test.
- `final-rebuild` (job 5311323) was held, `repo` was pulled to `3af6071` (PT25 `short` runner), then it was released together with a new tiny test `runner-tiny2` (job 5311920); both were pending at that point. It writes to `/scratch/amoussi/cs433-llm/final-rebuild-01`, packaged model in `submission/`.
- Submissions can be edited until the deadline (course announcement quoted by the user): submit early, replace later.
- Still needed: team name in the data card, pretraining token counts checked against the rebuild, the report (4 pages), a tagged commit.

**PT22-PT24 results**

Counts are correct answers: arithmetic /200, GSM8K /147, python_math /200, MBPP /91.

| Run | Final | Arith | GSM8K | Py math | MBPP |
|---|---|---|---|---|---|
| PT22 F1: hi stage step 60 / 120, no RL | 39.17 / 37.91 | 91 / 73 | 47 / 47 | 143 / 140 | 7 / 12 |
| PT22 F1r: hi stage step 60 / 120, no RL | 39.28 / 38.57 | 87 / 70 | 55 / 51 | 137 / 145 | 7 / 11 |
| **PT22 F1 + RL, from step 60** | **48.67** | **130** | 67 | 144 | 11 |
| **PT22 F1r + RL, from step 60** | **49.33** | **138** | 69 | 143 | 9 |
| PT22 F1 / F1r + RL, from step 120 | 46.66 / 45.74 | 121 / 113 | 69 / 56 | 132 / 146 | 12 / 14 |
| PT23 `short`, step 60 / 120, no RL | 43.39 / 45.32 | 147 / 130 | 42 / 51 | 132 / 139 | 5 / 11 |
| PT23 `shortsub`, step 60 / 120, no RL | 42.65 / 43.68 | 131 / 128 | 46 / 45 | 130 / 136 | 8 / 11 |
| PT24 `lr06`, step 60 / 120, no RL | 46.22 / 39.37 | 146 / 89 | 51 / 52 | 139 / 131 | 7 / 11 |
| PT24 `lr10`, step 60 / 120, no RL | 39.64 / 36.69 | 118 / 107 | 43 / 37 | 134 / 123 | 3 / 6 |
| PT24 `w8`, step 60 / 120, no RL | 45.63 / 43.97 | 131 / 121 | 50 / 52 | 144 / 138 | 10 / 10 |

**Reading**
- PT22 passes its rule clearly (mean 49.00, needed > 40.50) on both parents. RL raised arithmetic by 39-51 problems although it trains on GSM8K only. Why is not known yet: the raw answers of PT22-PT24 have not been read.
- The hi stage replicated three times at step 60 without RL: 39.38, 39.17, 39.28.
- PT23/PT24 rule (average arithmetic >= 102, other three tasks >= 187.5): `short` 138.5 / 190, `shortsub` 129.5 / 188, `w8` 126 / 202 and `lr06` 117.5 / 195.5 pass; `lr10` 112.5 / 173 fails. `lr06` falls from 146 to 89 between the two steps, so it is unstable. `w8` keeps the other tasks best.
- F1 and F1r share one pretraining run. Scores are on the public validation suite, used many times: expect the hidden-suite score to be somewhat lower.

**PT25 design (done; results above):** `configs/experiments/20261213-pretraining-pt25-combine-{f1,f1r,c}.json`. Three finishing stages, each used at step 60 and followed by 20M math RL: `short`, `w8`, `both`. Parents F1, F1r, and PT16-C (d14, plan `configs/plans/20261213-pt25-finish-rl-d14.json`, 99.27% of B). Metrics `{arm}_fin` and `{arm}_rl`. Attempt IDs end in `-a01`. Submit from `repo2`.
- **Rule:** rank arms on the F1/F1r mean after RL. Replace hi + RL (49.00) only if an arm is more than 1 point higher with no collapse. Use d14 only if its best arm beats the same arm's F1/F1r mean by more than 3 points.

**Next actions**
1. Confirm the tiny test of the new runner and the start of `final-rebuild`; at the end check COMPLETED, FINAL SCORE, "OK, within budget" and no WARNING line.
2. Submit version 1, then the report. Read PT26; if it wins, redo the finishing stage and RL from the rebuilt SFT checkpoint for version 2.
3. TA email about the one-GPU runner: still "drafted"; ask the user.

**Suggested time plan:** pick the final recipe by 15 December at the latest; from-scratch rebuild (pretraining alone is about 9 h) and packaging on 16 December; report and data card in parallel.

**Earlier results and the plans behind PT22-PT24 (history)**

Counts are correct answers (arithmetic /200, GSM8K /147, python_math /200, MBPP /91). All single runs.

| Run | Final | Arith | GSM8K | Py math | MBPP | Arithmetic answers with a calculator call |
|---|---|---|---|---|---|---|
| PT15-F1 (parent) | 36.26 | 49 | 48 | 145 | 14 | 0 |
| PT20 RL on F1 (81.09% B) | 38.80 | 55 | 55 | 152 | 13 | not measured |
| PT20 RL on F1r (81.09% B) | 38.20 | 52 | 60 | 150 | 10 | not measured |
| PT20 RL on PT16-C, d14 (98.97% B) | 38.90 | 47 | 66 | 148 | 12 | not measured |
| PT21 lo, step 60 / 120 | 35.72 / 35.09 | 51 / 42 | 52 / 47 | 142 / 144 | 10 / 14 | 7 / 14 |
| **PT21 hi, step 60** | **39.38** | **86** | 49 | 147 | 7 | **62** |
| PT21 hi, step 120 | 37.43 | 78 | 45 | 136 | 11 | 79 |

**Reading**
- PT20 reproduces Chahd's F1 + RL (38.99 / 39.13). d14 + RL is no better at +18% of B. Keep d12 F1.
- PT21: the calculator reached arithmetic for the first time (hi arm). The calls rule passed at step 120 (79 >= 20); the score rule did **not** (37.43 is +1.17, rule was > +3). Step 60 (+3.12) is the best of four evaluations, so it is optimistic and needs a replicate.
- RL gains on GSM8K/python_math, the finishing stage gains on arithmetic: PT22 tests whether they add.

**PT22:** `configs/experiments/20261213-pretraining-pt22-finish-rl-{f1,f1r}.json`, plan `configs/plans/20261213-pt22-finish-rl.json` (81.29% of B, upper bound). Each job: retrain the hi finishing stage from F1 (or F1r), evaluate steps 60 and 120 (`fin_60`, `fin_120`), then 20M math RL from each (`rl_60`, `rl_120`). Passes `plan`; not run locally. Attempt IDs `20261213-pretraining-pt22-finish-rl-{f1,f1r}-a01`.
- **Rule:** choose step 60 or 120 on the MEAN of the two parents. Adopt if that mean beats 38.50 (PT20 mean of F1 and F1r) by more than 2 points with no subset collapse. Otherwise keep F1 + RL.

**PT21 raw answers (read 2026-12-13, hi arm):** with a calculator call, 57/62 arithmetic answers are right at step 60 (60/79 at step 120); without one, 29/138 (18/121). Calls at step 60 by question: addition 44/74, multiplication 12/43, subtraction 4/70, parentheses 2/13. At step 120, 19 answers with a call are wrong, often because the model continues after the correct result. On GSM8K, 138 of 147 answers call the calculator; the errors we read are wrong plans, not wrong calculations.

**Road to 50% (class high reported by the user):** with GSM8K 60, python_math 151 and MBPP 12 (PT20 level), arithmetic must reach about 140/200 (now 86). Score by arithmetic: 120 -> 47.4, 140 -> 49.9, 150 -> 51.1. This is arithmetic on the scoring formula, not a forecast.

**PT23 and PT24.** Both change the PT21 hi finishing stage from PT15-F1, evaluated at steps 60 and 120:
- `20261213-pretraining-pt23-select`: which GSM8K rows. Arms `short` (solutions with 1-2 calls) and `shortsub` (also more subtraction). Filters in `scripts/pt23_gsm_filter.py`, data config `configs/data/20261213-pt23-gsm-select.json`.
- `20261213-pretraining-pt24-strength`: how strong. Arms `lr06`, `lr10` (LR fraction 0.6, 1.0) and `w8` (loss weight 8 on the calculator-start token).
- **Rule:** average arithmetic correct over steps 60 and 120 (hi: 82). Promising if >= 102 and the other three tasks lose no more than 10 problems in total against hi. Then repeat from F1r and add RL before adopting.

**Also open:** PT18-PT25 still need rows in `pretraining.md`. PT19 was never submitted as far as we know (E1 discouraged). Plan B (digit-position embeddings) is no longer needed.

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
  - Code: `~/cs433-llm/repo`, plus clones `repo2` and `repo3` for parallel jobs (who uses which: section 0).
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

### Phase 4: calculator line of work (reopened by PT21, see Phase 8)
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
- **Superseded in part on 2026-12-13:** the conclusion below was drawn from first-token calls and single-stage SFT. PT21 (Phase 8) tests a separate final stage.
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

### Phase 6: PT19, SFT-only experiments on the saved PT10-F1 base (committed; not submitted as far as we know on 2026-12-13)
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

### Phase 7: PACK result, Chahd's RL and the runner (2026-12-13)
- **PT18-PACK: negative.** Official 33.07 (arithmetic 25, GSM8K 55, python_math 134, MBPP 14) at 80.39% of B, vs F1 36.26 / 36.62. Not checked: the `Document tails` and `epoch:` log lines. No RL on PACK, no PACK follow-ups.
- **Chahd (branch `origin/docs/report-achkrou`), all from PT10-F1 bases.** Counts are arithmetic / GSM8K / python_math / MBPP:

| Run | Counts | Final |
|---|---|---|
| RL 20M math, 0 code, on F1 (two runs) | 51/56/154/14 and 50/59/152/14 | **38.99 / 39.13** |
| Full from-scratch rebuild incl. RL | 50/71/147/10 | **39.45** |
| RL 10M math + 10M code | 48/58/145/12 | 37.29 (learns to copy the visible MBPP answer) |
| RL 30M math | 46/53/21/8 | 19.59 (collapse) |
| RL 20M math on PT16-D | 59/62/126/10 | 36.42 |
| Inline-result loss mask (calcmask) | 36/52/150/12 | 35.39 |
| rep48 SFT (gsm8k:4, mbpp:8) | 47/50/138/7 | 33.55 |
| rep48 + RL 20M math | 68/65/139/5 | 38.30 |

- Rules from this: math RL at 20M only, never 30M, no code RL. RL never opened the calculator on arithmetic.
- Copied into our branch from Chahd's: the study notes (`experiments/studies/{rl_pt10f1_20261210,fullbudget_pt10f1_20261211,calcmask_20261210}.md`, `experiments/achkrou-mixture-search.md`) and the files the runner needs. Not copied: the wrappers (`scripts/rl_campaign.py` etc.). A full `git merge origin/docs/report-achkrou` had a single conflict (`runs/experiment.sh`) in a simulated merge on 2026-12-13.
- Vikhyat's branch `experiments/f1-sft1109-rl-scale95-20261212` (F1 + SFT1109 + RL, and a ~95% lineage + RL): no scores at our last fetch.
- **PT20** recipes: `configs/experiments/20261213-pretraining-pt20-rl-{f1,f1r,c}.json`, plans `configs/plans/20261213-pt20-rl-{d12,d14}.json`. Same RL arguments as Chahd's m20 except W&B is off; RL problems are built in the job by `prepare_data --rl`.
- **Runner (`runs/experiment.sh`)**: pretraining with packed mixtures (`--mixture-unit=packed`) stops on more than one GPU ("Packed compute allocation currently requires one training GPU/process"). Our fix: accept `NPROC`, print a note if it is not 1, always train on one GPU. Checked by syntax and dry runs only (same 11 commands for NPROC 1/4/8); **no training was run with the fixed file**. It contains F1 + 20M math RL.

### Phase 8: PT21, the finishing stage (2026-12-13, done; results in section 0)
- **Finding 1:** on arithmetic, F1 / F1r write the correct full expression before `=` in 105 / 100 of 200 answers; in 84 / 77 of those the final answer is wrong (local count on `pt15_f1*_calc.jsonl`). Fixing all of them would add about 10 points: a ceiling, not a forecast.
- **Finding 2:** 0 of 7,473 GSM8K training answers *start* with a calculator call; the call comes after an expression and `=`. So the "first answer token" studied in PT17 was the wrong place to look.
- **Finding 3:** calls are tied to GSM8K's answer style. Chahd's calcmask run made 225 calls on GSM8K and 0 on arithmetic, where the model writes in MetaMathQA / SmolTalk chat style.
- **Idea:** after SFT768, a short extra SFT stage with only `gsm8k_full:4,mbpp_full:4,tinygsm_full:0.04`, so GSM8K's style becomes the default for math. None of the 182 SFT stages in our and Chahd's recipes used `--source=sft`.
- **Recipe:** `configs/experiments/20261213-pretraining-pt21-finish.json` (commit `85271e3`), plan `configs/plans/20261213-pt21-finish.json`. Two arms from PT15-F1 step 768: LR fraction 0.1 (`lo`) and 0.3 (`hi`); 120 steps of 64 rows, saved and evaluated at 60 and 120; about +0.2% of B. About 2.6 GSM8K passes (estimate). Evaluated with `scripts.capture_eval` (official evaluator plus raw text), so outputs are `metrics/{lo,hi}_{60,120}.json` and `*_raw.jsonl`, not `final.json`.
- **Risks:** the style may not carry over to arithmetic; GSM8K may drop (calls there came with lower accuracy in PT17); four evaluations of one parent make the best one optimistic. The recipe passes the recorder's `plan` check, but this code path was never run before.
- **Not allowed, do not do:** forcing the calculator token with a bias in the model code (it bypasses the fixed inference).
- **Plan B, not built:** digit-position ("Abacus") embeddings, arXiv 2405.17399. Embedding lookups add no FLOPs in our accounting. It must also work with the fixed KV-cache engine, and needs a new pretraining run.

---

## 4. What we know (facts) vs what we think (interpretation)

**Facts**
- F1 (36.44 mean) beats the R0 recipe (32.97 mean) by +3.5. The gain is arithmetic.
- About ten variants since then (mixtures, d14, longer training, dose, word problems, soups, SFT dose/weights) all land within about 3 points of F1 or lower.
- Removing MetaMathQA costs about 10 points (replicated 4 times). MetaMathQA carries most of the math skill.
- The calculator is unreachable for RL at the first answer token, and calls came with lower accuracy on GSM8K (PT17).
- 20M math-only RL raised F1 to 38.99 / 39.13 (Chahd); 30M collapsed to 19.59.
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
- PACK (33.07, one run) gives no support to the idea that F1 is limited by packing waste.
- The arithmetic losses may be mostly a missing calculator call after `=`, not a wrong setup. PT21 tests this.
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
9. The `pretraining.md` "Handoff" section at its bottom is stale; this file supersedes it.
10. Tokenizer digit chunking is a likely root cause of the arithmetic errors, but the tokenizer is fixed by the rules. Nothing to do except mention it in the report.
11. Scratch retention: attempts are about 54 GB each and auto-delete after about 30 days. Keep the F1 lineage (`pt10-f1-a01`, `pt15-f1*-a01`) and the final candidate until grading ends.

---

## 8. Summary paragraph (for the report)

**Outdated, written 2026-12-10: rewrite before using it.** Since then PACK was negative (33.07), math RL on F1 gave about 39 (so "RL within noise" is wrong for F1), and PT21 is testing whether the calculator can be learned within the rules.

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

**Kuma: state of the jobs.**
```bash
squeue -u $USER
squeue -u $USER --start      # Slurm's estimate, if it has one
tail -n 1 /scratch/amoussi/cs433-llm/attempts/20261213-pretraining-pt20-*/logs/rl.log   # RL progress
```

**Kuma: PT20 scores (correct counts and budget).**
```bash
cd /scratch/amoussi/cs433-llm/attempts
for f in 20261213-pretraining-pt20-*/metrics/final.json; do python3 -c "import json,sys;d=json.load(open(sys.argv[1]));s=d['summary'];print(sys.argv[1].split('/')[0], round(100*s['final_score'],2), {k.split('/')[1]:round(v['accuracy']*v['n']) for k,v in s['subsets'].items()}, 'budget %.2f%%'%(100*d['budget']['fraction_of_budget']))" $f; done
```

**Kuma: PT21 scores and calculator use.**
```bash
cd /scratch/amoussi/cs433-llm/attempts/20261213-pretraining-pt21-finish-a01/metrics
for k in lo_60 lo_120 hi_60 hi_120; do python3 -c "
import json,sys
k=sys.argv[1]; s=json.load(open(k+'.json'))['summary']; R=[json.loads(l) for l in open(k+'_raw.jsonl')]
print(k, round(100*s['final_score'],2), {n.split('/')[1]:round(v['accuracy']*v['n']) for n,v in s['subsets'].items()}, 'calculator:', {t:sum('<|python_start|>' in r['raw_text'] for r in R if r['id'].startswith(t)) for t in ('arithmetic','gsm8k')})" $k; done
```

**Kuma: PT22 scores and calculator use.**
```bash
cd /scratch/amoussi/cs433-llm/attempts
for p in f1 f1r; do for k in fin_60 fin_120 rl_60 rl_120; do python3 -c "
import json,sys
p,k=sys.argv[1:]; b='20261213-pretraining-pt22-finish-rl-'+p+'-a01/metrics/'+k; s=json.load(open(b+'.json'))['summary']; R=[json.loads(l) for l in open(b+'_raw.jsonl')]
print(p, k, round(100*s['final_score'],2), {n.split('/')[1]:round(v['accuracy']*v['n']) for n,v in s['subsets'].items()}, 'calculator:', {t:sum('<|python_start|>' in r['raw_text'] for r in R if r['id'].startswith(t)) for t in ('arithmetic','gsm8k')})" $p $k; done; done
```

**Kuma: PT23 / PT24 scores and calculator use.**
```bash
cd /scratch/amoussi/cs433-llm/attempts
for f in 20261213-pretraining-pt2[34]-*/metrics/*_raw.jsonl; do python3 -c "
import json,sys
b=sys.argv[1][:-len('_raw.jsonl')]; s=json.load(open(b+'.json'))['summary']; R=[json.loads(l) for l in open(b+'_raw.jsonl')]
print(b.split('/')[-1], round(100*s['final_score'],2), {n.split('/')[1]:round(v['accuracy']*v['n']) for n,v in s['subsets'].items()}, 'calculator:', {t:sum('<|python_start|>' in r['raw_text'] for r in R if r['id'].startswith(t)) for t in ('arithmetic','gsm8k')})" $f; done
```

**Kuma: PT25 scores.** (`sacct -X -u $USER -S 2026-12-13 --format=JobID,JobName%20,State%20,Elapsed` shows whether jobs completed.)
```bash
cd /scratch/amoussi/cs433-llm/attempts
grep -E "easy:|python_math:|arithmetic:|FINAL SCORE" 20261213-pretraining-pt25-*/logs/eval-*.log | sed 's/20261213-pretraining-//'
```

**Kuma: if a job failed.** Read the end of its Slurm log (`ls -t ~/cs433-llm/slurm | head`, then `tail -50`). Never reuse an attempt ID: resubmit as `-a02`.

**Kuma: submit a job from a new clone** (after the user commits and pushes):
```bash
cd ~/cs433-llm && git clone -b pretraining/pt08-depth-anneal "$(git -C repo remote get-url origin)" repo4
cd repo4 && uv sync --frozen --extra gpu && git status --short && git log -1 --oneline
sbatch --time=03:00:00 --job-name=<name> -o ~/cs433-llm/slurm/<name>-%j.out \
  runs/kuma_recipe.sbatch configs/experiments/<recipe>.json <attempt-id> /scratch/amoussi/cs433-llm/attempts
```

**Kuma: check PT18 health.**
```bash
A=/scratch/amoussi/cs433-llm/attempts/20261210-pretraining-pt18-pack-a01
grep -h "Document tails" $A/logs/pretrain.log
grep -h "epoch:" $A/logs/pretrain.log | tail -1
```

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
