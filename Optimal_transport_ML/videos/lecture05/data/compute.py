"""
Every number of the Lecture 5 film (sliced optimal transport), computed once and written to data/l5.json
(scalars and short lists) and data/*.npz (curves, clouds, trajectories) and data/*.png (images).
The scenes read these files when they render; the narration quotes the same values (rounded as on screen).

    python data/compute.py

Fixed seeds everywhere. Exact transport between clouds: scipy's linear_sum_assignment (optimal for equal
weights). Averages over the circle: a fine uniform grid of angles (a quadrature, not a random draw).
"""
import itertools
import json
from math import gamma, sqrt, pi, log2
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
OUT = {}


def put(key, value, nd=6):
    if isinstance(value, (float, np.floating)):
        value = round(float(value), nd)
    elif isinstance(value, np.ndarray):
        value = np.round(value.astype(float), nd).tolist()
    elif isinstance(value, (list, tuple)):
        value = [round(float(v), nd) if isinstance(v, (float, np.floating, int, np.integer)) and not isinstance(v, bool)
                 else v for v in value]
    OUT[key] = value


PHI = np.linspace(0, 2 * pi, 360000, endpoint=False)          # angles for quadratures over the circle
DIRS = np.stack([np.cos(PHI), np.sin(PHI)], 1)


def slice_costs(X, Y, dirs=DIRS, p=2):
    """W_p^p between the slices of two equal-size uniform clouds, for every direction (rows of dirs)."""
    px = np.sort(X @ dirs.T, axis=0)
    py = np.sort(Y @ dirs.T, axis=0)
    return (np.abs(px - py) ** p).mean(axis=0)


def w2sq(X, Y):
    """Exact W_2^2 between two uniform clouds of the same size (optimal assignment)."""
    C = ((X[:, None, :] - Y[None, :, :]) ** 2).sum(-1)
    r, c = linear_sum_assignment(C)
    return C[r, c].mean(), c


def unit(rng, K, d):
    G = rng.standard_normal((K, d))
    return G / np.linalg.norm(G, axis=1, keepdims=True)


# =========================================================================================== chapter 1
n = 256
put("ml_n", n)
put("ml_n3", n ** 3)                         # 16 777 216
put("ml_d_img", 32 * 32 * 3)                 # 3072
put("ml_n2d", n * n * 3072)                  # cost matrix entries x coordinates
put("ml_sort", n * log2(n))                  # 2048 comparisons
put("ml_ratio", n ** 3 / (n * log2(n)))      # 8192
put("perm256_digits", int(np.sum(np.log10(np.arange(1, 257)))) + 1)   # 256! has 507 digits
put("curse_factor", [2 ** d for d in (2, 10, 50)])    # n multiplied by 2^d to halve n^(-1/d)
put("curse_dims", [2, 10, 50])
put("mem_n", 1e5)
put("mem_gb", 1e10 * 4 / 1e9)                # 40 GB in single precision

# two small clouds of 4 points (chapter 1, reused for the projected plan in chapter 6)
MU4 = np.array([[0, 0], [1, 2], [2, 0.5], [2.5, 2.5]])
NU4 = np.array([[3.5, 1], [4, 3], [5, 0], [5.5, 2]])
w4, perm4 = w2sq(MU4, NU4)
put("c4_mu", MU4)
put("c4_nu", NU4)
put("c4_perm", perm4)
put("c4_w2sq", w4)
th4 = np.array([np.cos(np.radians(30)), np.sin(np.radians(30))])
put("c4_theta_deg", 30)
put("c4_proj_mu", MU4 @ th4)
put("c4_proj_nu", NU4 @ th4)
put("c4_proj_plan_cost", np.mean((MU4 @ th4 - NU4[perm4] @ th4) ** 2))
put("c4_slice_cost", np.mean((np.sort(MU4 @ th4) - np.sort(NU4 @ th4)) ** 2))

