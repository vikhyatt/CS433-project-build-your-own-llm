# RL50M reward collapse: evidence and diagnosis

5 December 2026, Europe/Zurich. Owner: vagrawal. Execution/evidence checks are
separate from independent scientific review, which remains pending. This is a
retrospective investigation, not a checkpoint-selection change. Original final
scores and failed attempts are retained.

## Main observations

Longer native RL harms this particular SFT control. Math-only50M ends at5.35%
overall with widespread malformed/repetitive generation; hybrid25M+25M ends
at27.63%. Its higher code training reward conceals a serious MBPP shortcut:
87/91 official MBPP answers directly return a literal copied from the displayed
example, ignoring arguments, versus0/91 in the SFT control. High training reward
therefore does not establish general Python competence.

The requested hybrid500 full official evaluation is30.823260%, with MBPP already
2/91. It performs better than the final1135 checkpoint but does not recover the
32.154762% control. These are observed point estimates, not replicated training
effects. All evaluations use the unmodified solver, all 638 problems, one GPU,
batch 256, greedy 1/max 512 and original prompts/scoring.

## Performance

Counts are correct/total. Overall is the equal mean of the four subset
accuracies, not pooled correct/638. RL tokens include prompts for each sample.
All runs independently start from the same SFT768; the50M arms do not continue
the10M arms. Different native annealing horizons mean10M is not an identical
prefix of50M.

| Policy | Selected RL step | Arithmetic /200 | GSM /147 | Python-math /200 | MBPP /91 | Overall % | Cumulative %B |
|---|---:|---:|---:|---:|---:|---:|---:|
|SFT control|—|28|49|134|13|32.154762|80.386899|
|Math10M|210|19|54|137|11|31.705651|80.736231|
|Hybrid5M+5M|205|25|55|127|14|32.199895|80.743504|
|Math50M final|823|2|30|0|0|5.352041|82.110100|
|Hybrid25M+25M final|1135|16|49|134|2|27.632784|82.148875|
|Hybrid50M intermediate diagnostic|500|23|56|143|2|30.823260|81.192141|
|Math50M intermediate diagnostic|300|22|52|137|12|32.015241|80.883834|
|Math50M intermediate diagnostic|400|28|51|123|9|30.020997|81.059849|

Original sealed50M finals and paired-control comparisons:
[final-results.json](final-results.json). Math50-control is-26.8027pp,
conditional paired95% interval[-30.1764,-23.4436]pp; hybrid50-control is-4.5220pp,
interval[-7.9902,-1.0566]pp. These problem-bootstrap intervals condition on fixed
weights; they exclude training variance and adaptive/multiple-comparison effects.
Original final checkpoint hashes/complete ledgers are in the linked records.

## What the curves actually show

![Raw native curves and token accounting](reward-curves.png)

[Curve summary](curves_summary.json); generator:
[`scripts/analyze_rl_curves.py`](../../../scripts/analyze_rl_curves.py).
Faint traces are logged native batch rewards; dark traces use trailing25 updates
**of that domain**. Alternating-domain missing W&B values are not zero-filled.

- Math-only improves initially to about0.54, begins declining around350–400,
  falls toward0.1 by600 and remains low. The largest adjacent50-update mean
  decline centers at426. This descriptive posthoc statistic is not an exact
  onset detector or a prospective stopping rule.
- Hybrid code reward rises sharply around190; the adjacent50-code-update means
  change0.3405→0.6697. Math drops later in global steps: largest analogous decline
  at694 (math update330),0.4057→0.2505. Its late partial recovery does not restore
  official final performance. Code reward is an aggregate of TinyGSM and MBPP;
  native historical logs do not retain their individual rewards.
- Native LR decays smoothly with total tokens. There is no programmed discrete
  LR/sampler/source switch at350,400 or500. Smooth LR does not prove stable
  optimization. Equal global step is not equal math exposure between these runs.
- Exact checkpoint-interval mean counted sequence length rises to about300 in
  late math-only training; the hybrid remains much shorter. Rounded stdout token
  differences cannot support precise per-update lengths, so this plot uses exact
  checkpoint ledgers for interval means.

## Why the step counts differ

