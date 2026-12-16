# Research report and evidence

`main.tex` is the current four-page main report in the course IEEE class. References and appendices follow. The appendix includes training-source EDA, exact settings, compute recovery limits, 107 recorded full-evaluation endpoints, ethics and AI-use disclosure.

Rebuild all seven figures and the endpoint tables from the repository root with:

```bash
python3 experiments/report/build_figures.py
cd experiments/report
tectonic -X compile --keep-logs main.tex
```

The figure builder needs NumPy and Matplotlib. Install the existing locked
development group with `uv sync --frozen --extra cpu --group dev` on an isolated
CPU environment, or use `--extra gpu` on a suitable idle GPU environment. Do not
synchronize an environment used by running jobs. The root `requirements.txt`
also exports runtime and development dependencies from the unchanged lockfile.
The builder reads committed aggregate metrics and data profiles, validates the
official subset sizes and macro score, reconciles stage sums, and writes
`figure_sources.json` with source SHA256 hashes. `results.csv` maps every endpoint
to its source file. `full_results.tex` is generated from those same values.

To regenerate the training-source profile, recover the indexed snapshot from the PT25 audit and run:

```bash
python3 experiments/report/profile_sources.py /path/to/20261213-pretraining-pt25-combine-f1-a01 --output experiments/report/source_profile.json
```

The profile contains character lengths and calculator-call counts, with no problem or answer text. Original source-file hashes are retained. The numeric call and syntax failure audits are indexed under `experiments/final_handoff`. Paired intervals can be recomputed using that directory's original-output hash-checking analysis script.

Interpretation limits are part of the paper. The coverage correction also changes realized mixture shares. The historical short/general finishing contrast changes sample weights and lengths. The fixed-checkpoint bootstrap omits training variance and adaptive-selection bias. The two selected F1 supervised realizations share a pretrained model. The fresh rebuilt package has its own score. The canonical-split matched study is complete. Its after-RL interval spans zero and its pre-RL interval is positive. Both are conditional on one realization per arm.

The figures use embedded Times-compatible STIX fonts, a restrained palette, fixed line weights and neutral panel titles. All are exported as vector PDFs and 300 dpi previews. No data are smoothed or moved. The plotted gray cohort is restricted to the five approximately 95%-budget experiments. Completed canonical-split results and package evaluation are included in this revision.

For collaborative editing, see [the Overleaf workflow](OVERLEAF.md). Run
`python3 -m scripts.report_project` to export only the thirteen compile inputs and a
source-hash manifest to `output/overleaf/cs433-report.zip`. The ZIP is a snapshot;
an authenticated project connection is required for ongoing synchronization.

The initial 15 December local figure replay used Python 3.11.4, NumPy 1.26.4 and
Matplotlib 3.10.8 and reproduced the original five vector PDFs byte for byte. Exact replay
versions are recorded in `quality_checks.json`; `uv.lock` separately pins the
portable development dependency resolution. The compile-ready report includes
these figure PDFs, so Overleaf does not need Python or Matplotlib.

The later revision uses the title **Training a Small Language Model for Math and
Code**, expands the argument and adds the sixth `learning_signals` figure from
the completed matched-source likelihood probes. Three figures support the main
four pages; source coverage and detailed failure counts remain in the appendix.
The report distinguishes improving token likelihood from solving a whole task,
discusses the joint changes in each comparison, and includes three original
failure examples. Reproduce their post-hoc selection from the indexed diagnostic
archive with `python3 -m experiments.final_handoff.select_error_examples
<archive-root> --output /tmp/examples.json`. No examples are used for training.

Four new confirmation jobs failed before training because their file-input pins
used raw SHA256 values. Corrected descriptors and actual-input checks gate fresh
attempts. Two additional saved-finishing120 children test duration and schedule
progress. No pending or failed run is included as a performance result.

