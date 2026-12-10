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
