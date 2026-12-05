"""
Every number and curve shown in the film is computed here, then read by the scenes (load_json / load_npz).
Run:  python data/compute.py      (writes data/l6.json and data/*.npz; prints the checks)

Conventions (as in the exercise sheet and the course book OT4ML, Lecture 6): noise X0 at t = 0, data X1 at
t = 1; the action has no factor 1/2, so its minimum is W2^2.
The Benamou-Brenier grid solver, the schedule-free landing ODE and the Laguerre-weight solver follow the
course's study guide (v2/_source/figures_L06.py).
"""
import json
import math
from pathlib import Path

import numpy as np
from scipy import integrate, optimize, sparse, stats
from scipy.optimize import linear_sum_assignment
from scipy.sparse.linalg import splu

HERE = Path(__file__).resolve().parent
NORM = stats.norm
OUT = {}


def put(key, val, fmt=None):
    OUT[key] = float(val) if np.ndim(val) == 0 else np.asarray(val).tolist()
    print(f"{key:34s} {val if fmt is None else format(val, fmt)}")


def gauss(x, m, s):
    return np.exp(-0.5 * ((x - m) / s) ** 2) / (s * math.sqrt(2 * math.pi))


def rk4(f, x, ts):
    out = [x.copy()]
    for t0, t1 in zip(ts[:-1], ts[1:]):
        h = t1 - t0
        k1 = f(t0, x); k2 = f(t0 + h / 2, x + h / 2 * k1); k3 = f(t0 + h / 2, x + h / 2 * k2); k4 = f(t1, x + h * k3)
        x = x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        out.append(x.copy())
    return np.array(out)


# ============================================================ running example: N(0,1) -> N(4, 2^2)
print("== running example")
put("re_W2sq", (4 - 0) ** 2 + (2 - 1) ** 2)
put("re_cost_minus", 4 ** 2 + 3 ** 2)                       # T(z) = 4 - 2z: E(4 - 3Z)^2 = 16 + 9
# mass balance on McCann's motion: alpha_t = N(4t, (1+t)^2), v_t(x) = 4 + (x - 4t)/(1+t)
t, a, b = 0.5, 1.0, 3.0
rho = lambda x, t: gauss(x, 4 * t, 1 + t)
v = lambda x, t: 4 + (x - 4 * t) / (1 + t)
mass = lambda t: NORM.cdf((b - 4 * t) / (1 + t)) - NORM.cdf((a - 4 * t) / (1 + t))
dmass = (mass(t + 1e-5) - mass(t - 1e-5)) / 2e-5
fin, fout = rho(a, t) * v(a, t), rho(b, t) * v(b, t)
put("mb_t", t); put("mb_a", a); put("mb_b", b)
put("mb_mass", mass(t), ".4f"); put("mb_rho_a", rho(a, t), ".4f"); put("mb_v_a", v(a, t), ".4f")
put("mb_rho_b", rho(b, t), ".4f"); put("mb_v_b", v(b, t), ".4f")
put("mb_flux_in", fin, ".4f"); put("mb_flux_out", fout, ".4f"); put("mb_dmass", dmass, ".4f")
assert abs(dmass - (fin - fout)) < 1e-6

# Gaussian paths in the (m, sigma) plane: action = int (m'^2 + s'^2) dt
paths = {
    "straight": (lambda t: 4 * t, lambda t: 1 + t, lambda t: 4.0, lambda t: 1.0),
    "bent": (lambda t: 4 * t, lambda t: 1 + t + 2 * t * (1 - t), lambda t: 4.0, lambda t: 3 - 4 * t),
    "clock": (lambda t: 4 * t * t, lambda t: 1 + t * t, lambda t: 8 * t, lambda t: 2 * t),
}
for k, (m, s, dm, ds) in paths.items():
    act = integrate.quad(lambda t: dm(t) ** 2 + ds(t) ** 2, 0, 1)[0]
    ln = integrate.quad(lambda t: math.hypot(dm(t), ds(t)), 0, 1)[0]
    put(f"path_{k}_action", act, ".4f"); put(f"path_{k}_length", ln, ".4f")
put("path_corner_action", 5.0 ** 2)     # constant speed 5: slide (5t, 1) on [0, 0.8], then widen (4, 1 + 5(t - 0.8))
put("path_corner_length", 4 + 1)
# mixture (1-t) a0 + t a1: on the line the velocity is unique, rho v = F0 - F1; action = int (F0-F1)^2 / LM
x = np.linspace(-14, 22, 400001)
r0, r1 = gauss(x, 0, 1), gauss(x, 4, 2)
F0, F1 = NORM.cdf(x), NORM.cdf((x - 4) / 2)
with np.errstate(all="ignore"):
    LM = np.where(np.abs(r0 - r1) > 1e-300, (r0 - r1) / (np.log(r0) - np.log(r1)), r0)
