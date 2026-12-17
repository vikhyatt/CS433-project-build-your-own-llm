# Final submission checklist — 17 December 2026

This records readiness; it does not mean the portal submission is complete.
The selected model is RL441: **49.766811%** on all 638 validation problems,
with counts **146/200, 67/147, 139/200 and 10/91** in task order.
Training uses **2.4357087318979425e18 FLOPs (81.190291% of B)**; C_data is zero.

## Local checks completed

- Verified the hosted tar checksum, eight payload files, one model, tokenizer,
  runner, four-stage ledger and all 12 source fingerprints. Data-card notes and
  source explanations are filled; the data manifest reports no problems.
- All 24 protected files match official release `a5c7c4a`, including the handout.
  Selected training/model/loader/runner/config bytes and lockfile are unchanged.
- Integrated the approved report, 139 results, 78 source hashes, supporting
  analysis and referenced compact records from prepared branch `fbf07e5`.
- All 191 CPU tests pass. Report tables and figures rebuild from the included
  evidence. Syntax, source identity and runner dry-run checks pass.
- Fixed test imports, stale links and the missing advertised runner verifier.
  Historical source gates still reject the changed final recipe; original
  controls/hashes are untouched. See [tests/README.md](tests/README.md).
- Included the CUDA wheel index in the locked requirements export. Added an
  anonymous model-download command that verifies SHA256 and preserves existing files.
- Anchored the root package ignore rule so verification configs are included in
  Git; clean-export tests catch omissions. Storage admission probes actual writes.

## Fresh GPU checks completed

Both isolated one-GPU cs-433/l40s/academic jobs completed with exit0:0 from frozen
source `fc38840`, using a fresh personal scratch root and online W&B:

| Job | Check | Outcome |
| --- | --- | --- |
| 5357801 | Provided pipeline, actual d4/d12 FLOPs, both-domain native RL smoke, full hosted-model replay | Pass;49.766811%, exact original task counts and81.190291%B;7m44s |
| 5357802 | Actual `runs/experiment.sh`, `REPRO_SCALE=tiny`, isolated frozen environment, all stages and both full evaluations | Pass;15m25s; diagnostic weights only |

The first a01 jobs failed before training because scratch rejected new files.
Their logs/IDs are retained. Real write probes now gate destinations. Both
successful archives were verified, compact metadata exported to home and all66
transferred files checksum-checked at the local destination before review notes
were filled. See [the audit receipt](experiments/final_handoff/submission_integration_20261217/README.md).

The earlier full-size from-scratch rebuild is retained. No new full-size retrain
was performed: this integration changes no selected training code or weights.
A new GPU training run is not guaranteed to reproduce identical weights or score.

## Accepted technical limitation

The runner uses one GPU even when NPROC requests more. On 17 December the user
accepted retaining the tested behavior. No staff exception is verified; this is
not multi-GPU support and does not meet that literal README/PDF requirement.

## External items the authors must confirm

- Confirm three author names, institutional emails, mentor fields, Project 2
  topic, attribution, citations and the AI-use disclosure.
- Ensure graders/hosting lab can read the private repository, or arrange access
  or visibility. Recheck the model download from the actual submission entry.
- Attach the latest PDF, exact final commit/tag URL and checksum-verified model
  link; save and verify the portal submission **before Thursday 17 December,
  16:00 Europe/Zurich**. Submit early, then update if needed.
- Use the audited immutable tag/commit linked in SUBMISSION.md. The existing
  `submission-v1` tag is preserved. Have a teammate independently review the
  report, counts and attribution; agent checks are not independent scientific sign-off.
- Keep the public model download and source revision accessible until grading.
  Preserve scratch evidence or back it up before automatic cleanup.

The original forced-call/sampling scripts and traces remain unavailable; the
report discloses that diagnostic replay limit. Central official scores, selected
weights and controlled follow-ups have separate retained evidence. Fresh GPU
training need not reproduce identical checkpoint bytes or exactly 49.77%.
