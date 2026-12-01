# Completed math/code data mixtures, 2026-12-01

Owner: vagrawal (data). Both jobs completed successfully; both source-allocation
stages passed before SFT. All four models below use final SFT step 85 and the
original solver on all 638 validation problems, one evaluation GPU, batch 256,
and saved per-problem outputs. Independent scientific review remains pending.

## Official task performance

Values are correct/count and accuracy. The official final score averages the two
subsets within each family, then averages families. It is not pooled correct/638.

| Metric | Baseline-04 | FineWeb-8 | Web + Math | Web + Math + Code |
| --- | ---: | ---: | ---: | ---: |
| Arithmetic | 6/200, 3.00% | 2/200, 1.00% | **11/200, 5.50%** | 6/200, 3.00% |
| GSM8K easy | 2/147, 1.36% | 11/147, 7.48% | **15/147, 10.20%** | 13/147, 8.84% |
| Python math | 39/200, 19.50% | 50/200, 25.00% | 72/200, 36.00% | **80/200, 40.00%** |
| MBPP easy | 0/91, 0% | 0/91, 0% | 1/91, 1.10% | **4/91, 4.40%** |
| Math family | 2.18% | 4.24% | **7.85%** | 5.92% |
| Code family | 9.75% | 12.50% | 18.55% | **22.20%** |
| **Official final** | **5.9651%** | **8.3707%** | **13.2007%** | **14.0598%** |
| Total FLOPs / B | 35.2301% | 69.3107% | **69.3107%** | **71.1500%** |

Web+Math improves the observed final score by **7.236 pp versus baseline** and
**4.830 pp versus FineWeb-8**. Web+Math+Code improves by **8.095 pp** and
**5.689 pp**, respectively. Both new models improve every subset relative to
FineWeb-8. Both also exceed the README's 8.87% headline, an external reference,
without implying an exactly matched reproduction of its training environment.

The code-including recipe is the **highest observed overall/code score**; the
math-heavy recipe has the **highest observed math score**. Their overall gap is
only **0.859 pp**, with a math/code trade-off, not evidence of a uniformly superior
model. MBPP remains weak: 90/91 and 87/91 problems still fail.

## Actual exposure, compute and runtime

Percentages in the source allocation below are fractions of the entire 3e18
budget, not percentages of documents or fractions of pretraining alone.

| Measured quantity | Web + Math | Web + Math + Code |
| --- | ---: | ---: |
| Slurm job | 5162778 | 5162779 |
| Attempt | 20261201-vagrawal-webmath-01-data-a02 | 20261201-vagrawal-webmathcode-01-data-a02 |
| Pretraining steps | 5040 | 5176 |
| FineWeb consumed positions | 1,321,205,760 | 1,550,694,400 |
| FineMath consumed positions | 1,321,205,760 | 775,347,200 |
| CodeParrot consumed positions | 0 | 387,673,088 |
| Total pretraining positions | 2,642,411,520 | 2,713,714,688 |
| Source compute shares | 34.080583% web +34.080583% math | 40.000256% web +20.000128% math +10.000051% code |
| Pretraining FLOPs | 2.0448349745106125e18 | 2.100013061124391e18 |
| SFT FLOPs | 3.448630413361152e16 | identical |
| **Total FLOPs** | **2.079321278644224e18** | **2.1344993652580024e18** |
| RL / model-based data selection | 0 /0 | 0 /0 |
| Final source epochs | web=1, math=1 | web=1, math=1, code=1 |
| Allocated Slurm elapsed | 5h13m44s | 5h27m16s |

The allocation counters exclude the next prefetched batch and match checkpoint
ledgers. Actual proportions match the plans within one packed row. **No source
completed a repeat, including CodeParrot**; its permitted repeat exception was
not needed. All logged pretraining steps have finite losses.

Both use original four-shard FineWeb, FineMath-4+ from 32 shards, and (code model
only) all ten catalog CodeParrot shards. Shared preparation retained 3,347,730
training /2000 validation FineMath documents after 30 decontamination removals,
and 470,278 training /2000 validation CodeParrot documents after 4750 exact
removals. The prepared CodeParrot export is the allowed partial catalog export,
not the entire upstream corpus. Counts describe available pools, not documents
necessarily consumed by a model. The code pool imported into the math-only
snapshot was not trained on.

Shared preparation 5162777 used 41m16s; both smoke attempts used 619 seconds.
Complete allocated usage for the parallel-mixture launch is **41,555 seconds =
11.543056 one-GPU hours**, including setup/preparation/failed smoke, excluding the
separate baseline and FineWeb-8 studies. These hours are distinct from each
model's cumulative FLOP budget. Scratch archives retain bulk evidence under the
user's accepted temporary policy; home/Git retain compact provenance.

## Losses and error indicators

| Quantity | FineWeb-8 | Web + Math | Web + Math + Code |
| --- | ---: | ---: | ---: |
| Initial SFT validation bpb | 0.8059 | 0.6193 | 0.6073 |
| Final SFT validation bpb | 0.419124 | **0.405908** | 0.406767 |
| SFT 400-item diagnostic score | 7.41% | 11.86% | 14.38% |
| Official 638-item score | 8.3707% | 13.2007% | 14.0598% |
| Syntactically invalid Python-math outputs | 18/200 | **2/200** | 4/200 |
| Syntactically invalid MBPP outputs | 22/91 | 16/91 | **14/91** |

