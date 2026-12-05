# Research diagnostic plan,2026-12-05

Owner:vagrawal. User authorizes analysis and bounded diagnostic jobs, not a new
policy sweep. Source design: `configs/studies/20261205-research-diagnostics-v1.json`.
Control remains coverage-first SFT76832.154762%, exact original40/20/10
base5176. The25 aggregate candidate scores are already known: this is a
retrospective hypothesis-driven audit, not a prospective confirmatory study.
Freeze these diagnostic rules before inspecting newly sampled outputs. All
original selected final steps/results remain unchanged; independent review pending.

## Questions and falsifiable tests

| Question / hypothesis | Evidence/test | What it can and cannot conclude |
|---|---|---|
| SFT is saturated or its final checkpoint is poorly optimized | Original official full638 scores at control200/400/600 and long600/800/1000; higher-parent600/1000; original finals retained | Tests saved trajectories/early performance, not an optimum across learning rates, batching or model size. Retrospective best checkpoint cannot silently replace final768. |
| More pretraining is still learning but transfers weakly | Exact matched web/math/code heldout batches at four existing parents; common SFT-source train/heldout probes across parent and SFT checkpoints | Separates domain modeling from greedy task success.70% vs75% parent at same1109 SFT is a matched-duration parent contrast;85% parent also changes mixture. Does not fit a Chinchilla frontier. |
| Main failures are reasoning/function semantics rather than output format | Faithful full638 raw replay for7 modern models; original sandbox replay/visible-vs-full tests; static failure/difficulty proxies for all25 saved output cohorts | Original scores authoritative; capture drift reported. Syntax/format flags are not gold causal labels or proof a repair would pass. Numeric/difficulty heuristics are not human difficulty judgments. |
| Native RL can obtain nonzero group-relative signal | Read-only fixed-RL sampling:32 math +64 code problems (nominal32Tiny/32MBPP; native stream can skip uncheckable rows, actual source counts reported); native16/T1/top50/max256 and native rewards; separategreedy256 reference | Positive reward variation is readiness, not proof RL improves heldout score. All-zero/all-one groups have zero relative advantages. Any-correct@16 is an oracle diagnostic, never official inference. |
| Recent selection studies were weak interventions | Saved train-only AST/template/complexity profiles and exact packing shares | Literal AST templates are mostly singletons; do not generalize negative result to semantic diversity or all capacity-appropriate selection. |

## Job contracts

Three independent recorded jobs, cs-433/l40s/academic,oneGPU/8CPU,2h wall limits.
Same pinned GPU environment; do not install/sync it. Each admits unchanged native
source/tokenizer and runs a2-problem **inference-only smoke** before diagnostics.
No native/model/training code changes; a full tiny-model training smoke would
waste policy training to validate analysis. Seven wrapper tests plus recorder
checks run locally and on Kuma. Policy weights/optimizers are only read.
No backward/update, checkpoint creation, model-based selection, generated SFT
text or RL optimization. Diagnostic sampled answers are retained as diagnostic
artifacts only. C_policy_new=0; original inherited ledgers stay unchanged.
Allocated GPUh remains exploration usage, and native-equivalent RL rollout
inference cost is separately recorded. Estimates: trajectory/raw0.25–0.8GPUh,
matched likelihood0.15–0.6GPUh, RL readiness0.2–1.2GPUh; queue delay unknown.

Matched SFT probes use64 distinct rows per source actually packed by the native
control stream by step200, plus first128 fixed internal-heldout rows (or all if
fewer). All common-pool SFT models saw these training rows by their evaluated
step; base parents have no SFT exposure. Samples can be length-biased. Hash
exact token/target batches across weights, report assistant NLL and native-style
BPB separately. No changed-source selection model enters this holdout comparison
because its altered split may overlap original holdouts. Pretraining probes use
524288 exact heldout positions per source. Source-level losses are not task scores.
Read parent optimizer group metadata/counters without updates; a suspected optimizer
issue still requires a future controlled training ablation to establish causality.

## Saved evidence and statistics

Verify immutable archive anchors and indexed raw-output/training-log hashes for
all25 completed candidates. Store downloaded raw evidence outsideGit. Recompute
all638 IDs/counts/official equal-four-subset scores before comparisons. Use
paired stratified bootstrap intervals conditional on fixed checkpoints; disclose
multiple/adaptive comparisons and missing training variance. Report per-problem
wins/regressions, stable-hard cases and descriptive oracle union only; no ensemble
submission or test-time selection. Parseable programs are not correct programs.
Official full-suite settings remain oneGPU,batch256,greedy1/max512,original solver,
prompts,tests/scoring. Raw captures include inferred stops; visible-only code
checks are supplementary, never replacements for official outcomes.

## Completion

Verify destination archives and compact exports; audit model/tokenizer/source/
input hashes, original checkpoint identity, complete diagnostic coverage and
replay drift. Document failures and uncertainty, update shared/owner summaries.
Leave scientific sign-off pending without an independent reviewer. No new policy
experiment is implied by a diagnostic recommendation. A ceiling or optimal
pretraining:SFT ratio cannot be proved from one architecture and sparse recipes.

## Execution reconciliation

See [completed report](report.md), all original hypotheses retained. Jobs5210146,
5210148 and retry5210168 completed;5210147 failed filename-sensitive optimizer
input admission before inference. Study-v2/likelihood02 correct only this import
path and preserve all scientific settings. No new policy training;0.845833GPUh
allocated including failure. All archived evidence retained; scientific review
pending. Future RL/SFT interventions remain proposals.