# =========================================================================================== chapter 2
x4 = np.array([0, 3, 5, 6.0])
y4 = np.array([1, 2, 4, 9.0])
costs = sorted({float(np.mean((x4 - y4[list(pm)]) ** 2)) for pm in itertools.permutations(range(4))})
all_costs = [float(np.mean((x4 - y4[list(pm)]) ** 2)) for pm in itertools.permutations(range(4))]
put("line_x", x4)
put("line_y", y4)
put("line_w2sq", np.mean((np.sort(x4) - np.sort(y4)) ** 2))   # 3
put("line_w1", np.mean(np.abs(np.sort(x4) - np.sort(y4))))   # 1.5
put("line_nmatch", len(all_costs))                            # 24
put("line_min", min(all_costs))
put("line_max", max(all_costs))                               # 29
put("line_all_costs", sorted(all_costs))
# uncrossing two pairs: x = 0 < x' = 3, targets y' = 1 < y = 4; crossed: 0 -> 4, 3 -> 1
put("unc_crossed", (0 - 4) ** 2 + (3 - 1) ** 2)                # 20
put("unc_straight", (0 - 1) ** 2 + (3 - 4) ** 2)               # 2
put("unc_diff", 2 * (3 - 0) * (4 - 1))                         # 18
# no sorting in 2D (also the pair of exercise 2)
P2a = np.array([[0, 0], [1, 3.0]])
P2b = np.array([[1, 0], [0, 3.0]])
put("e2_a", P2a)
put("e2_b", P2b)
put("e2_sortfirst", np.mean([((P2a[0] - P2b[1]) ** 2).sum(), ((P2a[1] - P2b[0]) ** 2).sum()]))  # 9
w, perm = w2sq(P2a, P2b)
put("e2_w2sq", w)                                               # 1
assert list(perm) == [0, 1]

# =========================================================================================== chapter 3
X3 = np.array([[0, 0], [2, 1], [1, 3.0]])
th = np.array([0.6, 0.8])
th2 = np.array([1, -2.0]) / sqrt(5)
put("s3_X", X3)
put("s3_theta", th)
put("s3_proj", X3 @ th)                                        # 0, 2, 3
put("s3_theta2", th2)
put("s3_proj2", X3 @ th2)                                      # 0, 0, -2.236
put("s3_mean", X3.mean(0))                                     # (1, 4/3)
put("s3_mean_proj", X3.mean(0) @ th)                           # 5/3
# a Gaussian with covariance diag(4, 1): standard deviation of its slices
put("g_sd_axes", [2.0, 1.0])
put("g_sd_45", sqrt(4 * 0.5 + 1 * 0.5))                        # 1.58
# uniform disk: slice density (2/pi) sqrt(1 - s^2)
s = np.linspace(-1, 1, 2001)
dens = 2 / pi * np.sqrt(np.clip(1 - s ** 2, 0, None))
put("disk_val05", 2 / pi * sqrt(1 - 0.25))                     # 0.551
put("disk_var", np.trapezoid(s ** 2 * dens, s))                    # 0.25
put("disk_mass", np.trapezoid(dens, s))
put("stretch_r", 2.0)
put("stretch_cost_factor_p2", 4.0)

# =========================================================================================== chapter 4
CA = np.array([[-1, 0], [1, 0.0]])                              # the cross: mu (orange)
CB = np.array([[0, -1], [0, 1.0]])                              # nu (blue)
V = slice_costs(CA, CB)
put("cross_a", CA)
put("cross_b", CB)
put("cross_sw2sq", V.mean())                                    # 1 - 2/pi = 0.3634
put("cross_sw2sq_exact", 1 - 2 / pi)
put("cross_sw2", sqrt(V.mean()))                                # 0.6028
put("cross_w2sq", w2sq(CA, CB)[0])                              # 2
put("cross_w2", sqrt(2))
put("cross_var", V.var())                                       # 0.0947
put("cross_sd", V.std())                                        # 0.308
put("cross_max", V.max())                                       # 1
put("cross_bound", 2 / 2)                                       # W2^2 / d = 1
put("abs_sin_mean", 2 / pi)                                     # average of |sin 2phi|
for deg in (0, 25, 45, 10, 100):
    t = np.radians(deg)
    put(f"cross_cost_{deg}", (abs(np.cos(t)) - abs(np.sin(t))) ** 2)