act_mix = np.trapezoid(np.where(LM > 0, (F0 - F1) ** 2 / LM, 0), x)
put("path_mixture_action", act_mix, ".4f")
# its length: int sqrt(energy(t)) dt (the energy blows up at both ends, the square root stays integrable)
mix_energy = lambda tt: np.trapezoid((F0 - F1) ** 2 / ((1 - tt) * r0 + tt * r1), x)
len_mix = integrate.quad(lambda tt: math.sqrt(mix_energy(tt)), 0, 1, limit=200,
                         points=[1e-6, 1e-4, 1e-2, 0.5, 0.99, 0.9999])[0]
put("path_mixture_length", len_mix, ".4f")
assert abs(integrate.quad(mix_energy, 0, 1, limit=200, points=[1e-6, 1e-4, 1e-2, 0.5, 0.99, 0.9999])[0]
           - act_mix) < 1e-3
for tt in [0.05, 0.5, 0.95]:
    e = np.trapezoid((F0 - F1) ** 2 / ((1 - tt) * r0 + tt * r1), x)
    put(f"mix_energy_{tt}", e, ".2f")
mix_t = np.linspace(0.01, 0.99, 99)
mix_e = np.array([np.trapezoid((F0 - F1) ** 2 / ((1 - tt) * r0 + tt * r1), x) for tt in mix_t])
print("mixture energy curve on [0.01, 0.99] integrates to", round(float(np.trapezoid(mix_e, mix_t)), 2), "of", round(act_mix, 2))
# the (m, sigma) curves, for the picture
tg = np.linspace(0, 1, 101)
np.savez(HERE / "paths.npz", t=tg, mix_t=mix_t, mix_e=mix_e,
         straight=np.c_[4 * tg, 1 + tg], bent=np.c_[4 * tg, 1 + tg + 2 * tg * (1 - tg)],
         clock=np.c_[4 * tg ** 2, 1 + tg ** 2],
         corner=np.c_[np.minimum(5 * tg, 4.0), 1 + np.maximum(5 * tg - 4.0, 0.0)])

# one particle: energies of three trips from 0 to 1
put("trip_const", 1.0)
put("trip_halfstop", 2 ** 2 * 0.5)

# rotation of the standard Gaussian in the plane: energy E|Jx|^2 = E|x|^2 = 2
put("rot_energy", 2.0)

# convexity: f(rho, v) = rho v^2 and J(a, m) = m^2 / a
f = lambda r, vv: r * vv * vv
put("ncvx_f20", f(2, 0)); put("ncvx_f02", f(0, 2)); put("ncvx_f11", f(1, 1))
J = lambda a, m: m * m / a
put("J_12", J(1, 2)); put("J_30", J(3, 0)); put("J_21", J(2, 1))

# dual potential: phi_t(x) = 8x + (x-4t)^2/(1+t) - 16t
phi = lambda t, x: 8 * x + (x - 4 * t) ** 2 / (1 + t) - 16 * t
E1 = integrate.quad(lambda x: phi(1, x) * gauss(x, 4, 2), -30, 40)[0]
E0 = integrate.quad(lambda x: phi(0, x) * gauss(x, 0, 1), -20, 20)[0]
put("dual_E1", E1, ".6f"); put("dual_E0", E0, ".6f"); put("dual_value", E1 - E0, ".6f")
for (tt, xx) in [(0.3, 0.7), (0.8, -1.2)]:
    h = 1e-5
    dt = (phi(tt + h, xx) - phi(tt - h, xx)) / (2 * h); dx = (phi(tt, xx + h) - phi(tt, xx - h)) / (2 * h)
    assert abs(dt + dx * dx / 4) < 1e-5 and abs(dx / 2 - v(xx, tt)) < 1e-6

# ============================================================ Benamou-Brenier on a grid
print("== grid solver")


