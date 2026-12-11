# Report material (campaign 8, achkrou, branch `docs/report-achkrou`)

Status of every experiment: **awaiting independent scientific review**. Every number comes from committed records,
ledgers, evaluation outputs or manifests. The script that produces each value is named in the file.

| Rubric | Files |
|---|---|
| B Methodology (30) | [`methodology.md`](methodology.md), [`limitations.md`](limitations.md), [`inventory.md`](inventory.md) |
| C Analysis (15) | [`analysis.md`](analysis.md), `data/noise.json`, `data/errors.json`, `data/decontam.json`, `data/rl_curves.json` |
| D Report (15) | [`outline.md`](outline.md), [`results_tables.md`](results_tables.md), [`compute.md`](compute.md), [`related_work.md`](related_work.md), `figures/fig1–6.{pdf,png}`, [`data_card_draft.json`](data_card_draft.json) |
| E Code & reproducibility (10) | [`../../REPRODUCE.md`](../../REPRODUCE.md), [`reproducibility.md`](reproducibility.md), `runs/experiment.sh`, `scripts/verify_runner.py`, `runs/kuma/reproduce.sbatch`, `scripts/report/`, full-rerun comparison [`data/rerun_20261211-achkrou-c8-full-a01.json`](data/rerun_20261211-achkrou-c8-full-a01.json) |

## Inputs

- `data/outputs/*.jsonl.gz`: official per-problem outputs of 14 key checkpoints, gzipped copies. Their origin and
  SHA256s are in `data/outputs/SOURCES.sha256`.
- `lineage/`: unchanged copies of amoussi's lineage evidence (recipes, run records, checkpoint metadata, manifests).
  Origin in `lineage/SOURCES.sha256`.
- `data/sacct_*.psv`: Slurm accounting snapshots.

## Regenerate

```bash
python -m scripts.report.noise         # paired bootstrap, 10k, seed 0
python -m scripts.report.errors        # re-executes code answers in the official sandbox (~10 min, CPU)
python -m scripts.report.compute       # also writes compute.md
python -m scripts.report.tables        # results_tables.md, inventory.md
python -m scripts.report.decontam --flagged <report.jsonl> --log <decontaminate stdout> --inputs <inputs list>
python -m scripts.report.ablation_identity
uv run --no-project --python 3.10 --with matplotlib==3.10.9 python -m scripts.report.figures
```