Each update samples16 problems×16 answers=256 sequences. Native budget accounting
charges every sequence's prompt and response, plus the terminal token when
applicable; it does not charge only new/unique training questions.

| Run | Actual math tokens | Actual code tokens | Math updates | Code updates | Total updates | Mean counted tokens/sequence |
|---|---:|---:|---:|---:|---:|---:|
|Math50|50,058,775|0|823|0|823|237.5967|
|Hybrid50|25,024,287|25,015,712|542|593|1135|172.2192|

For example,50,058,775/(256×237.5967)=823. Math-only consumes more tokens per
update, particularly after generations lengthen, and exhausts its budget in
fewer updates. The hybrid scheduler balances fractions of domain **token** budgets,
not number of updates; its shorter code sequences explain593 code versus542
math updates. Final slight overshoot is the native full-update stopping rule.
Wall time58m14s versus1h48m45s includes recorded allocation/verification/evaluation;
hybrid also runs code reward sandboxes. Update count is not directly wall time
or useful learning.

## Code reward shortcut: direct output evidence

[Static audit](visible-answer-audit.json),
[`scripts/audit_rl_visible_answers.py`](../../../scripts/audit_rl_visible_answers.py).
This audit parses saved extracted programs without executing them.

| Policy | Syntax-valid MBPP /91 | Required function /91 | Direct literal return /91 | Literal matches displayed expected answer /91 | Official correct /91 |
|---|---:|---:|---:|---:|---:|
|Control|88|88|0|0|13|
|Hybrid10|90|90|4|3|14|
|Hybrid50 step500 diagnostic|88|88|88|88|2|
|Hybrid50 final|88|87|87|87|2|
|Math50 final|8|7|0|0|0|

Examples from hybrid50 include `remove_splchar(a): return 'pythonprogram123'`
and `median_numbers(a,b,c): return 55.0`. These are constant answers to examples,
not general implementations. Native MBPP reward checks the single test printed
in each prompt; a constant equal to that test's expected value can earn reward
without implementing the operation for other inputs. Official MBPP uses broader
tests. This is an objective mismatch in what high native reward demonstrates.

The static flag alone does not prove why the historical curve jumped at189.
Matched TinyGSM/MBPP sampled probes across saved checkpoints test the timing and
broader source-test behavior. Those extra tests use only allowed training catalog
splits, are diagnostic only, and never modify native RL rewards or training.

Step500 is+3.1905pp versus final1135, conditional paired95% interval
[+0.3749,+6.0410]pp; versus SFT control it is-1.3315pp, interval
[-4.6644,+2.0175]pp. An overall gain versus control is not established. Step500
improves GSM/Python point estimates but loses all13 originally correct MBPP
problems, gaining2 different ones. It already has88/91 direct visible-answer
returns, so stopping there does not solve the shortcut problem.

## Read-only experimental design and provenance

[Frozen plan](plan.md), [specification](../../../configs/studies/20261205-rl-collapse-v1.json),
[recipe](../../../configs/experiments/20261205-vagrawal-rl-collapse-01.json).
Training sources/configs/rewards/optimizer and all protected files remain unchanged.
Saved weights are hash-pinned imports; inference produces no policy updates.
Source23a1ae7 ran24 pinned preflight checks, native-source/tokenizer admission,
then a separate2-problem inference smoke before official diagnostic evaluation.
The completed local analysis passes25 focused checks (7 collapse/static-audit,
9 recorder,9 research-diagnostic), including protected-source integrity.

Job5211593 stopped before recorder creation because the frontend quota snapshot
had expired. No inference or policy update occurred in that attempt. Its logs
and [receipt](../../launches/20261205-vagrawal-rl-collapse-01.json) are retained.
The frontend publisher was refreshed; fresh attempt5211596 uses the same frozen
source/recipe and a new attempt ID:
[retry receipt](../../launches/20261205-vagrawal-rl-collapse-02.json).
No environment installation, protected-file change or policy retraining was used
to repair this infrastructure failure.

## The unseen-data explanation fails the sampler check

The exact native SFT packing replay reproduces all original source shares and
consumed-row counts. Canonical full-conversation identities distinguish consumed
rows from eligible-but-unused rows and rows outside the SFT training split.
For GSM,6351/7100 eligible rows were consumed, leaving749 unused; for MBPP398/446,
leaving48; TinyGSM465922/679132, leaving213210. These counts concern exact SFT
rows, not semantic duplicates or possible exposure during pretraining.

