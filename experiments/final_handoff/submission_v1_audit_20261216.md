# Review of submission/v1, 16 December 2026

Audited remote tip: `74b76045e85035dc6bddc824768eef6ed575671e`.
The branch was fetched and inspected in a separate archive snapshot. No changes
were made to the colleague's branch and no policy training or GPU evaluation was
launched. Machine-readable checks and the downloaded package's per-file hashes
are in [the audit receipt](submission_v1_audit_20261216.json).

**Verdict:** the linked package is a valid-looking, previously evaluated,
within-budget model with consistent metadata. Submission readiness is not yet
established: runner GPU-count compliance and report/package identity require
resolution. Evidence, documentation and test issues also need attention.

## 1. Runner ignores the requested GPU count — high priority

[runs/experiment.sh:100–104](https://github.com/vikhyatt/CS433-project-build-your-own-llm/blob/74b76045e85035dc6bddc824768eef6ed575671e/runs/experiment.sh#L100-L104)
sets `LAUNCH="python -m"` regardless of `NPROC`. The dry run with `NPROC=4`
explicitly announces that it will use one GPU. This conflicts with the binding
handout section 4 and README section 9, which require taking the GPU count from
`NPROC`. This is a pre-existing limitation also present on our report branch.

Simply replacing the launcher is insufficient:
[nanochat/compute_mixture.py:19–20](https://github.com/vikhyatt/CS433-project-build-your-own-llm/blob/74b76045e85035dc6bddc824768eef6ed575671e/nanochat/compute_mixture.py#L19-L20)
rejects world size greater than one. Preserving the inherited optimizer also
requires consistent distributed state. Resolve this with a tested implementation
within the allowed files or an explicit written course exception. This audit did
not verify any such exception. Do not present accepting an unused variable as
GPU-count support.

## 2. Downloaded model and report designate different submissions — high priority

[SUBMISSION.md:14–29](https://github.com/vikhyatt/CS433-project-build-your-own-llm/blob/74b76045e85035dc6bddc824768eef6ed575671e/SUBMISSION.md#L14-L29)
links `submission-v1.tar`. I downloaded it anonymously and verified the declared
SHA256:

`3698af737d1c0e5efd9b5322ae2cfbc6c8d687dcba99079bae532c64d94473e8`

It contains **RL step 441**, with the exact model, metadata and tokenizer hashes
of the previously evaluated full training repeat. Its recorded official result
is **49.76681057%**, with correct counts **146/200, 67/147, 139/200, 10/91**.
I did not rerun inference; this identification uses exact artifact equality.

The current report on `submission/cs433-20261217` instead marks **RL step 438**,
**51.40194924%**, as the submitted model. These are two executions of the same
recipe, but they are different weights and evaluations. The download instructions
are accurate for their archive; the inconsistency is between the submission
materials. Agree on one checkpoint and reconcile the PDF, Table 1 highlighting,
download, checksums, ledger and candidate receipts before freezing the submission.
Do not describe step 441 as scoring 51.40%.

## 3. Important report evidence was omitted — high priority

The branch retains only `experiments/report/data_card_draft.json` in its report
directory. It omits the current report source, figures, source-linked result
table and `experiments/final_handoff` analysis/reproduction scripts. Separate
report hosting is possible, but the submitted code commit still needs to support
the reported experiments and analysis.

Of the **76 evidence paths** in the current report's `figure_sources.json`,
**41 are absent** at this branch tip. This includes sources for central
post-training and recent confirmation comparisons. Of 107 endpoint entries,
75 refer to absent aggregate or individual source files. The receipt lists all
41 missing evidence paths. This does not imply those experiments never ran;
their checked records exist on the report branch.

Integrate the relevant evidence and analysis code, preserving original identities
and provenance, or provide an explicit, immutable, accessible supplementary-code
location. Avoid blindly merging all experimental code into the frozen runner.
Rebuild the result table and figures from the final submitted sources.

## 4. Retained test suite is not passing — medium priority

With local Python 3.11 and the available CPU dependencies:

```
python3 -m unittest discover -s tests
Ran 159 tests: 151 passed, 8 errors
```

Two errors are imports of `tests.test_compute_mixture` from
`test_anneal_mixture.py` and `test_pack_keep_tails.py`. With no local
`tests/__init__.py`, an unrelated installed `tests` package can win resolution.
Injecting a local namespace in memory, without editing the snapshot, admits all
those tests: **166 run, 160 pass, 6 errors**.

The remaining errors are historical source/packing identity gates in research,
RL and SFT studies. They compare current permitted training/loader files with an
older fixed-control hash set. This is **not** evidence of edits to forbidden
files: the independent official-release comparison below passes. Resolve the
test packaging and distinguish historical frozen-study assertions from tests of
the current submission. Do not silently replace historical evidence hashes.

The 20 targeted compute-mixture, epoch-guard and SFT-coverage tests all pass.
No dependency installation or environment change was needed for these checks.

## 5. requirements.txt lacks the CUDA index — medium priority

[requirements.txt:265](https://github.com/vikhyatt/CS433-project-build-your-own-llm/blob/74b76045e85035dc6bddc824768eef6ed575671e/requirements.txt#L265)
pins `torch==2.9.1+cu128`, with no PyTorch wheel index. PyPI's torch 2.9.1
release does not provide a `+cu128` wheel. An ordinary requirements installation
using only the default index cannot satisfy that exact pin.

The documented `uv sync --frozen --extra gpu` path has the correct source mapping
in `pyproject.toml`; this finding does not invalidate that setup. The requirements
file's package lines match a fresh lockfile export (only its generated-command
comment differs). Document/provide the CUDA index for the fallback installation,
and test it separately if it is offered as a supported method.

## 6. Stale links and submission tag — medium/low priority

- `SUBMISSION.md:6` and the README still direct readers to `AGENTS.md`, which was
  deleted. The README also links the deleted `experiments/kuma.md`.
  `experiments/README.md` links deleted `HANDOFF.md` and `../AGENTS.md`.
- Runner comments refer to `scripts/verify_runner.py`, which is absent. This is a
  stale verification claim, not an executed dependency of the runner.
- The existing `submission-v1` tag resolves to
  `a5f048dd274ffa39c8243e6fb643501db0e8eb08`, not the audited tip `74b7604`.
  Those intervening changes concern submission documentation. After review and
  fixes, create an agreed final immutable tag and submit its exact URL/SHA; do
  not assume the moving branch and existing tag identify the same snapshot.

## Checks that passed

- Every file listed as protected in README section 7, including `data/val`,
  matches official upstream release `a5c7c4a7b1d650e1f2e990788f28ffd1d75088e0`.
  The project handout also matches that release.
- The final runner, training/loader code and selected filter/config files are
  byte-identical to the corresponding checked code on our report branch.
- The archive downloads without an authenticated Google session; its size is
  **793,395,200 bytes**, checksum matches, and its root is `submission-v1/`, as
  the evaluation instructions state.
- It contains exactly one model, one tokenizer, a four-stage ledger, data card,
  data manifest, runner and submission manifest: eight regular payload files.
- All **12 source fingerprints** match the ledger; data-manifest problems are
  empty; every source has a non-placeholder `how_used`; declared `C_data=0`.
- Stage FLOPs sum to **2.4357087318979425e18**, **81.19029106%** of the budget.
  The slight difference from the step-438 ledger is expected for different RL
  rollout trajectories. Native RL consumes 20,039,546 math tokens and no code
  tokens; complete native updates can cross the requested 20M boundary.
- The packaged runner is byte-identical to the branch runner. All weights,
  metadata, tokenizer and data-manifest hashes match the previously evaluated
  rebuild. Only the data card hash differs from the previous package inventory.
- All Python files parse, all config JSON parses, referenced config modules
  exist, and `bash -n runs/experiment.sh` passes. The dry run expands every stage
  without a missing executable/config reference in the final recipe.
- A narrow scan of 3219 text files found no GitHub-token, Hugging Face-token,
  W&B-v1-token or private-key patterns. This is not a comprehensive secret audit.
- A fresh download of the course-wide PDF has the same reviewed SHA256,
  `531d9a003aba30e76d08ff9d33d66dc4a173c4c873e7688d9bd1c2a65cf5e856`.

## Remaining external checks

GitHub API confirms that the repository is **private**. Grader and hosting-lab
access must be confirmed; this audit did not identify the graders' accounts or
verify their permissions. The Drive download route itself works anonymously.
Final portal fields, saved submission, report attachment and independent author
review were outside this repository audit and remain unverified.

No new end-to-end training or official model evaluation was run in this audit.
The original package result is supported by exact matching artifacts and existing
evaluation evidence, not a newly measured GPU result. Scientific sign-off remains
awaiting independent teammate review.
