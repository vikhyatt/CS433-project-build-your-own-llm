import unittest
import json
from pathlib import Path
import tempfile
from scripts.sft_forensics import read_conversations
from scripts.capture_eval import capture_rows
from scripts.code_forensics import parse_labels

class CaptureTests(unittest.TestCase):
    def test_terminal_excluded_and_cap_exhaustion(self):
        completions=[[[1,2]],[[3,4,5]], [[]]]
        rows=capture_rows([[9],[9],[9]],['a','b','c'],completions,[4,3,0],[3,3],lambda ids:str(ids))
        self.assertEqual([r['inferred_stop_reason'] for r in rows],['terminal_token','token_limit','no_generation_budget'])
        self.assertEqual(completions,[[[1,2]],[[3,4,5]],[[]]])
    def test_alignment_fails_closed(self):
        with self.assertRaises(ValueError):capture_rows([[1]],['a'],[[[2]]],[3],[],str)
    def test_samples_fail_closed(self):
        with self.assertRaises(ValueError):capture_rows([[1]],['a'],[[[],[]]],[3],[1],str)

class ModelLabelTests(unittest.TestCase):
    def test_labels_prevent_duplicate_or_ambiguous_names(self):
        self.assertEqual(parse_labels('sft384,scale85'),['sft384','scale85'])
        for value in ['a,a','../a','a,','']:
            with self.assertRaises(ValueError):parse_labels(value)

class ProfileReaderTests(unittest.TestCase):
    def test_unicode_separators_are_content_not_jsonl_boundaries(self):
        rows = [{'question': 'first\u2028second\u0085third', 'answer': 'a'}, {'messages': []}]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'train.jsonl'
            path.write_text('\n'.join(json.dumps(row, ensure_ascii=False) for row in rows) + '\n\n')
            self.assertEqual(list(read_conversations(path)), rows)

if __name__=='__main__':unittest.main()
