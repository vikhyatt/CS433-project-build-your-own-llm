# achkrou SFT mixture search (started 2026-12-10)

Owner: achkrou. Track: SFT (mixture only). Control: `20261203-vagrawal-coverage768-01-sft-a01`
(32.154762%). Parent `20261201-vagrawal-webmathcode-01-data-a02` step 5176, optimizer loaded. Fixed:
architecture, LRs/schedule (init_lr_frac 0.8, warmdown 0.5), batch 512, context 1024, 768 steps,
official full-638 evaluation. Per-candidate cumulative compute 2.4116e18 FLOPs (80.39% of 3e18).
Status of every result here: **executed, awaiting independent scientific review**.

## Workflow (implemented 2026-12-10, commit 988257b)

- **Stage A** `scripts.sft_mixture_screen screen` (`runs/kuma/screen.sbatch`): native replay of the
  unchanged `sft_data_generator_bos_bestfit` via `sft_scale_study.audit_packing` with
  `share_tolerance=None`, CUDA hidden, candidates in parallel. Writes `metrics/screen/<name>.json`
  (PASS/FAIL, realized shares, per-source coverage, stream digests, code/data/tokenizer identity).
  Kuma rejects GPU-free jobs (`QOSMinGRES`, verified with `sbatch --test-only`), so the job holds one
  hidden L40S; it never trains.
- **Stage B** training recipe stage `packing-admission` (`admit`): the proof is a hash-pinned recipe
  input; checks status, mixture, horizon, loader config, limits, current code/data/tokenizer identity,
  the recipe's SFT flags against the fixed control flags and official evaluation, and replays the first
  8 native steps to reproduce the proof's consumed-stream digest. `execution-audit` (`check`) runs the
  unchanged `sft_coverage_study.check` plus a fixed-flag check of final checkpoint metadata.

## Prior evidence (same parent, 768 steps, same evaluation)

Counts are Arithmetic/200, GSM8K/147, PythonMath/200, MBPP/91. Shares are realized occupied positions.

| Run | Mixture change | TinyGSM | MetaMath | Magicoder | SmolTalk | Counts | Score |
|---|---|---|---|---|---|---|---|
| coverage768 control | 2,2,1,1,1,1 | 28.66 | 9.19 | 4.51 | 57.18 | 28/49/134/13 | 32.15 |
| Complete Magicoder (vagrawal) | other Magicoder pool, control shares | 28.66 | 9.19 | 4.51 | 57.18 | 33/48/137/11 | 32.44 |
| More MetaMath/Magicoder (vagrawal) | target shares | 28.66 | 11.99 | 5.81 | 53.08 | 27/50/130/11 | 31.15 |
| init_lr_frac 1.0 (achkrou) | LR, not mixture | 28.66 | 9.19 | 4.51 | 57.18 | 23/43/142/11 | 30.96 |
| warmdown 0.2 (achkrou) | schedule, not mixture | 28.66 | 9.19 | 4.51 | 57.18 | 21/49/129/14 | 30.93 |
| SmolTalk 0.9 (achkrou) | smoltalk 0.9 | 30.41 | 9.76 | 4.77 | 54.57 | 29/48/121/9 | 29.39 |
| More TinyGSM (vagrawal) | target shares | 35.66 | 9.19 | 4.51 | 50.18 | 23/41/136/7 | 28.77 |
| Half initial LR (vagrawal) | LR, not mixture | — | — | — | — | — | 28.78 |
| six-source-8331 (achkrou) | mbpp .75, tiny .75, smol .25 | — | — | — | — | failed admission | — |

Observation: every arm that lowered SmolTalk's share and/or raised TinyGSM's scored below control.
The opposite direction is untested. The 8331 failure is a genuine capacity failure: those weights
cut the pool to roughly 280M positions against about 394M needed. The coverage counter caught the
generator's wrap before exhaustion. Its message says coverage, but the cause is exhaustion.

Noise caveat: binomial evaluation SE on the equal-weight mean is about 1.7pp. Any mixture change
also reshuffles every conversation, because `TaskMixture` shuffles the concatenated pool with seed 42.
No arm above has a replicate.

## Attempt log

- 2026-12-10 job 5252868, `20261210-achkrou-mixture-screen-01-a01`: FAILED in 2 s before recorder start
  (no run directory). Cause: `common.sh` clean-tree check; this log file was untracked when the job
  started. Infrastructure failure, not a candidate result. Retried as `-a02` after committing.
