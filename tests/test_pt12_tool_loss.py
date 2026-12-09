import unittest
import torch
import torch.nn.functional as F
from scripts.pt12_tool_loss import weighted_tool_loss

TOOL = 7


class ToolLossTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(0)
        self.logits = torch.randn(2, 5, 11)
        self.y = torch.tensor([[1, TOOL, 3, -1, -1], [TOOL, 2, -1, 4, 5]])
        self.tl = F.cross_entropy(self.logits.view(-1, 11), self.y.view(-1), ignore_index=-1, reduction="none").view_as(self.y)

    def test_weight_one_equals_original_mean(self):
        ref = F.cross_entropy(self.logits.view(-1, 11), self.y.view(-1), ignore_index=-1)
        self.assertTrue(torch.allclose(weighted_tool_loss(self.tl, self.y, TOOL, 1.0), ref))

    def test_only_tool_tokens_get_extra_weight(self):
        n = (self.y != -1).sum()
        extra = self.tl[self.y == TOOL].sum() * 9 / n
        self.assertTrue(torch.allclose(weighted_tool_loss(self.tl, self.y, TOOL, 10.0),
                                       weighted_tool_loss(self.tl, self.y, TOOL, 1.0) + extra))

    def test_ignored_positions_never_count(self):
        tl = self.tl.clone(); tl[self.y == -1] = 123.0  # garbage at ignored positions must not matter
        self.assertTrue(torch.allclose(weighted_tool_loss(self.tl, self.y, TOOL, 10.0),
                                       weighted_tool_loss(tl, self.y, TOOL, 10.0)))


if __name__ == "__main__":
    unittest.main()
