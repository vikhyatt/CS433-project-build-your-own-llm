# Four-model answer and training diagnostics

Owner: vagrawal; user authorized detailed comparison and diagnostic Kuma use.
Date: 2026-12-02. Analysis only; no new policy training or candidate selection.
Independent scientific review pending.

Primary cohort: final SFT384/768 of the six-source study, and original-SFT85
scale85/basicfilter models. Primary control is original webmathcode with original
SFT85. Reuse its prior raw/code replay, whose outputs and correctness reproduced
exactly. Prior webmath can be contextual evidence, not a matched SFT control.

Questions: semantic/arithmetic/relationship correctness, readable/coherent text,
format/parser behavior, calculator routing and result use, code syntax/interface/
return types and sandbox exceptions, visible-to-full-test generalization,
repetition/caps, difficulty strata, paired fixes/regressions, source allocation,
truncation and optimization/held-out-loss trends. Distinguish direct observations,
proxy strata, manually annotated examples and untested causal hypotheses.

Use immutable original638 outputs for authoritative scores. Raw final-model
replays use unchanged scripts.capture_eval observer and official evaluation,
solver/prompts/greedy1sample/512cap/full638/batch256/one GPU. Observe returned
engine results without changing them. Report every output/correctness drift;
replays are not training replicas or originally observed traces. Original saved
programs execute only in Kuma's unchanged Linux sandbox, tests and resource limits.
The generalized wrapper changes model labels only; no repaired outputs count.

Secondary checkpoint diagnostics are predeclared now: step200 from SFT384 and
steps200/400/600 from SFT768, all full638 official evaluation. These test the
held-out-loss rise versus task learning, not a retrospective change to original
final selection. Retain all scores and label any later checkpoint selection as
a new protocol. No new training. Omit raw reasoning for these secondary snapshots
unless later evidence justifies a separately recorded diagnostic.

All imports use exact file/tokenizer hashes reconstructed from sealed producer
indexes; checkpoint lineage is complete in original records. Fresh30min one-L40S
Slurm job, cs-433/academic,8 CPUs, pinned environment reused without installation,
W&B online, scratch bulk archives and home compact records. About6GB thin final/
intermediate weights, roughly12GB including archive copy. Inference/execution is
not charged to policy training budget but allocated GPU/CPU time must be recorded.
A two-item saved-model inference smoke gates full replay. Relevant CPU tests run
first; full training smoke is not rerun for analysis-only wrapper changes.

Local analysis audits all final metrics against per-ID outputs, all archived
log/output hashes, original protected/model/lock/suite source and effective
geometry/batches/optimizer state/precision/backend, source manifests and cumulative
ledger. Pretraining native bpb after filtering/mixture changes is not comparable;
original-SFT holdout bpb can be compared among original-SFT models. New six-source
holdout bpb is comparable only between the new SFT models.

Use identical static/parser/AST/difficulty categories as prior analysis. New
calculator-copy and semantic annotations must disclose proxy definitions and
sampling. Number present somewhere does not prove a formatting-only failure;
valid AST does not prove program correctness; total metered tokens do not prove
generation-cap exhaustion. Report paired-problem uncertainty excluding training
variance; there is one training run per design. New SFT versus old jointly changes
mixture/coverage/duration; scale85 jointly changes horizon/math exposure. Do not
claim that pretraining cannot help or that SFT alone caused every improvement.

After execution verify sealed destination, retrieve compact records/metrics/logs,
fill scientific reviews, update both owner summaries and shared index. Preserve
failures/partial diagnostics. No fabricated sign-off. No source/config/weights
are edited in a running checkout. Detailed findings should lead to bounded next
experiments; no additional training run is authorized by this analysis task.