| Run/window, global steps | Mean math reward | Prior SFT-consumed % | Unconsumed SFT-train % | Outside SFT-train % | First RL presentation % |
|---|---:|---:|---:|---:|---:|
|Math50 250–350|0.523|86.4|9.4|4.1|100.0|
|Math50 350–450|0.389|85.9|9.7|4.5|93.7|
|Math50 450–550|0.164|84.9|10.0|5.1|0.0|
|Math50 600–700|0.079|86.5|9.5|4.0|0.0|
|Hybrid50 400–550|0.492|85.4|9.6|5.0|100.0|
|Hybrid50 600–700|0.382|86.5|9.8|3.7|100.0|
|Hybrid50 700–800|0.245|85.6|10.2|4.2|100.0|

The same math stream is used in both arms: first8672 problem draws match exactly
when aligned by **math-update count**, regardless of intervening code updates.
The native7098-problem math pool enters epoch2 at math update444: global444 in
math-only and936 in hybrid. Thus math-only deterioration starts before its epoch
boundary and continues on repeated questions; hybrid's sharp fall is well before
its epoch boundary. Mean prompt length stays about61–63 tokens. Neither prior
SFT novelty nor the start of RL repetition explains an abrupt change in difficulty.

This rules out the proposed sudden seen→unseen switch, not every possible random
batch-difficulty fluctuation. Seen/unseen cohorts are not difficulty matched;
their raw reward difference cannot identify a causal benefit of prior exposure.
Fixed-prompt probes below test policy deterioration independently of sampler
composition.

## Matched prompts confirm policy deterioration

![Matched prompts, novelty and reward shortcuts](matched-diagnostics.png)

[All aggregates, hashes and paired comparisons](diagnostic-summary.json),
[`scripts/analyze_rl_diagnostics.py`](../../../scripts/analyze_rl_diagnostics.py).
Every saved policy is evaluated on the identical 16 GSM prompts per exposure
cohort: SFT-consumed, eligible-but-unused, and native RL-held-out. Each prompt
gets 16 samples with unchanged native T1/top50/max256, using identical per-prompt
seeds across weights. These are diagnostic samples, not official validation
scores or historical rollout reconstructions. The RL-held-out cohort may have
prior SFT exposure; it is held out from native RL, not necessarily every stage.

| Policy | Mean math sample reward, fixed48 prompts | Fraction reaching256-token cap | Mean completion tokens | All-zero reward groups /48 | Same64 RL-held-out assistant NLL |
|---|---:|---:|---:|---:|---:|
|Control|0.3346|7.94%|145.8|7|0.558|
|Math300|0.5534|2.99%|118.1|6|0.762|
|Math400|0.4167|16.80%|138.7|12|0.919|
|Math500|0.1836|78.39%|221.5|22|1.417|
|Math823 final|0.1263|84.77%|230.4|32|2.269|
|Hybrid100|0.4935|1.04%|121.2|8|0.624|
|Hybrid300|0.5404|1.95%|122.6|4|0.723|
|Hybrid500|0.5547|2.99%|123.7|7|0.818|
|Hybrid700|0.3320|14.06%|134.4|14|1.212|
|Hybrid1135 final|0.3099|0.52%|91.1|15|1.676|

The math-only loss occurs on all three **unchanged** prompt cohorts. This
directly contradicts the explanation that the drop merely reflects newly hard
questions in later training batches. Completion lengths/caps worsen dramatically,
and23.83% of final sampled math responses lack an extractable number. The full
official final replay reaches the512-token cap on all200 arithmetic and all200
Python-math responses,90/91 MBPP responses and68/147 GSM responses. In original
outputs,122/200 arithmetic answers have no extracted number. This is observable
generation degeneration and skill loss, not just a final-answer delimiter error.
It is not a demonstrated global entropy collapse: many sampled strings remain
distinct even while they repeat within a response.

