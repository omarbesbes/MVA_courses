"""Report V2, Figure 1: the geometry that each concept-extraction method presupposes.

One 2-D data set (non-negative, three 'corners'), factorised by five methods. In each panel the coloured
set is the set of reconstructions the method allows. Run from code/: python figures/fig_v2_dictionaries.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.dirname(__file__))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402

from rh.aa import archetypal_analysis, kmeans  # noqa: E402
from rh.plotstyle import set_talk_style, AQUA, BLUE, FULL, GRAY, INK, INK2, ORANGE, panel_letter, setup  # noqa: E402
from fig_v2_common import TALK, save_v2  # noqa: E402

rng = np.random.default_rng(3)
V = np.array([[0.55, 0.35], [2.55, 0.85], [1.05, 2.25]])
W = rng.dirichlet(0.6 * np.ones(3), size=260)
X = W @ V + 0.05 * rng.standard_normal((260, 2))
X = np.clip(X, 0.02, None)

# k-means, K = 3
km = kmeans(X, 3, n_restarts=5, seed=0)
C_km = km["centers"]
# PCA, 1 component
mu = X.mean(0)
_, _, Vt = np.linalg.svd(X - mu, full_matrices=False)
pc = Vt[0]
# NMF, 2 atoms (multiplicative updates, Lee and Seung)
H = np.abs(rng.standard_normal((2, 2))) + 0.5
Wn = np.abs(rng.standard_normal((len(X), 2))) + 0.5
for _ in range(3000):
    Wn *= (X @ H.T) / (Wn @ H @ H.T + 1e-12)
    H *= (Wn.T @ X) / (Wn.T @ Wn @ H + 1e-12)
H = H / np.linalg.norm(H, axis=1, keepdims=True)
# archetypal analysis, K = 3
aa = archetypal_analysis(X, 3, n_iter=500, n_restarts=3, seed=0)
Z_aa = aa["Z"]
# 1-sparse non-negative code with 3 atoms (gain-shape vector quantisation = spherical k-means)
U = X / np.linalg.norm(X, axis=1, keepdims=True)
atoms = U[rng.choice(len(U), 3, replace=False)]
for _ in range(100):
    lab = np.argmax(U @ atoms.T, axis=1)
    atoms = np.stack([U[lab == k].mean(0) for k in range(3)])
    atoms /= np.linalg.norm(atoms, axis=1, keepdims=True)
lab = np.argmax(U @ atoms.T, axis=1)
reach = np.array([(X[lab == k] @ atoms[k]).max() for k in range(3)])

(set_talk_style if TALK else setup)()
FS = 9 if TALK else 7
fig, axes = plt.subplots(1, 5, figsize=(5.9, 1.95) if TALK else (FULL, 1.75))
LIM = (-0.15, 2.95)
titles = ["k-means\n(centroids)", "PCA\n(a direction)", "NMF\n(a cone)",
          "archetypal analysis\n(a hull)", "sparse code, one atom\n(rays)"]
if TALK:
    titles[3], titles[4] = "archetypal\n(a hull)", "sparse, one atom\n(rays)"
for i, ax in enumerate(axes):
    ax.scatter(X[:, 0], X[:, 1], s=3.0 if TALK else 2.2, color=GRAY, alpha=0.55, lw=0, zorder=1)
    ax.plot(0, 0, marker="+", color=INK2, ms=5, mew=0.8, zorder=2)
    ax.set_xlim(*LIM); ax.set_ylim(*LIM); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#c3c2b7")
    ax.set_xlabel(titles[i], fontsize=FS, color=INK, labelpad=3)
    panel_letter(ax, "abcde"[i])
a = axes[0]
a.scatter(C_km[:, 0], C_km[:, 1], s=34, color=AQUA, edgecolor="white", lw=0.8, zorder=3)
a = axes[1]
t = np.array([-3.0, 3.0])
a.plot(mu[0] + t * pc[0], mu[1] + t * pc[1], color=ORANGE, lw=1.4, zorder=2)
a.scatter(*mu, s=22, color=ORANGE, edgecolor="white", lw=0.8, zorder=3)
a = axes[2]
R = 12.0
tri = np.array([[0, 0], R * H[0], R * H[1]])
a.add_patch(Polygon(tri, closed=True, facecolor=ORANGE, alpha=0.12, lw=0, zorder=0))
for h in H:
    a.plot([0, R * h[0]], [0, R * h[1]], color=ORANGE, lw=1.4, zorder=2)
a = axes[3]
a.add_patch(Polygon(Z_aa, closed=True, facecolor=BLUE, alpha=0.15, edgecolor=BLUE, lw=1.2, zorder=2))
a.scatter(Z_aa[:, 0], Z_aa[:, 1], s=26, color=BLUE, edgecolor="white", lw=0.8, zorder=3)
a = axes[4]
for k in range(3):
    a.plot([0, reach[k] * atoms[k, 0]], [0, reach[k] * atoms[k, 1]], color=ORANGE, lw=1.4, zorder=2)
fig.subplots_adjust(wspace=0.12)
save_v2(fig, "fig_dictionaries")
print("AA fvu %.3f, k-means fvu %.3f" % (aa["fvu"], km["fvu"]))
