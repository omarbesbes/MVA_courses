"""
Every number and curve shown in the film is computed here, then read by the scenes (load_json / load_npz).
Run:  python data/compute.py      (writes data/l4.json and data/*.npz; prints the checks)

Conventions (as in the lecture of 21 October 2026 and the course book OT4ML, Chapter 5): prices (dual
potentials) f on the source side, g on the target side, admissible when f(x) + g(y) <= c(x, y); the bill is
<f, a> + <g, b>. The quadratic cost is c(x, y) = |x - y|^2 (no factor 1/2), so the convex potential of
Brenier's theorem is phi(x) = x^2/2 - f(x)/2.

Examples:
  shipping   three warehouses -> three shops (the discrete example of the course's study guide, Lesson 4 §1)
  running    alpha = U[0, 1] -> beta = 1/3 delta_0 + 2/3 delta_1 (the running example of the study deck)
  bells      N(0, 1) -> N(1, 2^2), the slack landscape (study guide §2)
  cells      uniform law on the square -> five points with prescribed masses (Laguerre cells, gradient ascent)
  critic     a toy Wasserstein GAN: data points and generated points, the exact 1-Lipschitz critic by a linear
             program, generated points moved along the critic's slope
"""
import json
import math
from pathlib import Path

import numpy as np
from scipy import integrate, optimize

HERE = Path(__file__).resolve().parent
OUT = {}


def put(key, val, fmt=None):
    OUT[key] = float(val) if np.ndim(val) == 0 else np.asarray(val, dtype=float).tolist()
    arr = np.asarray(val, dtype=float)
    if arr.size > 16:
        shown = f"<{arr.shape}> first {np.round(arr.ravel()[:4], 5).tolist()}"
    elif fmt is None:
        shown = np.round(arr, 6).tolist() if arr.ndim else float(arr)
    else:
        shown = format(float(val), fmt) if arr.ndim == 0 else np.round(arr, 4).tolist()
    print(f"{key:30s} {shown}")


def lp_transport(a, b, C):
    """Exact discrete optimal transport by linear programming: (value, plan, f, g) with the gauge f_1 = 0."""
    n, m = C.shape
    A = np.zeros((n + m, n * m))
    for i in range(n):
        A[i, i * m:(i + 1) * m] = 1
    for j in range(m):
        A[n + j, j::m] = 1
    r = optimize.linprog(C.ravel(), A_eq=A, b_eq=np.r_[a, b], bounds=(0, None), method="highs")
    assert r.status == 0
    # dual: max <f,a> + <g,b>, f_i + g_j <= C_ij
    rd = optimize.linprog(-np.r_[a, b], A_ub=A.T, b_ub=C.ravel(), bounds=(None, None), method="highs")
    f, g = rd.x[:n], rd.x[n:]
    f, g = f - f[0], g + f[0]
    return r.fun, r.x.reshape(n, m), f, g, -rd.fun


def ctrans(f, C):
    """Column minima of C - f: the best unloading prices for loading prices f."""
    return (C - f[:, None]).min(axis=0)


def cbartrans(g, C):
    """Row minima of C - g: the best loading prices for unloading prices g."""
    return (C - g[None, :]).min(axis=1)


