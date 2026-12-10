"""Campaign-3 Phase A: read-only diagnostics of Arithmetic / MBPP failures and tool-use supervision.

CPU only. Reads saved evaluation outputs, the control's raw greedy replay, the official validation suite
(for reference answers/tests, analysis only), and the control's prepared SFT sources. Writes one JSON report.
It never trains, never writes into other users' directories, and never feeds evaluation items into training data.

Usage:
    python -m scripts.arith_tool_diagnostics --out experiments/analysis/20261210-arith-tool-diagnostics/diagnostics.json
"""
import argparse
import collections
import hashlib
import json
import os
import pickle
import re

from tasks.eval_suite import extract_math_answer, extract_program, math_answers_match, parse_number

ACH = "/scratch/achkrou/cs433-llm/archives"
VAG = "/scratch/vagrawal/cs433-llm/archives"
CONTROL_ID = "20261203-vagrawal-coverage768-01-sft-a01"
RAW_REPLAY = f"{VAG}/20261205-vagrawal-trajectories-01-diagnostic-a01/metrics/control768_raw.jsonl"
TOKENIZER = f"{ACH}/20261210-achkrou-c2-t085s095-a01/base/tokenizer/tokenizer.pkl"
SFT_DATA = f"{ACH}/20261210-achkrou-c2-t085s095-a01/base/data/sft"

