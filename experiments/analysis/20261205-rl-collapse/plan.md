# RL50M reward-collapse investigation,2026-12-05

Owner:vagrawal. User authorizes read-only analysis and original official hybrid
step500 evaluation. Retrospective analysis: final curves/scores already known,
intermediate/probe results not yet measured. Original selected finals remain
unchanged; no checkpoint promotion. Independent scientific review pending.

## Observations already verified

Both50M jobs completed/0:0. Math50 final823 scores5.3520% (2/30/0/0 correct in
arithmetic/GSM/Python-math/MBPP). Hybrid50 final1135 scores27.6328% (16/49/134/2).
Full logs, final outputs and compact records hash-check against sealed indexes;
all4 RL producer archive anchors checked. No additional training occurred.

[Raw/within-domain rolling25 plots](reward-curves.png) and
[compact curve summary](curves_summary.json). Native logs round counters to3
significant figures; exact checkpoint-ledger interval means are used for sequence
lengths. Global step is not math-update count or a fixed token amount.
The largest adjacent50-math-update declines center near global426(math-only)
and694(hybrid); this is a descriptive posthoc rule, not an exact onset detector.
Hybrid's largest analogous code rise centers near189.

Math-only823 vs hybrid1135 updates is explained arithmetically by average counted
sequence lengths237.60 vs172.22 tokens (prompts included),256 sequences/update,
for roughly50M tokens each. Math-only length grows with reward loss; final saved
outputs show repetitive malformed text and zero passing code programs. Hybrid
final MBPP includes constant-return answers matching displayed examples, a
candidate reward shortcut. These observations do not yet identify a causal
optimizer defect or a change in data difficulty.

## Frozen diagnostic contract

[Specification](../../../configs/studies/20261205-rl-collapse-v1.json),
[recipe](../../../configs/experiments/20261205-vagrawal-rl-collapse-01.json).
One recorded l40s/cs-433/academic job,oneGPU8CPU,3h maximum,estimated0.25–1GPUh.
Pinned environment reused without installing/switching dependencies. Admission
checks unchanged native source/tokenizer and a2-problem inference smoke. No
policy updates, optimizer construction, model-based training-data selection,
new training text or protected-file changes. Diagnostic samples never become SFT.

1. Prioritize full original official hybrid500:all638,oneGPU,batch256,greedy1/
   max512,raw capture and saved per-problem outputs. It is retrospective, not a
   replacement for the preselected hybrid1135 final. Also evaluate math300/400
   and faithfully replay both original50M finals to verify alignment.
2. Replay the exact unchanged SFT generator to768; verify consumed counts against
   original proof. Match canonical conversation identities, not row indices,
   separately for GSM,MBPP,TinyGSM. Keep eligible-but-unconsumed distinct from
   outside the SFT training split. Source-row consumption need not mean complete
   target coverage, and does not prove absence from pretraining/semantic copies.
3. Replay native seeded math ProblemStream for every logged math update in each
   run. Verify common problem prefixes across models at equal math-update count.
   Measure prior-SFT novelty, new-to-RL fraction, prompt lengths and reader epochs
   around the drops. No fabricated per-problem historical rewards: logs retain
   only batch means. No policy-dependent sampler selection exists in native RL.
4. Probe saved control,M300/400/500/final,H100/300/500/700/final on the SAME fixed
   GSM prompts:16 SFT-consumed,16 eligible-unconsumed,16 RL-heldout. Native16/T1/
   top50/max256 and unchanged rewards. Same prompts/seeds across weights; inspect
   reward,all-zero/mixed groups,caps,repetition,number extraction,tool use and
   finite weights. Compare exact same64 RL-heldout assistant-NLL batches too.
   Cohorts are small and not difficulty-matched, so seen-vs-unseen averages are
   not causal novelty effects. Within-prompt changes across weights test policy
   degradation independently of historical batch composition.
5. Probe hybrid checkpoints/control on16 fixed TinyGSM and16 fixed MBPP training
   prompts from the native prefix. Native reward unchanged. Supplement MBPP's
   single displayed-test reward with ALL source-provided tests from the allowed
   train/prompt/validation catalog splits, using canonical identity matching.
   These extra tests are diagnosis only, not altered RL rewards; no official
   validation tests enter training. Compare visible-test shortcuts and general
   test passing. There are no per-source historical reward logs to reconstruct.

`capture_eval` now accepts an omitted reference for a new intermediate measurement;
its alignment fields are null without a reference, never a false zero-drift claim.
Existing-reference replay semantics stay unchanged. Raw samples/identity maps stay
in the scratch archive; compact hashes/statistics/plots go to Git. Actual parent
training ledgers remain untouched; diagnostic inference GPUh counted separately.

## Interpretation limits

Abrupt behavior changes on matched prompts rule out a purely harder-batch account;
novelty/epoch alignment is tested, not assumed. A smooth LR curve rules out a
scheduled discrete LR switch, not optimization instability. No-KL/unclipped native
policy gradients provide no guarantee of SFT-skill retention, but their precise
causal role cannot be established from observational checkpoints. No forbidden
hyperparameter/reward change is proposed as an allowed intervention. Negative
results and all failed attempts remain recorded; no independent sign-off invented.