# matchings at 10 and 100 degrees: which point of nu is matched with (-1, 0)
for deg in (10, 100):
    t = np.radians(deg)
    d_ = np.array([np.cos(t), np.sin(t)])
    ia, ib = np.argsort(CA @ d_), np.argsort(CB @ d_)
    partner = {int(ia[k]): int(ib[k]) for k in range(2)}
    put(f"cross_partner_{deg}", CB[partner[0]])                 # partner of (-1, 0)
    put(f"cross_coord_{deg}", CA @ d_)
np.savez(HERE / "cross_profile.npz", phi=PHI[::100], cost=V[::100])

# unit shift z in R^d: SW_2 = |z| / sqrt(d)
put("shift_dims", [2, 3, 10, 100])
put("shift_sw2", [1 / sqrt(d) for d in (2, 3, 10, 100)])        # 0.707, 0.577, 0.316, 0.1
put("cos2_mean", np.mean(np.cos(PHI) ** 2))                     # 1/2
put("sphere_area", [2 * pi ** (d / 2) / gamma(d / 2) for d in (2, 3, 4)])  # 2pi, 4pi, 2pi^2
rng = np.random.default_rng(0)
T10 = unit(rng, 200000, 10)
put("theta1sq_d10_mc", np.mean(T10[:, 0] ** 2))                 # 0.1
put("theta12_d10_mc", np.mean(T10[:, 0] * T10[:, 1]))           # 0

# =========================================================================================== chapter 5
# triangle inequality with three Diracs in R^2 (p = 2): SW2(d_e1, d_-e1) <= SW2(d_e1, d_e2) + SW2(d_e2, d_-e1)
put("tri_left", 2 / sqrt(2))                                    # |e1 - (-e1)| / sqrt 2 = sqrt 2
put("tri_right", [sqrt(2) / sqrt(2), sqrt(2) / sqrt(2)])        # 1 + 1
# the two diagonals of the unit square (Cramer-Wold)
DA = np.array([[0, 0], [1, 1.0]])
DB = np.array([[1, 0], [0, 1.0]])
VD = slice_costs(DA, DB)
put("diag_a", DA)
put("diag_b", DB)
put("diag_sw2sq", VD.mean())                                    # 1/2 - 1/pi = 0.1817
put("diag_w2sq", w2sq(DA, DB)[0])                               # 1
put("diag_slice45_a", DA @ np.array([1, 1]) / sqrt(2))          # 0, 1.414
put("diag_slice45_b", DB @ np.array([1, 1]) / sqrt(2))          # 0.707, 0.707
np.savez(HERE / "diag_profile.npz", phi=PHI[::100], cost=VD[::100])

# =========================================================================================== chapter 6


def kappa(d, p):
    return gamma(d / 2) * gamma((p + 1) / 2) / (sqrt(pi) * gamma((d + p) / 2))


put("kappa_d2", [kappa(2, p) for p in (1, 2, 4)])               # 2/pi, 1/2, 3/8
put("kappa_d3", [kappa(3, p) for p in (1, 2, 3)])               # 1/2, 1/3, 1/4
put("kappa_d10", [kappa(10, p) for p in (1, 2, 3)])             # 0.2587, 0.1, 0.0470
mc10 = [np.mean(np.abs(T10[:, 0]) ** p) for p in (1, 2, 3)]
put("kappa_d10_mc", mc10)
dims = np.unique(np.round(np.logspace(np.log10(2), 2, 40)).astype(int))
np.savez(HERE / "kappa.npz", d=dims, k1=[kappa(d, 1) for d in dims], k2=[kappa(d, 2) for d in dims],
         k4=[kappa(d, 4) for d in dims])
put("cross_check_lhs", 1 - 2 / pi)
put("cross_check_rhs", 0.5 * 2)

