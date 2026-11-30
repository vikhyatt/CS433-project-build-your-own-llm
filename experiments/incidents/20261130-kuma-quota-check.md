# Compute-node quota preflight failure

The home/scratch retry used source `6fdc389a7abf2cf684691b1d7fb7682778aae8d8`.
Smoke job **5135091** failed after 14 seconds, exit `1:0`, before the recorder
or any training stage. Its dependent baseline **5135092** was cancelled without
running. No quality metric or baseline checkpoint exists from this pair.

The GPFS quota command was denied access to `/var/mmfs/gen/mmsdrfs` on a compute
node. Diagnostic job **5135215** confirmed that restriction on `kl016`; it failed
with exit `127:0` after one second because the alternate `sausage` command is
unavailable. It ran no model training. Allocated usage for this pair and diagnostic
is 15 GPU-seconds (0.004167 GPU-hours), based on Slurm elapsed times, not utilization.

Raw Slurm stdout/stderr and wrapper telemetry are retained in
`/home/vagrawal/cs433-llm/{slurm,telemetry}`. Small copies accompany this incident
in `20261130-kuma-quota-check/`. There is no recorder artifact index because the
preflight failed before the recorder was invoked. See the
[launch receipt](../launches/20261130-vagrawal-baseline-02.json).

The correction publishes quota metadata on the frontend and checks its identity
and age on compute nodes; no permission bypass is attempted. A fresh smoke must
pass before the baseline retry. Review status: **awaiting review**.