- 2026-12-10 job 5252869, `20261210-achkrou-mixture-smoke-a01`: FAILED after 16 s in kuma_run storage
  preflight: home-quota snapshot stale (publisher started on kuma2 had stopped). No recorder run.
  Restarted the publisher on kuma1 (`scripts.kuma_storage start-publisher`); retried as `-a02` (job 5253268).
- 2026-12-10 job 5252903, `20261210-achkrou-mixture-screen-01-a02` (commit 19a415f): EXECUTED, archive
  verified (47 files). All validator self-tests passed: control and smoltalk0.9 reproduced their recorded
  shares and per-source unique consumed rows exactly. The 8331, exhaust, over-limit and missing-source
  fixtures failed for the expected reasons.
- 2026-12-10 job 5253268, `20261210-achkrou-mixture-smoke-a02` (commit 19a415f): provided smoke EXECUTED.

## Screening batch 1 (768 steps; realized occupied-position shares, %)

| Candidate | Weights tiny/meta/smol | GSM8K | MBPP | TinyGSM | MetaMath | Magicoder | SmolTalk | Status |
|---|---|---|---|---|---|---|---|---|
| control | 1/1/1 | 0.434 | 0.024 | 28.656 | 9.194 | 4.513 | 57.178 | PASS |
| order-smol0999 | 1/1/0.999 | 0.435 | 0.024 | 28.674 | 9.199 | 4.518 | 57.151 | PASS |
| tiny070 | 0.7/1/1 | 0.480 | 0.027 | 21.946 | 10.057 | 4.926 | 62.564 | PASS |
| tiny050 | 0.5/1/1 | 0.512 | 0.029 | 16.726 | 10.739 | 5.262 | 66.733 | PASS |
| tiny070-smol080 | 0.7/1/0.8 | 0.548 | 0.032 | 25.090 | 11.509 | 5.634 | 57.187 | PASS |
| tiny050-smol085 | 0.5/1/0.85 | 0.568 | 0.032 | 18.602 | 11.938 | 5.814 | 63.045 | PASS |
| tiny085-meta070 | 0.85/0.7/1 | 0.470 | 0.027 | 26.157 | 6.926 | 4.832 | 61.587 | PASS |

Predeclared order: (1) tiny070; (2) order-smol0999 noise calibration regardless of (1); then adaptive.
- 2026-12-10 job 5255031, `20261210-achkrou-mixture-tiny070-a01` (recipe v1, commit 38305e6): FAILED at
  input staging before any stage ("Copied input hash mismatch"). `tree_hash` of a single file includes its
  name, and v1 renamed the proof to `mixture_proof.json`. Recipe bug, no training. Retried with recipe v2
  (proof staged as `audit/screen/tiny070.json`, otherwise identical) as `-a02`.

## Experiment 1: tiny070 (H1, TinyGSM share excessive)

- Job 5255207, `20261210-achkrou-mixture-tiny070-a02`, commit 5df24b5, recipe
  `configs/experiments/achkrou-mixture-tiny070-v2.json`; admission, SFT 768, evaluation and execution audit
  executed. Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-tiny070-a02` verified (140 files).
  Step-768 model SHA256 b7b583f27d0316f058c488321f0be02428046963af82e5cff537664ab2227709.
- Mixture `gsm8k_full:2,mbpp_full:2,tinygsm_full:0.7,metamathqa_full:1,magicoder_full:1,smoltalk_full:1`.
  Realized shares: GSM8K 0.480, MBPP 0.027, TinyGSM 21.946, MetaMath 10.057, Magicoder 4.926, SmolTalk 62.564.
- Total 2.4116e18 FLOPs (80.39%).
- **Score 28.6561%**: Arithmetic 20/200 (10.0), GSM8K 49/147 (33.33), PythonMath 125/200 (62.5),
  MBPP 8/91 (8.79). -3.50pp vs control, -5.10pp vs best observed 33.75.
- Interpretation: H1 not supported. Lowering TinyGSM did not help; arithmetic, PythonMath and MBPP fell.
  Arms moving TinyGSM in either direction (+: 28.77, 29.39; -: 28.66) all scored below control. Either the
  control is near an optimum or it is a favourable draw under large order noise.
- Next: predeclared noise calibration order-smol0999.

## Experiment 2: order-smol0999 (noise calibration, predeclared)

- Job 5259102, `20261210-achkrou-mixture-order0999-a01`, commit 82cadbf, recipe
  `configs/experiments/achkrou-mixture-order-smol0999-v1.json`; all stages executed. Archive
  `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-order0999-a01` verified (140 files).
  Step-768 model SHA256 13d9e997ec1f1d4bdb447bf6f71cffe778108bc01242319741a862677346627f.
- Shares within 0.03pp of control (TinyGSM 28.674, MetaMath 9.199, Magicoder 4.518, SmolTalk 57.151) with a
  different native shuffle order. Total 2.4116e18 FLOPs.
- **Score 32.1707%**: Arithmetic 27/200, GSM8K 46/147, PythonMath 148/200 (74.0), MBPP 9/91.
  +0.02pp vs control, -1.58pp vs best observed.
- Observation: order alone moved PythonMath by +14/200 and MBPP by -4/91; the overall score barely moved in
  this one pair. Interpretation: subset-level differences of several points between single runs are not
  attributable to mixture. tiny070's -3.5pp overall exceeds this pair's overall difference, but one pair does
  not estimate the overall variance.
- Next: tiny070-smol080 (H3), constant chat share.

## Experiment 3: tiny070-smol080 (H3, constant chat share, TinyGSM -> MetaMath/Magicoder/GSM8K/MBPP)

- Job 5259463, `20261210-achkrou-mixture-t070s080-a01`, commit c0c8762, recipe
  `configs/experiments/achkrou-mixture-tiny070-smol080-v1.json`; admission, SFT 768, evaluation and execution
  audit executed (58 min). Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-t070s080-a01`
  verified (140 files). Step-768 model SHA256 124b0397540f5f8c05f57478dc51e5d561c40b1d0a70af9db3bd4d988f077a78.
