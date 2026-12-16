# Submission handoff

Start with [SUBMISSION.md](../SUBMISSION.md) and the
[submission checklist](../SUBMISSION_CHECKLIST.md). The selected model is the
from-scratch RL441 rebuild:49.766811%,81.190291% of B. The report, result sources,
analysis and reproduction commands are in [report/README.md](report/README.md).

The reusable historical coverage-first SFT768 template is
[control_coverage768_v1.json](../configs/sft/control_coverage768_v1.json).
Render its parent identity with `python -m scripts.render_sft_control`; it is a
recorder stage, not a standalone full experiment. Final submission SFT uses all
six catalog sources with weights2:2:1:1:1:1, inherited optimizer, LR fraction0.8,
768 updates and the native schedule. Preserve original data, packing and lineage.
Historical studies must be replayed at their own recorded source commits.
No new training is authorized by this handoff.
