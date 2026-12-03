# Coverage-first correction to SFT compute scaling

Owner: vagrawal. User-authorized 2026-12-03; track SFT, with cached scale90
parent integration comparison. No result or independent scientific review yet.

## Diagnosis and interpretation

The previous SFT studies expanded source pools relative to baseline85, but then
scaled horizon by repeating those capped pools. `source:epochs` in the native
mixture means actual repeated source rows, not a sampling probability. A global
shuffle hides those repeats inside its first mixture epoch. Extending finite
mixture headroom changed repetitions rather than increasing catalog coverage.
This was the wrong design for the user's intended coverage-first scaling.

Old prepared training rows: GSM7100, MBPP446, TinyGSM100000, MetaMath100000,
Magicoder20000, SmolTalk46000. Raw-input dispositions in the old manifests imply
uncapped eligible training pools of approximately679132 TinyGSM,233209 MetaMath,
37784 Magicoder and459707 chat rows. These are projections from prior raw counts,
not a substitute for fresh uncapped build/profile measurements. GSM/MBPP were
already uncapped after required decontamination and held-out splits.

Affected: balanced384/768; Python-focused384/768; code-heavy-parent+balanced768;
complete-chat/code768; joint scale90 SFT1109. Their records and scores remain
valid observations of their recorded exposure recipes, but do not answer the
coverage-first hypothesis. The diagnostic generalization gaps concern those
fixed pools; they do not establish a ceiling for unique-data scaling. Frozen
baseline85 remains the official baseline procedure, not a correction target.
No inference that more unique SFT examples will necessarily improve scores.

## User clarification and first correction

The user prioritizes unique coverage, permits a little repetition of small
sources, and accepts changed source proportions to expose more larger-source
rows. Use the original standard-pipeline catalog adapters with **no positive
max_docs cap**. Full means the catalog's permitted subset (e.g. TinyGSM's first
shard, MetaMath's GSM-derived subset, Python Magicoder), not every HF split.
Never include pipeline holdouts, validation/test problems or synthetic text.

Use the unchanged native mixture and shuffle:

```
gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1
```

All four larger pools appear once; GSM/MBPP at most twice. Source proportions
now follow full-pool sizes and retained token lengths. Chat/TinyGSM will receive
more exposure than under old20% chat proportions. Native shuffle can interleave
the two permitted small-source copies; this is bounded small-source repetition,
not a claim of global zero repetition. Distinct pipeline rows are not proof of
semantic uniqueness across sources. No whole-conversation completeness filter
is applied to these three main correction runs.

The larger compute horizons consume longer prefixes of one common native
shuffled mixture, rather than creating repeated short-source pools. Report
actual source shares, supervised tokens, unique packed rows, coverage fractions,
repeated presentations and first-repeat step. Reader prefetch is excluded. No
larger-source row may repeat, even if the finite unique pool is too short for a
requested horizon: the admission fails before policy updates rather than
silently shortening training or adding repetitions. Completing an entire catalog
within the budget is not guaranteed or required; unseen rows take priority.

## First three redo experiments

| Kind | Immutable base parent | SFT updates | SFT budget | Total budget | Exact old comparison |
|---|---|---:|---:|---:|---|
| balanced384 | webmathcode step5176 | 384 | 5.193% | 75.194% | sftscale384-a02 |
| balanced768 | same step5176 | 768 | 10.387% | 80.387% | sftscale768-a02 |
| scale90 | saved scale90 base step5545 | 1109 | 14.998% | 89.989% | scale90 integration-a03 |

Full IDs and commands are in `scripts.sft_coverage_study.DESIGNS`. Reuse exact
base weights, metadata and optimizer shards from the recorded ancestors; no new
pretraining, no prior SFT policy weights. Preserve native model/trainer/packer,
explicit LR flags, batch512/micro32/context1024, oneGPU bf16/SDPA and original
full638/batch256 official evaluation. Final checkpoint only; retain intermediates.
Horizon384 versus768 also changes native normalized LR progress as before.
Versus old results, quantity/proportions/repetition change jointly: this is not
an isolated source-quality or optimizer experiment.

