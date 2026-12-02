# Code-focused model diagnostics, 2026-12-02

Owner: vagrawal. User requests detailed diagnosis and literature-grounded next
experiments. This study performs no policy training and launches no training
sweep. Status: diagnostic preparation; independent scientific review pending.

Primary models: codefocus30/20/20+original SFT85; Python-focused SFT384 and768.
Matched controls: original40/20/10+SFT85 and original six-source SFT384/768.
All selected final checkpoints remain unchanged. Recipe:
`configs/experiments/20261202-vagrawal-codefocusdiag-01.json`.

Predeclare three full638 unchanged raw-generation replays with drift checks,
873 original program executions +273 visible MBPP diagnostic executions in the
original sandbox, and secondary full638 evaluation of Python384 step200 and
Python768 steps200/400/600. A two-item inference-only smoke gates the job. No
prompt, decoding, test, scoring or protected source changes. Thin model/meta and
reference outputs are hash-pinned to sealed producer records. Existing original
model diagnostics remain controls rather than newly rerun training replicates.

Read-only CPU audit of the exact same six SFT source pools: complete/truncated
supervision, assistant-mask density, AST/function/import/length and normalized
literal-template proxies. No source rewriting, new datasets, data filters or
execution of training code. Proxy counts do not establish semantic correctness.
All model/data compute occurs under Slurm cs-433/l40s/academic,1GPU/8CPU; shared
pinned environment reused. Estimated0.25–0.5 allocated GPU-hours,30-minute limit;
no incremental lineage training FLOPs/data selection model FLOPs. Scratch bulk
archive, home compact evidence, W&B online, isolated immutable checkout.

Local and pinned-environment regression tests and expanded-command inspection
precede execution. This is analysis-only instrumentation: training/model/loader,
protected source, tokenizer and lockfile remain unchanged; no full training smoke
is required. Inference-only smoke is distinct from model quality. Any failures
remain recorded. After completion, verify archive destination and downloaded
metrics, export compact record, fill review, update owner/shared summaries and
publish the full analysis. Do not invent an independent reviewer sign-off.

Planned analysis: lineage/geometry/resolved flags and manifests, all638 output
counts, equal-subset aggregate, paired stratified bootstrap(10000,seed0), task
fix/regression transitions, loss/heldout curves, actual source packing/exposures,
training-target density, saved checkpoint behavior and selected raw examples.
Original final selections remain primary; intermediate results are secondary.
Literature informs hypotheses, not externally validated numeric allocation rules
for this286M model. Iso-total pretrain/SFT allocations require matched total
positions and native pretraining schedule horizons; an early checkpoint from a
longer run is a truncated schedule diagnostic, not a matched fresh shorter run.
