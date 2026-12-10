# 20261210-achkrou-mixture-screen-04-a02 — Mixture screening batch 4 (validation only)

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261210-achkrou-mixture-screen-04-a02`; owner `achkrou`; track SFT; campaign branch `sft/mixture-optimization-achkrou`.
- Recipe [`configs/experiments/achkrou-mixture-screen-04-v1.json`](../../../configs/experiments/achkrou-mixture-screen-04-v1.json),
  with candidates in [`configs/screens/20261210-achkrou-mixture-screen-04.json`](../../../configs/screens/20261210-achkrou-mixture-screen-04.json).
- Source commit `ae31a52`. Slurm job 5260711, `cs-433/l40s/academic`, one L40S held but hidden (`CUDA_VISIBLE_DEVICES=""`).
  Elapsed 00:11:38.
- Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-screen-04-a02`; 40 files verified (integrity only).
- `-a01` (job 5260710) failed after 15 s in the kuma_run storage preflight, before any recorder run: "Home quota snapshot
  has wrong identity or is stale". The frontend publisher had exited, and its last snapshot was from 08:10. I restarted
  the publisher and resubmitted the same recipe and commit as `-a02`.

## Hypothesis and changes

No training. This is a native 768-step packing replay of three candidates, plus the control and exhaust self-tests. It
uses the control's hash-pinned `data/sft` and tokenizer from `20261203-vagrawal-coverage-01-prep-a01`, with limits
GSM8K/MBPP ≤2 and the others ≤1.

## Results (shares in %)

| Candidate | Mixture weights (gsm, mbpp, tiny, meta, mag, smol) | Status | Occupied GSM8K/MBPP/TinyGSM/MetaMath/Magicoder/SmolTalk | Supervised-token shares (same order) | Unique rows (same order) |
|---|---|---|---|---|---|
| control (self-test) | 2,2,1,1,1,1 | PASS, rows reproduced | 0.434/0.024/28.656/9.194/4.513/57.178 | 0.34/0.02/27.41/8.79/3.06/60.37 | 6351/398/465922/159963/26116/315525 |
| exhaust (self-test) | 2,2,0.3,0.3,0.3,0.3 | FAIL as expected (SmolTalk row repeat) | — | — | — |
| tiny085-smol095 | 2,2,0.85,1,1,0.95 | PASS | 0.470/0.026/26.221/9.925/4.830/58.527 | 0.37/0.02/25.05/9.49/3.27/61.80 | 6623/414/426958/172787/27949/323387 |
| tiny090 | 2,2,0.9,1,1,1 | PASS | 0.448/0.025/26.548/9.480/4.624/58.874 | 0.35/0.02/25.35/9.06/3.13/62.10 | 6482/404/432124/164925/26723/325264 |
| mag070 | 2,2,1,1,0.7,1 | PASS | 0.441/0.025/29.046/9.329/3.197/57.963 | 0.35/0.02/27.65/8.88/2.16/60.94 | 6403/399/472451/162255/18515/319873 |

Every candidate supplies 768 steps, has positive supervision in every microbatch, keeps token and padding accounting
balanced, and respects the per-row limits. The proofs are `metrics/screen/<name>.json` in the archive.

## Limitations

This checks feasibility and measures allocation only. It says nothing about model quality.

## Review status

- Reviewer: none. **Awaiting independent scientific review.**
