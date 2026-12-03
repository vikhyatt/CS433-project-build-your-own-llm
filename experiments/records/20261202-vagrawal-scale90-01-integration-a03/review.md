# Completed75% pretraining +15% balanced SFT

Execution: executed; Slurm5181023 COMPLETED7h10m29s/exit0:0; all stages
including source-allocation/evaluation/protocol audit passed. Fresh random
pretraining5545 +SFT1109, fixed4:2:1 pretraining proportions and original
balanced six-source SFT physical shares. Joint scaling comparison, not a pure
pretraining or iso-total allocation test. Larger finite SFT pool changes shuffle
and normalized LR horizon; unique source pools unchanged.

All638 official problems, same solver/batch256/oneGPU/default decoding:
arithmetic25/200 (12.50%), GSM44/147 (29.93%), Python106/200 (53.00%),
MBPP6/91 (6.59%); final25.506345%, versus matched-recipe80.39%B
control25.951073%. No overall gain established by this single run.

Preselected final1109 SHA256`6c48205cbfaa2447f8e4562963fa3af6331184555c2aedb19ed6f40571d99fc8`.
C_pretrain2.249724193186775e18, C_SFT4.49944838637355e17, RL0,
C_total2.69966903182413e18 (89.9889677%B), C_data0.

Producer protocol audit verifies geometry/batches/optimizer load, finite updates,
lineage/source fingerprints and cumulative compute; pretraining readers remain
first-pass through the selected horizon. Wrapper sealed/verified the temporary
scratch destination; compact87 indexed files and archive-index anchor checked
locally. All638 raw IDs/counts/aggregate scores, raw log/output hashes, protected/model/
training/loader/lock hashes, runtime geometry/batches/bf16/SDPA/optimizer, finite
updates, ancestor inventory URIs/fingerprints and cumulative stage ledger passed
the local mechanical comparison. Raw answers remain outside Git. Independent scientific review pending; no reviewer sign-off.

[Comparison audit](../../analysis/20261203-scale90-result.json). Overall change-0.4447pp, paired-problem95% interval[-3.939,3.020]pp; includes0 and excludes training variance.
