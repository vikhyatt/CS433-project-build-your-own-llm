# Read-only RL-readiness probe — executed, awaiting independent review

Job5210148 completed/0:0 in6m07s (one allocated GPU,0.10194 GPUh), cs-433/l40s/academic.
Source62e23b51dfe51e0a455247b514db6fadb0a34dd2. All four recorder stages exit0,
including unmodified-native/tokenizer admission and2-problem inference smoke.
The scratch destination was verified by the wrapper; its compact export anchor
and16 locally present indexed files were rehashed locally. Scratch is temporary,
not backed up. The raw1536 sampled completions remain only in the archive.

Control is coverage-first SFT768 from70%-parent40/20/10, with complete original
lineage. Original selected raw model SHA256
`872f66f7ce9237d0447ee30771ca37fc8b238ab1a25f958defbc2bd9dc52953b`;
recipe file-input treehash `369eb9e06b019da3dc43f66d2a4f7b07a9967f85ed1834249e8c4dd010d392e1`
is the inventory wrapper hash, not a different weight-file hash. It reconciles
with the original artifact index. Fixed tokenizer treehash
`a0ad5a347ebb10977544a8249fa345f9814c0048dc2f6a708f8d7eed60c696db`.
Model d12/768/context1024, oneGPU; no optimizer constructed/updated, no checkpoint
created. Native files, catalog fingerprints and exclusion signatures admitted;
parameter version counters unchanged. Original data/compute ledger is retained.

[RL summary](metrics/rl_readiness.json):32 problems/source, GSM8K/TinyGSM/MBPP.
Native16 samples,T1,top50,max256. Mixed groups26/22/8; all-zero6/10/24.
Greedy256 solves19/15/8; any-correct-in16 solves26/22/8. Greedy-fail with sampled
success8/7/3. Sample reward means34.7656%/28.125%/2.1484%.
These training-catalog diagnostics are not validation accuracies, inference
policies or proof of RL generalization. No generated SFT data or reward changes.

Inherited C_pretrain=2.100013061124391e18,C_SFT=3.115939008778076e17,C_RL=0,
C_total=2.4116069620021985e18=80.386899%B,C_data=0. New policy training=0.
Observed native-equivalent sampled rollout cost8.0949693088512e13 FLOPs,
340081 sampled tokens, excludes greedy probe and other overhead.
Original official candidate score remains32.154762%; counts arithmetic28/200,
GSM49/147,Python-math134/200,MBPP13/91. The2-problem smoke is not a new full
validation score. No candidate was reselected.

Conclusion: usable relative reward variation exists especially for math; code
rewards are sparse. A small native RL pilot has a concrete rationale but remains
a future training proposal. See the [research report](../../analysis/20261205-research-diagnostics/report.md).
Scientific status: awaiting review; no independent reviewer/sign-off available.
