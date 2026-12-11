"""Optional tool-call loss weighting (nanochat/sft_weights.py) and its chat_sft / admission wiring."""
import ast
import unittest
from pathlib import Path

import torch
import torch.nn.functional as F

from nanochat.sft_weights import tool_call_mask, tool_call_weights, weighted_sft_loss

ROOT = Path(__file__).resolve().parents[1]
PS, PE, OS, OE = 32764, 32765, 32766, 32767


def packed_row():
    """BOS user... assistant text = PS e x p r PE OS out OE text, as render_conversation emits (mask 1/0)."""
    toks = [1, 9, 9, 2, 50, 51, 52, PS, 60, 61, 62, PE, OS, 70, OE, 80, 81, 3]
    mask = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 1]
    return toks, mask


def native_tensors(rows, masks):
    """Same construction as chat_sft.sft_data_generator_bos_bestfit (inputs, masked targets)."""
    batch = torch.tensor(rows, dtype=torch.long)
    inputs, targets = batch[:, :-1].int(), batch[:, 1:].clone()
    targets[torch.tensor(masks, dtype=torch.int8)[:, 1:] == 0] = -1
    return inputs, targets


class ToolCallWeights(unittest.TestCase):

    def test_mask_covers_start_expression_end_only(self):
        toks, mask = packed_row()
        x, y = native_tensors([toks], [mask])
        m = tool_call_mask(x, y, PS, PE)[0].tolist()
        weighted_targets = [toks[i + 1] for i, v in enumerate(m) if v]
        self.assertEqual(weighted_targets, [PS, 60, 61, 62, PE])

    def test_weights_values_and_masking(self):
        toks, mask = packed_row()
        x, y = native_tensors([toks], [mask])
        w = tool_call_weights(x, y, PS, PE, 5.0)[0]
        for i in range(len(toks) - 1):
            target, sup = toks[i + 1], mask[i + 1]
            expected = 0.0 if not sup else (5.0 if target in (PS, 60, 61, 62, PE) else 1.0)
            self.assertEqual(float(w[i]), expected, (i, target))
        # calculator output and its delimiters stay masked
        self.assertTrue(all(float(w[i]) == 0.0 for i in range(len(toks) - 1) if toks[i + 1] in (OS, 70, OE)))

    def test_two_calls_and_last_column(self):
        toks = [1, 2, PS, 5, PE, OS, 6, OE, 7, PS, 8, PE]
        mask = [0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 1]
        x, y = native_tensors([toks], [mask])
        m = tool_call_mask(x, y, PS, PE)[0].tolist()
        self.assertEqual([toks[i + 1] for i, v in enumerate(m) if v], [PS, 5, PE, PS, 8, PE])

    def test_weight_one_equals_default_mean_loss(self):
        torch.manual_seed(0)
        toks, mask = packed_row()
        x, y = native_tensors([toks, toks[::-1]], [mask, mask[::-1]])
        logits = torch.randn(x.size(0) * x.size(1), 40000)
        default = F.cross_entropy(logits, y.view(-1), ignore_index=-1)  # what model(x, y) returns
        per = F.cross_entropy(logits, y.view(-1), ignore_index=-1, reduction="none")
        weighted, unweighted = weighted_sft_loss(per, x, y, PS, PE, 1.0)
        torch.testing.assert_close(weighted, default, rtol=1e-6, atol=1e-6)
        torch.testing.assert_close(unweighted, default, rtol=1e-6, atol=1e-6)

    def test_weight_five_normalized_by_supervised_count(self):
        torch.manual_seed(1)
        toks, mask = packed_row()
        x, y = native_tensors([toks], [mask])
        per = torch.rand(x.numel())
        per[(y.view(-1) == -1)] = 0.0
        weighted, _ = weighted_sft_loss(per, x, y, PS, PE, 5.0)
        w = tool_call_weights(x, y, PS, PE, 5.0).view(-1)
        n = int((y != -1).sum())
        torch.testing.assert_close(weighted, (per * w).sum() / n)


class ChatSftWiring(unittest.TestCase):

    def test_default_path_is_the_original_call(self):
        src = (ROOT / "scripts/chat_sft_ablation.py").read_text()
        self.assertIn('parser.add_argument("--tool-call-weight", type=float, default=1.0', src)
        self.assertIn("if args.tool_call_weight == 1.0:\n            loss = model(x, y)", src)

    def test_loader_function_unchanged(self):
        """The packing generator (what the screen/admission replays) has the same AST as at commit 70a7657, apart from
        campaign 5's declared optional mask block (inactive unless --mask-inline-results=1)."""
        from scripts.calcmask_campaign import MASK_BLOCK
        import subprocess
        old = subprocess.run(["git", "show", "70a7657:scripts/chat_sft.py"], cwd=ROOT, capture_output=True,
                             text=True, check=True).stdout
        def gen(source):
            node = next(n for n in ast.parse(source).body
                        if isinstance(n, ast.FunctionDef) and n.name == "sft_data_generator_bos_bestfit")
            return ast.dump(node)
        current = (ROOT / "scripts/chat_sft_ablation.py").read_text()
        self.assertEqual(current.count(MASK_BLOCK), 1)
        self.assertEqual(gen(old), gen(current.replace(MASK_BLOCK, "")))


class AdmissionExtras(unittest.TestCase):

    def test_parse_extra(self):
        from scripts.sft_mixture_screen import parse_extra
        self.assertEqual(parse_extra(None), {})
        self.assertEqual(parse_extra(["tool-call-weight=5.0"]), {"tool-call-weight": "5.0"})
        for bad in (["matrix-lr=0.1"], ["mixture=x"], ["novalue"], ["a=1", "a=2"]):
            with self.assertRaises(ValueError):
                parse_extra(bad)


if __name__ == "__main__":
    unittest.main()