Follow-up parent, Python-mixture and completeness comparisons are **not silently
relabelled or launched as corrected runs**. Establish this new coverage-first
scaling reference before designing the rest of the sweep. Full eligible
complete-chat/code pools are prepared separately for later controlled ablations.

## Gates, evidence and execution

- `configs/data/20261203-sft-full-catalog-v1.json`: six uncapped sources plus two
  optional full-fit aliases, unchanged standard pipeline. Raw caches imported by
  sealed hash; new source aliases avoid modifying old data. Selection C_data0.
- Fresh official smoke and actual d12 FLOP checks at this committed source;
  separate smoke base, no smoke assets become parents of candidate policies.
- Full-catalog audit rejects positive caps and incomplete raw-row dispositions;
  profiles token/supervision/clipping and source train/val hashes.
- CPU replay of the original native packing function checks384/768 source
  accounting and actually packed row identity limits. Scale1109 has an additional
  admission before its budget/training stages. A smoke score is not a quality result.
- All jobs cs-433/l40s/academic,1GPU/8CPU, pinned existing GPU environment,
  independent clean checkouts/attempts, mandatory online W&B via kuma_run.
- Generated hash-pinned recipes are committed before recorder plan/run. Original
  model, protected source/evaluation, checkpoint loader and lock hashes match
  the measured control; no protected file is edited.
- Preserve failed attempts. Verify destination archives, export compact evidence,
  audit final steps/hashes/lineage/fingerprints/actual compute and full638 outputs,
  then update owners/index awaiting independent scientific review.

Estimated allocated exploration: smoke0.3–1GPUh, full data/profile/packing prep
1–4GPUh (CPU-heavy), corrected384/7680.5–1.3GPUh each and long1109 up to3GPUh
including its CPU admission. These are planning ranges, not measured usage.
Each candidate's ledger includes only its exact inherited pretraining plus its
new SFT. Failed exploration and preparation are retained separately; inference
and rule-based selection are not training-budget charges. Scratch retention is
user-authorized for the project window and is not a durable backup.

## Submitted launch snapshot

[Slurm receipt](../launches/20261203-vagrawal-coverage-01.json),2026-12-03
12:08CET: source619043d, smoke5185042 PENDING Priority; prep5185043
afterok smoke; SFT384/768/1109 jobs5185044/5185045/5185046 afterok prep.
All are dependency-gated; no smoke, full-catalog admission or corrected quality
result is claimed yet. Local20 SFT/admission tests and9 recorder tests passed;
the same20 SFT tests passed in the pinned cluster environment before submission.
Trainer, architecture, protected pipeline/evaluation, checkpoint loader and lock
hashes match the measured SFT768 control. Storage write/fsync passed.

## Completed results,2026-12-03

All five jobs COMPLETED/exit0:0. Smoke5185042 took6m24s; preparation5185043
took30m36s. Every recorder stage and wrapper passed, including full evaluation
and final execution audit. An empty squeue reflects successful completion.
No new failure, cancellation or relaunch occurred in this batch/status check.

| Job / candidate | Elapsed | Arithmetic /200 | GSM /147 | Python /200 | MBPP /91 | Overall | Total budget |
|---|---:|---:|---:|---:|---:|---:|---:|
| 5185044 / coverage384 | 36m46s | 21 | 34 | 116 | 9 | 25.3798% | 75.1937% |
| 5185045 / coverage768 | 1h03m00s | 28 | 49 | 134 | 13 | 32.1548% | 80.3869% |
| 5185046 / coverage1109 | 1h41m26s | 32 | 48 | 135 | 9 | 31.5108% | 89.9890% |

[Completion evidence](../analysis/20261203-coverage-completion.json) and
[full384](../records/20261203-vagrawal-coverage384-01-sft-a01/review.md),
[full768](../records/20261203-vagrawal-coverage768-01-sft-a01/review.md),
[full1109](../records/20261203-vagrawal-coverage90-01-sft-a01/review.md) reviews
record selected weights, parent lineage and stage budgets. All638 evaluations
are complete.181 indexed compact hashes were checked locally; destination
archive-index anchors were checked on Kuma after the wrapper's full archive
verification. Trainer/protected/model/loader/lock hashes match the original
control. Independent scientific review and a fresh paired-problem statistical
comparison remain pending; these are observed official aggregate scores.

