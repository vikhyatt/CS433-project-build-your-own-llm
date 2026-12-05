# Calculator-span audit — executed, awaiting independent review

Job5211768 COMPLETED/0:0 in104s,cs-433/l40s/academic,oneGPU8CPU.
Source23634f6,all4 stages exit0. Fresh same-commit smoke archive verified,
unchanged-native-source/tokenizer admission and separate2-problem inference
smoke passed. No optimizer construction,policy update,protected-file change,
generated training data or Python-contract audit. Policy training FLOPs0,C_data0;
allocated inference/verification0.02889GPUh,not charged to policy lineage.

Matched base5176/control200/400/600/768 exact imported model/meta identities
reconcile against producer indexes. All weights finite, architecture/tokenizer
fixed, parameter versions unchanged. Native token IDs/masks match the span
observer for all7473 GSM train/internal-heldout conversations.64 actual-consumed
train rows by200 and all373 internal-heldout rows use identical batches/target
counts/hash across every model. External calculator outputs masked; no truncated
GSM rows/calls or numeric-reference discrepancies within1e-6 tolerance.

SFT768 conditional heldout call-open top1:90.36%,call-close99.91%,operator tokens
99.63%;1015/1162 complete calls have every token top1 under reference prefixes.
This is not autonomous tool-use or official task accuracy.62.05% of heldout
expressions already appear in immediately preceding reference assistant text;
61.87% of train expressions do too. Broad tool-format forgetting is not supported;
first introduction/planning of expressions remains an unmeasured bottleneck.
No calculator objective/data intervention is authorized or launched here.

[Report/figure](../../analysis/20261205-calculator-spans/report.md),
[full stats](../../analysis/20261205-calculator-spans/summary.json),
[hash/cost receipt](../../analysis/20261205-calculator-spans/collection.json).
Both source snapshots,raw per-document measurements and logs remain indexed in
scratch; verified compact/raw package retained in home.29 destination files
verified by wrapper;44 smoke+audit compact/raw hashes rechecked locally,plus GSM
sources. Scratch is temporary,user-authorized storage. New half-LR SFT is separate
and still running; its result unknown. Internal holdout may overlap semantically
with other sources; different-cohort means are not causal exposure comparisons.
Independent scientific reviewer:none available;leave awaiting review.
