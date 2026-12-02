# Interrupted smoke: scheduler warning

Execution: interrupted; Slurm5180926 failed after885 seconds. Both small/d12
FLOP checks passed. Full provided smoke did not finish. The wrapper recorded
SIGUSR1 (signal10) and forwarded SIGTERM; the30-minute sbatch request inherited
a15-minute-before-timeout warning. Cold catalog downloads consumed most of the
available training time. No full-size experiment ran; all five descendants were
cancelled before allocation.

Wrapper verified40 destination files and exported this record. Raw logs and
inputs remain in the temporary scratch archive (see archive.json); no scientific
quality result is claimed. Retry uses a fresh ID, one-hour walltime/five-minute
warning and hash-pinned raw task caches. Scientific experiment configs unchanged.

[Protocol and retry](../../studies/sft_quality_scale_2026-12-02.md).
Independent scientific review pending; no reviewer sign-off.
