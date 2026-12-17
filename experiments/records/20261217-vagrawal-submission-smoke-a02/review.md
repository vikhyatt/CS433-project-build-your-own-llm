# 20261217-vagrawal-submission-smoke-a02

Execution: executed, every stage exit0. Technical checks completed17December2026;
independent scientific review remains pending.

- Source: `fc38840db1c628d2426439fe40014735bc0fe7d0`. Frozen separate checkout, online W&B, cs-433/l40s/academic,
  one GPU. Actual environment, model settings and effective batches are retained
  in environment.json, checkpoint metadata and the complete archived logs.
- The checksum-verified hosted RL441 model re-evaluated with unchanged defaults on all638 problems:146/200 arithmetic,67/147 GSM8K,139/200 Python word problems,10/91 MBPP;49.76681057%,81.190291%B. Model SHA256 e2a310c77ce34496b8ca25b95519e7cbaa6c9fc5497a188ec8d308b7b36e46c0. Both native RL domains and actual d4/d12 FLOPs passed.
- Selected submitted runtime and config hashes match all protected/recipe pins.
  No changed solver, prompts, decoding, source text, optimizer implementation or
  tokenizer implementation. Smoke tokenizers/weights never enter candidate ancestry.
- Original a01 failures are retained separately; they occurred before model updates.
  Retry uses a fresh personal scratch root and real destination-write admission.
- Complete scratch archive and destination were verified by the wrapper. See
  archive.json and the separate archive receipt. Scratch has no backup; compact
  metadata is in home/Git. Downloaded compact-record checksums matched at import;
  this review was filled afterward as required by the protocol.
- No new selected-model training or scientific promotion. Reviewer: Codex technical
  audit; no independent teammate sign-off is claimed.