class BB1D:
    """Benamou-Brenier on a 1D staggered grid, Douglas-Rachford (Papadakis, Peyre, Oudet 2014)."""

    def __init__(self, a0, a1, L, R, T):
        N = len(a0)
        self.N, self.T, self.dx, self.dt = N, T, (R - L) / N, 1.0 / T
        self.nr, self.nm = (T + 1) * N, T * (N + 1)
        rows, cols, vals, bb, r = [], [], [], [], 0
        ir = lambda k, i: k * N + i
        im = lambda k, j: self.nr + k * (N + 1) + j
        for i in range(N):
            rows += [r]; cols += [ir(0, i)]; vals += [1.0]; bb.append(a0[i]); r += 1
            rows += [r]; cols += [ir(T, i)]; vals += [1.0]; bb.append(a1[i]); r += 1
        for k in range(T):
            rows += [r]; cols += [im(k, 0)]; vals += [1.0]; bb.append(0.0); r += 1
            rows += [r]; cols += [im(k, N)]; vals += [1.0]; bb.append(0.0); r += 1
        for k in range(T):
            for i in range(N):
                rows += [r] * 4
                cols += [ir(k + 1, i), ir(k, i), im(k, i + 1), im(k, i)]
                vals += [1 / self.dt, -1 / self.dt, 1 / self.dx, -1 / self.dx]
                bb.append(0.0); r += 1
        A = sparse.csr_matrix((vals, (rows, cols)), shape=(r, self.nr + self.nm))[: r - 1]
        self.A, self.b = A, np.array(bb[: r - 1])
        self.lu = splu(sparse.csc_matrix(A @ A.T))
        It = np.zeros((T, T + 1)); It[range(T), range(T)] = 0.5; It[range(T), np.arange(T) + 1] = 0.5
        Ix = np.zeros((N, N + 1)); Ix[range(N), range(N)] = 0.5; Ix[range(N), np.arange(N) + 1] = 0.5
        self.It, self.Ix = It, Ix
        self.Kt = np.linalg.inv(np.eye(T + 1) + It.T @ It)
        self.Kx = np.linalg.inv(np.eye(N + 1) + Ix.T @ Ix)
        self.a0, self.a1 = a0, a1

    def split(self, U):
        return U[: self.nr].reshape(self.T + 1, self.N), U[self.nr:].reshape(self.T, self.N + 1)

    def interp(self, U):
        rho, m = self.split(U)
        return self.It @ rho, m @ self.Ix.T

    def proj_C(self, U):
        return U - self.A.T @ self.lu.solve(self.A @ U - self.b)

    def proj_D(self, U, rb, mb):
        rho, m = self.split(U)
        U2 = np.concatenate([(self.Kt @ (rho + self.It.T @ rb)).ravel(), ((m + mb @ self.Ix) @ self.Kx.T).ravel()])
        rb2, mb2 = self.interp(U2)
        return U2, rb2, mb2

    @staticmethod
    def prox_J(a, m, tau):
        A = np.maximum(a, 0.0) + 1.0
        for _ in range(60):
            fA = (A - a) * (A + 2 * tau) ** 2 - tau * m * m
            A = A - fA / ((A + 2 * tau) ** 2 + 2 * (A - a) * (A + 2 * tau))
        A = np.where(A > 1e-14, A, 0.0)
        return A, np.where(A > 0, m * A / (A + 2 * tau), 0.0)

    def solve(self, iters, gamma=10.0, snap=()):
        T, N = self.T, self.N
        tk = np.arange(T + 1)[:, None] / T
        U = np.concatenate([((1 - tk) * self.a0 + tk * self.a1).ravel(), np.zeros(T * (N + 1))])
        rb, mb = self.interp(U)
        wU, wr, wm = U.copy(), rb.copy(), mb.copy()
        xU, xr, xm = self.proj_D(wU, wr, wm)
        tau = gamma * self.dt * self.dx
        actions, snaps = [], {}
        for it in range(1, iters + 1):
            yU = self.proj_C(2 * xU - wU)
            yr, ym = self.prox_J(2 * xr - wr, 2 * xm - wm, tau)
            wU, wr, wm = wU + yU - xU, wr + yr - xr, wm + ym - xm
            xU, xr, xm = self.proj_D(wU, wr, wm)
            with np.errstate(all="ignore"):
                actions.append(float(np.where(yr > 0, ym * ym / yr, 0.0).sum() * self.dt * self.dx))
            if it in snap:
                snaps[it] = self.split(self.proj_C(xU))[0].copy()
        self.U = self.proj_C(xU)
        return np.array(actions), snaps


L, R, N, T = -4.0, 4.0, 64, 32
dx = (R - L) / N
xc = L + (np.arange(N) + 0.5) * dx
a0 = 0.5 * gauss(xc, -2, 0.4) + 0.5 * gauss(xc, 0, 0.4)
a1 = gauss(xc, 2, 0.6)
a0 /= a0.sum() * dx; a1 /= a1.sum() * dx
S = BB1D(a0, a1, L, R, T)
snap_its = (1, 10, 50, 1000)
acts, snaps = S.solve(1000, snap=snap_its)
edges = L + dx * np.arange(N + 1)
c0 = np.concatenate([[0], np.cumsum(a0 * dx)]); c1 = np.concatenate([[0], np.cumsum(a1 * dx)])
uu = (np.arange(400000) + 0.5) / 400000
qa, qb = np.interp(uu, c0, edges), np.interp(uu, c1, edges)
ref = float(np.mean((qa - qb) ** 2))
put("bb_ref_W2sq", ref, ".4f")
for it in [50, 100, 250, 500, 1000]:
    put(f"bb_action_{it}", acts[it - 1], ".4f")
mcc = []
for k in range(T + 1):
    tt = k / T
    hh, _ = np.histogram((1 - tt) * qa + tt * qb, bins=edges)
    mcc.append(hh / (len(uu) * dx))
np.savez(HERE / "bb.npz", x=xc, edges=edges, rho=S.split(S.U)[0], mccann=np.array(mcc), actions=acts,
         **{f"snap{k}": v for k, v in snaps.items()})
put("bb_N", N); put("bb_T", T)

