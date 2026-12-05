"""Figures (static PNG and PDF, white surface, for the poster and the report).

Design choices, fixed here so every figure of the project looks the same:

* Colour identifies a SERIES and follows the entity: a rule keeps its colour in every figure
  (:data:`SERIES_COLORS`), whatever the subset shown. The order is a validated colour-blind-safe
  sequence; do not reorder or add hues. Reference points (exact rule, oracle, chance) are drawn
  in ink or grey, not in a series colour.
* Text is always in ink, never in the series colour. Every figure with two or more series has a
  legend; values are labelled directly where they do not collide.
* One axis per panel. Two measures get two panels.
* Each figure is saved next to a table of the same numbers (the caller writes it), because some
  of the series colours are light on a white page.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

INK = "#191919"
INK_SECONDARY = "#666666"
GRID = "#e6e6e6"
NEUTRAL = "#9c9c9c"
SURFACE = "#ffffff"

# categorical slots, in their fixed order
_SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]

SERIES_ORDER = ["judi", "autojudge", "fly", "topk", "selfjudge", "entropy", "margin", "other"]
SERIES_COLORS = {name: _SLOTS[i] for i, name in enumerate(SERIES_ORDER)}
SERIES_LABELS = {
    "judi": "JuDi (KL)",
    "autojudge": "AutoJudge",
    "fly": "FLy",
    "topk": "top-k",
    "selfjudge": "SelfJudge",
    "entropy": "entropy gate",
    "margin": "margin",
    "other": "other",
}

GROUP_COLORS = {"free": _SLOTS[0], "trained": _SLOTS[1]}
GROUP_LABELS = {"free": "free signal (nothing to train)", "trained": "trained judge"}


def _plt():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.size": 10,
            "text.color": INK,
            "axes.labelcolor": INK_SECONDARY,
            "axes.edgecolor": GRID,
            "axes.linewidth": 1.0,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.axisbelow": True,
            "grid.color": GRID,
            "grid.linewidth": 1.0,
            "grid.linestyle": "-",
            "xtick.color": INK_SECONDARY,
            "ytick.color": INK_SECONDARY,
            "xtick.labelcolor": INK_SECONDARY,
            "ytick.labelcolor": INK,
            "legend.frameon": False,
            "figure.facecolor": SURFACE,
            "axes.facecolor": SURFACE,
            "savefig.facecolor": SURFACE,
            "lines.linewidth": 2.0,
            "lines.solid_capstyle": "round",
            "lines.solid_joinstyle": "round",
        }
    )
    return plt


def _save(fig: Any, path: Path | str) -> List[str]:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    written = []
    for suffix in (".png", ".pdf"):
        target = path.with_suffix(suffix)
        fig.savefig(target, dpi=200, bbox_inches="tight")
        written.append(str(target))
    import matplotlib.pyplot as plt

    plt.close(fig)
    return written


def plot_signal_ranking(
    rows: Sequence[Dict[str, Any]],
    path: Path | str,
    trained: Sequence[str] = (),
    labels: Optional[Dict[str, str]] = None,
    recall: float = 0.9,
    title: str = "Which signal tells harmful from harmless mismatches?",
    subtitle: str = "",
) -> List[str]:
    """Two panels, one row per signal, sorted by AUROC: the AUROC with its interval, and the
    share of harmless mismatches accepted when 90% of the harmful ones are rejected."""
    plt = _plt()
    labels = labels or {}
    key = f"accept_at_recall_{recall:g}"
    rows = sorted(rows, key=lambda r: r["auroc"])  # best at the top of a horizontal chart
    names = [labels.get(r["signal"], r["signal"]) for r in rows]
    groups = ["trained" if r["signal"] in set(trained) else "free" for r in rows]
    y = list(range(len(rows)))
    height = max(2.6, 0.34 * len(rows) + 1.3)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, height), sharey=True, gridspec_kw={"wspace": 0.12})

    def panel(ax, value_key, ci_key, fmt, xlabel, lo, hi, reference=None):
        for yi, row, group in zip(y, rows, groups):
            value = row[value_key]
            ci = row.get(ci_key)
            if ci and all(v == v for v in ci):
                ax.plot(ci, [yi, yi], color=GROUP_COLORS[group], linewidth=2.0, alpha=0.45, zorder=2)
            ax.plot([value], [yi], marker="o", markersize=8, color=GROUP_COLORS[group],
                    markeredgecolor=SURFACE, markeredgewidth=1.5, linestyle="none", zorder=3)
            edge = ci[1] if ci and ci[1] == ci[1] else value
            ax.annotate(fmt(value), (edge, yi), xytext=(7, 0), textcoords="offset points",
                        va="center", ha="left", fontsize=9, color=INK)
        if reference is not None:
            ax.axvline(reference, color=NEUTRAL, linewidth=1.0, zorder=1)
            ax.annotate("chance", (reference, len(rows) - 0.4), xytext=(4, 0), textcoords="offset points",
                        fontsize=8.5, color=INK_SECONDARY, va="bottom")
        ax.set_xlim(lo, hi)
        ax.set_xlabel(xlabel)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0)

    lows = [r.get("auroc_ci", [r["auroc"]])[0] for r in rows] + [r["auroc"] for r in rows]
    lo = min(0.45, min(v for v in lows if v == v) - 0.03)
    panel(ax1, "auroc", "auroc_ci", lambda v: f"{v:.3f}", "AUROC against the search labels", lo, 1.08, reference=0.5)
    panel(ax2, key, key + "_ci", lambda v: f"{100 * v:.0f}%",
          f"harmless mismatches accepted at {recall:.0%} recall of harmful ones", -0.02, 1.14)
    ax2.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{100 * v:.0f}%"))
    ax1.set_yticks(y)
    ax1.set_yticklabels(names)
    ax1.set_ylim(-0.6, len(rows) - 0.2)
    handles = [
        plt.Line2D([], [], marker="o", markersize=8, linestyle="none", color=GROUP_COLORS[g],
                   markeredgecolor=SURFACE, label=GROUP_LABELS[g])
        for g in ("trained", "free") if g in groups
    ]
    # title block, stacked above the left panel: title, subtitle, legend
    offset = 6
    if len(handles) > 1:
        ax1.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, handletextpad=0.3,
                   columnspacing=1.6, borderaxespad=0.2)
        offset += 22
    if subtitle:
        ax1.annotate(subtitle, (0, 1), xycoords="axes fraction", xytext=(0, offset), textcoords="offset points",
                     ha="left", va="bottom", fontsize=9.5, color=INK_SECONDARY)
        offset += 17
    ax1.annotate(title, (0, 1), xycoords="axes fraction", xytext=(0, offset), textcoords="offset points",
                 ha="left", va="bottom", fontsize=13, fontweight="bold", color=INK)
    return _save(fig, path)


def plot_roc(
    curves: Dict[str, Dict[str, List[float]]],
    path: Path | str,
    aurocs: Optional[Dict[str, float]] = None,
    labels: Optional[Dict[str, str]] = None,
    title: str = "ROC curves against the search labels",
) -> List[str]:
    """At most eight curves, coloured by slot in the order given."""
    plt = _plt()
    labels = labels or {}
    aurocs = aurocs or {}
    if len(curves) > len(_SLOTS):
        raise ValueError(f"at most {len(_SLOTS)} curves; fold the rest or make several panels")
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    ax.plot([0, 1], [0, 1], color=NEUTRAL, linewidth=1.0, zorder=1)
    for color, (name, curve) in zip(_SLOTS, curves.items()):
        text = labels.get(name, name)
        if name in aurocs:
            text += f"  ({aurocs[name]:.3f})"
        ax.plot(curve["fpr"], curve["tpr"], color=color, label=text, zorder=3)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.01)
    ax.set_aspect("equal")
    ax.set_xlabel("share of harmless mismatches rejected (false positive rate)")
    ax.set_ylabel("share of harmful mismatches rejected (recall)")
    ax.set_title(title)
    ax.legend(loc="upper left", bbox_to_anchor=(1.04, 1.0), borderaxespad=0.0, title="signal (AUROC)", alignment="left")
    return _save(fig, path)


def plot_costs(
    summary: Dict[str, Any],
    path: Path | str,
    title: str = "Target passes per answer",
    subtitle: str = "",
) -> List[str]:
    """Three bars: the target alone, the exact rule, the oracle."""
    plt = _plt()
    items = [("target alone", summary["cost_target"]), ("exact rule", summary["cost_exact"]), ("oracle", summary["cost_oracle"])]
    fig, ax = plt.subplots(figsize=(7.2, 2.4))
    ys = list(range(len(items)))[::-1]
    for yi, (name, value) in zip(ys, items):
        ax.barh(yi, value, height=0.42, color=_SLOTS[0], zorder=3)
        ax.annotate(f"{value:.1f}", (value, yi), xytext=(6, 0), textcoords="offset points", va="center", fontsize=9.5, color=INK)
    ax.set_yticks(ys)
    ax.set_yticklabels([name for name, _ in items])
    ax.set_xlim(0, max(v for _, v in items) * 1.12)
    ax.set_xlabel("mean number of target passes per answer")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    ax.set_title(title)
    if subtitle:
        ax.annotate(subtitle, (0, 1.0), xycoords="axes fraction", xytext=(0, 3), textcoords="offset points",
                    fontsize=9, color=INK_SECONDARY, va="bottom")
        ax.set_title(title, pad=20)
    return _save(fig, path)


def plot_fidelity_vs_cost(
    curves: Dict[str, List[Dict[str, Any]]],
    path: Path | str,
    noise_floor: Optional[float] = None,
    oracle: Optional[Dict[str, float]] = None,
    title: str = "Answers changed against target passes saved",
    subtitle: str = "",
) -> List[str]:
    """The main figure. ``curves[rule]`` is a list of runs (one per threshold) with ``saved`` and
    ``flip`` in [0, 1], optionally ``flip_ci``. The exact rule sits at (0, noise floor)."""
    plt = _plt()
    fig, ax = plt.subplots(figsize=(7.6, 5.0))
    if noise_floor is not None:
        ax.axhspan(0, 100 * noise_floor, color=GRID, zorder=0)
        ax.plot([0], [100 * noise_floor], marker="o", markersize=9, color=INK, markeredgecolor=SURFACE,
                markeredgewidth=1.5, linestyle="none", zorder=5, label="exact rule (noise floor)")
    for name in [n for n in SERIES_ORDER if n in curves] + [n for n in curves if n not in SERIES_ORDER]:
        runs = sorted(curves[name], key=lambda r: r["saved"])
        color = SERIES_COLORS.get(name, SERIES_COLORS["other"])
        xs, ys = [100 * r["saved"] for r in runs], [100 * r["flip"] for r in runs]
        for r, x in zip(runs, xs):
            if r.get("flip_ci"):
                ax.plot([x, x], [100 * r["flip_ci"][0], 100 * r["flip_ci"][1]], color=color, linewidth=1.5, alpha=0.4, zorder=2)
        ax.plot(xs, ys, color=color, marker="o", markersize=8, markeredgecolor=SURFACE, markeredgewidth=1.5,
                label=SERIES_LABELS.get(name, name), zorder=3)
    if oracle is not None:
        ax.plot([100 * oracle["saved"]], [100 * oracle["flip"]], marker="D", markersize=9, color=INK,
                markeredgecolor=SURFACE, markeredgewidth=1.5, linestyle="none", zorder=5, label="oracle")
    ax.set_xlabel("target passes saved with respect to the exact rule (%)")
    ax.set_ylabel("answers that differ from the target's (%)")
    top = max(ax.get_ylim()[1], 1.0)
    ax.set_ylim(-0.04 * top, top)
    left, right = ax.get_xlim()
    ax.set_xlim(min(left, -0.03 * max(right, 1.0)), right)
    ax.set_title(title, pad=20 if subtitle else 6)
    if subtitle:
        ax.annotate(subtitle, (0, 1.0), xycoords="axes fraction", xytext=(0, 3), textcoords="offset points",
                    fontsize=9, color=INK_SECONDARY, va="bottom")
    ax.legend(loc="upper left", bbox_to_anchor=(1.03, 1.0), borderaxespad=0.0, alignment="left")
    return _save(fig, path)
