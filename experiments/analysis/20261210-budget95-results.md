# Five95%-budget experiments — completed10 December2026

All five candidates and the shared parent COMPLETED/0:0. Every recorder stage
and full638/default official evaluation passed; destination archive receipts/indexes
verified. No new policy job running. Unrelated contract jobs5229947/5229952 remain
held. Independent scientific review pending; working_reference_v2 unchanged.

| Model | Arithmetic/200 | GSM/147 | Python-math/200 | MBPP/91 | Overall% | PT/SFT/RL/total%B |
|---|---:|---:|---:|---:|---:|---|
| control | 28 | 49 | 134 | 13 | 32.1548 | 70.00/10.39/0.00/80.39 |
| both | 43 | 44 | 143 | 11 | 33.7550 | 70.00/10.39/0.00/80.39 |
| Pretraining-heavy | 30 | 53 | 143 | 15 | 34.7595 | 84.61/10.39/0.00/94.99 |
| Balanced allocation | 38 | 58 | 137 | 14 | 35.5851 | 79.99/15.00/0.00/94.99 |
| Math-heavy85/10 | 39 | 52 | 138 | 8 | 33.1663 | 85.00/9.99/0.00/94.99 |
| SFT native repetition | 32 | 54 | 150 | 8 | 34.1315 | 74.99/20.00/0.00/94.99 |
| SFT unique-first | 29 | 48 | 154 | 11 | 34.0602 | 74.99/20.00/0.00/94.99 |

## Interpretation

Balanced80%PT/15%SFT gives the highest observed score35.5851%, +3.4303pp versus
the32.1548% operational control and+1.8301pp versus the previous33.7550% high.
It gains10 arithmetic/9 GSM/3 Python-math/1 MBPP successes versus the control.
No candidate reaches40%. Math85, despite the lowest own-mixture PT loss, scores
33.1663%; lower mixed BPB did not identify the best downstream recipe.

The clean ordering pair shares the exact PT5545 model/optimizer, finite source
multiset and1479-step horizon. Unique-first34.0602% versus native34.1315%
(-0.0712pp): +4 Python-math/+3 MBPP, -3 arithmetic/-6 GSM. Coverage improves
1255146→1417378 unique physical rows, but no overall gain is established.
Native repetitions can occur early by seeded shuffle (declared exception);
unique-first first repeat at1117 after1417282 rows,96 deferred within100.
All unique-first pools reach100% coverage; max2 presentations/row. These are
physical identities, not semantic/cross-source deduplication.

## Conditional uncertainty

Paired stratified problem bootstrap,20000 resamples/seed0, matched638 IDs and
hash-verified original raw outputs. No training replicates or adaptive/multiplicity
correction; intervals condition on selected fixed checkpoints.

| Candidate | Delta control pp | Conditional95% interval | Delta previous best pp | Conditional95% interval |
|---|---:|---|---:|---|
| Pretraining-heavy | +2.6047 | [-0.5903, 5.8752] | +1.0045 | [-2.5987, 4.6644] |
| Balanced allocation | +3.4303 | [0.2108, 6.7154] | +1.8301 | [-1.7950, 5.4729] |
| Math-heavy85/10 | +1.0116 | [-2.2284, 4.2805] | -0.5886 | [-3.9738, 2.8141] |
| SFT native repetition | +1.9767 | [-1.2764, 5.3358] | +0.3765 | [-3.3171, 3.9406] |
| SFT unique-first | +1.9055 | [-1.4435, 5.2996] | +0.3053 | [-3.1136, 3.7517] |

Balanced vs control has a positive conditional interval, but its interval versus
the previous best includes zero. No robust new-best claim or reference promotion.
Ordering-pair interval[-3.3404,+3.2239]pp includes zero and exceeds the±2pp
equivalence margin: this is inconclusive, not proof of equivalence.

## Scope and reproduction

Allocation arms jointly change horizon, mixture and normalized LR/weight-decay
progress. They are equal-total-compute recipe comparisons, not an isolated causal
estimate of the optimal PT:SFT ratio. Every lineage94.992863%B; shared parent
counts once in exploration and in each child lineage. Successful six policy-stage
allocations total30.9403GPUh including overheads, not the lifetime exploration total.

Exact scientific settings: [study v4](../../configs/studies/20261209-budget95-v4.json).
Raw results and recipe/control paths: [machine-readable analysis](20261210-budget95-results.json).
[Collection hashes](../launches/20261210-budget95-results-collection.json).
Runtime branches records/budget95-{pt-heavy,balanced,math85,parent,repeat,unique}-a04
preserve generated input recipes and exact recorded commits. No weight/data blobs
in Git; scratch paths/complete lineage are in each recorded recipe/archive locator.
523 compared-model indexed compact files plus41 parent files checked locally,
all raw outputs checked against archive indexes. Selected checkpoint hashes match
sealed indexes; no local binary weight rehash or independent scientific review.

To reproduce aggregate/paired analysis, download the seven named raw output files
from the indexed archives into a folder, named control.jsonl,both.jsonl,pt_heavy.jsonl,
balanced.jsonl,math85.jsonl,repeat.jsonl,unique.jsonl. Set scripts.summarize_mixture_results.RUNS
to the models/run_id mapping in the saved JSON, with control first; call summarize(folder).
Use scripts.analyze_research_evidence.paired on matched ID dictionaries for versus
previous-best and ordering contrasts. Original method source hashes are recorded.
