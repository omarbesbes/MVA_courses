"""Part 3 of "Box or Simplex?": contribution 1, box or simplex (S11-S14)."""

from common import *

# oblique drawing of 3-D space
EX, EY, EZ = np.array([2.7, 0, 0]), np.array([0, 2.4, 0]), np.array([1.35, 0.95, 0])


def chapter(scene, number, title, sub, key):
    card_ = scene.chapter_card(f"Contribution {number}", title, sub, key=key)
    scene.sync(-0.2)
    scene.play(FadeOut(card_), run_time=0.6)


# ================================================================== S11
class S11_Repair(RScene):
    def construct(self):
        chapter(self, 1, "Box or simplex?", "how the two hypotheses relate", "rp_intro")
        head = self.section("C1", "Reading the definition carefully")
        i1 = VGroup(T("(i)", size=28, color=ACC),
                    M(r"\mathcal X = \mathcal P_1 \oplus \mathcal P_2 \oplus \dots \oplus \mathcal P_m", size=40))
        i1.arrange(RIGHT, buff=0.35)
        i1n = T("every token takes a point from every tile", size=24, color=MUTED)
        i2 = VGroup(T("(ii)", size=28, color=ACC), M(r"x = \sum_{i \in S} (\text{point of } \mathcal P_i),"
                                                     r"\qquad |S| \ll m", size=40)).arrange(RIGHT, buff=0.35)
        i2n = T("only a few tiles are active", size=24, color=MUTED)
        g = VGroup(VGroup(i1, i1n).arrange(DOWN, buff=0.15, aligned_edge=LEFT),
                   VGroup(i2, i2n).arrange(DOWN, buff=0.15, aligned_edge=LEFT)).arrange(DOWN, buff=0.5,
                                                                                         aligned_edge=LEFT)
        g.move_to(0.6 * UP)
        self.say("rp_clash")
        self.play(FadeIn(head), FadeIn(i1), run_time=0.8)
        self.play(FadeIn(i1n), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(i2), FadeIn(i2n), run_time=0.8)
        self.sync()
        clash = T("(i) contains tokens with every tile active at once; (ii) forbids them", size=26, color=BAD)
        clash.next_to(g, DOWN, buff=0.6)
        self.say("rp_clash2")
        self.play(FadeIn(clash), run_time=0.7)
        self.sync()

        # three segments along the axes of 3-D space
        self.play(FadeOut(VGroup(g, clash)), run_time=0.6)
        O = np.array([-5.6, -2.9, 0])
        cols = [LIN, MINK, TILE_C]
        segs = VGroup(*[Line(O, O + e, color=c, stroke_width=7) for e, c in zip((EX, EY, EZ), cols)])
        rng = np.random.default_rng(0)
        on_segs = VGroup(*[Dot(O + t * e, radius=0.06, color=c) for e, c in zip((EX, EY, EZ), cols)
                           for t in rng.uniform(0, 1, 14)])
        lab = T("one active tile per token:\ntokens lie on three segments", size=26).to_edge(RIGHT, buff=0.8)
        lab.shift(1.2 * UP)
        self.say("rp_example")
        self.play(Create(segs), run_time=1.2)
        self.play(FadeIn(on_segs), FadeIn(lab), run_time=1.0)
        self.sync()
        corners = [O + i * EX + j * EY + k * EZ for i in (0, 1) for j in (0, 1) for k in (0, 1)]
        edges = VGroup()
        for p in corners:
            for e in (EX, EY, EZ):
                if any(np.allclose(p + e, c) for c in corners):
                    edges.add(Line(p, p + e, color=ACC, stroke_width=2.5))
        w = rng.uniform(0, 1, (90, 3))
        fill = VGroup(*[Dot(O + a * EX + b * EY + c * EZ, radius=0.035, color=ACC, fill_opacity=0.7)
                        for a, b, c in w])
        lab2 = T("full sum (i): the whole cube", size=26, color=ACC).next_to(lab, DOWN, buff=0.6).align_to(lab, LEFT)
        self.say("rp_cube")
        self.play(Create(edges), run_time=1.2)
        self.play(FadeIn(fill), FadeIn(lab2), run_time=1.0)
        self.sync()

        # convexity: a chord stays in the cube, leaves the three segments
        pa, pb = O + 0.8 * EX, O + 0.85 * EY
        chord = Line(pa, pb, color=WHITE, stroke_width=5)
        ends = VGroup(Dot(pa, color=WHITE, radius=0.08), Dot(pb, color=WHITE, radius=0.08))
        lab3 = para(["a sum of convex shapes is convex:", "the chord stays inside the cube,",
                     "but leaves the three segments"], size=24).next_to(lab2, DOWN, buff=0.6).align_to(lab, LEFT)
        lab3[2].set_color(BAD)
        self.say("rp_convex")
        self.play(FadeIn(ends), Create(chord), run_time=1.0)
        self.play(FadeIn(lab3[0]), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(lab3[1]), run_time=0.5)
        self.hold(1.0)
        self.play(FadeIn(lab3[2]), Indicate(chord, color=BAD), run_time=0.8)
        self.sync()

        # the repair
        self.play(FadeOut(VGroup(segs, on_segs, lab, edges, fill, lab2, chord, ends, lab3)), run_time=0.6)
        quote = T("“… with a union over attention patterns …”", size=32, color=MINK).move_to(1.8 * UP)
        qsrc = T("the paper, right after its definition", size=22, color=MUTED).next_to(quote, DOWN, buff=0.15)
        self.say("rp_repair")
        self.play(FadeIn(quote), FadeIn(qsrc), run_time=0.9)
        self.sync()
        rep = M(r"\mathcal X \;=\; \bigcup_{S \in \mathcal S} \;\; \bigoplus_{i \in S} \mathcal P_i", size=60)
        rep.move_to(0.1 * DOWN)
        n1 = T("for each allowed group S of active tiles: the sum of those tiles", size=24, color=MUTED)
        n2 = T("then the union: all these pieces put together", size=24, color=MUTED)
        notes = VGroup(n1, n2).arrange(DOWN, buff=0.15).next_to(rep, DOWN, buff=0.4)
        self.say("rp_repair2")
        self.play(Write(rep), run_time=1.4)
        self.play(FadeIn(n1), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(n2), run_time=0.5)
        self.sync()

        # counterpart: union of cones in sparse coding
        self.play(FadeOut(VGroup(quote, qsrc, notes)), rep.animate.scale(0.7).move_to(np.array([2.6, 2.3, 0])),
                  run_time=0.8)
        Oc = np.array([-4.2, -3.1, 0])
        dirs = [np.array([np.cos(a), np.sin(a), 0]) for a in (0.15, 0.75, 1.3, 2.1)]
        wedges = VGroup()
        for (u, v), col in zip([(dirs[0], dirs[1]), (dirs[2], dirs[3])], [LIN, TILE_B]):
            wedges.add(Polygon(Oc, Oc + 3.6 * u, Oc + 3.6 * v, color=col, fill_opacity=0.25, stroke_width=2))
        rays = VGroup(*[arrow_vec(Oc, Oc + 2.2 * d, color=INK, sw=4) for d in dirs])
        cone_t = para(["sparse coding: a union of wedges (cones),", "one per group of active atoms"], size=26)
        cone_t.to_edge(RIGHT, buff=0.7).shift(1.0 * DOWN)
        cone_f = M(r"\bigcup_{|S| \le k} \mathrm{cone}\{d_j : j \in S\}", size=40, color=LIN)
        cone_f.next_to(cone_t, UP, buff=0.4)
        self.say("rp_cones")
        self.play(LaggedStart(*[GrowArrow(r) for r in rays], lag_ratio=0.2), run_time=1.0)
        self.play(FadeIn(wedges), run_time=1.0)
        self.play(FadeIn(cone_f), FadeIn(cone_t), run_time=0.8)
        self.sync()
        tg = tag("a repair, not an objection", color=GOOD).to_edge(DOWN, buff=0.5)
        self.say("rp_point")
        self.play(FadeIn(tg), run_time=0.6)
        self.end()