# exercise 2(b): the projected optimal plan is not optimal along e1
VE = slice_costs(P2a, P2b)
put("e2_sw2sq", VE.mean())                                      # 0.364
put("e2_bound", 0.5 * 1.0)                                      # W2^2 / 2
put("e2_maxsw2sq", VE.max())                                    # 0.9
put("e2_proj_e1_a", P2a @ np.array([1, 0.0]))                   # 0, 1
put("e2_proj_e1_b", P2b @ np.array([1, 0.0]))                   # 1, 0
put("e2_proj_cost_e1", np.mean([(0 - 1) ** 2, (1 - 0) ** 2]))   # 1 (the projected plan)
# fraction of directions for which the projected plan keeps the order (is optimal)
za, zb = P2a[1] - P2a[0], P2b[1] - P2b[0]
keep = (DIRS @ (P2a[1] - P2a[0])) * (DIRS @ (P2b[1] - P2b[0]))
# arrows: (0,0)->(1,0) and (1,3)->(0,3); the projected plan is monotone iff the sources and the targets are
# in the same order along theta
src_order = DIRS @ (P2a[1] - P2a[0])           # <theta, (1,3) - (0,0)>
tgt_order = DIRS @ (P2b[1] - P2b[0])           # <theta, (0,3) - (1,0)>
put("e2_frac_opt", np.mean(src_order * tgt_order >= 0))        # 0.795
put("e2_angle", np.degrees(np.arctan(1 / 3)))                   # 18.4

# exercise 1: isotropic centred Gaussians
put("ex1_sigma", 0.5)
put("ex1_tau", 1.5)
put("ex1_sw2", 1.0)
put("ex1_w2_d3", sqrt(3))
put("ex1_w2_d100", 10.0)
# exercise 3: translation decomposition, numerical check
M1 = X3
N1 = np.array([[4, 1], [5, 3], [6, 0.0]])
u, v = M1.mean(0), N1.mean(0)
put("ex3_mu", M1)
put("ex3_nu", N1)
put("ex3_u", u)
put("ex3_v", v)
put("ex3_mean_term", ((u - v) ** 2).sum() / 2)                  # 8
put("ex3_sw2sq", slice_costs(M1, N1).mean())                    # 8.2027
put("ex3_sw2sq_c", slice_costs(M1 - u, N1 - v).mean())          # 0.2027
put("ex3_w2sq", w2sq(M1, N1)[0])                                # 16.667
put("ex3_w2sq_c", w2sq(M1 - u, N1 - v)[0])                      # 0.667
# reverse bound: R^10, p = 1, SW_1 = 1e-6 only guarantees W_1 of order 1e-6^(1/11)
put("rev_example", 1e-6 ** (1 / 11))                            # 0.28

# =========================================================================================== chapter 7
# three directions on the cross
three = np.radians([0, 30, 60])
put("mc3_terms", [1 - abs(np.sin(2 * t)) for t in three])       # 1, 0.134, 0.134
put("mc3_value", np.mean([1 - abs(np.sin(2 * t)) for t in three]))   # 0.423
# Monte Carlo error against K (cross), 4000 independent runs per K
rng = np.random.default_rng(1)
Ks = np.array([1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024])
err, bias_root = [], []
exact = 1 - 2 / pi
var = 0.5 - 4 / pi ** 2
for K in Ks:
    ang = rng.uniform(0, 2 * pi, size=(4000, K))
    est = (1 - np.abs(np.sin(2 * ang))).mean(1)
    err.append(np.sqrt(np.mean((est - exact) ** 2)))   # root-mean-square error
    bias_root.append(np.mean(np.sqrt(est)))
