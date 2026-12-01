# Scaling-law and bottleneck audit, 2026-12-01

Owner: vagrawal (data). Analysis of completed baseline-04 and FineWeb-8, using
sealed-record metadata, all logged training steps, loss evaluations and saved
answers. Scientific independent review pending. This analysis starts no jobs and
changes no training settings. The scope is the two completed web-only runs;
results from the active domain mixtures are not assumed.

**Assessment:** better math/code performance remains plausible at this scale.
The observations are compatible with diminishing-return language-model scaling,
but do not validate a Chinchilla frontier or establish a parameter-capacity ceiling.
The strongest immediate investigation is task-relevant data and SFT transfer,
followed by controlled optimization/model-size comparisons if needed. A low
score or 24 tokens per repository scaling parameter is insufficient to diagnose
capacity saturation.

## Measured and reconstructed quantities

| Quantity | Baseline-04 | FineWeb-8 |
| --- | ---: | ---: |
| Transformer | 12 layers, width 768, 6 heads | identical |
| Total parameters | 286,261,730 | identical |
| Transformer matrices | 84,935,088 | identical |
| LM output head | 25,165,824 | identical |
| Repository scaling count: matrices + head | **110,100,912** | identical |
| Input embeddings | 25,165,824 | identical |
| Value-residual embeddings | **150,994,944** | identical |
| Context | 1024 | 1024 |
| Processed pretraining positions | **1,321,205,760** | **2,642,411,520** |
| Positions / repository scaling parameter | **12.000** | **24.000** |
| Positions / total parameter | **4.615** | **9.231** |
| Global batch | 512 sequences / **524,288 positions** | identical |
| Microbatch / accumulation / GPUs | 32 sequences / 16 / 1 | identical |
| Pretraining optimizer updates | **2520** | **5040** |
| FLOPs / pretraining position | 773,851,824 | identical |
| Pretraining FLOPs | 1.022417487e18 | 2.044834975e18 |
| SFT steps / padded compute positions | 85 / 44,564,480 | identical |
| SFT FLOPs | 3.448630413e16 | identical |
| Total training / fraction of budget | 1.056903791e18 / 35.2301% | 2.079321279e18 / 69.3107% |
| Last smoothed pretraining CE, nats/token | 3.150495 | 3.084721 |
| Final held-out web loss, bits/byte | **1.015591** | **0.987182** |
| SFT validation bpb, before -> after | 0.8555 -> **0.433676** | 0.8059 -> **0.419124** |
| Final smoothed SFT CE, nats/active target | 1.215594 | 1.166352 |
| SFT dashboard diagnostic, 400 problems | **6.37%** | **7.41%** |
| Official final score, all 638 problems | **5.9651%** | **8.3707%** |
| Median pretraining positions/sec, after first 10 steps | 152,586.5 | 157,534.5 |
| Median reported BF16 MFU | 32.62% | 33.68% |
| Peak logged pretraining memory | 15,885.52 MiB | 15,887.02 MiB |
| Pretraining stage elapsed, including its evaluation/checkpoints | 150.80 min | 290.33 min |

Counts and ratios use actual completed updates, not downloaded corpus size. The
reader encoded counters are 2.00562B and 4.01261B tokens; those include tokens not
necessarily used in an update because of cropping, buffered documents and
prefetch. They must not replace the trained-position counts in a compute plan.
Both runs stayed in source epoch 1; repeated-data saturation is not observed.

All logged step losses are finite and every expected step appears. Both use
BF16, Muon/AdamW and the PyTorch SDPA fallback on one L40S. Lower MFU affects
wall-clock efficiency; it does not itself identify a statistical-training failure.
Training CE is an EMA of the last microbatch loss, not the global-batch average.
It is in different units from bpb, so their numeric difference is not a train/val
generalization gap. SFT masks prompts/tools/padding; 44.56M compute positions are
not 44.56M supervised assistant tokens. Their actual number was not logged.

The 400-problem SFT dashboard and full 638-problem scores are different problem
sets for the same final checkpoint. They are diagnostics and official evaluation,
respectively, not independent training replicates or evidence of random scoring.

## What Chinchilla predicts and what we can test

