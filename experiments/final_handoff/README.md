# CS433 submission handoff

**Final audit,17 December:** use the [audited submission release](https://github.com/vikhyatt/CS433-project-build-your-own-llm/tree/submission-v1-audited-20261217) on `submission/v1` and the [current checklist](../../SUBMISSION_CHECKLIST.md). Both fresh GPU smoke jobs completed; the exact hosted model reproduced49.766811%. The approved report, all required evidence and original experiment history are integrated.

The submitted model is the **full from-scratch rebuild, RL441**, selected by the user on16 December to match `submission/v1` and its hosted package. It scores **49.766811%** at **81.190291%B**, with correct counts146/200,67/147,139/200 and10/91. The downloaded archive's checksum, model, tokenizer, metadata, runner and12 source fingerprints were checked; see the [selection receipt](submission_selection_20261216.json) and [branch audit](submission_v1_audit_20261216.md). The stronger exploratory RL438 result,51.401949%, and its package remain historical results and are not the submitted weights. Independent scientific review and grader/portal confirmation remain open; the user accepted retaining the tested single-GPU limitation.

- [Submission plan and progress](PLAN.md)
- [Private collaborative report repository](https://github.com/vikhyatt/cs433-llm-report), [Overleaf setup](../report/OVERLEAF.md) and [uploadable source ZIP](../../output/overleaf/cs433-report.zip)
- Historical RL438 model archive: `output/submission/pt25-f1-rl438-submission.tar` (Git-ignored), with [checksum and internal-file verification](package_local_receipt.json)
- [Compiled report draft](../../output/pdf/cs433-report-draft.pdf) and [source in the course LaTeX template](../report/main.tex)
- [Historical RL438 package](package_rl438.json), [verified tar](package_rl438_tar_receipt.json) and [packaged evaluation recipe](../../configs/experiments/20261214-vagrawal-pt25-package-eval.json)
- [Submitted rebuild package inventory and compute ledger](rebuild_inventory.json), [verified original backup](package_backup.json), [candidate with completed data card](package_candidate.json), [verified transferable tar](package_tar_receipt.json)
- [Completed matched GSM ablation](matched_gsm_results.json), including the SFT-stage and post-RL intervals, with [hash-checked call counts](matched_gsm_tools.json)
- [Saved paired comparisons](paired_comparisons.json), [matched parent ledgers](matched_lineage.json), [recorded compute subtotal](exploration_compute.json), [code-output diagnostics](code_trace_audit.json), [calculator failure analysis](calculator_failure_audit.json)
- [Data contributor summary](../people/data.md) and [cross-study results](../SUMMARY.md)
- [Chahd's RL dose study](../../configs/studies/20261210-achkrou-rl-pt10f1-v1.json), [20M repeat](../records/20261210-achkrou-c4-rl-m20r-a01/review.md), [30M failure](../records/20261210-achkrou-c4-rl-m30-a01/review.md), [original SFT and RL branch](https://github.com/vikhyatt/CS433-project-build-your-own-llm/tree/3f9a2a5df4da5cdbe4ff8e04e8b16d0ffad4b429)
- [Amoussi's F1 and finishing results](pretraining_results.json), [original branch and handoff](https://github.com/vikhyatt/CS433-project-build-your-own-llm/tree/5f62cf323a7530693f9d4b2d5be50f4dbb6db9a0), [independent PT25 audit](../analysis/20261213-pt25-audit/report.md)

Recompute the eight paired intervals with `python experiments/final_handoff/reproduce_paired_comparisons.py <attempt-root>`. The script validates the original output hashes before comparison.

Add `--matched-gsm` to include the two canonical-split comparisons. With both new attempt archives extracted under the same root, `python experiments/final_handoff/audit_matched_tools.py <attempt-root>` reproduces their calculator-call counts and verifies the raw-output hashes.

The selected code path is integrated here. The imported historical recipes retain their original source commit and external checkpoint ancestry. Use those revisions for historical reconstructions. The model package is separate from Git because it contains a large binary. The recorded home backup is on Kuma and must still be delivered by a course-approved, grader-accessible method. The package score and ledger should be attached alongside the tagged source commit.

## Reproduce the selected recipe

From the repository root, set `NANOCHAT_BASE_DIR` to a fresh directory with adequate space for data and checkpoints. Then run the commands below with Python 3.10 or newer and CUDA on a supported GPU. The runner installs the frozen `uv` environment and rebuilds all training stages. For a fresh training run, compare the data fingerprints, ledger and validation performance. The original model bytes are separately verifiable by SHA256.

```sh
NPROC=1 bash runs/experiment.sh
source .venv/bin/activate
python -m scripts.check_flops --depth 12 --aspect-ratio 64 --head-dim 128 --max-seq-len 1024 --window-pattern L
python -m scripts.evaluate --submission submission/
```

The audited runner is single-GPU because the packed pretraining loader used in the verified full run requires one GPU. The course handout explicitly requires the runner to honor `NPROC`; the single-GPU path still needs written staff acceptance or a verified implementation covering the requested GPU count. The official packaged evaluation itself always uses one GPU.

The broad SFT uses six unchanged standard sources. The finishing stage builds its short GSM8K alias from the standard permitted catalog, runs 120 updates with checkpoint 60 selected and starts native RL at that checkpoint. The token endpoint is the final checkpoint after at least 20M math tokens and zero code tokens. The data card records observed pretraining counts and the original alias's internal holdout overlap. All official evaluation files and the standard data and RL machinery are fixed.

## Remaining logistics

The written instructions require one model package and a tagged code commit. The Moodle summary describes the report and repository fields. Before final submission, obtain the course-approved upload mechanism and resolve any mentor fields for teams doing the default LLM track. A message the team can send in the course forum is below.

> For Project 2 Option A, where should we upload the `submission/` model package and how should we reference it on the submission form? What should a default-track team enter in the hosting-lab mentor field if no hosting-lab mentor was assigned? Our packed training recipe has completed a fresh end-to-end rebuild on one GPU. The handout requires `NPROC`; can we submit that one-GPU recipe with `NPROC=1` if the packed loader currently supports only that mode?