np.savez(HERE / "mc_error.npz", K=Ks, err=err, sqrt_bound=np.sqrt(var / Ks), slide_bound=var / Ks)
put("mc_K", Ks)
put("mc_err", err)
put("mc_sqrt", np.sqrt(var / Ks))
put("mc_slide", var / Ks)
put("mc_K100_rms", sqrt(var / 100))                             # 0.031
put("mc_K_10pct", (sqrt(var) / (0.1 * exact)) ** 2)             # 72
put("mc_K_1pct", (sqrt(var) / (0.01 * exact)) ** 2)             # 7200
put("mc_root_mean", bias_root)
put("mc_ratio_clt", sqrt(2 / pi))                               # 0.80
# 40 runs of the estimator as K grows (for the picture)
rng = np.random.default_rng(2)
Kmax = 1024
ang = rng.uniform(0, 2 * pi, size=(40, Kmax))
runs = np.cumsum(1 - np.abs(np.sin(2 * ang)), axis=1) / np.arange(1, Kmax + 1)
np.savez(HERE / "mc_runs.npz", runs=runs, exact=exact, var=var)

# drawing directions: normalised cube point versus normalised Gaussian (2D)
rng = np.random.default_rng(3)
U = rng.uniform(-1, 1, size=(400000, 2))
angU = np.degrees(np.arctan2(U[:, 1], U[:, 0])) % 360
G = rng.standard_normal((400000, 2))
angG = np.degrees(np.arctan2(G[:, 1], G[:, 0])) % 360
put("cube_p45", np.mean(np.abs(angU - 45) < 5))                 # 0.040
put("cube_p45_exact", 0.25 * (1 - np.tan(np.radians(40))))
put("gauss_p45", np.mean(np.abs(angG - 45) < 5))                # 0.028
put("unif_p45", 10 / 360)
put("cube_ratio_diag_axis", 2.0)
bins = np.linspace(0, 90, 46)
hU, _ = np.histogram(angU % 90, bins=bins, density=True)
hG, _ = np.histogram(angG % 90, bins=bins, density=True)
np.savez(HERE / "angles.npz", bins=bins, cube=hU, gauss=hG)
put("cube_q45", np.mean(np.abs(angU % 90 - 45) < 5))           # 0.16: within 5 deg of the diagonal, 0..90 deg
put("unif_q45", 10 / 90)                                        # 0.11
# coordinate of a random direction along a fixed axis: spread in d = 2, packed near 0 in d = 100
rng = np.random.default_rng(31)
perp = {}
for d_ in (2, 100):
    g_ = rng.standard_normal((200000, d_))
    c_ = np.abs(g_[:, 0]) / np.linalg.norm(g_, axis=1)
    perp[f"h{d_}"], _ = np.histogram(c_, bins=np.linspace(0, 1, 26), density=True)
    put(f"perp_below02_d{d_}", np.mean(c_ < 0.2))               # 0.13 (d = 2), 0.95 (d = 100)
np.savez(HERE / "perp.npz", bins=np.linspace(0, 1, 26), **perp)
put("polar3d_p", 2 * np.arccos(0.9) / pi)                       # 0.287
put("polar3d_true", 0.1)
# cost of the sliced computation
nn, dd, KK = 1e4, 3, 100
put("cost_n", nn)
put("cost_d", dd)
put("cost_K", KK)
put("cost_exact", nn ** 3)                                      # 1e12
put("cost_proj", KK * dd * nn)                                  # 3e6
put("cost_sort", KK * nn * log2(nn))                            # 1.3e7
put("cost_ratio", nn ** 3 / (KK * dd * nn + KK * nn * log2(nn)))  # 60 000

# =========================================================================================== chapter 8
rng = np.random.default_rng(4)
ns = np.array([10, 20, 50, 100, 200, 500, 1000])
rate = {}
for d in (2, 10, 50):
    W, S = [], []
    for n_ in ns:
        ws, ss = [], []
        for rep in range(8):
            X = rng.standard_normal((n_, d))
            Y = rng.standard_normal((n_, d))
            ws.append(sqrt(w2sq(X, Y)[0]))
            th_ = unit(rng, 500, d)
            ss.append(sqrt(slice_costs(X, Y, th_).mean()))
        W.append(np.mean(ws))
        S.append(np.mean(ss))
    rate[d] = (np.array(W), np.array(S))
    put(f"rate_w2_d{d}", W)
    put(f"rate_sw2_d{d}", S)
    i50, i1k = list(ns).index(50), list(ns).index(1000)
    put(f"rate_slope_w_d{d}", np.log(W[i1k] / W[i50]) / np.log(1000 / 50))
    put(f"rate_slope_sw_d{d}", np.log(S[i1k] / S[i50]) / np.log(1000 / 50))
