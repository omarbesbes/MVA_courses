"""Part 5 of "Box or Simplex?": contribution 3, the three signatures against null models (S18-S20)."""

from common import *

T1 = load_json("t1_chords.json")
T1N = load_npz("t1_chords.npz")
R2 = load_json("r2_interpolation_nulls.json")["datasets"]
R3 = load_json("r3_aa_sandwich.json")["results"]
PER_COORD = load_json("r3_within_variance.json")["within_image_variance_per_coordinate"]
T2 = load_npz("t2_sandwich.npz")
T3 = load_npz("t3_sum_union.npz")
R5 = load_npz("r5_coactivation.npz")


def chapter(scene, number, title, sub, key):
    card_ = scene.chapter_card(f"Contribution {number}", title, sub, key=key)
    scene.sync(-0.2)
    scene.play(FadeOut(card_), run_time=0.6)


def tri_points(n, seed=0, A=(0, 0), B=(1, 0), C=(0.5, 0.866)):
    rng = np.random.default_rng(seed)
    w = rng.dirichlet(np.ones(3), n)
    return w @ np.array([A, B, C], float)


def curve(ax, xs, ys, color, sw=4, dashed=False):
    pts = [ax.c2p(x, y) for x, y in zip(xs, ys)]
    c = VMobject(color=color, stroke_width=sw).set_points_as_corners(pts)
    return DashedVMobject(c, num_dashes=60) if dashed else c


def ordered(C, order):
    o = np.asarray(order, int)
    return np.asarray(C)[np.ix_(o, o)]


