# Targeted pretraining scaling and basic FineWeb filtering

Owner: vagrawal, data track. User authorization: 2026-12-01. Two experiments only,
plus shared smoke and filter preparation. Status: submitted; smoke 5167940 pending priority, scale85 5167942 awaits smoke, filter-prep 5167941 awaits smoke and filter 5167943 awaits prep. No measured new quality.
Read original README/handout rules and original control review. No protected file,
training loop, optimizer implementation, evaluation setting or SFT source changes.

## Controls and interpretation

Exact primary control: `20261201-vagrawal-webmathcode-01-data-a02`, 5176 pretraining
updates, original four-source85-step SFT, final14.059785%, independent review pending.
The 638-problem answer audit showed incorrect arithmetic/quantity relationships,
wrong program semantics, and some degeneration. Math-heavy Web+Math scored better
on math, while the three-source model led code. Their overall difference is
inconclusive; there is no measured optimal mixture or guaranteed performance gain.
Pure-web scaling gave limited/inconclusive downstream benefit. Domain mixtures
and continued loss improvement motivate the following hypotheses.

| New design | Pretraining steps | Approximate source compute / B | Original SFT / B | Total / B |
|---|---:|---|---:|---:|
| scale85 | 6200 | web40.0003%, math33.8487%, code10.0001% | 1.14954% | 84.99860% |
| basicfilter | 5176 | filtered web40.0003%, math20.0001%, code10.0001% | 1.14954% | 71.14998% |

B=3e18. Each update costs405721225101312 FLOPs at actual d12, width768,
context1024, batch512. Scale85 pretraining2.5154715956281344e18 and original SFT
3.448630413361152e16 sum2.549957899761746e18; machine-readable plans are authoritative.
Filter matches the old three-source model's compute exactly. Its pretraining is
about70% B and its total about71.15%, explicitly including the fixed original SFT.
The user's latest request targets85% TOTAL for scale85, rather than the earlier
85% PRETRAINING /86.15% total suggestion. No tolerance headroom is planned extra.

## Scale85: add unique math exposure while preserving web/code exposure

Fresh random initialization, not an extension of a warmed-down checkpoint. Keep
FineWeb's and CodeParrot's absolute consumed positions equal to the original
three-source control, within one packed row: web1,550,694,400, code387,673,088.
Allocate remaining1,312,218,112 positions to FineMath. This adds the extra budget
entirely to math rather than more generic web or repeated code. The source mixture
contains these integer position targets as weights; all rows have equal cost.

All source pools remain byte-identical: original FineWeb4 shards, FineMath-4+32,
all10 catalog CodeParrot shards. New math exposure is less than the1,321,205,760
positions already completed in epoch1 by the math-heavy run. Web/code prefixes
were already completed in epoch1 by the control. Admission checks tokenizer,
source manifests, original packing/training source hashes and these sealed prior
capacity proofs. All three sources now have strict first-pass guards; no repeat
exception is needed at these absolute exposures.

This is a **targeted joint horizon/mixture change**, not uniform iso-mixture scaling.
It cannot separately attribute a gain to extra compute and math reallocation.
The inference is an optimization hypothesis supported by observed task weaknesses,
not a high-confidence promise of better validation or hidden-test performance.
The normalized LR schedule rule stays unchanged but stretches to6200 updates.

## Basicfilter: one declared selection policy, matched compute

Only replace the FineWeb TRAINING source with new alias `fineweb_basic_v1`.
Its raw input is exactly the original4-shard cached source. Keep original
`fineweb` unchanged for the tokenizer. FineMath/CodeParrot source bytes and original
SFT remain fixed. The mixture is4:2:1 as in the control, same5176 updates.

`filters/basic_web_v1.py:keep` retains a complete original document iff:

1. FineWeb `language_score` is finite, in[0,1], and >=0.9. Missing/invalid metadata
   raises instead of silently substituting a value.
2. Extra copies of stripped nonempty lines of at least20 characters account for
   <=30% of all stripped nonempty line characters. Short mathematical fragments
   do not count toward this repetition rule. Unicode/line stripping is only for
   comparison; source text is never rewritten.

