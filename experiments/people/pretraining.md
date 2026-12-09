# Pretraining contributor summary

Owner: **amoussi** (works on pretraining, and since 2026-12-09 also SFT integration experiments).
Scope: pretraining architecture and optimization; see [ownership contract](../baseline.md).
Last updated: 2026-12-09. Status of every result below: **personal exploration, not yet reviewed by a teammate**.
Earlier work (PT01-PT06, Phase 1 setup) is summarized on branch `pretraining/pt-experiments`.

## Current findings

- Reference for this branch: PT08-R0 (d12 'both' mixture, 5176 steps + control SFT768, 80.39% of B): **34.36%**.
- Training noise is large: PT09-S4 repeats the R0 recipe with the same seed and scored 31.57% (2.79 points lower,
  GPU nondeterminism). Single-run differences under ~3 points are treated as noise.
- Lower base validation bpb does not reliably give a higher final score: PT08-R1 had bpb 0.8424 (< R0 0.8463) but 31.12%.
- PT10 (pretraining only, no final score yet): at roughly the full budget, d14 (P2) reached the best bpb (0.8336) with less
  compute than a longer d12 run (P1, 0.8372); d16 (P3) is undertrained at 2715 steps (0.8432).
- The SFT model almost never opens the calculator (PT08 diagnostic: 0/200 arithmetic answers), although team audits show it
  completes calls correctly once opened. PT12 tests a loss weight on the calculator-opening token.
- Exploration compute: not yet totalled (each attempt's ledger is in its record).

## Experiment history

Scores: final % (official full 638-problem evaluation, second FINAL SCORE block). Subset counts are in each attempt's
`metrics/final.json` on Kuma (`/scratch/amoussi/cs433-llm/attempts/<id>/`); not copied here yet.

| Attempt | Hypothesis and changes | Control | Final (%) | Lineage FLOPs (% of B) | Outcome and next action |
| --- | --- | --- | --- | --- | --- |
| 20261209-pretraining-pt08-r0-a01 | d12 'both' mixture reference (pretrain 5176 + SFT768) | Vikhyat 33.75 | 34.36 (bpb .8463) | 80.39 | Reference for PT09-PT12 |
| 20261209-pretraining-pt08-r1-a01 | MobileLLM deep-thin 24x576 | R0 | 31.12 (bpb .8424) | 80.43 | Not better |
| 20261209-pretraining-pt08-r2-a01 | SmolLM2-style end-of-training annealing | R0 | 30.78 (bpb .8553) | 80.39 | Not better |
| 20261209-pretraining-pt08-r3-a01 | deep-thin + annealing | R0 | 33.41 (bpb .8486) | 80.43 | Within noise |
| 20261209-pretraining-pt09-s1-a01 | SFT-only from R0 base, gsm8k_full:8 | S4 | FAILED at submit (missing output-dir argument, before the recorder ran) | — | Retried as a02 |
| 20261209-pretraining-pt09-s1-a02 | same as s1-a01 | S4 | 30.19 | 80.39 | No dose effect |
| 20261209-pretraining-pt09-s2-a01 | gsm8k_full:16 | S4 | 31.25 | 80.39 | No dose effect |
| 20261209-pretraining-pt09-s3-a01 | gsm8k_full:32 | S4 | 32.48 | 80.39 | No dose effect |
| 20261209-pretraining-pt09-s4-a01 | gsm8k_full:2 (= R0 recipe, noise reference) | R0 | 31.57 | 80.39 | Training noise ~2.8 points |
| 20261209-pretraining-pt10-p1-a01 | d12, pretraining-only, 6480 steps | R0 | no SFT yet (bpb .8372) | 87.6 (pretrain) | Pending SFT-only follow-up |
| 20261209-pretraining-pt10-p2-a01 | d14, pretraining-only, 4150 steps | P1, R0 | no SFT yet (bpb .8336, best) | 82.6 (pretrain); ~98 with d14 SFT768 | Base for PT12 |
| 20261209-pretraining-pt10-p3-a01 | d16, pretraining-only, 2715 steps | P1, R0 | no SFT yet (bpb .8432) | 76.4 (pretrain) | Undertrained; deprioritized |
| 20261209-pretraining-pt10-f1-a01 | d12, FineMath split, worked-calculation pages upweighted | R0 | no SFT yet (bpb .8577; mixture differs, not directly comparable) | 70.0 (pretrain) | Pending SFT-only follow-up |
| 20261209-pretraining-pt12-c-a01 | P2 d14 base + unchanged control SFT768 (gsm8k_full:2) | R0, S4 | submitted | ~98 | Does d14 beat R0? |
| 20261209-pretraining-pt12-w4-a01 | P2 base + SFT with 4x loss weight on supervised `<|python_start|>` | PT12-C | submitted | ~98 | Calculator use + score vs C |
| 20261209-pretraining-pt12-w16-a01 | same, 16x | PT12-C | submitted | ~98 | Calculator use + score vs C |

Read-only diagnostics (not official scores, no training): calculator use of PT09 S1-S4, forced-calculator oracle on R0 and
S3, and weight-averaged soups (S3+S4, S1+S3, R0+S4) in Slurm job `diagall`; outputs in `~/cs433-llm/diag/` and
`/scratch/amoussi/cs433-llm/diag/soups/` on Kuma. Scripts are kept outside the repo (to be added if a result is used).

## Handoff

- Known: R0 is the best completed final score on this branch (34.36); noise ~3 points; d14 is the best base by bpb.
- Inconclusive: whether d14 improves the final score; whether the calculator decision can be taught (PT12, diagnostics).
- Next: read PT12 and diagall results; paired tests (McNemar + bootstrap) vs controls; decide SFT follow-ups for P1/F1.
- Blockers / missing: per-subset counts not yet copied here; records not yet exported; independent review pending.