# ============================================================ flow matching, two atoms: N(0,1) -> (d_-1 + d_1)/2
print("== two atoms")
v2a = lambda t, x: (np.tanh(t * x / (1 - t) ** 2) - x) / (1 - t)
put("ta_v_05_02", v2a(0.5, 0.2), ".4f")
put("ta_v_09_05", v2a(0.9, 0.5), ".4f")
put("ta_post_05_02", 1 / (1 + math.exp(-2 * 0.5 * 0.2 / 0.25)), ".4f")
put("ta_W2sq", 2 - 2 * math.sqrt(2 / math.pi), ".4f")
put("ta_pairs_cost", 2.0)


def ta_energy(t):
    # E[v_t(X_t)^2], X_t = (1-t) Z + t S, S = +-1
    z = np.linspace(-9, 9, 6001)
    w = gauss(z, 0, 1)
    xs = (1 - t) * z + t * 1.0     # by symmetry, S = +1 and S = -1 give the same E[v^2]
    return np.trapezoid(v2a(t, xs) ** 2 * w, z)


tt = np.r_[np.linspace(0, 0.99, 1500), 1 - np.geomspace(0.01, 1e-5, 300)[1:]]
en = np.array([ta_energy(s) for s in tt])
# as t -> 1 the atom is known from X_t, v_t(X_t) -> X1 - X0 and the energy tends to E(X1 - X0)^2 = 2
assert abs(en[-1] - 2) < 1e-2
act_ta = np.trapezoid(np.r_[en, 2.0], np.r_[tt, 1.0])
put("ta_action", act_ta, ".4f")
put("ta_floor", 2 - act_ta, ".4f")
put("ta_floor_t0", 2 - ta_energy(0.0), ".4f")
put("ta_floor_t05", 2 - ta_energy(0.5), ".4f")
put("ta_floor_t09", 2 - ta_energy(0.9), ".4f")
# Monte Carlo check of v_{1/2}(0.2): average of X1 - X0 among pairs with X_{1/2} near 0.2
rng = np.random.default_rng(0)
z = rng.standard_normal(40_000_000); s = rng.choice([-1.0, 1.0], z.size)
sel = np.abs(0.5 * z + 0.5 * s - 0.2) < 0.01
put("ta_mc_v", float(np.mean(s[sel] - z[sel])), ".4f")
put("ta_mc_n", int(sel.sum()))
del z, s, sel
# trajectories (fine RK4 with a time grid that refines near t = 1)
starts = np.array([-2.0, -1.2, -0.6, -0.15, 0.15, 0.6, 1.2, 2.0])
tg = np.r_[np.linspace(0, 0.9, 181), 1 - np.geomspace(0.1, 1e-4, 120)[1:]]
traj = rk4(v2a, starts, tg)
traj = np.vstack([traj, np.sign(starts)[None]])
tg = np.r_[tg, 1.0]
np.savez(HERE / "two_atoms.npz", t=tg, x=traj, starts=starts)
put("ta_T1_m001", rk4(v2a, np.array([-0.01, 0.01]), np.r_[np.linspace(0, 0.9, 400), 1 - np.geomspace(0.1, 1e-5, 400)[1:]])[-1][0], ".4f")
# Euler with K steps from four points
pts = np.array([-1.5, -0.3, 0.4, 2.0])
for K in [1, 2, 4, 10]:
    xk = pts.copy()
    for k in range(K):
        xk = xk + (1 / K) * v2a(k / K, xk)
    put(f"ta_euler_{K}", np.round(xk, 3))

# ============================================================ flow matching, running example with independent pairs
print("== running example, independent pairs")
s2 = lambda t: (1 - t) ** 2 + 4 * t ** 2
vfm = lambda t, x: 4 + (5 * t - 1) / s2(t) * (x - 4 * t)
put("fm_pairs_cost", 16 + 1 + 4)
act_fm = integrate.quad(lambda t: 16 + (5 * t - 1) ** 2 / s2(t), 0, 1)[0]
put("fm_action", act_fm, ".4f")
assert abs(act_fm - (21 - math.pi)) < 1e-9
put("fm_floor", 21 - act_fm, ".6f")
put("fm_sigma_half", math.sqrt(s2(0.5)), ".4f")
put("mc_sigma_half", 1.5)
# trajectories: x(t) = 4t + sigma_t x0 (order preserved on the line); check against the ODE
x0s = np.array([-2.0, -1.0, 0.0, 1.0, 2.0])
tg = np.linspace(0, 1, 201)
num = rk4(vfm, x0s, tg)
assert np.abs(num - (4 * tg[:, None] + np.sqrt(s2(tg))[:, None] * x0s)).max() < 1e-8
np.savez(HERE / "re_fans.npz", t=tg, x0=x0s, fm=num, mccann=4 * tg[:, None] + (1 + tg)[:, None] * x0s)

