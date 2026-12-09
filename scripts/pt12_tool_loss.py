"""PT12: SFT cross-entropy with extra weight on supervised <|python_start|> targets.

Motivation: the SFT model completes calculator calls correctly when one is opened (team calculator audit,
2026-12-05) but almost never opens one by itself (PT08 diagnostic: 0/200 arithmetic answers). Token-weighted
SFT (Rho-1, NeurIPS 2024; Critical Token Fine-Tuning, 2025) emphasizes decisive tokens. Here only the decision
token is up-weighted; the data, mixture and every other token's gradient stay as in the control.
"""
import torch


def weighted_tool_loss(token_loss, targets, tool_id, weight):
    """token_loss: per-position CE (B, T), 0 at ignored positions (-1 targets).
    Normalized by the number of supervised tokens, like the original mean, so weight=1 gives the original loss."""
    valid = targets != -1
    weights = valid.float() + (weight - 1.0) * (targets == tool_id).float()
    return (token_loss * weights).sum() / valid.sum().clamp_min(1)
