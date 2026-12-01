# FineWeb deduplication: evidence, expected value and measurement plan

Owner: vagrawal (data), 2026-12-01. Existing evidence audited from the completed
baseline-04 and FineWeb-8 records. Independent scientific review pending.

**Recommendation:** profile remaining near-duplicate and repeated-passage burden
before spending a training run on extra deduplication. Repeating exact whole-page
deduplication offers little new work: the standard pipeline already does it.
Additional near-dedup may help if it removes a substantial exposure-weighted mass
of low-value repetition, but neither its prevalence nor its task benefit has been
measured in our training subsets. Aggressive global uniqueness is not a reliable
quality objective by itself. Domain-mixture results and SFT diagnosis remain
higher-priority evidence for the current math/code weaknesses.

## What is already deduplicated

The README describes upstream FineWeb as not deduplicated **across crawl dumps**.
This must not be interpreted as saying the released data has no deduplication,
or that our training pipeline leaves identical complete documents untouched.

- The upstream FineWeb release uses per-crawl MinHash deduplication. Additional
  global deduplication did not outperform their per-crawl approach and could
  remove useful content preferentially. [FineWeb paper, §3.4 and E.3](https://arxiv.org/html/2406.17557v2).
- Our protected `nanochat/datapipe.py` maintains one `seen` set throughout all
  input shards of **one named source build**. Its key is SHA1 of the complete
  document after whitespace normalization (`" ".join(text.split())`). It removes
  matching whole documents before splitting training/validation. The source text
  itself is not rewritten by that comparison.
- It does not perform fuzzy document matching, long repeated-passage matching,
  or global matching across different named sources. A different date, changed
  header/footer, or small edit can avoid its exact whole-document match.

| Recorded source | Raw documents | Exact duplicates removed | Raw-document removal rate | Kept train / val |
| --- | ---: | ---: | ---: | ---: |
| Baseline FineWeb, four shards | 4,188,430 | 4,070 | **0.0972%** | 4,182,360 /2000 |
| FineWeb-8 expanded source | 8,363,014 | 16,565 | **0.1981%** | 8,344,449 /2000 |

These numbers are from the actual source manifests, checked against sealed
artifact hashes. They describe removed **documents**, not removed tokens. The
pipeline has already excluded them from the trained pool. They do not measure
remaining near duplicates or justify claiming only 0.2% of tokens are redundant.
The removed exact-duplicate token mass is also unrecorded; it cannot be inferred
from document counts.

There is a second scope trap: the FineWeb-8 snapshot contains original `fineweb`
four shards for fixed-tokenizer provenance and the eight-shard
`fineweb_expanded` source used for training. The model's ledger mixture is only
`fineweb_expanded:1`. Concatenating these directories would manufacture a large
apparent duplicate problem that the model did not experience. Likewise,
duplicated physical archives and shared content across separate training runs are
not within-run repetition. Match the actual stage ledger/mixture first.

## Why duplication could matter, and why the upside is uncertain here

At a fixed number of optimization steps, redundant passages can displace exposure
to useful new facts, examples or programming constructs. Near duplicates survive
an epoch-1 guard: epoch 1 only means there was no full corpus wraparound. It says
nothing about similarity between different documents within that pass.

Deduplication has improved efficiency and reduced memorization in previous
language-model experiments. [Lee et al., 2022](https://arxiv.org/abs/2107.06499).
That is evidence of possible benefit, not a forecast for another deduplication
pass over an already processed FineWeb sample.

FineWeb's authors explicitly show why sampling scale matters: repeated documents
in the full web collection can seldom collide inside a small random training
sample. [FineWeb technical report, measuring deduplication](https://huggingfacefw-blogpost-fineweb-v1.static.hf.space/index.html).
Our catalog is the randomly sampled `sample-10BT` configuration, and each model
trained on only 1.32B or 2.64B packed positions, not the whole upstream collection.
[Official dataset card](https://huggingface.co/datasets/HuggingFaceFW/fineweb).
It is therefore inappropriate to transfer a full-corpus duplication percentage
to our four/eight-shard, partially consumed pools. Frequent boilerplate and very
large remaining clusters can still matter at this scale; those need measurement.

More uniqueness can also retain worse examples: valuable explanatory pages,
reference material and good code can be repeated, while spam and incoherent text
can be unique. Numeric or code edits can have large semantic effects despite high
lexical similarity. Those concerns are especially relevant when extending any
policy to FineMath or CodeParrot. Removing routine phrases does not establish a
gain in useful information. Deduplication and quality selection are coupled.

Our previous scaling analysis found a modest 2.8% reduction in web bpb after 2x
pretraining, with an inconclusive downstream benefit. It did not identify duplicate
exposure as a cause. Neither low accuracy nor continued web-loss improvement
measures redundancy. Our current evidence cannot say that duplicates caused the
MBPP or arithmetic failures.

## The quantities a useful audit must measure

The main question is **how many of the positions actually trained on would be
removed and replaced under a precise, sufficiently accurate policy?**

Report at least:

1. **Whole-document similarity:** high-similarity candidate pairs and clusters,
   cluster-size distribution, mass concentrated in the largest clusters, and
   retained-versus-removed document lengths. Audit thresholds such as 0.80/0.90/0.95
   separately; they are diagnostic policies, not predetermined optima.
2. **Long repeated passages:** repeated paragraphs or long shingle/token spans,
   their union coverage without double counting overlaps, and whether they are
   boilerplate or substantive examples. Count meaningful-length spans, rather
   than treating frequent short phrases as wasted training.
3. **Training-exposure weighting:** estimate removed packed-token mass among
   consumed documents/positions, not just a fraction of the available pool.
   For removal decision z(d) and actual consumed positions t(d), report
   `r = sum(t(d) * z(d)) / sum(t(d))`. Also measure partial repeated-span coverage
   separately; dropping a near-duplicate page may discard novel text too.
4. **Content/quality changes:** source dump/URL-domain concentration when raw
   metadata is available, math/code-content proxies, length/language-score shifts,
   and precision of alleged duplicates on a seeded, manually reviewed sample.
   Different inputs/answers/program logic must not be called duplicates merely
   because their templates resemble each other.
5. **Evaluation overlap:** distinguish train/train duplication from near overlap
   with the pretraining holdout. The latter can make web bpb optimistic. Keep the
   official task suite and mandatory decontamination unchanged.

The training loader crops documents and prefetches. A repeated footer that is
never retained in a training row did not use its advertised raw token budget.
Conversely, duplicated content at the start of long pages may survive cropping.
The recorded reader cursor and encoded-token counts only approximate exposure;
they do not log every consumed document or exact retained span. A source-pool
survey is a first-stage estimate, not an exact retrospective training-token audit.

## A practical two-stage profiling procedure

**First, benchmark a bounded pilot.** Use existing immutable processed training
files/raw caches, pinned input hashes and deterministic stratified anchor IDs.
Run on a separate recorded Slurm attempt under `cs-433` /`l40s` /`academic`,
without modifying running jobs or their environment. Profile throughput, peak RAM,
candidate counts and disk growth before committing to a complete index. A
small pilot can validate the method and cost; it cannot establish full-pool
absence of duplicates.

For a scalable first implementation, a word-shingle MinHash/LSH candidate index
with subsequent actual-similarity verification is reasonable. Explicitly version
Unicode/case/whitespace treatment, shingle length, hash seeds/count, banding,
length restrictions and acceptance threshold. Preserve numbers, operators and
code identifiers during comparison. Never delete solely because two approximate
hash buckets collide. Avoid transitive-chain over-removal: every removed document
should meet the declared criterion against its retained representative.

**Then estimate burden against the relevant full pool.** Index all active-source
training documents, query a stratified sample against that index, excluding self,
and estimate removal mass with uncertainty. Comparing only pairs *within* a small
random sample misses duplicate partners outside the sample and biases the rate
of discoverable matches downward. A matched-pair sample estimates precision;
check recall against a suitable exact or higher-fidelity reference on bounded
subsets. Report approximate-matching limitations.

The scale is not negligible: 112 64-bit hashes for 8,344,449 training documents
alone require about **6.96GiB**, before LSH tables, metadata, candidate pairs or
language-runtime overhead. This is an arithmetic storage illustration, not a
RAM/runtime estimate or a requirement to use 112 hashes. Benchmark before choosing
resources. Reuse local raw data; a scan requires no new upstream download.

Only if this survey finds material burden should we pay for higher-fidelity
exposure replay. Replay the frozen CPU loader/tokenizer and annotate document
origins/cropped positions in an audit wrapper, validating batches against the
unmodified loader. Keep source-pool estimates and exact consumed-position
measurements separate. This replay can be substantial CPU work for billions of
positions and is not automatically worth doing for a tiny suspected effect.

Hash-based selection is outside the model-training FLOP budget under README
rules, but consumes actual CPU time, storage and Slurm allocation. The account's
current minimum-GPU rule means even CPU data jobs request a GPU. Log allocation
usage; do not describe this as operationally free. New dependencies require an
isolated pinned environment, never an install into one used by active jobs.

## How large could the opportunity be?

If r of trained positions were genuinely zero-value repetition and were replaced
with equally good nonredundant content at the same compute, the idealized increase
in useful exposure would be `1/(1-r) -1`:

| Hypothetical redundant trained-token fraction | Idealized useful-exposure increase |
| --- | ---: |
|1% |1.01% |
|5% |5.26% |
|10% |11.11% |
|20% |25.00% |

These are **scenarios**, not measured rates or accuracy predictions. Repetition
can have positive learning value; replacement text can be worse; near-duplicate
removal can discard novel parts. Even a large duplicate-document fraction need
not yield this token-level opportunity. No local deduplication scaling law was
fitted, and the Chinchilla token variable cannot simply be replaced by a count
of unique document hashes.

A sensible project decision is to de-prioritize a full training trial if the
verified exposure burden is only a few percent and concentrated in useful text.
A substantial mass of repeated, low-value content with high-precision removal
would justify a predeclared candidate. The exact go/no-go threshold should be
fixed from pilot cost, uncertainty and qualitative inspection before looking at
candidate downstream scores. This is cost-aware triage, not a universal research
threshold. Current measurements are insufficient to select it.

## The causal training comparison, if profiling justifies it

- **Control:** completed FineWeb-8 protocol, or a newly declared matched control
  if the input pool must be enlarged. Same tokenizer, model, actual training
  positions, batch, LR schedule, SFT procedure and official 638-problem evaluation.
  Match **5040 updates / 2,642,411,520 positions /2.044835e18 pretraining FLOPs**
  for a direct comparison at the existing scale.
- **Treatment:** deterministic whole-document selection only, through the
  standard catalog pipeline's `filter` hook, under a new source alias/config.
  Archive policy parameters, code, allowlist/index fingerprints, representative
  rule, retention counts/token mass and sampled false-positive evidence. A
  precomputed immutable allowlist makes the selection hook stateless and easier
  to reproduce; its generation must be reproducible from allowed catalog inputs.
- **Replacement matters:** continue into unused retained documents until the
  same position budget is met. A shorter epoch is not a same-compute test. Keep
  the first-pass guard. If the filtered pool is too small, enlarge the common
  pool for *both* arms or lower both budgets; do not silently repeat or change
  only treatment's available corpus.
- **Fixed tokenizer:** retain original unfiltered four-shard FineWeb for its
  identity. Do not retrain the tokenizer on the selected corpus. Keep baseline
  SFT assets/parameters and all official scoring settings unchanged.
- **Evaluation integrity:** a filter runs before the pipeline's holdout split,
  so identical split seeds need not produce identical web validation content.
  Use the unchanged official task suite as primary. A common, predeclared clean
  web holdout must be verified excluded from both training pools before using
  bpb for comparison. Do not silently compare different native holdouts.
- **Uncertainty:** one improvement against one control is still vulnerable to
  the training variability already seen in this project. Preserve the original
  endpoint selection, show every task result and inspect paired outputs. Confirm
  a promising effect with training replicates before claiming repeatable benefit.

Paragraph-level diagnostics do **not** authorize deleting boilerplate spans from
training text: filters may only select/drop original documents. Keep the protected
pipeline and all required decontamination unchanged. Model-based semantic
selection would additionally require declared data_flops; it is unnecessary for
this first CPU-hash investigation. Rebuilds must use new source names and fresh
attempts, not hot edits to existing corpora or checkpoints.

## Current decision and reproducibility

**Worth profiling: yes. Proven worth retraining for: no.** Additional exact
whole-page dedup is already handled; remaining near/partial duplication is unknown.
Our small sampled training regime and FineWeb's own counterexamples make an
unconditional global dedup run a weak next bet. A targeted, precision-checked
policy removing large low-value clusters could still be useful and belongs to
the data track. Its measured exposure burden and replacement quality should
justify the expense before a full model is trained.

[Existing evidence JSON](existing_evidence.json) contains actual counts,
manifest/input fingerprints, active mixture scope, training positions and
explicit nulls for unmeasured near-duplicate/token rates. Reproduce those facts:

```bash
python -m scripts.report_dedup_status --out <fresh-output-directory>
```

The script reads and hash-checks compact sealed metadata only; it performs no
full-corpus near-dedup scan and makes no dataset changes. This report and its
profiling protocol are an analysis, not a completed MinHash audit or a measured
training-benefit claim. All original training records and data remain unchanged.