No minimum-length rule, URL blacklist, keyword classifier, code parsing filter,
near-deduplication, external model or generated data. Rules target obvious web
noise conservatively; they do not establish mathematical correctness. FineMath
and CodeParrot are not filtered. Existing exact dedup/decontamination remain the
protected pipeline's responsibility. `data_flops=0`; real CPU/Slurm time is logged.

A shared recorded preparation builds only this new alias through the standard
pipeline. Manifest counts record all drops. Predeclared admission stops before
training if <0.1% of raw documents change (avoid paying for an essentially no-op
policy), or if the retained pool lacks first-pass packed capacity for the required
web positions plus524288 positions of prefetch/headroom. No thresholds are
adapted after seeing validation scores or quietly weakened to make the job run.

Capacity audit uses the original source-batch iterator and fixed tokenizer.
A length-only equivalent of the existing best-fit/crop decisions counts source
rows without running a model or materializing full training tensors. Unit tests
compare its decisions/refill consumption with the original algorithm on fixed
random length fixtures. Actual training uses the unmodified original loader;
source/step counters and epoch guards remain authoritative at runtime.

Filtering precedes source train/holdout splitting, so native filtered-web bpb is
not comparable to old native-web bpb. The unchanged official638 suite is primary.
Any future common-holdout loss comparison must first prove exclusion from both
training pools. The two filter rules form one policy; this trial cannot attribute
its outcome separately to language versus repetition rules.

## Shared invariants, launch and review

- Original four-shard tokenizer hasha0ad5a347ebb10977544a8249fa345f9814c0048dc2f6a708f8d7eed60c696db.
- Original SFT data `gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1`, one mixture pass,
  expected85 updates. Same explicit LRs, optimizer loading1, context1024,
  batch512/micro32/accum16, all flags unchanged except parent pretraining step.
  **Do not use any six-source SFT-study configuration.** Post-run audit requires85.
- Pretraining architecture, optimizer/LRs, warmup40, warmdown.65, final fraction.05,
  bf16/SDPA, batch/context and packing code remain as in control. Only pretraining
  data selection/mixture and user-authorized training horizon change.
- Final original-SFT step85 preselected. Full official evaluation: all638,
  math+code, batch256, one GPU, greedy1sample, fixed512 cap, saved problem outputs.
  Preserve every intermediate checkpoint; no retrospective best-step selection.
- Fresh full provided end-to-end smoke and both official FLOP checks at the exact
  executable commit. Unit tests, protected-source/lockfile hashes and plans checked
  first. No environment install/sync into the pinned shared environment.
- Independent committed source checkouts. Smoke gates both; filter preparation
  additionally gates only filter training, so its CPU work does not block scale85.
  Filter recipe hashes are generated/committed only after sealed verified prep;
  this metadata-only commit leaves executable source unchanged.
- l40s/cs-433/academic, one GPU and8 CPUs each, online W&B for every recorded
  attempt, scratch bulk and home/Git compact evidence. CPU-only preparation still
  requests one GPU under the account's minimum-GPU policy. No active SFT checkout,
  model, environment, dataset or experiment record is modified.

Estimated allocated model runtime: scale85 roughly6–7.5h, filter5–6.5h from the
three-source5h27 control, plus shared smoke and uncertain filter preparation time.
Reserve10h per training job and4h preparation for processing/capacity audit/archive.
Both complete fresh lineages, so new training exploration totals about4.68446e18
FLOPs (separate models, not one model's submission budget), plus smoke training.
Keep actual job/GPU-hours and all failed allocations after execution. Scratch had
~116TiB free at planning; retain all checkpoint/optimizer shards and archives.

The recorder seals/verifies archive destinations and exports home compact records,
including failures. After execution retrieve generated recipe commits and compact
records, fill reviews with actual source allocation/epochs, metadata, final model
SHA256, four subset counts/family/final scores and full budget. Report paired-task
uncertainty and training-repeat limits. No independent review is invented; results
remain awaiting review. Exploration imports do not replace a from-scratch final
submission runner and its full data/checkpoint lineage.
