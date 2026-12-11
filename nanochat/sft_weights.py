"""Optional per-token SFT loss weights for native calculator tool calls (campaign 3, achkrou).

Used by scripts/chat_sft.py only when --tool-call-weight differs from 1.0. With the default (1.0) chat_sft keeps its
original `loss = model(x, y)` call, so default training is unchanged.

Weighted tokens are the supervised targets <|python_start|>, the expression tokens and <|python_end|> of every
calculator call (exactly the call tokens render_conversation already supervises). Calculator outputs
(<|output_start|> ... <|output_end|>) stay masked, and every other supervised target keeps weight 1.

Normalization: the weighted sum is divided by the number of supervised targets in the micro-batch (the same
denominator as the default mean cross-entropy), not by the sum of weights. At weight 1 this is the default loss;
at weight w only the call tokens' gradients are scaled by w, and every other token's gradient is unchanged.
Dividing by the sum of weights would instead shrink all other tokens' gradients in call-dense micro-batches,
coupling the effective learning rate to data composition.
"""
import torch


def tool_call_mask(inputs, targets, python_start, python_end):
    """Boolean (B, T): target position i is a token of a calculator call (start, expression or end).

    The target token at position i is the input token at i + 1; the last column is taken from `targets`
    (where it only matters if that target is supervised). Rows start at conversation boundaries and the native
    packer never splits a conversation, so calls do not span rows.
    """
    nxt = torch.empty_like(targets)
    nxt[:, :-1] = inputs[:, 1:].to(targets.dtype)
    nxt[:, -1] = targets[:, -1]
    is_start = (nxt == python_start).int()
    is_end = (nxt == python_end).int()
    opened = is_start.cumsum(1)
    closed_before = is_end.cumsum(1) - is_end  # calls closed strictly before this position
    return (opened - closed_before) > 0


def tool_call_weights(inputs, targets, python_start, python_end, weight):
    """Float (B, T) weights: `weight` on supervised call tokens, 1.0 on other supervised targets, 0 on masked."""
    supervised = targets != -1
    in_call = tool_call_mask(inputs, targets, python_start, python_end)
    w = torch.where(in_call, torch.full_like(targets, 0, dtype=torch.float32) + float(weight),
                    torch.ones_like(targets, dtype=torch.float32))
    return w * supervised.float()


def weighted_sft_loss(per_token_loss, inputs, targets, python_start, python_end, weight):
    """(weighted loss, unweighted mean loss) from per-token cross-entropy (0 at ignored targets).

    weighted = sum(w * ce) / N_supervised. The unweighted mean equals the default loss and is used for logging,
    so the logged train loss stays comparable with unweighted runs.
    """
    ce = per_token_loss.view_as(targets)
    n = (targets != -1).sum()
    w = tool_call_weights(inputs, targets, python_start, python_end, weight)
    return (ce * w).sum() / n, ce.sum() / n
