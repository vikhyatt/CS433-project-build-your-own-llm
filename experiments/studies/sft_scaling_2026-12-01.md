# Six-source proportional SFT scaling

Owner: vagrawal; separate user-authorized SFT study, 2026-12-01.
Status: revision02 submitted with20% chat; smoke5167793 -> prep5167794 -> SFT5167795/5167796. At submission smoke pending resources and descendants pending dependencies. First submission superseded before model/prep execution. No measured quality result.

## Hypothesis and controls

The previous answer audit found unreliable arithmetic/quantity relationships,
wrong program contracts and some repetitive unfinished outputs. Original SFT
allocated about79% of nominal assistant targets to general chat and only1% to
MBPP. Test whether a broader task-focused SFT mixture and more SFT compute help.
This does not establish that chat caused failures or that larger SFT is guaranteed
to improve quality.

Both jobs import the **same pretraining** model, metadata and rank0 optimizer at
step5176 from `20261201-vagrawal-webmathcode-01-data-a02`, with hashes anchored in
its sealed artifact index. Its pretraining compute is2.100013061124391e18
(70.00043537% B). Neither imports the old final SFT model, so the old85 SFT updates
are not added to new lineage compute. All weights descend from team random init.

| Run | New SFT steps | SFT FLOPs | SFT / B | Cumulative / B |
|---|---:|---:|---:|---:|
| sftscale-384 | 384 | 1.557969504389038e17 | 5.193232% | 75.193667% |
| sftscale-768 | 768 | 3.115939008778076e17 | 10.386463% | 80.386899% |

B=3e18, not each model's consumed budget. Each update costs405721225101312 FLOPs
(512 sequences ×1024 positions ×773851824 FLOPs/position). Plans include all5176
ancestor pretraining updates, zero RL and zero model-based data selection.
The allowed5% measurement tolerance is not planned extra training.

Primary controlled comparison:768 versus384 with identical data/source ratios,
parent weights/optimizer, architecture, tokenizer, optimizer hyperparameters,
context/batch, and evaluation. Only horizon differs; LR schedule ratios stay
fixed, so the normalized LR trajectory stretches to the new horizon.
Comparison with old85-step14.0598% control jointly changes mixture, source coverage
and duration; it cannot isolate duration alone. No training replicates are claimed.

## All six sources and allocation policy

| Source | Prepared training pool | Target share of occupied SFT positions | Rationale |
|---|---|---:|---|
| GSM8K | existing7,100 examples | 4.4321% | Retain tool-enabled worked math; limited unique pool |
| MBPP | existing446 examples | 0.2216% | Retain function contracts without dozens of unnecessary repetitions |
| TinyGSM | new100K cap via separate `tinygsm_scale` alias | 22.1607% | More unique math-to-Python solutions rather than repeated21K pool |
| MetaMathQA | GSM-derived catalog subset,100K cap | 31.0249% | Diverse math relations/reasoning and recognized answer format |
| Magicoder | Python-only catalog subset,20K cap | 22.1607% | Broader instruction/function coverage than small MBPP pool |
| SmolTalk | existing46K pool, partial/fractional epochs permitted | 20% | Keep general instruction competence without dominating labels |

These are **position/compute allocation targets**, not example or assistant-label
percentages. The grouping is35.4571% prose math (GSM+MetaMath),44.5429%
math-programming/general Python (TinyGSM+Magicoder+MBPP),20% general chat.
The user requested more chat after the initial9.75% proposal: all five task-source
shares were multiplied by80/90.25 to preserve their relative balance.
They are evidence-informed initial choices, not an optimized mixture.

The unmodified standard pipeline handles catalog formatting, deduplication,
decontamination and train/held-out splits. No validation training, rewritten text,
generated drills, teacher distillation, source substitution or protected edits.
The original four-shard tokenizer is imported unchanged, never retrained.
Prepared caps refer to training rows; actual manifests are authoritative.

