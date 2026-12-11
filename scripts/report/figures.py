"""Report figures (rubric D), from committed records only. Needs matplotlib (the repo's `dev` group, uv.lock 3.10.9):

    uv run --no-project --python 3.10 --with matplotlib==3.10.9 python -m scripts.report.figures

Reads experiments/report/data/noise.json (python -m scripts.report.noise), the per-problem outputs, the mixture-study
records (experiments/records/*/metrics/final.json) and tool-call metrics (experiments/records/*/metrics/tool_metrics.json) and RL reward curves (experiments/report/data/rl_curves.json,
parsed from the sealed RL logs whose SHA256 it records).
Writes experiments/report/figures/*.pdf and *.png. Error bars: +-1 binomial standard error of the plotted score
(noise.json); replicate points are drawn individually.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from scripts.report.common import ROOT, DATA, OUT, SUBSETS

FIG = OUT / "figures"
NOISE = json.loads((DATA / "noise.json").read_text())
CK = NOISE["checkpoints"]
SUB_LABEL = {"arithmetic": "Arithmetic", "gsm8k_easy": "GSM8K", "python_math": "Python Math", "mbpp_easy": "MBPP"}
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})


def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIG / f"{name}.pdf"); fig.savefig(FIG / f"{name}.png")
    plt.close(fig)


def lineage():
    groups = [("Control SFT\n(40/20/10 base)", ["control_vagrawal", "control_order0999", "control_ordertiny"]),
              ("PT10-F1\n+ control SFT", ["pt10f1_sft_f1", "pt10f1_sft_f1r"]),
              ("PT10-F1 SFT\n+ RL 2e7 math", ["rl_m20", "rl_m20r"]),
              ("PT16-D (longer PT)\n+ control SFT", ["pt16d_sft"]),
              ("PT16-D SFT\n+ RL 2e7 math", ["pt16d_rl"])]
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    for x, (name, labs) in enumerate(groups):
        vals = [CK[l]["final"] for l in labs]
        for k, l in enumerate(labs):
            ax.errorbar(x + (k - (len(labs) - 1) / 2) * 0.12, CK[l]["final"], yerr=CK[l]["se"]["final"], fmt="o",
                        color="C0" if x < 3 else "C1", capsize=2, ms=4)
        ax.hlines(sum(vals) / len(vals), x - 0.25, x + 0.25, color="gray", lw=1)
    ax.axhline(CK["rl_m20r"]["final"], ls=":", color="C2", lw=0.8)
    ax.set_xticks(range(len(groups))); ax.set_xticklabels([g[0] for g in groups], fontsize=7)
    ax.set_ylabel("Final score (%)"); ax.set_title("Final score per lineage stage (points = runs, bar = mean, ±1 SE)")
    save(fig, "fig1_lineage_final")


def subsets():
    labs = [("control_vagrawal", "Control SFT"), ("pt10f1_sft_f1", "PT10-F1 SFT"), ("rl_m20r", "+ RL 2e7 (candidate)"),
            ("pt16d_sft", "PT16-D SFT"), ("pt16d_rl", "PT16-D + RL 2e7")]
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    w = 0.16
    for k, (l, name) in enumerate(labs):
        xs = [i + (k - 2) * w for i in range(4)]
        ax.bar(xs, [CK[l]["accuracy"][s] for s in SUBSETS], w, yerr=[CK[l]["se"]["subsets"][s] for s in SUBSETS],
               capsize=1.5, label=name)
    ax.set_xticks(range(4)); ax.set_xticklabels([SUB_LABEL[s] for s in SUBSETS])
    ax.set_ylabel("Accuracy (%)"); ax.legend(fontsize=7, ncol=2); ax.set_title("Per-subset accuracy (±1 SE)")
    save(fig, "fig2_subsets")


def dose():
    pts = [(0, "pt10f1_sft_f1", "0 (SFT start)"), (1, "rl_h10x10", "1e7 math\n+ 1e7 code"), (2, "rl_m20", "2e7 math"),
           (2, "rl_m20r", "2e7 math"), (3, "rl_m30", "3e7 math")]
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.8))
    for x, l, _ in pts:
        axes[0].errorbar(x, CK[l]["final"], yerr=CK[l]["se"]["final"], fmt="o", color="C3" if l == "rl_m30" else "C0", capsize=2)
        for s, c in (("python_math", "C1"), ("arithmetic", "C2"), ("gsm8k_easy", "C4")):
            axes[1].plot(x, CK[l]["accuracy"][s], "o", color=c, ms=4)
    for s, c in (("python_math", "C1"), ("arithmetic", "C2"), ("gsm8k_easy", "C4")):
        axes[1].plot([], [], "o", color=c, label=SUB_LABEL[s])
    for a in axes:
        a.set_xticks([0, 1, 2, 3]); a.set_xticklabels(["0", "1e7+1e7", "2e7", "3e7"], fontsize=7)
        a.set_xlabel("RL sampled tokens (from PT15-F1 SFT)")
    axes[0].set_ylabel("Final score (%)"); axes[0].set_title("RL dose response (±1 SE)")
    axes[1].set_ylabel("Accuracy (%)"); axes[1].set_title("Collapse at 3e7: Python Math"); axes[1].legend(fontsize=7)
    save(fig, "fig3_rl_dose")


MIXTURE_ARMS = [("smoltalk09", "20261209-achkrou-mixture-smoltalk09-a01"), ("tiny070", "20261210-achkrou-mixture-tiny070-a02"),
                ("tiny070-smol080", "20261210-achkrou-mixture-t070s080-a01"), ("meta050", "20261210-achkrou-mixture-meta050-a01"),
                ("tiny080-smol090", "20261210-achkrou-mixture-t080s090-a01"), ("tiny085-smol095", "20261210-achkrou-c2-t085s095-a01")]


def mixture():
    rep = NOISE["replicates"]["control mixture (3 runs; 2 differ only by sampling order)"]
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    ax.axhspan(min(rep["finals"]), max(rep["finals"]), color="gray", alpha=0.2, label="control replicate range")
    ax.axhline(rep["mean"], color="gray", lw=1, label=f"control mean {rep['mean']:.2f}")
    vals = []
    for x, (name, rid) in enumerate(MIXTURE_ARMS):
        s = json.loads((ROOT / "experiments/records" / rid / "metrics/final.json").read_text())["summary"]
        v = 100 * s["final_score"]; vals.append(v)
        se = 25 * sum((a["accuracy"] * (1 - a["accuracy"]) / a["n"]) for a in s["subsets"].values()) ** 0.5
        ax.errorbar(x, v, yerr=se, fmt="o", color="C0", capsize=2)
    ax.axhline(sum(vals) / len(vals), color="C0", ls="--", lw=0.8, label=f"reductions mean {sum(vals) / len(vals):.2f}")
    ax.set_xticks(range(len(MIXTURE_ARMS))); ax.set_xticklabels([m[0] for m in MIXTURE_ARMS], fontsize=7, rotation=15)
    ax.set_ylabel("Final score (%)"); ax.legend(fontsize=7); ax.set_title("SFT mixture reductions vs the control (±1 SE)")
    save(fig, "fig4_mixture")


CALC = [("PT15-F1 SFT\n(control)", "20261210-achkrou-c4-rl-h10x10-a01", "parent"),
        ("+ mask\n+ 4x weight", "20261210-achkrou-c5-calcmask-a01", None),
        ("GSM8K x4\nMBPP x8", "20261210-achkrou-c5-rep48-a01", None),
        ("RL 2e7\n(PT15-F1)", "20261210-achkrou-c4-rl-m20r-a01", "final"),
        ("RL 2e7\n(rep48)", "20261210-achkrou-c5-rl-rep48m20-a01", "final"),
        ("RL 2e7\n(PT16-D)", "20261211-achkrou-c7-rl-pt16d-a01", "final")]


def calculator():
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    w = 0.38
    for x, (name, rid, model) in enumerate(CALC):
        t = json.loads((ROOT / "experiments/records" / rid / "metrics/tool_metrics.json").read_text())
        tools = (t["models"][model] if model else t)["tools"]
        ax.bar(x - w / 2, tools["math/arithmetic"]["tool_calls"], w, color="C2", label="Arithmetic" if x == 0 else None)
        ax.bar(x + w / 2, tools["math/gsm8k_easy"]["tool_calls"], w, color="C4", label="GSM8K" if x == 0 else None)
        ax.text(x - w / 2, 2, str(tools["math/arithmetic"]["tool_calls"]), ha="center", fontsize=6)
    ax.set_xticks(range(len(CALC))); ax.set_xticklabels([c[0] for c in CALC], fontsize=7)
    ax.set_ylabel("Calculator calls (official outputs)"); ax.legend(fontsize=7)
    ax.set_title("Calculator calls per subset (Python Math / MBPP: 0 everywhere)")
    save(fig, "fig5_calculator")


def rl_curves():
    d = json.loads((DATA / "rl_curves.json").read_text())["runs"]
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    for k, c in (("m20r", "C0"), ("m20", "C9"), ("m30", "C3"), ("h10x10", "C1"), ("pt16d", "C2"), ("rep48m20", "C4")):
        r = d[k]; w = 20
        xs = [s for s, dom in zip(r["steps"], r["domain"]) if dom == "math"]
        ys = [v for v, dom in zip(r["reward"], r["domain"]) if dom == "math"]
        sm = [sum(ys[max(0, i - w + 1):i + 1]) / len(ys[max(0, i - w + 1):i + 1]) for i in range(len(ys))]
        ax.plot(xs, sm, color=c, lw=1, label=k)
    ax.set_xlabel("RL step"); ax.set_ylabel("Mean math reward (20-step avg)")
    ax.set_title("Native RL training reward on math problems (m30 plateaus; its code eval collapses)", fontsize=8)
    ax.legend(fontsize=7, ncol=3)
    save(fig, "fig6_rl_reward")


def main():
    lineage(); subsets(); dose(); mixture(); calculator(); rl_curves()
    print("wrote", sorted(p.name for p in FIG.iterdir()))


if __name__ == "__main__":
    main()