# ============================================================ conditional expectation toy example
print("== conditional expectation")
P = np.array([[0, 1], [0, 3], [1, 2], [1, 6]], float)
ce = {0: P[P[:, 0] == 0, 1].mean(), 1: P[P[:, 0] == 1, 1].mean()}
put("ce_E0", ce[0]); put("ce_E1", ce[1])
put("ce_mse_best", np.mean((P[:, 1] - np.array([ce[x] for x in P[:, 0]])) ** 2))
other = np.where(P[:, 0] == 0, 3.0, 4.0)                    # guess 3 instead of 2 when X = 0
put("ce_mse_other", np.mean((P[:, 1] - other) ** 2))
put("ce_gap", np.mean((other - np.array([ce[x] for x in P[:, 0]])) ** 2))
assert abs(OUT["ce_mse_other"] - OUT["ce_mse_best"] - OUT["ce_gap"]) < 1e-12
put("ce_EY2", np.mean(P[:, 1] ** 2))
put("ce_EEY2", np.mean(np.array([ce[x] for x in P[:, 0]]) ** 2))
h = np.where(P[:, 0] == 0, 1.0, 2.0)
put("ce_tower_lhs", np.mean(h * P[:, 1])); put("ce_tower_rhs", np.mean(h * np.array([ce[x] for x in P[:, 0]])))

# ============================================================ Tweedie and the score
print("== Tweedie")
sig = 0.5
rho_s = lambda z: 0.5 * gauss(z, 1, sig) + 0.5 * gauss(z, -1, sig)
score = lambda z: (rho_s(z + 1e-6) - rho_s(z - 1e-6)) / 2e-6 / rho_s(z)
put("tw_score_03", score(0.3), ".4f")
put("tw_denoised_03", 0.3 + sig ** 2 * score(0.3), ".4f")
put("tw_tanh_03", math.tanh(0.3 / sig ** 2), ".4f")
# Gaussian signal W ~ N(1, 2^2), sigma = 1, z = 3: shrinkage
put("tw_gauss", 1 + 4 / (4 + 1) * (3 - 1), ".4f")
# score -> velocity, two atoms at t = 1/2, x = 0.2
tq, xq = 0.5, 0.2
rho_t = lambda x: 0.5 * gauss(x, tq, 1 - tq) + 0.5 * gauss(x, -tq, 1 - tq)
sc = (math.log(rho_t(xq + 1e-6)) - math.log(rho_t(xq - 1e-6))) / 2e-6
put("sv_score", sc, ".4f")
put("sv_velocity", xq / tq + (1 - tq) / tq * sc, ".4f")
# schedules on the line: noise N(0,1) -> 0.3 d_-2 + 0.7 d_1; linear and variance-preserving (cos/sin)
ys, ws = np.array([-2.0, 1.0]), np.array([0.3, 0.7])
put("sch_boundary", NORM.ppf(0.3), ".4f")


def post_mean(lam, y):
    lw = np.log(ws)[None, :] - 0.5 * (y[:, None] - lam * ys[None, :]) ** 2
    lw -= lw.max(1, keepdims=True); w = np.exp(lw); w /= w.sum(1, keepdims=True)
    return w @ ys


q = NORM.ppf((np.arange(16) + 0.5) / 16)
lam = np.r_[np.linspace(0, 3, 301), np.geomspace(3, 5000, 700)[1:]]  # t / (1 - t) at t = 0.999 is 999
Y = rk4(lambda l, y: post_mean(l, y), q, lam)          # schedule-free variables: y = x / b, lambda = a / b
land = Y[-1] / lam[-1]
paths_s = {}
tg = np.r_[np.linspace(0, 0.97, 200), 1 - np.geomspace(0.03, 1e-3, 40)[1:]]
for name, (aa, bb) in {"linear": (lambda t: t, lambda t: 1 - t),
                       "vp": (lambda t: np.sin(np.pi * t / 2), lambda t: np.cos(np.pi * t / 2))}.items():
    lt = aa(tg) / bb(tg)
    yt = np.array([np.interp(lt, lam, Y[:, i]) for i in range(len(q))]).T
    paths_s[name] = np.vstack([bb(tg)[:, None] * yt, np.round(land)[None]])
np.savez(HERE / "schedules.npz", t=np.r_[tg, 1.0], q=q, land=land, **paths_s)
put("sch_land_check", float(np.abs(np.round(land) - np.where(q < NORM.ppf(0.3), -2, 1)).max()))
# stochastic sampler with the same marginals (linear schedule): dX = [v + (s^2/2) score] dt + s dW
def mix_post(t, x):
    lw = np.log(ws)[None, :] - 0.5 * (x[:, None] - t * ys[None, :]) ** 2 / (1 - t) ** 2
    lw -= lw.max(1, keepdims=True); w = np.exp(lw)
    return w / w.sum(1, keepdims=True)