The16 December audit tightens result admission: integer subset numerators, family
aggregation, fixed decoding settings and cumulative budget fractions must agree.
Malformed638-problem evaluations now fail rather than silently disappearing.
Previously reported endpoints cannot vanish on a rebuild. Every table-source
file is included in the provenance index. Nine regression checks cover admission
and bootstrap endpoints. `score_contributions.json` decomposes the final gain by
task for both SFT realizations; it exposes the mixed GSM8K/code trade-offs behind
the similar aggregate scores.

The completed 16 December confirmation cohort is now incorporated: ten additional
full endpoints, both second-parent selection contrasts, finishing60/120 and
native10M/20M dose comparisons. `confirmation_ablation.pdf` is the seventh figure.
The analysis verifies 20 raw/scored output files, exact subset counts, shared PT
and appropriate SFT ancestry, and 11 pointwise paired bootstrap comparisons.
Reproduce it from the indexed archives with:

```bash
python3 -m experiments.final_handoff.reproduce_paired_comparisons /path/to/extracted/archives --confirmation
```

The archive root must contain the six 15 December children plus the original
`20261214-vagrawal-gsm-{short,general}-a02` records. Preserve the original indexed
raw/scored outputs; do not run inference again to substitute them. The resulting
`ablation_analysis_20261216.json` is committed under `experiments/final_handoff`.
The two pre-RL selection effects have positive checkpoint-conditional intervals;
both 20M post-RL selection intervals include zero. The 10M-versus 20M dose contrast
also includes zero. No submission candidate was promoted.

The readability revision uses one first-person narrative and public labels. Runs1
and2 are explicitly defined as two initial SFT executions from shared pretrained
weights. The submitted model and Full training repeat have separate measured
rows. Internal checkpoint names remain only in the appendix mapping and source
records. Main text explains the reasoning behind the comparisons; detailed
mixture weights, learning rates, source matching and secondary intervals are in
the appendix. The main paper remains four pages; the full document is15 pages.
All107 result records and all numeric table/interval cells are unchanged.


## Hosted submission and colleague revision audit (16 December)

The current report incorporates Overleaf/GitHub edit `f140cc1`, preserving the
colleague's contributions. The user chose the hosted full rebuild, RL441,
49.766811% at81.190291%B, as submitted. Earlier51.40/50.98% results remain
exploratory. The document has four main pages and18 total,17 references and
139 source-linked endpoints; all107 previously indexed rows are unchanged.

`colleague_evidence_20261216.json` retains the retrieved metric/metadata values
with original file hashes and Kuma paths. The compact original output bundle
supports CPU-only checking, without loading a policy or executing generated code:

```bash
mkdir -p /tmp/cs433-report-output-audit
tar -xzf experiments/report/colleague_outputs_20261216.tar.gz -C /tmp/cs433-report-output-audit
python3 -m experiments.report.audit_submission /tmp/cs433-report-output-audit --out /tmp/submission-audit.json
```

Compare the resulting report with `submission_audit_20261216.json`. It validates
45 official metric files,13 saved scored/raw files, the submitted ledger, averaged
checkpoint metadata and explicit descriptive error counts. The nine-checkpoint
averages conservatively count intermediate RL prefixes again; this does not
represent extra training. Their reported scores are kept and their cost caveat
is disclosed. No averaged model is selected for submission.

The forced-call/PT17 original scripts and raw outputs were not found after a
search of53 branch tips and relevant history. Their numbers remain clearly
labeled historical notes, with source provenance in
`colleague_notes_provenance_20261216.json`; they are not certified by the checks
above and must not be promoted to official inference results. Independent
scientific review remains pending.


## Descriptive model names

The public report uses **standard math reference** for the earlier pretraining
without added calculation-page selection, **focused model** for the model with
calculation pages upweighted, and **SFT repeat** for its second initial SFT
execution from identical pretrained weights. The **submitted model** is the
separate full rebuild,RL44149.766811%. The appendix maps these names to original
record IDs; source filenames and historical evidence keys are unchanged. All
figure legends, table headings and interval labels use the same names. Numerical
cells and all139 result rows are unchanged; four main pages/18 total.
