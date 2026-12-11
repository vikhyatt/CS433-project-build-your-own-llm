# Campaign 3 Phase A: Arithmetic tool use, MBPP failures and tool supervision (2026-12-10)

Owner `achkrou`. Branch `sft/arith-tool-achkrou`. Status: **awaiting independent scientific review**.
This is read-only CPU analysis of saved evidence: no GPU job, no training and no new model outputs.

- Script: [`scripts/arith_tool_diagnostics.py`](../../../scripts/arith_tool_diagnostics.py).
- Full numbers: [`diagnostics.json`](diagnostics.json), which also records the SHA256 of every input file.

## Inputs

**Runs: nine 768-step SFT runs from `20261201-vagrawal-webmathcode-01-data-a02` step 5176**
- The three control-mixture runs:
  - control `20261203-vagrawal-coverage768-01-sft-a01`, 32.15%;
  - order-smol0999, 32.17%;
  - order-tiny0999, 30.64%.
- Six reduced mixtures: smoltalk09, tiny070, tiny070-smol080, meta050, tiny080-smol090 and tiny085-smol095.
- The source is each run's `metrics/final_outputs.jsonl`. For math, the official solver keeps only `#### <extracted>`,
  so tool calls cannot be seen in these files.

**Raw generations: the control only**
- File: `control768_raw.jsonl` from vagrawal's `20261205-vagrawal-trajectories-01-diagnostic-a01`.
- It is a greedy, official-setting replay of all 638 problems, with completion token IDs. The team report says that
  replay matches the original outputs and correctness on every item.
- No raw generations exist for the other eight runs. Getting them would need a GPU replay.

**Other inputs**
- The official validation suite, `data/val`, used for reference answers and tests only. It is never used for training.
- The tokenizer special-token IDs.
- The prepared SFT sources that the control packed, with the control's native 768-step packing counts from the
  self-test in `20261210-achkrou-mixture-screen-04-a02`.

## A3. Evaluation protocol (from the code, not from documents)

- **The tool is available on every subset, Arithmetic included.**
  - The official solver (`solvers/default.py`) calls `MeteredLM.generate_many`, which runs `nanochat/engine.py`.
  - The engine's state machine works like this: when the model emits `<|python_start|>` … `<|python_end|>` (token
    IDs 32764/32765), the expression is passed to `use_calculator`. A non-`None` result is forced back as
    `<|output_start|>` result `<|output_end|>` (32766/32767).
  - The calculator accepts digits, `+-*/.()` and spaces, plus a narrow set of string operations such as `.count()`.
    `**` is refused.
  - Nothing in the prompt mentions the tool. `render_math_question` is just `question.strip()`, e.g.
    `What is 90 times 37?`.
- **Decoding is greedy.** `OFFICIAL_CONFIG` in `scripts/evaluate.py` sets 1 sample, temperature 0.0, top_k 50 (no
  effect at temperature 0), up to 512 new tokens, and `math_aggregation="first"`.
  - Per-item seeds (`item_seed(id)`) exist but do not matter under greedy decoding.
  - Extra evaluations with different seeds would therefore give identical outputs. Phase C's "3 extra seeded
    evaluations" would add no information.
- **How the answer is extracted.** `tasks/eval_suite.extract_math_answer` takes, in order of preference:
  1. the number after the last `####`;
  2. else the number after the last `answer is`;
  3. else the number in the last `\boxed{}`;
  4. else the last number in the text.

  The comparison is `math_answers_match`, a numeric match with relative tolerance 1e-6.
- **Scoring.** The final score is 0.5·mean(math subsets) + 0.5·mean(code subsets), which equals the equal-weight
  mean of the four subsets.

## A1. Arithmetic failure analysis

**Tool calls (control raw replay).** Across all 638 problems, the counts of `<|python_start|>`, `<|python_end|>` and
`<|output_start|>` are all 0. Python Math's 67% comes from writing a `solution()` program that the grader runs,
not from the calculator.