# ================================================================== S12
class S12_Nested(RScene):
    def construct(self):
        head = self.section("C1", "A bounded linear feature is a tile")
        q = M(r"\text{linear hypothesis} \;\subset\; \text{Minkowski hypothesis}\ ?", size=44).move_to(0.5 * UP)
        self.say("ns_q")
        self.play(FadeIn(head), run_time=0.6)
        self.play(Write(q), run_time=1.2)
        self.sync()
        self.play(FadeOut(q), run_time=0.5)

        O = np.array([-5.0, -1.8, 0])
        d = np.array([1.0, 0.55, 0]) / np.linalg.norm([1.0, 0.55])
        Mv = 4.6
        darrow = arrow_vec(O, O + 1.3 * d, color=LIN)
        dl = M("d", color=LIN).next_to(darrow.get_end(), UP, buff=0.12)
        od = Dot(O, color=MUTED, radius=0.07)
        ol = M("0", size=34, color=MUTED).next_to(od, DOWN, buff=0.12)
        bound = M(r"0 \le z \le M", size=44)
        bnote = T("on any finite set of tokens,\nthe strength has a largest value M", size=22, color=MUTED)
        VGroup(bound, bnote).arrange(DOWN, buff=0.25).move_to(np.array([3.6, 2.2, 0]))
        self.say("ns_bound")
        self.play(FadeIn(od), FadeIn(ol), GrowArrow(darrow), FadeIn(dl), run_time=0.9)
        self.play(Write(bound), run_time=0.8)
        self.hold(2.0)
        self.play(FadeIn(bnote), run_time=0.6)
        self.sync()

        z = ValueTracker(0.0)
        pt = always_redraw(lambda: Dot(O + z.get_value() * d, color=ACC, radius=0.1))
        tr = always_redraw(lambda: Line(O, O + max(z.get_value(), 1e-3) * d, color=ACC, stroke_width=6))
        zl = always_redraw(lambda: M(r"z = %.1f" % z.get_value(), size=34, color=ACC).next_to(
            O + z.get_value() * d, DR, buff=0.15))
        end = Dot(O + Mv * d, color=LIN, radius=0.08)
        endl = M(r"M d", size=36, color=LIN).next_to(end, RIGHT, buff=0.15)
        self.say("ns_seg")
        self.add(tr, pt, zl)
        self.play(z.animate.set_value(Mv), run_time=2.6, rate_func=smooth)
        self.play(FadeIn(end), FadeIn(endl), run_time=0.5)
        self.sync()

        f = VGroup(M(r"z\,d \;=\; (1-\lambda)\cdot 0 \;+\; \lambda \cdot (M d)", size=38),
                   M(r"\lambda = z / M", size=38)).arrange(DOWN, buff=0.25)
        f.move_to(np.array([3.6, 0.0, 0]))
        self.say("ns_mix")
        self.play(Write(f), run_time=1.5)
        self.play(z.animate.set_value(0.35 * Mv), run_time=1.5)
        self.sync()

        stars = VGroup(Star(5, outer_radius=0.2, color=ACC, fill_opacity=1).move_to(O),
                       Star(5, outer_radius=0.2, color=ACC, fill_opacity=1).move_to(O + Mv * d))
        tile_t = M(r"\text{tile } \{\,0,\; M d\,\}, \quad (1-\lambda,\ \lambda) \in \text{simplex}", size=36,
                   color=MINK).next_to(f, DOWN, buff=0.6)
        self.say("ns_tile")
        self.play(FadeIn(stars, scale=1.5), run_time=0.7)
        self.play(FadeIn(tile_t), run_time=0.8)
        self.sync()

        # two features: a sum of segment tiles
        self.remove(tr, pt, zl)
        self.play(FadeOut(VGroup(darrow, dl, end, endl, stars, bound, bnote, f, tile_t, od, ol)), run_time=0.6)
        O2 = np.array([-6.0, -2.8, 0])
        d1, d2 = np.array([3.2, 0.5, 0]), np.array([0.8, 2.6, 0])
        s1 = Line(O2, O2 + d1, color=LIN, stroke_width=7)
        s2 = Line(O2, O2 + d2, color=TILE_B, stroke_width=7)
        par = Polygon(O2, O2 + d1, O2 + d1 + d2, O2 + d2, color=ACC, fill_opacity=0.18, stroke_width=3)
        xpt = Dot(O2 + 0.6 * d1 + 0.4 * d2, color=WHITE, radius=0.1)
        sumf = M(r"x = \sum_{j \in S} z_j d_j = \sum_{j \in S} \big[(1-\lambda_j)\cdot 0 + \lambda_j\,(M d_j)\big]",
                 size=34)
        sumf.scale_to_fit_width(min(sumf.width, 8.2)).to_edge(RIGHT, buff=0.4).shift(1.6 * UP)
        sumn = T("a sum over a few active tiles, each a segment", size=24, color=MINK).next_to(sumf, DOWN, buff=0.3)
        self.say("ns_sum")
        e1 = M(r"M d_1", size=30, color=LIN).next_to(O2 + d1, DOWN, buff=0.12)
        e2 = M(r"M d_2", size=30, color=TILE_B).next_to(O2 + d2, LEFT, buff=0.12)
        self.play(Create(s1), Create(s2), FadeIn(e1), FadeIn(e2), run_time=0.9)
        self.play(FadeIn(par), FadeIn(xpt), run_time=0.8)
        self.play(Write(sumf), run_time=1.4)
        self.play(FadeIn(sumn), run_time=0.5)
        self.sync()

        signed = M(r"-M \le z \le M:\quad \text{tile } \{-M d,\; M d\}", size=36).next_to(sumn, DOWN, buff=0.5)
        self.say("ns_signed")
        self.play(FadeIn(signed), run_time=0.8)
        self.sync()

        # nested sets
        self.play(FadeOut(VGroup(s1, s2, e1, e2, par, xpt, sumf, sumn, signed)), run_time=0.6)
        big = Ellipse(width=8.5, height=4.6, color=MINK, fill_opacity=0.08).move_to(0.3 * DOWN)
        small = Ellipse(width=4.2, height=2.2, color=LIN, fill_opacity=0.15).move_to(0.9 * DOWN + 1.2 * LEFT)
        bt = T("Minkowski codes", size=28, color=MINK).next_to(big.get_top(), DOWN, buff=0.35)
        st = T("sparse linear codes\n= segment tiles", size=24, color=LIN).move_to(small)
        zt = T("tokens of a sparse autoencoder: a union of zonotopes", size=24, color=ACC).to_edge(DOWN, buff=0.6)
        self.say("ns_nest")
        self.play(FadeIn(big), FadeIn(bt), run_time=0.7)
        self.play(FadeIn(small), FadeIn(st), run_time=0.8)
        self.hold(2.0)
        self.play(FadeIn(zt), run_time=0.6)
        self.sync()

        conv = M(r"(1-\lambda)\,a + \lambda\, b \;=\; a + \lambda\,(b - a)", size=38)
        conv_t = T("two archetypes = a bounded feature\nalong b − a, shifted by a", size=22, color=MUTED)
        VGroup(conv, conv_t).arrange(DOWN, buff=0.25).move_to(np.array([3.6, 0.0, 0]))
        diff = T("the two can differ only at tiles with 3 archetypes or more", size=28, color=ACC, weight=BOLD)
        diff.to_edge(DOWN, buff=0.6)
        self.say("ns_converse")
        self.play(VGroup(big, small, bt, st).animate.scale(0.75).move_to(np.array([-3.6, -0.2, 0])), FadeOut(zt),
                  run_time=0.7)
        self.play(Write(conv), FadeIn(conv_t), run_time=1.2)
        self.hold(2.0)
        self.play(FadeIn(diff), run_time=0.6)
        self.end()


