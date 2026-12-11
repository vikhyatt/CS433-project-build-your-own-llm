# Reproducing our submission candidate

The candidate is native RL with 2e7 math tokens on top of PT10-F1 pretraining and the coverage-first control SFT:
attempt `20261210-achkrou-c4-rl-m20r-a01`, step 418, checkpoint SHA256
`ef939a2a4c5eb3be225f3293f4da950269c7d720d9c0eb66cb2bea69f1d2977d`. It scores 39.13% on the 638-problem validation
suite and uses 81.09% of B (2.4326e18 FLOPs). Status: **awaiting independent scientific review**.

## One command

```bash
uv sync --frozen --extra gpu          # pinned environment (skip if already synced)
bash runs/experiment.sh               # 1 GPU, as the candidate was trained; NPROC=4 bash runs/experiment.sh on 4 GPUs
```

The runner rebuilds everything from scratch using only committed files:

1. catalog data through the standard pipeline;
2. the fixed tokenizer;
3. pretraining (5176 steps);
4. SFT (768 steps);
5. native RL (2e7 math tokens);
6. the official evaluation on `data/val`;
7. `scripts/make_submission.py` and `scripts/evaluate.py --submission`.

The package goes to `$OUT` (default `submission/`). Set `NANOCHAT_BASE_DIR` to a fresh directory. On one L40S the
whole run takes about 10 hours; the stage times of the original runs are in
[`experiments/report/reproducibility.md`](experiments/report/reproducibility.md).

## Checks

| Check | Command | What it verifies |
|---|---|---|
| Runner = executed lineage | `python -m scripts.verify_runner` | 40 checks: every command and argument equals the executed recipes and checkpoint configs; the ledger chain is below 3e18; data fingerprints equal the committed manifests; protected files are identical. |
| Syntax and dry run | `bash -n runs/experiment.sh`; `DRY_RUN=1 bash runs/experiment.sh` | The runner parses; prints every command without running anything. |
| FLOP estimates | `python -m scripts.check_flops --depth=12 --max-seq-len=1024 --window-pattern=L` | The architecture's FLOP estimates are exact. |
| Small-scale end-to-end test | `REPRO_SCALE=tiny bash runs/experiment.sh` | Every stage through packaging and `evaluate --submission` at tiny size (depth 4, a few steps). Never a candidate. |
| Compare a rerun with the lineage | `python -m scripts.report.compare_rerun --dir <rerun dir>` | Fingerprints, tokenizer, ledger, score within noise, no collapse, packaging status. |

On Kuma, `runs/kuma/reproduce.sbatch` runs the runner from a fresh clone of a pinned commit on a fresh base
directory and saves evidence. The full-scale rerun `20261211-achkrou-c8-full-a01` (job 5273567, 8 h 44 min on
1× L40S) passed every check: data fingerprints and tokenizer identical, ledger within rounding, score 39.45 vs the
candidate's 39.13 (within noise), no collapse, `status: OK, within budget`. Details in
[`experiments/report/reproducibility.md`](experiments/report/reproducibility.md).

## Credits

amoussi wrote the runner and the PT10-F1 data, tokenizer, pretraining and SFT commands. achkrou added the RL,
evaluation, packaging, dry-run and tiny modes.
