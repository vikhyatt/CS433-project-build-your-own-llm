# Superseded SFT scaling smoke

Execution: interrupted by user-directed allocation revision. Slurm5167748,
CANCELLED,105 allocated GPU-seconds (0.029167 hours), source fc5829f.
The user requested more chat after initial submission. Pending prep/model jobs
5167749/5167750/5167752 were cancelled with zero allocated runtime, before any
full-model training. The running old smoke was stopped; no quality result exists.

Small/full-architecture FLOP stages passed before cancellation. The provided
end-to-end smoke was interrupted and must not be reported as passed. Surviving
artifacts were sealed and destination verified by the wrapper; home compact
record and temporary scratch archive retained. New revision02 uses20% chat,
proportionally reduced task shares, fresh checkouts/IDs and a new full smoke gate.
W&B run2m0axnej records interrupted status. Independent review pending.