Fixed-SFT data, tokenizer and validation-loader settings match, so its loss
comparison is meaningful. The lower initial SFT bpb in both mixtures is
consistent with better modeling of the SFT distribution before fine-tuning; it
does not by itself prove an exact-task capability gain before SFT. Final SFT bpb
is almost the same between new models despite their different task balance.
Do not confuse the 400-item dashboard diagnostic with full official evaluation.

Native **mixed-source pretraining** bpb ended at 0.922289 (web/math) and 0.956835
(web/math/code). Both improved near the end, but these values evaluate different
mixtures and are **not a common-corpus quality ranking** against one another or
FineWeb-only. Last smoothed training CE was 2.339394 and 2.380595, respectively;
these likewise average different content. Checkpoint/source identities and losses
are in [comparison_audit.json](comparison_audit.json).

MBPP syntax is not the sole failure: 75/91 and 77/91 outputs are syntactically
valid with the expected function name, while only 1 and 4 pass. Argument/runtime
and semantic error analysis remains necessary. Saved outputs are normalized by
the official solver; they do not reveal original code fences or raw math reasoning.

## Paired comparisons and limitations

| Fixed-checkpoint comparison | Final-score change | Approx. paired problem-bootstrap 95% interval |
| --- | ---: | ---: |
| Web+Math minus FineWeb-8 | +4.830 pp | +2.14 to +7.50 pp |
| Web+Math+Code minus FineWeb-8 | +5.689 pp | +2.89 to +8.47 pp |
| Web+Math+Code minus Web+Math | +0.859 pp | **-2.19 to +3.86 pp** |

The analysis resamples paired problems within each subset, preserves official
macro weighting, uses 10,000 resamples and analysis seed 0. These are descriptive,
unadjusted intervals for fixed checkpoints, **not training-run variance** or
training-seed replicates. We cannot declare a reliable winner between mixtures.

Paired answer changes also show regressions: relative to FineWeb-8, web/math
gains 45 and loses 23 Python-math problems, and gains 13/loses 9 GSM problems.
The code recipe gains 53/loses 23 Python-math and gains 12/loses 10 GSM problems.
Improved aggregates do not mean preservation of every previously correct answer.

Source-recipe confounds remain explicit. FineWeb-8 has eight web shards and a
single-source packing stream; both mixtures have four web shards and opt-in
source-homogeneous packed rows. The comparisons are complete **data-recipe**
comparisons, not a proof that FineMath alone caused all gains. Between mixtures,
web exposure increases, math exposure decreases, code is added, and total compute
increases about 2.65%. The code model's higher score cannot be assigned solely to
CodeParrot or described as exactly iso-FLOP. SFT follows the same procedure but
loads different parent optimizer states.

## Selected checkpoints and integrity

- Web/math: source commit `66a9f3a96ca596c50d44f67065931c85d127f521`, parent
  pretraining step 5040, selected final SFT step **85**, SHA256
  `1bd43da21a1b512033d219b75ecffb999c44cddfd1a0dc84210cb7702bd6e9a7`.
- Web/math/code: source commit `d0a7b3eb730c0df48bee80412aacfe1a87ded230`, parent
  pretraining step 5176, selected final SFT step **85**, SHA256
  `0206b204921458c690d09892b859c33a9582be17598062493db7203203adc778`.

Both retain d12/width768/full-L/context1024/vocab32768 architecture, global batch
512, microbatch32, one L40S, BF16, Muon/AdamW and SDPA fallback. SFT arguments
match baseline except the predeclared parent pretraining step; it runs 85 updates
and loads the recorded parent optimizer. Fixed tokenizer SHA256:
`a0ad5a347ebb10977544a8249fa345f9814c0048dc2f6a708f8d7eed60c696db`.

Mechanical checks re-audited all 638 IDs/counts/scores; retained artifact and raw
log/output hashes; all protected source, GPT and suite hashes against baseline;
model geometry/batches; tokenizer and every ledger data fingerprint; shared input
inventory hashes and archive locators; exact source allocation and total budgets.
The runners sealed/verified full archives. This review does not claim an
independent scientific sign-off or rehash model binaries locally.

Raw archives:

```text
/scratch/vagrawal/cs433-llm/archives/20261201-vagrawal-webmath-01-data-a02
/scratch/vagrawal/cs433-llm/archives/20261201-vagrawal-webmathcode-01-data-a02
```

Training dashboards:

- [Web + Math](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-llm/runs/fs996d6j)
- [Web + Math + Code](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-llm/runs/hzabzwev)

## Interpretation and next decisions

Task-relevant data recipes are promising at approximately the same ~70% budget:
the observed gains over pure FineWeb scaling are larger and improve every subset.
The pure-web comparison itself still has no established repeatable compute benefit;
these results do not retroactively change that conclusion.

Preserve both math-heavy and code-heavy candidates. A focused SFT/error study can
use fixed parent checkpoints to investigate the persistent MBPP failures. For a
next data experiment intended to isolate the code allocation, replace some math
with code while holding web exposure and total compute fixed; the present two
mixtures do not isolate that effect. Confirm promising gains with training
replicates before making a robust winner claim. No additional training is
submitted by this report.

Reproduce the audit from the corresponding immutable archives:

```bash
python -m scripts.report_mixture_results \
  --baseline-inputs <baseline-archive> \
  --fineweb8-inputs <fineweb8-archive> \
  --webmath-inputs <webmath-archive> \
  --webmathcode-inputs <webmathcode-archive> \
  --out <fresh-output-directory>
```