put("rate_n", ns)
np.savez(HERE / "rates.npz", n=ns, **{f"w{d}": rate[d][0] for d in rate}, **{f"s{d}": rate[d][1] for d in rate})
# one sample of the line: the empirical CDF against the true one (for the picture), n = 20
rng = np.random.default_rng(5)
samp = np.sort(rng.uniform(-1, 1, 20))
np.savez(HERE / "ecdf.npz", samples=samp)
put("binom_n", 100)
put("binom_err", 1 / (2 * sqrt(100)))                           # 0.05
# the signal: a unit shift along e1, n = 500 samples per side, 10 pairs, 500 directions
rng = np.random.default_rng(6)
sig, noise = [], []
for d in (2, 10, 50):
    a_, b_ = [], []
    for rep in range(10):
        X = rng.standard_normal((500, d))
        Y = rng.standard_normal((500, d))
        Y2 = rng.standard_normal((500, d))
        Y2[:, 0] += 1
        th_ = unit(rng, 500, d)
        a_.append(sqrt(slice_costs(X, Y2, th_).mean()))
        b_.append(sqrt(slice_costs(X, Y, th_).mean()))
    sig.append(np.mean(a_))
    noise.append(np.mean(b_))
put("sig_dims", [2, 10, 50])
put("sig_measured", sig)                                        # about 0.72, 0.34, 0.18
put("sig_true", [1 / sqrt(d) for d in (2, 10, 50)])
put("sig_noise", noise)                                         # about 0.11
put("budget_n", 100)
put("budget_stat", 0.2)
put("budget_total", 0.3)

# =========================================================================================== chapter 9
# the sliced flow, blob -> ring, 60 points in the plane
rng = np.random.default_rng(7)
m = 60
Xb = rng.normal(0, 0.35, size=(m, 2)) + np.array([-1.0, 0.0])
ang_r = 2 * pi * (np.arange(m) + rng.uniform(0, 1, m)) / m
Yr = np.stack([0.6 + 1.1 * np.cos(ang_r), 1.1 * np.sin(ang_r)], 1)
w_opt, perm_opt = w2sq(Xb, Yr)
Xs = Xb.copy()
traj = [Xs.copy()]
sw_hist, w_hist = [], []
tau, Kf = 0.2, 16
for step in range(300):
    th_ = unit(rng, Kf, 2)
    px, py = Xs @ th_.T, Yr @ th_.T                       # (m, K)
    move = np.zeros_like(Xs)
    for k in range(Kf):
        ia, ib = np.argsort(px[:, k]), np.argsort(py[:, k])
        target = np.empty(m)
        target[ia] = py[ib, k]
        move += (target - px[:, k])[:, None] * th_[k][None, :]
    Xs = Xs + tau * (2 / Kf) * move
    traj.append(Xs.copy())
    sw_hist.append(slice_costs(Xs, Yr).mean())
    w_hist.append(w2sq(Xs, Yr)[0])
traj = np.array(traj)
# where did each particle end? nearest target point
end = traj[-1]
D = ((end[:, None, :] - Yr[None, :, :]) ** 2).sum(-1)
reached = D.argmin(1)
put("flow_m", m)
put("flow_K", Kf)
put("flow_tau", tau)
put("flow_steps", 300)
put("flow_final_dist", float(np.sqrt(D.min(1)).max()))
put("flow_agree", int(np.sum(reached == perm_opt)))
put("flow_bijective", bool(len(set(reached.tolist())) == m))
put("flow_cost", float(((Xb - Yr[reached]) ** 2).sum(1).mean()))
put("flow_cost_opt", float(w_opt))
put("flow_extra_pct", float((((Xb - Yr[reached]) ** 2).sum(1).mean() / w_opt - 1) * 100))
put("flow_differ", int(m - np.sum(reached == perm_opt)))
put("flow_w2sq0", float(w2sq(Xb, Yr)[0]))
put("flow_sw2sq0", float(slice_costs(Xb, Yr).mean()))
np.savez(HERE / "flow.npz", traj=traj[::2], target=Yr, start=Xb, perm_opt=perm_opt, reached=reached,
         sw=np.array(sw_hist), w=np.array(w_hist))