# ================================================================== S13
class S13_Budget(RScene):
    def construct(self):
        head = self.section("C1", "Three archetypes: a box or a simplex")
        A, B, C = np.array([-6.0, -2.3, 0]), np.array([-1.6, -2.0, 0]), np.array([-4.4, 1.2, 0])
        lb, lc = ValueTracker(0.5), ValueTracker(0.25)

        def P():
            return A + lb.get_value() * (B - A) + lc.get_value() * (C - A)

        tri = Polygon(A, B, C, color=MINK, fill_opacity=0.15, stroke_width=3)
        vd = VGroup(*[Dot(p, color=col, radius=0.09) for p, col in ((A, INK), (B, LIN), (C, TILE_B))])
        vl = VGroup(M("a").next_to(A, DL, buff=0.1), M("b", color=LIN).next_to(B, DR, buff=0.1),
                    M("c", color=TILE_B).next_to(C, UP, buff=0.1))
        ab = always_redraw(lambda: arrow_vec(A, A + lb.get_value() * (B - A) + 1e-3 * RIGHT, color=LIN, sw=4))
        ac = always_redraw(lambda: arrow_vec(A + lb.get_value() * (B - A),
                                             P() + 1e-3 * UP, color=TILE_B, sw=4))
        pd = always_redraw(lambda: Dot(P(), color=ACC, radius=0.1))
        f = M(r"a + \lambda_b\,(b-a) + \lambda_c\,(c-a)", size=36).move_to(np.array([-3.8, 2.3, 0]))
        self.say("bd_tile3")
        self.play(FadeIn(head), Create(tri), FadeIn(vd), FadeIn(vl), run_time=1.0)
        self.add(ab, ac, pd)
        self.play(Write(f), run_time=1.2)
        self.sync()

        # code plane (lambda_b, lambda_c)
        ax = Axes(x_range=[0, 1.6, 0.5], y_range=[0, 1.6, 0.5], x_length=4.4, y_length=4.4,
                  axis_config={"color": MUTED, "include_ticks": True, "include_numbers": True,
                               "font_size": 24}, tips=False).scale(0.9).move_to(np.array([3.0, -0.9, 0]))
        axl = VGroup(M(r"\lambda_b", size=34, color=LIN).next_to(ax.x_axis, RIGHT, buff=0.15),
                     M(r"\lambda_c", size=34, color=TILE_B).next_to(ax.y_axis.get_top(), LEFT, buff=0.2))
        simplex = Polygon(ax.c2p(0, 0), ax.c2p(1, 0), ax.c2p(0, 1), color=MINK, fill_opacity=0.3, stroke_width=3)
        box = Polygon(ax.c2p(0, 0), ax.c2p(1, 0), ax.c2p(1, 1), ax.c2p(0, 1), color=LIN, fill_opacity=0.12,
                      stroke_width=3)
        st = M(r"\lambda_b, \lambda_c \ge 0,\ \ \lambda_b + \lambda_c \le 1", size=30, color=MINK)
        st.next_to(ax, UP, buff=0.35)
        cpt = always_redraw(lambda: Dot(ax.c2p(lb.get_value(), lc.get_value()), color=ACC, radius=0.09))
        wa = M(r"\text{weight on } a = 1 - \lambda_b - \lambda_c \ge 0", size=30, color=MUTED)
        wa.next_to(st, UP, buff=0.15)
        self.say("bd_simplex")
        self.play(Create(ax), FadeIn(axl), run_time=1.0)
        self.add(cpt)
        self.play(FadeIn(wa), run_time=0.6)
        self.hold(2.0)
        self.play(FadeIn(st), FadeIn(simplex), run_time=0.9)
        tl = T("simplex: a triangle", size=24, color=MINK).move_to(ax.c2p(0.12, 1.5), aligned_edge=LEFT)
        self.play(FadeIn(tl), run_time=0.5)
        self.sync()

        par = Polygon(A, B, B + C - A, C, color=LIN, fill_opacity=0.08, stroke_width=3)
        bl_ = T("box: a square", size=24, color=LIN).next_to(tl, DOWN, buff=0.15).align_to(tl, LEFT)
        self.say("bd_box")
        self.play(FadeIn(box), FadeIn(par), FadeIn(bl_), run_time=1.0)
        self.play(lb.animate.set_value(0.9), lc.animate.set_value(0.85), run_time=1.6)
        self.play(lb.animate.set_value(0.5), lc.animate.set_value(0.25), run_time=1.2)
        self.sync()

        # two test points
        ok_p = Dot(ax.c2p(0.5, 0.25), color=GOOD, radius=0.1)
        ok_l = T("(1/2, 1/4): both", size=22, color=GOOD).move_to(ax.c2p(1.05, 0.25), aligned_edge=LEFT)
        bad_p = Dot(ax.c2p(0.75, 0.75), color=BAD, radius=0.1)
        bad_l = T("(3/4, 3/4): box only,\nbudget 1.5 > 1", size=22, color=BAD).move_to(ax.c2p(1.05, 0.8),
                                                                                   aligned_edge=LEFT)
        self.say("bd_point")
        self.play(FadeIn(ok_p, scale=1.5), FadeIn(ok_l), run_time=0.7)
        self.hold(1.5)
        self.play(lb.animate.set_value(0.75), lc.animate.set_value(0.75), run_time=1.0)
        self.play(FadeIn(bad_p, scale=1.5), FadeIn(bad_l), run_time=0.7)
        self.sync()

        # the whole difference
        self.remove(ab, ac, pd, cpt)
        self.play(FadeOut(VGroup(tri, vd, vl, f, par, ax, axl, simplex, box, st, wa, tl, bl_, ok_p, ok_l, bad_p,
                                 bad_l)), run_time=0.7)
        l1 = T("inside a tile: features share a unit budget", size=32, color=MINK)
        l2 = T("across tiles: they don't", size=32, color=LIN)
        l3 = M(r"\text{Minkowski} \;=\; \text{linear} \;+\; \text{mutual exclusion inside groups}", size=40, color=ACC)
        grp = VGroup(l1, l2, l3).arrange(DOWN, buff=0.45).move_to(0.6 * UP)
        self.say("bd_budget")
        self.play(FadeIn(l1), run_time=0.6)
        self.play(FadeIn(l2), run_time=0.6)
        self.hold(1.5)
        self.play(Write(l3), run_time=1.2)
        self.sync()

        b1 = M(r"\text{bounded linear code} \;=\; \text{Minkowski code with two-point tiles}", size=34)
        b2 = M(r"\text{Minkowski code} \;=\; \text{linear code on the archetypes, with } "
               r"\textstyle\sum_{j \in \text{tile}} z_j = 1", size=34)
        both = VGroup(b1, b2).arrange(DOWN, buff=0.3).next_to(grp, DOWN, buff=0.6)
        self.say("bd_both")
        self.play(FadeIn(b1), run_time=0.7)
        self.hold(2.0)
        self.play(FadeIn(b2), run_time=0.7)
        self.sync()

        self.play(FadeOut(VGroup(grp, both)), run_time=0.6)
        tri2 = np.array([[0, 0], [2.4, 0], [1.2, 2.0]])
        T2 = poly(tri2 - np.array([1.2, 0.8]), color=MINK, fill=0.15).move_to(2.5 * LEFT + 0.3 * DOWN)
        names = ["rabbit", "dog", "cat"]
        V2 = [T2.get_vertices()[i] for i in range(3)]
        labs = VGroup(*[T(n, size=24, color=MINK).next_to(v, d, buff=0.12) for n, v, d in zip(names, V2, (DL, DR, UP))])
        mix = Dot(0.6 * V2[0] + 0.3 * V2[1] + 0.1 * V2[2], color=ACC, radius=0.1)
        ct = para(["a categorical variable:", "which animal is this?", "not fully rabbit and fully dog",
                   "a tile = a category, relaxed to its simplex"], size=26).next_to(T2, RIGHT, buff=1.2)
        ct[3].set_color(ACC)
        self.say("bd_cat")
        self.play(FadeIn(T2), FadeIn(labs), FadeIn(mix), FadeIn(ct[:2]), run_time=1.0)
        self.hold(2.0)
        self.play(FadeIn(ct[2]), run_time=0.5)
        self.hold(1.0)
        self.play(FadeIn(ct[3]), run_time=0.5)
        self.sync()
        test = T("Test: do the codes inside a group fill a box, or a simplex?", size=32, color=ACC, weight=BOLD)
        test.to_edge(DOWN, buff=0.8)
        self.say("bd_test")
        self.play(FadeIn(test, shift=0.1 * UP), run_time=0.7)
        self.end()


