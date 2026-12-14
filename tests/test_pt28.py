import json
import sys

import pytest

from scripts.pt28_filters import mbpp_clean, one_call


def code(text):
    return {"messages": [{"role": "user", "content": "q"}, {"role": "assistant", "content": f"```python\n{text}\n```"}]}


def gsm(*parts):
    return {"messages": [{"role": "user", "content": "q"},
                         {"role": "assistant", "content": [{"type": t, "text": x} for t, x in parts]}]}


@pytest.mark.parametrize("text,keep", [
    ("def f(x):\n    return x", True),
    ("def f(x): \n    if x:\n        return 1\n    return 2", True),
    ("def f(x):\n  return x", False),
    ("def f(x):\n\treturn x", False),
    ("def f(x):\n     return x", False),
    ("def f(x):\n    return x          # note", False),
    ("def f(x):\n" + " " * 20 + "return x", False),
])
def test_mbpp_clean(text, keep):
    assert mbpp_clean(code(text)) is keep


def test_one_call():
    ok = [("text", "5*4="), ("python", "5*4"), ("python_output", "20.0"), ("text", "20\n#### 20")]
    assert one_call(gsm(*ok))
    assert not one_call(gsm(*ok[:-1], ("text", "20, then 20+1 = 21\n#### 21")))
    assert not one_call(gsm(*ok[:-1], *ok))
    assert not one_call(code("x"))


def test_soup(tmp_path, monkeypatch):
    torch = pytest.importorskip("torch")
    from scripts import soup
    (tmp_path / "tok").mkdir()
    (tmp_path / "tok" / "t").write_text("x")

    def checkpoint(name, value, step, base="pt"):
        d = tmp_path / name
        d.mkdir()
        torch.save({"_orig_mod.w": torch.full((2,), value, dtype=torch.bfloat16)}, d / f"model_{step:06d}.pt")
        stages = [{"uid": base, "stage": "base_train", "flops": 10.0}, {"uid": name, "stage": "rl", "flops": 1.0}]
        (d / f"meta_{step:06d}.json").write_text(json.dumps(
            {"step": step, "model_config": {"n_layer": 1}, "compute_ledger": {"stages": stages, "train_flops": 11.0}}))
        return str(d)

    def run(out, *ingredients):
        monkeypatch.setattr(sys, "argv", ["soup", f"--out={tmp_path / out}", f"--tokenizer={tmp_path / 'tok'}", *ingredients])
        soup.main()

    a, b = checkpoint("a", 1.0, 438), checkpoint("b", 3.0, 445)
    run("s", a, b)
    assert torch.load(tmp_path / "s" / "model_000000.pt")["w"].tolist() == [2.0, 2.0]
    meta = json.loads((tmp_path / "s" / "meta_000000.json").read_text())
    assert meta["compute_ledger"]["train_flops"] == 12.0  # shared pretraining counted once, both RL runs counted
    with pytest.raises(ValueError, match="one pretraining run"):
        run("s2", a, checkpoint("c", 1.0, 1, base="other"))
