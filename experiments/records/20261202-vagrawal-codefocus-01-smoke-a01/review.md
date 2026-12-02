# Fresh code-focus smoke review

Execution: executed; Slurm5172549 COMPLETED, exit0:0, allocated4m31s on oneL40S
(0.07528 GPU-hours). Source589eae88373416ef513fe8efdb50ab1f95680d2d.
Independent scientific review pending. This is a diagnostic pipeline result,
not an experiment-quality score or a submission candidate.

Both small-model and actuald12 FLOP checks passed at the unchanged official5%
threshold. The provided complete smoke ran data preparation, tiny tokenizer,
pretraining100, SFT40, evaluation and packaging; packed source allocation audit
passed. The environment was reused without dependency synchronization. Both
FLOP stages and smoke exit0. Real experiments import the fixed baseline tokenizer
and appropriate real-model lineage, never these diagnostic weights/tokenizer.

Selected diagnostic SFT40 SHA256 `62add655089d041369c0503ac15510fe33c97520880dd68bc0ccbea660046bf2`; packaged copy has the same hash.
Full diagnostic lineage and source manifests are in retained metadata. This
smoke's limited evaluation is not the full638 quality protocol used by the three
main experiments; no quality comparison is claimed. No missing scores guessed.

The wrapper sealed and verified the scratch destination; the preparation job
reverified all55 indexed files and the exact smoke source/recipe before starting.
Locally18 indexed compact files and the archive-index anchor match. Bulk logs,
data and tiny weights remain at the [archive locator](archive.json), under the
user-accepted temporary scratch retention. No durable backup is claimed.

Next: preparation5172551 running; three model jobs5172552/5172553/5172555 remain
held until successful preparation. [Design and protocol](../../studies/code_focus_independent_2026-12-02.md).
No performance result or independent reviewer sign-off exists.
