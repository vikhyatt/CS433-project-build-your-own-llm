# Submission checks

Run `python -m unittest discover -s tests` at the repository root. The local
`tests/__init__.py` prevents an unrelated installed tests package from shadowing
shared fixtures. Tests do no policy training.

The final recipe intentionally differs from the Dec3 SFT control in permitted
trainer/loader files. Five historical tests previously asserted that the current
checkout was still that older recipe. They now check both correct boundaries:
current sources match the independently recorded final submission identity, and
the unchanged historical admission function rejects them. No production gate,
control hash, source record or scientific claim is weakened. Historical studies
still require their original recorded source revision for execution.

The packing-validator fixture supplies the current trainer and observer hashes,
then explicitly checks rejection of stale trainer/observer hashes and changed
exposure. Its saved counts are a unit-test fixture, not a new packing proof.
Fresh GPU smoke is separate; see `SUBMISSION_CHECKLIST.md`.

`python -m scripts.verify_submission --archive /path/to/submission-v1.tar`
checks protected files against the official release, selected runtime/config
identity, dry-run commands, report evidence and the actual package checksum,
lineage and fingerprints. It does not run inference or certify hidden accuracy.
