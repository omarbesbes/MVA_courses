"""Report V2, Figure 2: the two pictures of a representation, and why attention suggests the second.

Run from code/: python figures/fig_v2_proposal.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.dirname(__file__))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Polygon  # noqa: E402

from rh.plotstyle import set_talk_style, BLUE, FULL, INK, INK2, LIGHT_BLUE, ORANGE, panel_letter, setup  # noqa: E402
from fig_v2_common import TALK, save_v2  # noqa: E402

(set_talk_style if TALK else setup)()
FS = 9 if TALK else 7
fig, axes = plt.subplots(1, 3, figsize=(5.9, 1.75) if TALK else (FULL, 1.75), gridspec_kw={"width_ratios": [1.0, 1.75, 1.05]})
for ax in axes:
    ax.set_aspect("equal"); ax.axis("off")


def arrow(ax, p, q, color, lw=1.3):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=8, color=color, lw=lw, shrinkA=0, shrinkB=0))


# (a) a sparse sum of directions
ax = axes[0]
d = {1: np.array([1.6, 0.3]), 2: np.array([0.4, 1.5]), 3: np.array([-0.9, 1.0])}
for k, v in d.items():
    arrow(ax, (0, 0), v, ORANGE)
    ax.text(*(v * 1.13 + np.array([0.0, 0.02])), f"$d_{k}$", ha="center", va="center", color=INK)
x = 0.8 * d[1] + 0.6 * d[2]
ax.plot([0.8 * d[1][0], x[0]], [0.8 * d[1][1], x[1]], color=INK2, lw=0.7, ls=(0, (3, 2)))
ax.plot([0.6 * d[2][0], x[0]], [0.6 * d[2][1], x[1]], color=INK2, lw=0.7, ls=(0, (3, 2)))
ax.plot(*x, "o", color=INK, ms=4)
ax.text(x[0] + 0.08, x[1] + 0.1, r"$x=0.8\,d_1+0.6\,d_2$", color=INK, fontsize=FS)
ax.plot(0, 0, "o", color=INK2, ms=2)
ax.set_xlim(-1.1, 2.3); ax.set_ylim(-0.3, 1.9)
panel_letter(ax, "a", x=0.02, y=0.98)

# (b) one point per polytope, added
ax = axes[1]
P1 = np.array([[0, 0], [1.2, 0], [0, 1.2]])
s = np.array([1.4, 0.7])
off2, off3 = np.array([1.9, 0.0]), np.array([4.0, 0.0])
ax.add_patch(Polygon(P1, closed=True, facecolor=BLUE, alpha=0.18, edgecolor=BLUE, lw=1.2))
p = np.array([0.4, 0.4]); ax.plot(*p, "o", color=BLUE, ms=3.5)
ax.text(p[0] + 0.08, p[1] + 0.06, "$p$", color=INK)
ax.text(0.45, -0.25, r"$\mathcal{P}_1$", ha="center", va="top", color=INK)
ax.text(1.65, 0.45, r"$\oplus$", ha="center", va="center", fontsize=11, color=INK)
ax.plot([off2[0], off2[0] + s[0]], [0, s[1]], color=BLUE, lw=2.0, solid_capstyle="round")
q = 0.5 * s; ax.plot(off2[0] + q[0], q[1], "o", color=BLUE, ms=3.5)
ax.text(off2[0] + q[0] - 0.02, q[1] + 0.12, "$q$", color=INK, ha="right")
ax.text(off2[0] + 0.7, -0.25, r"$\mathcal{P}_2$", ha="center", va="top", color=INK)
ax.text(3.65, 0.45, "$=$", ha="center", va="center", fontsize=11, color=INK)
S = np.array([[0, 0], [1.2, 0], [2.6, 0.7], [1.4, 1.9], [0, 1.2]]) + off3
ax.add_patch(Polygon(S, closed=True, facecolor=LIGHT_BLUE, alpha=0.35, edgecolor=BLUE, lw=1.2))
ax.add_patch(Polygon(P1 + off3, closed=True, fill=False, edgecolor=BLUE, lw=0.6, ls=(0, (3, 2))))
pq = p + q + off3; ax.plot(*pq, "o", color=INK, ms=4)
ax.text(pq[0] + 0.1, pq[1] + 0.05, "$p+q$", color=INK)
ax.text(off3[0] + 1.3, -0.25, r"$\mathcal{P}_1\oplus\mathcal{P}_2$", ha="center", va="top", color=INK)
ax.set_xlim(-0.2, 6.8); ax.set_ylim(-0.3, 2.0)
panel_letter(ax, "b", x=0.01, y=0.98)

# (c) one attention head
ax = axes[2]
Vv = np.array([[0, 0], [2.4, 0.4], [1.8, 2.0], [0.3, 1.5]])
al = np.array([0.1, 0.3, 0.4, 0.2])
y = al @ Vv
ax.add_patch(Polygon(Vv, closed=True, facecolor=BLUE, alpha=0.15, edgecolor=BLUE, lw=1.2))
offs = [(-0.12, -0.18, "right"), (0.12, -0.18, "left"), (0.12, 0.08, "left"), (-0.12, 0.08, "right")]
for k, (v, a, (dx, dy, ha)) in enumerate(zip(Vv, al, offs), start=1):
    ax.plot(*v, "o", color=BLUE, ms=3.5)
    ax.text(v[0] + dx, v[1] + dy, f"$v_{k}$ ({a:.1f})", color=INK, ha=ha, fontsize=FS)
ax.plot(*y, "o", color=INK, ms=4)
ax.text(y[0] + 0.1, y[1] - 0.25, "$y$", color=INK)
ax.set_xlim(-0.8, 3.2); ax.set_ylim(-0.3, 2.2)
panel_letter(ax, "c", x=0.02, y=0.98)

fig.subplots_adjust(wspace=0.05)
save_v2(fig, "fig_proposal")
print("y =", y)