# ================================================================== S14
class S14_Hexagon(RScene):
    def construct(self):
        head = self.section("C1", "One set, two hypotheses: the hexagon")
        d = load_npz("t4_hexagon.npz")
        G, Tv = d["G"], d["T"]
        sc = 1.6
        cL, cR = np.array([-3.4, -0.5]), np.array([3.4, -0.5])
        q = T("Can the shape of the set tell them apart?", size=32).move_to(0.5 * UP)
        self.say("hx_q")
        self.play(FadeIn(head), FadeIn(q), run_time=0.8)
        self.sync()
        self.play(FadeOut(q), run_time=0.4)

        # three segments -> hexagon
        segs = VGroup(*[Line(p3(cL - sc * g / 2), p3(cL + sc * g / 2), color=c, stroke_width=6)
                        for g, c in zip(G, (LIN, MINK, TILE_C))])
        tL = T("three segments  (linear code)", size=24, color=LIN).move_to(p3(cL + np.array([0, 2.3])))
        hexL = poly(cL + sc * minkowski2d(minkowski2d(np.array([-G[0] / 2, G[0] / 2]),
                                                       np.array([-G[1] / 2, G[1] / 2])),
                                          np.array([-G[2] / 2, G[2] / 2])), color=ACC, fill=0.15)
        par = poly(cL + sc * minkowski2d(np.array([-G[0] / 2, G[0] / 2]), np.array([-G[1] / 2, G[1] / 2])),
                   color=ACC, fill=0.1)
        self.say("hx_segs")
        self.play(FadeIn(tL), Create(segs), run_time=1.2)
        self.hold(1.0)
        self.play(FadeIn(par), run_time=1.0)
        self.play(ReplacementTransform(par, hexL), run_time=1.2)
        self.sync()

        # triangle + mirror -> same hexagon
        tri = poly(cR + sc * Tv, color=TILE_B, fill=0.25)
        mtri = poly(cR - sc * Tv, color=TILE_C, fill=0.25)
        tR = T("triangle + mirror image  (block-convex)", size=24, color=TILE_B).move_to(p3(cR + np.array([0, 2.3])))
        hexR = poly(cR + sc * minkowski2d(Tv, -Tv), color=ACC, fill=0.15)
        self.say("hx_tris")
        self.play(FadeIn(tR), FadeIn(tri), run_time=0.9)
        self.play(FadeIn(mtri), run_time=0.9)
        self.hold(1.2)
        self.play(FadeIn(hexR), tri.animate.set_fill(opacity=0.08), mtri.animate.set_fill(opacity=0.08), run_time=1.2)
        self.sync()

        # why: six unit edges sorted by angle
        ang = np.deg2rad(np.arange(0, 360, 60))
        edge_vecs = VGroup(*[arrow_vec(ORIGIN, 0.9 * np.array([np.cos(a), np.sin(a), 0]), color=ACC, sw=4)
                             for a in ang]).move_to(np.array([0, -0.4, 0]))
        why = T("edges of a sum = edges of the pieces, sorted by angle:\n6 edges of length 1, turning by 60°",
                size=22, color=INK).to_edge(DOWN, buff=0.5)
        err = T("both hexagons agree to 10⁻¹⁵", size=22, color=GOOD).next_to(why, UP, buff=0.2)
        self.say("hx_why")
        self.play(LaggedStart(*[GrowArrow(e) for e in edge_vecs], lag_ratio=0.15), FadeIn(why), run_time=1.6)
        self.hold(2.5)
        self.play(FadeIn(err), run_time=0.5)
        self.sync()

        # the two clouds
        self.play(FadeOut(VGroup(edge_vecs, why, err, segs, tri, mtri)), run_time=0.6)
        imgL = scatter_image(d["X_lin"], cL, sc, color=LIN, half_extent=1.05, dot=3, alpha=0.4)
        imgR = scatter_image(d["X_blk"], cR, sc, color=TILE_B, half_extent=1.05, dot=3, alpha=0.4)
        nL = T("4,000 sparse linear codes", size=22, color=LIN).move_to(p3(cL + np.array([0, -2.1])))
        nR = T("4,000 codes near archetypes", size=22, color=TILE_B).move_to(p3(cR + np.array([0, -2.1])))
        self.say("hx_clouds")
        self.play(FadeIn(imgL), FadeIn(nL), run_time=1.2)
        self.sync()
        self.say("hx_clouds2")
        self.play(FadeIn(imgR), FadeIn(nR), run_time=1.2)
        self.sync()
        lesson = T("Same set, different joint distribution of the codes", size=30, color=ACC, weight=BOLD)
        lesson.to_edge(DOWN, buff=0.35)
        self.say("hx_lesson")
        self.play(FadeOut(tL), FadeOut(tR), FadeIn(lesson), run_time=0.8)
        self.end()