# ============================================================ shipping example (discrete)
print("== shipping example")
a = np.array([0.5, 0.3, 0.2])
b = np.array([0.4, 0.4, 0.2])
C = np.array([[4.0, 8, 2], [6, 7, 8], [5, 4, 3]])
val, P, f_lp, g_lp, dval = lp_transport(a, b, C)
put("sh_a", a); put("sh_b", b); put("sh_C", C)
put("sh_cost_opt", val, ".4f"); put("sh_dual_opt", dval, ".4f")
assert abs(val - 4.4) < 1e-9 and abs(dval - 4.4) < 1e-9
Pstar = np.array([[0.3, 0, 0.2], [0.1, 0.2, 0], [0, 0.2, 0]])
assert np.allclose(P, Pstar)
put("sh_P", Pstar)
put("sh_P_cost", (Pstar * C).sum(), ".4f")
put("sh_f_lp", f_lp); put("sh_g_lp", g_lp)                          # (0, 2, -1), (4, 5, 2)
f_ok, g_ok = np.array([1.0, 3, 0]), np.array([3.0, 4, 1])
assert np.allclose(f_ok - 1, f_lp) and np.allclose(g_ok + 1, g_lp)
put("sh_f", f_ok); put("sh_g", g_ok)
billed = f_ok[:, None] + g_ok[None, :]
put("sh_billed", billed); put("sh_slack", C - billed)
assert (C - billed >= 0).all()
put("sh_bill", f_ok @ a + g_ok @ b, ".4f")
# a cheap price list: f = 0, g = column minima
g0 = C.min(axis=0)
put("sh_cheap_g", g0); put("sh_cheap_bill", g0 @ b, ".4f")              # 3.6
put("sh_cheap_rows", C.min(axis=1) @ a, ".4f")                          # 3.4 (the other side)
# a price list that is too greedy
f_bad = np.array([2.0, 3, 0])
put("sh_bad_f", f_bad); put("sh_bad_bill", f_bad @ a + g_ok @ b, ".4f")  # 4.9
put("sh_bad_violations", (f_bad[:, None] + g_ok[None, :] > C).sum())
# finding the prices from the plan: walk along the used routes
put("sh_walk", [1, 3, 1, 3, 4, 0])     # f1 (chosen), g1 = 4 - 1, g3 = 2 - 1, f2 = 6 - 3, g2 = 7 - 3, f3 = 4 - 4
# a colleague's plan: cost 4.6, a negative slack on route (2, 1)
Pc = np.array([[0.4, 0, 0.1], [0, 0.3, 0], [0, 0.1, 0.1]])
assert np.allclose(Pc.sum(1), a) and np.allclose(Pc.sum(0), b)
put("sh_col_P", Pc); put("sh_col_cost", (Pc * C).sum(), ".4f")
fc = np.array([0.0, 4, 1]); gc = np.array([4.0, 3, 2])                  # solve f_i + g_j = C_ij on its support
assert all(abs(fc[i] + gc[j] - C[i, j]) < 1e-12 for i, j in zip(*np.nonzero(Pc)))
put("sh_col_f", fc); put("sh_col_g", gc); put("sh_col_slack", C - fc[:, None] - gc[None, :])
theta = 0.1
cyc = np.zeros((3, 3)); cyc[1, 0] = cyc[0, 2] = cyc[2, 1] = 1; cyc[0, 0] = cyc[2, 2] = cyc[1, 1] = -1
Pn = Pc + theta * cyc
assert np.allclose(Pn, Pstar)
put("sh_col_theta", theta); put("sh_col_saving", (Pc * C).sum() - (Pn * C).sum(), ".4f")
# alternating best responses from f = 0 stall below the optimum
seq = []
f = np.zeros(3)
for _ in range(3):
    g = ctrans(f, C); seq.append((f.copy(), g.copy(), f @ a + g @ b))
    f = cbartrans(g, C); seq.append((f.copy(), g.copy(), f @ a + g @ b))
put("sh_alt_bills", [s[2] for s in seq], ".4f")                        # 3.6, 4.2, 4.2, ...
put("sh_alt_f", seq[1][0]); put("sh_alt_g", seq[1][1])                 # (0, 2, 0), (4, 4, 2)
assert abs(seq[1][2] - 4.2) < 1e-12 and abs(seq[-1][2] - 4.2) < 1e-12
for start, key in [((0, 0, 1), "sh_alt_from001"), ((1, 0, 0), "sh_alt_from100")]:
    f = np.array(start, float)
    for _ in range(3):
        g = ctrans(f, C); f = cbartrans(g, C)
    put(key, f @ a + g @ b, ".4f")                                      # 4.0 and 4.4