# (label, path to final_outputs.jsonl, mixture note)
RUNS = [
    ("control", f"{VAG}/{CONTROL_ID}/metrics/final_outputs.jsonl", "2,2,1,1,1,1"),
    ("order-smol0999", f"{ACH}/20261210-achkrou-mixture-order0999-a01/metrics/final_outputs.jsonl", "2,2,1,1,1,0.999"),
    ("order-tiny0999", f"{ACH}/20261210-achkrou-mixture-ordertiny-a01/metrics/final_outputs.jsonl", "2,2,0.999,1,1,1"),
    ("smoltalk09", f"{ACH}/20261209-achkrou-mixture-smoltalk09-a01/metrics/final_outputs.jsonl", "2,2,1,1,1,0.9"),
    ("tiny070", f"{ACH}/20261210-achkrou-mixture-tiny070-a02/metrics/final_outputs.jsonl", "2,2,0.7,1,1,1"),
    ("tiny070-smol080", f"{ACH}/20261210-achkrou-mixture-t070s080-a01/metrics/final_outputs.jsonl", "2,2,0.7,1,1,0.8"),
    ("meta050", f"{ACH}/20261210-achkrou-mixture-meta050-a01/metrics/final_outputs.jsonl", "2,2,1,0.5,1,1"),
    ("tiny080-smol090", f"{ACH}/20261210-achkrou-mixture-t080s090-a01/metrics/final_outputs.jsonl", "2,2,0.8,1,1,0.9"),
    ("tiny085-smol095", f"{ACH}/20261210-achkrou-c2-t085s095-a01/metrics/final_outputs.jsonl", "2,2,0.85,1,1,0.95"),
]
OPS = {"a": "add", "s": "subtract", "m": "multiply", "c": "composite"}
SOURCES = ["gsm8k_full", "mbpp_full", "tinygsm_full", "metamathqa_full", "magicoder_full", "smoltalk_full"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def arith_bin(item_id):
    # GPT-3 arithmetic battery ids: <digits><d><op>-<n>, e.g. 2dm-1411 (2-digit multiplication)
    m = re.match(r"(\d)d([asmc])", item_id.split("/")[1])
    return f"{m.group(1)}-digit {OPS[m.group(2)]}"


def classify_math(record, ref, prompt_tokens=None):
    """Classify a saved solver output (the solver keeps only '#### x' when an answer was extracted)."""
    if record["correct"]:
        return "correct"
    out = record["output"] or ""
    if not out.startswith("####"):
        return "no_number_extracted"
    if prompt_tokens is not None and record["tokens"] - prompt_tokens >= 512:
        return "truncated_then_wrong"
    pred = parse_number(record["extracted"])
    r = parse_number(ref)
    if pred is not None and r is not None and r < 0 and pred == -r:
        return "wrong_sign"
    return "numerically_wrong"


def analyze_raw_control(items, tok_special):
    """Tool calls and answer formatting in the control's raw greedy replay (all 638 problems)."""
    ps, pe, os_ = tok_special["<|python_start|>"], tok_special["<|python_end|>"], tok_special["<|output_start|>"]
    raw = {r["id"]: r for r in load_jsonl(RAW_REPLAY)}
    out = {"source": RAW_REPLAY, "sha256": sha256(RAW_REPLAY), "by_subset": {}, "arith_examples": []}
    for subset in ["arithmetic", "gsm8k_easy", "python_math", "mbpp_easy"]:
        ids = [i for i in items if i["subset"] == subset]
        c = collections.Counter()
        for it in ids:
            r = raw[it["id"]]
            toks = r["completion_token_ids"]
            c["problems"] += 1
            c["tool_open"] += int(ps in toks)
            c["tool_closed"] += int(pe in toks)
            c["tool_output"] += int(os_ in toks)
            c["stop_" + r["inferred_stop_reason"]] += 1
            c["has_####"] += int("####" in r["raw_text"])
            if it["family"] == "math":
                pred = extract_math_answer(r["raw_text"])
                ok = math_answers_match(pred, it["answer"])
                c["correct_from_raw"] += int(ok)
                # correct value present somewhere in the text, but not the extracted answer: a format/extraction loss
                nums = [parse_number(n) for n in re.findall(r"-?\d[\d,]*(?:\.\d+)?", r["raw_text"])]
                if not ok and parse_number(it["answer"]) in nums:
                    c["wrong_extracted_but_correct_value_in_text"] += 1
        out["by_subset"][subset] = dict(c)
    # a few short arithmetic texts for the report (official items: analysis only, never training)
    for it in [i for i in items if i["subset"] == "arithmetic"][:6]:
        out["arith_examples"].append({"id": it["id"], "raw_text": raw[it["id"]]["raw_text"][:300]})
    return out


def analyze_runs(items):
    arith = {i["id"]: i for i in items if i["subset"] == "arithmetic"}
    gsm = {i["id"]: i for i in items if i["subset"] == "gsm8k_easy"}
    raw = {r["id"]: r for r in load_jsonl(RAW_REPLAY)}
    prompt_tokens = {k: v["prompt_tokens"] for k, v in raw.items()}  # identical prompts/tokenizer in every run
    runs = {}
    for label, path, mix in RUNS:
        recs = {r["id"]: r for r in load_jsonl(path)}
        a = {"mixture": mix, "outputs": path, "outputs_sha256": sha256(path)}
        cls = collections.Counter()
        bins = collections.defaultdict(lambda: [0, 0])
        for k, it in arith.items():
            r = recs[k]
            cls[classify_math(r, it["answer"], prompt_tokens.get(k))] += 1
            b = bins[arith_bin(k)]
            b[0] += int(r["correct"]); b[1] += 1
        a["arith_outcomes"] = dict(cls)
        a["arith_by_bin"] = {b: {"correct": v[0], "n": v[1]} for b, v in sorted(bins.items())}
        a["arith_correct"] = sum(int(recs[k]["correct"]) for k in arith)
        a["gsm_outcomes"] = dict(collections.Counter(classify_math(recs[k], it["answer"], prompt_tokens.get(k)) for k, it in gsm.items()))
        runs[label] = a
    # pooled accuracy by bin over all runs
    pooled = collections.defaultdict(lambda: [0, 0])
    for a in runs.values():
        for b, v in a["arith_by_bin"].items():
            pooled[b][0] += v["correct"]; pooled[b][1] += v["n"]
    return runs, {b: {"correct": c, "n": n, "accuracy": c / n} for b, (c, n) in sorted(pooled.items())}


def classify_code(item, rec, raw_text=None):
    """MBPP failure class from the saved program (official scoring re-run is not repeated here)."""
    if rec["correct"]:
        return "correct"
    code = rec["output"] or ""
    if raw_text is not None and "```" in raw_text and raw_text.count("```") % 2 == 1:
        return "truncated_unclosed_block"
    if not code.strip():
        return "no_code"
    try:
        compile(code, "<mbpp>", "exec")
    except SyntaxError:
        return "syntax_error"
    if not re.search(rf"def\s+{re.escape(item['entry_point'])}\s*\(", code):
        return "wrong_function_name"
    # arity mismatch against the visible test call
    m = re.search(rf"def\s+{re.escape(item['entry_point'])}\s*\(([^)]*)\)", code)
    tests = " ".join(item.get("visible_tests") or [])
    call = re.search(rf"{re.escape(item['entry_point'])}\s*\((.*)\)\s*==", tests)
    if m and call:
        def arity(s):
            depth, n, cur = 0, 0, ""
            for ch in s:
                if ch in "([{": depth += 1
                if ch in ")]}": depth -= 1
                if ch == "," and depth == 0: n += 1; cur = ""
                else: cur += ch
            return n + (1 if s.strip() else 0)
        params = [p for p in m.group(1).split(",") if p.strip() and not p.strip().startswith(("*", "self"))]
        if not any(p.strip().startswith("*") for p in m.group(1).split(",")) and len(params) != arity(call.group(1)) and "=" not in m.group(1):
            return "signature_arity_mismatch"
    return "runs_but_fails_tests_or_runtime_error"


def runtime_split(item, code):
    """Re-run the official hidden test once in the sandbox, only to split assert failures from runtime errors."""
    from tasks.eval_suite import build_program, CODE_TIMEOUT_SECONDS, CODE_MEMORY_BYTES
    from nanochat.execution import execute_code
    res = execute_code(build_program(item, code, item["test"]), timeout=CODE_TIMEOUT_SECONDS,
                       maximum_memory_bytes=CODE_MEMORY_BYTES)
    if res.success:
        return "passes_on_rerun"
    if res.timeout:
        return "timeout"
    err = res.error or ""
    if err.startswith("AssertionError") or err == "Execution failed":
        return "failed_asserts"
    return "runtime_error:" + err.split(":")[0][:40]


def analyze_mbpp(code_items):
    mbpp = {i["id"]: i for i in code_items if i["subset"] == "mbpp_easy"}
    raw = {r["id"]: r for r in load_jsonl(RAW_REPLAY)}
    out = {}
    for label, path, _ in RUNS:
        recs = {r["id"]: r for r in load_jsonl(path)}
        c = collections.Counter()
        for k, it in mbpp.items():
            cls = classify_code(it, recs[k], raw[k]["raw_text"] if label == "control" else None)
            if cls == "runs_but_fails_tests_or_runtime_error":
                cls = runtime_split(it, recs[k]["output"])
            c[cls] += 1
        out[label] = dict(c)
    return out


def tool_supervision(tok_special):
    """Per-source tool-call supervision in the prepared SFT sources (the files the control packed)."""
    import tiktoken  # noqa: F401  (tokenizer is a pickled tiktoken Encoding)
    with open(TOKENIZER, "rb") as f:
        enc = pickle.load(f)
    res = {}
    for src in SOURCES:
        path = os.path.join(SFT_DATA, src, "train.jsonl")
        n = calls = with_call = 0
        call_tokens = 0
        for line in open(path, encoding="utf-8"):
            n += 1
            if '"type": "python"' not in line:  # cheap prefilter: tool parts are serialized with this key/value
                continue
            conv = json.loads(line)
            found = 0
            for msg in conv["messages"]:
                if msg["role"] != "assistant":
                    continue
                content = msg["content"]
                if isinstance(content, list):
                    for part in content:
                        if part.get("type") == "python":
                            found += 1
                            # <|python_start|> expr <|python_end|> are supervised; python_output is masked
                            call_tokens += 2 + len(enc.encode_ordinary(part["text"]))
                elif isinstance(content, str) and "<<" in content and ">>" in content:
                    found += 0  # plain text '<<..>>' is not rendered as a tool call
            calls += found
            with_call += int(found > 0)
        res[src] = {"file": path, "sha256": sha256(path), "conversations": n, "with_tool_call": with_call,
                    "tool_calls": calls, "supervised_tool_call_tokens": call_tokens}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    items = load_jsonl("data/val/math_val.jsonl")
    code_items = load_jsonl("data/val/code_val.jsonl")
    with open(TOKENIZER, "rb") as f:
        special = pickle.load(f)._special_tokens
    report = {
        "schema": "arith-tool-diagnostics/v1",
        "suite_sha256": {"math": sha256("data/val/math_val.jsonl"), "code": sha256("data/val/code_val.jsonl")},
        "tokenizer_sha256": sha256(TOKENIZER),
        "special_tokens": special,
    }
    report["control_raw_replay"] = analyze_raw_control(items + code_items, special)
    report["runs"], report["arith_by_bin_pooled"] = analyze_runs(items)
    report["mbpp_failures"] = analyze_mbpp(code_items)
    report["tool_supervision"] = tool_supervision(special)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w") as f:
        json.dump(report, f, indent=1, sort_keys=True)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
