"""
Optimal Transport in 3 minutes: a Manim explainer.

Scenes (rendered separately, then concatenated by render.sh):
  S1_Hook          Monge's pile of sand and the hole (1781)
  S2_Monge         discrete Monge: matchings, cost, push-forward, why maps fail
  S3_Kantorovich   transport plans, the coupling matrix, the linear program
  S4_Wasserstein   W_p, shift experiment vs TV, displacement interpolation
  S5_Sinkhorn      entropic regularisation and Sinkhorn's iterations
  S6_Applications  noise -> data transport, ML applications, recap

Notation follows the course slides (Peyre): alpha, beta, T_# alpha, P in U(a,b), <C,P>.

Voice-over: narration.py holds the script, make_voice.py synthesises voice/<key>.wav. Each beat
(self.say / caption(..., say=key)) starts its clip and holds the picture until the clip is over.
Without voice/durations.json the scenes render silent, with reading pauses instead.
"""

import json
from itertools import permutations
from pathlib import Path

import numpy as np
from manim import *
from scipy.optimize import linear_sum_assignment
from scipy.special import erf, logsumexp

# ---------------------------------------------------------------- style
BG = "#0E1117"
SRC = "#4FC3F7"   # source measure alpha: blue
TGT = "#FF8A50"   # target measure beta: orange
PLAN = "#FFD54F"  # transport plan / map: yellow
MUTED = "#9AA3B2"
INK = "#E6E9EF"
BAD = "#EF5350"
FONT = "Inter"

config.background_color = BG

VOICE_DIR = Path(__file__).resolve().parent / "voice"
try:
    VOICE = json.loads((VOICE_DIR / "durations.json").read_text())
except FileNotFoundError:
    VOICE = {}

MathTex.set_default(color=INK)
Tex.set_default(color=INK)


class OTScene(Scene):
    """Base scene with a caption bar and a section title."""

    cap = None
    voice_end = -1.0  # no clip yet: the first one starts immediately
    GAP = 0.2  # silence between two narration clips

    def say(self, key):
        """Start narration clip `key`, after the previous clip (plus a short gap) has finished.

        Placement relies on renderer.time, which manim only keeps exact when animations are
        rendered, not reused from its cache: render with --disable_caching (render.sh does).
        """
        self.sync()
        clip = VOICE.get(key)
        if clip:
            self.add_sound(str(VOICE_DIR / f"{key}.wav"))
            self.voice_end = self.renderer.time + clip["duration"]

    def sync(self, gap=None):
        """Hold the current frame until the narration is over."""
        rest = self.voice_end + (self.GAP if gap is None else gap) - self.renderer.time
        if rest > 0.02:
            self.wait(rest)

    def hold(self, t):
        """Reading pause. With narration, it never runs past the end of the current clip."""
        if VOICE:
            t = min(t, self.voice_end + self.GAP - self.renderer.time)
        if t > 0.02:
            self.wait(t)

    def caption(self, text, run_time=0.6, play=True, say=None):
        if say:
            self.say(say)
        new = Text(text, font=FONT, font_size=25, color=INK)
        if new.width > 13.2:
            new.scale_to_fit_width(13.2)
        new.to_edge(DOWN, buff=0.32)
        anims = [FadeIn(new, shift=0.12 * UP)]
        if self.cap is not None:
            anims.append(FadeOut(self.cap, shift=0.12 * UP))
        self.cap = new
        if play:
            self.play(*anims, run_time=run_time)
        return anims

    def section(self, number, title):
        num = Text(number, font=FONT, font_size=30, color=PLAN, weight=BOLD)
        txt = Text(title, font=FONT, font_size=30, color=INK, weight=BOLD)
        g = VGroup(num, txt).arrange(RIGHT, buff=0.25)
        g.to_corner(UL, buff=0.45)
        line = Line(g.get_left(), g.get_left() + 3.2 * RIGHT, color=PLAN, stroke_width=2)
        line.next_to(g, DOWN, buff=0.12, aligned_edge=LEFT)
        return VGroup(g, line)


def gauss(x, m, s):
    return np.exp(-0.5 * ((x - m) / s) ** 2) / (s * np.sqrt(2 * np.pi))


def density_mob(axes, xs, ys, color, fill_opacity=0.45, stroke_width=3):
    pts = [axes.c2p(x, y) for x, y in zip(xs, ys)]
    curve = VMobject(stroke_color=color, stroke_width=stroke_width)
    curve.set_points_as_corners(pts)
    area = VMobject(stroke_width=0, fill_color=color, fill_opacity=fill_opacity)
    area.set_points_as_corners([axes.c2p(xs[0], 0)] + pts + [axes.c2p(xs[-1], 0), axes.c2p(xs[0], 0)])
    return VGroup(area, curve)