- Mixture `gsm8k_full:2,mbpp_full:2,tinygsm_full:0.7,metamathqa_full:1,magicoder_full:1,smoltalk_full:0.8`.
  Realized shares: GSM8K 0.548, MBPP 0.032, TinyGSM 25.090, MetaMath 11.509, Magicoder 5.634, SmolTalk 57.187.
- Total 2.4116e18 FLOPs (80.39%).
- **Score 31.5369%**: Arithmetic 37/200 (18.5), GSM8K 48/147 (32.65), PythonMath 139/200 (69.5),
  MBPP 5/91 (5.49). -0.62pp vs control, -2.22pp vs best observed.
- Observation: highest Arithmetic of any arm (37 vs 28 control); MBPP lowest (5) despite +1.1pp Magicoder share.
  Interpretation: H3 not supported; the overall change is within one evaluation SE. With chat share fixed, the
  TinyGSM-vs-other-math trade-off is roughly flat. More Magicoder share did not raise MBPP.
- Pattern across arms: every arm that raised MetaMath share (tiny070 10.06, this 11.51, vagrawal 11.99) scored
  below control; lowering MetaMath is untested. Next: screening batch 2 (MetaMath-down), then train its best-
  motivated PASS candidate.

## Screening batch 2 (MetaMath-down; job 5259681, `20261210-achkrou-mixture-screen-02-a01`, commit 98f680b)

Executed in 16 min; archive verified (43 files). Self-tests: control reproduced its shares; the exhaust fixture
failed (coverage violation, SmolTalk row repeat) as expected. Realized shares, %:

| Candidate | Weights tiny/meta/smol | GSM8K | MBPP | TinyGSM | MetaMath | Magicoder | SmolTalk | Status |
|---|---|---|---|---|---|---|---|---|
| meta070 | 1/0.7/1 | 0.448 | 0.025 | 29.474 | 6.619 | 4.610 | 58.824 | PASS |
| meta050 | 1/0.5/1 | 0.456 | 0.026 | 30.019 | 4.823 | 4.709 | 59.967 | PASS |
| meta030 | 1/0.3/1 | 0.467 | 0.026 | 30.576 | 2.939 | 4.812 | 61.179 | PASS |
| meta070-smol095 | 1/0.7/0.95 | 0.461 | 0.026 | 30.371 | 6.828 | 4.750 | 57.565 | PASS |
| meta050-smol090 | 1/0.5/0.9 | 0.489 | 0.027 | 31.938 | 5.121 | 5.015 | 57.411 | PASS |
| tiny090-meta070 | 0.9/0.7/1 | 0.461 | 0.026 | 27.313 | 6.826 | 4.780 | 60.592 | PASS |

Run 4 choice (before any outcome): meta050. Every other source scales by about the same factor (+4.9% relative), so
only the MetaMath share changes, and the dose is large enough to exceed order noise if H4 holds.

