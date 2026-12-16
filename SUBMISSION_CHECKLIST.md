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

## Fresh GPU checks

Running jobs 5357801/5357802 from source `fc38840`, in a fresh personal scratch
root, with recorded online W&B. Initial a01 attempts failed before any updates
due to scratch ENOSPC; their evidence is retained. The two checks are:
1. Provided pipeline smoke, small/final-architecture FLOP checks, native RL smoke
   in both domains, and default full evaluation of the exact hosted package.
2. The actual `runs/experiment.sh` with its existing `REPRO_SCALE=tiny` option,
   a separate frozen environment, fresh processed data/tokenizer/weights, full
   evaluation and packaging. These weights are diagnostic only.

The prior full-size from-scratch rebuild is retained. This integration changes
no selected training code or weights, so it does not need another full-size run.
Actual fresh outcomes, source commits and Slurm/W&B links will be recorded here.

## Accepted technical limitation

The runner uses one GPU even when NPROC requests more. On 17 December the user
accepted retaining the tested behavior. No staff exception is verified; this is
not multi-GPU support and does not meet that literal README/PDF requirement.

## Authors must still complete

- Confirm three author names, institutional emails, mentor fields, Project 2
  topic, attribution, citations and the AI-use disclosure.
- Ensure graders/hosting lab can read the private repository, or arrange access
  or visibility. Recheck the model download from the actual submission entry.
- Attach the latest PDF, exact final commit/tag URL and checksum-verified model
  link; save and verify the portal submission **before Thursday 17 December,
  16:00 Europe/Zurich**. Submit early, then update if needed.
- Agree on the final immutable revision. Preserve the existing `submission-v1`
  tag; do not move it silently. Have a teammate independently review the report,
  counts and attribution. Agent checks are not an independent scientific sign-off.

The original forced-call/sampling scripts and traces remain unavailable; the
report discloses that diagnostic replay limit. Central official scores, selected
weights and controlled follow-ups have separate retained evidence. Fresh GPU
training need not reproduce identical checkpoint bytes or exactly 49.77%.