# =====================================================================
# 1. Hook: Monge's pile of sand
# =====================================================================
class S1_Hook(OTScene):
    def construct(self):
        title = Text("Optimal Transport", font=FONT, font_size=76, weight=BOLD, color=INK)
        sub = Text("the mathematics of moving mass, cheaply", font=FONT, font_size=32, color=MUTED)
        VGroup(title, sub).arrange(DOWN, buff=0.35)
        self.say("s1_intro")
        self.play(Write(title), run_time=1.3)
        self.play(FadeIn(sub, shift=0.2 * UP), run_time=0.7)
        self.hold(0.3)
        self.play(FadeOut(sub), title.animate.scale(0.5).to_corner(UL, buff=0.45), run_time=0.9)

        # ground, pile (source) and hole (target), both made of grains
        yg = -0.35
        s = 0.2
        ground = Line([-7.2, yg, 0], [7.2, yg, 0], color=MUTED, stroke_width=2)

        def profile(x):
            return 1.9 * np.exp(-((x / 1.15) ** 2))

        cols = np.arange(-2.3, 2.3 + 1e-6, s)
        pile_pos, hole_pos, levels = [], [], []
        for c in cols:
            k = int(profile(c) / s + 0.35)
            for lev in range(k):
                pile_pos.append([c - 3.7, yg + s / 2 + lev * s, 0])
                hole_pos.append([c + 3.7, yg - s / 2 - lev * s, 0])
                levels.append(lev)

        grains = VGroup(*[
            Square(side_length=s * 0.86, stroke_width=0, fill_color=SRC, fill_opacity=0.95).move_to(p)
            for p in pile_pos
        ])
        slots = VGroup(*[
            Square(side_length=s * 0.86, stroke_color=TGT, stroke_width=1.2, stroke_opacity=0.8,
                   fill_color=TGT, fill_opacity=0.12).move_to(p)
            for p in hole_pos
        ])
        lab_pile = Text("pile of sand (déblais)", font=FONT, font_size=24, color=SRC)
        lab_pile.next_to(grains, UP, buff=0.3)
        lab_hole = Text("hole to fill (remblais)", font=FONT, font_size=24, color=TGT)
        lab_hole.next_to(slots, DOWN, buff=0.3)
        a_lab = MathTex(r"\alpha", color=SRC, font_size=44).next_to(grains, LEFT, buff=0.4)
        b_lab = MathTex(r"\beta", color=TGT, font_size=44).next_to(slots, RIGHT, buff=0.4)

        self.play(Create(ground), run_time=0.5)
        self.play(
            LaggedStart(*[FadeIn(g, scale=0.5) for g in grains], lag_ratio=0.004),
            LaggedStart(*[FadeIn(g, scale=0.5) for g in slots], lag_ratio=0.004),
            FadeIn(lab_pile), FadeIn(lab_hole), FadeIn(a_lab), FadeIn(b_lab),
            run_time=1.6,
        )
        self.caption("Gaspard Monge, 1781: how do you move a pile of sand into a hole with the least effort?", say="s1_monge")
        self.hold(3.2)
        self.caption("Effort  =  Σ  (mass moved) × (distance travelled).   Which grain should go where?", say="s1_effort")
        self.hold(1.0)

        # top grains go first and fill the deepest slots (level l -> level l)
        order = sorted(range(len(grains)), key=lambda i: -levels[i])
        moves = [grains[i].animate(path_arc=-PI / 2.6).move_to(hole_pos[i]) for i in order]
        self.play(LaggedStart(*moves, lag_ratio=0.012), run_time=5.0)
        self.caption("Optimal transport: the cheapest way to turn one distribution of mass into another.", say="s1_def")
        self.hold(4.0)
        self.sync(-0.3)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.8)


