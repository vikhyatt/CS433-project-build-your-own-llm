# 20261210-achkrou-mixture-screen-05-a01 — Mixture screening batch 5 (validation only)

Status: **awaiting independent scientific review**. Execution: **executed**.

- Recipe [`configs/experiments/achkrou-mixture-screen-05-v1.json`](../../../configs/experiments/achkrou-mixture-screen-05-v1.json),
  with candidates in [`configs/screens/20261210-achkrou-mixture-screen-05.json`](../../../configs/screens/20261210-achkrou-mixture-screen-05.json).
- Commit `39a7cab`, branch `sft/mixture-optimization-achkrou`. Slurm job 5260785, one hidden L40S, elapsed 00:12:19.
- Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-mixture-screen-05-a01`; 40 files verified (integrity only).
- No training. Native 768-step packing replay, using the control's pinned data and tokenizer and the same row limits.

| Candidate | Weights (gsm, mbpp, tiny, meta, mag, smol) | Status | Occupied GSM8K/MBPP/TinyGSM/MetaMath/Magicoder/SmolTalk % | Supervised % (same order) |
|---|---|---|---|---|
| control (self-test) | 2,2,1,1,1,1 | PASS, rows reproduced | 0.434/0.024/28.656/9.194/4.513/57.178 | 0.34/0.02/27.41/8.79/3.06/60.37 |
| exhaust (self-test) | 2,2,0.3,0.3,0.3,0.3 | FAIL as expected | — | — |
| tiny085-smol0949 | 2,2,0.85,1,1,0.949 | PASS | 0.470/0.027/26.237/9.932/4.835/58.500 | 0.37/0.02/25.08/9.50/3.28/61.76 |
| gsm1 | 1,2,1,1,1,1 | PASS | 0.219/0.024/28.701/9.213/4.536/57.306 | 0.17/0.02/27.43/8.80/3.07/60.50 |
| tiny095-smol095 | 2,2,0.95,1,1,0.95 | PASS | 0.455/0.026/28.453/9.615/4.687/56.763 | 0.36/0.02/27.23/9.21/3.19/59.99 |

This establishes feasibility and allocation only, not model quality. Reviewer: none. **Awaiting independent scientific
review.**
