# Prefill accounting correction validation

Source: `344f001`. Kuma job **5139186**, `cs-433` / `l40s` / `academic`,
using the pinned GPU environment. The official checker runs its model on CPU.

Both d4/256 and d12/1024 official checks pass at the unchanged default 5%
tolerance. Each prints 0.00% relative error for training, prefill and decode.
The full baseline prefill count is 2.6414e11 FLOPs, matching the measurement;
previously 2.4483e11 versus 2.6414e11 (-7.31%).

See [small check](flops-small.log), [baseline check](flops-baseline.log), and
[copy hashes and observation time](evidence.json). These stage logs were copied
after completion while the end-to-end smoke was still running. They do not
constitute a sealed full-attempt archive or a scientific quality result.

Only `GPT.estimate_prefill_flops` changed in the model (AST comparison).
Training and decode estimators, forward computation and all protected files
remain unchanged. The correction uses the dense full-attention convention of
the official math-backend checker. Sliding-window/kernel-specific accounting
still has the checker’s documented limitations; this study uses full attention.

The 24 recorder/cluster workflow tests passed locally and on Kuma. A recipe
regression confirms all baseline-04 stage arguments, input hashes and checkpoint
selection are identical to baseline-03. The prior preparation source hashes
also match the current data/tokenizer pipeline and validation files.

The end-to-end smoke and baseline have separate status records. Infrastructure
validation provides no evidence of improved model quality. Independent review
remains pending.
