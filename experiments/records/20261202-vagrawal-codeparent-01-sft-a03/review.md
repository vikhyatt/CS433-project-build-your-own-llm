# Completed code-heavy parent + balanced SFT768

Execution: executed; Slurm5181022 COMPLETED, exit0:0,1h10m37s allocated.
All768 updates, full official638 evaluation and protocol audit passed.
Independent scientific review pending.

Control:20261201-vagrawal-sftscale-768-sft-a02. Exact original six-source SFT
pools/epoch mixture, LR procedure/batch/context/tokenizer/evaluation held fixed.
Only pretraining parent changes to the saved30/20/20 code-heavy step5176, with
all optimizer shards. Its old SFT85 descendant is not an ancestor.

Selected predeclared final SFT step768, SHA256
`9c5f6cddadc8c8a8e925a5a026aea05b48afc44553ddcd30fbfd793734da8ac2`.
Resolved worker commit `1f1082e730cfeb9e98ad91b0b73e0e8fbbce8f07`; canonical generated recipe imported
byte-identically and checked against the recorded source hash. Full source archive
remains in the sealed run. [Mechanical comparison](../../analysis/20261203-codeparent-result.json).

| Subset | Code-heavy parent +SFT768 | Matched original parent +SFT768 |
|---|---:|---:|
| Arithmetic |14/200 (7.00%) |23/200 (11.50%) |
| GSM |38/147 (25.85%) |40/147 (27.21%) |
| Python-math |122/200 (61.00%) |117/200 (58.50%) |
| MBPP |9/91 (9.89%) |6/91 (6.59%) |
| Overall |25.9351% |25.9511% |

Code family35.4451%, math16.4252%. C_pretrain2.100013061124391e18,
C_SFT3.115939008778076e17, C_RL0, C_total2.4116069620021985e18
(80.3869%B), C_data0. Final is the equal-subset mean, not pooled accuracy.

All638 output IDs/labels/aggregates checked against the unchanged suite. Original
solver/settings, protected/model/training/loader/lock hashes match control;768
finite logged losses, actual geometry/batches/bf16/SDPA/loaded optimizer, stage
fingerprints/cumulative ledger and ancestor input inventories/URIs pass.49
retained compact indexed files and archive-index anchor match; raw answers/log
hashes match sealed indexes. Wrapper verified181 destination archive files.
Large binary weights were not downloaded/rehashed locally; selected hash comes
from the verified recorder index/protocol audit. Scratch is temporary, not backup.

Observed overall change-0.01596pp; paired-problem95% bootstrap interval
[-3.770,3.618]pp (10000 draws,seed0,stratified subsets). It excludes
training variation and has no multiplicity correction. MBPP fixes6 old failures
and loses3 old successes; code gains are offset by math regressions. This is an
observed trade-off and overall tie, not proof of a generalizable improvement.
No retrospective checkpoint choice, training replication or reviewer sign-off.
