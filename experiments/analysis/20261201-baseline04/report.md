# Baseline assessment and next experiment

Owner: Vikhyat (`vagrawal`). Analysis date: 2026-12-01.
Control: `20261130-vagrawal-baseline-04-baseline-a01`, source `344f001`.
Execution completed; independent scientific review remains pending.

The entire pipeline finished: 2520 pretraining steps, 85 SFT steps, and the
original official evaluation on all 638 problems. Final accuracy is **5.965%**.
Budget and baseline protocol match. This reproduces the baseline procedure and
is close to the README's second reported 5.95% run, but it does **not** reproduce
the headline 8.87% score. Subset differences remain material and unexplained;
we cannot attribute them to hardware or random variation from one local run.

## Comparison with README

| Metric | Our run | README headline | Difference, percentage points |
| --- | ---: | ---: | ---: |
| Arithmetic | 6/200 = 3.000% | 2.0% | +1.000 |
| GSM8K easy | 2/147 = 1.361% | 7.5% | -6.139 |
| Python math | 39/200 = 19.500% | 26.0% | -6.500 |
| MBPP easy | 0/91 = 0.000% | 0.0% | 0.000 |
| Math family | 2.180% | 4.74% | -2.560 |
| Code family | 9.750% | 13.0% | -3.250 |
| Final, equal subset/family weighting | **5.965%** | **8.87%** | **-2.905** |

The README also reports final **5.95%**, with Python math **15.5%**, for another
baseline training run. Our final differs by +0.015 percentage points from that
example; this is not evidence of improvement or identical behavior. The README
provides no checkpoint hashes, predictions, or training replicates for a paired
comparison. Do not use pooled 47/638 = 7.37% as the official final score.

Per-subset Wilson 95% intervals are in [diagnostics.json](diagnostics.json).
These describe problem-sampling uncertainty only, not GPU/training variability.
In particular, 0/91 MBPP successes does not establish zero underlying capability.
Repeated evaluation of this checkpoint would not be a training replicate.

## Protocol and budget audit

- Actual metadata: d12, width 768, six attention/KV heads, head dimension 128,
  context 1024, full `L` attention, vocabulary 32768. One L40S, bf16,
  PyTorch SDPA fallback (FA3 unavailable); README runtime reference is A100.
- Resolved batches: 32 sequences/device, 512 globally, 16 gradient-accumulation
  microsteps, 524288 tokens/optimization step, for both training stages.
- Pretraining: random initialization, no parent policy weights or resume;
  1,321,205,760 tokens. All 2520 consecutive logged training steps have finite
  smoothed losses. Standard FineWeb-only four-shard mixture; final source epoch 1.
- SFT: baseline standard source builds; mixture `gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1`;
  final parent step 2520. Logs confirm optimizer state loaded and LRs reset,
  rather than silently starting fresh or inheriting near-zero final pretraining LRs.
  Explicit base embedding/unembedding/matrix LRs remain .3/.008/.02; initial
  SFT multiplier .8. Width/batch LR scaling is 1. No architecture or SFT treatment
  changes. The terminal SFT epoch counter is 2 because buffered reads can wrap;
  the consumed-mixture endpoint is 85 steps, not a deliberate two-epoch experiment.
- Original solver: all 638 IDs appear exactly once; math and code, one GPU,
  evaluation batch 256, greedy one sample, 512 new-token limit. Subset counts,
  family means and final score recomputed from saved per-problem correctness.
- Selected checkpoint: final SFT step **85**, SHA256
  `0735a02d41bbc5ff1243a725f6d9178ed4cd07b4fbf91e96cafb5e42dc84654e`.
  No checkpoint sweep or retrospective selection was performed.
- C_pretrain **1.0224174872553062e18**, C_SFT **3.448630413361152e16**,
  C_RL **0**, C_total **1.0569037913889178e18** = **35.2301%** of B;
  C_data **0**. Evaluation budget matches the selected metadata ledger.
- Home archive was checksum-verified by the pipeline and passed the score/ledger
  audit. Input data/tokenizer identities and protected source checks are captured
  in [lineage_audit.json](lineage_audit.json). The new scratch policy does not
  remove or rewrite this baseline's existing home archive.

Runtime: pretraining **150.8 min**, SFT **7.09 min**, official evaluation stage
**0.92 min**; allocated Slurm time **2h47m52s**, including setup/checks/archive
verification. This is slower than the README's A100 99/3/1-minute reference;
we have not isolated hardware, kernel and instrumentation contributions.
Cumulative allocated project GPU usage through this completed job is
**3.92056 GPU-hours** (14114 seconds), including the prior failures and smokes.
These hours are separate from the FLOPs of any submitted checkpoint lineage.

## What the loss curves show

![Training and held-out pretraining curves](loss_curves.png)

Training loss drops from 10.397865 to 3.150495. Held-out FineWeb bpb falls from
3.319500 initially to 1.277615 at step 250 and **1.015591** at 2520.
Even late in training it improves: **1.041039 at 2000 -> 1.026548 at 2250 ->
1.016124 at 2500**. The rate is slowing, but the measured curve has not flattened.
This supports testing more token exposure; it does not prove downstream scores
will improve. Source epoch 1 means no completed repeat of this source has been
observed yet; the 2x run must report its actual epoch counters rather than assuming
all additional tokens are new unique documents.