# =====================================================================
# 2. Monge: the best map
# =====================================================================
class S2_Monge(OTScene):
    def construct(self):
        head = self.section("1", "Monge: find the best map")
        self.say("s2_discrete")
        self.play(FadeIn(head, shift=0.2 * RIGHT), run_time=0.7)

        n = 6
        xs = np.array([(-5.8, 1.3), (-4.5, 2.0), (-4.1, 0.4), (-5.6, -0.5), (-4.3, -1.3), (-5.9, -2.0)])
        ys = np.array([(-0.7, 1.9), (0.5, 0.9), (-1.4, 0.5), (-0.1, -0.5), (-1.5, -1.4), (0.4, -1.9)])

        def cost(sig):  # Monge's original cost: distance travelled
            return float(np.sum(np.linalg.norm(xs - ys[list(sig)], axis=1)))

        perms = list(permutations(range(n)))
        costs = np.array([cost(p) for p in perms])
        best = perms[int(np.argmin(costs))]
        ranked = np.argsort(costs)
        tries = [perms[ranked[-3]], perms[ranked[360]], perms[ranked[40]]]

        to3 = lambda p: np.array([p[0], p[1], 0.0])
        sdots = VGroup(*[Dot(to3(p), radius=0.11, color=SRC) for p in xs])
        tdots = VGroup(*[Dot(to3(p), radius=0.11, color=TGT) for p in ys])
        slabs = VGroup(*[MathTex(f"x_{i+1}", font_size=28, color=SRC).next_to(d, LEFT, buff=0.1)
                         for i, d in enumerate(sdots)])
        tlabs = VGroup(*[MathTex(f"y_{j+1}", font_size=28, color=TGT).next_to(d, RIGHT, buff=0.1)
                         for j, d in enumerate(tdots)])

        self.caption("Discrete version: n points xᵢ (mass 1/n each) must be sent onto n points yⱼ.")
        self.play(LaggedStart(*[GrowFromCenter(d) for d in sdots], lag_ratio=0.1),
                  LaggedStart(*[GrowFromCenter(d) for d in tdots], lag_ratio=0.1),
                  FadeIn(slabs), FadeIn(tlabs), run_time=1.5)
        self.hold(1.0)

        def arrows(sig, color=MUTED):
            return VGroup(*[
                Arrow(to3(xs[i]), to3(ys[sig[i]]), buff=0.14, stroke_width=3,
                      max_tip_length_to_length_ratio=0.08, color=color)
                for i in range(n)
            ])

        cost_tex = MathTex(r"\text{cost}(\sigma)=\sum_{i=1}^{n}\|x_i-y_{\sigma(i)}\|", font_size=38)
        cost_tex.move_to([4.0, 2.0, 0])
        val = DecimalNumber(cost(tries[0]), num_decimal_places=1, font_size=44, color=BAD)
        eq = MathTex("=", font_size=44).next_to(cost_tex, DOWN, buff=0.45).shift(0.6 * LEFT)
        val.next_to(eq, RIGHT, buff=0.2)

        arr = arrows(tries[0])
        self.play(LaggedStart(*[GrowArrow(a) for a in arr], lag_ratio=0.08),
                  Write(cost_tex), FadeIn(eq), FadeIn(val), run_time=1.6)
        self.caption("Each matching σ has a cost: the total distance travelled. Try a few…", say="s2_try")
        for sig in tries[1:]:
            new = arrows(sig)
            self.play(Transform(arr, new), ChangeDecimalToValue(val, cost(sig)), run_time=0.9)
            self.wait(0.25)
        new = arrows(best, color=PLAN)
        self.play(Transform(arr, new), ChangeDecimalToValue(val, cost(best)), run_time=1.1)
        best_lab = Text("optimal", font=FONT, font_size=24, color=PLAN).next_to(val, RIGHT, buff=0.3)
        self.play(val.animate.set_color(PLAN), FadeIn(best_lab), run_time=0.5)
        self.caption(f"The optimal one has no crossings. But there are n! matchings ({len(perms)} for n = 6, ~10¹⁵⁷ for n = 100).", say="s2_best")
        self.hold(3.0)

        monge = MathTex(r"\min_{T\,:\,T_{\#}\alpha=\beta}\ \int c\big(x,T(x)\big)\,d\alpha(x)", font_size=40)
        box_title = Text("Monge problem", font=FONT, font_size=24, color=PLAN)
        mg = VGroup(box_title, monge).arrange(DOWN, buff=0.25).move_to([4.0, -1.0, 0])
        frame = SurroundingRectangle(mg, color=PLAN, buff=0.22, corner_radius=0.1, stroke_width=2)
        self.caption("In general: find a map T pushing α onto β (T#α = β) with minimal total cost.", say="s2_monge")
        self.play(FadeIn(mg, shift=0.2 * UP), Create(frame), run_time=1.2)
        # actually transport the points along the map
        moved = [sdots[i].animate.move_to(to3(ys[best[i]])) for i in range(n)]
        self.play(*moved, FadeOut(slabs), run_time=1.6)
        self.hold(1.8)
        self.sync()

        # ---- why maps are not enough
        self.play(*[FadeOut(m) for m in [arr, sdots, tdots, tlabs, cost_tex, eq, val, best_lab, mg, frame]],
                  run_time=0.7)
        big = Dot([-3.0, 0.2, 0], radius=0.28, color=SRC)
        t1 = Dot([2.0, 1.4, 0], radius=0.2, color=TGT)
        t2 = Dot([2.0, -1.0, 0], radius=0.2, color=TGT)
        l_big = MathTex("1", color=SRC, font_size=36).next_to(big, LEFT, buff=0.2)
        l1 = MathTex(r"\tfrac12", color=TGT, font_size=36).next_to(t1, RIGHT, buff=0.2)
        l2 = MathTex(r"\tfrac12", color=TGT, font_size=36).next_to(t2, RIGHT, buff=0.2)
        self.caption("But a map cannot split mass: one point of mass 1 can never cover two points of mass ½.", say="s2_split")
        self.play(GrowFromCenter(big), GrowFromCenter(t1), GrowFromCenter(t2),
                  FadeIn(l_big), FadeIn(l1), FadeIn(l2), run_time=0.9)
        a1 = Arrow(big.get_center(), t1.get_center(), buff=0.32, color=MUTED, stroke_width=5)
        self.play(GrowArrow(a1), run_time=0.6)
        cross = Cross(VGroup(t2, l2), stroke_color=BAD, stroke_width=5).scale(0.9)
        nomap = Text("no map exists", font=FONT, font_size=26, color=BAD).next_to(t2, DOWN, buff=0.3)
        self.play(Create(cross), FadeIn(nomap), run_time=0.7)
        self.hold(1.6)
        s1 = Arrow(big.get_center(), t1.get_center(), buff=0.32, color=PLAN, stroke_width=4)
        s2 = Arrow(big.get_center(), t2.get_center(), buff=0.32, color=PLAN, stroke_width=4)
        h1 = MathTex(r"\tfrac12", font_size=30, color=PLAN).next_to(s1.get_center(), UP, buff=0.15)
        h2 = MathTex(r"\tfrac12", font_size=30, color=PLAN).next_to(s2.get_center(), DOWN, buff=0.15)
        self.caption("Kantorovich, 1942: let the mass split. We look for a transport plan, not a map.", say="s2_kanto")
        self.play(FadeOut(cross), FadeOut(nomap), ReplacementTransform(a1, s1),
                  TransformFromCopy(s1, s2), FadeIn(h1), FadeIn(h2), run_time=1.2)
        self.hold(3.4)
        self.sync(-0.3)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.8)


# =====================================================================
# 3. Kantorovich: transport plans and the linear program
# =====================================================================
def nw_corner(a, b):
    """Monotone (north-west corner) plan: optimal in 1D for convex costs and sorted points."""
    a, b = a.copy(), b.copy()
    P = np.zeros((len(a), len(b)))
    i = j = 0
    while i < len(a) and j < len(b):
        m = min(a[i], b[j])
        P[i, j] = m
        a[i] -= m
        b[j] -= m
        if a[i] <= 1e-12:
            i += 1
        else:
            j += 1
    return P


