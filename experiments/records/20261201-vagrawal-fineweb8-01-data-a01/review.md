# FineWeb-8 review

Executed successfully; all 638 scores, retained hashes and mechanical lineage
checks passed. Independent scientific review pending; no sign-off claimed.

[Full comparison](../../analysis/20261201-fineweb8/report.md) records all four
counts/accuracies, family scores, stage FLOPs, selected SFT step 85/SHA, source
and optimizer/tokenizer invariants, paired-output changes, loss trends,
uncertainty and limitations. [Audit JSON](../../analysis/20261201-fineweb8/comparison_audit.json).

Final score 8.370748%, +2.405612 pp versus baseline-04. This changes corpus size
and training duration; it is not an equal-compute data-quality comparison.

Interpretation update: downstream benefit from doubling compute is inconclusive.
The 8.37% result falls within the README baseline examples (5.95%, 8.87%) at
35.2% of B. The paired problem bootstrap excludes training-run variability and
cannot establish a repeatable scaling gain. See the revised full comparison.