The shared preparation profiles retained rendered lengths after the existing1025
conversation cap, including prompt/BOS/control positions, then resolves standard
epoch/prefix weights. A common deterministically shuffled pool has20% headroom
beyond768 updates to avoid the trainer's one-mixture-pass early-stop rule. Both
jobs use that **same mixture string**. The384 run consumes a prefix of the same
stream as768, so source contributions scale approximately2×; actual source
counts/shares for both are recorded by CPU replay, rather than asserted exact.
All six must be present and each occupied-position share must be within2.5
percentage points of target before a model can start. MBPP is deliberately a
small share because its unique pool cannot grow within the permitted catalog.

The observer compiles the unchanged trusted SFT generator on CPU and tags only
its temporary token-list objects to count conversations when packed. It checks
row boundaries, actual loss masks, source positions plus padding, and exactly
384/768 ×524288 compute positions, excluding the next prefetched microbatch.
No training source, token IDs or text are changed. Padding is reported separately;
attention spans packed conversations, so per-source attribution is positional,
not a claim that attention FLOPs can be uniquely separated by dataset.

## Execution, validation and interpretation

1. Reuse pinned Kuma environment without installation. Run workflow/allocation
   tests and inspect plans. New branch/checkouts per model, clean commits.
2. Fresh original provided end-to-end smoke, with both small/full architecture
   FLOP checks. Smoke tokenizer/models are diagnostic only. One failed smoke
   cancels descendants; preserve evidence.
3. Shared Slurm preparation downloads only missing sources, reuses hash-pinned
   original TinyGSM raw shard, builds new subsets and runs the six-source CPU
   packing/label/horizon audit. A failure cancels both model jobs.
4. Each independent model checkout verifies source/smoke/preparation, pins
   resolved input hashes and mixture in a new committed recipe, expands commands,
   then runs budget/FLOP checks, unchanged `scripts.chat_sft`, official full638
   evaluation, and a checkpoint step/lineage compute audit.
5. Final SFT checkpoint384/768 is preselected. Save every25 updates as before;
   no retrospective best-checkpoint selection. Keep original400-problem internal
   SFT diagnostic distinct from full638 official final results.
6. Every attempt uses W&B online, fresh base/attempt IDs, l40s/cs-433/academic,
   one GPU,8 CPUs, scratch bulk archives and home compact records. Preserve failed
   evidence; verify sealed destination and export compact records even on failure.
   After completion, retrieve generated recipe commits and fill scientific reviews.

Optimizer loading stays1, batch512/micro32/accum16, context1024, bf16/SDPA as
control; embedding/unembedding/matrix LRs .3/.008/.02, init fraction .8, warmup0,
warmdown .5, final fraction0. No pretraining/RL or model code changes.
Bpb interval200 now produces intermediate measurements naturally; different
source holdouts make their bpb incomparable to the old mixture's bpb.
Evaluation remains unmodified official solver, greedy1 sample,512 cap, full638,
math+code, batch256, one GPU, saved outputs.

Runtime planning: roughly15–35min for384 and30–65min for768 on one L40S, based
on prior SFT throughput, plus compilation/evaluation/archive overhead. Reserve2h
per model,4h prep (downloads uncertain),1h smoke. Actual allocated exploration
usage, including smoke/preparation, must be reported after execution. Expect
roughly200GB of scratch capacity with retained model/optimizer checkpoints and
archives; no home checkpoint copying under the authorized scratch policy.
No changes to a running checkout or shared environment are permitted.

Report all four counts/accuracies, family/final scores, actual token/step/label
counts, per-source exposure/repetition, C_pretrain/C_SFT/C_RL/C_total, SHA256,
loss curves and failure modes. Paired-problem uncertainty excludes training
variance. Independent review is pending until a collaborator checks evidence;
never invent a reviewer. Exploration imports are not a from-scratch submission
runner; retain the complete parent lineage for final rebuilding.

## User revision and superseded submission

The initial launch receipt is `experiments/launches/20261201-vagrawal-sftscale-01.json`.
Jobs5167749/5167750/5167752 were cancelled while pending; the running old smoke
5167748 was stopped with evidence retained. Revision02 uses fresh checkouts,
source commit, smoke/prep IDs and model attempt suffixa02. Never reuse a cancelled
attempt ID or edit its source/recipe/archive. Original configs remain in Git.