# ================================================================== S18
class S18_Chords(RScene):
    def construct(self):
        chapter(self, 3, "The three signatures, against null models", "chords · sandwich · blocks", "ch_intro")
        head = self.section("C3", "1 · Chords")

        # the test on a small 2-D cloud
        pts = tri_points(220, seed=3)
        sc, c0 = 6.0, np.array([-6.0, -2.9])
        P = c0 + sc * pts
        dots = VGroup(*[Dot(p3(p), radius=0.035, color=MUTED) for p in P])
        i = int(np.argmin(np.linalg.norm(pts - np.array([0.18, 0.08]), axis=1)))
        j = int(np.argmin(np.linalg.norm(pts - np.array([0.62, 0.62]), axis=1)))
        a, b = P[i], P[j]
        rest = np.delete(P, [i, j], axis=0)
        t = ValueTracker(0.0)

        def cur():
            return a + t.get_value() * (b - a)

        def nn():
            q = cur()
            k = np.argmin(np.linalg.norm(rest - q, axis=1))
            return rest[k]

        chord = Line(p3(a), p3(b), color=INK, stroke_width=3)
        ends = VGroup(Dot(p3(a), color=ACC, radius=0.08), Dot(p3(b), color=ACC, radius=0.08))
        walker = always_redraw(lambda: Dot(p3(cur()), color=LIN, radius=0.09))
        link = always_redraw(lambda: Line(p3(cur()), p3(nn()), color=LIN, stroke_width=3))
        L = np.linalg.norm(b - a)
        val = always_redraw(lambda: M(r"\frac{\text{distance to nearest token}}{\text{chord length}} = %.2f"
                                      % (np.linalg.norm(cur() - nn()) / L), size=34).move_to(np.array([3.4, 1.6, 0])))
        self.say("ch_test")
        self.play(FadeIn(head), FadeIn(dots), run_time=0.8)
        self.play(FadeIn(ends, scale=1.5), Create(chord), run_time=0.8)
        self.add(walker, link, val)
        self.play(t.animate.set_value(1.0), run_time=max(self.remaining() - 1.0, 3.0), rate_func=linear)
        self.sync()

        rho = M(r"\rho \;=\; \text{this ratio at the midpoint}", size=36, color=ACC).move_to(np.array([3.4, 0.2, 0]))
        r0 = T("ρ = 0: the midpoint lands on a data point", size=24).next_to(rho, DOWN, buff=0.45)
        r5 = T("ρ = 1/2: nothing closer than the two ends", size=24).next_to(r0, DOWN, buff=0.25)
        self.say("ch_rho")
        self.play(t.animate.set_value(0.5), run_time=1.0)
        self.play(FadeIn(rho), run_time=0.7)
        self.hold(1.5)
        self.play(FadeIn(r0), run_time=0.5)
        self.hold(1.2)
        self.play(FadeIn(r5), run_time=0.5)
        self.sync()

        # 20,000 points in 2-D: rho ~ 0.01
        self.remove(walker, link, val)
        self.play(FadeOut(Group(dots, chord, ends, r0, r5)), rho.animate.scale(0.8).to_corner(UR, buff=0.5).shift(0.5 * DOWN),
                  run_time=0.6)
        big = tri_points(20000, seed=4)
        img = scatter_image(big - 0.5 * np.array([1, 0.866]), np.array([-3.4, -0.6]), 6.0, color=MINK,
                            half_extent=0.55, dot=1, alpha=0.6)
        a2, b2 = c0 * 0 + np.array([-3.4, -0.6]) + 6.0 * (big[5] - 0.5 * np.array([1, 0.866])), \
            np.array([-3.4, -0.6]) + 6.0 * (big[9] - 0.5 * np.array([1, 0.866]))
        ch2 = Line(p3(a2), p3(b2), color=WHITE, stroke_width=3)
        mid2 = Dot(p3((a2 + b2) / 2), color=ACC, radius=0.07)
        low = VGroup(T("2 dimensions, 20,000 points in a triangle", size=24),
                     M(r"\rho \approx 0.01", size=44, color=ACC)).arrange(DOWN, buff=0.3).move_to(np.array([3.4, -0.6, 0]))
        self.say("ch_low")
        self.play(FadeIn(img), FadeIn(low[0]), run_time=1.0)
        self.play(Create(ch2), FadeIn(mid2), run_time=0.8)
        self.play(FadeIn(low[1]), run_time=0.6)
        self.sync()

        # rho vs dimension
        self.play(FadeOut(Group(img, ch2, mid2, low, rho)), run_time=0.6)
        dims = T1["config"]["dims"]
        ax = Axes(x_range=[np.log10(2), 2.0, 1], y_range=[0, 0.55, 0.1], x_length=6.8, y_length=4.4, tips=False,
                  axis_config={"color": MUTED, "include_ticks": False},
                  y_axis_config={"include_numbers": True, "font_size": 22, "include_ticks": True,
                                 "numbers_to_include": [0, 0.1, 0.2, 0.3, 0.4, 0.5]})
        ax.move_to(np.array([-2.1, -0.5, 0]))
        xt = VGroup(*[T(str(d), size=20, color=MUTED).next_to(ax.c2p(np.log10(d), 0), DOWN, buff=0.15) for d in dims])
        xl = T("dimension", size=22, color=MUTED).next_to(ax.x_axis, DOWN, buff=0.55)
        yl = M(r"\rho", size=36, color=ACC).next_to(ax.y_axis, UP, buff=0.15)
        cols = {"simplex": MINK, "cube": TILE_B, "gauss": C_GAUSS, "sphere": LIN}
        names = {"simplex": "simplex", "cube": "cube", "gauss": "Gaussian", "sphere": "sphere (not convex)"}
        lines, leg = VGroup(), VGroup()
        for s in ("simplex", "cube", "gauss", "sphere"):
            ys = [T1["by_support_dim"][f"{s}_d{d}"]["lin_mid"] for d in dims]
            lines.add(curve(ax, [np.log10(d) for d in dims], ys, cols[s], dashed=(s == "sphere")))
            leg.add(VGroup(Line(ORIGIN, 0.4 * RIGHT, color=cols[s], stroke_width=4), T(names[s], size=22, color=cols[s]))
                    .arrange(RIGHT, buff=0.15))
        leg.arrange(DOWN, buff=0.18, aligned_edge=LEFT).to_edge(RIGHT, buff=0.5).shift(0.6 * UP)
        half = DashedLine(ax.c2p(np.log10(2), 0.5), ax.c2p(2, 0.5), color=DIM, stroke_width=2)
        conv = T("convex shapes:\nevery chord stays inside", size=22, color=MUTED).next_to(leg, DOWN, buff=0.5)
        conv.align_to(leg, LEFT)
        self.say("ch_high")
        self.play(Create(ax), FadeIn(xt), FadeIn(xl), FadeIn(yl), Create(half), run_time=1.0)
        self.play(FadeIn(conv), run_time=0.5)
        self.play(*[Create(l) for l in lines[:3]], FadeIn(leg[:3]), run_time=2.5)
        self.hold(4.0)
        self.play(Create(lines[3]), FadeIn(leg[3]), run_time=1.2)
        self.sync()

        why = bullets(["high dimension: a finite\nsample is extremely sparse",
                       "random points: all about\nequally far apart",
                       "d = 20:   1,000 points → ρ 0.44\n100,000 points → ρ 0.34"], size=22)
        why.next_to(leg, DOWN, buff=0.5).to_edge(RIGHT, buff=0.3)
        self.say("ch_why")
        self.play(FadeOut(conv), run_time=0.3)
        for k, bt in enumerate(why):
            self.play(FadeIn(bt, shift=0.1 * UP), run_time=0.5)
            self.hold([2.5, 3.0, 1.0][k])
        self.sync()

        # the triangle-shaped profile and the graph path
        self.play(FadeOut(Group(ax, xt, xl, yl, lines, leg, half, why)), run_time=0.6)
        tt = T1N["t"]
        ax2 = Axes(x_range=[0, 1, 0.5], y_range=[0, 0.55, 0.1], x_length=6.0, y_length=3.8, tips=False,
                   axis_config={"color": MUTED, "font_size": 22},
                   x_axis_config={"numbers_to_include": [0, 0.5, 1]},
                   y_axis_config={"numbers_to_include": [0, 0.25, 0.5]}).move_to(np.array([-3.0, -0.6, 0]))
        x2l = T("position along the path", size=20, color=MUTED).next_to(ax2.x_axis, DOWN, buff=0.45)
        lc = curve(ax2, tt, T1N["lin_curve"][2, 5], C_GAUSS)
        gc = curve(ax2, tt, T1N["graph_curve"][2, 5], GOOD)
        ll = VGroup(T("straight path", size=22, color=C_GAUSS), T("graph path (hops between data points)", size=22,
                                                                   color=GOOD)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        ll.next_to(ax2, UP, buff=0.25).align_to(ax2, LEFT)
        tag2 = T("Gaussian, 50 dimensions", size=20, color=MUTED).move_to(ax2.c2p(0.86, 0.55))
        ls = para(["triangle-shaped profile:", "finite sample, high dimension", "not: a curved shape,",
                   "not: a shape made of pieces"], size=24).to_edge(RIGHT, buff=0.5).shift(0.6 * DOWN)
        ls[1].set_color(ACC)
        ls[2].set_color(BAD)
        ls[3].set_color(BAD)
        self.say("ch_lesson")
        self.play(Create(ax2), FadeIn(x2l), FadeIn(tag2), run_time=0.8)
        self.play(Create(lc), FadeIn(ll[0]), run_time=1.0)
        self.play(FadeIn(ls[:2]), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(ls[2:]), run_time=0.6)
        self.hold(1.5)
        self.play(Create(gc), FadeIn(ll[1]), run_time=1.0)
        self.sync()

        # DINOv2 vs its Gaussian
        self.play(FadeOut(Group(lc, gc, ll, ls, tag2)), run_time=0.5)
        ca, cc = R2["a"]["curves"], R2["c"]["curves"]
        tr = np.linspace(0, 1, len(ca["lin_norm_mean"]))
        dl = curve(ax2, tr, ca["lin_norm_mean"], C_DINO, sw=5)
        dg = curve(ax2, tr, ca["graph_norm_mean"], C_DINO, sw=5)
        gl = curve(ax2, tr, cc["lin_norm_mean"], C_GAUSS, sw=4, dashed=True)
        gg = curve(ax2, tr, cc["graph_norm_mean"], C_GAUSS, sw=4, dashed=True)
        nd = VGroup(T("DINOv2, 50,000 tokens", size=24, color=C_DINO),
                    M(r"\text{straight } 0.50,\quad \text{graph } 0.16", size=32, color=C_DINO))
        nd.arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        ng = VGroup(T("Gaussian, same mean and covariance", size=24, color=C_GAUSS),
                    M(r"\text{straight } 0.50,\quad \text{graph } 0.19", size=32, color=C_GAUSS))
        ng.arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        VGroup(nd, ng).arrange(DOWN, buff=0.6, aligned_edge=LEFT).to_edge(RIGHT, buff=0.4).shift(0.4 * UP)
        self.say("ch_dino")
        self.play(Create(dl), Create(dg), FadeIn(nd), run_time=1.6)
        self.sync()
        self.say("ch_gauss")
        self.play(Create(gl), Create(gg), FadeIn(ng), run_time=1.6)
        self.sync()

        # local density: nn / chord
        self.play(FadeOut(Group(ax2, x2l, dl, dg, gl, gg, nd, ng)), run_time=0.6)
        nn_a = R2["a"]["summary"]["mean_nn_dist"] / R2["a"]["summary"]["mean_chord"]
        nn_c = R2["c"]["summary"]["mean_nn_dist"] / R2["c"]["summary"]["mean_chord"]
        hb = hbars([("DINOv2 tokens", nn_a, C_DINO), ("Gaussian", nn_c, C_GAUSS)], max_value=1.0, width=6.0,
                   fmt="{:.2f}")
        hb.move_to(np.array([0, 0.6, 0]))
        ht = T("nearest neighbour of a token, as a fraction of a typical chord", size=24, color=MUTED)
        ht.next_to(hb, UP, buff=0.5)
        cl = para(["tokens: far more clustered than their covariance implies",
                   "real structure, but clustering is not a Minkowski sum"], size=24).next_to(hb, DOWN, buff=0.6)
        cl[1].set_color(ACC)
        self.say("ch_cluster")
        self.play(FadeIn(ht), run_time=0.5)
        self.play(*grow_bars(hb), run_time=1.2)
        self.hold(3.5)
        self.play(FadeIn(cl[0]), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(cl[1]), run_time=0.6)
        self.sync()

        # the ellipsoid cannot explain the peak
        self.play(FadeOut(Group(hb, ht, cl)), run_time=0.5)
        hb2 = hbars([("chord peak: nearest token", 0.5, ACC), ("ellipsoid depth", 0.056, BAD)], max_value=0.55,
                    width=6.0, fmt="{:.2f} chord")
        hb2.move_to(np.array([0, 0.3, 0]))
        e2 = T("a tenth to an eighth of the peak: the peak is a sampling effect", size=26, color=ACC)
        e2.next_to(hb2, DOWN, buff=0.7)
        self.say("ch_ellipsoid")
        self.play(*grow_bars(hb2), run_time=1.2)
        self.hold(2.5)
        self.play(FadeIn(e2), run_time=0.6)
        self.end()


# ================================================================== S19
class S19_Sandwich(RScene):
    def construct(self):
        head = self.section("C3", "2 · Archetypal analysis in its sandwich")
        post = R3["post"]
        Ks = post["K"]
        xs = [np.log10(k) for k in Ks]
        aa = [v * PER_COORD for v in post["aa_mean"]]
        pca = [v * PER_COORD for v in post["pca_Km1_mean"]]
        km = [v * PER_COORD for v in post["kmeans_mean"]]
        ax = Axes(x_range=[np.log10(2), np.log10(50), 1], y_range=[0, 0.45, 0.1], x_length=7.0, y_length=4.4,
                  tips=False, axis_config={"color": MUTED, "include_ticks": False},
                  y_axis_config={"include_numbers": True, "font_size": 22, "include_ticks": True,
                                 "numbers_to_include": [0, 0.1, 0.2, 0.3, 0.4]})
        ax.move_to(np.array([-2.0, -0.6, 0]))
        xt = VGroup(*[T(str(k), size=20, color=MUTED).next_to(ax.c2p(np.log10(k), 0), DOWN, buff=0.15) for k in Ks])
        xl = T("K: number of archetypes (per image)", size=22, color=MUTED).next_to(ax.x_axis, DOWN, buff=0.55)
        yl = T("error per coordinate", size=22, color=MUTED).next_to(ax.y_axis, UP, buff=0.2).shift(0.8 * RIGHT)
        aac = curve(ax, xs, aa, MINK, sw=5)
        sae = DashedLine(ax.c2p(np.log10(2), 0.227), ax.c2p(np.log10(50), 0.227), color=LIN, stroke_width=3)
        sael = T("autoencoder: 0.227", size=22, color=LIN).next_to(ax.c2p(np.log10(50), 0.227), UL, buff=0.08)
        aal = T("archetypal analysis", size=22, color=MINK).next_to(ax.c2p(np.log10(3), aa[1]), UR, buff=0.1)
        self.say("sw_intro")
        self.play(FadeIn(head), Create(ax), FadeIn(xt), FadeIn(xl), FadeIn(yl), run_time=1.0)
        self.play(Create(sae), FadeIn(sael), run_time=0.8)
        self.play(Create(aac), FadeIn(aal), run_time=1.5)
        self.sync()

        # the lemma
        lemma = M(r"\mathrm{PCA}(K-1) \;\le\; \mathrm{AA}(K) \;\le\; k\text{-means}(K)", size=46)
        lemma[0][0:8].set_color(C_GAUSS)
        lemma[0][9:14].set_color(MINK)
        lemma[0][15:].set_color(TILE_C)
        box = card(lemma, color=ACC, buff=0.35)
        lg = VGroup(box, lemma).move_to(np.array([0, 2.1, 0]))
        sub = T("for any data and any K", size=22, color=MUTED).next_to(lg, DOWN, buff=0.15)
        self.say("sw_lemma")
        self.play(FadeOut(Group(ax, xt, xl, yl, aac, sae, sael, aal)), run_time=0.5)
        self.play(FadeIn(lg), FadeIn(sub), run_time=1.0)
        self.sync()

        # left side
        O = np.array([-4.2, -1.6, 0])
        plane = Polygon(O + np.array([-2.2, -0.8, 0]), O + np.array([2.4, -1.2, 0]), O + np.array([3.2, 1.0, 0]),
                        O + np.array([-1.4, 1.4, 0]), color=C_GAUSS, fill_opacity=0.12, stroke_width=2)
        tri = Polygon(O + np.array([-1.0, -0.4, 0]), O + np.array([1.6, -0.6, 0]), O + np.array([0.6, 0.9, 0]),
                      color=MINK, fill_opacity=0.3, stroke_width=3)
        lt = para(["weighted averages of K points:", "inside a flat space of dimension K − 1",
                   "PCA finds the best such flat space", "→ its error is at most AA's"], size=24)
        lt.to_edge(RIGHT, buff=0.5).shift(1.3 * DOWN)
        lt[3].set_color(C_GAUSS)
        pl = T("K − 1 = 2", size=22, color=C_GAUSS).next_to(plane, DOWN, buff=0.15)
        self.say("sw_left")
        self.play(FadeIn(plane), FadeIn(pl), run_time=0.7)
        self.play(FadeIn(tri), FadeIn(lt[:2]), run_time=0.8)
        self.hold(2.0)
        self.play(FadeIn(lt[2:]), run_time=0.7)
        self.sync()

        # right side
        self.play(FadeOut(Group(plane, tri, lt, pl)), run_time=0.5)
        rng = np.random.default_rng(2)
        cl = VGroup()
        cents = [np.array([-5.4, -2.2]), np.array([-3.0, -0.8]), np.array([-4.6, -0.2])]
        for c, col in zip(cents, (MINK, TILE_B, TILE_C)):
            pts = c + rng.normal(0, 0.35, (12, 2))
            cl.add(VGroup(*[Dot(p3(p), radius=0.05, color=col) for p in pts]))
        stars = VGroup(*[Star(5, outer_radius=0.17, color=ACC, fill_opacity=1).move_to(p3(c)) for c in cents])
        rt = para(["a k-means centre: an average of data points", "→ a valid archetype",
                   "a point → its centre: code (0, 0, 1)", "in the simplex → an option for AA"], size=24)
        rt.to_edge(RIGHT, buff=0.5).shift(1.3 * DOWN)
        rt[3].set_color(TILE_C)
        self.say("sw_right")
        self.play(FadeIn(cl), run_time=0.6)
        self.play(FadeIn(stars, scale=1.4), FadeIn(rt[:2]), run_time=0.8)
        self.hold(3.0)
        self.play(FadeIn(rt[2]), run_time=0.5)
        self.hold(2.0)
        self.play(FadeIn(rt[3]), run_time=0.5)
        self.sync()

        # reproduction table
        self.play(FadeOut(Group(cl, stars, rt)), run_time=0.5)
        rows = [("K", "3", "5", "10"), ("ours", "0.32", "0.25", "0.18"), ("paper", "0.32", "0.26", "0.19")]
        tab = VGroup(*[VGroup(*[T(c, size=28, color=(ACC if r == 0 or k == 0 else INK)) for k, c in enumerate(row)])
                       for r, row in enumerate(rows)])
        for row in tab:
            for k, c in enumerate(row):
                c.move_to(np.array([-2.4 + 1.7 * k, 0, 0]))
        tab.arrange(DOWN, buff=0.35).move_to(np.array([0, -0.8, 0]))
        tt = T("archetypal analysis on the tokens of one image: error per coordinate", size=24, color=MUTED)
        tt.next_to(tab, UP, buff=0.4)
        self.say("sw_repro")
        self.play(FadeIn(tt), FadeIn(tab[0]), run_time=0.6)
        self.play(FadeIn(tab[1]), run_time=0.6)
        self.hold(2.5)
        self.play(FadeIn(tab[2]), run_time=0.6)
        self.sync()

        # the full sandwich on the axes
        self.play(FadeOut(Group(tab, tt)), lg.animate.scale(0.7).to_edge(UP, buff=0.9), FadeOut(sub), run_time=0.6)
        ax.move_to(np.array([-1.6, -1.0, 0]))
        xt = VGroup(*[T(str(k), size=20, color=MUTED).next_to(ax.c2p(np.log10(k), 0), DOWN, buff=0.15) for k in Ks])
        xl.next_to(ax.x_axis, DOWN, buff=0.55)
        yl.next_to(ax.y_axis, UP, buff=0.2).shift(0.8 * RIGHT)
        aac = curve(ax, xs, aa, MINK, sw=5)
        pcc = curve(ax, xs, pca, C_GAUSS, sw=4)
        kmc = curve(ax, xs, km, TILE_C, sw=4)
        sae = DashedLine(ax.c2p(np.log10(2), 0.227), ax.c2p(np.log10(50), 0.227), color=LIN, stroke_width=3)
        sael = T("autoencoder: 0.227", size=22, color=LIN).next_to(ax.c2p(np.log10(50), 0.227), UL, buff=0.08)
        k10 = np.log10(10)
        marks = VGroup(Dot(ax.c2p(k10, km[3]), color=TILE_C, radius=0.08), Dot(ax.c2p(k10, aa[3]), color=MINK, radius=0.08),
                       Dot(ax.c2p(k10, pca[3]), color=C_GAUSS, radius=0.08))
        legend = VGroup(T("k-means, 10 centres: 0.21", size=22, color=TILE_C),
                        T("archetypal analysis: 0.18", size=22, color=MINK),
                        T("PCA, 9 components: 0.15", size=22, color=C_GAUSS)).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        legend.to_edge(RIGHT, buff=0.4).shift(0.8 * DOWN)
        self.say("sw_others")
        self.play(Create(ax), FadeIn(xt), FadeIn(xl), FadeIn(yl), Create(sae), FadeIn(sael), run_time=0.8)
        self.play(Create(aac), FadeIn(marks[1]), FadeIn(legend[1]), run_time=0.9)
        self.play(Create(kmc), FadeIn(marks[0]), FadeIn(legend[0]), run_time=0.9)
        self.hold(1.5)
        self.play(Create(pcc), FadeIn(marks[2]), FadeIn(legend[2]), run_time=0.9)
        self.sync()

        mn = para(["beating the autoencoder is not specific to weighted averages:",
                   "simple models refitted on each image do it too",
                   "the autoencoder: one dictionary for all images, ~8 atoms per token"], size=22)
        mn.move_to(np.array([0, -0.6, 0]))
        mn[2].set_color(LIN)
        self.say("sw_meaning")
        self.play(FadeOut(Group(ax, xt, xl, yl, aac, pcc, kmc, sae, sael, marks, legend)), run_time=0.6)
        self.play(FadeIn(mn[:2]), run_time=0.7)
        self.hold(3.0)
        self.play(FadeIn(mn[2]), run_time=0.6)
        self.sync()

        # gap ratio
        self.play(FadeOut(Group(mn, lg)), run_time=0.6)
        gf = M(r"g \;=\; \frac{\mathrm{AA} - \mathrm{PCA}}{k\text{-means} - \mathrm{PCA}}", size=48).move_to(2.0 * UP)
        nl = NumberLine(x_range=[0, 1, 0.25], length=9.0, include_numbers=True, font_size=24, color=MUTED,
                        numbers_to_include=[0, 0.5, 1]).move_to(np.array([0, -0.2, 0]))
        e0 = T("as good as PCA", size=20, color=C_GAUSS).next_to(nl.n2p(0), DOWN, buff=0.5)
        e1 = T("as bad as k-means", size=20, color=TILE_C).next_to(nl.n2p(1), DOWN, buff=0.5)
        rt_ = T("a ratio: cancels how hard each image is to describe", size=22, color=MUTED).next_to(gf, DOWN, buff=0.3)
        self.say("sw_gap")
        self.play(Write(gf), run_time=1.2)
        self.play(Create(nl), FadeIn(e0), FadeIn(e1), run_time=0.9)
        self.hold(2.5)
        self.play(FadeIn(rt_), run_time=0.5)
        self.sync()

        def marker(v, color, label, up=True):
            d = Dot(nl.n2p(v), color=color, radius=0.11)
            t = T(label, size=20, color=color)
            t.next_to(d, UP if up else DOWN, buff=0.2 if up else 0.6)
            return VGroup(d, t)

        g10 = T2["g"][:, 3].mean(axis=1)  # sets: polytope, gauss, sum ; K=10
        cal = VGroup(marker(g10[0], C_PLANT, f"polytope, 10 vertices: {g10[0]:.2f}"),
                     marker(g10[1], C_GAUSS, f"Gaussian, same moments: {g10[1]:.2f}"))
        cal[0][1].align_to(cal[0][0], RIGHT).shift(0.25 * RIGHT)   # labels apart: 0.19 and 0.49 are close
        cal[1][1].align_to(cal[1][0], LEFT).shift(0.25 * LEFT)
        ct = T("calibration: 256 points in 50 dimensions", size=22, color=MUTED).next_to(nl, UP, buff=1.0)
        self.say("sw_calib")
        self.play(FadeOut(Group(rt_, gf)), run_time=0.5)
        self.play(FadeIn(ct), run_time=0.5)
        self.play(FadeIn(cal[0], scale=1.3), run_time=0.6)
        self.hold(3.0)
        self.play(FadeIn(cal[1], scale=1.3), run_time=0.6)
        self.sync()

        nl2 = nl.copy().move_to(np.array([0, -2.6, 0]))
        d2t = T("DINOv2 images, K = 10", size=22, color=MUTED).next_to(nl2, UP, buff=0.9)
        g_pl, g_ga, g_tok = R3["n2"]["gap_ratio_mean"][3], R3["n1"]["gap_ratio_mean"][3], R3["post"]["gap_ratio_mean"][3]
        dm = VGroup(marker(g_pl, C_PLANT, f"planted mixtures: {g_pl:.2f}", up=False),
                    marker(g_ga, C_GAUSS, f"{g_ga:.2f}", up=False),
                    marker(g_tok, C_DINO, f"real tokens: {g_tok:.2f}"))
        for m in dm:
            m.shift(nl2.get_center() - nl.get_center())
        dm[1][1].shift(0.35 * RIGHT)
        gl = T("Gaussian", size=20, color=C_GAUSS).next_to(dm[1][1], RIGHT, buff=0.1)
        self.say("sw_dino")
        self.play(FadeOut(Group(e0, e1)), VGroup(nl, cal, ct).animate.shift(1.6 * UP), run_time=0.7)
        self.play(Create(nl2), FadeIn(d2t), run_time=0.6)
        self.play(FadeIn(dm[0], scale=1.3), run_time=0.5)
        self.hold(2.0)
        self.play(FadeIn(dm[1], scale=1.3), FadeIn(gl), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(dm[2], scale=1.3), run_time=0.6)
        self.sync()

        self.play(FadeOut(Group(nl, cal, ct, nl2, d2t, dm, gl)), run_time=0.6)
        exc = VGroup(T("excluded", size=28, color=BAD, weight=BOLD),
                     T("an image's tokens form a polytope\nwith about ten vertices", size=24)).arrange(DOWN, buff=0.25)
        nex = VGroup(T("not excluded", size=28, color=GOOD, weight=BOLD),
                     T("a polytope with many more vertices,\ne.g. a sum of many tiles", size=24)).arrange(DOWN, buff=0.25)
        VGroup(exc, nex).arrange(RIGHT, buff=1.5, aligned_edge=UP).move_to(0.2 * UP)
        self.say("sw_limit")
        self.play(FadeIn(exc), run_time=0.7)
        self.hold(3.0)
        self.play(FadeIn(nex), run_time=0.7)
        self.end()


# ================================================================== S20
class S20_Blocks(RScene):
    def construct(self):
        head = self.section("C3", "3 · Blocks in the co-activation matrix")
        C_u = ordered(T3["U_K12_Cn"], T3["U_K12_order"])
        hm = heat_image(C_u, height=3.6, cmap="blues", gamma=0.6).move_to(np.array([-3.2, -0.5, 0]))
        dl = para(["entry (i, j): how much the", "same tokens use both", "archetype i and archetype j"], size=24)
        fm = M(r"C_{ij} \;=\; \sum_{\text{tokens } t} w_{t,i}\; w_{t,j}", size=40)
        fw = VGroup(M(r"w_{t,i}", size=30), T(": the weight of token t on archetype i", size=22)).arrange(RIGHT, buff=0.1)
        fl = VGroup(T("large: many tokens use both", size=22, color=ACC),
                    T("zero: no token uses both", size=22, color=MUTED)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        col = VGroup(dl, fm, fw, fl).arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(np.array([3.4, -0.3, 0]))
        self.say("bl_intro")
        self.play(FadeIn(head), run_time=0.5)
        self.play(FadeIn(hm), FadeIn(dl), run_time=1.0)
        self.sync()
        self.say("bl_formula")
        self.play(FadeIn(fm), run_time=0.8)
        self.play(FadeIn(fw), run_time=0.6)
        self.hold(3.5)
        self.play(FadeIn(fl[0]), run_time=0.5)
        self.hold(1.2)
        self.play(FadeIn(fl[1]), run_time=0.5)
        self.sync()

        # a union of polytopes -> blocks
        self.play(FadeOut(Group(hm, col)), run_time=0.5)
        t1 = poly(np.array([[-6.0, -1.0], [-4.4, -1.4], [-5.0, 0.6]]), color=MINK, fill=0.25)
        t2 = poly(np.array([[-3.6, 0.2], [-2.0, -0.2], [-2.8, 1.8]]), color=TILE_B, fill=0.25)
        rng = np.random.default_rng(1)
        tok = VGroup()
        for tri_, col in ((t1, MINK), (t2, TILE_B)):
            V = np.array(tri_.get_vertices())[:, :2]
            for w in rng.dirichlet(np.ones(3), 10):
                tok.add(Dot(p3(w @ V), radius=0.05, color=col))
        blk = np.zeros((6, 6))
        blk[:3, :3] = 1
        blk[3:, 3:] = 1
        bm = heat_image(blk, height=2.8, cmap="blues").move_to(np.array([3.4, -0.4, 0]))
        bt = T("archetypes of different polytopes:\nnever used together → blocks", size=24).next_to(bm, UP, buff=0.4)
        self.say("bl_union")
        self.play(FadeIn(t1), FadeIn(t2), run_time=0.7)
        self.play(FadeIn(tok), run_time=0.7)
        self.hold(2.5)
        self.play(FadeIn(bm), FadeIn(bt), run_time=0.9)
        self.sync()

        # a sum of two tiles
        self.play(FadeOut(Group(t1, t2, tok, bm, bt)), run_time=0.5)
        sf = VGroup(M(r"x = p + q", size=44),
                    M(r"p = \sum_i \alpha_i a_i, \qquad q = \sum_j \beta_j b_j", size=40)).arrange(DOWN, buff=0.35)
        sf.move_to(1.4 * UP)
        self.say("bl_sum")
        self.play(FadeIn(sf[0]), run_time=0.6)
        self.hold(2.0)
        self.play(FadeIn(sf[1]), run_time=0.8)
        self.sync()
        prod = M(r"p + q \;=\; \sum_{i,j} \alpha_i \beta_j \,(a_i + b_j)", size=44, color=ACC).next_to(sf, DOWN, buff=0.5)
        pn = M(r"\alpha_i\beta_j \ge 0, \qquad \sum_{i,j}\alpha_i\beta_j = \Big(\sum_i \alpha_i\Big)\Big(\sum_j \beta_j\Big) = 1",
               size=34).next_to(prod, DOWN, buff=0.4)
        self.say("bl_product")
        self.play(Write(prod), run_time=1.4)
        self.hold(2.5)
        self.play(FadeIn(pn), run_time=0.8)
        self.sync()

        # example
        self.play(FadeOut(Group(sf, pn)), prod.animate.scale(0.8).to_edge(UP, buff=1.1), run_time=0.6)
        al, be = [0.7, 0.3], [0.4, 0.6]
        cells = VGroup()
        for r in range(2):
            for c in range(2):
                v = al[r] * be[c]
                sq = Square(1.3, color=MUTED, stroke_width=2, fill_color=MINK, fill_opacity=0.15 + 0.9 * v)
                sq.move_to(np.array([-0.65 + 1.3 * c, 0.15 - 1.3 * r, 0]))
                cells.add(VGroup(sq, T(f"{v:.2f}", size=28, color=INK, weight=BOLD).move_to(sq)))
        cells.move_to(np.array([0.6, -0.8, 0]))
        rl = VGroup(*[M(r"\alpha_%d = %.1f" % (r + 1, al[r]), size=30).next_to(cells[2 * r], LEFT, buff=0.3)
                      for r in range(2)])
        cl = VGroup(*[M(r"\beta_%d = %.1f" % (c + 1, be[c]), size=30).next_to(cells[c], UP, buff=0.25)
                      for c in range(2)])
        nz = T("all four non-zero", size=26, color=ACC).next_to(cells, RIGHT, buff=0.7)
        self.say("bl_example")
        self.play(FadeIn(rl), FadeIn(cl), run_time=0.7)
        self.play(LaggedStart(*[FadeIn(c) for c in cells], lag_ratio=0.3), run_time=1.6)
        self.play(FadeIn(nz), run_time=0.5)
        self.sync()

        dn = np.full((6, 6), 0.8)
        dm = heat_image(dn, height=2.4, cmap="blues", vmin=0, vmax=1).move_to(np.array([-4.0, -0.8, 0]))
        dt = T("a sum admits a dense code:\nno blocks", size=24).next_to(dm, UP, buff=0.3)
        nu = T("codes are not unique here → we checked what archetypal analysis actually finds", size=24,
               color=MUTED).to_edge(DOWN, buff=0.4)
        self.say("bl_dense")
        self.play(FadeIn(dm), FadeIn(dt), run_time=0.8)
        self.hold(3.0)
        self.play(FadeIn(nu), run_time=0.6)
        self.sync()

        # synthetic: union vs sum
        self.play(FadeOut(Group(prod, cells, rl, cl, nz, dm, dt, nu)), run_time=0.6)
        hu = heat_image(C_u, height=3.4, cmap="blues", gamma=0.6).move_to(np.array([-3.4, -0.4, 0]))
        hut = T("union of 4 triangles (20 dimensions)", size=22, color=MINK).next_to(hu, UP, buff=0.3)
        hun = T("99.9% of the co-activation\ninside the blocks", size=24, color=MINK).next_to(hu, DOWN, buff=0.3)
        self.say("bl_toy")
        self.play(FadeIn(hu), FadeIn(hut), run_time=0.9)
        self.play(FadeIn(hun), run_time=0.6)
        self.sync()
        C_s = ordered(T3["S_K9_Cn"], T3["S_K9_order"])
        hs = heat_image(C_s, height=3.4, cmap="blues", gamma=0.6).move_to(np.array([3.4, -0.4, 0]))
        hst = T("sum of 2 triangles", size=22, color=TILE_B).next_to(hs, UP, buff=0.3)
        hsn = T("97% of pairs co-activate\nblocks: 42% (chance: 36%)", size=24, color=TILE_B).next_to(hs, DOWN, buff=0.3)
        self.say("bl_toy2")
        self.play(FadeIn(hs), FadeIn(hst), run_time=0.9)
        self.hold(2.0)
        self.play(FadeIn(hsn), run_time=0.6)
        self.sync()

        # DINOv2: the data
        self.play(FadeOut(Group(hu, hut, hun, hs, hst, hsn)), run_time=0.6)
        names = ["tench (a fish)", "springer (a dog)", "cassette player", "chain saw", "church",
                 "French horn", "garbage truck", "gas pump", "golf ball", "parachute"]
        cards = VGroup()
        for k, nm in enumerate(names):
            sq = VGroup(*[Square(0.17, stroke_width=0, fill_color=C_DINO, fill_opacity=0.35 + 0.05 * (j % 4))
                          for j in range(10)]).arrange(RIGHT, buff=0.04)
            c_ = VGroup(T(nm, size=20), sq).arrange(DOWN, buff=0.15)
            c_.move_to(np.array([-5.2 + 2.6 * (k % 5), 1.5 - 1.3 * (k // 5), 0]))
            cards.add(c_)
        info = para(["10 classes × 10 images = 100 images",
                     "256 tokens per image: 25,600 tokens",
                     "archetypal analysis with 200 archetypes"], size=24).move_to(np.array([0, -1.9, 0]))
        info[2].set_color(ACC)
        self.say("bl_dino")
        self.play(LaggedStart(*[FadeIn(c_) for c_ in cards], lag_ratio=0.15), run_time=2.0)
        self.play(FadeIn(info[:2]), run_time=0.7)
        self.hold(2.0)
        self.play(FadeIn(info[2]), run_time=0.6)
        self.sync()

        # dominant class of an archetype (schematic)
        self.play(FadeOut(VGroup(cards, info)), run_time=0.5)
        shares = [0.02, 0.03, 0.01, 0.88, 0.01, 0.02, 0.01, 0.01, 0.00, 0.01]
        short = ["fish", "dog", "cassette", "saw", "church", "horn", "truck", "pump", "golf", "chute"]
        base, hsc, dx = -2.3, 3.2, 0.82
        xs = [-6.0 + dx * k for k in range(10)]
        bars = VGroup(*[Rectangle(width=0.44, height=max(hsc * v, 0.02), stroke_width=0,
                                  fill_color=ACC if k == 3 else C_DINO, fill_opacity=0.9)
                        .move_to(np.array([x, base, 0]), aligned_edge=DOWN) for k, (x, v) in enumerate(zip(xs, shares))])
        bl_ = VGroup(*[T(s, size=16, color=MUTED).move_to(np.array([x, base - 0.25, 0])) for x, s in zip(xs, short)])
        axis = Line(np.array([xs[0] - 0.4, base, 0]), np.array([xs[-1] + 0.4, base, 0]), color=DIM, stroke_width=2)
        ttl = T("one archetype: its total weight in each class (illustration)", size=22, color=MUTED)
        ttl.move_to(np.array([(xs[0] + xs[-1]) / 2, 1.6, 0]))
        dom = T("dominant class", size=22, color=ACC).next_to(bars[3], UP, buff=0.15)
        even = DashedLine(np.array([xs[0] - 0.4, base + hsc * 0.1, 0]), np.array([xs[-1] + 0.4, base + hsc * 0.1, 0]),
                          color=INK, stroke_width=2, dash_length=0.08)
        evt = T("even spread: a tenth each", size=20).next_to(even, UP, buff=0.1).align_to(even, RIGHT)
        ut = para(["for each archetype:", "add up its weights over", "the tokens of each class"], size=24)
        ut.move_to(np.array([4.6, 0.9, 0]))
        ut2 = para(["the class that uses it most:", "its dominant class"], size=24).next_to(ut, DOWN, buff=0.45)
        ut2.align_to(ut, LEFT)
        ut2[1].set_color(ACC)
        self.say("bl_usage")
        self.play(FadeIn(ttl), Create(axis), FadeIn(bl_), FadeIn(ut), run_time=0.8)
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.1), run_time=1.6)
        self.hold(1.0)
        self.play(FadeIn(dom), FadeIn(ut2), Indicate(bars[3], color=ACC), run_time=0.9)
        self.hold(2.0)
        self.play(Create(even), FadeIn(evt), run_time=0.8)
        self.sync()

        # how concentrated: two histograms from the measured shares
        r5 = load_json("r5_coactivation.json")["results"]["200"]
        tcs = np.asarray(r5["top_class_share_per_archetype"], float)
        tis = np.asarray(r5["top_image_share_per_archetype"], float)
        f_cls, f_img = float(np.mean(tcs > 0.5)), float(np.mean(tis > 0.5))
        assert abs(f_cls - r5["top_class_share"]["frac_archetypes_above_0.5"]) < 1e-9 and f_cls > 0.9
        assert abs(f_img - r5["top_image_share"]["frac_archetypes_above_0.5"]) < 1e-9 and 0.45 < f_img < 0.55

        def hist(vals, x0, title, res, evn):
            cnt, _ = np.histogram(vals, bins=np.linspace(0, 1, 11))
            w, h, b0 = 4.6, 2.4, -1.4
            hb = VGroup(*[Rectangle(width=w / 10 - 0.04, height=max(h * c / cnt.max(), 0.02), stroke_width=0,
                                    fill_color=ACC if k >= 5 else C_DINO, fill_opacity=0.9)
                          .move_to(np.array([x0 + w * (k + 0.5) / 10, b0, 0]), aligned_edge=DOWN)
                          for k, c in enumerate(cnt)])
            ax = Line(np.array([x0, b0, 0]), np.array([x0 + w, b0, 0]), color=DIM, stroke_width=2)
            ticks = VGroup(*[T(s, size=20, color=MUTED).move_to(np.array([x0 + w * v, b0 - 0.25, 0]))
                             for s, v in (("0", 0), ("½", 0.5), ("1", 1))])
            half = DashedLine(np.array([x0 + w / 2, b0, 0]), np.array([x0 + w / 2, b0 + h + 0.2, 0]), color=INK,
                              stroke_width=2, dash_length=0.08)
            tt = para(title, size=22).move_to(np.array([x0 + w / 2, b0 + h + 0.75, 0]))
            rr = T(res, size=24, color=ACC).move_to(np.array([x0 + w / 2, b0 - 0.75, 0]))
            ee = T(evn, size=20, color=MUTED).next_to(rr, DOWN, buff=0.15)
            return VGroup(tt, ax, ticks, hb, half), rr, ee

        hc_, rc_, ec_ = hist(tcs, -6.1, ["share of each archetype's use", "from its dominant class"],
                             f"{100 * f_cls:.0f}% of the archetypes above ½", "if spread evenly: 0.1")
        hi_, ri_, ei_ = hist(tis, 1.2, ["share of each archetype's use", "from its dominant image"],
                             f"{100 * f_img:.0f}% of the archetypes above ½", "if spread evenly: 0.01")
        self.say("bl_hist")
        self.play(FadeOut(VGroup(ttl, axis, bl_, bars, dom, even, evt, ut, ut2)), run_time=0.5)
        self.play(FadeIn(hc_[0:3]), LaggedStart(*[GrowFromEdge(b, DOWN) for b in hc_[3]], lag_ratio=0.08),
                  run_time=1.4)
        self.play(Create(hc_[4]), FadeIn(rc_), FadeIn(ec_), run_time=0.8)
        self.hold(2.0)
        self.play(FadeIn(hi_[0:3]), LaggedStart(*[GrowFromEdge(b, DOWN) for b in hi_[3]], lag_ratio=0.08),
                  run_time=1.4)
        self.play(Create(hi_[4]), FadeIn(ri_), FadeIn(ei_), run_time=0.8)
        self.sync()

        # the matrix, archetypes sorted by dominant class
        C_raw = np.asarray(R5["K200_C_by_class_image"], float)     # already in the sorted order
        cls = np.asarray(R5["K200_dominant_class"], int)[np.asarray(R5["K200_order_by_class_image"], int)]
        assert np.all(np.diff(cls) >= 0)                             # rows really are grouped by class

        def inside_share(C, lab):
            m = C.copy()
            np.fill_diagonal(m, 0.0)
            return m[lab[:, None] == lab[None, :]].sum() / m.sum()

        share = r5["offdiag_coactivation_same_dominant_class"]
        assert abs(inside_share(C_raw, cls) - share["share"]) < 0.005   # the drawn matrix gives the number shown
        dg = np.sqrt(np.diag(C_raw))
        C_d = C_raw / np.outer(dg, dg)
        np.fill_diagonal(C_d, 0.0)
        assert inside_share(C_d, cls) > 0.3                          # and the picture shows it too
        vmax = np.percentile(C_d[C_d > 0], 99.0)
        mc = np.array([-3.4, -0.75, 0])
        hd = heat_image(C_d, height=4.8, cmap="blues", vmin=0, vmax=vmax, gamma=0.7).move_to(mc)
        cell = 4.8 / len(cls)

        def frames_for(lab, col):
            fr, st = VGroup(), 0
            for k in range(1, len(lab) + 1):
                if k == len(lab) or lab[k] != lab[st]:
                    mid = (st + k) / 2 - len(lab) / 2
                    fr.add(Square((k - st) * cell, color=col, stroke_width=2).move_to(mc + np.array([mid, -mid, 0]) * cell))
                    st = k
            return fr

        frames = frames_for(cls, ACC)
        area = float(np.sum(np.bincount(cls) ** 2)) / len(cls) ** 2
        hdt = T("DINOv2: co-activation of the 200 archetypes", size=22, color=C_DINO).next_to(hd, UP, buff=0.2)
        st1 = para(["rows and columns: the 200 archetypes,", "sorted by dominant class"], size=24)
        st2 = T("yellow squares: one class each", size=24, color=ACC)
        st3 = T(f"together, they cover {100 * area:.0f}% of the matrix", size=24)
        stx = VGroup(st1, st2, st3).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(np.array([3.55, 1.25, 0]))
        self.say("bl_sorted")
        self.play(FadeOut(VGroup(hc_, rc_, ec_, hi_, ri_, ei_)), run_time=0.5)
        self.play(FadeIn(hd), FadeIn(hdt), FadeIn(st1), run_time=1.0)
        self.hold(1.5)
        self.play(Create(frames), FadeIn(st2), run_time=1.2)
        self.hold(1.0)
        self.play(FadeIn(st3), run_time=0.6)
        self.sync()
        ib_t = T("share of the co-activation inside the squares", size=22, color=MUTED)
        ib = hbars([("if class did not matter", share["perm_baseline_mean"], MUTED),
                    ("measured", share["share"], ACC)], max_value=0.6, width=2.4, bar_h=0.36, size=22, fmt="{:.0%}")
        ib_g = VGroup(ib_t, ib).arrange(DOWN, buff=0.3).next_to(stx, DOWN, buff=0.55).set_x(3.55)
        ib_l = T("same class → used by the same tokens", size=24, color=ACC).next_to(ib_g, DOWN, buff=0.4).set_x(3.55)
        self.say("bl_inside")
        self.play(FadeIn(ib_t), run_time=0.5)
        self.play(*grow_bars(ib[:1]), run_time=0.8)
        self.hold(1.5)
        self.play(*grow_bars(ib[1:]), Indicate(frames, color=ACC, scale_factor=1.0), run_time=1.0)
        self.hold(1.5)
        self.play(FadeIn(ib_l), run_time=0.6)
        self.sync()

        # second check: blocks from clustering alone
        oc = np.asarray(R5["K200_order_clustered"], int)
        C_c = np.asarray(R5["K200_C_clustered"], float)              # already in the clustering order
        dg = np.sqrt(np.diag(C_c))
        C_c = C_c / np.outer(dg, dg)
        np.fill_diagonal(C_c, 0.0)
        blk = np.asarray(R5["K200_blocks10"], int)[oc]
        assert 1 + np.sum(blk[1:] != blk[:-1]) == 10                 # ten contiguous blocks in this order
        hk = heat_image(C_c, height=4.8, cmap="blues", vmin=0, vmax=np.percentile(C_c[C_c > 0], 99.0),
                        gamma=0.7).move_to(mc)
        bframes = frames_for(blk, MINK)
        hkt = T("the same matrix, sorted by clustering", size=22, color=MINK).move_to(hdt)
        ami = r5["hierarchical_blocks"]["10"]["ami_dominant_class"]
        at = para(["a second check, without the classes:", "10 blocks, by co-activation alone"], size=24)
        at[1].set_color(MINK)
        av = VGroup(T("blocks vs classes:", size=24), T("adjusted mutual information", size=22, color=MUTED),
                    M(f"{ami:.2f}", size=56, color=ACC),
                    T("0 = chance,  1 = perfect match", size=20, color=MUTED)).arrange(DOWN, buff=0.18)
        ag = VGroup(at, av).arrange(DOWN, buff=0.6).move_to(np.array([3.55, 0.2, 0]))
        self.say("bl_ami")
        self.play(FadeOut(VGroup(stx, ib_g, ib_l)), run_time=0.5)
        self.play(FadeIn(at), run_time=0.6)
        self.play(FadeOut(frames), FadeOut(hdt), run_time=0.4)
        self.play(FadeOut(hd), FadeIn(hk), FadeIn(hkt), run_time=1.0)
        self.play(Create(bframes), run_time=1.0)
        self.hold(2.5)
        self.play(FadeIn(av[:2]), run_time=0.6)
        self.hold(2.0)
        self.play(FadeIn(av[3]), run_time=0.5)
        self.hold(1.0)
        self.play(FadeIn(av[2], scale=1.3), run_time=0.6)
        self.sync()

        les = para(["similar objects, often from the same", "image, share archetypes",
                    "a union of clusters: the weakest form,", "one active group per token",
                    "tiles that add up would erase the blocks"], size=24)
        les[2:4].set_color(ACC)
        les[4].set_color(BAD)
        les.move_to(np.array([3.55, 0.2, 0]))
        self.say("bl_lesson")
        self.play(FadeOut(ag), run_time=0.5)
        self.play(FadeIn(les[:2]), run_time=0.6)
        self.hold(2.5)
        self.play(FadeIn(les[2:4]), run_time=0.6)
        self.hold(2.5)
        self.play(FadeIn(les[4]), run_time=0.6)
        self.end()