The empirical loss model is `L(N,D) = E + A/N^alpha + B/D^beta`. Its allocation
result scales model size and token exposure approximately equally as compute
grows. This concerns language-model loss; it is not an equation predicting our
strict-answer task accuracy. [Hoffmann et al., 2022, sections 3 and D](https://arxiv.org/html/2203.15556v1).
The common ~20 tokens/parameter guide describes a compute allocation, not a
point beyond which a fixed model stops improving. [Power Lines, section 4.1](https://arxiv.org/html/2505.13738v2).

Our web bpb declined **2.7973%** after doubling pretraining compute. The original
parametric fit has beta about 0.28: doubling D multiplies only its data-dependent
term by `2^-0.28 = 0.824`, not the entire loss. Constant entropy/model terms remain.
A small decrease in total bpb is therefore compatible with that form.
[Hoffmann et al., appendix D.2](https://arxiv.org/html/2203.15556v1).

The gross two-point exponent here is only ~0.041, computed from total bpb. It
cannot be compared directly with the data-component exponent. Two endpoints at
one N cannot identify E, the finite-model term and a data exponent separately.
Intermediate checkpoints are correlated optimization trajectories with different
LR phases, not independent, fully annealed data-budget experiments. We cannot
fit or test a local compute-optimal model-size frontier from these runs.

**Parameter convention is material.** Original Chinchilla counted embeddings;
its appendix notes their small relative contribution for large models.
[Hoffmann et al., appendix F](https://arxiv.org/html/2203.15556v1).
Here input + value embedding tables are **176.16M / 286.26M =61.54%** of parameters,
not a small correction. These are real learned parameters but cheap lookups rather
than dense per-token matrix multiplies. The repository's 110.10M convention is a
model-family heuristic; it is not the paper's full parameter convention.

Thus 24 is near the order of the 20 guide under the repository convention, while
9.23 is much lower under the total convention. Neither number establishes a
calibrated optimum for this architecture, optimizer and tokenizer. One must not
switch denominators to argue either that the model is exhausted or that it needs
another 2x tokens. The starter's claimed 12N horizon is also a heuristic, not a
locally measured frontier.

Likewise, literal `6 * total_parameters * D` overcounts this architecture's cheap
embedding lookups relative to its official compute definition. The executable
formula is `F_token = 6 * 110100936 + 113246208 =773851824`: dense matmul weights
plus attention. The validated ledger, not a naive substitution into 6ND, governs
our budget.

## Loss trajectories show diminishing returns, not a detected plateau

![Held-out web loss and reconstructed learning-rate schedules](loss_and_schedule.png)

The web holdout Parquet content SHA256 is identical across the runs, so the bpb
comparison is valid. FineWeb-8 loss continues falling:

- step 4000: **1.016884**;
- step 4500: **1.000436**;
- step 4750: **0.993495**;
- step 5000: **0.987814**;
- step 5040: **0.987182**.

There is no observed worsening held-out loss, source wraparound or numerical
failure. This rules out none of the possible optimization limitations, but does
not support a hard convergence ceiling. It also does not establish that this N
would beat another N at equal compute: compute-optimal allocation and convergence
are different questions.

At the same architecture, filling the remaining nominal budget after unchanged
baseline SFT permits at most ~**3.832B total pretraining positions**, only ~45%
above the present 2.642B. This is budget arithmetic, not a recommended new run or
a forecast of accuracy/loss. Any larger unique corpus and additional stage would
need its own recorded design and lineage.

## Batch size, learning rates and regularization

**Actual effective batch:** `32 *16 *1 *1024 =524288` positions/update. Increasing
gradient accumulation changes the effective batch; changing microbatch alone at
fixed global batch chiefly changes execution, with possible numerical differences.

We have no gradient-noise-scale measurement or controlled batch sweep, so cannot
place 524k relative to the useful-batch limit. Such limits are empirically related
to gradient noise. [McCandlish et al., 2018](https://arxiv.org/abs/1812.06162).
Power Lines reports a tuned `B_opt` dependence approximately proportional to
`D^0.383`, with sensitivity to weight decay; transferring its constants to our
Muon architecture is unvalidated. [Bergsma et al., 2025](https://arxiv.org/html/2505.13738v2).

Even using that exponent only as a relative heuristic, 2x exposure suggests
**1.304x batch**, not 2x: 524k ->684k positions. The repository's nearest-power-of-two
rounding would still return 524k. Therefore the unchanged batch is not by itself
evidence that we trained incorrectly. Neither halving nor doubling it has a
measured advantage here.

**Actual schedule:** both use 40 warmup updates; linear warmdown occupies the
last 65% of the chosen horizon, ending at multiplier 0.05. Warmdown begins at
step **882 vs 1764**. At step 2500, the multiplier is **0.0616 vs 0.7866**. Hence
FineWeb-8 bpb 1.074910 at step 2500 versus baseline 1.016124 is confounded by the
much higher LR; it is not evidence that the larger corpus is worse. At their own
final endpoints, each run has annealed. Correct schedule length matters to scaling
comparisons. [Hoffmann et al., appendix B](https://arxiv.org/html/2203.15556v1).

Peak base LRs stay embedding .3, output head .008, matrix .02 and scalar .5, with
parameter-group multipliers defined in GPT.setup_optimizer. Muon momentum warms
for 400 updates, then falls in warmdown; matrix weight decay starts at .28 and
cosine-decays. AdamW groups have separate decay settings. The flags do not mean
all groups use the same LR or decay.

**A concrete tuning caveat:** `base_train.py` computes nominal `target_tokens =
12 * scaling_parameters` for its batch/weight-decay heuristics even when actual
`--num-iterations` is doubled. Here that leaves .28 unchanged. This intentionally
preserves the baseline recipe but does not establish its optimality at 24N.
AdamW literature motivates tuning decay jointly with data, LR and batch;
applicability to Muon needs measurement. [Wang & Aitchison, 2025](https://arxiv.org/abs/2405.13698).
This is a hypothesis for a pretraining-track ablation, not a diagnosed cause and
not a reason to halve weight decay without testing. SFT uses the same procedure
and restores parent optimizer state; its moments necessarily differ. The source
loads optimizer groups before restoring fresh LRs, so the log's phrase “momentum
buffers only” should not be interpreted as proof that every inherited optimizer
field is identical across parents.

## Why math/code accuracy may lag improved web modeling

The two official endpoint scores are 5.965% and 8.371%; the latter remains within
the README's baseline examples of 5.95% and 8.87%. Thus repeatable downstream
benefit remains inconclusive, even though these checkpoints' language losses
improved. The paired problem bootstrap excludes training-run variability.

Both models pretrained only on generic FineWeb. The loss objective averages
next-token behavior over that corpus; our test requires exact arithmetic and
correct executable functions. Data quality/makeup can change transfer at fixed
scale; this is experimentally demonstrated for web curation in
[the FineWeb paper](https://arxiv.org/abs/2406.17557), not a guarantee that our chosen
mixtures will work. The running math/code mixtures address this question more
directly than more generic web tokens.

SFT validation loss improves in both runs and is lower after FineWeb-8. However,
we have only initial/final SFT bpb, one 400-item endpoint diagnostic, and one full
638-item endpoint. We cannot tell whether task performance peaked at step 25,
50, 75 or 85, whether more SFT is beneficial, or whether the bottleneck is base
knowledge, transfer, optimization, runtime errors or function semantics.

The fixed SFT mixture contains **98,968 conversation exposures**: GSM8K 7100x4,
MBPP **446 unique training rows x8**, TinyGSM 21000x1, SmolTalk 46000x1. These are
row counts, not assistant-token shares. More repetitions do not add unique MBPP
problems. The loader truncates each conversation to at most 1025 tokens before
packing; truncation frequency, assistant-label counts and padding density were
not logged. These are concrete quantities to audit rather than assume harmless.

MBPP is not explained by syntax alone: baseline has 58/91 syntactically valid
outputs, 56 with the expected top-level function name; FineWeb-8 has **69/91 valid,
65 with the expected name**, yet both score zero. Correct signatures, runtime
behavior and semantics remain unresolved; raw reasoning/fences cannot be
reconstructed from normalized outputs. This does not prove capacity exhaustion.

## Recommended decision sequence

1. **Complete current domain mixtures.** Compare their official task breakdowns,
   all source epochs/compute and SFT losses. Disclose the different source pools
   and ~71.15% budget of the code mixture. Do not compare mixed-domain bpb directly
   with web bpb without a common diagnostic holdout.
2. **Prioritize SFT diagnosis with the post-training collaborator.** Evaluate saved
   SFT steps using unchanged official scoring as a separately recorded diagnostic;
   retain the original final-step selection. Inspect saved task failures and
   measure supervised-token, padding and truncation shares on training data.
   A zero/early-SFT diagnostic needs a formatting/knowledge interpretation caveat.
3. **Then controlled SFT ablations from a fixed parent.** Data mix, allowed catalog
   coverage and training length are candidates, one declared change at a time.
   A baseline-length SFT costs 3.45e16 FLOPs (~1.15% of B), far less than another
   full pretraining run. More SFT can also overfit; measure it. The SFT owner must
   record the exact parent checkpoint and inherited optimizer state.
4. **Test the frontier only if needed.** A pretraining-owner study must bracket
   current model size at fixed actual pretraining compute with sufficient unique
   data, matched holdout, declared optimizer scaling and complete SFT accounting.
   Two different D values at one N do not locate a frontier. Batch/decay tuning
   similarly needs controlled trials or noise-scale measurement, not guesses.
5. **RL is a separate later integration study.** Check whether the SFT policy can
   obtain training-task rewards, use only the fixed allowed implementation and
   charge its full parent lineage. No inference-time prompt/solver change or
   generated training text is suggested.

This prioritizes domain transfer and cheaper post-training tests because current
results have not demonstrated a return on additional pure-web compute, **not
because we have proved pretraining or model-size scaling has stopped working**.
All recommendations remain designs; this audit submits no jobs and modifies no
active checkouts.

## Evidence and reproduction

[Metrics JSON](metrics.json) captures counts, ratios, throughput/MFU, memory,
all web loss evaluations, reconstructed schedule settings, budget terms, static
MBPP checks and missing measurements. Source logs/outputs are hash-checked against
each sealed artifact index and all 638 counts/accuracies are re-audited.
[Baseline report](../20261201-baseline04/report.md) and
[FineWeb-8 comparison](../20261201-fineweb8/report.md) retain checkpoint identities,
lineage, suite fingerprints and archive locators. External coefficients are
illustrative, not fitted local parameters. Protected files and model weights are
unchanged.

Reproduce with:

```bash
MPLCONFIGDIR=/tmp/cs433-matplotlib python -m scripts.audit_scaling \
  --baseline-inputs <baseline-archive> \
  --fineweb-inputs <fineweb8-archive> \
  --out <fresh-analysis-directory>
```

Use the original immutable archives as inputs; the report does not require
training or a GPU. The graph was rendered and visually inspected. This is a
mechanical/descriptive audit, awaiting independent scientific review.
