# Clarification and audit correction — 7 December 2026

The user quoted the exact three-step plan: reasoning diagnostic; full Python
contract audit; then an audit-informed, tightly controlled SFT selection arm.
The prior receipt lists eight submitted jobs, including only four policy
candidates. Its static contract-preparation implementation was incomplete:
source-test execution, mutation/dependency evidence and several operation
categories were absent. The precommitted85% static selector was premature.
Old files and attempt IDs remain unchanged to preserve the record.

Initial hold attempts failed DNS. Access subsequently recovered and `scontrol hold
5229952` succeeded: live scheduler confirmed PENDING,Reason=JobHeldUser,RunTime0.
Selection has performed no training. Partial prep5229947 is also held. Keep both held pending full audit review and
a new frozen rule/proof. Independently authorized reasoning and three PT mixture
studies remain unchanged. Static preparation is partial read-only evidence.

## Complete read-only audit

New recipe: `configs/experiments/20261207-vagrawal-python-contract-02-audit.json`.
New attempt ID: `20261207-vagrawal-python-contract-02-audit-a01` (submitted job5230058).
One cs-433/l40s/academic GPU allocation,8CPUs,1hour; pinned environment and online
W&B through existing `runs/kuma/train.sbatch`. Estimated0.05–0.3 allocated GPUhours;
no model forwards, updates, new catalog builds or selection; model data_flops0.
Existing protected/native hashes must match reference; exact hash-pinned original
processed train pools, tokenizer and raw MBPP allowed caches imported. No new
smoke policy is needed for a read-only CPU inspection; the submitted training
pipelines keep their independent fresh smoke gates and unchanged clones.

Inspect original37784 Magicoder and446 MBPP training conversations only. Original
heldouts are not candidates. Match MBPP canonical whole-conversation hashes to
raw train/prompt/validation sources and reject any task ID11–510. Refuse missing
cache manifests rather than downloading. Execute each unchanged MBPP reference
against its complete original test_list and original test_setup_code using the
native bounded executor. Save results/errors; infrastructure, missing dependency
and ambiguous name errors are unknown, never automatic bad-target labels. Passing
finite source tests is not proof of correctness across every input. Magicoder has
no uniform trusted test harness: inventory embedded asserts and mark untested
semantic correctness unknown; do not invent tests or repair targets.

For both pools report requested explicit signatures versus implementations,
argument use, local returns/yields and direct mutation/rebinding observations.
Exclude nested function bodies from outer function return/use evidence. Desired
mutation behavior remains unknown when the source contract is ambiguous. Report
indexing, ordering, counting, filtering, aggregation, type conversion, imports,
possible unresolved names (conservative static proxy), parse/fence completeness,
exact native1025-token fit and supervised truncation. Unknown is not rejection.
Retain raw row-hash keyed evidence, source-test errors and aggregate counts.

No allowlist or85% threshold is produced. Review the audit and inspect source
examples before defining one candidate. Require usable complete/general-function
pool, frozen holdout exclusion, unchanged original parent+optimizer/LR0.8/768,
other source bytes/occupied shares, matched length/context-fit distributions where
possible and exact packing capacity/coverage proof. If evidence cannot support a
useful pool, report that instead of weakening gates to force training.

Local verification:4 new scope/signature/mutation/operation tests and3 existing
December7 tests pass; syntax, recipe expansion and whitespace checks pass.
Execution and source-test results remain pending; remote hold is confirmed.

Submission: replacement5230058 from immutable commitbca9c15. Initial scheduler
dependency on completed/retired smoke5229945 was rejected before a job existed.
After verifying smoke executed status and archive receipt/index, submitted
without that obsolete scheduler dependency. Pinned Kuma environment passed all4
new tests. No source-test findings or policy selection decision yet.
