# Completed: 20261212-vagrawal-f1-01-prep-a01

Execution: executed; every recorder stage exit0, Slurm COMPLETED/0:0.
Full scratch archive destination verified on Kuma; artifact-index receipt checked,
and downloaded compact indexed files SHA256/size checked locally. Scratch is
temporary, not a durable backup. Independent scientific review pending.

Exact source commit: `b2c51f6c20886927ca6c4f88cea9010bf6b39af6`. See recorded recipe, source hashes and
[study](../../studies/f1_sft_rl_20261212.md). No protected-file or native reward/solver
changes. cs-433/l40s/academic1GPU, pinned environment and online W&B.

All source builds, nativeSFT1109 packing and first-pass capacity gates passed.
Scaled calc quota capped at665088 packed rows; residual moved to rest per frozen
rule, before policy updates. Control large-source SFT rows at most once; GSM/MBPP
at most twice. No policy weights trained in this preparation attempt.

No local binary weight rehash or independent reviewer sign-off. Full analysis:
[results](../../analysis/20261213-f1-results.md).