# prices are rates: move t of supply from W2 to W1
ts = np.round(np.linspace(-0.5, 0.3, 17), 10)
Ls = [lp_transport(np.array([0.5 + t, 0.3 - t, 0.2]), b, C)[0] for t in ts]
put("sh_rate_t", ts); put("sh_rate_L", Ls)
fd = (lp_transport(np.array([0.51, 0.29, 0.2]), b, C)[0] - lp_transport(np.array([0.49, 0.31, 0.2]), b, C)[0]) / 0.02
put("sh_rate", fd, ".4f")
assert abs(fd - (f_ok[0] - f_ok[1])) < 1e-9

# ============================================================ running example
print("== running example: U[0,1] -> 1/3 delta_0 + 2/3 delta_1, c = |x - y|^2")
third = 1 / 3
re_cost = integrate.quad(lambda x: x * x, 0, third)[0] + integrate.quad(lambda x: (1 - x) ** 2, third, 1)[0]
put("re_cost", re_cost, ".6f")
assert abs(re_cost - 1 / 9) < 1e-12
F = lambda x: np.minimum(x * x, (x - 1) ** 2 - third)                  # f, the loading price on [0, 1]
G = np.array([0.0, third])                                              # g(0), g(1)
xs = np.linspace(0, 1, 200001)
intf = integrate.quad(F, 0, 1, points=[third])[0]
put("re_int_f", intf, ".6f"); put("re_g", G)
put("re_bill", intf + G @ [third, 2 * third], ".6f")
assert abs(intf + 1 / 9) < 1e-10 and abs(intf + G @ [third, 2 * third] - 1 / 9) < 1e-10
# f and g are each other's best answers
fc0 = np.min(xs ** 2 - F(xs)); fc1 = np.min((xs - 1) ** 2 - F(xs))
put("re_fc", [fc0, fc1], ".6f")
assert abs(fc0 - 0) < 1e-9 and abs(fc1 - third) < 1e-9
# slack: s(x, 0) = 0 on [0, 1/3], 2x - 2/3 after; s(x, 1) = 2/3 - 2x before, 0 after
s0 = xs ** 2 - F(xs) - G[0]; s1 = (xs - 1) ** 2 - F(xs) - G[1]
assert s0.min() > -1e-12 and s1.min() > -1e-12
put("re_slack_at", [float(np.interp(0.0, xs, s1)), float(np.interp(1.0, xs, s0))], ".4f")  # 2/3, 4/3
# Brenier: phi(x) = x^2/2 - f/2 = max(0, x - 1/3); its conjugate on [0, 1]: phi*(y) = y/3
phi = xs ** 2 / 2 - F(xs) / 2
assert np.allclose(phi, np.maximum(0, xs - third), atol=1e-12)
ys = np.linspace(0, 1, 101)
phistar = np.array([np.max(xs * y - phi) for y in ys])
assert np.allclose(phistar, ys / 3, atol=1e-8)
put("re_phistar_1", phistar[-1], ".6f")
# the reduced cost -xy: phi(x) + psi(y) >= xy with psi(y) = (y^2 - g(y))/2
psi = (np.array([0.0, 1.0]) - G) / 2
put("re_psi", psi)
assert np.allclose(psi, [0, third])
# semi-discrete: E(v) = int min(x^2 - v1, (x-1)^2 - v2) dx + v1/3 + 2 v2/3
def E(v1, v2):
    w = min(max((1 + v1 - v2) / 2, 0), 1)
    return (integrate.quad(lambda x: x * x - v1, 0, w)[0] + integrate.quad(lambda x: (x - 1) ** 2 - v2, w, 1)[0]
            + v1 * third + v2 * 2 * third)
