"""Per-subset error analysis, RL-collapse statistics and the MBPP visible-answer shortcut (rubric C).

    python -m scripts.report.errors     -> experiments/report/data/errors.json

Inputs: the saved official per-problem outputs (experiments/report/data/outputs) and the validation suite (data/val).
Code outputs are re-executed with the official program assembly (tasks.eval_suite.build_program) and the official
sandbox (nanochat.execution.execute_code, same timeout/memory limits); the re-executed pass/fail must equal the recorded
`correct` field for every problem (checked), so the failure categories describe the official outcomes.
Arithmetic: problem ids encode digits and operation (2dm = 2-digit multiplication; a/s/m = add/subtract/multiply,
1dc = 1-digit composite of two operations). `tokens` and `over_allowance` are the official per-problem fields.
"""
import ast
import re
import statistics
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from scripts.report.common import DATA, SUBSETS, outputs, suite, write_json

LABELS = ["control_vagrawal", "pt10f1_sft_f1", "rl_m20r", "rl_m30", "rl_h10x10", "pt16d_sft", "pt16d_rl", "c5_rl-rep48m20"]
OPS = {"a": "addition", "s": "subtraction", "m": "multiplication", "c": "composite"}


def number(s):
    try:
        return float(str(s).replace(",", ""))
    except (TypeError, ValueError):
        return None


def math_error(row, item):
    pred, ref = number(row["extracted"]), number(item["answer"])
    if row["correct"]:
        return "correct"
    if pred is None:
        return "no number extracted"
    if ref != 0 and pred == -ref:
        return "sign error"
    if abs(pred - ref) <= 10:
        return "off by <= 10"
    if ref != 0 and 0.5 <= abs(pred / ref) <= 2:
        return "within a factor of 2"
    return "other wrong value"


def run_code(job):
    from nanochat.execution import execute_code
    from tasks.eval_suite import build_program, CODE_TIMEOUT_SECONDS, CODE_MEMORY_BYTES
    item, code = job
    res = execute_code(build_program(item, code, item["test"]), timeout=CODE_TIMEOUT_SECONDS,
                       maximum_memory_bytes=CODE_MEMORY_BYTES)
    return dict(success=bool(res.success), timeout=bool(res.timeout), memory=bool(res.memory_exceeded),
                stderr=(res.stderr or "")[-400:], error=res.error)


def code_category(code, item, res):
    if not code.strip():
        return "empty / no program"
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return "syntax error"
    names = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    if item["entry_point"] not in names:
        return "required function missing"
    if res["success"]:
        return "pass"
    if res["timeout"]:
        return "timeout"
    if res["memory"]:
        return "memory limit"
    text = (res["stderr"] or "") + " " + (res["error"] or "")
    if "AssertionError" in text:
        return "failed test (wrong result)"
    m = re.findall(r"\b([A-Z][A-Za-z]*(?:Error|Exception))\b", text)
    return f"runtime error ({m[-1]})" if m else "runtime error"


def visible_answer_shortcut(code, item):
    """True if every return statement of the entry point returns a constant that equals the right-hand side of a
    visible test `assert f(...) == <constant>` (the model returns the expected value shown in the prompt)."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return False
    rhs = set()
    for t in item.get("visible_tests") or []:
        try:
            node = ast.parse(t).body[0]
        except (SyntaxError, IndexError):
            continue
        if isinstance(node, ast.Assert) and isinstance(node.test, ast.Compare) and len(node.test.comparators) == 1:
            try:
                rhs.add(repr(ast.literal_eval(node.test.comparators[0])))
            except ValueError:
                pass
    fns = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == item["entry_point"]]
    if not fns or not rhs:
        return False
    rets = [n for n in ast.walk(fns[0]) if isinstance(n, ast.Return) and n.value is not None]
    if not rets:
        return False
    vals = []
    for r in rets:
        try:
            vals.append(repr(ast.literal_eval(r.value)))
        except ValueError:
            return False
    return all(v in rhs for v in vals)


def main():
    items = suite()
    report = dict(method=__doc__.strip(), checkpoints={})
    jobs, keys = [], []
    rows = {lab: outputs(lab) for lab in LABELS}
    for lab in LABELS:
        for i, r in rows[lab].items():
            if r["family"] == "code" and (r["extracted"] or "").strip():
                jobs.append((items[i], r["extracted"])); keys.append((lab, i))
    with ProcessPoolExecutor(8) as pool:
        results = dict(zip(keys, pool.map(run_code, jobs, chunksize=8)))
    for lab in LABELS:
        rr = rows[lab]
        out = dict(arithmetic={}, math_errors={}, code_errors={}, lengths={}, mbpp_shortcut={})
        # arithmetic by operation and digit count
        for i, r in rr.items():
            if r["subset"] != "arithmetic":
                continue
            kind = i.split("/")[1].split("-")[0]  # e.g. 2dm
            key = f"{kind[0]}-digit {OPS[kind[2]]}"
            c = out["arithmetic"].setdefault(key, dict(n=0, correct=0))
            c["n"] += 1; c["correct"] += int(r["correct"])
        for s in ("arithmetic", "gsm8k_easy"):
            out["math_errors"][s] = dict(Counter(math_error(r, items[i]) for i, r in rr.items() if r["subset"] == s))
        mismatches = []
        for s in ("python_math", "mbpp_easy"):
            cats = Counter()
            for i, r in rr.items():
                if r["subset"] != s:
                    continue
                res = results.get((lab, i), dict(success=False, timeout=False, memory=False, stderr="", error=None))
                cat = code_category(r["extracted"] or "", items[i], res)
                if (cat == "pass") != bool(r["correct"]):
                    mismatches.append(i)
                cats[cat] += 1
            out["code_errors"][s] = dict(cats)
        out["reexecution_mismatches_vs_official"] = mismatches
        for s in SUBSETS:
            toks = [r["tokens"] for r in rr.values() if r["subset"] == s]
            out["lengths"][s] = dict(mean_tokens=statistics.mean(toks), median_tokens=statistics.median(toks),
                                     over_allowance=sum(r["over_allowance"] for r in rr.values() if r["subset"] == s))
        shortcut = [i for i, r in rr.items() if r["subset"] == "mbpp_easy" and visible_answer_shortcut(r["extracted"] or "", items[i])]
        out["mbpp_shortcut"] = dict(count=len(shortcut), correct=sum(rr[i]["correct"] for i in shortcut),
                                    examples=[dict(id=i, visible_tests=items[i]["visible_tests"], output=rr[i]["extracted"][:300])
                                              for i in shortcut[:3]])
        report["checkpoints"][lab] = out
        print(lab, "mismatches", len(mismatches), "shortcut", len(shortcut), out["code_errors"]["mbpp_easy"], flush=True)
    write_json(DATA / "errors.json", report)


if __name__ == "__main__":
    main()
