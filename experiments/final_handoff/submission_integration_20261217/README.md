# Official submission branch audit — 17 December 2026

The selected model is unchanged: RL441,49.766811%,81.190291% of B. This audit
integrates the approved report and required evidence into `submission/v1`.
It does not select a new checkpoint or change the training recipe.

## What changed

Transferred the report, figures, all 139 result sources, referenced compact
records, analysis and supporting configurations from prepared branch `fbf07e5`.
A curated history merge retains original experiment commits for reconstruction
without blindly replacing the official submission tree. Selected model/training,
loader, solver, tokenizer, data adapters, runner and lockfile bytes are unchanged.
All 24 protected files match official release `a5c7c4a`; 26 additional recipe/runtime
files are pinned in `configs/submission/source_identity_v1.json`.

Fixed stale documentation links, the test-package import collision, a broad
ignore rule that hid verification configs, and the missing runner verifier.
Historical admission gates still reject the later recipe; old hashes are not
rewritten. Added real storage-write admission, a CUDA requirements index and a
checksum-verified anonymous model-download utility.

## What ran

- 191 CPU tests pass. A fresh clean Git checkout passed the preceding 188 tests;
  three later tests cover only the standalone download utility. A final clean
  export is checked before publication.
- Provided end-to-end smoke, actual d4/d12 FLOPs and both-domain native RL smoke
  passed in job 5357801. Full evaluation of the exact hosted archive reproduced
  all four task counts: 146/200, 67/147, 139/200 and 10/91; 49.766811%.
- Job 5357802 ran the actual runner in its existing tiny mode, including PT,
  both SFT stages, native RL, full evaluation, packaging and packaged evaluation.
  Its random-init tiny weights are diagnostic, not a candidate.
- Both jobs completed 0:0. Scratch archives were verified by the wrapper; all 66
  exported compact files matched source hashes on transfer. Reviews were filled
  afterward. `gpu_checks.json` retains archive receipts and W&B URLs.
- The original a01 jobs failed before updates due to scratch ENOSPC. Frontend
  writes later succeeded; the backend cause remains unconfirmed. Failures are
  preserved in `failures.json`; retries used a fresh personal scratch root.
- The hosted archive's eight payload files and all 12 source fingerprints match.
  Anonymous download returned the expected 793,395,200-byte tar without a login.
  The latest course PDF matches the previously audited SHA256.
- A narrow scan of 4338 current-tree text files found no configured credential
  patterns. This is not a comprehensive history/security audit.

Both logs confirm initial SFT loaded its parent optimizer. Runtime warnings
were the expected Flash Attention 3 to PyTorch SDPA fallback on L40S; no missing
optimizer or package-data warnings were found. The child environment is retained
in `runner_environment.txt`; `uv pip check` confirmed all 92 installed packages are compatible.

No new full-size training replicate was run; the previous completed full rebuild
and exact matching runtime are retained. Original forced-call/sampling raw traces
remain unavailable and are disclosed in the report. Independent scientific
review, portal submission and grading-team access are not certified here.
The one-GPU limitation is retained at the user's request; NPROC>1 is unsupported.

See [the final checklist](../../../SUBMISSION_CHECKLIST.md), `static_checks.json`,
`launch.json`, `gpu_checks.json`, `compact_transfer.json`, and the two complete
compact records under `experiments/records/20261217-vagrawal-submission-*-a02`.
