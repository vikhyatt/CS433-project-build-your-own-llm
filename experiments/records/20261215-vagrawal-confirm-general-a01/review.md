# 20261215-vagrawal-confirm-general-a01

Failed before the first recorder stage at checkpoint input admission. No policy update or evaluation occurred. The recipe incorrectly supplied the raw content SHA256 where `tree_hash` is required, including basename, size and digest. Input bytes were not demonstrated to have changed. All failure logs and sealed artifacts retained; compact-index hashes and locator were reconciled.

Recovery uses a new v2 recipe and fresh a02 attempt, with unchanged scientific flags and a real-input hash preflight. This is an infrastructure failure, not a model-quality outcome. Scientific review pending.
