# Submission: CS-433 Project 2 (Build your own LLM), team Amoussi–Achkrou–Agrawal

Authors: Sara Amoussi, Chahd Achkrou, Vikhyat Agrawal. Mentor: Giacomo Porpiglia.

This tagged commit contains the experiment runner (`runs/experiment.sh`) that rebuilds our submitted model from
scratch. The starter code's own documentation is in `README.md`; the team's experiment workflow is in `AGENTS.md` and
`experiments/README.md`.

## The submitted model

The packaged submission (one checkpoint with its compute ledger and tokenizer, data card, data manifest, runner copy)
is about 757 MB, too large for GitHub, so it is hosted here:

- Download: https://drive.google.com/file/d/1WKONnxx3vX5x29-9X0-jvv955HXUV0Fr/view?usp=sharing
- File: `submission-v1.tar`, SHA256 `3698af737d1c0e5efd9b5322ae2cfbc6c8d687dcba99079bae532c64d94473e8`

Evaluate it exactly as the graders do (from the root of this repository, one GPU):

```bash
uv sync --frozen --extra gpu && source .venv/bin/activate
tar -xf submission-v1.tar                       # gives submission-v1/
python -m scripts.evaluate --submission submission-v1/
```

Our result on the public validation suite (638 problems, official solver, defaults), from the from-scratch rebuild:

| arithmetic | gsm8k_easy | python_math | mbpp_easy | Final score | C_total |
|---|---|---|---|---|---|
| 146/200 | 67/147 | 139/200 | 10/91 | **49.77** | 81.19% of B (OK, within budget), C_data = 0 |

Validation was used for checkpoint and recipe selection (allowed by the rules), so a lower score on the hidden suite
is expected.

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

## Dependencies

Managed with `uv` (`pyproject.toml`, `uv.lock`). `requirements.txt` is exported from the same lockfile
(`uv export --frozen --no-hashes --extra gpu`) for convenience.