| Subset | Tool open / closed / output | Contains `####` | Stopped at the 512-token cap | Wrong, but the reference value appears in the text |
|---|---|---:|---:|---:|
| Arithmetic (200) | 0 / 0 / 0 | 0 | 6 | 3 |
| GSM8K Easy (147) | 0 / 0 / 0 | 131 | 3 | 18 |
| Python Math (200) | 0 / 0 / 0 | — | 1 | — |
| MBPP Easy (91) | 0 / 0 / 0 | — | 5 | — |

**What the answers look like.** Arithmetic answers are short prose that compute directly, with no `####`. For
example, for `arithmetic/2dm-1411` the model writes "90 * 37 = 3690", while the reference is 3330. The last number in
the text is extracted.

**Failure classes on Arithmetic, all nine runs.** Classes are derived from the saved output. "Truncated" means the
completion used 512 or more new tokens.

| Run | Correct | Numerically wrong | Truncated, then wrong | Wrong sign | No number |
|---|---:|---:|---:|---:|---:|
| control | 28 | 166 | 6 | 0 | 0 |
| order-smol0999 | 27 | 157 | 16 | 0 | 0 |
| order-tiny0999 | 29 | 166 | 5 | 0 | 0 |
| smoltalk09 | 29 | 159 | 12 | 0 | 0 |
| tiny070 | 20 | 177 | 3 | 0 | 0 |
| tiny070-smol080 | 37 | 154 | 8 | 1 | 0 |
| meta050 | 15 | 178 | 7 | 0 | 0 |
| tiny080-smol090 | 30 | 163 | 6 | 1 | 0 |
| tiny085-smol095 | 24 | 162 | 13 | 0 | 1 |

**Accuracy by operation and operand size.** These are the GPT-3 arithmetic battery IDs: 2dm, 2da, 2ds, 3da, 3ds and
1dc. The pooled column covers all nine runs.

| Bin | n per run | Control correct | Pooled accuracy |
|---|---:|---:|---:|
| 1-digit composite, e.g. `(6 * 4) * 9` | 13 | 6 | 33.3% |
| 2-digit multiply | 43 | 9 | 24.8% |
| 2-digit subtract | 37 | 6 | 16.2% |
| 2-digit add | 39 | 6 | 12.0% |
| 3-digit add | 35 | 1 | 1.6% |
| 3-digit subtract | 33 | 0 | 1.0% |

**Observations**
- The model never uses the calculator on Arithmetic, or on GSM8K Easy either.
- Almost all Arithmetic losses are wrong mental computation.
- Formatting and extraction explain at most 3 of 172 control failures.
- Truncation explains 3–16 per run.
- 3-digit addition and subtraction are essentially never right.

**External evidence.** amoussi reported 179/200 on Arithmetic when the calculator call is forced. That is personal
exploration on another branch and unreviewed. If it holds, the calculator path computes correctly once entered. But
the official solver and prompt cannot be changed (README §5.6), so the model itself would have to choose the tool.

## A2. MBPP Easy failure analysis

**Method.**
- Static classes come from the saved extracted program. Truncation can only be detected for the control, which has
  raw text.
- Programs that compile were re-run once against the hidden test in the official sandbox (`execute_code`, 20 s,
  2 GiB), to separate assert failures from runtime errors.
- No re-run passed, so the official correctness labels are reproduced.

| Run | Correct | Failed asserts | Runtime error | Syntax error | Arity mismatch vs visible test | Wrong function name | Truncated block | Timeout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| control | 13 | 57 | 8 | 1 | 7 | 0 | 5 | 0 |
| order-smol0999 | 9 | 59 | 14 | 4 | 4 | 1 | n/a | 0 |
| order-tiny0999 | 11 | 61 | 8 | 3 | 8 | 0 | n/a | 0 |
| smoltalk09 | 9 | 57 | 13 | 8 | 4 | 0 | n/a | 0 |
| tiny070 | 8 | 58 | 14 | 5 | 5 | 1 | n/a | 0 |
| tiny070-smol080 | 5 | 56 | 12 | 12 | 5 | 1 | n/a | 0 |
| meta050 | 13 | 54 | 11 | 9 | 3 | 0 | n/a | 1 |
| tiny080-smol090 | 14 | 53 | 12 | 8 | 4 | 0 | n/a | 0 |
| tiny085-smol095 | 6 | 57 | 16 | 9 | 2 | 1 | n/a | 0 |