put("re_E0", E(0, 0), ".6f")                                           # 1/12
grad0 = np.array([third - 0.5, 2 * third - 0.5])
v1 = grad0
put("re_grad0", grad0, ".6f"); put("re_v1", v1, ".6f")
put("re_wall_v1", (1 + v1[0] - v1[1]) / 2, ".6f")
put("re_Ev1", E(*v1), ".6f")
assert abs(E(*v1) - 1 / 9) < 1e-12 and abs((1 + v1[0] - v1[1]) / 2 - third) < 1e-12
ds = np.linspace(-0.6, 1.2, 181)                                        # E along v = (-d/2, d/2)
put("re_E_d", ds); put("re_E_curve", [E(-d / 2, d / 2) for d in ds])
# W1 with c = |x - y|: witness f(x) = -|x - 1/3|; plan: same sorted plan
w1_plan = integrate.quad(lambda x: x, 0, third)[0] + integrate.quad(lambda x: 1 - x, third, 1)[0]
w1_wit = integrate.quad(lambda x: -abs(x - third), 0, 1, points=[third])[0] - (third * (-third) + 2 * third * (-2 * third))
put("re_W1_plan", w1_plan, ".6f"); put("re_W1_witness", w1_wit, ".6f")
put("re_W1_int_f_alpha", integrate.quad(lambda x: -abs(x - third), 0, 1, points=[third])[0], ".6f")  # -5/18
put("re_W1_int_f_beta", third * (-third) + 2 * third * (-2 * third), ".6f")                          # -5/9
assert abs(w1_plan - 5 / 18) < 1e-12 and abs(w1_wit - 5 / 18) < 1e-12

# ============================================================ two bells: N(0,1) -> N(1, 2^2)
print("== two bells: the slack landscape")
m, sg = 1.0, 2.0
fb = lambda x: (1 - sg) * x * x - 2 * m * x
gb = lambda y: y * y - (y - m) ** 2 / sg
int_fb = integrate.quad(lambda x: fb(x) * np.exp(-x * x / 2) / math.sqrt(2 * math.pi), -12, 12)[0]
int_gb = integrate.quad(lambda y: gb(y) * np.exp(-((y - m) / sg) ** 2 / 2) / (sg * math.sqrt(2 * math.pi)),
                        -30, 30)[0]
put("bl_int_f", int_fb, ".6f"); put("bl_int_g", int_gb, ".6f"); put("bl_bill", int_fb + int_gb, ".6f")
put("bl_W2sq", m ** 2 + (sg - 1) ** 2)
assert abs(int_fb + int_gb - 2) < 1e-8
gx = np.linspace(-2.5, 2.5, 301); gy = np.linspace(-4, 6, 301)
X, Y = np.meshgrid(gx, gy)
S = (X - Y) ** 2 - fb(X) - gb(Y)
assert np.allclose(S, (Y - 1 - 2 * X) ** 2 / 2)
put("bl_slack_samples", [float((0 - 1 - 0) ** 2 / 2), float((2 - 1 - 1) ** 2 / 2), float((0 - 1 - 2) ** 2 / 2)])
np.savez_compressed(HERE / "bells.npz", x=gx, y=gy, S=S)

# ============================================================ c-transform algebra (exercise 3), Lipschitz
print("== c-transforms by hand")
pts = np.array([0.0, 1, 2]); Cd = np.abs(pts[:, None] - pts[None, :])
f3 = np.array([0.0, 2, 1])
f3c = ctrans(f3, Cd); f3cc = cbartrans(f3c, Cd); f3ccc = ctrans(f3cc, Cd)
put("ct_f", f3); put("ct_fc", f3c); put("ct_fcc", f3cc); put("ct_fccc", f3ccc)
assert np.allclose(f3c, [-1, -2, -1]) and np.allclose(f3cc, [1, 2, 1]) and np.allclose(f3ccc, f3c)
put("ct_table", Cd - f3[:, None])
rng = np.random.default_rng(4)
worst = 0.0
for _ in range(500):
    n, k = rng.integers(2, 9, size=2)
    Cr = rng.normal(size=(n, k)); fr = rng.normal(size=n); fr2 = fr + rng.uniform(0, 1, n); gr = rng.normal(size=k)
    assert (ctrans(fr, Cr) >= ctrans(fr2, Cr) - 1e-12).all()
    assert (cbartrans(ctrans(fr, Cr), Cr) >= fr - 1e-12).all()
    assert (ctrans(cbartrans(gr, Cr), Cr) >= gr - 1e-12).all()
    worst = max(worst, np.abs(ctrans(cbartrans(ctrans(fr, Cr), Cr), Cr) - ctrans(fr, Cr)).max())