s_kick = 0.8
rng = np.random.default_rng(12)
nsde = 4000
x_ode = NORM.ppf((np.arange(nsde) + 0.5) / nsde)
x_sde = x_ode.copy()
starts_sde = np.r_[np.full(6, -0.5), np.full(3, -1.5), np.full(3, 1.0)]   # six random runs from one start near the border
xs = starts_sde.copy()
t, rec_t, rec = 0.0, [0.0], [xs.copy()]
hist_t, hist = 0.5, {}
while t < 0.999:
    dt = min(2e-3, 0.03 * (1 - t) ** 2 / s_kick ** 2, 0.999 - t)
    for name in ("ode", "sde", "paths"):
        x = {"ode": x_ode, "sde": x_sde, "paths": xs}[name]
        w = mix_post(t, x)
        m1 = w @ ys
        v = (m1 - x) / (1 - t)
        if name == "ode":
            x_ode = x + dt * v
        else:
            score = (t * m1 - x) / (1 - t) ** 2
            xn = x + dt * (v + 0.5 * s_kick ** 2 * score) + s_kick * math.sqrt(dt) * rng.standard_normal(len(x))
            if name == "sde":
                x_sde = xn
            else:
                xs = xn
    if t < hist_t <= t + dt:
        hist = {"ode": x_ode.copy(), "sde": x_sde.copy()}
    t += dt
    if len(rec_t) == 0 or t - rec_t[-1] > 0.004 or t >= 0.999:
        rec_t.append(t); rec.append(xs.copy())
land_sde = np.where(xs > -0.5, 1.0, -2.0)
put("sde_kick", s_kick)
put("sde_frac_minus2", float((x_sde < -0.5).mean()), ".3f")
put("ode_frac_minus2", float((x_ode < -0.5).mean()), ".3f")
put("sde_hist_ks", float(stats.ks_2samp(hist["ode"], hist["sde"]).statistic), ".3f")
np.savez(HERE / "sde.npz", t=np.array(rec_t), paths=np.array(rec), starts=starts_sde, land=land_sde,
         hist_ode=hist["ode"], hist_sde=hist["sde"])

# bisection on the flow for the boundary
lo, hi = -2.0, 1.0
for _ in range(40):
    mid = 0.5 * (lo + hi)
    yy = rk4(lambda l, y: post_mean(l, y), np.array([mid]), lam)[-1][0] / lam[-1]
    lo, hi = (mid, hi) if yy < -0.5 else (lo, mid)
put("sch_boundary_flow", 0.5 * (lo + hi), ".5f")

# ============================================================ Gaussians in the plane
print("== Gaussians in the plane")


def sqrtm(Sm):
    w, U = np.linalg.eigh(Sm)
    return U @ np.diag(np.sqrt(w)) @ U.T


def isqrtm(Sm):
    w, U = np.linalg.eigh(Sm)
    return U @ np.diag(1 / np.sqrt(w)) @ U.T


def fm_map(S0, S1, t=1.0):
    r0, ir0 = sqrtm(S0), isqrtm(S0)
    C = ir0 @ S1 @ ir0
    return r0 @ sqrtm((1 - t) ** 2 * np.eye(2) + t ** 2 * C) @ ir0


def ot_map(S0, S1):
    r0, ir0 = sqrtm(S0), isqrtm(S0)
    return ir0 @ sqrtm(r0 @ S1 @ r0) @ ir0


cost = lambda Tm, S0: np.trace((Tm - np.eye(2)) @ S0 @ (Tm - np.eye(2)).T)
S0 = np.diag([4.0, 1.0]); S1 = np.array([[2.0, 1.0], [1.0, 2.0]])
Tfm, Tot = fm_map(S0, S1), ot_map(S0, S1)
assert np.allclose(Tfm @ S0 @ Tfm.T, S1) and np.allclose(Tot @ S0 @ Tot.T, S1)
put("hr_commutator", S0 @ S1 - S1 @ S0)
put("hr_Tfm", np.round(Tfm, 3)); put("hr_Tot", np.round(Tot, 3))
put("hr_cost_fm", cost(Tfm, S0), ".4f"); put("hr_W2sq", cost(Tot, S0), ".4f")
put("hr_excess_pct", 100 * (cost(Tfm, S0) / cost(Tot, S0) - 1), ".2f")
put("hr_pairs_cost", np.trace(S0) + np.trace(S1))
put("hr_eig_fm", np.sort(np.linalg.eigvals(Tfm).real))
# least-energy field of the same path vs the flow-matching field (the FM field is not a gradient here)
At = lambda t: (t * S1 - (1 - t) * S0) @ np.linalg.inv((1 - t) ** 2 * S0 + t ** 2 * S1)
put("hr_At_half", np.round(At(0.5), 4))
# reflow: straight segments x -> ((1-t) I + t Tfm) x never degenerate
dets = [np.linalg.det((1 - s) * np.eye(2) + s * Tfm) for s in np.linspace(0, 1, 1001)]
put("hr_reflow_min_det", min(dets), ".4f")
# commuting case diag(4,1) -> diag(1,4)
S1c = np.diag([1.0, 4.0])
put("cm_Tfm", np.round(fm_map(S0, S1c), 4)); put("cm_W2sq", cost(ot_map(S0, S1c), S0), ".4f")
act_c = integrate.quad(lambda t: sum(((t * S1c[i, i] - (1 - t) * S0[i, i]) /
                                     math.sqrt((1 - t) ** 2 * S0[i, i] + t ** 2 * S1c[i, i])) ** 2 for i in range(2)),
                       0, 1)[0]