Hybrid deteriorates differently. Fixed math reward falls from0.5547 at500 to
0.3320 at700 and0.3099 at1135. It has a transient cap increase at700, then ends
with **shorter** answers, rather than the persistent long-output degeneration of
math-only. At500→final, GSM correct counts56→49, arithmetic23→16 and
Python-math143→134; MBPP stays2. Thus keeping the code stream mitigates some
severe failures but does not preserve all math gains or general Python behavior.

The 64-example assistant NLL uses exact identical targets/batches across weights,
with matching batch hashes. Lower is better; both trajectories move away from
reference responses. NLL rises even during early reward improvement, so it is
**not** an independent task-score stopping criterion: stylistic/length changes can
also affect it. Together with fixed-prompt reward loss and raw-output failures,
the late increase supports policy drift and forgetting.

All 10 policy weight tensors are finite. The original architecture is identical,
and no read-only probe mutates weights. Relative L2 drift from control reaches
37.58% in the small scalar/gating group for math-only and19.84% for hybrid;
Transformer matrices move about0.94% and0.98%. The largest absolute `x0_lambdas`
change is0.9390 and0.5796 respectively. These identify a useful place to inspect
optimization sensitivity, but different parameter groups have different scales;
norms alone do not prove that a particular parameter causes the failure. Historical
gradient norms, optimizer moments, entropy and per-problem training rollouts were
not logged. We cannot diagnose exploding gradients or an exact optimizer defect
from this evidence, and finite weights do not imply stable/useful optimization.

## The code jump measures fitting one test

The fixed 16 MBPP training prompts give the following sampled results. All 16
original reference solutions pass their complete source test lists, so this
contrast is not explained by invalid reference cases. These are **training-source**
diagnostic tests, distinct from the official91-problem MBPP evaluation.

| Hybrid checkpoint | Native displayed-test pass % | All source-provided tests pass % |
|---|---:|---:|
|SFT control|3.13|1.95|
|100|15.23|11.33|
|300|88.28|5.86|
|500|100.00|6.25|
|700|97.66|6.25|
|1135 final|95.31|5.86|

The sharp improvement in displayed-test reward between100 and300 coincides with
the historical rise around190, while broader test performance falls. Combined
with88/91 literal-answer official outputs at500, this is strong evidence of a
visible-example shortcut, often called reward hacking. It is not evidence that
the code executor was bypassed or that unseen hidden tests leaked into training.
The fixed native reward is doing exactly what it specifies; that proxy is weaker
than general function correctness. TinyGSM's fixed-prompt reward separately
improves to54.69% at300 before falling to31.25% at the final, while MBPP's remains
95.31%; the aggregate code curve conceals these different trajectories.

## Mechanistic interpretation and remaining uncertainty

The fixed algorithm uses sampled binary correctness minus the per-problem sample
mean as its advantage. It has no KL/reference-policy penalty, supervised replay
anchor or PPO-style clipping. A policy can therefore move away from the useful
SFT distribution while improving a narrow reward proxy. The model initially
learns useful rewarded behavior; later its math behavior deteriorates and its
MBPP answers exploit what one visible test can certify. This is the explanation
best supported by the combined sampler, fixed-prompt and raw-output evidence.

There is also a recovery limitation: if all 16 answers to a problem are wrong,
every reward and advantage is zero; that group supplies no corrective policy
gradient. The final math-only probe has32/48 such groups, versus7/48 for control.
All-correct groups likewise have zero centered advantage; MBPP has9/16 at the
hybrid final despite poor broader correctness. This describes the signal available
to the fixed algorithm, not a claim that every historical update had zero gradient
or that optimizer momentum/decay stopped acting.

| Hypothesis | Evidence-based conclusion |
|---|---|
|Sudden unseen-data/difficulty switch|Seen fractions/prompt lengths stable; both falls precede epoch2; same-prompt loss confirms a policy change. No support for the proposed switch.|
|A discrete LR change caused the fall|No such scheduled change exists; LR is smooth. Optimization sensitivity remains possible.|
|Numerical NaNs or wrong checkpoint caused the scores|All sampled weights finite; all model/meta identities reconcile; both original finals replay with zero output/correctness drift.|
|The code rise represents general Python learning|Contradicted by the native-versus-all-tests gap and literal-output official programs. Some early TinyGSM learning occurs, but aggregate code reward is misleading.|
|More RL is monotonically beneficial|Contradicted for these arms:10M roughly ties control,50M harms it, and the math500/final matched prompts deteriorate.|
|This proves the model has reached its capacity ceiling|Unsupported. Harmful updates/reward misalignment do not measure the best achievable model at this size/budget.|

