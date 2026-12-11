# Shared experiment index

## achkrou SFT experiment registry (2026-12-01 → 2026-12-10)

Owner `achkrou`, track SFT. The rows below are every Slurm attempt, in submission order, including failed and
recovered ones. Methodology, share tables and conclusions are in
[people/sft.md](people/sft.md#achkrou-sft-experiments-methodology-results-and-conclusions-owner-achkrou-updated-2026-12-10).
The 2026-12-10 search log is in [achkrou-mixture-search.md](achkrou-mixture-search.md).

**How to read the status column:**
- "completed: SFT + full-638 evaluation" means the training and official evaluation commands finished.
- "Archive files verified" counts the files that `scripts.experiments verify` checked on 2026-12-10. That is an
  integrity check only, not scientific validation.
- Every row is **awaiting independent scientific review**, and nothing here is promoted. Scores are official
  full-638 final scores; the bracket gives correct counts for Arithmetic/200, GSM8K/147, Python Math/200 and MBPP/91.
- 2026-12-01 to 03 (era A) are 85-step SFT runs from the baseline-04 step-2520 model with four legacy sources. Their
  control is baseline-04 SFT at 5.965%.
- 2026-12-09 to 10 (era B) are 768-step runs from webmathcode-01 step 5176. Their control is coverage768 at
  32.154762%.
- The two eras cannot be compared.
- A "TinyGSM 0.9" experiment was never executed: no recipe, job or record exists.

| Date | Attempt | Job | Commit | Recipe (branch if not this one) | Hypothesis / exact change | Status | Official score (Arith/GSM/PyMath/MBPP correct) | Archive files verified |
|---|---|---:|---|---|---|---|---|---:|
| 2026-12-01 | [`20261201-achkrou-sft-control-a01`](records/20261201-achkrou-sft-control-a01/review.md) | 5168298 | `d58d4ef` | `achkrou-sft-control-v1.json` (`sft/local-experiments`) | Reproduce baseline-04 SFT (`gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1`, 1 epoch) | failed: `sft` stage, W&B API key missing | — | 27 |
| 2026-12-02 | [`20261202-achkrou-sft-control-a02`](records/20261202-achkrou-sft-control-a02/review.md) | 5168413 | `d58d4ef` | `achkrou-sft-control-v1.json` (`sft/local-experiments`) | Reproduce baseline-04 SFT (era-A control) | completed: SFT + full-638 evaluation | **6.8503%** (10/5/38/0) | 42 |
| 2026-12-02 | [`20261202-achkrou-sft-math-a01`](records/20261202-achkrou-sft-math-a01/review.md) | 5169447 | `274d075` | `achkrou-sft-math-v1.json` (`sft/local-experiments`) | Math-focused mixture `8:4:2:1` | completed: SFT + full-638 evaluation | **10.2501%** (4/10/60/2) | 42 |
| 2026-12-02 | [`20261202-achkrou-sft-code-a01`](records/20261202-achkrou-sft-code-a01/review.md) | 5169834 | `7a19721` | `achkrou-sft-code-v1.json` (`sft/local-experiments`) | Code-focused mixture `4:12:1:1` | completed: SFT + full-638 evaluation | **6.4245%** (5/5/33/3) | 42 |
| 2026-12-02 | [`20261202-achkrou-sft-balanced-a01`](records/20261202-achkrou-sft-balanced-a01/review.md) | 5175427 | `a12e1ae` | `achkrou-sft-balanced-v1.json` (`sft/local-experiments`) | Balanced mixture `6:6:2:1` | completed: SFT + full-638 evaluation | **7.0349%** (2/3/48/1) | 42 |
| 2026-12-03 | [`20261203-achkrou-sft-math-heavy-a01`](records/20261203-achkrou-sft-math-heavy-a01/review.md) | 5188004 | `06e6b1b` | `achkrou-sft-math-heavy-v1.json` (`sft/local-experiments`) | Math-heavy mixture `10:4:2:1` | completed: SFT + full-638 evaluation | **6.7850%** (1/8/38/2) | 42 |
| 2026-12-03 | [`20261203-achkrou-local-repeat-a01`](records/20261203-achkrou-local-repeat-a01/review.md) | 5188909 | `a512304` | `achkrou-local-repeat-v1.json` (`sft/local-experiments`) | Repeat `8:4:2:1` (reproducibility) | completed: SFT + full-638 evaluation | **9.8649%** (6/7/59/2) | 42 |
| 2026-12-03 | [`20261203-achkrou-local-tinygsm-up-a01`](records/20261203-achkrou-local-tinygsm-up-a01/review.md) | 5188965 | `a512304` | `achkrou-local-tinygsm-up-v1.json` (`sft/local-experiments`) | TinyGSM up `8:4:3:1` | completed: SFT + full-638 evaluation | **10.0103%** (4/13/54/2) | 42 |
| 2026-12-03 | [`20261203-achkrou-local-tinygsm-down-a01`](records/20261203-achkrou-local-tinygsm-down-a01/review.md) | 5189023 | unknown | `achkrou-local-tinygsm-down-v1.json` (`sft/local-experiments`) | TinyGSM down `8:4:1:1` | completed per Slurm log; **archive deleted**, only saved `final.json` | **6.5757%** (3/10/36/0) | archive missing |
| 2026-12-03 | [`20261203-achkrou-local-mbpp-down-a01`](records/20261203-achkrou-local-mbpp-down-a01/review.md) | 5189112 | unknown | `achkrou-local-mbpp-down-v1.json` (`sft/local-experiments`) | MBPP down `8:3:2:1` | completed per Slurm log; **archive deleted**, only saved `final.json` | **8.1105%** (7/8/47/0) | archive missing |
| 2026-12-03 | [`20261203-achkrou-local-longer-a01`](records/20261203-achkrou-local-longer-a01/review.md) | 5189181 | `a512304` | `achkrou-local-longer-v1.json` (`sft/local-experiments`) | `8:4:2:1`, 120 steps | failed: checkpoint write, home disk quota | — | 30 |
| 2026-12-03 | `20261203-achkrou-local-longer-a02` (first submission) | 5189331 | — | `achkrou-local-longer-v1.json` | as above | failed in 1 s: recorder clean-tree check; no attempt directory | — | n/a |
| 2026-12-03 | [`20261203-achkrou-local-longer-a02`](records/20261203-achkrou-local-longer-a02/review.md) | 5189380 | `6f1f04d` | `achkrou-local-longer-v1.json` (`sft/local-experiments`) | `8:4:2:1`, 120 steps (retry) | failed: checkpoint write, home disk quota | — | 39 |
| 2026-12-03 | [`20261203-achkrou-local-longer-compact-a01`](records/20261203-achkrou-local-longer-compact-a01/review.md) | 5189504 | `98c35d1` | `achkrou-local-longer-compact-v1.json` (`sft/local-experiments`) | `8:4:2:1`, 120 steps requested, final-only checkpoint | completed (stopped at 104/120: data exhausted) | **8.1149%** (2/7/49/2) | 33 |
| 2026-12-03 | [`20261203-achkrou-local-mbpp3-tinygsm3-a01`](records/20261203-achkrou-local-mbpp3-tinygsm3-a01/review.md) | 5189897 | `347bb69` | `achkrou-local-mbpp3-tinygsm3-v1.json` (`sft/local-experiments`) | Mixture `8:3:3:1` | completed: SFT + full-638 evaluation | **10.6847%** (5/8/63/3) | 33 |
| 2026-12-03 | [`20261203-achkrou-local-mbpp3-tinygsm4-a01`](records/20261203-achkrou-local-mbpp3-tinygsm4-a01/review.md) | 5190410 | `ca6fd95` | `achkrou-local-mbpp3-tinygsm4-v1.json` (`sft/local-experiments`) | Mixture `8:3:4:1` | failed: staging, disk quota copying parent | — | 8 |
| 2026-12-03 | `20261203-achkrou-local-mbpp3-tinygsm4-a02` (home output) | 5190458 | `ca6fd95` | `achkrou-local-mbpp3-tinygsm4-v1.json` | as above | failed in 2 s: `git archive` exit 128; evidence kept in home `archives/` (5 files) | — | 5 (home) |
| 2026-12-03 | [`20261203-achkrou-local-mbpp3-tinygsm4-a02`](records/20261203-achkrou-local-mbpp3-tinygsm4-a02/review.md) | 5190514 | `ca6fd95` | `achkrou-local-mbpp3-tinygsm4-v1.json` (`sft/local-experiments`) | Mixture `8:3:4:1` (retry) | completed (ID also used by failed job 5190458) | **8.3402%** (3/7/52/1) | 33 |
| 2026-12-09 | `20261209-achkrou-coverage768-lr10-a01` | 5248629 | — | `achkrou-coverage768-lr10-v1.json` | `init_lr_frac` 1.0 | failed in 16 s: kuma storage preflight (`home-quota.json` missing); no attempt directory | — | n/a |
| 2026-12-09 | [`20261209-achkrou-coverage768-lr10-a02`](records/20261209-achkrou-coverage768-lr10-a02/review.md) | 5249512 | `c9cb4b7` | `achkrou-coverage768-lr10-v1.json` (`backup/achkrou-before-warmdown-reset`) | `init_lr_frac` 0.8 → 1.0 | completed: SFT + full-638 evaluation | **30.9599%** (23/43/142/11) | 139 |
| 2026-12-09 | [`20261209-achkrou-six-source-smoke-a01`](records/20261209-achkrou-six-source-smoke-a01/review.md) | 5250811 | `509ef3a` | `kuma_smoke_v1.json` | Provided smoke gate for 8331 | completed (smoke, not a quality result) | — | 52 |
| 2026-12-09 | [`20261209-achkrou-six-source-8331-768-a01`](records/20261209-achkrou-six-source-8331-768-a01/review.md) | 5250863 | `509ef3a` | `achkrou-six-source-8331-768-v1.json` (`backup/achkrou-before-warmdown-reset`) | 8:3:3:1-inspired six-source mixture `2,0.75,0.75,1,1,0.25` | failed: `packing-proof` coverage/capacity gate (no training) | — | 41 |
| 2026-12-09 | [`20261209-achkrou-warmdown02-smoke-a01`](records/20261209-achkrou-warmdown02-smoke-a01/review.md) | 5251068 | `17fe209` | `kuma_smoke_v1.json` | Provided smoke gate for warmdown02 | completed (smoke, not a quality result) | — | 52 |
| 2026-12-09 | [`20261209-achkrou-warmdown02-768-a01`](records/20261209-achkrou-warmdown02-768-a01/review.md) | 5251100 | `17fe209` | `achkrou-warmdown02-768-v1.json` (`backup/achkrou-old-mixture-work`) | `warmdown_ratio` 0.5 → 0.2 | completed: SFT + full-638 evaluation | **30.9295%** (21/49/129/14) | 139 |
| 2026-12-09 | [`20261209-achkrou-mixture-smoltalk09-a01`](records/20261209-achkrou-mixture-smoltalk09-a01/review.md) | 5252136 | `985487e` | `achkrou-mixture-smoltalk09-v1.json` | `smoltalk_full` 1 → 0.9 | completed: SFT + full-638 evaluation | **29.3858%** (29/48/121/9) | 141 |
| 2026-12-10 | `20261210-achkrou-mixture-screen-01-a01` | 5252868 | — | `achkrou-mixture-screen-01-v1.json` | screening batch 1 | failed in 2 s: clean-tree check (log file untracked); no attempt directory | — | n/a |
| 2026-12-10 | `20261210-achkrou-mixture-smoke-a01` | 5252869 | — | `kuma_smoke_v1.json` | smoke | failed in 16 s: stale home-quota snapshot; no recorder run | — | n/a |
| 2026-12-10 | [`20261210-achkrou-mixture-screen-01-a02`](records/20261210-achkrou-mixture-screen-01-a02/review.md) | 5252903 | `19a415f` | `achkrou-mixture-screen-01-v1.json` | Mixture screening batch 1 (native packing replay, no training) | completed (validation only) | — | 47 |
| 2026-12-10 | [`20261210-achkrou-mixture-smoke-a02`](records/20261210-achkrou-mixture-smoke-a02/review.md) | 5253268 | `19a415f` | `kuma_smoke_v1.json` | Provided smoke gate for mixture search | completed (smoke, not a quality result) | — | 52 |
| 2026-12-10 | [`20261210-achkrou-mixture-tiny070-a01`](records/20261210-achkrou-mixture-tiny070-a01/review.md) | 5255031 | `38305e6` | `achkrou-mixture-tiny070-v1.json` | H1 `tinygsm_full` 1 → 0.7 (recipe v1) | failed: input staging hash mismatch (recipe bug) | — | 36 |
| 2026-12-10 | [`20261210-achkrou-mixture-tiny070-a02`](records/20261210-achkrou-mixture-tiny070-a02/review.md) | 5255207 | `5df24b5` | `achkrou-mixture-tiny070-v2.json` | H1 `tinygsm_full` 1 → 0.7 | completed: SFT + full-638 evaluation | **28.6561%** (20/49/125/8) | 140 |
| 2026-12-10 | [`20261210-achkrou-mixture-order0999-a01`](records/20261210-achkrou-mixture-order0999-a01/review.md) | 5259102 | `82cadbf` | `achkrou-mixture-order-smol0999-v1.json` | Order replicate 1 of control mixture (`smoltalk_full` 0.999) | completed: SFT + full-638 evaluation | **32.1707%** (27/46/148/9) | 140 |
| 2026-12-10 | [`20261210-achkrou-mixture-t070s080-a01`](records/20261210-achkrou-mixture-t070s080-a01/review.md) | 5259463 | `c0c8762` | `achkrou-mixture-tiny070-smol080-v1.json` | H3 `tinygsm_full` 0.7 + `smoltalk_full` 0.8 (constant chat share) | completed: SFT + full-638 evaluation | **31.5369%** (37/48/139/5) | 140 |
| 2026-12-10 | [`20261210-achkrou-mixture-screen-02-a01`](records/20261210-achkrou-mixture-screen-02-a01/review.md) | 5259681 | `98f680b` | `achkrou-mixture-screen-02-v1.json` | Mixture screening batch 2 (MetaMath-down) | completed (validation only) | — | 43 |
| 2026-12-10 | [`20261210-achkrou-mixture-meta050-a01`](records/20261210-achkrou-mixture-meta050-a01/review.md) | 5259713 | `af4eb22` | `achkrou-mixture-meta050-v1.json` | H4 `metamathqa_full` 1 → 0.5 | completed: SFT + full-638 evaluation | **27.2636%** (15/32/131/13) | 140 |
| 2026-12-10 | [`20261210-achkrou-mixture-screen-03-a01`](records/20261210-achkrou-mixture-screen-03-a01/review.md) | 5259850 | `b74a03b` | `achkrou-mixture-screen-03-v1.json` | Mixture screening batch 3 | completed (validation only) | — | 41 |
| 2026-12-10 | [`20261210-achkrou-mixture-ordertiny-a01`](records/20261210-achkrou-mixture-ordertiny-a01/review.md) | 5259871 | `6ed477c` | `achkrou-mixture-order-tiny0999-v1.json` | Order replicate 2 of control mixture (`tinygsm_full` 0.999) | completed: SFT + full-638 evaluation | **30.6444%** (29/36/143/11) | 140 |
| 2026-12-10 | [`20261210-achkrou-mixture-t080s090-a01`](records/20261210-achkrou-mixture-t080s090-a01/review.md) | 5259962 | `9f4c395` | `achkrou-mixture-tiny080-smol090-v1.json` | H5 `tinygsm_full` 0.8 + `smoltalk_full` 0.9 | completed: SFT + full-638 evaluation | **30.5341%** (30/43/125/14) | 140 |
| 2026-12-10 | `20261210-achkrou-mixture-screen-04-a01` | 5260710 | `ae31a52` | `achkrou-mixture-screen-04-v1.json` (`sft/mixture-optimization-achkrou`) | screening batch 4 | failed in 15 s: stale home-quota snapshot (publisher exited); no recorder run | — | n/a |
| 2026-12-10 | [`20261210-achkrou-mixture-screen-04-a02`](records/20261210-achkrou-mixture-screen-04-a02/review.md) | 5260711 | `ae31a52` | `achkrou-mixture-screen-04-v1.json` (`sft/mixture-optimization-achkrou`) | Screening batch 4: tiny085-smol095, tiny090, mag070 (no training) | completed (validation only); all 3 PASS | — | 40 |
| 2026-12-10 | [`20261210-achkrou-mixture-screen-05-a01`](records/20261210-achkrou-mixture-screen-05-a01/review.md) | 5260785 | `39a7cab` | `achkrou-mixture-screen-05-v1.json` (`sft/mixture-optimization-achkrou`) | Screening batch 5: tiny085-smol0949, gsm1, tiny095-smol095 (no training) | completed (validation only); all 3 PASS | — | 40 |
| 2026-12-10 | [`20261210-achkrou-c2-t085s095-a01`](records/20261210-achkrou-c2-t085s095-a01/review.md) | 5260822 | `18adcfe` | `achkrou-mixture-tiny085-smol095-v1.json` (`sft/mixture-optimization-achkrou`) | C2-1 `tinygsm_full` 0.85 + `smoltalk_full` 0.95 (campaign 2, run 1/12) | completed: SFT + full-638 evaluation | **28.8711%** (24/41/138/6) | 140 |
| 2026-12-10 | [`20261210-achkrou-c4-rl-h10x10-a01`](records/20261210-achkrou-c4-rl-h10x10-a01/review.md) | 5266019 | `b74e238` | `20261210-achkrou-c4-rl-h10x10.json` (`rl/pt10f1-achkrou`) | Campaign 4 Run 1: native RL 1e7 math + 1e7 code from PT15-F1 SFT768 (start re-evaluated in-job: 36.2594%, 49/48/145/14, outputs identical to amoussi's) | completed: start eval + RL + full-638 evaluation; C_total 2.4327e18 | **37.2856%** (48/58/145/12); calculator calls 0/2/0/0; MBPP literal returns 11/91 | 51 |
| 2026-12-10 | [`20261210-achkrou-c4-rl-m20-a01`](records/20261210-achkrou-c4-rl-m20-a01/review.md) | 5266733 | `8d975f8` | `20261210-achkrou-c4-rl-m20.json` (`rl/pt10f1-achkrou`) | Campaign 4 Run 2: native RL 2e7 math, 0 code, from PT15-F1 SFT768 (start 36.2594%) | completed: RL + full-638 evaluation; C_total 2.4326e18 | **38.9950%** (51/56/154/14); calculator calls 0/7/0/0; MBPP literal returns 0/91 | 39 |
| 2026-12-10 | [`20261210-achkrou-c4-rl-m20r-a01`](records/20261210-achkrou-c4-rl-m20r-a01/review.md) | 5267192 | `c6f045a` | `20261210-achkrou-c4-rl-m20.json` (`rl/pt10f1-achkrou`) | Campaign 4 Run 3: exact repeat of m20 (same recipe, new ID; differs only by GPU nondeterminism) | completed: RL + full-638 evaluation; C_total 2.4326e18 | **39.1302%** (50/59/152/14); m20 mean 39.06; calculator calls 0/3/0/0 | 39 |
| 2026-12-10 | [`20261210-achkrou-c4-rl-m30-a01`](records/20261210-achkrou-c4-rl-m30-a01/review.md) | 5267391 | `3a1e140` | `20261210-achkrou-c4-rl-m30.json` (`rl/pt10f1-achkrou`) | Campaign 4 Run 4: dose test, native RL 3e7 math, 0 code | completed: RL + full-638 evaluation; C_total 2.4435e18 | **19.5864%** (46/53/21/8): code generation collapsed (86/638 hit 512 tokens); ladder stopped, Run 5 unused | 43 |
| 2026-12-11 | [`20261211-achkrou-c7-rl-pt16d-a01`](records/20261211-achkrou-c7-rl-pt16d-a01/review.md) | 5271763 | `527a93c` | `20261211-achkrou-c7-rl-pt16d.json` (`pt/pt10f1-fullbudget-achkrou`) | Campaign 7: native RL 2e7 math from amoussi's full-budget PT16-D control SFT768 | executed; 59/62/126/10, **36.4165%**; calls 0/5/0/0 | 2.9615e18 | awaiting review |
| 2026-12-10 | [`20261210-achkrou-c5-calcmask-a01`](records/20261210-achkrou-c5-calcmask-a01/review.md) | 5268997 | `9ee2aa7` | `20261210-achkrou-c5-calcmask.json` (`exp/calc-mask-achkrou`, local) | Campaign 5 Run 1: control SFT on PT10-F1 + `--mask-inline-results=1 --tool-call-weight=4.0` | executed; 36/52/150/12, **35.3902%**; calculator calls 0/225/0/0 (A=0 → mask track concluded) | 2.4116e18 | awaiting review |
| 2026-12-10 | [`20261210-achkrou-c5-rep48-a01`](records/20261210-achkrou-c5-rep48-a01/review.md) | 5270088 | `516e95d` | `20261210-achkrou-c5-rep48.json` (`exp/calc-mask-achkrou`, local) | Campaign 5 Run 2 (fallback): SFT mixture `gsm8k_full:4,mbpp_full:8,…` (declared deviation from the 2-copy cap) | executed; 47/50/138/7, **33.5515%**; calls 0/12/0/0; no MBPP training-solution copies | 2.4116e18 | awaiting review |
| 2026-12-11 | [`20261210-achkrou-c5-rl-rep48m20-a01`](records/20261210-achkrou-c5-rl-rep48m20-a01/review.md) | 5270728 | `c2be1a7` | `20261210-achkrou-c5-rl-rep48m20.json` (`exp/calc-mask-achkrou`, local) | Campaign 5 Run 3: native RL 2e7 math from rep48 step 768 | executed; 68/65/139/5, **38.3030%**; calls 1/1/0/0 | 2.4325e18 | awaiting review |

**achkrou campaign 3, Phase A (2026-12-10, read-only CPU analysis, no Slurm job, branch `sft/arith-tool-achkrou`):** [Arithmetic tool-use, MBPP and tool-supervision diagnostics](analysis/20261210-arith-tool-diagnostics/report.md). The control makes 0 calculator calls on all 638 problems; Arithmetic losses are wrong mental computation; tool-call tokens are ≈0.061% of supervised tokens, all of them GSM8K. The proposed synthetic arithmetic data (Phase B) is forbidden by README §8.3 and was not started. Awaiting independent scientific review. **Phase B′ (same report, CPU only, no job):** handout rule check (loss changes not forbidden; repetition allowed; team checkpoint allowed with lineage); native-loader mask audit is clean (575/575 calls supervised, outputs masked, IDs match the engine); optional `--tool-call-weight` implemented (default path unchanged), not run; amoussi's PT10-F1 base verified as a candidate parent. The propensity probe (2b) and a fresh packing proof need a GPU allocation and await the user.

**achkrou campaign 4 (2026-12-10, branch `rl/pt10f1-achkrou`, 4 of 5 authorized GPU jobs):** [study plan and results](studies/rl_pt10f1_20261210.md). Native (fixed) RL from amoussi's PT15-F1 SFT768 (start re-evaluated: 36.26%). 1e7+1e7 → 37.29; math-only 2e7 → 38.99 and 39.13 on an exact repeat (mean 39.06, +2.80); math-only 3e7 → 19.59 (code collapse). Calculator use stayed near zero in every run, so the gain is not tool use; code RL taught the MBPP visible-answer shortcut. The 32% → 36% rise is amoussi's pretraining; achkrou's contribution is RL, 36.26% → 39.06%. The two 2e7 runs share RL seeds (GPU nondeterminism only). Durable home backups (SHA256-verified) of both 2e7 checkpoints and of the start: `/home/achkrou/cs433-llm/backups/` (see [people/sft.md](people/sft.md#campaigns-14-at-a-glance-achkrou-2026-12-09--2026-12-10)). Awaiting independent scientific review.

**achkrou campaign 7 (2026-12-11, branch `pt/pt10f1-fullbudget-achkrou`, pushed, 1 of 8 authorized GPU jobs):** [study](studies/fullbudget_pt10f1_20261211.md). amoussi had already run the full-budget F1 base (PT16-D, 6480 steps, control SFT 35.77%, 98.02% of B), so it was not duplicated; math-only RL 2e7 on it gave 36.42% (Arithmetic 59, Python Math 126), below campaign 4's 39.06% mean. Calculator data in pretraining is forbidden (handout §7 rule 2). Awaiting independent scientific review.

**achkrou campaign 8 (2026-12-11, branch `docs/report-achkrou`, documentation, report material and reproducibility; no experiment aimed at the score):** [report material](report/README.md) with [methodology](report/methodology.md), [analysis](report/analysis.md) (paired bootstrap, error taxonomy, RL collapse, MBPP shortcut, decontamination re-check: 0 flagged), [compute](report/compute.md), [limitations](report/limitations.md), [outline](report/outline.md), figures and generated tables. Runner `runs/experiment.sh` (amoussi's, extended with RL, evaluation and packaging), `scripts/verify_runner.py` 40/40, [`REPRODUCE.md`](../REPRODUCE.md). Kuma reproduction jobs: tiny a01–a03 failed on tiny-mode configuration (recorded), tiny a04 passed end to end through `evaluate --submission`, full-scale rerun `20261211-achkrou-c8-full-a01` (job 5273567, 8 h 44 min) passed every check: data fingerprints 11/11 and tokenizer identical, pretraining/SFT ledger identical and RL within 6.5e-5, score 39.45 vs 39.13 (paired bootstrap Δ +0.32, 95% CI [−3.04, +3.62]), no collapse, `evaluate --submission` `status: OK, within budget` with no data warnings; package backed up to home and SHA256-verified ([reproducibility](report/reproducibility.md)). Weights are not bitwise identical (step-418 SHA256 differs). The rerun package carries the pre-correction data card; repackage before submission. Awaiting independent scientific review.

**achkrou campaign 5 (2026-12-10/11, branch `exp/calc-mask-achkrou`, local only, 3 of 4 authorized GPU jobs):** [study plan and results](studies/calcmask_20261210.md). Inline-result loss mask + 4× call weight on amoussi's PT10-F1 control SFT: 35.39%, 0/200 Arithmetic calls (calls appear only in GSM8K-format answers), so the mask track stopped. Declared GSM8K×4/MBPP×8 repetition SFT: 33.55%. Math-only RL 2e7 on it: 38.30% (Arithmetic 68, GSM8K 65; code weak). No lineage beat 39.06%; Run 4 skipped. Awaiting independent scientific review.



**Code-cap scheduling recovery:** [receipt](launches/20261208-codecap-scheduler-recovery.json).
Preparation5233394 passed all scientific stages and archive/export checks, then
failed on supplemental W&B artifact-upload timeout. Initial model submissions
5233395/5233396 cancelled before execution (zero runtime/no attempt output).
After full prep/source/archive verification, first model executions resubmitted
as5233633/5233634; both RUNNING initialization. Reserved experiment IDs,
frozen parameters and sourcef4a94bf unchanged; no training work lost or rerun.
Original failed/cancelled history retained; no quality result yet.

For a clean colleague handoff, start with [HANDOFF.md](HANDOFF.md): all33 completed
candidate designs, lessons, exact recipe links, reproduction instructions and the
[reusable SFT control stage](../configs/sft/control_coverage768_v1.json).

**8 December fixed-code study submitted:** [receipt](launches/20261208-vagrawal-codecap-01.json).
Models5233395/5233396 (PT70/75%B +same controlSFT768) wait on shared prep5233394,
which waits on fresh smoke5233393 RUNNING. Both FLOP checks passed; full smoke
in progress. FineWeb14%B fixed; identical maximal safe code quota under native
two-pass cap; residual unique FineMath. Totals80.3869%/85.3773%B;40 tests pass
locally/Kuma; no results yet. Earlier contract jobs stay held.
[Study](studies/codecap_two_pass_20261208.md).

**8 December completed mixture results:** all3 COMPLETED/0:0, all9 stages/full638
and protocol gates pass. More-code32.185243%, more-math33.361133%,
combined33.754971% vs control32.154762%; all80.386899%B, same controlSFT768.
All paired conditional95% intervals include zero; no reference promotion.
No MBPP gain (11/9/11 correct vs13). No running jobs;5229947/5229952 held.
[Full results, all4 counts, source proportions, stage budgets and limitations](analysis/20261208-mixture-results.md).

| Design | PT web/math/code token shares | Overall | Δ control (pp) | Arithmetic /200 | GSM /147 | Python-math /200 | MBPP /91 |
|---|---|---:|---:|---:|---:|---:|---:|
| Frozen control768 | 57.14/28.57/14.29 | 32.154762% | +0.000000 | 28 | 49 | 134 | 13 |
| More code | 30/28.57/41.43 | 32.185243% | +0.030481 | 25 | 48 | 143 | 11 |
| More math | 30/55.71/14.29 | 33.361133% | +1.206371 | 30 | 53 | 145 | 9 |
| More math + code | 20/45.71/34.29 | 33.754971% | +1.600209 | 43 | 44 | 143 | 11 |


**8 December live check:** smoke5229945, capacity/packing5229946, reasoning5229948
and complete contract audit5230058 COMPLETED/0:0, all recorder stages pass.
All three mixture jobs now RUNNING: more-code5229949 at64/5176,
more-math5229950 at63/5176; both5229951 initializing. Partial prep5229947 and premature selection5229952 remain JobHeldUser.
No new official candidate scores. All446 MBPP references pass source tests;
3633/37784 Magicoder assistant targets truncate. Reasoning audit eligible140/373;
inside-call copying is much easier than first introduction, but supplied-prefix
generation scores are worse and require raw-trace review. No causal/promotion
claim or automatic selector. Independent review pending.
[Status snapshot](analysis/20261208-study-status.json);
[reasoning evidence](records/20261207-vagrawal-research-01-reasoning-a01/review.md);
[contract evidence](records/20261207-vagrawal-python-contract-02-audit-a01/review.md).

**Audit-first correction:** [details](studies/python_contract_audit_correction_20261207.md). Python-contract prep5229947
is partial; predefined selector5229952 requires a hold pending complete audit
and a justified frozen design. Hold CONFIRMED: PENDING/JobHeldUser, zero runtime.
Full read-only audit5230058 submitted from tested immutable commitbca9c15;
partial prep5229947 also held. Other jobs unchanged. No audit findings yet.

**7 December study submitted:** [launch receipt](launches/20261207-vagrawal-research-01.json). Smoke5229945 RUNNING;
PT prep5229946, contract prep5229947 and reasoning audit5229948 depend on smoke.
Candidates: more-code5229949, more-math5229950, both5229951, contractSFT5229952,
all awaiting successful respective prep. Three PT token-share mixtures
30/28.57/41.43,30/55.71/14.29,20/45.71/34.29 followed by unchanged controlSFT768;
contract arm changes only within-Magicoder selection at fixed occupied shares.
All estimated80.3869%B; reference unchanged; no quality results yet.
[Study plan](studies/reasoning_contract_mixtures_20261207.md).

Current cross-study view: **[all30 completed candidate designs](SUMMARY.md)**.
Use [working reference v2](controls/working_reference_v2.json) for prospective
comparisons: original40/20/10 base5176 + coverage-first SFT768,32.1548% overall.
Original baseline and all failed attempts remain below; independent scientific
review is pending. Older chronological progress notes are historical snapshots.

Latest analysis: [RL50M reward-collapse investigation](analysis/20261205-rl-collapse/report.md), including requested hybrid500 full official diagnostic. Original final selections retained.

Earlier completed follow-ups: [duration and mixture results](studies/sft_followup_2026-12-03.md#completed-results).
Coverage correction and all three follow-ups finished. The recovered old-pool
[complete-Magicoder retry](records/20261202-vagrawal-codecomplete-01-sft-a05/review.md)
scored25.0368%; it is not a full-fit test against the new32.15% control.

| Attempt / evidence | Owner | Track | Control | Execution / review | Final score (%) | C_total / B | Conclusion |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [20261130-vagrawal-baseline-04-smoke-a01](records/20261130-vagrawal-baseline-04-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | diagnostic | not applicable | Pipeline infrastructure phase. |
| [20261130-vagrawal-baseline-04-baseline-a01](records/20261130-vagrawal-baseline-04-baseline-a01/analysis.md) | vagrawal | baseline | none | executed / awaiting review | 5.965 | 0.3523 | Local baseline; inspect errors before scaling. |
| [20261130-vagrawal-baseline-01-smoke-a01](records/20261130-vagrawal-baseline-01-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | diagnostic only | N/A | Small end-to-end smoke passed. |
| [20261130-vagrawal-baseline-01-prep-a01](records/20261130-vagrawal-baseline-01-prep-a01/review.md) | vagrawal | baseline preparation | none | interrupted / invalid | N/A | N/A | Shared course work quota full; no model training. |
| [20261130-vagrawal-baseline-03-smoke-a01](records/20261130-vagrawal-baseline-03-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | N/A | N/A | End-to-end diagnostic passed; 5m36s. |
| [20261130-vagrawal-baseline-03-prep-a01](records/20261130-vagrawal-baseline-03-prep-a01/review.md) | vagrawal | prep | none | executed / awaiting review | N/A | N/A | Baseline data and default tokenizer prepared and archived. |
| [20261130-vagrawal-baseline-03-baseline-a01](records/20261130-vagrawal-baseline-03-baseline-a01/review.md) | vagrawal | baseline | none | failed / awaiting review | N/A | N/A | Prefill FLOP validation failed before training; no score. |
| [20261130-vagrawal-baseline-04-smoke-a01](records/20261130-vagrawal-baseline-04-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | diagnostic only | N/A | Corrected FLOP checks and full end-to-end smoke passed; 303 seconds. |
| [20261201-vagrawal-web2x-01-smoke-a01](records/20261201-vagrawal-web2x-01-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | diagnostic only | N/A | Passed before user-directed experiment replacement. |
| [20261201-vagrawal-web2x-01-data-a01](records/20261201-vagrawal-web2x-01-data-a01/review.md) | vagrawal | data / exposure | baseline-04 | interrupted / user-cancelled | N/A | incomplete attempt | Replaced with eight-shard unique corpus; no SFT or quality evaluation. |
| [20261201-vagrawal-mixprep-01-smoke-a01](records/20261201-vagrawal-mixprep-01-smoke-a01/review.md) | vagrawal | smoke | baseline-04 geometry check | failed / retained | diagnostic only | 0.00000661 | Audit output parent missing; dependent full runs cancelled. Retry a02. |
| [20261201-vagrawal-mixprep-01-smoke-a02](records/20261201-vagrawal-mixprep-01-smoke-a02/review.md) | vagrawal | smoke | a01 fix retry | executed / diagnostic gate passed | partial diagnostic only | 0.00000661 | All 41 tests, original smoke and source-count audit passed; full models pending. |
| [20261201-vagrawal-fineweb8-01-data-a01](analysis/20261201-fineweb8/report.md) | vagrawal | data / corpus+exposure | baseline-04 | executed / awaiting review | 8.371 | 0.6931 | Observed +2.406 pp vs one local control; within README baseline examples. Downstream compute benefit inconclusive. |
| [20261201-vagrawal-mixprep-01-prep-a02](records/20261201-vagrawal-mixprep-01-prep-a02/review.md) | vagrawal | data prep | baseline-04 assets | executed / awaiting review | N/A | no model training | Shared FineMath32/CodeParrot10 data, fixed tokenizer/SFT; downstream hashes checked. |
| [20261201-vagrawal-webmath-01-data-a02](analysis/20261201-mixtures/report.md) | vagrawal | data mixture | baseline-04; FineWeb-8 comparator | executed / awaiting review | 13.201 | 0.6931 | +4.830pp vs FineWeb-8; highest observed math score. |
| [20261201-vagrawal-webmathcode-01-data-a02](analysis/20261201-mixtures/report.md) | vagrawal | data mixture | baseline-04; FineWeb-8 comparator | executed / awaiting review | 14.060 | 0.7115 | +5.689pp vs FineWeb-8; highest observed code/overall. Mixture ranking unconfirmed. |

Append one linked row per attempt, including failures. Use `unknown` for missing
metrics and `diagnostic` for partial evaluations. Keep all four subset scores,
stage FLOPs, and selected checkpoint identity in the linked review. Add measured
numbers only from archived evidence. See [workflow](README.md).

## Launch snapshot: 2026-11-30

[Kuma submission receipt](launches/20261130-vagrawal-baseline-01.json): smoke job
`5134410` queued for priority; baseline pipeline `5134411` queued with
`afterok:5134410`. Source commit: `9df2ffd`. Both use `cs-433`, `l40s`, `academic`,
one GPU. This is a submission-time snapshot, not a live status or measured result.
The 2x exposure design has not been submitted. See [Kuma runbook](kuma.md).

## Home/scratch retry incident

Smoke `5135091` failed in quota preflight; dependent baseline `5135092` was
cancelled. See [failure evidence and correction](incidents/20261130-kuma-quota-check.md).
The migration is [checksum verified](migrations/20261130-work-to-home-scratch.json).
No baseline quality score exists yet.

## Corrected retry submission: 2026-11-30

[Submission receipt](launches/20261130-vagrawal-baseline-03.json): source
`000b558`, smoke **5135945** pending priority; baseline **5135946** pending
`afterok:5135945`, as checked immediately after submission. These are queue states,
not completed training. Both request one L40S under `cs-433` / `academic`.
The 22 workflow/storage tests passed locally and in the pinned Kuma environment.
Home quota headroom was 72.84 GiB; the frontend quota publisher was started.
No full baseline metric is available. The 2x study remains unsubmitted.

## Accounting correction retry

Baseline-04 reuses baseline-03 preparation and fixes only prefill accounting in
`nanochat/gpt.py`. Its smoke recipe adds official d4/256 and d12/1024 FLOP checks
before the original end-to-end smoke. No architecture, training FLOPs, stage
arguments, data or evaluation changes. See the [runbook](kuma.md).
No quality result exists yet; the retry is not a measured improvement.

## Baseline-04 FLOP checks

[Passing check evidence](checks/20261130-prefill-accounting/review.md):
d4/256 and d12/1024 official checks both report 0.00% error for training,
prefill and decode. Source `344f001`; 24 workflow tests passed locally and on
Kuma. [Submission receipt](launches/20261130-vagrawal-baseline-04.json)
records smoke job 5139186 and dependent baseline 5139187. Full smoke and training
status must be checked separately; these checks are not a quality result.

## Baseline-04 training started

Job **5139187** on `kl001` (`cs-433` / `l40s` / `academic`) passed budget and
full-architecture FLOP checks, then logged actual pretraining steps 0–2 with
finite losses 10.397865, 10.386414, 10.365295. Initial validation bpb: 3.319500.
This is an early execution snapshot, not a completed model or downstream score.
[Receipt](launches/20261130-vagrawal-baseline-04.json) and
[W&B](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/lpze5yqn).

## Baseline analysis and next scale study, 2026-12-01

[Detailed baseline assessment](analysis/20261201-baseline04/report.md),
[loss curves](analysis/20261201-baseline04/loss_curves.png), and
[lineage audit](analysis/20261201-baseline04/lineage_audit.json).
Final 5.965%, all 638 problems, budget 35.23%; independent review pending.
The 2x design uses a fresh 5040-step random-initialized model and the same data,
tokenizer and SFT procedure (planned 69.31% of B). User authorized temporary
scratch bulk retention; home/Git retain compact evidence and logs.

## 2x exposure submission: 2026-12-01

[Launch receipt](launches/20261201-vagrawal-web2x-01.json):
source `6dd3586`, smoke **5160498** running on `kl007`; scale **5160499**
waiting on smoke success, as checked immediately after submission. Both use
one L40S, `cs-433` / `academic`. Planned training 2.079321e18 FLOPs (69.31% B),
5040 steps from random initialization; same prepared data, tokenizer, SFT and
evaluation. All 28 local and pinned-Kuma checks passed. Bulk artifacts use the
user-authorized temporary scratch policy, with home/Git compact evidence.
No scale quality result exists yet. No additional experiment is auto-submitted.

## User-directed replacement: 2026-12-01

[Fixed-corpus attempt](records/20261201-vagrawal-web2x-01-data-a01/review.md)
was interrupted at the user’s request after 1210 allocated GPU-seconds, before
SFT/evaluation. No quality result exists; evidence and the last checkpoint are
retained. The replacement expands FineWeb 4 -> 8 shards at the same 5040-step
compute target and enforces one source pass. Tokenizer bytes and SFT stay fixed.
This changes corpus size and duration jointly relative to the baseline; it is
not an isolated repetition-versus-diversity comparison.

## Expanded-unique-data submission: 2026-12-01

[Launch receipt](launches/20261201-vagrawal-fineweb8-01.json): source
`78093b6`, branch `data/fineweb8-unique`. Smoke **5160634** running on `kl002`;
eight-shard preparation/training pipeline **5160635** pending smoke success at
submission check. Both use `cs-433` / `l40s` / `academic`, one GPU. All 32 tests
passed locally and on Kuma. Planned 5040 steps / 2.642B tokens, 69.31% B;
first-pass-only guard enabled, fixed tokenizer and baseline SFT. Preparation
will measure actual unique counts and validate held-out/SFT/tokenizer identity.
No new quality result is available; old cancelled model weights are not reused.

Parallel mixtures authorized 2026-12-01: [design and execution gates](studies/parallel_mixtures_2026-12-01.md). No measured scores yet.

[Parallel-mixture launch receipt](launches/20261201-vagrawal-parallel-mixtures-01.json): smoke 5162715, shared prep 5162716, web/math 5162717, web/math/code 5162718. First smoke failed; its dependent full jobs were cancelled.

[Mixture retry 02](launches/20261201-vagrawal-parallel-mixtures-02.json): smoke 5162776 -> shared prep 5162777 -> independent web/math 5162778 and web/math/code 5162779. Fresh a02 attempts; model results pending.

[2026-12-01 scaling-law audit](analysis/20261201-scaling/report.md): parameter conventions, actual tokens/compute/batches, loss and LR curves, missing measurements and controlled SFT/data next steps. No measured capacity ceiling or locally fitted frontier.

[2026-12-01 deduplication assessment](analysis/20261201-dedup/report.md): existing exact-dedup counts, unknown residual near/partial duplication, exposure-weighted profiling protocol and same-compute experiment requirements. Analysis only; no new corpus or training.

[2026-12-01 answer forensics](analysis/20261201-answer-forensics/report.md): all 1276 original answers audited for parser/AST/difficulty properties, with curated semantic and degeneration examples. Full raw replay and all 582 original code executions reproduce without drift. Raw formatting is largely present; reasoning/contract failures dominate. Job 5166637 failed only in the SFT profiler; profile-only retry 5167029 completed. Supervision 74.31%, padding 1.334%; nominal SFT targets 78.90% chat /1.05% MBPP. No new training.

[User-authorized six-source SFT scaling](studies/sft_scaling_2026-12-01.md): shared Web+Math+Code pretraining parent,384/768 new SFT updates,75.1937%/80.3869% total budget. Same new source proportions; fresh smoke/preparation gates; no measured new quality result.

SFT revision02: user requested20% chat (up from9.75% proposal); task-source ratios preserved proportionally. Initial model/prep jobs cancelled pending; initial smoke stopped after105 allocated seconds, no new full model trained. Fresh smoke/prep/model IDs required.

[SFT revision02 launch](launches/20261201-vagrawal-sftscale-02.json): smoke5167793 pending resources; prep5167794 then models5167795/5167796 pending dependencies. Chat20%, total budget75.1937%/80.3869%. 48 checks pass; no new training/evaluation result. Superseded first smoke interrupted at user request, evidence retained.

[New pretraining scale/filter study](studies/pretrain_scale_filter_2026-12-01.md): scale85 targeted math exposure at84.9986% total, basic FineWeb selection at matched71.15%; ORIGINAL85-step SFT remains fixed. Fresh smoke and filtered-capacity gates; launch preparation, no new scores.

[Scale85/basicfilter launch](launches/20261201-vagrawal-pretrain-next-01.json): smoke 5167940 pending priority; scale85 5167942 awaits smoke; filter-prep 5167941 awaits smoke and filter model5167943 awaits prep. Two models, original85-step SFT, totals84.9986%/71.1500%;52 checks pass. No new quality result.

[Completed SFT scaling, 2026-12-02](analysis/20261202-sft-scaling/report.md): official full638 scores23.047%/25.951% at384/768 updates, versus14.060% old SFT. Same pretraining parent, budgets75.19%/80.39%. All jobs passed, hashes/lineage checked; independent review pending. Extra768vs384 gain inconclusive; held-out loss worsens late.

[Four-model diagnostics, 2026-12-02](analysis/20261202-four-model-diagnostics/report.md): saved answers/lineages/losses/difficulty and paired changes audited for original plus four new models. SFT primarily improves numeric program behavior; general contracts/3-digit/signed arithmetic remain weak. [Raw/sandbox/intermediate diagnostics completed](analysis/20261202-four-model-diagnostics/completed_diagnostics.md) as5171641: zero final replay/execution drift; 768-run aggregate rises20.36% ->25.95% despite worsening bpb, MBPP fluctuates7/1/3/6. Formatting/caps secondary. Archive destination verified, no new training, independent review pending.

[Independent code-focus study, 2026-12-02](studies/code_focus_independent_2026-12-02.md): three authorized treatments; fresh30/20/20 pretraining +original SFT85, and Python-focused SFT384/768 from original parent. Fixed source pools, matched controls, smoke/capacity/packing gates; launch preparation, no new results.

[Code-focus submission](launches/20261202-vagrawal-codefocus-01.json): source589eae8; smoke5172549, prep5172551, exactly three model experiments5172552/5172553/5172555.57 tests and all budget/command checks pass; fresh runtime gates precede training. No new performance claim.

Code-focus fresh smoke5172549 completed4m31s/exit0; both FLOP checks and full
provided pipeline passed. [Smoke evidence](records/20261202-vagrawal-codefocus-01-smoke-a01/review.md).
Preparation5172551 running; three main jobs remain gated, no new quality results.

[Completed code-focus analysis](analysis/20261202-codefocus-results/report.md),2026-12-02:
all three new models complete; no reliable mixture gain. Code-heavy base improves
heldout code bpb13.5% but not MBPP; source/target mismatch, incomplete supervision
and task regressions motivate isolated SFT quality/transfer studies at80.39%B.
Matched-total allocation framework and primary literature included. Diagnostics
5179673/5179812 completed with no training, raw/code outcomes reproduce. Independent
review pending; source/score/hash evidence and contributor summaries updated.

## Authorized SFT quality/parent/90% follow-up, 2026-12-02

[Protocol](studies/sft_quality_scale_2026-12-02.md): four distinct model experiments; shared smoke/preparation. [Revision03 receipt](launches/20261202-vagrawal-sftquality-03.json): smoke5181018 pending resources; prep5181019 and models5181020–5181023 gated. Source871fe38,70 local/pinned checks pass. [Revision02 smoke](records/20261202-vagrawal-sftquality-02-smoke-a01/review.md) interrupted by scheduler warning after885 seconds; descendants cancelled before full-model training. One-hour/five-minute-warning retry reuses raw caches. [Cancelled revision01](launches/20261202-vagrawal-sftquality-01.json) retained,35 GPU-seconds. No new performance result.

### Follow-up status, 2026-12-02 23:43 CET

[Snapshot and two-job retry receipt](launches/20261202-vagrawal-sftquality-04.json).
[Smoke](records/20261202-vagrawal-sftquality-03-smoke-a01/review.md) and
[preparation](records/20261202-vagrawal-sftquality-02-prep-a02/review.md) completed.
Code-parent SFT5181022 at482/768, scale90 pretraining5181023 logged402/5545; no
new full evaluation score. Selection jobs5181020/5181021 scheduler-cancelled
by0/Dependency; replacements5181570/5181571 pending Resources/Priority after
completed-gate checks. No hypothesis/source/config change, no new smoke needed.

### Selection queue check, 2026-12-03

[Fresh chat-only retry receipt](launches/20261203-vagrawal-sftquality-05.json):
chat5181570 scheduler-cancelled by0 after112 seconds, no batch logs or recorder.
Underlying cause remains unknown; nodekl017 not reported failed/drained. New
chat5181659/a05 pending Priority, same frozen source/config/gates. Magicoder
5181571 healthy PENDING Priority with no dependency; kept unchanged.

### Code-heavy parent +balanced SFT768 completed, 2026-12-03

[Review](records/20261202-vagrawal-codeparent-01-sft-a03/review.md),
[mechanical comparison](analysis/20261203-codeparent-result.json). Job5181022
COMPLETED1h10m37s, all stages exit0. Overall25.9351% versus matched25.9511%;
arithmetic14/200, GSM38/147, Python122/200, MBPP9/91. All638 official outputs,
selected final768/ledger/source/runtime checks pass;80.3869%B. Observed code/math
trade-off, no established overall gain. Archive181 files verified; awaiting
independent scientific review.

### Overnight completed results and temporary-space recovery, 2026-12-03

[Scale90](records/20261202-vagrawal-scale90-01-integration-a03/review.md)
completed5545+1109 steps,25.5063% overall,89.989%B; all638 full evaluation
and lineage checks pass. [Comparison audit](analysis/20261203-scale90-result.json).
No established overall improvement against25.9511% balanced control.
[Code completeness failure](records/20261202-vagrawal-codecomplete-01-sft-a04/review.md)
and [chat evaluation failure](records/20261202-vagrawal-chatcomplete-01-sft-a05/review.md)
areENOSPC creating official code-evaluator temporary files, not a fabricated0%
score. [Recovery receipt](launches/20261203-vagrawal-sftquality-06.json):
chat final768 evaluated only (5183257); code retrained faithfully for768 (5183258)
because final save was prevented, last snapshot750. Failed evidence preserved.

### Chat evaluation recovery completed, 2026-12-03

[Review](records/20261203-vagrawal-chatcomplete-eval-01-sft-a01/review.md),
[audit](analysis/20261203-chatcomplete-result.json). Job5183257 completed4m20s,
exact saved768/full638, no training:24.9016% overall, arith18/GSM40/Python118/
MBPP4. No established gain against25.9511% control. Producer failure retained.
Code-completeness retry5183258 is RUNNING SFT; its previous attempt lacked768.

## Coverage correction launch,2026-12-03

[Receipt](launches/20261203-vagrawal-coverage-01.json): smoke5185042 ->prep5185043
-> corrected SFT384/768/1109 jobs5185044/5185045/5185046. Full eligible catalog
coverage replaces capped repetition, with at most two GSM/MBPP copies. All quality
claims pending gates/execution/evidence review; original exposure records retained.

## Coverage-first completion,2026-12-03

All five jobs completed; empty queue is expected. [Status/integrity evidence](analysis/20261203-coverage-completion.json).

| Attempt | Execution / scientific review | Final score | C_total / B |
|---|---|---:|---:|
| [20261203-vagrawal-coverage-01-smoke-a01](records/20261203-vagrawal-coverage-01-smoke-a01/review.md) | executed / awaiting review | diagnostic / preparation | not a candidate |
| [20261203-vagrawal-coverage-01-prep-a01](records/20261203-vagrawal-coverage-01-prep-a01/review.md) | executed / awaiting review | diagnostic / preparation | not a candidate |
| [20261203-vagrawal-coverage384-01-sft-a01](records/20261203-vagrawal-coverage384-01-sft-a01/review.md) | executed / awaiting review | 25.3798% | 0.751937 |
| [20261203-vagrawal-coverage768-01-sft-a01](records/20261203-vagrawal-coverage768-01-sft-a01/review.md) | executed / awaiting review | 32.1548% | 0.803869 |
| [20261203-vagrawal-coverage90-01-sft-a01](records/20261203-vagrawal-coverage90-01-sft-a01/review.md) | executed / awaiting review | 31.5108% | 0.899890 |

[Pretraining repetition audit and capacity-bounded SFT next-step proposals](studies/sft_coverage_correction_2026-12-03.md#pretraining-repetition-audit-and-next-step-proposals),2026-12-03: eight completed parents checked; CodeParrot cycling in the code-heavy parent is the one exception. No new jobs submitted.

[Authorized matched-parent1109 and two768-step mixture follow-ups](studies/sft_followup_2026-12-03.md),2026-12-03. Exactly three policy experiments, separate smoke/preparation gates, source novelty and original full evaluation preserved. No follow-up results yet.

## SFT follow-up launch,2026-12-03

[Receipt](launches/20261203-vagrawal-sftfollow-01.json): fresh smoke5187076 ->
long1109 policy5187078 and mixture prep5187077 -> MetaMath/Magicoder768 policy
5187079 /TinyGSM768 policy5187080. Exactly three policy experiments; initial
queue statuses pending, all actual gates and quality outcomes to be recorded.

## SFT follow-up completion

All five jobs completed/exit0:0; no failures or relaunches. [Completion and paired evidence](analysis/20261203-sft-followup-results.json).

| Attempt | Execution / review | Final score | C_total / B |
|---|---|---:|---:|
| [20261203-vagrawal-sftfollow-01-smoke-a01](records/20261203-vagrawal-sftfollow-01-smoke-a01/review.md) | executed / awaiting independent review | diagnostic / preparation | not a candidate |
| [20261203-vagrawal-sftfollow-01-prep-a01](records/20261203-vagrawal-sftfollow-01-prep-a01/review.md) | executed / awaiting independent review | diagnostic / preparation | not a candidate |
| [20261203-vagrawal-sftlong-01-sft-a01](records/20261203-vagrawal-sftlong-01-sft-a01/review.md) | executed / awaiting independent review | 32.2259% | 0.849986 |
| [20261203-vagrawal-sftmetacode-01-sft-a01](records/20261203-vagrawal-sftmetacode-01-sft-a01/review.md) | executed / awaiting independent review | 31.1504% | 0.803869 |
| [20261203-vagrawal-sfttiny-01-sft-a01](records/20261203-vagrawal-sfttiny-01-sft-a01/review.md) | executed / awaiting independent review | 28.7709% | 0.803869 |

## Reconciled comparison dashboard,2026-12-03

[SUMMARY.md](SUMMARY.md) reconciles21 completed designs, all four subset counts,
P/SFT/total compute, old repeated versus coverage-first protocols, the fixed
working reference and isolated next-study proposals. No new training submitted.
The old complete-code a05 compact export was recovered: job5183258
COMPLETED/0:0;49 local indexed hashes and remote archive anchor match; final768
25.036826%, selected SHA recorded in its linked review. Awaiting independent review.

| Attempt / evidence | Owner | Track | Control | Execution / review | Final score (%) | C_total / B | Conclusion |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [20261202-vagrawal-codecomplete-01-sft-a05](records/20261202-vagrawal-codecomplete-01-sft-a05/review.md) | vagrawal | SFT selection, old capped pools | old balanced768-a02 | executed / awaiting review | 25.0368 | 0.803869 | Complete Magicoder did not improve point estimate vs25.9511% old control; new coverage-control comparison remains missing. |

## Authorized coverage-first transfer,2026-12-03

[Design](../configs/studies/20261203-vagrawal-coverage-codeparent-01.json) and
[receipt](launches/20261203-vagrawal-coverage-codeparent-01.json): exactly one
code-heavy30/20/20 base5176 + new coverage SFT768, compared against32.1548%
original-parent control. Smoke5188405 initially PENDING Priority; policy5188406
PENDING afterok smoke. Source0cedcff, pinned30 SFT+9 recorder checks passed,
80.3869%B. No new result or independent review. Structural/difficulty analysis
remains unlaunched pending user green light.

## Parent-transfer a01 failure

| Attempt / evidence | Owner | Track | Control | Execution / review | Final score (%) | New training | Conclusion |
|---|---|---|---|---|---|---|---|
| [20261203-vagrawal-coverage-codeparent-01-smoke-a01](records/20261203-vagrawal-coverage-codeparent-01-smoke-a01/review.md) | vagrawal | smoke | diagnostic | executed / awaiting review | diagnostic only | tiny smoke only | Job5188405 completed5m36s; all stages exit0. |
| [20261203-vagrawal-coverage-codeparent-01-sft-a01](records/20261203-vagrawal-coverage-codeparent-01-sft-a01/review.md) | vagrawal | SFT parent transfer | coverage768 | failed admission / awaiting review | unavailable | zero policy updates | Job5188406 rejected stale packing observer; faithful a02 regenerates proof. |

Faithful a02 [retry receipt](launches/20261203-vagrawal-coverage-codeparent-02.json):
smoke5188525 then SFT5188526 afterok,source610028f. New current-observer CPU
packing replay is mandatory before policy updates and must match control
exposure. Pinned31 SFT+9 recorder checks passed. Scientific settings unchanged;
no quality result yet.

## Completed parent-transfer retry

| Attempt / evidence | Owner | Track | Control | Execution / review | Final score (%) | C_total/B | Conclusion |
|---|---|---|---|---|---|---|---|
| [20261203-vagrawal-coverage-codeparent-01-smoke-a02](records/20261203-vagrawal-coverage-codeparent-01-smoke-a02/review.md) | vagrawal | smoke | diagnostic | executed / awaiting review | diagnostic only | N/A | Job5188525 completed5m21s, all stages0. |
| [20261203-vagrawal-coverage-codeparent-01-sft-a02](records/20261203-vagrawal-coverage-codeparent-01-sft-a02/review.md) | vagrawal | SFT parent transfer | coverage76832.1548% | executed / awaiting review | 30.164835 | 0.803869 | All768 updates/full638 and fresh packing proof pass; -1.9899pp vs original parent; keep existing reference. |

## Authorized selection batch submitted,2026-12-04

[Receipt](launches/20261204-vagrawal-selection-01.json) and
[design](../configs/studies/20261204-sft-selection-v1.json). Sourcea7de9c0;
40 SFT+9 recorder checks passed in the pinned environment. Smoke5190958
RUNNING; prep5190959 and model5190960/5190961/5190962 PENDING Dependency.
Exactly three policy experiments, plus shared smoke/preparation. All l40s/
cs-433/academic with mandatory W&B;80.3869%B per candidate. Current native
packing/capacity proofs are pending, no quality result or independent sign-off.

## Selection batch completed,2026-12-04

All five jobs completed/0:0. [Comparison and provenance](analysis/20261204-selection-results.json).
No relaunch.173 compact hashes and all archive anchors checked; awaiting independent review.

| Attempt / review | Track | Execution/review | Overall % | C_total/B |
|---|---|---|---:|---:|
| [20261204-vagrawal-selection-01-smoke-a01](records/20261204-vagrawal-selection-01-smoke-a01/review.md) | smoke | executed / awaiting review | diagnostic/prep only | N/A |
| [20261204-vagrawal-selection-01-prep-a01](records/20261204-vagrawal-selection-01-prep-a01/review.md) | prep | executed / awaiting review | diagnostic/prep only | N/A |
| [20261204-vagrawal-complete-01-sft-a01](records/20261204-vagrawal-complete-01-sft-a01/review.md) | complete | executed / awaiting review | 32.435243 | 0.803869 |
| [20261204-vagrawal-diverse-01-sft-a01](records/20261204-vagrawal-diverse-01-sft-a01/review.md) | diverse | executed / awaiting review | 30.894558 | 0.803869 |
| [20261204-vagrawal-moderate-01-sft-a01](records/20261204-vagrawal-moderate-01-sft-a01/review.md) | moderate | executed / awaiting review | 29.895866 | 0.803869 |

## Read-only research diagnostics,2026-12-05 — executed

[Report](analysis/20261205-research-diagnostics/report.md),
[plan](analysis/20261205-research-diagnostics/plan.md),
[launch](launches/20261205-vagrawal-research-01.json),
[retry](launches/20261205-vagrawal-research-retry-01.json). Initial source62e23b5;
retry0eafcf9;9 research+9 recorder checks passed for retry. No policy updates,
0.845833 allocated GPUh including failure. All original final selections retained.

| Attempt / review | Job | Scope | Execution / scientific review |
|---|---:|---|---|
|[trajectories01](records/20261205-vagrawal-trajectories-01-diagnostic-a01/review.md)|5210146|Seven raw replays,2037 sandbox outcomes,eight intermediate evaluations|Executed / awaiting review|
|[likelihood01](records/20261205-vagrawal-likelihood-01-diagnostic-a01/review.md)|5210147|Optimizer filename-sensitive hash admission|Failed before inference / awaiting review|
|[likelihood02](records/20261205-vagrawal-likelihood-02-diagnostic-a01/review.md)|5210168|Corrected import;11 matched weight/source probes|Executed / awaiting review|
|[RLreadiness01](records/20261205-vagrawal-rlreadiness-01-diagnostic-a01/review.md)|5210148|Native rollout/reward probe, no updates|Executed / awaiting review|


## Native RL batch authorized,2026-12-05

[Design](studies/native_rl_20261205.md).
Four independent control768 starts: math10 (10M/0), hybrid10 (5M/5M),
math50 (50M/0), hybrid50 (25M/25M) native math/code tokens. Estimated lineage
80.7351% for10M and82.1281% for50M. Fixed native rewards/data/sampler/optimizer/LR,
no SFT/pretraining changes. One shared provided-pipeline+native-RL smoke gates
all four on cs-433/l40s. Preparation only; no new quality results. Awaiting review.


## Native RL batch submitted,2026-12-05

[Authoritative receipt](launches/20261205-vagrawal-native-rl-01.json), source96735a5.25 pinned checks passed on Kuma.
All jobs cs-433/l40s/academic,oneGPU8CPU. Exactly four candidate experiments plus
one shared diagnostic smoke, no other policy experiments. Initial queue state:

| Arm | Job | Estimated lineage cost | Initial state |
|---|---:|---|---|
|smoke|5210491|shared diagnostic gate|running at submission|
|math10|5210492|80.7351% B|queued afterok:5210491|
|hybrid10|5210493|80.7351% B|queued afterok:5210491|
|math50|5210494|82.1281% B|queued afterok:5210491|
|hybrid50|5210495|82.1281% B|queued afterok:5210491|

10M/50M means total sampled tokens; hybrids split equally between native math and
code. All candidates independently start from the exact control768 weights.
The four are mutually independent after the shared smoke passes; Slurm controls
GPU availability. All metrics/quality results remain pending; source, native RL
and official evaluation unchanged. Preflight01's failed cache-producer admission
submitted no jobs and is retained separately. Scientific review pending.


### Native RL smoke passed; all four candidates training

Snapshot:2026-12-05 12:19 CET. [Actual training evidence](launches/20261205-native-rl-start-status-01.json).
Smoke5210491 completed5m06s exit0; all4 stages and archive verification pass.
Four candidate jobs5210492–5210495 are RUNNING, each past admission, budget,
FLOP check and actual native optimizer steps. Source96735a5; fixed original parent
SHA/tokenizer/data fingerprints reconcile in every admission record.25 preflight
checks passed. Training rewards are not official validation accuracy; all final
quality metrics remain pending, independent review pending.


## Math-only RL10M completed,2026-12-05

[Review](records/20261205-vagrawal-rl-math10-01-integration-a01/review.md), [audited comparison](analysis/20261205-rl-math10-result.json). Job5210492 completed/0:0,
14m45s. Preselected final RL210,10,012,957 actual math tokens/code0. All638
original official problems,oneGPU/batch256/default solver. Actual cumulative
80.7362%B; parent/tokenizer/ledger/data invariants and artifact hashes reconcile.

| Candidate | Arithmetic /200 | GSM /147 | Python-math /200 | MBPP /91 | Overall % |
|---|---:|---:|---:|---:|---:|
|Control SFT768|28|49|134|13|32.1548|
|Math RL10M|19|54|137|11|31.7057|

Delta-0.4491pp, conditional paired95% CI[-2.8692,+1.9710]pp. GSM gain is offset
by arithmetic/MBPP regressions; no established overall benefit. One fixed
checkpoint comparison cannot establish a general RL effect or training variance.
Keep original control. Other three jobs were RUNNING at this check; their scores
remain unknown. Execution complete; independent scientific review pending.


## Hybrid RL5M+5M completed,2026-12-05

[Review](records/20261205-vagrawal-rl-hybrid10-01-integration-a01/review.md),[audited comparisons](analysis/20261205-rl-hybrid10-result.json). Job5210493 COMPLETED/0:0,
23m35s; fixed final RL205. Actual5,026,241 math+5,017,184 code sampled tokens,
cumulative80.7435%B. Full638 original official evaluation and archive/lineage
checks pass; independent scientific review pending.

| Candidate | Arithmetic /200 | GSM /147 | Python-math /200 | MBPP /91 | Overall % |
|---|---:|---:|---:|---:|---:|
|Control SFT768|28|49|134|13|32.1548|
|Math RL10M|19|54|137|11|31.7057|
|Hybrid RL5M+5M|25|55|127|14|32.1999|

Hybrid-control+0.0451pp, conditional paired95% CI[-2.9986,+3.1353]pp.
Hybrid-math10+0.4942pp, CI[-2.3446,+3.3926]pp. No established overall gain;
GSM/MBPP count gains offset by arithmetic/Python-math losses. Preserve original
control. Both50M results remain pending; all completed raw outputs retained.

## Both50M RL finals completed; reward-collapse diagnostics authorized

Math50 job5210494:5.3520% (arithmetic2/200,GSM30/147,Python0/200,MBPP0/91),
final823,82.1101%B,58m14s. Hybrid50 job5210495:27.6328%
(16/200,49/147,134/200,2/91),final1135,82.1489%B,1h48m45s. Both COMPLETED/0:0,
all638 official problems and artifact/ledger checks pass; quality losses retained.
Requested hybrid500 evaluation and read-only collapse/novelty/source-reward study
are diagnostics, not a replacement for published finals. See experiments/analysis/
20261205-rl-collapse/plan.md and final-results.json. Scientific review pending.


## RL50M diagnosis completed,2026-12-05

[Report and plots](analysis/20261205-rl-collapse/report.md),
[read-only attempt review](records/20261205-vagrawal-rl-collapse-01-diagnostic-a02/review.md).
Job5211596 COMPLETED/0:0,19m22s; all9 stages pass,103 destination files verified,
75 compact/raw hashes rechecked locally. No new policy updates or training FLOPs.
Earlier5211593 failed on expired frontend quota metadata before recorder/inference;
failed evidence retained, publisher refreshed for new a02. Independent review pending.

Requested hybrid500 full638 diagnostic:23/56/143/2 correct
(arithmetic/GSM/Python-math/MBPP),**30.8233%**,81.1921%B.
Math300/400 diagnostics32.0152%/30.0210%; original50M finals remain
math step 823: 5.3520% and hybrid step 1135: 27.6328%. Both final replays match all638 outputs and
correctness decisions exactly; intermediate measurements do not add candidate
designs or replace the preselected finals.

Exact sampler replay rejects a sudden unseen-SFT-data switch:prior consumed
fraction84–86%,epoch2 atglobal444(math)/936(hybrid),both after decline onset.
Same-prompt probes confirm math policy deterioration; math-only cap fraction
rises7.94% control→84.77% final. Hybrid500 native MBPP reward100% on fixed16
training prompts but all-source-tests pass6.25%; all16 references pass those tests.
Its official outputs88/91 direct visible-answer literal returns (final87/91),
versus0/91 control. Code reward rise is largely a displayed-test shortcut, not
established general Python improvement. All10 weight sets finite, full parent
ledger/model/tokenizer identities reconcile; precise gradient/optimizer cause
remains unmeasured. Fixed native algorithm/rewards protected and unchanged.
Keep32.1548% SFT control; no new50M policy training or checkpoint promotion.


## Authorized: one half-LR SFT arm and calculator-span audit,2026-12-05

[Design](studies/sft_half_lr_calculator_20261205.md). Original40/20/10 base5176
weights+optimizer and exact coverage768 data/training/evaluation; only
init_lr_frac0.8→0.4, final768 preselected, estimated80.3869%B. A separate read-only
audit compares genuine calculator spans across base and SFT200/400/600/768.
Fresh provided smoke gates both. No Python-contract audit or calculator training
intervention. Not yet submitted; no new score or independent scientific sign-off.


### Submitted: half-LR SFT and calculator-span audit

[Launch receipt](launches/20261205-vagrawal-half-lr-calculator-01.json),source23634f6.
Fresh smoke5211766 RUNNING; SFT5211767 and calculator audit5211768 initially
PENDING afterok smoke.24 focused checks passed locally and in the pinned cluster
environment; actual tiny and production FLOP checks pass with0.00% error.
One policy candidate only, identical coverage768 exceptinit_lr_frac0.8→0.4.
Original pretrained base5176 model/optimizer,not SFT768 continuation.
Independent audit does not alter data/loss or train a policy; Python-contract
audit deferred. Main job gates and quality/audit results still pending.


### Calculator audit completed; half-LR SFT past all admission gates

[Calculator report/plots](analysis/20261205-calculator-spans/report.md),
[launch receipt](launches/20261205-vagrawal-half-lr-calculator-01.json).
Smoke5211766 completed4m33s/0:0; calculator5211768 completed1m44s/0:0.55/29
archive files verified by wrapper,44 compact/raw hashes rechecked locally plus
source snapshots and all5 model/meta identities. No audit policy updates.

SFT768 predicts genuine call openings90.36%,closings99.91%,operator tokens99.63%
under reference prefixes;full-call conditional top1=1015/1162(87.35%).These are
not autonomous task accuracies. All22554 train+1162 heldout source calls match
native calculator references within1e-6;no GSM truncation/masking defect found.
About62% of expressions already occur in preceding assistant text,so low
expression loss can reflect copying. Broad format forgetting is not supported;
first introduction/planning and free-generation trajectories need separate study.
No calculator-loss weighting/data intervention or Python-contract audit launched.

Half-LR SFT5211767 passed exact parent/data/command admission,budget,production
FLOPs and539-second current native packing proof matching control exposure.
Native SFT stage started;quality unknown,final768 preselected,onlyinit_lr_frac
0.8→0.4. Keep32.1548% control;independent scientific review pending.


**Live SFT confirmation (17:23 CET):** [snapshot](launches/20261205-half-lr-calculator-status-01.json).
154/768 finite updates; latest metadata150 recordsinit_lr_frac0.4, original
pretraining optimizer loaded and native packing exactly matches the control.
[Training W&B](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-llm-sft/runs/wsldhxb4).
No final official score yet. Frozen post-run gate will check effective optimizer
initial LRs,final768 lineage/budget/full638; no control promotion.


## Half-LR SFT768 completed,2026-12-05

[Review](records/20261205-vagrawal-half-lr-01-sft-a01/review.md),[result and paired comparison](analysis/20261205-half-lr-result.json).
Job5211767 COMPLETED/0:0 in1h06m55s;all9 gates/evaluation pass,147 archive files
verified and67 compact/raw hashes rechecked locally. Full638 counts arithmetic25,
GSM44,Python-math119,MBPP12;**28.7797%** versus32.1548% control (-3.3751pp).
Paired conditional95% interval[-6.655613880167452, -0.03931024332810056]pp,not training
variance. Final768,all10 optimizer initial LRs exactly halved,other settings/data/
packing/parent identical;80.3869%B. Keep original0.8 control;no restart or promotion.
Independent scientific review pending. Calculator audit complete;Python deferred.
