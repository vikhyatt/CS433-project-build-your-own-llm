"""Fixed-batch loss check: scripts/chat_sft_ablation.py with its features off computes the same loss and gradients
as the control scripts/chat_sft.py.

    python -m scripts.report.ablation_identity      (CPU, a few seconds; also run by tests/test_chat_sft_ablation.py)

The textual check in tests/test_chat_sft_ablation.py proves that the ablation file minus its declared blocks is
byte-identical to the control. This script executes those blocks. It takes the loss statements and the
train-loader mask statement verbatim from both files and runs them on one fixed batch with a tiny random-init GPT,
using the parser defaults (--tool-call-weight 1.0, --mask-inline-results 0). The losses and every parameter gradient
must be bit-identical. The masker hook with no masker must leave the loss mask unchanged.
"""
import argparse
import re
import textwrap
from pathlib import Path

import torch

from nanochat.gpt import GPT, GPTConfig

ROOT = Path(__file__).resolve().parents[2]
CONTROL, ABLATION = ROOT / "scripts/chat_sft.py", ROOT / "scripts/chat_sft_ablation.py"
LOSS_CONTROL = "        loss = model(x, y)\n        train_loss = loss.detach() # for logging\n"
LOSS_ABLATION_START = "        if args.tool_call_weight == 1.0:\n"
LOSS_ABLATION_END = "            train_loss = unweighted.detach() # log the unweighted mean, comparable with unweighted runs\n"
MASK_START = '            masker = globals().get("inline_result_masker")'
MASK_END = "packing are unchanged\n"


def block(src, start, end):
    i = src.index(start); j = src.index(end, i) + len(end)
    assert src.count(start) == 1
    return textwrap.dedent(src[i:j])


def defaults():
    """Parser defaults of the two ablation flags, read from the ablation file's own add_argument lines."""
    src = ABLATION.read_text()
    p = argparse.ArgumentParser()
    for flag in ("--tool-call-weight", "--mask-inline-results"):
        line = next(l for l in src.splitlines() if l.startswith(f'parser.add_argument("{flag}"'))
        kind = float if "type=float" in line else int
        p.add_argument(flag, type=kind, default=kind(re.search(r"default=([0-9.]+)", line).group(1)))
    return p.parse_args([])


def run_loss(code, args, seed=0):
    torch.manual_seed(seed)
    cfg = GPTConfig(sequence_len=64, vocab_size=512, n_layer=2, n_head=2, n_kv_head=2, n_embd=64, window_pattern="L")
    with torch.device("meta"):
        model = GPT(cfg)
    model.to_empty(device="cpu"); model.init_weights()
    g = torch.Generator().manual_seed(1234)
    x = torch.randint(0, 512, (4, 64), generator=g)
    y = torch.randint(0, 512, (4, 64), generator=g)
    y[:, :10] = -1  # unsupervised prefix, as in the SFT loader
    ns = dict(model=model, x=x, y=y, args=args)
    exec(code, ns)
    ns["loss"].backward()
    return ns["loss"].detach(), ns["train_loss"], {n: p.grad.clone() for n, p in model.named_parameters()}


def check():
    control, ablation = CONTROL.read_text(), ABLATION.read_text()
    assert control.count(LOSS_CONTROL) == 1
    args = defaults()
    assert args.tool_call_weight == 1.0 and args.mask_inline_results == 0, args
    loss_c, tl_c, g_c = run_loss(textwrap.dedent(LOSS_CONTROL), args)
    loss_a, tl_a, g_a = run_loss(block(ablation, LOSS_ABLATION_START, LOSS_ABLATION_END), args)
    assert torch.equal(loss_c, loss_a) and torch.equal(tl_c, tl_a), (loss_c, loss_a)
    assert g_c.keys() == g_a.keys() and all(torch.equal(g_c[k], g_a[k]) for k in g_c)
    # the train-loader hook: without a masker (the default), the mask is returned untouched
    mask = [0, 1, 1, 0, 1]
    ns = dict(inline_result_masker=None, split="train", dataset=None, cursor=0, ids=[1, 2, 3, 4, 5], mask=list(mask))
    code = block(ablation, MASK_START, MASK_END)
    exec(code, ns)
    assert ns["mask"] == mask and ns["masker"] is None
    return dict(loss=float(loss_c), params=len(g_c), defaults=vars(args))


if __name__ == "__main__":
    r = check()
    print(f"OK: identical loss {r['loss']:.6f} and identical gradients for {r['params']} parameter tensors; defaults {r['defaults']}")
