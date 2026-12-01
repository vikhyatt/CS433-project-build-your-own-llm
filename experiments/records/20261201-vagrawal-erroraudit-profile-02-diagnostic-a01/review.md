# Fixed SFT-data profile retry

Execution: executed, Slurm 5167029, exit 0:0, 85 allocated seconds (0.023611 GPU-hours).
Source 700abb372f3aede7397529892398908d13f4a3e2. Independent review pending.
No policy training, checkpoint selection, inference, source-text modification or
protected-file change. Only failed SFT profiling from the previous attempt reruns.
The pinned tokenizer and SFT-data tree hashes match that attempt and the controls.

45 CPU checks passed locally and in the pinned Kuma environment, including the
Unicode JSONL reader regression. Expanded command inspected before submission.
Full training smoke not rerun for this observer; exact data-generator CPU replay
is the integration check. It reproduces 85 updates and 44,564,480 consumed positions,
excluding the prefetched next batch. Supervised targets 33,116,090 (74.3105%),
padding 594,523 (1.3341%), no all-masked consumed microbatches.
GSM/MBPP/TinyGSM have zero truncated conversations. SmolTalk truncates 19,581/46,000;
626 contain zero retained supervised targets. Per-source nominal weighted target
shares are not exact realized packed-source counts. See the
[full analysis](../../analysis/20261201-answer-forensics/report.md).

The recorder verified all 22 indexed files at the sealed temporary scratch archive;
home compact record retained. Retrieved profile JSON hash checked against its
artifact index. Scratch is user-authorized temporary storage, not a durable backup.
No new training FLOPs or data-model selection FLOPs. Combined diagnostic allocation
across failed a01 and this retry: 336 GPU-seconds (0.093333 allocated GPU-hours).
No independent sign-off or performance improvement claimed.
