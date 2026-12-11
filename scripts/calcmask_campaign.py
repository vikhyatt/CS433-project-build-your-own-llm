"""Campaign 5 (achkrou): in-job gates, audit and metrics for the inline-result loss mask (--mask-inline-results).

Subcommands (all CPU; CUDA hidden for audit/identity):
  audit     before SFT: parent lineage, data fingerprints vs the control, source gating, and a full-pass audit of the
            mask over metamathqa_full and smoltalk_full (masked tokens, shares, remaining " = <number>" targets, final-
            answer safety, edge-case examples) plus GSM8K calculator-call counts. Fails on any violated invariant.
  identity  before SFT: on the real control mixture, the first K native microbatches from (a) the control generator
            text, (b) the current generator with the mask off and (c) with the mask on. (a) == (b) bit for bit; (c) has
            identical inputs and only removes supervision, only from digit-like targets. Plus a fixed-batch loss check.
  metrics   after evaluation: calculator calls per subset (raw official completions) joined with official correctness.
Writes under <run-dir>/metrics/. Status of every result: awaiting independent scientific review.
"""
import os

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

import argparse
import ast
import bisect
import hashlib
import json
import math
import re
import subprocess
import sys
from collections import Counter
from multiprocessing import get_context
from pathlib import Path
from types import SimpleNamespace

from scripts.experiments import ROOT, digest

SPEC = ROOT / "configs/studies/20261210-achkrou-calcmask-v1.json"
MASK_BLOCK = '''            masker = globals().get("inline_result_masker") # None unless --mask-inline-results=1
            if masker is not None and split == "train":
                mask = masker(dataset, cursor, ids, mask) # loss mask only: ids and packing are unchanged
'''
ALLOWED_MASKED = set(b"0123456789,.$%-/\\") | {0xe2, 0x88, 0x92}
EQ_NUMBER = re.compile(rb"(?<![=<>!:+\-*/])=(?![=>])[ \t]*(?:\\?\$)?(?:-|\xe2\x88\x92)?(?:\\?\$)?\d")
CATEGORIES = ("decimal", "money", "percent", "chained", "latex", "negative", "thousands", "fraction", "plain")


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


# ----------------------------------------------------------------------------------------------- lineage / data

def check_parent(base, spec):
    pdir = Path(base) / "base_checkpoints" / spec["parent"]
    step = spec["parent_step"]
    files = {"model": pdir / f"model_{step:06d}.pt", "meta": pdir / f"meta_{step:06d}.json",
             "optimizer": pdir / f"optim_{step:06d}_rank0.pt"}
    got = {k: digest(p) for k, p in files.items()}
    if got != spec["parent_sha256"]:
        raise ValueError(f"Parent checkpoint hashes differ: {got}")
    ledger = read(files["meta"])["compute_ledger"]
    lin = spec["parent_lineage"]
    stages = ledger["stages"]
    if [s["stage"] for s in stages] != lin["stages"]:
        raise ValueError("Parent ledger stages differ")
    s = stages[0]
    if (s["uid"], s["model_tag"], s["step"], s.get("init_from")) != (lin["uid"], lin["model_tag"], lin["step"],
                                                                       lin["init_from"]):
        raise ValueError("Parent pretraining lineage differs")
    if not (math.isclose(ledger["train_flops"], lin["train_flops"], rel_tol=1e-12)
            and math.isclose(s["flops"], lin["train_flops"], rel_tol=1e-12)):
        raise ValueError("Parent ledger total differs")
    return {"sha256": got, "ledger_train_flops": ledger["train_flops"], "uid": s["uid"]}


def check_fingerprints(base, spec):
    got = {n: read(Path(base) / "data/sft" / n / "manifest.json")["fingerprint"] for n in spec["sft_data_fingerprints"]}
    if got != spec["sft_data_fingerprints"]:
        raise ValueError(f"SFT data fingerprints differ from the control: {got}")
    return got


# ----------------------------------------------------------------------------------------------- full-pass audit

def _category(line, span):
    if b"=" in line[:line.find(span)].split(b"=", 1)[-1] or line.count(b"=") > 1:
        cat = "chained"
    elif b"\\" in line:
        cat = "latex"
    elif b"%" in span:
        cat = "percent"
    elif b"$" in span:
        cat = "money"
    elif b"/" in span:
        cat = "fraction"
    elif b"." in span:
        cat = "decimal"
    elif span.startswith(b"-") or span.startswith(b"\xe2\x88\x92"):
        cat = "negative"
    elif b"," in span:
        cat = "thousands"
    else:
        cat = "plain"
    return cat


