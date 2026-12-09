# Pretraining contributor summary

Owner: **(your name)**. Stable owner slug: `pretraining`.
Scope: pretraining architecture/scale, optimizer setup, schedule/LRs, token budget; see
[ownership contract](../baseline.md). Data, SFT and evaluation stay as in the control.
Last updated: 2026-12-03. Status: **personal exploration**, not yet reviewed by a teammate. Control, PT01–PT06 executed (PT02A failed).

## Current findings

- PT01 (d14, full 3e18 budget) beat the Kuma control: FineWeb val bpb 0.9637 vs 1.0154, final 9.45 vs 5.06.
  This is one run each, personal exploration, not yet reviewed by a teammate.
- At the full budget, d16 (PT02B: bpb 0.9626, final 10.76) and d14 (PT01) are nearly tied; d12 with more tokens
  (PT02A, crashed at 68%) was trailing. 1−sqrt cooldown (PT03) and grad clipping (PT04) had no effect.
- PT05A/PT05B (d16 weight decay ×1.55 / LRs ×1.25): FineWeb val bpb 0.9629 for both vs 0.9626 for PT02B, so the
  automatic LR/WD settings are already fine. Their final scores (7.84, 9.11) vs 10.76 for PT02B show that **final-score
  noise between runs with the same bpb is ~3 points**, mostly from python_math (42–64 of 200).
- Budget curve for d14 (PT06): bpb 0.9974 at 50% of B, 0.9796 at 70%, 0.9637 at 100%. Final 6.91 / 9.62 / 9.45:
  70% and 100% are within noise, 50% is clearly lower. Pretraining could give up ~30% of B for other stages if they
  gain more than a 0.016 bpb loss costs; this has to be tested with the freed compute actually used.

Earlier PP01–PP03 work ([preprocessing.md](preprocessing.md)) was FineWeb filtering, i.e. the
data track, not this one; it ended with three negative/closed results.