Native replay shows zero repeated presentations for TinyGSM, MetaMath, Magicoder
and SmolTalk. Coverage is about34% at384,69% at768 and99% at1109 in those
full eligible pools. GSM/MBPP remain within the declared two-copy limit. This
is replay evidence tied to exact input/loader identities, not direct GPU row
telemetry or proof of semantic uniqueness across sources. The original capped
768 score25.9511% and new32.1548% are distinct observed outcomes; quantity,
proportions and repetition changed jointly, so source-level causal attribution
and robustness across actual training replicates are not established.

## Pretraining repetition audit and next-step proposals

Analysis2026-12-03; no new training or inference jobs submitted. Eight completed
candidate pretraining roots audited using selected checkpoint metadata checked
against sealed artifact hashes. See the
[machine-readable audit/design targets](../analysis/20261203-pretraining-repetition-and-sft-plan.json).
Smoke policies and cancelled/failed incomplete attempts are not candidate results.
Reusing the same corpus across independent from-scratch experiments is expected;
this audit concerns repetition within each policy's lineage.

| Pretraining root | Final step | Web reader pass | Math reader pass | Code reader pass |
|---|---:|---:|---:|---:|
| Baseline04 | 2520 | 1 | absent | absent |
| FineWeb8 | 5040 | 1 | absent | absent |
| Web+Math | 5040 | 1 | 1 | absent |
| Web+Math+Code | 5176 | 1 | 1 | 1 |
| Higher FineMath / scale85 | 6200 | 1 | 1 | 1 |
| Basic FineWeb filter | 5176 | 1 | 1 | 1 |
| Code-heavy30/20/20 | 5176 | 1 | 1 | **2** |
| 75%-pretraining parent | 5545 | 1 | 1 | 1 |

Pass1 excludes source-iterator wrap; it does not prove semantic uniqueness,
absence of cross-source duplicates, or coverage of every token in a document.
The native best-fit pretraining loader discards document tails when cropping.
Code-heavy is the genuine exception: the dedicated length-packing capacity audit
read all470278 training files in the ten-file allowed CodeParrot export before
cycling. It entered pass2 around409139 emitted1024-position rows (~419M
positions), well before the775347200 consumed code positions. Buffering/prefetch
prevent identifying an exact repeated training-token fraction from these logs.
Do not infer that all775M positions are novel just because the raw corpus has
~2.38B tokenized tokens in its first traversal. No blanket pretraining redo is
justified by this audit; under the new policy, additional code compute must
respect first-pass capacity or explicitly change the data/packing design.

### What the new SFT results establish and do not establish

Coverage-first768 improves the observed official score25.9511 ->32.1548%, but
unique coverage, source proportions and supervision density change together.
At the same402653184 model positions, supervised targets increase265219720
->293309990 (+10.59%). This is a successful recipe comparison, not isolated
causal proof about novelty alone. Pipeline holdout JSONL hashes match for all
six old/new sources.

The current768/1109 scores32.1548/31.5108 differ by only-0.644pp, with no fresh
paired interval or training replication. They also change parent5176 ->5545
and normalized native LR horizon. The slightly lower aggregate mostly reflects
MBPP13 ->9, while arithmetic28 ->32, GSM49 ->48, Python134 ->135. This is not
uniform stagnation across tasks. Unlike old capped repetition, the new held-out
SFT bpb continues improving:768 model0.3461 at200 ->0.2889 final;1109 model
0.3454 at200 ->0.2776 final. Those values come from hash-checked checkpoint
metadata. The old late-SFT overfitting diagnosis cannot simply be carried over.

The1109 run covers about99% of every larger eligible pool. More SFT compute
cannot keep buying novel catalog rows indefinitely. At768, approximate one-pass
occupied-position share limits are TinyGSM41.8%, MetaMath13.4%, Magicoder6.54%,
with at most two small-source copies GSM0.64% and MBPP0.036%. These retained-token
bounds include approximation from BOS/packing and are necessary, not sufficient,
admission conditions. The full-fit Magicoder pool has only21.913M retained tokens,
so its analogous bound is5.56%. Combining a5.81% code mixture with that filter
would require adjustment; do not stack them blindly. Full-fit SmolTalk has only
129.657M retained tokens, insufficient to preserve the current57.18% chat share
at768 under one-pass coverage. Whole-conversation filtering must be capacity-
audited just like source weights.

