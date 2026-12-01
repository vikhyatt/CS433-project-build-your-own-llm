# Compute-mixture smoke a01: failed, evidence retained

Slurm 5162715 failed exit 1 after 289 allocated seconds (0.080278 GPU-hours).
Source commit `5845c15b03f804356f352a67e86a0085aa69061a`.
Both official d4/d12 FLOP checks passed with zero reported relative error. The
original smoke script completed pretraining 100 steps, SFT, model evaluation,
packaging and packaged-submission evaluation. The wrapper then failed writing
`metrics/source_allocation.json.tmp` because its parent directory did not exist.
The audit receives already-computed valid counters, but the missing output makes
this attempt **failed**; no scientific result or successful gate is claimed.

Checkpoint metadata records consumed positions FineMath 327680, CodeParrot 81920:
exactly 409600 =100*16*256, excluding the prefetched batch. Pretraining step 100
model SHA256 `63431035e5a1e0166d290d82b5504acf5aae962367359e93b9593a6270896c4a`.
All checkpoint hashes, source manifests and ledger terms are retained in the
compact record/artifact index; the diagnostic model is not a submission candidate.

The wrapper sealed and verified 54 artifacts on scratch and exported the compact
record to home. See `archive.json`; scratch is temporary, with no durable weight
backup under the accepted policy. Slurm automatically cancelled dependent jobs
5162716/17/18 before execution (zero allocated time). No model/prep attempt
folders were created for those jobs; retain their launch receipt as evidence.

Remediation: an audit writer explicitly creates metric parents for smoke and
full model audits, with a regression test for a missing directory. Retry uses
new a02 IDs and a v2 smoke recipe that imports the sealed raw cache by hash.
No failed artifact or recipe is overwritten. Independent review pending.