## Experiment 4: meta050 (H4, MetaMath share harmful)

- Job 5259713, `20261210-achkrou-mixture-meta050-a01`, commit af4eb22, recipe
  `configs/experiments/achkrou-mixture-meta050-v1.json`; admission, SFT 768, evaluation and execution audit
  executed (59 min). Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-meta050-a01`
  verified (140 files). Step-768 model SHA256 1ce2c5532a017d742a0f84ee54f9028abfd3b41d832d22ebd4c7bfd895b5d3ac.
- Mixture `gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:0.5,magicoder_full:1,smoltalk_full:1`.
  Realized shares: GSM8K 0.456, MBPP 0.026, TinyGSM 30.019, MetaMath 4.823, Magicoder 4.709, SmolTalk 59.967.
- Total 2.4116e18 FLOPs (80.39%).
- **Score 27.2636%**: Arithmetic 15/200 (7.5), GSM8K 32/147 (21.77), PythonMath 131/200 (65.5),
  MBPP 13/91 (14.29). -4.89pp vs control, -6.49pp vs best observed. Lowest score in this search.
- Observation: GSM8K fell by 17/147 (more than 11pp; no other arm with MetaMath share of at least 9.19% has GSM8K
  below 41). Arithmetic fell to 15. MBPP 13 equals the control's.
- Interpretation: H4 falsified with the predeclared >2pp rule. MetaMath supports GSM8K/Arithmetic. Across arms,
  GSM8K is about 46-50 whenever MetaMath share is >= 9.19% (50 at 11.99%), so the curve looks saturated above
  the control level: raising MetaMath is unlikely to help much, and cutting it hurts.
- Next: screening batch 3. Run 5 is a predeclared second order replicate of the control mixture, to estimate run-to-run
  spread so the final ranking can be read against measured noise. Run 6 is chosen after it.

## Screening batch 3 (job 5259850, `20261210-achkrou-mixture-screen-03-a01`, commit b74a03b)

Executed in 14 min; archive verified (41 files). Self-tests behaved as expected (control reproduced; exhaust failed).

| Candidate | Weights tiny/mag/smol | GSM8K | MBPP | TinyGSM | MetaMath | Magicoder | SmolTalk | Status |
|---|---|---|---|---|---|---|---|---|
| order-tiny0999 | 0.999/1/1 | 0.435 | 0.024 | 28.637 | 9.193 | 4.521 | 57.190 | PASS |
| order-mag0999 | 1/0.999/1 | 0.435 | 0.024 | 28.671 | 9.198 | 4.512 | 57.161 | PASS |
| tiny085-smol095 | 0.85/1/0.95 | 0.470 | 0.026 | 26.221 | 9.925 | 4.830 | 58.527 | PASS |
| tiny080-smol090 | 0.8/1/0.9 | 0.495 | 0.028 | 25.871 | 10.390 | 5.090 | 58.126 | PASS |

Run 5 (predeclared): order-tiny0999.

## Experiment 5: order-tiny0999 (noise calibration, predeclared)

- Job 5259871, `20261210-achkrou-mixture-ordertiny-a01`, commit 6ed477c, recipe
  `configs/experiments/achkrou-mixture-order-tiny0999-v1.json`; all stages executed (58 min). Archive
  `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-ordertiny-a01` verified (140 files).
  Step-768 model SHA256 27e2dcab0c840b5fd94d0ce7c4408e4a3fdd155e3c06fa9ff0ad5452463ee435.
- Shares within 0.02pp of control (TinyGSM 28.637, MetaMath 9.193, Magicoder 4.521, SmolTalk 57.190). 2.4116e18 FLOPs.
- **Score 30.6444%**: Arithmetic 29/200, GSM8K 36/147, PythonMath 143/200, MBPP 11/91.
  -1.51pp vs control, -3.11pp vs best observed.
- Control-mixture replicates (same shares, different native order): 32.155 / 32.171 / 30.644. Mean 31.66, sample
  SD 0.88. Subset ranges from order alone: Arithmetic 27-29, GSM8K 36-49, PythonMath 134-148, MBPP 9-13.
- Interpretation: from order alone, the overall score moves by about 1.5pp and GSM8K by up to 13/147. In units of this
  (rough, n=3) SD, meta050 is about 5 SD below the replicate mean, tiny070 about 3.4 SD below, smoltalk0.9 about
  2.6 SD below, and tiny070-smol080 matches the mean. No arm exceeds the replicate range.
- Run 6 choice (before outcome): tiny080-smol090 (H5).
