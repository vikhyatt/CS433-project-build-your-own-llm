# 20261217-vagrawal-submission-runner-a02

Execution: executed, every stage exit0. Technical checks completed17December2026;
independent scientific review remains pending.

- Source: `fc38840db1c628d2426439fe40014735bc0fe7d0`. Frozen separate checkout, online W&B, cs-433/l40s/academic,
  one GPU. Actual environment, model settings and effective batches are retained
  in environment.json, checkpoint metadata and the complete archived logs.
- Executed the actual committed runs/experiment.sh in its existing REPRO_SCALE=tiny mode in a fresh isolated frozen environment. PT20, initialSFT10, calculatorSFT selected2 of a4-update schedule, native mathRL102927 tokens, finalRL step3; full638 evaluations before and after packaging passed. These tiny random-init weights score0% and are diagnostic only, not a candidate or a full-size training replicate.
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