_WORKER = {}


def _init_worker():
    from nanochat.tokenizer import get_tokenizer
    from nanochat.sft_inline_mask import InlineResultMasker
    tok = get_tokenizer()
    _WORKER.update(tok=tok, masker=InlineResultMasker(tok), ps=tok.encode_special("<|python_start|>"))


def _audit_chunk(job):
    """Stats for rows [start, stop) of one source file (all rows rendered exactly as the train loader does)."""
    from nanochat.sft_inline_mask import find_result_spans, _FINAL_LINE, _boxed_spans
    path, start, offset, count, masked_source = job
    tok, masker = _WORKER["tok"], _WORKER["masker"]
    c = Counter()
    examples, excluded_examples = [], []
    lines = []
    with open(path, "rb") as f:
        f.seek(offset)
        while len(lines) < count:
            line = f.readline()
            if not line:
                break
            if line.strip():
                lines.append(line)
    if len(lines) != count:
        raise ValueError(f"{path}: expected {count} rows from offset {offset}, read {len(lines)}")
    for k, line in enumerate(lines):
        row = json.loads(line)
        if "messages" not in row:
            row = {"messages": [{"role": "user", "content": row["question"]},
                                {"role": "assistant", "content": row["answer"]}]}
        ids, mask = tok.render_conversation(row, max_tokens=1025)
        c["rows"] += 1
        c["supervised_tokens"] += sum(mask)
        c["python_start_supervised"] += sum(1 for t, m in zip(ids, mask) if m and t == _WORKER["ps"])
        positions, found = masker.mask_positions(ids, mask) if masked_source else ([], [])
        new_mask = list(mask)
        for i in positions:
            new_mask[i] = 0
        c["masked_tokens"] += len(positions)
        c["masked_spans"] += len(found)
        c["rows_with_mask"] += bool(positions)
        for run in masker.segments(ids, mask):
            pieces = [masker.token_bytes[ids[i]] for i in run]
            text = b"".join(pieces)
            if b"=" not in text:
                continue
            starts, off = [], 0
            for p in pieces:
                starts.append(off)
                off += len(p)
            for m in EQ_NUMBER.finditer(text):
                digit_at = m.end() - 1
                j = bisect.bisect_right(starts, digit_at) - 1
                # the first token that holds the number's first character (sign/$ or digit)
                q = m.start() + 1
                while text[q:q + 1] in (b" ", b"\t"):
                    q += 1
                jq = bisect.bisect_right(starts, q) - 1
                c["eq_number_before"] += 1
                c["eq_number_after"] += int(new_mask[run[jq]] == 1 and new_mask[run[j]] == 1)
            if masked_source:
                st = {}
                find_result_spans(text, st)
                c["excluded_results"] += st.get("excluded_results", 0)
                if len(excluded_examples) < 6:
                    excluded_examples += [e.decode("utf-8", "replace") for e in st.get("excluded_examples", [])[:2]]
        for text, a, b, chosen in found:
            masked_bytes = b"".join(masker.token_bytes[ids[i]] for i in chosen)
            if not masked_bytes or set(masked_bytes) - ALLOWED_MASKED:
                c["masked_non_numeric_tokens"] += 1
            ls = text.rfind(b"\n", 0, a) + 1
            le = text.find(b"\n", b)
            le = len(text) if le < 0 else le
            line_text = text[ls:le]
            final_spans = [m.span() for m in _FINAL_LINE.finditer(text)] + _boxed_spans(text)
            if any(s <= a < e for s, e in final_spans):
                c["masked_in_final_answer"] += 1
            if line_text.lstrip().startswith(b"####") or b"answer is" in line_text[: a - ls]:
                c["masked_in_final_answer_line"] += 1
            if len(examples) < 40:
                cat = _category(line_text, text[a:b])
                examples.append({"category": cat, "row": start + k,
                                 "line": (line_text[: a - ls] + b"[[" + text[a:b] + b"]]" + line_text[b - ls:]
                                          ).decode("utf-8", "replace")[:300],
                                 "masked_tokens": [masker.token_bytes[ids[i]].decode("utf-8", "replace")
                                                   for i in chosen]})
    return c, examples, excluded_examples


