# RL50M diagnosis — executed, awaiting independent scientific review

Job5211596 COMPLETED/0:0,19m22s,cs-433/l40s/academic,oneGPU8CPU.
Source23a1ae7; all9 stages exit0; pinned environment reused, no installation.
24 cluster preflight checks, unchanged native-source/tokenizer admission and a
separate2-problem inference smoke pass. Read-only weights/probes; no policy or
optimizer updates, no new policy training FLOPs or model-based selection cost.
Diagnostic allocation0.3228GPUh plus0.0039GPUh failed preflight. Original
preselected policy finals and complete ledgers remain unchanged.

## Official measurements

All638,original solver/prompts/decoding/scoring,oneGPU,batch256,greedy1/max512.
Order:arithmetic/200,GSM/147,Python-math/200,MBPP/91.

- Requested hybrid500:23/56/143/2,30.823260%;81.192141%B.
- Math300:22/52/137/12,32.015241%.
- Math400:28/51/123/9,30.020997%.
- Math823 final replay:2/30/0/0,5.352041%;82.110100%B.
- Hybrid1135 final replay:16/49/134/2,27.632784%;82.148875%B.

Both final replays match all638 original outputs/correctness decisions exactly;
original final results remain authoritative. Intermediate measurements are
retrospective diagnostics, not promoted checkpoints or new candidate designs.
Without reference, alignment fields are explicitly null, not fabricated0 drift.
Hybrid500 raw SHA256:
700a4ce9cc6b5113c5d874fed3a6fe696577849d25e022566aa21e1e89f8e2f1.
All10 imported model/meta pairs reconcile byte counts/SHA256 with sealed producer
indexes; original architecture and full base5176/SFT768 ledger prefix preserved.
All10 weight sets finite; probe parameter versions unchanged, matching prompt/
heldout-batch hashes, original tokenizer unchanged. Selected source steps/SHA256
and exact P/S/RL/total/data budget terms are in the linked derived summary.

## Diagnosis and evidence

Exact SFT generator replay reproduces original768 consumed-row counts/shares.
Both native math streams share8672 problem-prefix draws; prior SFT-consumed
fraction stays84–86%. Epoch2 isglobal444(math)/936(hybrid), after decline onset.
Fixed identical prompts show math deterioration, long-output degeneration in
math-only, and later shorter-response degradation in hybrid. Code probes separate
TinyGSM and MBPP:hybrid500 visible-test reward100%,all source tests6.25%,all16
reference solutions pass those tests. Official MBPP outputs88/91 direct visible-
answer literal returns at500; final87/91. No protected code/reward/training data
was modified; extra source tests are analysis only. Historical gradient/optimizer
moments/per-problem rollouts are unavailable; no claimed exploding-gradient cause.
See [full report](../../analysis/20261205-rl-collapse/report.md) and
[derived summary](../../analysis/20261205-rl-collapse/diagnostic-summary.json).

Wrapper verifies all103 sealed destination files; collection anchor and75
indexed compact/raw hashes verified locally. Full native archives/ledger/input
snapshots remain on temporary user-authorized scratch; compact record and2MB
raw/log package retained in home, package SHA incollection.json. Git holds compact
records/plots/statistics, no policy weights or secrets. Raw outputs/fixed samples
remain in the archive, never become training text. All4 original RL negative and
near-null outcomes retained. Conditional paired problem intervals exclude training
variance, adaptive/multiple comparisons and scientific sign-off.

Earlier5211593/a01 failed on stale frontend quota metadata before recorder,
inference or policy updates. Failed Slurm logs/receipt and exact stderr hash
preserved in collection.json; refreshed publisher, fresh a02, no scientific
recipe/source change or safety-check waiver. No failed evidence overwritten.

Conclusion:keep32.1548% SFT control. More native RL is not a supported monotonic
improvement; visible-test reward shortcuts and loss of learned behavior explain
these observed failures better than a sudden unseen-data switch. No further
training launched. Independent reviewer:none available; status awaits review.