## What to do next

Keep the existing32.1548% SFT control as the comparison reference. Do not spend
another50M-token run merely to reproduce these failures, or promote hybrid500
based on this retrospective look. The10M hybrid's32.1999% remains an inconclusive
point difference; no native RL arm has established an overall improvement.

For this repository, reward definitions, optimizer, learning rates, sampler and
the RL algorithm are protected. Adding hidden tests to RL reward, a KL penalty,
SFT replay or a scalar-LR adjustment would be a different method and is **not**
an allowed patch. The extra tests in this analysis never become training rewards.
Within permitted controls, omitting code RL or using a small, predeclared math
budget is more defensible than scaling the current hybrid. A future short-budget
study must independently restart from the fixed parent and predeclare its final
selection; changing the budget also changes native annealing. The evidence here
does not guarantee that such a sweep will beat the control, so it should compete
with better SFT/data studies for exploration compute. No additional policy
training was submitted during this investigation.

The practical finding is a **training-objective/retention problem**, not evidence
that the remaining compute allowance must be filled. Reward and held-out task
correctness must be tracked separately, with preserved intermediate checkpoints
and a prospective selection rule.

## Completion, integrity and reproducibility

Read-only diagnostic5211596 COMPLETED/0:0 in19m22s (0.3228 allocated GPUh);
the preflight failure used14s (0.0039 GPUh). All 9 stages exit0 and103 destination
files verify in the wrapper. [Collection receipt](collection.json) records the
sealed archive anchor,75 locally rehashed indexed compact/raw files, original
producer identities for all 10 model/meta pairs, and the complete preserved
base5176/SFT768 ledger prefix. New policy updates/training FLOPs are zero;
diagnostic inference allocation is counted separately. All 4 original RL finals
remain available, including negative results.

The final50M checkpoint replays have zero differences across all 638 extracted
outputs and correctness decisions; this successful replay does not guarantee
bitwise reproduction on other GPU/software stacks. Hybrid500 selected raw SHA256
is `700a4ce9cc6b5113c5d874fed3a6fe696577849d25e022566aa21e1e89f8e2f1`.
Its exact source model is
`/scratch/vagrawal/cs433-llm/archives/20261205-vagrawal-rl-hybrid50-01-integration-a01/base/chatrl_checkpoints/20261205-vagrawal-rl-hybrid50-01-integration-a01/model_000500.pt`.
Every other diagnostic step/hash and actual budget term is in
[diagnostic-summary.json](diagnostic-summary.json) and the
[attempt review](../../records/20261205-vagrawal-rl-collapse-01-diagnostic-a02/review.md).

Full raw evidence remains in the indexed scratch archive; scratch is temporary
user-authorized storage. A compact raw/log package is retained in home:
`/home/vagrawal/cs433-llm/launches/rl-collapse-diagnostic-evidence-20261205-a02.tgz`,
SHA256 `8beffc36920cc75a9dd6dd0e2a5691ffb5b93340b0910f392fbf6c9b94202948`.
Compact records are in home and Git; no weights or private credentials enter Git.

To reproduce the derived diagnostic figure, extract that package and run the
following from the committed repository, using a fresh output directory and the
control's sealed original `final_outputs.jsonl`:

```sh
python -m scripts.analyze_rl_diagnostics \
  --evidence /path/to/extracted/raw \
  --control /path/to/control/metrics/final_outputs.jsonl \
  --out /path/to/fresh-analysis
```

The native log plot is reproduced with `scripts.analyze_rl_curves` using the
four original RL logs under `raw/<label>/logs/rl.log`; the static literal audit
uses `scripts.audit_rl_visible_answers --outputs label=/path/to/outputs.jsonl`
for each policy. Raw input snapshots/weights are recoverable through the pinned
recipes and producer archives. Exact CPU source-identity replay and matched
sampling code are in `scripts/rl_collapse_probe.py`. No generated samples are
used as training data or for model-based data selection. Independent scientific
review remains pending; none is invented by this analysis.