# one IDT step corrects a translation exactly (orthonormal basis, step 1)
z = np.array([1.3, -0.4])
Xt = rng.normal(0, 0.5, size=(50, 2))
Yt = Xt + z
Q, _ = np.linalg.qr(rng.standard_normal((2, 2)))
Xn = Xt.copy()
for k in range(2):
    t_ = Q[:, k]
    ia, ib = np.argsort(Xn @ t_), np.argsort(Yt @ t_)
    target = np.empty(50)
    target[ia] = (Yt @ t_)[ib]
    Xn = Xn + np.outer(target - Xn @ t_, t_)
put("idt_translation_error", float(np.abs(Xn - Yt).max()))

# colour transfer: two procedural pictures, iterative distribution transfer (IDT) in the colour cube


def picture(kind, W_=128, H_=80):
    yy, xx = np.mgrid[0:H_, 0:W_] / np.array([H_, W_])[:, None, None]
    img = np.zeros((H_, W_, 3))
    if kind == "day":
        sky = np.stack([0.35 + 0.35 * yy, 0.6 + 0.3 * yy, 0.95 - 0.1 * yy], -1)
        img[:] = sky
        hill = 0.62 + 0.10 * np.sin(6 * xx) + 0.05 * np.sin(17 * xx + 1)
        ground = yy > hill
        img[ground] = np.stack([0.2 + 0.25 * yy, 0.55 - 0.2 * yy, 0.15 + 0 * yy], -1)[ground]
        sun = (xx - 0.78) ** 2 * (W_ / H_) ** 2 + (yy - 0.22) ** 2 < 0.012
        img[sun] = [1.0, 0.92, 0.45]
    else:
        sky = np.stack([0.95 - 0.25 * yy, 0.45 - 0.2 * yy, 0.35 + 0.25 * yy], -1)
        img[:] = sky
        sea = yy > 0.55
        img[sea] = np.stack([0.25 + 0.2 * (1 - yy), 0.1 + 0.1 * (1 - yy), 0.35 + 0.1 * yy], -1)[sea]
        sun = (xx - 0.3) ** 2 * (W_ / H_) ** 2 + (yy - 0.45) ** 2 < 0.02
        img[sun] = [1.0, 0.75, 0.3]
    noise = np.random.default_rng(8 if kind == "day" else 9).normal(0, 0.025, img.shape)
    return np.clip(img + noise, 0, 1)


A_img, B_img = picture("day"), picture("dusk")
pa, pb = A_img.reshape(-1, 3), B_img.reshape(-1, 3)
rng = np.random.default_rng(10)
cur = pa.copy()
snaps = {0: cur.copy()}
sw_ct = [slice_costs(cur, pb, unit(rng, 200, 3)).mean()]
for it in range(1, 31):
    Q, _ = np.linalg.qr(rng.standard_normal((3, 3)))
    for k in range(3):
        t_ = Q[:, k]
        ia, ib = np.argsort(cur @ t_), np.argsort(pb @ t_)
        target = np.empty(len(cur))
        target[ia] = (pb @ t_)[ib]
        cur = cur + np.outer(target - cur @ t_, t_)
    if it in (1, 2, 5, 30):
        snaps[it] = cur.copy()
    sw_ct.append(slice_costs(cur, pb, unit(rng, 200, 3)).mean())
for name, arr in (("ct_day", pa), ("ct_dusk", pb), *((f"ct_it{k}", v) for k, v in snaps.items() if k)):
    im = np.clip(arr.reshape(A_img.shape), 0, 1)
    Image.fromarray((im * 255).astype(np.uint8)).resize((512, 320), Image.NEAREST).save(HERE / f"{name}.png")
