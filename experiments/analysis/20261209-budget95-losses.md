# Budget95 pretraining loss snapshot — 9 December2026

Read-only live prefixes; full training-step/finite-value validation passed. Completed
comparison logs checked against sealed indexes. [Raw curves, prefix hashes and capture time](20261209-budget95-losses.json). No model forwards, policy updates or evaluation changes.

## Matched update 3000

| Model | Native train EMA | Own-mixture validation BPB |
|---|---:|---:|
| Current PT-heavy84.61/SFT10.39 | 1.949122 | 0.933623 |
| Current PT80/SFT15 | 1.865191 | 0.932051 |
| Current math-heavy PT85/SFT10 | 1.885204 | 0.912113 |
| Current shared PT75 parent | 1.862669 | 0.927831 |
| Earlier capped-code70 | 1.833055 | 0.924578 |
| Earlier capped-code75 | 1.836390 | 0.918319 |
| Earlier combined (33.75% final score) | 1.798498 | 0.928854 |
| Original control | 2.579842 | 1.033863 |
| Earlier more-math | 2.183366 | 0.951045 |

## Current latest values

| Model | Latest update | Mean logged EMA over last100 updates | Latest validation update/BPB |
|---|---:|---:|---|
| Current PT-heavy84.61/SFT10.39 | 4159 | 1.827734 | 4000/0.895955 |
| Current PT80/SFT15 | 3458 | 1.853467 | 3250/0.921334 |
| Current math-heavy PT85/SFT10 | 3179 | 1.846760 | 3000/0.912113 |
| Current shared PT75 parent | 3149 | 1.853186 | 3000/0.927831 |

All four aggregate validation trajectories continue downward in this snapshot;
no aggregate validation upturn or nonfinite/missing training update was observed.
Math85 has the lowest current-run BPB at3000 (0.912113), about0.68% below the
earlier capped75 own-mixture0.918319. Current PT-heavy/balanced/shared at3000
are around the earlier combined recipe; this is not an established performance gain.

Training is beta0.9 EMA of the last32-sequence accumulation microbatch CE in
nats/token, not a global512-sequence batch mean. Validation is bits/byte on each
run's own encoded-token source mixture, not common fixed held-out batches.
Different mixtures/content entropy/repetition and normalized LR horizons confound
cross-model rankings. Do not subtract these different units as a generalization
gap, interpret lower BPB as benchmark accuracy, or infer an optimal allocation.
Whether math-heavy's lower mixed loss transfers to downstream performance is
unknown pending unchanged SFT and full638 evaluation. Independent review pending.
