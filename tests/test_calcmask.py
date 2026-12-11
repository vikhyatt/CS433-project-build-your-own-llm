"""Campaign 5: optional inline-result loss mask (nanochat/sft_inline_mask.py), its chat_sft wiring and admission."""
import ast
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import torch

from nanochat.sft_inline_mask import InlineResultMasker, find_result_spans, is_arithmetic_lhs

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "configs/studies/20261210-achkrou-calcmask-v1.json").read_text())


def spans(text):
    b = text.encode()
    return [b[x:y].decode() for x, y in find_result_spans(b)]


class Detector(unittest.TestCase):

    def test_masks_inline_results(self):
        cases = {
            "90 * 37 = 3330": ["3330"],
            "the total cost is 3 * $15 = $45": ["$45"],
            "0.25 * 80 = 20%": ["20%"],
            "1,200 + 300 = 1,500 people": ["1,500"],
            "we get 12 / 4 = 3.": ["3"],
            "2 - 7 = -5": ["-5"],
            "3 x 4 = 12": ["12"],
            "Step 2: 10 − 4 = 6": ["6"],
            "(4 + 6) / 2 = 5 apples": ["5"],
            "$3 \\times 4 = 12$": ["12"],
            "\\frac{3}{4} \\cdot 8 = 6": ["6"],
            "3/4 + 1/4 = 4/4": ["4/4"],
            "Brenda will spend 4 boxes x $3.50 per box = $14.": ["$14"],
            "The weight difference in pounds is 2400 oz / 16 = 150 pounds.": ["150"],
            "Training cost: $1,200/month x 3 months = $3,600": ["$3,600"],
            "Since Bella is 8, so 20 - 8 = 12": ["12"],
            "so she has a total of 4 * 20 = 80 stamps": ["80"],
        }
        for text, expected in cases.items():
            self.assertEqual(spans(text), expected, text)

    def test_chained_results(self):
        self.assertEqual(spans("5 + 3 = 8 = 8"), ["8", "8"])
        self.assertEqual(spans("x = 5 + 3 = 8"), ["8"])
        self.assertEqual(spans("Area = 5 * 3 = 15 square feet"), ["15"])

    def test_never_masks_algebra_or_assignments(self):
        for text in ["x = 5", "y = x + 1", "2x + 3 = 11", "$20 + x + $5 = $25 + x.", "x2 + 3 = 5",
                     "a + b = c = 5", "a * 3 = 6", "3x + 17 = 41", "(37 + x) - 36 = 1", "5 * 3 = 15x", "50% of 80 = 40", "-5 = -5",
                     "a == 3", "if x >= 3 + 4"]:
            self.assertEqual(spans(text), [], text)

    def test_never_masks_final_answers_code_or_boxed(self):
        for text in ["#### 5 + 3 = 8", "The answer is: 2 + 2 = 4", "\\boxed{2 + 3 = 5}",
                     "Here:\n```python\nprint(2 + 3 = 5)\nx = 4 * 2 = 8\n```\n", "use `a + 1 * 2 = 3` here"]:
            self.assertEqual(spans(text), [], text)
        # outside the fence still masked
        self.assertEqual(spans("```\n1 + 1 = 2\n```\nSo 2 * 3 = 6"), ["6"])

    def test_lhs_rules(self):
        self.assertEqual(is_arithmetic_lhs(b"so 3 * 4 "), b"3 * 4")
        self.assertIsNone(is_arithmetic_lhs(b"x "))
        self.assertIsNone(is_arithmetic_lhs(b"2x + 3 "))
        self.assertIsNone(is_arithmetic_lhs(b"f(x) = 3 * k "))
        self.assertIsNone(is_arithmetic_lhs(b"\\sqrt{16} + 1 "))
        self.assertEqual(is_arithmetic_lhs(b"Q1 = (7 + 8) / 2 "), b"(7 + 8) / 2")