put("ct_random_worst", worst, ".2e")
# lower envelopes for the picture: five source points with prices, V-shapes (c = |x-y|) and parabolas
xi = np.array([0.6, 1.5, 2.3, 3.2, 4.2]); fi = np.array([0.2, 1.1, -0.3, 0.8, 0.4])
yy = np.linspace(0, 4.8, 961)
envV = np.min(np.abs(xi[:, None] - yy[None, :]) - fi[:, None], axis=0)
envP = np.min((xi[:, None] - yy[None, :]) ** 2 - fi[:, None], axis=0)
slope = np.abs(np.diff(envV) / np.diff(yy)).max()
put("lip_env_slope", slope, ".4f")
assert slope <= 1 + 1e-9
np.savez_compressed(HERE / "envelope.npz", xi=xi, fi=fi, y=yy, envV=envV, envP=envP)

# ============================================================ exercises 1 and 2 of the sheet
print("== exercises 1 and 2")
e_a = np.array([0.5, 0.3, 0.2]); e_b = np.array([0.2, 0.3, 0.5])
C01 = 1 - np.eye(3)
v01 = lp_transport(e_a, e_b, C01)[0]
put("ex1_a", e_a); put("ex1_b", e_b); put("ex1_tv", np.abs(e_a - e_b).sum(), ".4f"); put("ex1_W", v01, ".4f")
put("ex1_keep", np.minimum(e_a, e_b)); put("ex1_witness", (e_a > e_b).astype(float) @ (e_a - e_b), ".4f")
assert abs(v01 - 0.3) < 1e-9
z = np.array([0.0, 1, 3]); x_a = np.array([0.5, 0.3, 0.2]); x_b = np.array([0.2, 0.4, 0.4])
Cz = np.abs(z[:, None] - z[None, :])
w1z, Pz, fz, gz, _ = lp_transport(x_a, x_b, Cz)
tvz = np.abs(x_a - x_b).sum()
put("ex2_z", z); put("ex2_a", x_a); put("ex2_b", x_b); put("ex2_W1", w1z, ".4f"); put("ex2_tv", tvz, ".4f")
put("ex2_low", 1 / 2 * tvz, ".4f"); put("ex2_high", 3 / 2 * tvz, ".4f"); put("ex2_P", Pz)
assert abs(w1z - 0.7) < 1e-9 and 0.5 * tvz <= w1z <= 1.5 * tvz

# ============================================================ Lloyd on U[0,1] with two points; rectangle trap
print("== quantization")
y = np.array([0.1, 0.3]); hist = []
for _ in range(7):
    w = y.mean()
    en = integrate.quad(lambda x: (x - y[0]) ** 2, 0, w)[0] + integrate.quad(lambda x: (x - y[1]) ** 2, w, 1)[0]
    hist.append([y[0], y[1], w, en])
    y = np.array([w / 2, (w + 1) / 2])
put("ll_hist", hist)
put("ll_limit", 1 / 48, ".6f"); put("ll_free_E0", 1 / 12, ".6f")
# a trap for Lloyd: the uniform law on the rectangle [0, 2] x [0, 1], two points. Both splits are fixed points.
gx_ = (np.arange(400) + 0.5) / 400 * 2; gy_ = (np.arange(200) + 0.5) / 200
RX, RY = np.meshgrid(gx_, gy_); R = np.stack([RX.ravel(), RY.ravel()], 1)