class S3_Kantorovich(OTScene):
    def construct(self):
        head = self.section("2", "Kantorovich: transport plans")
        self.say("s3_masses")
        self.play(FadeIn(head, shift=0.2 * RIGHT), run_time=0.7)

        xpos = np.array([0.08, 0.33, 0.62, 0.92])
        a = np.array([0.30, 0.20, 0.30, 0.20])
        ypos = np.array([0.0, 0.27, 0.5, 0.73, 1.0])
        b = np.array([0.15, 0.25, 0.20, 0.25, 0.15])
        P = nw_corner(a, b)
        n, m = P.shape

        X = lambda u: -6.1 + 5.0 * u
        ytop, ybot = 1.55, -0.85
        sd = VGroup(*[Dot([X(u), ytop, 0], radius=0.42 * np.sqrt(w), color=SRC) for u, w in zip(xpos, a)])
        td = VGroup(*[Dot([X(u), ybot, 0], radius=0.42 * np.sqrt(w), color=TGT) for u, w in zip(ypos, b)])
        sl = VGroup(*[MathTex(f"a_{i+1}", font_size=30, color=SRC).next_to(d, UP, buff=0.12) for i, d in enumerate(sd)])
        tl = VGroup(*[MathTex(f"b_{j+1}", font_size=30, color=TGT).next_to(d, DOWN, buff=0.12) for j, d in enumerate(td)])

        self.caption("Now the points carry different masses aᵢ and bⱼ.")
        self.play(LaggedStart(*[GrowFromCenter(d) for d in [*sd, *td]], lag_ratio=0.08),
                  FadeIn(sl), FadeIn(tl), run_time=1.4)

        segs = VGroup()
        seg_idx = []
        for i in range(n):
            for j in range(m):
                if P[i, j] > 1e-9:
                    segs.add(Line(sd[i].get_center(), td[j].get_center(), color=PLAN,
                                  stroke_width=45 * P[i, j], stroke_opacity=0.85))
                    seg_idx.append((i, j))
        segs.set_z_index(-1)
        self.caption("A transport plan P:  Pᵢⱼ = amount of mass sent from xᵢ to yⱼ.  Mass can split.", say="s3_plan")
        self.play(LaggedStart(*[Create(s) for s in segs], lag_ratio=0.15), run_time=1.8)
        self.hold(1.6)

        # matrix view
        cell = 0.62
        origin = np.array([2.35, 1.9, 0])  # top-left corner of the matrix
        cc = lambda i, j: origin + np.array([(j + 0.5) * cell, -(i + 0.5) * cell, 0])
        grid = VGroup()
        for i in range(n):
            for j in range(m):
                grid.add(Square(cell, stroke_color=MUTED, stroke_width=1, stroke_opacity=0.5).move_to(cc(i, j)))
        pmax = P.max()
        squares = VGroup(*[
            Square(cell * 0.88 * np.sqrt(P[i, j] / pmax), stroke_width=0, fill_color=PLAN, fill_opacity=0.95)
            .move_to(cc(i, j)) for (i, j) in seg_idx
        ])
        abars = VGroup(*[
            Rectangle(width=2.6 * a[i], height=cell * 0.7, stroke_width=0, fill_color=SRC, fill_opacity=0.9)
            .next_to(grid[i * m], LEFT, buff=0.12) for i in range(n)
        ])
        bbars = VGroup(*[
            Rectangle(width=cell * 0.7, height=2.6 * b[j], stroke_width=0, fill_color=TGT, fill_opacity=0.9)
            .next_to(grid[j], UP, buff=0.12) for j in range(m)
        ])
        alab = MathTex("a", color=SRC, font_size=36).next_to(abars, LEFT, buff=0.15)
        blab = MathTex("b", color=TGT, font_size=36).next_to(bbars, UP, buff=0.12)
        plab = MathTex("P", color=PLAN, font_size=40).next_to(grid, RIGHT, buff=0.2)

        self.caption("Store it as a matrix: rows = sources, columns = targets.", say="s3_matrix")
        self.play(Create(grid), FadeIn(abars), FadeIn(bbars), FadeIn(alab), FadeIn(blab), FadeIn(plab),
                  run_time=1.0)
        self.play(*[TransformFromCopy(segs[k], squares[k]) for k in range(len(segs))], run_time=1.4)
        self.hold(0.8)

        lp = MathTex(r"L_C(a,b)=\min_{P\in U(a,b)}\ \langle C,P\rangle=\sum_{i,j}C_{ij}P_{ij}", font_size=38)
        U = MathTex(r"U(a,b)=\big\{P\ge 0:\ ", r"P\mathbf{1}_m=a", r",\ \ ", r"P^{\top}\mathbf{1}_n=b", r"\big\}",
                    font_size=36)
        VGroup(lp, U).arrange(DOWN, buff=0.22).move_to([0, -2.35, 0])
        self.caption("Minimise the total cost ⟨C, P⟩ over all plans with the right marginals.", say="s3_lp")
        self.play(Write(lp), run_time=1.6)
        self.play(FadeIn(U, shift=0.1 * UP), run_time=0.8)
        self.hold(1.0)

        r = 2
        rrow = SurroundingRectangle(VGroup(*[grid[r * m + j] for j in range(m)]), color=SRC, buff=0.04)
        rbar = SurroundingRectangle(abars[r], color=SRC, buff=0.05)
        self.caption("Each row sums to aᵢ: everything that leaves xᵢ is shipped somewhere.", say="s3_rows")
        self.play(Create(rrow), Create(rbar), Indicate(U[1], color=SRC), run_time=1.0)
        self.hold(1.6)
        c = 1
        ccol = SurroundingRectangle(VGroup(*[grid[i * m + c] for i in range(n)]), color=TGT, buff=0.04)
        cbar = SurroundingRectangle(bbars[c], color=TGT, buff=0.05)
        self.caption("Each column sums to bⱼ: every target receives exactly what it needs.", say="s3_cols")
        self.play(ReplacementTransform(rrow, ccol), ReplacementTransform(rbar, cbar),
                  Indicate(U[3], color=TGT), run_time=1.0)
        self.hold(1.6)
        self.play(FadeOut(ccol), FadeOut(cbar), run_time=0.4)
        self.caption("A linear program: convex, always has a solution, solved exactly by network simplex.", say="s3_lp2")
        self.hold(3.0)
        self.caption("With n equal masses 1/n, some optimal plan is a permutation (Birkhoff): Kantorovich extends Monge.", say="s3_birkhoff")
        self.hold(3.2)
        self.sync(-0.3)
        self.play(*[FadeOut(mo) for mo in self.mobjects], run_time=0.8)