class ByteTokenizer:
    """Byte-level stub with a few merged tokens and the nanochat specials (ids >= 300)."""
    MERGED = {256: b"333", 257: b" $", 258: b"%)"}
    SPECIALS = ["<|bos|>", "<|user_start|>", "<|user_end|>", "<|assistant_start|>", "<|assistant_end|>",
                "<|python_start|>", "<|python_end|>", "<|output_start|>", "<|output_end|>"]

    def get_vocab_size(self):
        return 300 + len(self.SPECIALS)

    def decode_single_token_bytes(self, i):
        if i < 256:
            return bytes([i])
        if i in self.MERGED:
            return self.MERGED[i]
        if i >= 300:
            return self.SPECIALS[i - 300].encode()
        return b"?"

    def encode_special(self, name):
        return 300 + self.SPECIALS.index(name)

    def get_bos_token_id(self):
        return 300

    def encode(self, text):
        b, out, i = text.encode(), [], 0
        while i < len(b):
            for tid, piece in self.MERGED.items():
                if b.startswith(piece, i):
                    out.append(tid)
                    i += len(piece)
                    break
            else:
                out.append(b[i])
                i += 1
        return out

    def render_conversation(self, conversation, max_tokens=2048):
        ids, mask = [300], [0]
        for m in conversation["messages"]:
            if m["role"] == "user":
                body = [301] + self.encode(m["content"]) + [302]
                ids += body
                mask += [0] * len(body)
            else:
                body = self.encode(m["content"])
                ids += [303] + body + [304]
                mask += [0] + [1] * len(body) + [1]
        return ids[:max_tokens], mask[:max_tokens]


def masked_text(tok, ids, mask, new_mask):
    return b"".join(tok.decode_single_token_bytes(t) for t, m, n in zip(ids, mask, new_mask) if m and not n)