Runtime errors are mostly `TypeError`, with some `IndexError`, `KeyError` and `AttributeError`.

**Format-fixable share.** For the control, syntax + arity + name + truncation is 13 of 78 failures (17%). Across runs
it is 9–18 failures, about 11–21%. Most failures (65–73 per run, assert failures plus runtime errors) are wrong
program logic. **A format-only MBPP fix is not supported** (later candidate 3).

## A4. Tool-call supervision in the training data

Tool calls are counted as assistant parts of type `python`.
- Supervised tool tokens are `<|python_start|>` + expression + `<|python_end|>`.
- Calculator outputs are masked. vagrawal's 2026-12-05 audit confirms that masking.

| Source | Conversations | With a tool call | Tool calls | Supervised tool tokens (per pass) | Packed in control (estimate) | Share of control's 293.31M supervised tokens |
|---|---:|---:|---:|---:|---:|---:|
| GSM8K | 7,100 | 7,009 | 22,554 | 132,395 | ≈179.8k (9,643 presentations) | **≈0.061%** |
| MBPP | 446 | 0 | 0 | 0 | 0 | 0 |
| TinyGSM | 679,132 | 0 | 0 | 0 | 0 | 0 |
| MetaMathQA | 233,209 | 0 | 0 | 0 | 0 | 0 |
| Magicoder | 37,784 | 0 | 0 | 0 | 0 | 0 |
| SmolTalk | 459,707 | 0 | 0 | 0 | 0 | 0 |

**How the packed estimate is made.** The per-pass count is scaled by the control's 9,643 GSM8K presentations over
7,100 rows. GSM8K is 0.343% of supervised tokens, and about 18% of GSM8K's supervised tokens are inside tool calls.

**GSM8K is the only catalog source with native tool calls.** `prepare_data` exposes only `GSM8K(subset="main",
split="train")`.

**Observation.** Tool-call supervision is about 0.06% of supervised tokens. All of it is in word-problem context;
none is in the bare "What is A op B?" form that Arithmetic uses.

## A5. Gate result

1. **The hypothesis survives A3.** The tool is available at inference, and the model never uses it: 0/638 calls in
   the control. Arithmetic losses are wrong computation, not extraction.
2. **Phase B as specified is not allowed by the project rules.**
   - README §8.3: "No synthetic data of your own. You may not create new training text, by a program or by a model:
     no generated problems (e.g. templated arithmetic) …". The PDF is binding and takes precedence.
   - AGENTS.md: "Do not … generate training text".
   - vagrawal's diagnostic report: "Do not … create arithmetic training text".

   This goes beyond the team's "all six sources" convention. A seeded arithmetic generator is exactly the
   forbidden case, and neither the user nor the team can authorize it. Phase B was not started.
