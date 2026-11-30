# 20261130-vagrawal-baseline-04-smoke-a01

Execution: executed, diagnostic smoke passed. Scientific review: awaiting
independent review; no sign-off claimed.

- Job **5139186**: COMPLETED, exit `0:0`, elapsed **303 seconds**, one L40S under `cs-433` / `academic`.
- Source `344f0019e27129db2bf02719a218d45b401427c6`. Both official FLOP checks (d4/256 and d12/1024) passed at unchanged 5% tolerance, printing 0.00% error for train/prefill/decode. Closed-stage log hashes match the sealed artifact index.
- Original end-to-end smoke completed: catalog preparation, tiny smoke tokenizer, 100-step pretraining, 40-step SFT, partial official evaluation, packaging and packaged evaluation. No full 638-problem quality comparison was performed.
- Diagnostic checkpoint: `sft:smoke:40`, SHA256 `347b4f0ae790b46a6d14c77bfa6332a2102d29def762db223dc058ad1424581a`. This is never a baseline or submission candidate.
- Checkpoint ledger: pretraining 1.417368698880e13, SFT 5.669474795520e12, cumulative 1.984316178432e13 FLOPs; exploration only. No RL or model-based selection.
- Home archive passed integrity verification for all 54 indexed files; destination `/home/vagrawal/cs433-llm/archives/20261130-vagrawal-baseline-04-smoke-a01`. Raw files and archive indexes remain unchanged.
- W&B: https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/wv5gazkv
- Conclusion: the accounting correction passes required checks and the debugging pipeline. This establishes infrastructure readiness, not improved model quality. The baseline has a separate run and must finish full evaluation and lineage review.