Control: a **Kuma L40S rerun** of `configs/experiments/team_baseline_v1b.json` (unchanged recipe, new attempt ID),
so that every PT run is compared on the same hardware. `20261129-team-baseline-01-a02` (RunPod A100, final 6.93,
FineWeb val bpb 1.0150 at the end of pretraining; 0.8411 is the base model's bpb on the SFT val mixture at SFT step 0)
is a cross-hardware reference only.

## Planned experiments (recipes ready, uncommitted)

| ID | Recipe | Change vs control | Pretrain FLOPs | Question | Expected |
| --- | --- | --- | --- | --- | --- |
| PT01 | [pt01_d14_fullbudget](../../configs/experiments/pt01_d14_fullbudget.json) | d14, 4,936 steps (2.59B tokens, ~1.37 passes) | 2.949e18 | Does using the full budget with a rebalanced d14 help? | high |
| PT02A | [pt02a_d12_fullbudget](../../configs/experiments/pt02a_d12_fullbudget.json) | d12, 7,309 steps (3.83B tokens, ~2 passes) | 2.966e18 | Same compute: more tokens instead of size? (only if PT01 helps) | medium |
| PT02B | [pt02b_d16_fullbudget](../../configs/experiments/pt02b_d16_fullbudget.json) | d16, 3,467 steps (1.82B tokens) | 2.928e18 | Same compute: more size instead of tokens? (only if PT01 helps) | medium |
| PT03 | [pt03_sqrt_cooldown](../../configs/experiments/pt03_sqrt_cooldown.json) | `--warmdown-shape=sqrt` | 1.02e18 | Does a 1−sqrt LR cooldown lower pre-SFT val bpb? | small |
| PT04 | [pt04_gradclip](../../configs/experiments/pt04_gradclip.json) | `--grad-clip=1.0` | 1.02e18 | Does gradient clipping lower pre-SFT val bpb? | small |
| PT05A | [pt05a_d16_wd_horizon](../../configs/experiments/pt05a_d16_wd_horizon.json) | PT02B with `--weight-decay=0.434` (×1.551 = assumed/actual horizon, Wang & Aitchison 2024) | 2.928e18 | Is auto weight decay wrong for d16's shorter horizon? | small |
| PT05B | [pt05b_d16_lr_horizon](../../configs/experiments/pt05b_d16_lr_horizon.json) | PT02B with all pretraining LRs ×1.25 (Bjorck et al. 2024 predicts ×1.15–1.33) | 2.928e18 | Is auto LR wrong for d16's shorter horizon? | small |
| PT06A | [pt06a_d14_70pct](../../configs/experiments/pt06a_d14_70pct.json) | PT01 with 3,429 steps (69.98% of B in total) | 2.049e18 | Budget curve: cost of freeing 30% for other stages | – (measurement) |
| PT06B | [pt06b_d14_50pct](../../configs/experiments/pt06b_d14_50pct.json) | PT01 with 2,425 steps (49.99% of B in total) | 1.449e18 | Budget curve: cost of freeing 50% | – (measurement) |

All keep data, tokenizer, SFT and evaluation arguments identical to v1b (diffed argument by argument).
Budget gates pass (`within_nominal_budget: true`); FLOP checks pass at d14 and d16 (seq 256, as in v1b).
The same recipe gave 6.93 (A100) and 5.06 (Kuma) with the same FineWeb val bpb (1.0150 vs 1.0154), so final-score
gaps of ~2 points are noise (PT05 later showed up to ~3 points at equal bpb). All PT runs are judged first on FineWeb val bpb at the end of pretraining.

Source change: `scripts/base_train.py` (not protected) gains `--warmdown-shape {linear,sqrt}` and `--grad-clip`
(defaults keep the original behaviour; a 30-step CPU run without the flags gave identical losses). Clipping is
single-GPU only because gradients are averaged inside the protected optimizer.

## Experiment history

| Attempt / review link | Hypothesis and changes | Control | Four subset scores / final (%) | New training FLOPs / lineage FLOPs | Outcome and next action |
| --- | --- | --- | --- | --- | --- |
| 20261202-pretraining-control-kuma-a01 (Slurm 5165830) | Kuma control (v1b) | – | none | 0 | **Failed after 1 s**, before any stage: recorder refused a dirty tree because `runs/kuma_recipe.sbatch` wrote its Slurm log inside the checkout. Fix: `--output` outside the repo. Retried as -a02 (5165876). |
| 20261202-pretraining-control-kuma-a02 (Slurm 5165876) | Kuma control (v1b, unchanged) | – | mbpp_easy 1.10 / python_math 12.00 / arithmetic 1.00 / gsm8k_easy 6.12 → **5.06** (code 6.55, math 3.56) | 1.057e18 (35.2% of B) / same | Executed, COMPLETED in 3 h 21 min on one L40S. FineWeb val bpb 1.0154 (A100 a02: 1.0150). Only python_math differs from A100 a02 (12.0 vs 19.5, i.e. 24 vs 39 of 200), so the final score moved 1.9 points with an almost identical base model. Lesson: judge PT runs on FineWeb val bpb first, and treat final-score gaps of ~2 points as noise. Full archive on scratch (27 GB); evidence + final base/SFT checkpoints copied to Kuma ~/cs433-llm/archive/ (5.7 GB). |
| 20261202-pretraining-pt01-a02 (Slurm 5165879) | PT01: d14, 4,936 steps (2.59B tokens), full budget | Kuma control (5.06, bpb 1.0154) | mbpp_easy 0.00 / python_math 26.50 / arithmetic 4.50 / gsm8k_easy 6.80 → **9.45** (code 13.25, math 5.65) | 3.000e18 (99.99% of B: pretrain 2.949e18, SFT 5.08e16) / same | Executed, COMPLETED in 7 h 58 min (pretrain 407 min, peak 20.9 GB; epoch counter reached fineweb=2, i.e. part of the data was seen twice). **FineWeb val bpb 0.9637 vs 1.0154 (−0.052)**, final +4.4 points; python_math 53 vs 24 of 200, arithmetic 9 vs 2. Gain is larger than the ~2-point noise and backed by bpb, so it is a positive result (one run, personal exploration). Next: PT02A/PT02B (same compute, other size/token split). Full archive on scratch (41 GB); evidence + final base/SFT checkpoints copied to Kuma ~/cs433-llm/archive/ (7.9 GB). |
| 20261202-pretraining-pt03-a01 (Slurm 5171544) | PT03: `--warmdown-shape=sqrt` (1−sqrt cooldown), d12, 2,520 steps | Kuma control (5.06, bpb 1.0154) | mbpp_easy 0.00 / python_math 20.00 / arithmetic 2.50 / gsm8k_easy 2.04 → **6.14** (code 10.00, math 2.27) | 1.057e18 / same | Executed, COMPLETED in 3 h 18 min. **FineWeb val bpb 1.0161 vs 1.0154 (+0.0007, no gain).** Final +1.1 is within the ~2-point noise (python_math up, gsm8k_easy down 9→3 of 147). Conclusion: no measurable effect at this scale; not carried forward. Archive on scratch only. |
| 20261202-pretraining-pt04-a01 (Slurm 5171550) | PT04: `--grad-clip=1.0`, d12, 2,520 steps | Kuma control (5.06, bpb 1.0154) | mbpp_easy 0.00 / python_math 14.00 / arithmetic 2.00 / gsm8k_easy 3.40 → **4.85** (code 7.00, math 2.70) | 1.057e18 / same | Executed, COMPLETED in 3 h 21 min. **FineWeb val bpb 1.0158 vs 1.0154 (no gain).** Clipping fired on only 6 of 2,520 steps (grad norm ~0.14 at the end), so the threshold of 1.0 was almost never active: this tested nearly nothing. Conclusion: no effect; not carried forward. Archive on scratch only. |
| 20261202-pretraining-pt02b-a01 (Slurm 5171540) | PT02B: d16, 3,467 steps (1.82B tokens, <1 pass), full budget | PT01 (9.45, bpb 0.9637) | mbpp_easy 0.00 / python_math 32.00 / arithmetic 1.50 / gsm8k_easy 9.52 → **10.76** (code 16.00, math 5.51) | 2.999e18 (99.98% of B: pretrain 2.928e18, SFT 7.18e16) / same | Executed, COMPLETED in 7 h 17 min. **FineWeb val bpb 0.9626 vs 0.9637 for PT01 (−0.0011)**; final +1.3 (within the ~2-point noise; python_math 64 vs 53, gsm8k_easy 14 vs 10, arithmetic 3 vs 9). d14 and d16 are nearly tied, with d16 slightly ahead: the optimum at 3e18 is flat around d14–d16. Both far ahead of the control. Archive on scratch only. |
| 20261202-pretraining-pt02a-a01 (Slurm 5171535, node kl005) | PT02A: d12, 7,309 steps (3.83B tokens), full budget | PT01 / Kuma control | none | partial (5,000 of 7,309 pretraining steps) | **Failed after 5 h 39 min**, not caused by the experiment. Training was healthy (step 4,999, loss 3.23, fineweb=2); saving `model_005000.pt` on scratch failed with "cannot be opened", and the recorder then also could not write `run.json`. A write test right after worked; scratch 74% full; no user quota reported. Likely a transient scratch filesystem error. Evidence kept on scratch. Partial diagnostic only: at the same point in the schedule (68%) its val bpb was 1.0279 vs ~1.010 for PT01 (interpolated between steps 3250 and 3500), so d12 with more tokens was trailing d14. Retry postponed; it may be retried later with weight decay corrected for its longer horizon. |
| 20261202-pretraining-pt05a-a01 (Slurm 5181579) | PT05A: PT02B with `--weight-decay=0.434` (×1.551, Wang & Aitchison horizon correction) | PT02B (10.76, bpb 0.9626) | mbpp_easy 0.00 / python_math 21.00 / arithmetic 1.50 / gsm8k_easy 8.84 → **7.84** (code 10.50, math 5.17) | 2.999e18 (99.98% of B) / same | Executed, COMPLETED in 8 h 26 min. **FineWeb val bpb 0.9629 vs 0.9626 (+0.0003, no gain).** Final −2.9, almost all from python_math (42 vs 64 of 200) with an equal base model: evaluation/SFT noise, not a WD effect. Conclusion: automatic WD is fine for d16; not carried forward. Archive on scratch only. |
| 20261202-pretraining-pt05b-a01 (Slurm 5181580) | PT05B: PT02B with all pretraining LRs ×1.25 (Bjorck et al. 2024 predicts ×1.15–1.33) | PT02B (10.76, bpb 0.9626) | mbpp_easy 3.30 / python_math 23.00 / arithmetic 2.00 / gsm8k_easy 8.16 → **9.11** (code 13.15, math 5.08) | 2.999e18 (99.98% of B) / same | Executed, COMPLETED in 7 h 54 min. **FineWeb val bpb 0.9629 vs 0.9626 (no gain).** Final −1.7, within noise. Conclusion: automatic LR is fine for d16 (flat optimum); not carried forward. Archive on scratch only. |
| 20261202-pretraining-pt06a-a01 (Slurm 5181581) | PT06A: PT01 (d14) with 3,429 steps, 70% of B in total | PT01 (9.45, bpb 0.9637, 100%) | mbpp_easy 0.00 / python_math 29.50 / arithmetic 1.50 / gsm8k_easy 7.48 → **9.62** (code 14.75, math 4.49) | 2.099e18 (69.98% of B) / same | Executed, COMPLETED in 6 h 29 min. **FineWeb val bpb 0.9796 (+0.016 vs PT01).** Final equal to PT01 within noise. Budget-curve point: 30% of B can be freed at a measurable bpb cost but no measurable final-score cost. Archive on scratch only. |
| 20261202-pretraining-pt06b-a01 (Slurm 5181582) | PT06B: PT01 (d14) with 2,425 steps, 50% of B in total | PT01 (9.45, bpb 0.9637, 100%) | mbpp_easy 0.00 / python_math 19.50 / arithmetic 2.00 / gsm8k_easy 6.12 → **6.91** (code 9.75, math 4.06) | 1.500e18 (49.99% of B) / same | Executed, COMPLETED in 4 h 55 min. **FineWeb val bpb 0.9974 (+0.034 vs PT01)**, still better than the d12 control at 35% (1.0154). Final −2.5 vs PT01. Budget-curve point: halving pretraining costs clearly. Archive on scratch only. |
| 20261202-pretraining-pt01-a01 (Slurm 5165831) | PT01 | Kuma control | none | 0 | **Failed after 1 s**, same cause. Retried as -a02 (5165879). Kuma commit 05d56af, branch `pretraining/pt-experiments` (local to Kuma, not pushed). |

## Handoff

- Next: Kuma control run + PT01 (needs a commit on Kuma: the recorder refuses a dirty tree).
- Estimated time on one L40S (rough, from A100 numbers): control ~3–4 h, PT01 ~9–11 h, PT03/PT04 ~3–4 h each.
- Blockers: commit decision; check the `academic` QoS maximum wall time before submitting PT01.