# =====================================================================
# 4. Wasserstein distance
# =====================================================================
class S4_Wasserstein(OTScene):
    def construct(self):
        head = self.section("3", "The Wasserstein distance")
        self.say("s4_wp")
        self.play(FadeIn(head, shift=0.2 * RIGHT), run_time=0.7)

        wp = MathTex(r"W_p(\alpha,\beta)=\Big(\min_{\pi\in\Pi(\alpha,\beta)}\int\|x-y\|^p\,d\pi(x,y)\Big)^{1/p}",
                     font_size=42).move_to([0, 2.35, 0])
        self.caption("With cost ‖x − y‖ᵖ, the optimal cost (to the power 1/p) is a true distance between distributions.")
        self.play(Write(wp), run_time=1.8)
        self.hold(2.4)

        # ---- shift experiment
        sig = 0.32
        ax1 = Axes(x_range=[-1, 5, 1], y_range=[0, 1.4, 1], x_length=6.2, y_length=2.4,
                   axis_config={"color": MUTED, "stroke_width": 2, "include_ticks": False},
                   tips=False).move_to([-3.2, -0.3, 0])
        ax1.y_axis.set_opacity(0)
        ax2 = Axes(x_range=[0, 4, 1], y_range=[0, 4, 1], x_length=3.6, y_length=3.0,
                   axis_config={"color": MUTED, "stroke_width": 2, "font_size": 22},
                   tips=False).move_to([3.7, -0.25, 0])
        ax2.add_coordinates()
        tau_lab = MathTex(r"\tau", font_size=32, color=MUTED).next_to(ax2.x_axis, RIGHT, buff=0.15)
        xs = np.linspace(-1, 5, 400)
        tau = ValueTracker(0.0)

        alpha = density_mob(ax1, xs, gauss(xs, 0, sig), SRC)
        beta = always_redraw(lambda: density_mob(ax1, xs, gauss(xs, tau.get_value(), sig), TGT, fill_opacity=0.35))
        def make_arrow():
            tv_ = tau.get_value()
            if tv_ < 0.08:
                return VMobject()
            return Arrow(ax1.c2p(0, 1.32), ax1.c2p(tv_, 1.32), buff=0, color=INK, stroke_width=3,
                         max_tip_length_to_length_ratio=0.25, max_stroke_width_to_length_ratio=8)

        arrow = always_redraw(make_arrow)
        tau_t = always_redraw(lambda: MathTex(r"\tau", font_size=30).move_to(
            ax1.c2p(tau.get_value() / 2, 1.32) + 0.3 * UP).set_opacity(min(1.0, tau.get_value() / 0.3)))
        a_l = MathTex(r"\alpha", color=SRC, font_size=34).next_to(ax1.c2p(0, 1.0), LEFT, buff=0.25)
        b_l = always_redraw(lambda: MathTex(r"\beta", color=TGT, font_size=34)
                            .next_to(ax1.c2p(tau.get_value(), 1.0), RIGHT, buff=0.25))

        tv = lambda t: erf(t / (2 * sig) / np.sqrt(2))  # TV between two shifted gaussians
        w_curve = always_redraw(lambda: ax2.plot(lambda t: t, x_range=[0, max(tau.get_value(), 1e-3)],
                                                 color=PLAN, stroke_width=4))
        tv_curve = always_redraw(lambda: ax2.plot(tv, x_range=[0, max(tau.get_value(), 1e-3)],
                                                  color=BAD, stroke_width=4))
        w_name = MathTex(r"W_2=\tau", color=PLAN, font_size=32).move_to(ax2.c2p(2.6, 3.6))
        tv_name = Text("total variation", font=FONT, font_size=22, color=BAD).move_to(ax2.c2p(3.0, 1.35))

        self.play(Create(ax1), FadeIn(alpha), FadeIn(beta), FadeIn(a_l), FadeIn(b_l), run_time=1.0)
        self.caption("Experiment: slide β away from α by τ and compare distances.", say="s4_exp")
        self.play(Create(ax2), FadeIn(tau_lab), FadeIn(arrow), FadeIn(tau_t), FadeIn(w_curve), FadeIn(tv_curve),
                  run_time=1.0)
        self.play(tau.animate.set_value(1.8), run_time=2.25, rate_func=linear)
        # the second half of the slide runs under the next line of narration
        self.say("s4_sat")
        cap = self.caption("Pointwise distances (TV, L²) saturate once the bumps stop overlapping; "
                           "W₂ keeps growing with τ.", play=False)
        self.play(tau.animate(run_time=2.75, rate_func=linear).set_value(4.0),
                  *[a.set_run_time(0.6) for a in cap])
        self.play(FadeIn(w_name), FadeIn(tv_name), run_time=0.5)
        self.hold(3.8)
        self.sync()

        self.play(*[FadeOut(mo) for mo in [ax1, ax2, alpha, beta, arrow, tau_t, a_l, b_l, w_curve, tv_curve,
                                           w_name, tv_name, tau_lab]], run_time=0.7)

        # ---- displacement interpolation
        m0, s0 = -2.4, 0.45
        mix_w, mix_m, mix_s = [0.5, 0.5], [1.6, 3.6], [0.38, 0.38]

        def fb(x):
            return sum(w * gauss(x, mm, ss) for w, mm, ss in zip(mix_w, mix_m, mix_s))

        grid = np.linspace(-6, 8, 40000)
        Fb = np.cumsum(fb(grid))
        Fb /= Fb[-1]
        u = np.linspace(2e-4, 1 - 2e-4, 3000)
        from scipy.special import ndtri
        Qa = m0 + s0 * ndtri(u)
        Qb = np.interp(u, Fb, grid)
        fa_Qa = gauss(Qa, m0, s0)
        fb_Qb = fb(Qb)
        xs2 = np.linspace(-4.2, 5.2, 500)

        def mccann(t):
            xt = (1 - t) * Qa + t * Qb
            dens = 1.0 / ((1 - t) / fa_Qa + t / fb_Qb)
            return np.interp(xs2, xt, dens, left=0.0, right=0.0)

        def mixture(t):
            return (1 - t) * gauss(xs2, m0, s0) + t * fb(xs2)

        axA = Axes(x_range=[-4.2, 5.2, 1], y_range=[0, 1.0, 1], x_length=10.0, y_length=1.55,
                   axis_config={"color": MUTED, "stroke_width": 2, "include_ticks": False}, tips=False)
        axB = axA.copy()
        axA.move_to([0.9, 0.95, 0])
        axB.move_to([0.9, -1.55, 0])
        axA.y_axis.set_opacity(0)
        axB.y_axis.set_opacity(0)
        tA = Text("mixture\n(1−t)α + tβ", font=FONT, font_size=24, color=MUTED, line_spacing=0.8)
        tB = Text("Wasserstein\ngeodesic", font=FONT, font_size=24, color=PLAN, line_spacing=0.8)
        tA.next_to(axA, LEFT, buff=0.15).shift(0.4 * UP)
        tB.next_to(axB, LEFT, buff=0.15).shift(0.4 * UP)

        tt = ValueTracker(0.0)
        col = lambda t: interpolate_color(ManimColor(SRC), ManimColor(TGT), t)
        topc = always_redraw(lambda: density_mob(axA, xs2, mixture(tt.get_value()), col(tt.get_value())))
        botc = always_redraw(lambda: density_mob(axB, xs2, mccann(tt.get_value()), col(tt.get_value())))
        ghostA = density_mob(axA, xs2, fb(xs2), TGT, fill_opacity=0.0, stroke_width=1.5).set_opacity(0.35)
        ghostB = density_mob(axB, xs2, fb(xs2), TGT, fill_opacity=0.0, stroke_width=1.5).set_opacity(0.35)
        tl = always_redraw(lambda: VGroup(MathTex("t=", font_size=36),
                                          DecimalNumber(tt.get_value(), num_decimal_places=2, font_size=36))
                           .arrange(RIGHT, buff=0.12).move_to([5.6, 2.0, 0]))

        self.caption("How do you average two distributions? Watch t go from 0 to 1.", say="s4_avg")
        self.play(Create(axA), Create(axB), FadeIn(tA), FadeIn(tB), FadeIn(topc), FadeIn(botc),
                  FadeIn(ghostA), FadeIn(ghostB), FadeIn(tl), run_time=1.0)
        self.hold(0.3)
        self.play(tt.animate.set_value(1.0), run_time=4.0, rate_func=smooth)
        self.caption("The mixture fades α out and β in. OT moves the mass: displacement interpolation.", say="s4_disp")
        self.play(tt.animate.set_value(0.0), run_time=2.5, rate_func=smooth)
        self.play(tt.animate.set_value(1.0), run_time=2.5, rate_func=smooth)
        self.hold(2.2)
        self.sync(-0.3)
        self.play(*[FadeOut(mo) for mo in self.mobjects], run_time=0.8)