def lloyd2d(Yc, steps=50):
    for _ in range(steps):
        lab = ((R[:, None] - Yc[None]) ** 2).sum(-1).argmin(1)
        Yc = np.array([R[lab == j].mean(0) for j in range(len(Yc))])
    lab = ((R[:, None] - Yc[None]) ** 2).sum(-1).argmin(1)
    return Yc, ((R - Yc[lab]) ** 2).sum(1).mean()


Yg, eg = lloyd2d(np.array([[0.4, 0.45], [1.7, 0.6]]))
Yb, eb = lloyd2d(np.array([[1.0, 0.2], [1.0, 0.8]]))
put("rect_good_Y", Yg); put("rect_good", eg, ".4f"); put("rect_bad_Y", Yb); put("rect_bad", eb, ".4f")
assert abs(eg - 1 / 6) < 1e-3 and abs(eb - 17 / 48) < 1e-3

# ============================================================ 2D Laguerre cells by gradient ascent
print("== Laguerre cells on the square")
Y2 = np.array([[0.22, 0.25], [0.75, 0.22], [0.5, 0.55], [0.2, 0.8], [0.8, 0.78]])
b2 = np.array([0.10, 0.15, 0.35, 0.20, 0.20])
N = 900
u = (np.arange(N) + 0.5) / N
GX, GY = np.meshgrid(u, u)
P2 = np.stack([GX.ravel(), GY.ravel()], 1)
D2 = ((P2[:, None, :] - Y2[None, :, :]) ** 2).sum(-1)                 # N^2 x 5


def cells(v):
    cost = D2 - v[None, :]
    lab = cost.argmin(1)
    mass = np.bincount(lab, minlength=5) / len(lab)
    Ev = cost.min(1).mean() + v @ b2
    return lab, mass, Ev


v = np.zeros(5); tau = 0.3
it_masses, it_E, it_v, labs = [], [], [], {}
keep = [0, 1, 2, 3, 5, 8, 12, 20, 40]
for k in range(81):
    lab, mass, Ev = cells(v)
    it_masses.append(mass); it_E.append(Ev); it_v.append(v.copy())
    if k in keep:
        labs[f"lab{k}"] = lab.reshape(N, N)[::3, ::3].astype(np.uint8)  # 300 x 300 image
    v = v + tau * (b2 - mass)
lab, mass, Ev = cells(v)
primal = sum(D2[lab == j, j].sum() for j in range(5)) / len(lab)
put("lc_masses_0", it_masses[0]); put("lc_masses_end", mass); put("lc_E_end", Ev, ".5f")
put("lc_primal_end", primal, ".5f"); put("lc_E", it_E[:41], ".5f"); put("lc_maxerr_end", np.abs(mass - b2).max(), ".2e")
put("lc_Y", Y2); put("lc_b", b2); put("lc_keep", keep)
assert np.abs(mass - b2).max() < 2e-3 and abs(primal - Ev) < 2e-3
print("E increments", np.round(np.diff(it_E[:41]), 7).tolist())
assert all(e2 >= e1 - 1e-6 for e1, e2 in zip(it_E[:40], it_E[1:41]))
np.savez_compressed(HERE / "cells.npz", Y=Y2, b=b2, masses=np.array(it_masses), E=np.array(it_E),
                    v=np.array(it_v), **labs)
# stochastic version: one sample at a time, averaged iterate
rng = np.random.default_rng(7)
vs = np.zeros(5); avg = np.zeros(5); sto = []
for k in range(1, 20001):
    xk = rng.uniform(size=2)
    j = (((xk - Y2) ** 2).sum(1) - vs).argmin()
    gk = b2.copy(); gk[j] -= 1
    vs = vs + 0.05 / math.sqrt(k) * gk
    avg += (vs - avg) / k
    if k in (100, 1000, 10000, 20000):
        sto.append([k, cells(avg)[2]])