def audit_source(path, masked_source, workers):
    offsets, position = [], 0
    with open(path, "rb") as f:
        for line in f:
            if line.strip():
                offsets.append(position)
            position += len(line)
    n = len(offsets)
    size = max(1, math.ceil(n / (workers * 8)))
    jobs = [(str(path), s, offsets[s], min(n, s + size) - s, masked_source) for s in range(0, n, size)]
    total, examples, excluded = Counter(), [], []
    with get_context("spawn").Pool(workers, initializer=_init_worker) as pool:
        for c, ex, exc in pool.imap(_audit_chunk, jobs):
            total.update(c)
            examples += ex
            excluded += exc[: max(0, 10 - len(excluded))]
    return total, examples, excluded


def pick_examples(examples, n=20):
    by = {c: [e for e in examples if e["category"] == c] for c in CATEGORIES}
    chosen = []
    for c in CATEGORIES:
        chosen += by[c][:3]
    rest = [e for e in examples if e not in chosen]
    return (chosen + rest)[:n]


def check_gating(spec):
    """Every mixture task maps to its source name; untouched sources pass through unchanged, by identity."""
    from tasks.registry import build_sft_mixture
    from nanochat.tokenizer import get_tokenizer
    from nanochat.sft_inline_mask import InlineResultMasker
    tok = get_tokenizer()
    train, _, _ = build_sft_mixture(spec["mixture"])
    masker = InlineResultMasker(tok)
    seen, untouched_checked = Counter(), Counter()
    step = max(1, len(train) // 20000)
    for index in range(0, len(train), step):
        name = masker.source_of(train, index)
        seen[name] += 1
        if name in spec["untouched_sources"]:
            ids, mask = tok.render_conversation(train[index], max_tokens=1025)
            if masker(train, index, ids, mask) is not mask:
                raise ValueError(f"Untouched source {name} was modified")
            untouched_checked[name] += 1
    if set(seen) != set(spec["sft_data_fingerprints"]):
        raise ValueError(f"Source gating saw {sorted(seen)}")
    if masker.sources != frozenset(spec["masked_sources"]):
        raise ValueError("Masker sources differ from the study spec")
    return {"sampled_indices": dict(seen), "untouched_rows_checked_unchanged": dict(untouched_checked)}


def audit(args):
    from nanochat.common import get_base_dir
    spec = read(args.spec)
    base = Path(get_base_dir())
    run = Path(args.run_dir)
    report = {"parent": check_parent(base, spec), "fingerprints": check_fingerprints(base, spec),
              "gating": check_gating(spec), "sources": {}, "examples": {}, "excluded_examples": {}}
    for name in spec["masked_sources"] + ["gsm8k_full"]:
        masked = name in spec["masked_sources"]
        c, examples, excluded = audit_source(base / "data/sft" / name / "train.jsonl", masked, args.workers)
        c = dict(c)
        c["masked_share_of_supervised"] = c.get("masked_tokens", 0) / max(1, c["supervised_tokens"])
        report["sources"][name] = c
        if masked:
            report["examples"][name] = pick_examples(examples)
            report["excluded_examples"][name] = excluded
        print(name, json.dumps(c), flush=True)
    gsm_calls = report["sources"]["gsm8k_full"]["python_start_supervised"]
    report["competition"] = {
        "gsm8k_calculator_calls_per_pass": gsm_calls,
        "eq_number_supervised_before": {n: report["sources"][n]["eq_number_before"] for n in spec["masked_sources"]},
        "eq_number_supervised_after": {n: report["sources"][n]["eq_number_after"] for n in spec["masked_sources"]},
    }
    report["competition"]["ratio_before"] = sum(report["competition"]["eq_number_supervised_before"].values()) / gsm_calls
    report["competition"]["ratio_after"] = sum(report["competition"]["eq_number_supervised_after"].values()) / gsm_calls
    report["untouched_sources_masked_tokens"] = {n: 0 for n in spec["untouched_sources"]}
    report["notes"] = ("Per-pass counts over each source's full train pool, rendered exactly like the train loader "
                       "(max 1025 tokens). The training stream uses each metamathqa/smoltalk row at most once; the "
                       "packing proof gives the fraction actually packed. Untouched sources: 0 masked by construction "
                       "(source gating), verified on sampled rows by object identity. eq_number counts '= <number>' "
                       "with a supervised first token; it includes non-arithmetic left sides (e.g. 'x = 5'), which "
                       "the mask deliberately keeps. Awaiting independent scientific review.")
    write(run / "metrics/mask_audit.json", report)
    md = ["# Inline-result mask audit examples", ""]
    for name, exs in report["examples"].items():
        md += [f"## {name}", ""]
        md += [f"- `{e['category']}` row {e['row']}: {e['line']!r} -> masked tokens {e['masked_tokens']}" for e in exs]
        md += ["", f"Arithmetic results left supervised because they sit in an excluded span (final answer, "
                   f"code fence, inline code, \\boxed):", ""]
        md += [f"- {e[:200]!r}" for e in report["excluded_examples"][name]]
        md += [""]
    (run / "metrics/mask_examples.md").write_text("\n".join(md) + "\n")
    for name in spec["masked_sources"]:
        s = report["sources"][name]
        if s.get("masked_tokens", 0) <= 0:
            raise ValueError(f"{name}: the mask removed nothing")
        if s.get("masked_non_numeric_tokens", 0) or s.get("masked_in_final_answer", 0) or \
                s.get("masked_in_final_answer_line", 0):
            raise ValueError(f"{name}: masked a non-numeric token or a final-answer line: {s}")
        if s["masked_share_of_supervised"] > 0.05:
            raise ValueError(f"{name}: implausibly large masked share {s['masked_share_of_supervised']}")
    if report["sources"]["gsm8k_full"].get("masked_tokens", 0):
        raise ValueError("GSM8K must not be masked")
    print("PASS: mask audit", json.dumps(report["competition"]), flush=True)


# ----------------------------------------------------------------------------------------------- identity check

# The executed runs used this code as scripts/chat_sft.py (commit 9ee2aa7); on the consolidated branch the masked
# generator lives in the ablation-only entry point and scripts/chat_sft.py is the unchanged control.
ABLATION_SFT = "scripts/chat_sft_ablation.py"


def generator_source(path):
    src = Path(path).read_text()
    node = next(n for n in ast.parse(src).body
                if isinstance(n, ast.FunctionDef) and n.name == "sft_data_generator_bos_bestfit")
    return ast.get_source_segment(src, node)


def control_generator_source(spec):
    current = generator_source(ROOT / ABLATION_SFT)
    if current.count(MASK_BLOCK) != 1:
        raise ValueError(f"The declared mask block is not present exactly once in {ABLATION_SFT}")
    control = current.replace(MASK_BLOCK, "")
    if hashlib.sha256(control.encode()).hexdigest() != spec["control_generator_sha256"]:
        raise ValueError("ablation generator minus the mask block differs from the control generator")
    if generator_source(ROOT / "scripts/chat_sft.py") != control:
        raise ValueError("scripts/chat_sft.py generator differs from the control generator")
    return current, control


def run_generator(source, mixture, microbatches, masker=None):
    import torch
    from nanochat.tokenizer import get_tokenizer
    from tasks.registry import build_sft_mixture
    train, val, _ = build_sft_mixture(mixture)
    ns = dict(torch=torch, args=SimpleNamespace(max_seq_len=1024, device_batch_size=32, num_iterations=768),
              train_dataset=train, val_dataset=val, ddp_rank=0, ddp_world_size=1, grad_accum_steps=16,
              device=torch.device("cpu"), device_type="cpu", tokenizer=get_tokenizer(), last_step=False,
              approx_progress=0., current_epoch=1)
    if masker is not None:
        ns["inline_result_masker"] = masker
    exec(compile(source, "chat_sft_generator", "exec"), ns)
    loader = ns["sft_data_generator_bos_bestfit"]("train")
    return [next(loader) for _ in range(microbatches)]


def identity(args):
    import torch
    import torch.nn.functional as F
    from nanochat.tokenizer import get_tokenizer
    from nanochat.sft_inline_mask import InlineResultMasker
    from nanochat.sft_weights import weighted_sft_loss
    spec = read(args.spec)
    current, control = control_generator_source(spec)
    k = args.microbatches
    ctrl = run_generator(control, spec["mixture"], k)
    off = run_generator(current, spec["mixture"], k)
    tok = get_tokenizer()
    on = run_generator(current, spec["mixture"], k, InlineResultMasker(tok))
    token_bytes = [tok.decode_single_token_bytes(i) for i in range(tok.get_vocab_size())]
    removed, supervised_ctrl, bad = 0, 0, 0
    for (xc, yc), (xo, yo), (xm, ym) in zip(ctrl, off, on):
        if not (torch.equal(xc, xo) and torch.equal(yc, yo)):
            raise ValueError("Mask-off generator differs from the control generator")
        if not torch.equal(xc, xm):
            raise ValueError("Mask-on generator changed the inputs (packing or ids)")
        changed = ym != yc
        if bool((ym[changed] != -1).any()):
            raise ValueError("Mask-on generator added or altered supervision")
        removed += int(changed.sum())
        supervised_ctrl += int((yc != -1).sum())
        for t in yc[changed].tolist():
            if set(token_bytes[t]) - ALLOWED_MASKED:
                bad += 1
    if bad:
        raise ValueError(f"{bad} masked targets are not digit-like tokens")
    # fixed-batch loss check on two chosen rows: the most-masked row and a row with a calculator call. Identical
    # targets give identical losses; the mask removes terms from the sum and the count; the weight scales calls.
    ps, pe = tok.encode_special("<|python_start|>"), tok.encode_special("<|python_end|>")
    best_mask, best_call = None, None
    for m, ((xc, yc), (_, ym)) in enumerate(zip(ctrl, on)):
        removed_per_row = (ym != yc).sum(1)
        r = int(removed_per_row.argmax())
        if best_mask is None or int(removed_per_row[r]) > best_mask[2]:
            best_mask = (m, r, int(removed_per_row[r]))
        calls = (yc == ps).sum(1)
        if best_call is None and int(calls.max()) > 0:
            best_call = (m, int(calls.argmax()))
    picks = [best_mask[:2]] + ([best_call] if best_call else [best_mask[:2]])
    x = torch.stack([ctrl[m][0][r] for m, r in picks])
    y_c = torch.stack([ctrl[m][1][r] for m, r in picks])
    y_o = torch.stack([off[m][1][r] for m, r in picks])
    y_m = torch.stack([on[m][1][r] for m, r in picks])
    torch.manual_seed(0)
    logits = torch.randn(2, y_c.shape[1], tok.get_vocab_size())
    ce = lambda y: F.cross_entropy(logits.view(-1, logits.size(-1)), y.reshape(-1), ignore_index=-1,
                                   reduction="none")
    loss_ctrl = ce(y_c).sum() / (y_c != -1).sum()
    loss_off = ce(y_o).sum() / (y_o != -1).sum()
    w1, unweighted = weighted_sft_loss(ce(y_m), x, y_m, ps, pe, 1.0)
    w4, _ = weighted_sft_loss(ce(y_m), x, y_m, ps, pe, 4.0)
    if not torch.equal(loss_ctrl, loss_off):
        raise ValueError("Mask-off loss differs from the control loss")
    expected = ce(y_m).sum() / (y_m != -1).sum()
    if not torch.allclose(w1, expected) or not torch.allclose(unweighted, expected):
        raise ValueError("Masked targets are not excluded from the loss normalization")
    if best_mask[2] > 0 and torch.equal(w1, loss_ctrl):
        raise ValueError("Masking did not change the fixed-batch loss")
    if best_call and torch.allclose(w4, w1):
        raise ValueError("Tool-call weight did not change the fixed-batch loss")
    result = {"microbatches": k, "control_generator_sha256": spec["control_generator_sha256"],
              "mask_off_bit_identical": True, "mask_on_inputs_identical": True,
              "mask_on_removed_targets": removed, "control_supervised_targets": supervised_ctrl,
              "mask_on_removed_share": removed / supervised_ctrl,
              "fixed_batch_loss": {"rows": [list(r) for r in picks], "masked_in_row": best_mask[2],
                                   "row_has_call": bool(best_call), "control": float(loss_ctrl),
                                   "mask_off": float(loss_off), "mask_on_w1": float(w1), "mask_on_w4": float(w4)},
              "status": "awaiting independent scientific review"}
    write(Path(args.run_dir) / "metrics/mask_identity.json", result)
    print("PASS: mask identity", json.dumps(result), flush=True)


# ----------------------------------------------------------------------------------------------- metrics

def _code_tokens(code):
    code = re.sub(r"```(?:python)?", " ", code)
    return re.findall(r"[A-Za-z_][A-Za-z_0-9]*|\d+|[^\sA-Za-z_0-9]", code)


def mbpp_copy_audit(output_rows, train_path, threshold=0.9):
    """MBPP outputs that reproduce a training MBPP solution: exact token-sequence match, or token-set Jaccard
    >= threshold with the most similar training answer (whitespace/fence-insensitive)."""
    train = []
    for line in Path(train_path).read_text().splitlines():
        if line.strip():
            row = json.loads(line)
            answer = next(m["content"] for m in row["messages"] if m["role"] == "assistant")
            if isinstance(answer, str):
                train.append(_code_tokens(answer))
    sets = [set(t) for t in train]
    exact = {tuple(t) for t in train}
    rows = []
    for r in output_rows:
        if "mbpp" not in r["id"]:
            continue
        toks = _code_tokens(r["output"])
        s = set(toks)
        best = max((len(s & b) / max(1, len(s | b)) for b in sets), default=0.0)
        rows.append(dict(id=r["id"], correct=r["correct"], exact_train_copy=tuple(toks) in exact,
                         best_jaccard=round(best, 4)))
    return dict(n=len(rows), train_answers=len(train), threshold=threshold,
                exact_copies=sum(r["exact_train_copy"] for r in rows),
                near_copies=sum(r["best_jaccard"] >= threshold for r in rows),
                near_copies_correct=sum(r["best_jaccard"] >= threshold and r["correct"] for r in rows),
                rows=rows, limits="Lexical similarity only; a near copy can be a legitimately similar program.")


def metrics(args):
    from scripts.rl_campaign import tool_metrics
    run = Path(args.run_dir)
    stem = run / "metrics" / args.prefix
    rows = lambda p: [json.loads(l) for l in Path(p).read_text().splitlines() if l.strip()]
    raw, out = rows(f"{stem}_raw.jsonl"), rows(f"{stem}_outputs.jsonl")
    summary = read(f"{stem}.json")["summary"]
    if summary["num_problems"] != 638:
        raise ValueError("Incomplete official evaluation")
    report = dict(final_score=summary["final_score"], families=summary["families"], subsets=summary["subsets"],
                  tools=tool_metrics(raw, out), raw_sha256=digest(f"{stem}_raw.jsonl"),
                  outputs_sha256=digest(f"{stem}_outputs.jsonl"),
                  limits=("Calculator calls are <|python_start|> tokens in the raw greedy completions of the "
                          "unmodified official solver; correctness is the official decision."))
    if args.mbpp_train:
        from nanochat.common import get_base_dir
        report["mbpp_train_copy"] = mbpp_copy_audit(out, Path(get_base_dir()) / "data/sft/mbpp_full/train.jsonl")
        print("MBPP train-copy audit:", {k: v for k, v in report["mbpp_train_copy"].items() if k != "rows"}, flush=True)
    write(run / "metrics/tool_metrics.json", report)
    subprocess.run([sys.executable, "-m", "scripts.audit_rl_visible_answers", "--out",
                    str(run / "metrics/mbpp_shortcut_audit.json"), f"--outputs={args.prefix}={stem}_outputs.jsonl"],
                   check=True)
    print(json.dumps({s: v for s, v in report["tools"].items()}, indent=1), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("audit")
    p.add_argument("--run-dir", required=True)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--spec", default=str(SPEC))
    p = sub.add_parser("identity")
    p.add_argument("--run-dir", required=True)
    p.add_argument("--microbatches", type=int, default=32)
    p.add_argument("--spec", default=str(SPEC))
    p = sub.add_parser("metrics")
    p.add_argument("--run-dir", required=True)
    p.add_argument("--prefix", default="final")
    p.add_argument("--mbpp-train", action="store_true", help="also audit MBPP outputs for copies of mbpp_full train answers")
    args = parser.parse_args()
    {"audit": audit, "identity": identity, "metrics": metrics}[args.command](args)


if __name__ == "__main__":
    main()
