# Parallel data-mixture study, 2026-12-01

Owner: vagrawal (data). User authorized exactly two additional models, alongside
the existing eight-shard FineWeb run. Control:
[baseline-04](../records/20261130-vagrawal-baseline-04-baseline-a01/review.md),
5.965% on all 638 validation problems; independent scientific review pending.
Math transfer and MBPP are weak in the baseline. No new quality result exists yet.

## Predeclared designs

Percentages below are fractions of the full **3e18 FLOP budget**, including padded
positions, not fractions of dataset documents. Source targets use source-homogeneous
packed rows of length 1024. Each row has equal model cost. Interleave throughout
pretraining; this is not a sequential web-then-math curriculum.

| Attempt prefix (suffix `-data-a01`) | Steps | FineWeb | FineMath | CodeParrot | SFT | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `20261201-vagrawal-webmath-01` | 5040 | 34.08058% | 34.08058% | 0% | 1.14954% | 69.31071% |
| `20261201-vagrawal-webmathcode-01` | 5176 | ~40% | ~20% | ~10% | 1.14954% | 71.14998% |

The second design follows the requested 40+20+10 pretraining allocation; baseline
SFT is additional. Step and row rounding are recorded in the allocation JSON.
It is not exactly iso-FLOP with the 69.31% models. The first model tests whether
replacing half the web pretraining with math improves math transfer, possibly at
a cost to code. The second tests a math/code transfer compromise. These single
training runs cannot establish an optimal ratio or separate every corpus effect.
Select the final SFT checkpoint; no validation-guided checkpoint search.

## Fixed and changed settings

Both models start from random initialization. Copy baseline d12/768 geometry,
context 1024, global batch 512, microbatch 32, bf16, Muon/AdamW, weight decay,
learning rates, 40-step warmup and normalized warmdown rule. The longer horizon
changes the absolute LR schedule. Baseline SFT is unchanged: imported exact
source fingerprints, mixture gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1, same optimizer
loading and finite-corpus termination (baseline measured 85 steps). RL is off.
Same fixed tokenizer SHA, original solver, all 638 problems, one GPU and evaluation
batch 256, with saved per-problem outputs. `data_flops=0`.

Both new models use **original FineWeb four shards** and FineMath-4+ **32 shards**.
The code model also uses **all ten CodeParrot catalog shards**. These are prepared
once by the unmodified catalog pipeline, using the existing canonical first-shard
raw caches, and copied into separate attempt bases with tree hashes. Original
FineWeb and all SFT manifests must match baseline-04; tokenizer tree must match
baseline exactly. Tokenizer training is never rerun for model candidates.

FineWeb and FineMath stop before source pass 2. CodeParrot alone may cycle, only
after exhausting all ten available catalog shards; do not silently truncate the
pool or switch datasets. The catalog export is not the entire upstream CodeParrot
corpus. Actual prepared counts/manifest hashes and observed epochs are authoritative;
external tokenizer token counts are not our BPE capacity. If a first-pass guard
fires, retain the failed attempt and redesign explicitly. No automatic retry.

The active web-only comparator uses eight FineWeb shards. Therefore comparing it
with these four-shard mixture designs is a data-recipe comparison, not a pure
mixture-only ablation with identical available pools.

## Compute-share instrumentation and validation gates

Legacy mixture weights count encoded tokens before best-fit cropping. That can
misstate compute shares when source document lengths differ. The opt-in
`nanochat/compute_mixture.py` reuses the unchanged per-source BOS/best-fit/crop
loader and chooses each full row by target deficit. It is restricted to one
process/GPU. Single-source output matches original packing in tests. Multi-source
packing boundaries change because rows no longer mix sources; disclose this
as part of the data recipe. Protected files remain unchanged.

`base_train` records **consumed** source positions in checkpoint metadata and the
compute ledger after completed updates, excluding the next prefetched batch.
W&B includes source counts, percent budget and per-source epochs. A mandatory
`source-allocation` stage checks final step, batch/context, exact counter total,
ledger agreement, each target within one row, and source FLOPs summing to the
pretraining ledger. It must pass before SFT. Smoke also runs this audit.

Source/config and 41 CPU tests precede submission. A fresh end-to-end smoke uses
the installed pinned environment without synchronization. Both official FLOP
checks must pass. Shared preparation depends on smoke success; both model jobs
depend independently on preparation success. Each checkout must start at the
same smoke-tested commit. Only hash-pinned input recipes may be committed between
recorders. No edits to an active checkout or the shared environment.

## Runtime, evidence and follow-up

Use `cs-433` / `l40s` / `academic`, one GPU, eight CPUs per job. Training estimates
are about 5–5.75 GPU-hours per model, plus shared smoke/preparation; queue time and
new-domain packing throughput remain uncertain. Reserve at most 1+6+8+8=23 GPU
allocation hours for this launch; actual `sacct` allocation usage, including
failures/setup, must be added to exploration accounting. This is separate from
the per-model FLOP budget. No unbounded sweep or automatic follow-up is authorized.

Bulk data/checkpoints/sealed archives stay on scratch under the accepted temporary
retention policy; home stores logs, W&B telemetry, compact exports and source.
Keep all prior home backups. The submission tool writes an immediate per-job
receipt including partial launches. Slurm files are `runs/kuma/mix_prepare.sbatch`
and `runs/kuma/mix_train.sbatch`; `scripts/submit_parallel_mixtures.py` creates the
dependency graph. Use separate `checkouts/{mixprep,webmath,webmathcode}` and branch
per experiment, leaving the running FineWeb checkout untouched.

After each attempt, export compact evidence even on failure, verify archive
destination and record source commit, environment, hashes, actual source compute,
epochs, selected step/SHA and full score/budget terms. Update the shared index and
owner summary. Compare paired saved answers against baseline and the web-only
model; inspect arithmetic, gsm_easy, python_math and MBPP separately. Distinguish
syntax/test failures from knowledge failures; saved solver-normalized outputs do
not reveal raw formatting. Report uncertainty and compute differences before
proposing a next experiment. Leave scientific status `awaiting review` until an
independent collaborator reviews the evidence. Training completion alone is not
verification or improvement.

Pretraining diagnostic validation follows the active mixture, so its mixed-source
loss is not directly comparable to the web-only validation loss. Use the unchanged
official task evaluation for cross-model comparisons.

Execution history: [launch 01](../launches/20261201-vagrawal-parallel-mixtures-01.json)
was cancelled by a smoke audit-output-directory bug after all smoke model commands
completed. Its [failed review](../records/20261201-vagrawal-mixprep-01-smoke-a01/review.md)
is retained. [Launch 02](../launches/20261201-vagrawal-parallel-mixtures-02.json) uses
fresh a02 attempt IDs, fixed metric writers and a missing-directory regression
test. The training designs and source budgets are unchanged.
