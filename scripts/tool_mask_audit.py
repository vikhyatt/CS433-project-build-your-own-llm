"""Campaign-3 Step 2a: audit loss masks around calculator tool calls in rows packed by the native SFT loader.

Read-only, CPU. It executes the unmodified `sft_data_generator_bos_bestfit` from scripts/chat_sft.py (the same
source-extraction method as scripts/sft_scale_study.audit_packing) over the built GSM8K source and inspects the
(inputs, targets) it yields. The loader masks targets per conversation (render_conversation mask, shifted by one),
and best-fit packing never splits a conversation, so the targets of a GSM8K conversation do not depend on which
other conversations share its row: a GSM8K-only mixture yields the same per-token targets as the control mixture.

Usage (NANOCHAT_BASE_DIR must contain the built data/sft and tokenizer of the control lineage):
    python -m scripts.tool_mask_audit --rows 5 --out experiments/analysis/20261210-arith-tool-diagnostics/tool_mask_audit.json
"""
import argparse
import ast
import json
import os
from pathlib import Path
from types import SimpleNamespace

import torch

from nanochat.tokenizer import get_tokenizer
from tasks.registry import build_sft_mixture

ROOT = Path(__file__).resolve().parents[1]
ENGINE_SPECIALS = ["<|python_start|>", "<|python_end|>", "<|output_start|>", "<|output_end|>"]


def native_loader(mixture, tokenizer, num_iterations=768):
    train, val, _ = build_sft_mixture(mixture)
    source = ROOT / "scripts/chat_sft.py"
    node = next(n for n in ast.parse(source.read_text()).body
                if isinstance(n, ast.FunctionDef) and n.name == "sft_data_generator_bos_bestfit")
    ns = dict(torch=torch, args=SimpleNamespace(max_seq_len=1024, device_batch_size=32, num_iterations=num_iterations),
              train_dataset=train, val_dataset=val, ddp_rank=0, ddp_world_size=1, grad_accum_steps=16,
              device=torch.device("cpu"), device_type="cpu", tokenizer=tokenizer, last_step=False,
              approx_progress=0., current_epoch=1)
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(source), "exec"), ns)
    return ns["sft_data_generator_bos_bestfit"]("train")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mixture", default="gsm8k_full:2")
    ap.add_argument("--rows", type=int, default=5)
    ap.add_argument("--window", type=int, default=6, help="tokens shown before/after each tool span")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    tok = get_tokenizer()
    sp = {name: tok.encode_special(name) for name in ENGINE_SPECIALS}
    PS, PE, OS, OE = (sp[n] for n in ENGINE_SPECIALS)
    loader = native_loader(args.mixture, tok)
    inputs, targets = next(loader)  # first consumed microbatch: 32 rows x 1024
    totals = dict(rows_scanned=0, rows_with_calls=0, calls=0, ps_supervised=0, pe_supervised=0, expr_tokens=0,
                  expr_supervised=0, os_masked=0, oe_masked=0, output_tokens=0, output_masked=0,
                  after_output_supervised=0, after_output_tokens=0, unclosed=0)
    shown = []
    for r in range(inputs.size(0)):
        x, y = inputs[r].tolist(), targets[r].tolist()
        totals["rows_scanned"] += 1
        # target at position i predicts x[i+1]; supervised(x[i+1]) == (y[i] != -1)
        sup = lambda j: j >= 1 and y[j - 1] != -1  # is input token j a supervised prediction target?
        idx = [j for j, t in enumerate(x) if t == PS]
        if not idx:
            continue
        totals["rows_with_calls"] += 1
        spans = []
        for j in idx:
            try:
                k = x.index(PE, j)
                o = x.index(OS, k)
                e = x.index(OE, o)
            except ValueError:
                totals["unclosed"] += 1
                continue
            totals["calls"] += 1
            totals["ps_supervised"] += int(sup(j))
            totals["pe_supervised"] += int(sup(k))
            totals["expr_tokens"] += k - j - 1
            totals["expr_supervised"] += sum(sup(t) for t in range(j + 1, k))
            totals["os_masked"] += int(not sup(o))
            totals["oe_masked"] += int(not sup(e))
            totals["output_tokens"] += e - o - 1
            totals["output_masked"] += sum(not sup(t) for t in range(o + 1, e))
            after = [t for t in range(e + 1, min(e + 4, len(x))) if x[t] not in (PS,)]
            totals["after_output_tokens"] += len(after)
            totals["after_output_supervised"] += sum(sup(t) for t in after)
            spans.append((j, e))
        if len(shown) < args.rows and spans:
            j, e = spans[0]
            lo, hi = max(0, j - args.window), min(len(x), e + args.window + 1)
            shown.append({
                "row": r,
                "tokens": [{"pos": t, "id": x[t], "text": tok.decode([x[t]]), "loss_mask": int(sup(t))}
                           for t in range(lo, hi)],
                "decoded_window": tok.decode(x[lo:hi]),
            })
    report = {
        "schema": "tool-mask-audit/v1",
        "mixture": args.mixture,
        "base_dir": os.environ.get("NANOCHAT_BASE_DIR"),
        "tokenizer_special_ids": sp,
        "engine_detects": "nanochat/engine.py get_special('<|python_start|>') etc. via tokenizer.encode_special: same tokenizer",
        "totals_first_microbatch": totals,
        "rows": shown,
    }
    with open(args.out, "w") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
    print(json.dumps(totals, indent=1))
    for s in shown:
        print(f"\n--- row {s['row']}: {s['decoded_window']!r}")
        for t in s["tokens"]:
            print(f"{t['pos']:5d} {t['id']:6d} mask={t['loss_mask']} {t['text']!r}")


if __name__ == "__main__":
    main()