3. **Rule-compliant directions** (each needs the user's decision):
   - (a) **Repeat GSM8K beyond 2 copies.** This is the only catalog tool-call source, and §8.2 allows repeating and
     reweighting. It needs a declared, audited repetition plan, because the team's coverage policy caps GSM8K at 2
     copies. Expected effect: it may raise tool use on word problems. Transfer to bare arithmetic is uncertain,
     since there is no bare-expression tool data.
   - (b) **Select or filter catalog rows** whose answers do short explicit arithmetic. This would not add tool calls.
   - (c) **Change the SFT objective,** e.g. extra loss weight on GSM8K tool-call spans. This is an SFT-procedure
     change, not data.
4. **Phase C seed replicates are not needed.** Greedy decoding is deterministic per checkpoint.
5. **The MBPP format fix (later candidate 3) is not supported.** Only about 17% of control failures are
   format-related.

## Limitations

- Tool-call and truncation evidence from raw text exists only for the control. For the other runs, tool use is
  inferred as unknown, not as zero.
- The truncation class uses metered new tokens of 512 or more.
- The "reference value appears in text" check is a loose upper bound on extraction losses.
- MBPP classes are heuristic. The arity check uses the first visible test only.
- Packed tool tokens are an estimate from per-pass counts and presentation ratios, not exact native packing
  positions.
- amoussi's forced-call result is unreviewed external evidence.

---

# Phase B′: rule check, tool-call supervision audit and optional loss weighting (2026-12-10)

Status: **awaiting independent scientific review**. CPU work only: no Slurm job was submitted.

**The synthetic-arithmetic plan (old Phase B) is cancelled.** README §8.3 and handout §7.3 forbid generated
training text, and the handout FAQ says so directly. No arithmetic training text was created.

## Step 1: rule check

The handout PDF text was extracted with the Python standard library, because no PDF tool was installed and
downloading one was not permitted. Page numbers are the PDF's printed page numbers.

**1. Changing the SFT loss or procedure.** Not forbidden, and not explicitly listed.
- Handout §7.7 (p. 11) lists the files that must stay fixed: "Default code scripts should be kept fixed. Do not
  modify the following files…". The list covers evaluation, the data pipeline and catalog, the tokenizer,
  `nanochat/optim.py` and the RL stage. `scripts/chat_sft.py` is not in it.
- Handout §7.5 (p. 11): "If you write new training code, use ledger_add_stage."
- README §7: "Everything else may be changed" and "If you write a new training loop, add its FLOPs with
  `train_flops(...)`".
- Handout §5.3.4 (p. 8), "What you can change", lists only the chat_sft flags (mixture, length, batch, LRs,
  optimizer state, checkpoints). Loss weighting is not mentioned.
- Handout §7 (p. 11): "When in doubt, ask on the course forum before doing it."
- Assessment: allowed, as a change to a non-fixed training script. The FLOPs and ledger are unchanged, because
  the per-token weights add no model FLOPs.

**2. Repeating a catalog source beyond the team's cap.** Allowed by the course.
- Handout §7.2 (p. 11): "You may select, filter, deduplicate, repeat, reweight and mix datasets in any way."
- README §8.2 says the same. The handout FAQ (p. 14): "You may only select from the catalog: which datasets,
  which documents, how much of each, and in what order."
- The two-copy cap is the team's own coverage policy (AGENTS.md, user requirement of 2026-12-03). Going beyond it
  needs "a declared, audited plan".

**3. Using a teammate's checkpoint as the SFT parent.** Allowed within the team.
- Handout §7.1 (p. 11): "All model weights start from random initialization. You may not use pretrained weights
  in any form (initialization, distillation from logits, merging)." This refers to weights from outside the
  project. amoussi's PT10-F1 base starts from random init (`init_from: null` in its ledger).
- AGENTS.md: "Reusing a team checkpoint is allowed only with its complete recorded lineage."
- The final submission runner must rebuild every ancestor from scratch (handout §5.4, AGENTS.md), so PT10-F1's
  data filter and pretraining code would become part of it.

**4. Other team context.** AGENTS.md's 2026-12-05 entry ("Do not modify targets, add loss weights or submit a
calculator-data intervention") applied only to that authorization. vagrawal's research report lists "a bounded
source-weight or SFT-objective intervention" as a possible next step, after first measuring loss on the call
spans.

## Step 2a: loss-mask audit (native loader)

Script: [`scripts/tool_mask_audit.py`](../../../scripts/tool_mask_audit.py). Output:
[`tool_mask_audit.json`](tool_mask_audit.json).

**Method**
- The script runs the unmodified `sft_data_generator_bos_bestfit` from `scripts/chat_sft.py` on the built
  `gsm8k_full` source, with the control lineage's data and tokenizer.
- It inspects the first consumed micro-batch: 32 rows × 1024 tokens, 575 tool calls.
- Targets are masked per conversation, and best-fit packing never splits a conversation. So a GSM8K
  conversation gets the same per-token targets whichever rows it is packed with. The full control-mixture replay
  needs a Slurm allocation and was not run.

**Result: no bug.**

| Check | Result |
|---|---|
| `<|python_start|>` supervised | 575 / 575 |
| Expression tokens supervised | 2,272 / 2,272 |
| `<|python_end|>` supervised | 575 / 575 |
| `<|output_start|>` / `<|output_end|>` masked | 575 / 575 each |
| Calculator-output tokens masked | 837 / 837 |
| The 3 tokens after `<|output_end|>` supervised | 1,725 / 1,725 |
| Unclosed calls | 0 |

- **Token IDs are identical.** Training uses 32764/32765/32766/32767. The engine detects the same IDs with
  `tokenizer.encode_special` (`nanochat/engine.py` lines 202 and 311, on the same tokenizer).
- **The format matches.** Example row: `3 + 2 = <|python_start|>3+2<|python_end|><|output_start|>5<|output_end|>5
  parts`. The call comes right after `" ="` and a separate bare-space token (ID 32).

**Decision point in generation.** In the control's raw greedy replay, Arithmetic answers contain `" ="` 447
times. In 446 of them the next token is that same bare space, exactly the context where GSM8K training continues
with `<|python_start|>`. The model then writes digits ("90 * 37 = 3690"). In the training data, this context is
followed by digits much more often:

| Source | `" = <number>"` occurrences per pass |
|---|---:|
| MetaMathQA | 921,036 |
| SmolTalk | 560,925 |
| TinyGSM | 1,762,207 (mostly code assignments) |
| GSM8K | 1,881 |

GSM8K has 22,554 calculator calls per pass, of which about 30k are packed in the control. So the working
explanation is **under-exposure, or more precisely competition**: the same context is far more often followed by
written-out numbers.

## Step 2b: model propensity

**Not run.** It needs forward passes of the 768-step checkpoint, which is model compute. AGENTS.md requires that
on Slurm, not a login node. Every Kuma partition is GPU-only, and the `academic` QOS requires one GPU per job (as
`sacctmgr` and `sinfo` show), so there is no GPU-free Slurm path. Following the instruction, I stopped rather
than submit a job.

**Existing evidence that covers part of 2b**
- **vagrawal's calculator-span audit** (job 5211768, teacher forcing on GSM8K reference text). For the control at
  step 768, P(`<|python_start|>`) at the reference call position averages 0.90 (top-1 95%) on 64 packed training
  rows and 0.85 (top-1 90%) on 373 held-out rows. P(`<|python_end|>`) is ≥ 0.99, and expression operators are
  about 0.99. The base model gives these about 0. **Inside GSM8K-style text the call is already highly
  probable.**
- **amoussi's greedy re-generations** (unreviewed). Arithmetic calculator use is 0/200 in every model tested,
  including PT12-W4 and PT12-W16 (4× and 16× loss weight on `<|python_start|>`) and PT13 (MetaMathQA removed).
  PT13 raised GSM8K calculator use to 52–88/147.

## Step 3: optional tool-call loss weight (implemented, not yet run)

**Code**
- `nanochat/sft_weights.py` (new): `tool_call_mask`, `tool_call_weights` and `weighted_sft_loss`.
- `scripts/chat_sft.py`: a new flag `--tool-call-weight`, default 1.0. (On `docs/report-achkrou` this flag lives in `scripts/chat_sft_ablation.py`; `scripts/chat_sft.py` is the control.)
  - With the default, the training step runs the original `loss = model(x, y)` line unchanged.
  - With any other value, it computes per-token cross-entropy (`loss_reduction='none'`) and applies the weights.
  - The logged `train_loss` stays the unweighted mean, so it is comparable with unweighted runs.
  - The packing generator is unchanged (its AST is identical, which a test checks), so the consumed data stream is
    identical.
- `scripts/sft_mixture_screen.py`: `admit` and `check` take an optional, repeatable `--sft-extra key=value`.
  - Admission accepts exactly the declared extra chat_sft flags, and the post-run check verifies them in the final
    checkpoint's `user_config`.
  - With no extra declared, behaviour and records are unchanged.
  - Fixed flags, the mixture and `output-tag`/`run` cannot be overridden.

**Weighted tokens.** The preregistered setting is **5.0** on supervised `<|python_start|>`, expression and
`<|python_end|>` targets. Calculator outputs stay masked, and every other supervised target keeps weight 1.0.

**Normalization.** loss = Σ(w·CE) / N_supervised, with the same denominator as the default mean, not Σw. The
reasons:
1. At w = 1 it equals the default loss.
2. Only the call tokens' gradients are scaled by 5. Every other token's gradient is unchanged.
3. Dividing by Σw would shrink all other gradients in call-dense micro-batches, which would tie the effective
   learning rate to data composition.

The overall loss scale rises by a factor of 1 + 4·0.061% ≈ 1.0025, which is negligible.

**Share of weighted tokens (estimate, control packing).**
- About 179.8k of 293.31M supervised targets get weight 5, i.e. 0.061%.
- Their share of the total loss weight is 5·179.8k / (293.31M + 4·179.8k) ≈ **0.31%**.
- The effective gradient share is much smaller, because these tokens' loss is already small in GSM8K context
  (P ≈ 0.85–0.99).
- An exact count needs the full native replay, a Slurm allocation; it can be added to the admission job.

**FLOPs are unchanged.** There is no extra model compute, and the ledger and budget terms are identical.

**Proof that the default is unchanged**

| Test | Result |
|---|---|
| `tests/test_sft_tool_weights.py` (8 tests: mask positions, values, two calls, last column, w = 1 equals the default mean loss, w = 5 normalization, default branch is the original call, loader AST unchanged) and `tests/test_sft_mixture_screen.py` | 18 tests pass |
| Tiny-model check on CPU: `model(x, y)` run twice | bit-identical |
| Weighted path at w = 1 vs `model(x, y)` | difference 0.0 |

**Side effect.** Six existing guard tests from earlier teammate studies now fail, because they pin
`scripts/chat_sft.py` to the control's SHA256:
- `test_research_diagnostics`, `test_rl_collapse`, `test_rl_study`, `test_sft_lr_calculator`, and two in
  `test_sft_followup`.

Those tests are unchanged and their studies' records stay valid. Any edit to chat_sft.py trips them.

**Not done (needs a Slurm job):** a fresh Stage A packing proof (`sft_mixture_screen.py screen`). The edit changes
the `scripts/chat_sft.py` and `scripts/sft_mixture_screen.py` hashes inside the proof identity, and there is no
CPU-only partition. Kuma smoke checks (`runs/kuma/smoke.sbatch`) also need a GPU job.

## Step 4: parent checkpoint

**Candidate: amoussi's PT10-F1 base.**
- Attempt `20261209-pretraining-pt10-f1-a01`, step 5176, d12, `window_pattern=L`.
- Code commit `60a525674c2f7335d96025a43afa324824febd59`, branch `origin/pretraining/pt08-depth-anneal`. Status
  `executed`; unreviewed personal exploration; W&B disabled (`run: dummy`).
- Location: `/scratch/amoussi/cs433-llm/attempts/20261209-pretraining-pt10-f1-a01/base/base_checkpoints/…`. This
  is scratch, in amoussi's directory, not durable storage.
- Pretraining mixture: fineweb 0.2 / finemath_rest 0.229 / finemath_calc 0.229 / codeparrot 0.343.
- Ledger: C_pretrain = 2.100013e18 FLOPs, `init_from: null` (random init).

Hashes, verified today:

| File | Recorder tree hash (matches the PT15-F1 recipe pin) | Raw SHA256 |
|---|---|---|
| `model_005176.pt` | `0b662a953dfd100c97cae39b52c0c5d3be86ea892bc7fe7179eff5c2fb6b9014` | `b0e9206e35e283cbe5c6540e56935475c7e8a4b8be9384ef418ac6cd54eff240` |
| `meta_005176.json` | `00c71803ddeedf2e7c5549504e020c0748d1adae1e3d640bca1ab28947b09a33` | `f3da2652874b0bc722c3a80baf8ec16d4997fd0478fd6585976862871bf3cef9` |
| `optim_005176_rank0.pt` | `196b8445c8326480f5abe7f06a0095fab9ee40626fc382c15a1f876eba0bd65a` | `20c083c0984f2b768cc75d59f6bfe2a3615f18d4f52a00995eda02ab3ba1221c` |

**Its SFT runs.** PT15-F1 scored **36.26%** (49/48/145/14) and PT15-F1r **36.62%** (56/52/142/11), mean
**36.44%**.
- Recipe `configs/experiments/20261210-pretraining-pt15-f1.json`, on amoussi's branch.
- chat_sft flags are identical to our control: mixture `2,2,1,1,1,1`, 768 steps, max_seq_len 1024, batch 512/32,
  LRs 0.3/0.008/0.02, init 0.8, warmup 0.0, warmdown 0.5, final 0.0, `load-optimizer=1`, eval-every 200,
  eval-tokens 5242880, `val-every 0`.
- Differences:
  1. `--save-every=-1` (control: 25). This is bookkeeping and doesn't affect training.
  2. `--run=dummy`: no W&B, which goes against the team's mandatory W&B rule.
  3. No packing-admission stage.
  4. The `data/sft` tree hash differs (`9ff7c530…` vs `d9c362e6…`), only because amoussi's tree holds extra
     sources. All six used sources have identical manifest fingerprints.
  5. The tokenizer tree hash is identical (`a0ad5a34…`).
- amoussi reports calculator use on these runs as Arithmetic 0/200 and GSM8K 1–4/147.

**FLOPs on this base**

| Configuration | Total FLOPs | Share of 3e18 |
|---|---:|---:|
| One SFT run: 2.100e18 + 3.116e17 | 2.4116e18 | 80.39% |
| 2-run average (base + 2 × SFT) | 2.7232e18 | 90.77% |

**Fallback: the control parent** `20261201-vagrawal-webmathcode-01-data-a02` step 5176 (2.100e18). It has three
control-mixture runs (32.15/32.17/30.64, mean 31.66), the existing admission tooling hard-codes it, and its
lineage is reviewed. Using PT10-F1 would also need `sft_mixture_screen.py` to accept a declared parent, since
FIXED_SFT and the execution check pin vagrawal's parent.

## Step 5: gate assessment

The preregistered run (5× on call tokens) is close to experiments already run by amoussi:

| Run | Weighting | Arithmetic tool calls | GSM8K easy tool calls | Score |
|---|---|---:|---:|---:|
| PT12-W4 | 4× on `<|python_start|>` | 0/200 | 4/147 | 32.00 |
| PT12-W16 | 16× on `<|python_start|>` | 0/200 | 7/147 | 34.81 |
| PT12-C | none (unweighted control) | — | 2/147 | 33.39 |
| PT13 (four runs) | none; MetaMathQA removed | 0/200 | 52–88/147 | 24.18–24.85 |

Forced first-token calls score 179/200 on Arithmetic.

Together with 2a and the teacher-forced evidence, the most likely outcome of a 5× run is the third preregistered
branch: Arithmetic tool calls stay near zero. Nothing is submitted until the user decides.
