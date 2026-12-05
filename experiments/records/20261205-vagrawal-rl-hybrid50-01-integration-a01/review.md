# hybrid50 final — executed, awaiting independent review

Job5210495 COMPLETED/0:0 in6525s (1.812500GPUh),cs-433/l40s/
academic,oneGPU8CPU. All6 recorder stages exit0; source96735a5. Original selected
final RL1135, raw SHA256`eed87f928eb7ecea48cc8b02d8c31a3914ad6f382ef67c438bf3ff41d38bd9ae`. Exact controlSFT768 parent and full
random-init base5176/SFT768 prefix retained; native fixed fresh RL optimizer,
no optimizer shards saved by the fixed stage. Original d12/768/context1024,
fixed tokenizer/native sources/data/rewards/sampling/optimizer/LR unchanged.
Final token budgets exhausted, actual cumulative nominal budget and data
fingerprints pass. Per-stage terms/token counts in selected_checkpoint.json.

Official full638,oneGPU,batch256,greedy1/max512,original solver/prompts/tests:
{'code/mbpp_easy': 2, 'code/python_math': 134, 'math/arithmetic': 16, 'math/gsm8k_easy': 49}. Overall27.63278388%; cumulative
82.14887520%B,C_data0. Conditional paired
95% interval for change vs control: [-7.990158948194663, -1.0566391941392004]pp.
No training replicates/multiplicity adjustment; no new evaluation in this audit.
The large final performance loss is measured, not a scheduler failure. The
requested intermediate checkpoint study does not replace this original final.

Archive anchors, compact indexed files, raw outputs/logs and selected raw
weight/index identity reconcile. Actual binary weights verified on Kuma, not
downloaded locally; completed read-only probes confirm finite weights and final decoder replay with zero output/correctness drift across638 problems.
Scratch is temporary user-approved storage, not a durable backup. Independent
scientific sign-off pending. [Diagnostic plan](../../analysis/20261205-rl-collapse/plan.md).

Completed [collapse diagnostics](../../analysis/20261205-rl-collapse/report.md):
all imported weight/meta identities and full parent ledger prefix reconcile;
all10 weight sets finite. Original final score/selection unchanged. Independent
scientific review remains pending.