# =====================================================================
# 5. Sinkhorn
# =====================================================================
MAGMA = ["#000004", "#1D1147", "#51127C", "#822681", "#B73779", "#E75263", "#FC8961", "#FEC287", "#FCFDBF"]


def colormap(v):
    stops = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in MAGMA], dtype=float)
    pos = np.linspace(0, 1, len(stops))
    out = np.stack([np.interp(v, pos, stops[:, k]) for k in range(3)], axis=-1)
    return out.astype(np.uint8)


def sinkhorn_log(a, b, C, eps, iters=3000):
    f = np.zeros_like(a)
    g = np.zeros_like(b)
    la, lb = np.log(a), np.log(b)
    for _ in range(iters):
        f = -eps * logsumexp((g[None, :] - C) / eps + lb[None, :], axis=1)
        g = -eps * logsumexp((f[:, None] - C) / eps + la[:, None], axis=0)
    return np.exp((f[:, None] + g[None, :] - C) / eps + la[:, None] + lb[None, :])


class S5_Sinkhorn(OTScene):
    def construct(self):
        head = self.section("4", "Computing OT: entropy and Sinkhorn")
        self.say("s5_cost")
        self.play(FadeIn(head, shift=0.2 * RIGHT), run_time=0.7)

        N = 90
        x = np.linspace(0, 1, N)
        a = 0.6 * gauss(x, 0.25, 0.08) + 0.4 * gauss(x, 0.7, 0.1) + 1e-3
        b = 0.5 * gauss(x, 0.4, 0.07) + 0.5 * gauss(x, 0.8, 0.06) + 1e-3
        a /= a.sum()
        b /= b.sum()
        C = (x[:, None] - x[None, :]) ** 2
        eps_list = [0.1, 0.03, 0.01, 0.003, 0.0008]
        imgs = []
        for e in eps_list:
            Pe = sinkhorn_log(a, b, C, e, iters=400 if e > 0.005 else 2500)
            v = (Pe / Pe.max()) ** 0.5
            imgs.append(colormap(v))

        # formulas on the left
        f1 = MathTex(r"\min_{P\in U(a,b)}\ \langle C,P\rangle-\varepsilon H(P)", font_size=40)
        f1b = MathTex(r"H(P)=-\sum_{ij}P_{ij}(\log P_{ij}-1)", font_size=30, color=MUTED)
        f2 = MathTex(r"P^{\varepsilon}=\mathrm{diag}(u)\,K\,\mathrm{diag}(v),\qquad K=e^{-C/\varepsilon}", font_size=36)
        it_title = Text("Sinkhorn iterations", font=FONT, font_size=24, color=PLAN)
        f3 = MathTex(r"u\ \leftarrow\ a\oslash Kv", font_size=40)
        f4 = MathTex(r"v\ \leftarrow\ b\oslash K^{\top}u", font_size=40)
        its = VGroup(it_title, f3, f4).arrange(DOWN, buff=0.2)
        box = SurroundingRectangle(its, color=PLAN, buff=0.2, corner_radius=0.1, stroke_width=2)
        left = VGroup(f1, f1b, f2, VGroup(its, box)).arrange(DOWN, buff=0.38).move_to([-3.3, -0.1, 0])

        self.caption("Exact solvers cost about n³ operations: too slow for big data. Cuturi (2013): add entropy.")
        self.play(Write(f1), run_time=1.4)
        self.play(FadeIn(f1b, shift=0.1 * UP), run_time=0.6)
        self.hold(1.8)
        self.caption("The solution has a simple form: a rescaling of the Gibbs kernel K.", say="s5_gibbs")
        self.play(Write(f2), run_time=1.4)
        self.hold(1.6)
        self.caption("Find u, v by alternately fixing the row sums and the column sums.", say="s5_iter")
        self.play(FadeIn(its, shift=0.1 * UP), Create(box), run_time=1.0)
        self.hold(2.0)

        # heatmap on the right
        side = 3.7
        center = np.array([3.55, -0.45, 0])
        img = ImageMobject(imgs[0]).set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        img.height = side
        img.move_to(center)
        frame = Rectangle(width=side, height=side, stroke_color=MUTED, stroke_width=1.5).move_to(center)
        top = center[1] + side / 2
        lft = center[0] - side / 2
        amax = max(a.max(), b.max())
        apts = [[lft - 0.12 - 0.8 * ai / amax, top - side * xi, 0] for xi, ai in zip(x, a)]
        bpts = [[lft + side * xi, top + 0.12 + 0.8 * bi / amax, 0] for xi, bi in zip(x, b)]
        acurve = VMobject(stroke_color=SRC, stroke_width=3).set_points_as_corners(apts)
        bcurve = VMobject(stroke_color=TGT, stroke_width=3).set_points_as_corners(bpts)
        al = MathTex("a", color=SRC, font_size=32).next_to(acurve, LEFT, buff=0.1)
        bl = MathTex("b", color=TGT, font_size=32).next_to(bcurve, UP, buff=0.05)
        eps_val = DecimalNumber(eps_list[0], num_decimal_places=4, font_size=34)
        eps_lab = VGroup(MathTex(r"\varepsilon=", font_size=36), eps_val).arrange(RIGHT, buff=0.12)
        eps_lab.next_to(frame, DOWN, buff=0.25)
        plab = MathTex(r"P^{\varepsilon}", font_size=36, color=PLAN).next_to(frame, RIGHT, buff=0.15)

        self.caption("The plan between two 1D densities a and b, for decreasing ε:", say="s5_eps")
        self.play(FadeIn(img), Create(frame), Create(acurve), Create(bcurve), FadeIn(al), FadeIn(bl),
                  FadeIn(eps_lab), FadeIn(plab), run_time=1.2)
        self.hold(0.2)
        for k in range(1, len(eps_list)):
            new = ImageMobject(imgs[k]).set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
            new.height = side
            new.move_to(center)
            extra = []
            if k == 3:  # explain while the plan is still sharpening
                self.say("s5_blur")
                extra = self.caption("Large ε: a blurry plan. ε → 0: the sharp optimal plan of the LP.", play=False)
            self.play(FadeIn(new), FadeOut(img), ChangeDecimalToValue(eps_val, eps_list[k]), *extra, run_time=0.8)
            img = new
            self.wait(0.2)
        self.hold(2.8)
        self.caption("Only matrix–vector products: GPU-friendly, differentiable, scales to huge problems.", say="s5_gpu")
        self.hold(3.2)
        self.sync(-0.3)
        self.play(*[FadeOut(mo) for mo in self.mobjects], run_time=0.8)