### Two controlled mixture proposals at768 updates

These are percent of occupied SFT positions, not total-budget percentages,
assistant-only token shares, dataset-row fractions or native CLI epoch weights.
Keep exact parent5176 model/optimizer bytes, full catalog builds, model,
optimizer/LRs/context/batches/official evaluation fixed. Candidate targets sum to
one and fit approximate unique-pool bounds; exact native packing is not admitted
and no executable training recipe or job is claimed.

| Source | Observed current | More TinyGSM | More MetaMath/Magicoder |
|---|---:|---:|---:|
| SmolTalk | 57.18% | 50.18% | 53.08% |
| TinyGSM | 28.66% | 35.66% | 28.66% |
| MetaMath | 9.19% | 9.19% | 11.99% |
| Magicoder | 4.51% | 4.51% | 5.81% |
| GSM8K+MBPP | 0.46% | 0.46% | 0.46% |

The second proposal is the first data bet: modest extra written reasoning and
function-synthesis supervision, preserving most of the successful chat source.
The first is a clean directional alternative for more Python-word-problem
coverage. SmolTalk itself contains heterogeneous instruction data, not exclusively
unrelated conversation; do not assume reducing it is automatically beneficial.
The prepared full pools remain uncapped. Resolve finite fractional source epochs
with no large-source repeats, keep GSM/MBPP per-row cap2, audit exact packing,
first-repeat/unique counts, actual shares and supervised targets. Never pass
these percentages directly as source:epochs values.

### Recommended order of work

1. Keep the32.1548% final768 checkpoint as the observed control, with scientific
   promotion still pending. Diagnose new MBPP failures and evaluate a small
   predeclared intermediate-checkpoint set before spending on full-grid training.
2. Test the two mixture proposals independently at768; all four official subset
   counts, final score and per-problem paired uncertainty must be reported.
3. Fill the missing70%-parent+1109-SFT cell (~84.999% totalB) if determining
   duration is a priority. The complementary75%-parent+768-SFT cell (~85.377%B)
   completes the parent-by-horizon factorial. Neither cell exists yet. Native LR
   normalization still changes with horizon as part of the fixed procedure.
4. Test complete-code selection only against the current full-pool768 control,
   preserving source occupied shares and all other pools, after capacity audit.
   Do not rewrite solutions or conflate context fit with correctness. Within-source
   function/type/operator diversity and curriculum ordering are later separate
   data factors; select using catalog training data, not validation examples.
5. Apply the exact new coverage768 procedure to the saved code-heavy parent as
   a cheap transfer test if Python remains the main target. The earlier cached-
   parent25.935% result used old capped balanced SFT, not this new procedure.
6. After choosing a mixture, an iso-total allocation study can compare70%P+5.19%S
   against64.81%P+10.39%S at~75.19%B. Proper fresh pretraining horizons are needed
   for a clean native-schedule comparison; an intermediate checkpoint from a
   longer warmdown schedule is a different treatment. Larger SFT allocations may
   exhaust the finite unique pool and require explicit later repetition.

No universal pretraining:SFT ratio follows from Chinchilla or these few runs.
Data relevance, diversity, usable targets, model capacity and downstream metric
must determine the empirical choice. LR, optimizer state and architecture changes
are separate SFT/pretraining/integration studies, not silent Data-track changes.

### Research context, not a source of promised gains

[Muennighoff et al., Scaling Data-Constrained Language Models](https://arxiv.org/abs/2305.16264)
finds that limited repetition need not hurt pretraining loss, with diminishing
returns as repetition increases. This is not a justification for heavy SFT replay
or a universal optimum for this project.
[SmolLM2](https://arxiv.org/html/2502.02737v1#S6) explicitly curates easier
instruction data for its135M/360M variants; this supports testing capacity/context
fit, not copying its datasets, model weights or compute ratios.
[Scaling Instruction-Finetuned Language Models](https://arxiv.org/abs/2210.11416)
studies task diversity and reasoning supervision in addition to training scale.
These are motivations for controlled selection/mixture tests, not direct evidence
that our proposed percentages or any particular filtering threshold are optimal.