SFT held-out mixture bpb improves from **0.8555 to 0.433676** across the stage.
That metric is on a different data distribution/mask from pretraining and is not
numerically comparable to FineWeb bpb. Two endpoints cannot establish an optimal
SFT horizon, data ratio or overfitting diagnosis. SFT processes 44,564,480 padded
sequence tokens versus 1,321,205,760 pretraining tokens (about 29.65:1); this is
not a count of unique text or assistant-loss-bearing SFT tokens. Keep SFT fixed
for the first scaling comparison.

## Output analysis and its limits

The official solver **normalizes outputs before saving them**: math is generally
reduced to `#### <answer>` and code to the extracted program with fences removed.
Consequently, the existing mechanical report's absent-code-fence counts are
expected output normalization, not evidence of a prompt/format bug. We cannot
inspect original math scratchpads, recover original fences, or infer token-limit
truncation from these saved outputs. `tokens` includes prompt/tool accounting and
is not raw generated completion length. No problem exceeded the official allowance.

Observable findings from the saved programs:

| Code subset | Syntax-valid programs | Syntax-invalid programs | Official successes |
| --- | ---: | ---: | ---: |
| Python math | 180/200 | 20/200 | 39/200 |
| MBPP easy | 58/91 | 33/91 | 0/91 |

Two syntax-valid MBPP programs omit the expected top-level entry function. Those
counts are not mutually exclusive semantic diagnoses. We did not re-execute tests
or change the official scoring. Syntax-valid but failing programs can still have
wrong logic, undefined names, runtime errors or test failures.

Representative observations, selected as the first three incorrect IDs per subset
by file order to avoid cherry-picking, are recorded as excerpts in diagnostics.json:

- `mbpp_easy/339` contains inconsistent indentation and cannot parse.
- `mbpp_easy/173` contains an unterminated quoted string.
- `python_math/smjqv5PrRHuGja3W` uses addition for a transfer described by an initial
  and remaining quantity; the saved program exposes a plausible reasoning error.
- Math extraction is missing on only **4/347** problems. Thus missing extracted
  answers alone cannot explain the very low math accuracy. For numeric but wrong
  answers, the normalized records do not expose the underlying reasoning.

Interpretation: math reasoning and program correctness/syntax are useful targets
for future data-mixture work. These observations alone do not tell us the right
math/code mixture or prove that generic-web scaling will fix them. The 2x run
provides the first controlled duration comparison before domain changes.

## Decision: 2x pretraining exposure

Proceed with `20261201-vagrawal-web2x-01-data-a01`, owner vagrawal, data/exposure
track. Control is this measured, mechanically audited baseline (independent
scientific review still pending). Fresh random initialization, **5040** pretraining
steps = **2,642,411,520 tokens**, same corpus bytes, tokenizer, architecture,
batches, optimizer settings and normalized LR-schedule rule. Absolute warmdown
is later, so the treatment combines longer exposure with a longer schedule.
SFT warm-starts from the new step-5040 parent using exactly the baseline procedure;
final SFT checkpoint selection and original full evaluation stay fixed.

Planned total **2.079321278644224e18 FLOPs**, **69.3107%** of B. It is approximately
1.967x baseline total compute because SFT is unchanged. Expected allocation is
about **5–5.5 L40S hours**, based on the baseline's measured stage time; request
8 hours to cover setup and variation. This is not twice the number of unique
FineWeb documents and not an iso-FLOP data-quality comparison.

User authorized scratch bulk storage on 2026-12-01 for this project's short
horizon. Active and sealed artifacts remain temporary on scratch; code, logs,
small metrics/metadata/manifests and compact records remain in home/Git. All
checkpoints created by the new run are retained; no existing backups are deleted.
SCITAS scratch has no user quota or backups, normally deletes files older than
30 days, and may delete younger files at 80% occupancy. Current observed shared
capacity: 125 TB free, 72% occupied. See the linked runbook for the current policy.

After the run: compare all four subsets/families, paired wins/losses and final
percentage-point changes; report additional FLOPs and allocated GPU-hours, epoch
counters and validation loss. If downstream gains are small despite better web
loss, test domain-relevant catalog mixtures at fixed exposure next. Do not launch
another run automatically. Do not infer optimal SFT allocation from this study.

## Reproducing this analysis

Full outputs stay in the raw archive; they are not all copied to Git. With logs
and `metrics/final_outputs.jsonl` restored from the recorded archive:

```bash
python -m scripts.report_baseline \
  --record experiments/records/20261130-vagrawal-baseline-04-baseline-a01 \
  --logs /path/to/restored/logs \
  --outputs /path/to/restored/metrics/final_outputs.jsonl \
  --out /path/to/new/report-directory
```

The report tool needs matplotlib for the standalone figure; the recorder and
training environment are unchanged. Input hashes are in diagnostics.json.

## Later user decision, 2026-12-01

The original fixed-corpus web2x-01 design above was interrupted at the user’s
request after 1210 allocated seconds. It has no SFT/evaluation score. The user
chose more unique FineWeb before repetition: replacement fineweb8-01 expands
four to eight shards at 5040 steps, with a first-pass-only guard and fixed
tokenizer/SFT/evaluation. Both corpus size and duration now differ from baseline.
See the latest runbook and shared index for active job IDs and immutable evidence.
