# Completed: 20261203-vagrawal-coverage768-01-sft-a01

Execution: executed; every recorder stage exit0 and wrapper exit0. Slurm
COMPLETED/exit0:0. Destination scratch archive was verified by the wrapper; its
artifact-index anchor was rechecked on Kuma, with compact indexed files
SHA256-checked on Kuma and locally. Scratch is user-authorized temporary storage,
not a durable backup. Independent scientific review pending.

Original full638 official evaluation, oneGPU/batch256/default solver and
decoding. All counts below are from official aggregate JSON; a fresh per-problem
comparison/uncertainty audit has not been performed in this status check.

code/mbpp_easy: 13/91 (14.2857%); code/python_math: 134/200 (67.0000%); math/arithmetic: 28/200 (14.0000%); math/gsm8k_easy: 49/147 (33.3333%). Overall **32.154762%**.

Preselected final step768, SHA256 `872f66f7ce9237d0447ee30771ca37fc8b238ab1a25f958defbc2bd9dc52953b`.
Parent base:20261201-vagrawal-webmathcode-01-data-a02:5176, with inherited optimizer.
C_pretrain=2.100013061124391e+18, C_SFT=3.115939008778076e+17,
C_RL=0, C_total=2.4116069620021985e+18 (80.386899% B), C_data=0.

Producer execution audit passed geometry/batches/context, complete finite
updates, optimizer loading, bf16/SDPA/world size, cumulative ancestor ledger and
SFT fingerprints. Selected weight SHA matches the sealed artifact index; actual
weight binaries were not downloaded or rehashed locally during this status check.
Native CPU packing replay reports zero repeated row presentations in all four
larger sources; GSM8K/MBPP never exceed two presentations per row. This is a
replay tied to the exact inputs/loader/mixture, not direct GPU row telemetry or
semantic deduplication across sources. Source proportions changed as declared.


[Completion snapshot](../../analysis/20261203-coverage-completion.json).
No retraining or relaunch was performed by this status check.

## Diagnostic audit,2026-12-05

[Research report](../../analysis/20261205-research-diagnostics/report.md) adds
hash-reconciled full638 per-problem uncertainty, faithful raw replay (zero drift),
native sandbox failure categories and matched loss/RL-readiness probes. The
original final768 selection/SHA/score and lineage are unchanged. This updates
evidence analysis, not independent scientific sign-off; review remains pending.