class TokenMapping(unittest.TestCase):

    def setUp(self):
        self.tok = ByteTokenizer()
        self.masker = InlineResultMasker(self.tok)

    def conv(self, user, assistant):
        return {"messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]}

    def test_multi_token_number_and_shared_context(self):
        ids, mask = self.tok.render_conversation(self.conv("90 * 37 = ?", "90 * 37 = 3330\n#### 3330"))
        new = self.masker.apply(ids, mask)
        self.assertEqual(masked_text(self.tok, ids, mask, new), b"3330")
        # "=" and the following space stay supervised; the user copy and the final answer are untouched
        eq = [i for i, t in enumerate(ids) if t == ord("=") and mask[i]]
        self.assertEqual(len(eq), 1)
        self.assertEqual((new[eq[0]], new[eq[0] + 1]), (1, 1))
        self.assertEqual(ids[eq[0] + 1], ord(" "))
        self.assertEqual(sum(mask) - sum(new), 2)  # "333" + "0"

    def test_money_and_percent_boundaries(self):
        ids, mask = self.tok.render_conversation(self.conv("q", "3 * $15 = $45 and 1 + 1 = 20%) ok"))
        new = self.masker.apply(ids, mask)
        # the stub merges " $" into one token that starts before the number, so it keeps its supervision
        self.assertIn(257, ids)
        self.assertEqual(new[ids.index(257)], 1)
        self.assertEqual(masked_text(self.tok, ids, mask, new), b"4520")
        self.assertIn(258, ids)  # "%)" token kept supervised
        self.assertEqual(new[ids.index(258)], 1)

    def test_unsupervised_and_specials_never_changed(self):
        ids, mask = self.tok.render_conversation(self.conv("2 + 2 = 4", "ok"))
        self.assertEqual(self.masker.apply(ids, mask), mask)

    def test_source_gating(self):
        class Task:
            def __init__(self, path, rows):
                self.filepath, self.rows = path, rows

            def __len__(self):
                return len(self.rows)

        tasks = [Task("/b/data/sft/gsm8k_full/train.jsonl", [0, 1]),
                 Task("/b/data/sft/metamathqa_full/train.jsonl", [0, 1, 2])]
        mix = SimpleNamespace(tasks=tasks, starts=[0, 2, 5], order=list(range(5)))
        ids, mask = self.tok.render_conversation(self.conv("q", "2 * 3 = 6"))
        self.assertIs(self.masker(mix, 1, ids, mask), mask)  # gsm8k: untouched, same object
        self.assertNotEqual(self.masker(mix, 3, ids, mask), mask)  # metamathqa: masked
        self.assertEqual(self.masker.source_of(mix, 4), "metamathqa_full")


def generator(source_text, dataset, tok, masker=None):
    node = next(n for n in ast.parse(source_text).body
                if isinstance(n, ast.FunctionDef) and n.name == "sft_data_generator_bos_bestfit")
    ns = dict(torch=torch, args=SimpleNamespace(max_seq_len=63, device_batch_size=4, num_iterations=10),
              train_dataset=dataset, val_dataset=dataset, ddp_rank=0, ddp_world_size=1, grad_accum_steps=1,
              device=torch.device("cpu"), device_type="cpu", tokenizer=tok, last_step=False, approx_progress=0.,
              current_epoch=1)
    if masker is not None:
        ns["inline_result_masker"] = masker
    exec(compile(ast.Module(body=[node], type_ignores=[]), "gen", "exec"), ns)
    return ns["sft_data_generator_bos_bestfit"]("train")


class ChatSftWiring(unittest.TestCase):

    def test_flag_default_off_and_control_generator_hash(self):
        from scripts.calcmask_campaign import control_generator_source
        src = (ROOT / "scripts/chat_sft_ablation.py").read_text()
        self.assertIn('parser.add_argument("--mask-inline-results", type=int, default=0, choices=[0, 1]', src)
        current, control = control_generator_source(SPEC)  # raises unless current minus the block == control
        self.assertNotEqual(current, control)

    def test_mask_off_bit_identical_and_mask_on_only_removes_digit_targets(self):
        from scripts.calcmask_campaign import control_generator_source
        current, control = control_generator_source(SPEC)
        tok = ByteTokenizer()
        rows = [{"messages": [{"role": "user", "content": f"q{i}"},
                              {"role": "assistant", "content": f"{i} * 3 = {3 * i}. so {i} + 1 = {i + 1}"}]}
                for i in range(40)]

        class Data:
            tasks = [SimpleNamespace(filepath="/b/data/sft/smoltalk_full/train.jsonl")]
            starts, order = [0, 40], list(range(40))

            def __len__(self):
                return 40

            def __getitem__(self, i):
                return rows[i]

        data = Data()
        masker = InlineResultMasker(tok)
        a, b, c = generator(control, data, tok), generator(current, data, tok), generator(current, data, tok, masker)
        removed = 0
        for _ in range(6):
            (xa, ya), (xb, yb), (xc, yc) = next(a), next(b), next(c)
            self.assertTrue(torch.equal(xa, xb) and torch.equal(ya, yb))
            self.assertTrue(torch.equal(xa, xc))
            changed = yc != ya
            self.assertTrue(bool((yc[changed] == -1).all()))
            self.assertTrue(all(chr(t).isdigit() for t in ya[changed].tolist()))
            removed += int(changed.sum())
        self.assertGreater(removed, 0)


class Admission(unittest.TestCase):

    def test_overrides(self):
        from scripts.sft_mixture_screen import parse_overrides, fixed_sft, FIXED_SFT
        o = parse_overrides(["model-tag=P", "model-step=5176", "save-every=-1"])
        self.assertEqual(fixed_sft(o)["model-tag"], "P")
        self.assertEqual(fixed_sft(None), FIXED_SFT)
        for bad in (["lr=1"], ["model-tag=a", "model-tag=b"], ["model-tag="], ["mixture=x"]):
            with self.assertRaises(ValueError):
                parse_overrides(bad)

    def test_recipes_pass_admission_flag_check(self):
        from scripts.sft_mixture_screen import check_recipe
        recipes = sorted((ROOT / "configs/experiments").glob("20261210-achkrou-c5-*.json"))
        self.assertTrue(recipes)
        for path in recipes:
            recipe = json.loads(path.read_text())
            stage = {s["name"]: s for s in recipe["stages"]}
            if "packing-admission" not in stage:
                continue
            args = stage["packing-admission"]["args"]
            admit = {a[2:].split("=", 1)[0]: a.split("=", 1)[1] for a in args
                     if a.startswith(("--mixture=", "--steps="))}
            extras = [a.split("=", 1)[1] for a in stage["packing-admission"]["args"] if a.startswith("--sft-extra=")]
            overrides = [a.split("=", 1)[1] for a in stage["packing-admission"]["args"]
                         if a.startswith("--fixed-override=")]
            from scripts.sft_mixture_screen import parse_extra, parse_overrides
            replay = json.loads(path.read_text())
            if extras:  # executed as scripts.chat_sft at 9ee2aa7; on this branch the flags live in the ablation entry
                for s in replay["stages"]:
                    if s["module"] == "scripts.chat_sft":
                        s["module"] = "scripts.chat_sft_ablation"
                with tempfile.TemporaryDirectory() as d:  # the control chat_sft.py does not take the extra flags
                    Path(d, "recipe.json").write_text(path.read_text())
                    with self.assertRaises(ValueError):
                        check_recipe(Path(d), admit["mixture"], int(admit["steps"]), parse_extra(extras),
                                     parse_overrides(overrides))
            with tempfile.TemporaryDirectory() as d:
                Path(d, "recipe.json").write_text(json.dumps(replay))
                check_recipe(Path(d), admit["mixture"], int(admit["steps"]), parse_extra(extras),
                             parse_overrides(overrides))
            self.assertEqual(parse_overrides(overrides)["model-tag"], SPEC["parent"])
            names = [i["destination"] for i in recipe["inputs"]]
            for f in ("model_005176.pt", "meta_005176.json", "optim_005176_rank0.pt"):
                self.assertIn(f"base_checkpoints/{SPEC['parent']}/{f}", names)


if __name__ == "__main__":
    unittest.main()


class DeclaredLimits(unittest.TestCase):

    def test_limit_overrides(self):
        from scripts.sft_mixture_screen import declared_limits, parse_limit_overrides, parse_mixture, LIMITS
        self.assertEqual(declared_limits(None), LIMITS)
        o = parse_limit_overrides(["gsm8k_full=4", "mbpp_full=8"])
        lim = declared_limits(o)
        self.assertEqual((lim["gsm8k_full"], lim["mbpp_full"], lim["smoltalk_full"]), (4, 8, 1))
        mix = SPEC["arms"]["rep48"]["mixture"]
        parse_mixture(mix, lim)
        with self.assertRaises(ValueError):
            parse_mixture(mix)  # the team cap rejects it unless declared
        for bad in (["gsm8k_full=1"], ["unknown=3"], ["gsm8k_full=x"], ["gsm8k_full=4", "gsm8k_full=5"]):
            with self.assertRaises(ValueError):
                parse_limit_overrides(bad)

    def test_histogram(self):
        from scripts.sft_mixture_screen import StreamHasher
        h = StreamHasher(1, count_rows=True)
        h(1, [("gsm8k_full", 1), ("gsm8k_full", 1), ("mbpp_full", 2)])
        h(2, [("gsm8k_full", 1), ("gsm8k_full", 3)])
        self.assertEqual(h.histogram(), {"gsm8k_full": {"1": 1, "3": 1}, "mbpp_full": {"1": 1}})
        self.assertIsNone(StreamHasher(1).rows)