sel = np.random.default_rng(11).choice(len(pa), 500, replace=False)
np.savez(HERE / "colour.npz", day=pa[sel], dusk=pb[sel], **{f"it{k}": v[sel] for k, v in snaps.items()},
         sw=np.array(sw_ct))
put("ct_pixels", len(pa))
put("ct_day_green", np.mean((pa[:, 1] > pa[:, 2]) & (pa[:, 0] < 0.8)))   # share of green hill pixels
put("ct_dusk_purple", np.mean(pb[:, 2] > pb[:, 0]))                       # share of dark purple sea pixels
put("ct_day_sun", np.mean((pa[:, 0] > 0.85) & (pa[:, 1] > 0.8)))
put("ct_dusk_sun", np.mean((pb[:, 0] > 0.85) & (pb[:, 1] > 0.6)))
put("ct_iters", 30)
put("ct_sw_start", float(np.sqrt(sw_ct[0])))
put("ct_sw_end", float(np.sqrt(sw_ct[-1])))
put("ct_n_photo", 1e6)
put("ct_n3_photo", 1e18)

# a toy generator trained with a sliced loss: x = A z + b, z ~ N(0, I_2); data from a tilted Gaussian
rng = np.random.default_rng(12)
nd = 256
Ld = np.array([[1.2, 0.0], [0.7, 0.35]])
data = rng.standard_normal((nd, 2)) @ Ld.T + np.array([1.5, 0.5])
Ag, bg = np.eye(2) * 0.5, np.array([-1.5, 0.0])
lr, Kg = 0.25, 32
gen_snap, gen_loss = {}, []
for step in range(201):
    zb_ = rng.standard_normal((nd, 2))
    xg = zb_ @ Ag.T + bg
    th_ = unit(rng, Kg, 2)
    px, py = xg @ th_.T, data @ th_.T
    grad = np.zeros_like(xg)
    loss = 0.0
    for k in range(Kg):
        ia, ib = np.argsort(px[:, k]), np.argsort(py[:, k])
        target = np.empty(nd)
        target[ia] = py[ib, k]
        diff = px[:, k] - target
        loss += np.mean(diff ** 2) / Kg
        grad += (2 / (Kg * nd)) * diff[:, None] * th_[k][None, :]
    gen_loss.append(loss)
    if step in (0, 10, 30, 200):
        gen_snap[step] = xg.copy()
    Ag -= lr * grad.T @ zb_
    bg -= lr * grad.sum(0)
np.savez(HERE / "generator.npz", data=data, loss=np.array(gen_loss),
         **{f"x{k}": v for k, v in gen_snap.items()})
put("gen_K", Kg)
put("gen_n", nd)
put("gen_loss0", gen_loss[0])
put("gen_loss_end", float(np.mean(gen_loss[-20:])))
put("gen_steps", 200)
# the slide's FID scores (quoted from slide 10/12, Wu et al. 2019; lower is better)
put("fid_celeba", [7.5, 5.5])          # PG-WGAN, PG-SWGAN
put("fid_lsun", [8.4, 8.0])

(HERE / "l5.json").write_text(json.dumps(OUT, indent=1))
print(len(OUT), "values written to", HERE / "l5.json")
for k in ("line_w2sq", "line_max", "cross_sw2sq", "cross_var", "diag_sw2sq", "e2_sw2sq", "e2_frac_opt",
          "ex3_sw2sq", "ex3_sw2sq_c", "mc3_value", "cube_p45", "flow_agree", "flow_cost", "flow_cost_opt",
          "flow_final_dist", "flow_bijective", "ct_sw_start", "ct_sw_end", "gen_loss0", "gen_loss_end",
          "sig_measured", "sig_noise", "rate_w2_d50", "rate_sw2_d50", "rate_slope_w_d10", "rate_slope_sw_d10",
          "mc_err", "mc_root_mean", "idt_translation_error"):
    print(k, OUT[k])