put("cm_action", act_c, ".4f")
# 12 points on the 1-standard-deviation ellipse of Sigma0, their flow paths, and both images
ang = np.deg2rad(np.arange(0, 360, 30))
p0 = np.c_[np.cos(ang), np.sin(ang)] @ sqrtm(S0).T
tg = np.linspace(0, 1, 61)
fm_paths = np.array([[fm_map(S0, S1, s) @ p for p in p0] for s in tg])
np.savez(HERE / "hidden_rotation.npz", p0=p0, t=tg, fm_paths=fm_paths, fm_end=p0 @ Tfm.T, ot_end=p0 @ Tot.T,
         ot_paths=np.array([[((1 - s) * np.eye(2) + s * Tot) @ p for p in p0] for s in tg]),
         sqrtS0=sqrtm(S0), sqrtS1=sqrtm(S1))
# exercise 2: shear of both ends
Ts = np.diag([2.0, 1.0]); A = np.array([[1.0, 1.0], [0.0, 1.0]])
Sa0, Sa1 = A @ A.T, A @ np.diag([4.0, 1.0]) @ A.T
Ssh = A @ Ts @ np.linalg.inv(A)
put("sh_S0", Sa0); put("sh_S1", Sa1); put("sh_map", Ssh)
put("sh_cost_map", cost(Ssh, Sa0), ".4f"); put("sh_W2sq", cost(ot_map(Sa0, Sa1), Sa0), ".4f")
put("sh_Tot", np.round(ot_map(Sa0, Sa1), 3))
put("sh_excess_pct", 100 * (cost(Ssh, Sa0) / cost(ot_map(Sa0, Sa1), Sa0) - 1), ".1f")
assert np.allclose(fm_map(Sa0, Sa1), Ssh)   # flow matching on the sheared problem gives exactly A T* A^-1

# ============================================================ 2D toy data: noise N(0, I) -> three small clusters
print("== 2D toy")
CENT = np.array([[-3.0, 0.0], [3.0, 0.0], [0.0, 1.0]])
SC = 0.3


def v_mix(t, x):
    """exact flow-matching field (sheet Ex. 5): independent pairs, N(0,I) -> mixture of N(c_k, SC^2 I), weights 1/3"""
    st2 = (1 - t) ** 2 + t ** 2 * SC ** 2
    lw = -((x[:, None, :] - t * CENT[None]) ** 2).sum(-1) / (2 * st2)
    lw -= lw.max(1, keepdims=True); w = np.exp(lw); w /= w.sum(1, keepdims=True)
    out = np.zeros_like(x)
    for k in range(3):
        vk = CENT[k] + (t * SC ** 2 - (1 - t)) / st2 * (x - t * CENT[k])
        out += w[:, [k]] * vk
    return out


rng = np.random.default_rng(7)
noise = rng.standard_normal((1500, 2))
lab = rng.integers(0, 3, 1500)
data = CENT[lab] + SC * rng.standard_normal((1500, 2))
n = 14
X0, X1 = noise[:n], data[:n]
Cm = ((X0[:, None] - X1[None]) ** 2).sum(-1)
_, sig_ot = linear_sum_assignment(Cm)
tg = np.r_[np.linspace(0, 0.98, 197), 1 - np.geomspace(0.02, 1e-3, 30)[1:], 1.0]
flow = rk4(v_mix, X0, tg)
cloud = rk4(v_mix, noise[:1500], np.linspace(0, 1, 41))
np.savez(HERE / "toy2d.npz", noise=noise, data=data, X0=X0, X1=X1, sig_ot=sig_ot, t=tg, flow=flow,
         cloud=cloud, centers=CENT)
put("toy_pairs_cost_indep", Cm[np.arange(n), np.arange(n)].mean(), ".3f")
put("toy_pairs_cost_ot", Cm[np.arange(n), sig_ot].mean(), ".3f")
mean_data = CENT.mean(0)
put("toy_data_mean", mean_data)
one = noise[:200] + v_mix(0.0, noise[:200])
put("toy_one_step_spread", float(np.abs(one - mean_data).max()), ".2e")

# ============================================================ noise to three atoms: flow cells vs Laguerre cells
print("== three atoms (this takes a minute)")


def land2d(zz, Yc, p, lam_max=60.0):
    logp = np.log(p)
    lams = np.concatenate([np.linspace(0, 2, 61), np.geomspace(2, lam_max, 121)[1:]])

    def post(lm, y):
        d2 = ((y[:, None, :] - lm * Yc[None, :, :]) ** 2).sum(-1)
        lw = logp[None, :] - 0.5 * d2
        lw -= lw.max(1, keepdims=True); w = np.exp(lw)
        return w / w.sum(1, keepdims=True)
    y = rk4(lambda lm, y: post(lm, y) @ Yc, zz, lams)[-1]
    return np.argmax(post(lam_max, y), 1)