put("lc_stoch", sto, ".5f")

# ============================================================ Jensen-Shannon against W1
print("== JS against W1, two uniform laws U[t, 1+t] and U[0, 1]")
tt = np.linspace(0, 2, 201)
put("js_t", tt); put("js_curve", np.minimum(tt, 1) * math.log(2)); put("js_log2", math.log(2), ".4f")


def js_quad(t):
    p = lambda x: float(t <= x <= 1 + t); q = lambda x: float(0 <= x <= 1); mm = lambda x: (p(x) + q(x)) / 2
    kl = lambda r: integrate.quad(lambda x: r(x) * math.log(r(x) / mm(x)) if r(x) > 0 else 0.0, -0.1, 3.1,
                                  points=[0, 1, t, 1 + t], limit=200)[0]
    return 0.5 * kl(p) + 0.5 * kl(q)


put("js_check_half", js_quad(0.5), ".4f")
assert abs(js_quad(0.5) - 0.5 * math.log(2)) < 1e-6 and abs(js_quad(1.5) - math.log(2)) < 1e-6

# ============================================================ toy Wasserstein GAN with an exact critic
print("== toy critic")
rng = np.random.default_rng(11)
nd = 30
ang = rng.uniform(0.15 * math.pi, 0.85 * math.pi, nd)
data = np.stack([1.6 * np.cos(ang), 1.6 * np.sin(ang) - 0.6], 1) + 0.06 * rng.normal(size=(nd, 2))
gen0 = np.array([-1.4, -1.3]) + 0.35 * rng.normal(size=(nd, 2))


def critic(gen):
    """Exact Kantorovich-Rubinstein potential: max sum f(data)/n - sum f(gen)/n, |f_k - f_l| <= |z_k - z_l|."""
    Z = np.vstack([data, gen]); K = len(Z)
    r = np.r_[np.full(nd, 1 / nd), np.full(nd, -1 / nd)]
    Dz = np.linalg.norm(Z[:, None] - Z[None], axis=-1)
    rows, rhs = [], []
    for k in range(K):
        for l in range(K):
            if k != l:
                row = np.zeros(K); row[k] = 1; row[l] = -1; rows.append(row); rhs.append(Dz[k, l])
    res = optimize.linprog(-r, A_ub=np.array(rows), b_ub=np.array(rhs), bounds=(None, None), method="highs")
    fz = res.x - res.x[0]
    # transport partners from the primal (W1 between the two point clouds)
    Cg = np.linalg.norm(gen[:, None] - data[None], axis=-1)
    val, Pg, _, _, _ = lp_transport(np.full(nd, 1 / nd), np.full(nd, 1 / nd), Cg)
    assert abs(val + res.fun) < 1e-7
    return fz, Pg.argmax(1), val


gens, crit, W1s = [gen0], [], []
gen = gen0.copy()
for step in range(6):
    fz, partner, val = critic(gen)
    crit.append(fz); W1s.append(val)
    dirn = data[partner] - gen
    dist = np.linalg.norm(dirn, axis=1, keepdims=True)
    gen = gen + np.minimum(0.45, dist) * dirn / np.maximum(dist, 1e-12)
    gens.append(gen.copy())
fz, partner, val = critic(gen); crit.append(fz); W1s.append(val)
put("gan_W1", W1s, ".4f")
assert all(w2 < w1 for w1, w2 in zip(W1s, W1s[1:]))
np.savez_compressed(HERE / "critic.npz", data=data, gens=np.array(gens), crit=np.array(crit), W1=np.array(W1s))

# ============================================================ misc small numbers
put("tv_dirac", 2.0); put("brenier_split", [0.5, 0.5])

(HERE / "l4.json").write_text(json.dumps(OUT, indent=1))
print(f"wrote {len(OUT)} values to data/l4.json")
