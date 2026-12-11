"""The ablation-only SFT entry point equals the control scripts/chat_sft.py apart from its two default-off features."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DOC_NOTE_END = "their recorded results are unchanged.\n\n"
PARSER = ('# Optional loss weighting (campaign 3); 1.0 keeps the original unweighted loss path unchanged\n'
          'parser.add_argument("--tool-call-weight"')
MASK_BLOCK = ('            masker = globals().get("inline_result_masker") # None unless --mask-inline-results=1\n'
              '            if masker is not None and split == "train":\n'
              '                mask = masker(dataset, cursor, ids, mask) # loss mask only: ids and packing are unchanged\n')
MASK_SETUP = ("inline_result_masker = None\n", "(train split only; ids, packing and data unchanged)\")\n")
WEIGHT_SETUP = ("if args.tool_call_weight != 1.0:\n", "normalized by the number of supervised targets\")\n")
LOSS_ABLATION = ("        if args.tool_call_weight == 1.0:\n"
                 "            loss = model(x, y) # original path: default training is unchanged\n"
                 "            train_loss = loss.detach() # for logging\n"
                 "        else:\n"
                 "            per_token = model(x, y, loss_reduction='none')\n"
                 "            loss, unweighted = weighted_sft_loss(per_token, x, y, python_start_id, python_end_id, args.tool_call_weight)\n"
                 "            train_loss = unweighted.detach() # log the unweighted mean, comparable with unweighted runs\n")
LOSS_CONTROL = "        loss = model(x, y)\n        train_loss = loss.detach() # for logging\n"


def to_control(src):
    """Remove exactly the declared ablation blocks; each must occur once."""
    def cut(s, start, end_marker):
        i = s.index(start); j = s.index(end_marker, i) + len(end_marker)
        return s[:i] + s[j:]
    a = src.index('"""\n') + 4
    src = src[:a] + src[src.index(DOC_NOTE_END) + len(DOC_NOTE_END):]
    src = cut(src, PARSER, 'see nanochat/sft_inline_mask.py")\n')
    assert src.count(MASK_BLOCK) == 1 and src.count(LOSS_ABLATION) == 1
    src = src.replace(MASK_BLOCK, "").replace(LOSS_ABLATION, LOSS_CONTROL)
    return cut(cut(src, *MASK_SETUP), *WEIGHT_SETUP)


class AblationEntryPoint(unittest.TestCase):

    def test_control_chat_sft_has_no_ablation_flags(self):
        control = (ROOT / "scripts/chat_sft.py").read_text()
        self.assertNotIn("tool-call-weight", control)
        self.assertNotIn("mask-inline-results", control)

    def test_ablation_minus_declared_blocks_equals_control(self):
        ablation = (ROOT / "scripts/chat_sft_ablation.py").read_text()
        self.assertEqual(to_control(ablation), (ROOT / "scripts/chat_sft.py").read_text())

    def test_fixed_batch_loss_and_gradients_identical_with_features_off(self):
        from scripts.report.ablation_identity import check
        result = check()
        self.assertEqual(result["defaults"], {"tool_call_weight": 1.0, "mask_inline_results": 0})


if __name__ == "__main__":
    unittest.main()