def laguerre(Yc, p, n=401, box=6.0):
    u = np.linspace(-box, box, n)
    G1, G2 = np.meshgrid(u, u)
    zg = np.c_[G1.ravel(), G2.ravel()]
    wg = np.exp(-0.5 * (zg ** 2).sum(1)); wg /= wg.sum()
    D = ((zg[:, None, :] - Yc[None, :, :]) ** 2).sum(-1)

    def masses(gf, temp):
        g = np.concatenate([[0.0], gf])
        cc = -(D - g[None, :]) / temp
        cc -= cc.max(1, keepdims=True); w = np.exp(cc); w /= w.sum(1, keepdims=True)
        return (wg[:, None] * w).sum(0)
    g = np.zeros(len(Yc) - 1)
    for temp in [0.3, 0.1, 0.03, 0.01, 0.003]:
        g = optimize.root(lambda gf: masses(gf, temp)[1:] - p[1:], g, method="hybr").x
    return np.concatenate([[0.0], g])


pw = np.ones(3) / 3
gL = laguerre(CENT, pw)
ng = 321
u = np.linspace(-5.5, 5.5, ng)
G1, G2 = np.meshgrid(u, u)
zg = np.c_[G1.ravel(), G2.ravel()]
wg = np.exp(-0.5 * (zg ** 2).sum(1)); wg /= wg.sum()
lab_fm = land2d(zg, CENT, pw)
psi = ((zg[:, None, :] - CENT[None]) ** 2).sum(-1) - gL[None]
lab_ot = np.argmin(psi, 1)
put("cells_mass_fm", np.array([wg[lab_fm == k].sum() for k in range(3)]))
put("cells_mass_ot", np.array([wg[lab_ot == k].sum() for k in range(3)]))
put("cells_diff_pct", 100 * wg[lab_fm != lab_ot].sum(), ".2f")
W2c = float((wg * psi[np.arange(len(zg)), lab_ot]).sum() + pw @ gL)
exc = float((wg * (psi[np.arange(len(zg)), lab_fm] - psi.min(1))).sum())
put("cells_W2sq", W2c, ".3f"); put("cells_excess_pct", 100 * exc / W2c, ".2f")
# trajectories in physical time (linear schedule): x = (1 - t) y, lambda = t / (1 - t), dy/dlambda = posterior mean
z0 = np.array([[a_, b_] for a_ in np.linspace(-2.4, 2.4, 7) for b_ in np.linspace(-2.4, 2.4, 7)])
lams3 = np.concatenate([np.linspace(0, 2, 81), np.geomspace(2, 400, 200)[1:]])


def post3(lm, y):
    d2 = ((y[:, None, :] - lm * CENT[None, :, :]) ** 2).sum(-1)
    lw = np.log(pw)[None, :] - 0.5 * d2
    lw -= lw.max(1, keepdims=True); w = np.exp(lw)
    return w / w.sum(1, keepdims=True)


Ytr = rk4(lambda lm, y: post3(lm, y) @ CENT, z0, lams3)
t3 = np.r_[np.linspace(0, 0.97, 120), 1 - np.geomspace(0.03, 1 / 401, 30)[1:]]
traj3 = np.stack([(1 - tt) * np.array([np.interp(tt / (1 - tt), lams3, Ytr[:, i, d]) for i in range(len(z0))
                                      for d in (0, 1)]).reshape(len(z0), 2) for tt in t3])
traj3 = np.concatenate([traj3, CENT[np.argmax(post3(400, Ytr[-1]), 1)][None]], 0)
np.savez(HERE / "cells.npz", u=u, lab_fm=lab_fm.reshape(ng, ng), lab_ot=lab_ot.reshape(ng, ng), g=gL, centers=CENT,
         t3=np.r_[t3, 1.0], traj3=traj3)

# ============================================================ Schroedinger bridges (paths for the picture)
print("== bridges")
eps = 0.2
put("sb_eps", eps); put("sb_var_half", eps * 0.25, ".3f")
rng = np.random.default_rng(3)
tb = np.linspace(0, 1, 101)
B = np.cumsum(np.r_[np.zeros((1, 400)), rng.standard_normal((100, 400)) * math.sqrt(0.01)], 0)
bridge = math.sqrt(eps) * (B - tb[:, None] * B[-1][None])
put("sb_var_half_mc", float(bridge[50].var()), ".4f")
np.savez(HERE / "bridges.npz", t=tb, noise=bridge[:, :12], free=math.sqrt(eps) * B[:, :12])

# ============================================================ multimarginal: barycenter of two Gaussians
put("bar_t", 0.5); put("bar_mean", 2.0); put("bar_sd", 1.5)

(HERE / "l6.json").write_text(json.dumps(OUT, indent=1))
print(f"wrote {len(OUT)} values to data/l6.json")
