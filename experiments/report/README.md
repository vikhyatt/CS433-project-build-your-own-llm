# Research report and evidence

`main.tex` is the four-page main report in the course IEEE class. References and
appendices contain source statistics, exact recipes, controlled comparisons,
error analysis, 139 evaluated checkpoints, ethics and the AI-use disclosure.
The submitted model is the full rebuild at RL step441:49.766811% using81.190291%
of the budget. The51.40/50.98% development results remain separate.

## Build the report

From the repository root:

```bash
python3 experiments/report/build_figures.py
cd experiments/report
tectonic -X compile --keep-logs main.tex
```

The figure builder needs NumPy and Matplotlib. Install the locked development
group in an isolated environment with `uv sync --frozen --extra cpu --group dev`
(or `--extra gpu` on a suitable idle GPU machine). Never synchronize an environment
used by a running job. `requirements.txt` exports the same dependency groups.
Compile-ready vector figure PDFs are committed, so Overleaf needs no Python.

The builder validates official task sizes, macro scores, decoding and stage sums.
It generates seven figures, the full result table and paired-interval table.
`figure_sources.json` hashes all78 inputs; `results.csv` maps139 rows to their
sources. The eighth figure is a timeline drawn directly in LaTeX. The figures use
STIX fonts, a restrained palette and vector output, with no smoothing or moved
observations. Exact local replay versions are in `quality_checks.json`.

## Names and comparisons

- **Standard math reference:** pretraining without extra calculation-page selection.
- **Focused model:** calculation-page pretraining followed by initial SFT.
- **SFT repeat:** another initial SFT execution from identical focused pretrained weights.
- **Submitted model:** the separate full rebuild, including all post-training stages.

Original checkpoint IDs are mapped in the reproduction appendix. Figures and
text use **calculator SFT** for the short additional supervised stage.

The coverage correction changes both distinct-example coverage and sampling
weights. Calculator SFT changes data, batch size and optimizer initialization;
the matched data-selection study separately controls pool size and solution
length. Both pre-RL selection intervals are positive; both20M post-RL intervals
include zero. Fixed-checkpoint intervals exclude training variance and adaptive
validation selection. The initial SFT repetitions share pretraining and are not
an independent seed sweep. Weight averages remain exploratory and unsubmitted.

## Reproduce the checks

The compact original-output bundle permits CPU-only checking without loading a
policy or executing generated programs:

```bash
mkdir -p /tmp/cs433-report-output-audit
tar -xzf experiments/report/colleague_outputs_20261216.tar.gz -C /tmp/cs433-report-output-audit
python3 -m experiments.report.audit_submission /tmp/cs433-report-output-audit --out /tmp/submission-audit.json
```

Compare with `submission_audit_20261216.json`. This checks45 official metric files,
13 saved scored/raw files, the submitted ledger, averaged-model accounting and
specified error categories. `colleague_evidence_20261216.json` preserves retrieved
metadata with original hashes and Kuma locations. The original107 result rows
remain unchanged in the expanded139-row table.

Reproduce the11 paired follow-up comparisons using the indexed archives:

```bash
python3 -m experiments.final_handoff.reproduce_paired_comparisons /path/to/extracted/archives --confirmation
```

The archive root needs the six15December children and the original
`20261214-vagrawal-gsm-{short,general}-a02` records. Use the indexed raw/scored
outputs, without substituting a new inference run. Results are committed in
`experiments/final_handoff/ablation_analysis_20261216.json`.

The calculator forced-call and sampling diagnostics have retained summary counts
but unavailable original scripts/traces. Their provenance and search record are
in `colleague_notes_provenance_20261216.json`; the paper states the replay limit
in the diagnostics appendix. They are not official evaluation scores.
Independent scientific review remains pending.

Regenerate source statistics from the indexed PT25 input snapshot with:

```bash
python3 experiments/report/profile_sources.py /path/to/20261213-pretraining-pt25-combine-f1-a01 --output experiments/report/source_profile.json
```

This profile contains lengths and call counts, not source problem/answer text.
The original source hashes remain recorded. Reproduce the illustrative failure
selection with `python3 -m experiments.final_handoff.select_error_examples
<archive-root> --output /tmp/examples.json`; these outputs are never training data.

## Collaborate through Overleaf

See [OVERLEAF.md](OVERLEAF.md). `python3 -m scripts.report_project` exports the13
compile inputs and a hash manifest to `output/overleaf/cs433-report.zip`.
Before editing or publishing, fetch the report mirror and preserve coauthor
changes. GitHub/Overleaf synchronization is manual. The current draft preserves
coauthor edit`f140cc1`; `overleaf_project.json` records the last published snapshot.