# =====================================================================
# 6. Applications + recap
# =====================================================================
class S6_Applications(OTScene):
    def construct(self):
        head = self.section("5", "Why machine learning cares")
        self.say("s6_gen")
        self.play(FadeIn(head, shift=0.2 * RIGHT), run_time=0.7)

        rng = np.random.default_rng(0)
        n = 320
        src = rng.normal(0, 0.55, (n, 2))
        # two moons
        k = n // 2
        th1 = rng.uniform(0, np.pi, k)
        th2 = rng.uniform(0, np.pi, n - k)
        m1 = np.c_[np.cos(th1), np.sin(th1)]
        m2 = np.c_[1 - np.cos(th2), 0.5 - np.sin(th2)]
        tgt = np.r_[m1, m2] + rng.normal(0, 0.06, (n, 2))
        tgt = (tgt - tgt.mean(0)) * 1.45
        Cm = ((src[:, None, :] - tgt[None, :, :]) ** 2).sum(-1)
        _, perm = linear_sum_assignment(Cm)
        tgt = tgt[perm]

        center = np.array([-3.4, -0.25])
        S = src + center
        T = tgt + center
        to3 = lambda p: np.array([p[0], p[1], 0.0])
        ghost = VGroup(*[Dot(to3(p), radius=0.035, color=TGT, fill_opacity=0.35) for p in T])
        t = ValueTracker(0.0)

        def cloud():
            tv = t.get_value()
            P = (1 - tv) * S + tv * T
            c = interpolate_color(ManimColor(SRC), ManimColor(TGT), tv)
            return VGroup(*[Dot(to3(p), radius=0.04, color=c) for p in P])

        dots = always_redraw(cloud)
        lab_noise = Text("noise", font=FONT, font_size=24, color=SRC).move_to(to3(center + [0, 2.15]))
        lab_data = Text("data", font=FONT, font_size=24, color=TGT).move_to(to3(center + [0, 2.15]))

        self.caption("Generative modelling: transport simple noise onto the data distribution.")
        self.play(FadeIn(dots), FadeIn(ghost), FadeIn(lab_noise), run_time=1.0)
        self.wait(0.2)
        self.play(t.animate.set_value(1.0), FadeTransform(lab_noise, lab_data), run_time=3.0, rate_func=smooth)
        self.caption("WGANs minimise W₁; OT flow matching learns to move samples along straight transport paths.", say="s6_wgan")
        self.hold(2.4)

        apps = [
            ("Generative models", "WGAN, OT flow matching"),
            ("Domain adaptation", "align train and test features"),
            ("Colour & style transfer", "match colour histograms"),
            ("Shapes & images", "registration, barycentres"),
            ("Single-cell biology", "trajectories of cell populations"),
        ]
        rows = VGroup()
        for name, desc in apps:
            dot = Dot(radius=0.07, color=PLAN)
            nm = Text(name, font=FONT, font_size=26, color=INK, weight=BOLD)
            ds = Text(desc, font=FONT, font_size=21, color=MUTED)
            txt = VGroup(nm, ds).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
            rows.add(VGroup(dot, txt).arrange(RIGHT, buff=0.25, aligned_edge=UP))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([3.4, -0.1, 0])
        for r in rows:
            r[0].shift(0.08 * DOWN)
        self.caption("OT compares and matches distributions, so it shows up everywhere:", say="s6_apps")
        self.play(LaggedStart(*[FadeIn(r, shift=0.2 * LEFT) for r in rows], lag_ratio=0.35), run_time=3.0)
        self.hold(3.2)
        self.sync(-0.3)
        self.play(*[FadeOut(mo) for mo in self.mobjects], run_time=0.8)
        self.cap = None

        # ---- recap
        title = Text("Recap", font=FONT, font_size=40, weight=BOLD, color=PLAN).to_edge(UP, buff=0.6)
        items = [
            (r"\textbf{Monge}", r"the best map $T$ with $T_{\#}\alpha=\beta$"),
            (r"\textbf{Kantorovich}", r"plans $P\in U(a,b)$: a linear program"),
            (r"\textbf{Wasserstein}", r"a geometry on probability distributions"),
            (r"\textbf{Sinkhorn}", r"entropic OT: fast and differentiable"),
        ]
        cols = [SRC, TGT, PLAN, "#B39DDB"]
        lines = VGroup()
        for (nm, ds), c in zip(items, cols):
            a = Tex(nm, font_size=40, color=c)
            b = Tex(ds, font_size=38)
            lines.add(VGroup(a, b))
        for k, ln in enumerate(lines):
            ln[0].move_to([0, 1.3 - 1.0 * k, 0]).align_to([-2.6, 0, 0], RIGHT)
            ln[1].next_to(ln[0], RIGHT, buff=0.5)
        lines.move_to([0, -0.2, 0])
        self.say("s6_recap")
        self.play(FadeIn(title, shift=0.2 * DOWN), run_time=0.6)
        # reveal each line as it is spoken ("To recap." takes about a second)
        step = (VOICE["s6_recap"]["duration"] - 1.0) / 4 if "s6_recap" in VOICE else 0.8
        self.wait(0.4 if VOICE else 0.0)
        for ln in lines:
            self.play(FadeIn(ln, shift=0.2 * RIGHT), run_time=0.5)
            self.wait(max(step - 0.5, 0.1))
        self.hold(4.2)
        self.sync(0.2)
        self.play(FadeOut(lines), FadeOut(title), run_time=0.7)

        end = Text("Optimal Transport", font=FONT, font_size=64, weight=BOLD, color=INK)
        tag = Text("move mass, cheaply — and get a geometry for free", font=FONT, font_size=28, color=MUTED)
        VGroup(end, tag).arrange(DOWN, buff=0.35)
        self.say("s6_end")
        self.play(FadeIn(end, scale=0.9), run_time=1.0)
        self.play(FadeIn(tag, shift=0.15 * UP), run_time=0.7)
        self.hold(3.5)
        self.sync(1.2)
        self.play(FadeOut(end), FadeOut(tag), run_time=1.0)
