# Submission: CS-433 Project 2 (Build your own LLM), team Amoussi–Achkrou–Agrawal

Authors: Sara Amoussi, Chahd Achkrou, Vikhyat Agrawal. Mentor: Giacomo Porpiglia.

This audited revision contains the experiment runner (`runs/experiment.sh`) that rebuilds our submitted model from
scratch. The starter code's own documentation is in `README.md`; the team's experiment workflow is in
`experiments/README.md`.

## Check out the audited code

```bash
git clone --branch submission-v1-audited-20261217 --single-branch https://github.com/vikhyatt/CS433-project-build-your-own-llm.git cs433-submission
cd cs433-submission
```

Use this revision rather than the repository's default branch. The repository
must be accessible to your grading account; the model download is anonymous.

## The submitted model

The packaged submission (one checkpoint with its compute ledger and tokenizer, data card, data manifest, runner copy)
is about 757 MB, too large for GitHub, so it is hosted here:

- Download: https://drive.google.com/file/d/1WKONnxx3vX5x29-9X0-jvv955HXUV0Fr/view?usp=sharing
- File: `submission-v1.tar`, SHA256 `3698af737d1c0e5efd9b5322ae2cfbc6c8d687dcba99079bae532c64d94473e8`

To evaluate it exactly (from the root of this repository, one GPU):

```bash
uv sync --frozen --extra gpu && source .venv/bin/activate
python -m scripts.download_submission           # anonymous download + SHA256 check
tar -xf submission-v1.tar                       # gives submission-v1/
python -m scripts.evaluate --submission submission-v1/
```

Our result on the public validation suite (638 problems, official solver, defaults), from the from-scratch rebuild:

| arithmetic | gsm8k_easy | python_math | mbpp_easy | Final score | C_total |
|---|---|---|---|---|---|
| 146/200 | 67/147 | 139/200 | 10/91 | **49.77** | 81.19% of B (OK, within budget), C_data = 0 |

Validation was used for checkpoint and recipe selection (allowed by the rules), so this score is not an unbiased estimate of hidden-suite performance.

## Recipe (all weights from random initialization)

1. Data: catalog sources only, through the standard pipeline (`scripts/prepare_data.py`). FineMath-4+ is split by
   a select-only rule (`scripts/pt10_math_filter.py`) into worked-calculation pages and the rest; no text is changed.
2. Tokenizer: fixed, default `python -m scripts.tok_train` on 4 FineWeb shards.
3. Pretraining: d12, 5,176 steps, packed mixture fineweb 14 / finemath_rest 16 / finemath_calc 16 / codeparrot 24
   (70.00% of B).
4. SFT: 768 steps on all six SFT catalog sources (10.39% of B).
5. Finishing SFT: short stage, mostly short GSM8K solutions plus MBPP and a little TinyGSM, step 60 (~0.10% of B).
6. RL: the fixed `scripts/chat_rl.py`, 2e7 math tokens, 0 code tokens (~0.70% of B). The final RL checkpoint is
   packaged.

Exact arguments of every stage are in `runs/experiment.sh` (header comments list the exploration runs behind each
choice); the data card (`experiments/report/data_card_draft.json`) explains how each source is used.

## Reproduce from scratch

```bash
uv sync --frozen --extra gpu
bash runs/experiment.sh            # about 9-10 h on one L40S; NPROC is accepted but every stage runs on one GPU
```

The runner writes data and checkpoints to `$NANOCHAT_BASE_DIR` (default `~/.cache/nanochat`), runs the official
evaluation and packages the model with `scripts/make_submission.py`. Use a fresh `NANOCHAT_BASE_DIR`.
`DRY_RUN=1 bash runs/experiment.sh` prints every command without running it.

## Smoke test before a full rebuild

On a CUDA GPU, use a separate clean clone/environment and fresh output paths:

```bash
REPRO_SCALE=tiny NPROC=1 NANOCHAT_BASE_DIR=/path/to/fresh-smoke-data OUT=/path/to/fresh-smoke-package bash runs/experiment.sh
```

This runs the actual pipeline with its declared small diagnostic settings,
including both SFT stages, native RL, full evaluation and packaging. Its near-zero
score is expected; these weights are never a submission candidate. Do not let it
synchronize an environment used by another job.

## Dependencies

Managed with `uv` (`pyproject.toml`, `uv.lock`). `requirements.txt` is exported from the same lockfile
(`uv export --frozen --extra gpu --group dev --no-emit-project --no-hashes`) for convenience.
The CUDA wheel index is included; this requirements export targets CUDA systems.
Use the frozen `uv` CPU extra for laptop development.

## Report, evidence and final checks

- [Current report PDF](output/pdf/cs433-report-draft.pdf), [LaTeX and analysis](experiments/report/README.md),
  and [Overleaf source ZIP](output/overleaf/cs433-report.zip).
- [Audit and remaining submission tasks](SUBMISSION_CHECKLIST.md).
- CPU checks: `python -m scripts.verify_submission` and `python -m unittest discover -s tests`.
- [GPU smoke recipe](configs/experiments/20261217-submission-smoke-v1.json) exercises
  provided end-to-end smoke, both-domain native RL, architecture FLOPs and a full
  default evaluation of the exact downloaded model. It never changes that model.

Historical study gates remain strict at their recorded source revisions. Current
submission identity is pinned separately; no historical evidence hashes are changed.
The single-GPU limitation is deliberate and documented, not a claim of NPROC>1
support. The original `submission-v1` tag is preserved. The integrated, checked release is
[`submission-v1-audited-20261217`](https://github.com/vikhyatt/CS433-project-build-your-own-llm/tree/submission-v1-audited-20261217),
also on branch `submission/v1`. Use its immutable commit URL in the submission form.
