import unittest
from scripts.probe_domain_likelihood import conversation_rows


class FixedTokenizer:
    def render_conversation(self,doc,max_tokens):
        assert max_tokens==1025
        return [3,7,8,9],[0,0,1,1]
    def get_bos_token_id(self):return 3


class ProbeMaskTests(unittest.TestCase):
    def test_mask_shift_and_padding(self):
        x,y=conversation_rows({'messages':[]},FixedTokenizer())
        self.assertEqual(len(x),1024);self.assertEqual(len(y),1024)
        self.assertEqual(x[:4],[3,7,8,9]);self.assertEqual(y[:4],[-1,8,9,-1])
        self.assertTrue(all(v==-1 for v in y[3:]))

    def test_question_answer_shape_uses_same_rendering(self):
        self.assertEqual(conversation_rows({'question':'q','answer':'a'},FixedTokenizer()),conversation_rows({'messages':[]},FixedTokenizer()))


if __name__=='__main__':unittest.main()
