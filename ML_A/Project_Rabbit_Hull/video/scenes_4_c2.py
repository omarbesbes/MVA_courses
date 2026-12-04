"""Part 4 of "Box or Simplex?": contribution 2, what the attention argument shows (S15-S17)."""

from common import *

R4 = load_json("r4_attention_anatomy.json")["trained"]


def chapter(scene, number, title, sub, key):
    card_ = scene.chapter_card(f"Contribution {number}", title, sub, key=key)
    scene.hold(4.0)
    scene.play(FadeOut(card_), run_time=0.6)


def boxed(mob, **kw):
    return VGroup(card(mob, **kw), mob)


def mini_picture(seed, side=1.4, n=6, noise=0.12):
    """A small 'image': a grid of coloured squares."""
    rng = np.random.default_rng(seed)
    base = rng.uniform(0.25, 0.75, 3) if noise < 0.3 else np.full(3, 0.5)
    g = VGroup()
    s = side / n
    for i in range(n):
        for j in range(n):
            c = np.clip(base + rng.normal(0, noise, 3), 0, 1)
            sq = Square(s, stroke_width=0, fill_opacity=1, fill_color=ManimColor.from_rgb(c))
            sq.move_to(np.array([(j - (n - 1) / 2) * s, ((n - 1) / 2 - i) * s, 0]))
            g.add(sq)
    return VGroup(g, Square(side, color=MUTED, stroke_width=1.5))


def value_hull(seed, center, scale=1.0, n=10, color=MINK):
    rng = np.random.default_rng(seed)
    pts = rng.normal(0, 0.55, (n, 2)) * scale
    pts[:, 0] *= rng.uniform(0.8, 1.4)
    dots = VGroup(*[Dot(p3(center + p), radius=0.06, color=INK) for p in pts])
    hull = poly(center + hull2d(pts), color=color, fill=0.2)
    return pts, VGroup(hull, dots)


def stacked_bar(parts, width=8.0, height=0.6, colors=(MINK, LIN), labels=("attention", "MLP"), size=24):
    """A horizontal bar split into parts (fractions summing to ~1), labelled inside."""
    g = VGroup()
    x = 0.0
    for f, c, lab in zip(parts, colors, labels):
        r = Rectangle(width=width * f, height=height, stroke_width=0, fill_color=c, fill_opacity=0.85)
        r.move_to(np.array([x + width * f / 2, 0, 0]))
        t = T(f"{lab}  {round(100 * f)}%", size=size, color=BG, weight=BOLD).move_to(r)
        g.add(VGroup(r, t))
        x += width * f
    g.move_to(ORIGIN)
    return g


# ================================================================== S15
class S15_Attention(RScene):
    def construct(self):
        chapter(self, 2, "What the attention argument shows", "four observations", "at_intro")
        head = self.section("C2", "The attention argument, recalled")
        c1, c2 = np.array([-3.6, -0.2]), np.array([1.2, -0.2])
        _, h1 = value_hull(3, c1, color=MINK)
        _, h2 = value_hull(5, c2, color=TILE_B)
        o1 = Dot(p3(c1 + np.array([0.1, 0.05])), color=ACC, radius=0.1)
        o2 = Dot(p3(c2 + np.array([-0.1, 0.1])), color=ACC, radius=0.1)
        plus = M("+", size=60).move_to(p3((c1 + c2) / 2))
        lab1 = T("head 1: output inside\nthe hull of its values", size=22, color=MINK).next_to(h1, DOWN, buff=0.3)
        lab2 = T("head 2", size=22, color=TILE_B).next_to(h2, DOWN, buff=0.3)
        res = T("layer output: in their\nMinkowski sum", size=24, color=ACC).to_edge(RIGHT, buff=0.8).shift(0.2 * DOWN)
        self.play(FadeIn(head), FadeIn(h1), run_time=0.8)
        self.play(FadeIn(o1, scale=1.5), FadeIn(lab1), run_time=0.6)
        self.play(FadeIn(plus), FadeIn(h2), FadeIn(o2), FadeIn(lab2), run_time=0.8)
        self.play(FadeIn(res), run_time=0.6)
        self.sync()

        # four observations
        self.play(FadeOut(VGroup(h1, h2, o1, o2, plus, lab1, lab2, res)), run_time=0.5)
        ok = tag("the mathematics is right", color=GOOD).move_to(2.2 * UP)
        obs = bullets(["1 · the polytopes are rebuilt for every image",
                       "2 · can the outputs fill the polytope?",
                       "3 · a token is not an attention output",
                       "4 · are heads the tiles?"], size=28).next_to(ok, DOWN, buff=0.6)
        self.say("at_ok")
        self.play(FadeIn(ok), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(b, shift=0.1 * UP) for b in obs], lag_ratio=0.4), run_time=2.4)
        self.sync()

        # 1. rebuilt per image
        h1t = self.section("C2", "1 · Polytopes are rebuilt for every image")
        self.play(FadeOut(VGroup(ok, obs)), ReplacementTransform(head, h1t), run_time=0.6)
        pA, pB = mini_picture(11).move_to(np.array([-5.0, 1.6, 0])), mini_picture(23).move_to(np.array([0.0, 1.6, 0]))
        cA, cB = np.array([-5.0, -0.8]), np.array([0.0, -0.8])
        _, hA = value_hull(7, cA, color=MINK)
        _, hB = value_hull(9, cB, color=TILE_B)
        arA = Arrow(pA.get_bottom(), pA.get_bottom() + 0.7 * DOWN, buff=0.08, color=MUTED, stroke_width=3)
        arB = Arrow(pB.get_bottom(), pB.get_bottom() + 0.7 * DOWN, buff=0.08, color=MUTED, stroke_width=3)
        tA = T("image A: its values, its hull", size=22, color=MINK).move_to(np.array([-5.0, -2.3, 0]))
        tB = T("image B: new values, new hull", size=22, color=TILE_B).move_to(np.array([0.0, -2.3, 0]))
        self.say("at_rebuilt")
        self.play(FadeIn(pA), run_time=0.5)
        self.play(GrowArrow(arA), FadeIn(hA), FadeIn(tA), run_time=0.9)
        self.hold(1.5)
        self.play(FadeIn(pB), run_time=0.5)
        self.play(GrowArrow(arB), FadeIn(hB), FadeIn(tB), run_time=0.9)
        self.sync()

        rnd = para(["true for any network", "with attention:", "random weights,", "even pure noise as input"], size=26)
        rnd.to_edge(RIGHT, buff=0.4).shift(0.6 * UP)
        need = T("the hypothesis needs more: a fixed dictionary of archetypes, shared by all images",
                 size=24, color=ACC).to_edge(DOWN, buff=0.35)
        self.say("at_random")
        self.play(FadeIn(rnd), run_time=0.7)
        self.play(Transform(pB[0], mini_picture(99, n=12, noise=0.35)[0].move_to(pB[0])), run_time=1.0)
        self.hold(3.0)
        self.play(FadeIn(need), run_time=0.7)
        self.sync()

        # 2. can outputs fill the polytope?
        h2t = self.section("C2", "2 · Can the outputs fill the polytope?")
        self.play(FadeOut(VGroup(pA, pB, hA, hB, arA, arB, tA, tB, rnd, need)), ReplacementTransform(h1t, h2t),
                  run_time=0.6)
        lemma = para(["paper's lemma: the outputs fill the polytope", "if the scores can take any pattern over 261 tokens"],
                     size=26).move_to(2.2 * UP)
        K = Rectangle(width=1.0, height=3.4, color=MINK, fill_opacity=0.15)
        q = Rectangle(width=0.3, height=1.0, color=LIN, fill_opacity=0.3)
        sc = Rectangle(width=0.3, height=3.4, color=ACC, fill_opacity=0.25)
        eq_ = M("=", size=48)
        prod = VGroup(sc, eq_, K, q).arrange(RIGHT, buff=0.6).move_to(np.array([-3.4, -1.0, 0]))
        kl = M(r"K:\ 261 \times 64", size=30, color=MINK).next_to(K, DOWN, buff=0.2)
        ql = M(r"q:\ 64", size=30, color=LIN).next_to(q, DOWN, buff=0.2)
        sl = T("261 scores", size=24, color=ACC).next_to(sc, DOWN, buff=0.2)
        kn = T("keys of the\n261 tokens", size=20, color=MUTED).next_to(K, UP, buff=0.15)
        qn = T("one query", size=20, color=MUTED).next_to(q, UP, buff=0.15)
        self.say("at_fill")
        self.play(FadeIn(lemma), run_time=0.8)
        self.hold(2.0)
        self.play(FadeIn(prod), FadeIn(kl), FadeIn(ql), FadeIn(sl), FadeIn(kn), FadeIn(qn), run_time=1.0)
        self.sync()

        fam = para(["261 scores, made from 64 numbers:", "patterns from a 64-dimensional family",
                    "(65 with the shift softmax ignores)"], size=24).move_to(np.array([3.2, 0.2, 0]))
        fam[2].set_color(MUTED)
        meas = VGroup(T("measured, every head of the last block:", size=22, color=MUTED),
                      M(r"\mathrm{rank}\,K = 64", size=36, color=MINK),
                      M(r"\text{needed: } 261", size=36, color=BAD)).arrange(DOWN, buff=0.2)
        meas.next_to(fam, DOWN, buff=0.5)
        self.say("at_rank")
        self.play(FadeIn(fam[0]), run_time=0.5)
        self.play(FadeIn(fam[1]), run_time=0.5)
        self.play(FadeIn(fam[2]), run_time=0.5)
        self.hold(5.0)
        self.play(FadeIn(meas[0]), FadeIn(meas[1]), run_time=0.7)
        self.hold(3.0)
        self.play(FadeIn(meas[2]), run_time=0.6)
        self.sync()

        one = T("one query per token  →  only 261 points of each polytope per image", size=26, color=ACC)
        one.to_edge(DOWN, buff=0.4)
        self.say("at_one")
        self.play(FadeIn(one), run_time=0.7)
        self.sync()

        # spread attention
        h3t = self.section("C2", "Attention is spread out")
        self.play(FadeOut(VGroup(lemma, prod, kl, ql, sl, kn, qn, fam, meas, one)), ReplacementTransform(h2t, h3t),
                  run_time=0.6)
        cS = np.array([-4.2, 0.8])
        pts, hS = value_hull(4, cS, scale=1.5, n=9, color=MINK)
        hv = hull2d(pts)
        corner = Dot(p3(cS + hv[0]), color=ACC, radius=0.11)
        cent = Dot(p3(cS + pts.mean(0)), color=ACC, radius=0.11)
        ct = T("sharp attention:\na corner", size=22, color=ACC).next_to(hS, DOWN, buff=0.3)
        bt = T("spread attention:\nnear the centre", size=22, color=ACC).next_to(hS, DOWN, buff=0.3)
        # number line of effective tokens
        line = NumberLine(x_range=[0, 261, 50], length=7.0, include_numbers=True, font_size=22, color=MUTED)
        line.move_to(np.array([2.6, 0.9, 0]))
        lt = T("effective number of attended tokens, last block (one dot per head)", size=20, color=MUTED)
        lt.next_to(line, UP, buff=0.35)
        eff = R4["iv_attention"]["mean_exp_entropy"][11]
        hd = VGroup(*[Dot(line.n2p(v), radius=0.08, color=MINK) for v in eff])
        rng_t = T("33 to 78 tokens, out of 261", size=26, color=MINK).next_to(line, DOWN, buff=0.6)
        self.say("at_spread")
        self.play(FadeIn(hS), run_time=0.6)
        self.play(FadeIn(corner, scale=1.5), FadeIn(ct), run_time=0.6)
        self.hold(3.5)
        self.play(Create(line), FadeIn(lt), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(h, scale=2) for h in hd], lag_ratio=0.08), run_time=1.2)
        self.play(FadeIn(rng_t), ReplacementTransform(corner, cent), ReplacementTransform(ct, bt), run_time=0.8)
        self.sync()

        spec = R4["iv_attention"]["special_tokens_mass"][11]
        base = np.array([-1.0, -3.3, 0])
        bw, bh = 0.42, 4.0
        bars = VGroup(*[Rectangle(width=bw * 0.8, height=max(bh * v, 0.02), stroke_width=0, fill_color=LIN,
                                  fill_opacity=0.85).move_to(base + np.array([i * bw, bh * v / 2, 0]))
                        for i, v in enumerate(spec)])
        uni = DashedLine(base + np.array([-0.3, bh * 0.0192, 0]), base + np.array([12 * bw, bh * 0.0192, 0]),
                         color=ACC, stroke_width=3)
        ut = T("2%: their share of the tokens", size=20, color=ACC).next_to(uni, LEFT, buff=0.15)
        st = T("attention on the 5 special tokens,\nper head: 10% to 49%", size=22, color=LIN)
        st.next_to(bars, UP, buff=0.25).align_to(bars, LEFT)
        self.say("at_special")
        self.play(FadeOut(VGroup(rng_t)), run_time=0.3)
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.06), FadeIn(st), run_time=1.2)
        self.play(Create(uni), FadeIn(ut), run_time=0.7)
        self.end()


# ================================================================== S16
class S16_Residual(RScene):
    def construct(self):
        head = self.section("C2", "3 · A token is not an attention output")
        y = 0.9
        x0, x1 = -6.2, 5.4
        stream = Arrow(np.array([x0, y, 0]), np.array([x1 + 0.9, y, 0]), color=MUTED, stroke_width=5, buff=0)
        e_t = T("token entering\nblock 1", size=20, color=MUTED).next_to(stream.get_start(), DOWN, buff=0.25)
        e_t.align_to(stream.get_start(), LEFT)
        f_t = T("before the final\nnormalisation", size=20, color=MUTED).next_to(stream.get_end(), DOWN, buff=0.25)
        f_t.shift(0.5 * LEFT)
        blocks = VGroup()
        for l in range(12):
            x = x0 + 0.9 + l * 0.88
            a = Arrow(np.array([x, y + 1.0, 0]), np.array([x, y + 0.08, 0]), color=MINK, stroke_width=4, buff=0,
                      max_tip_length_to_length_ratio=0.3)
            m = Arrow(np.array([x + 0.32, y + 1.0, 0]), np.array([x + 0.32, y + 0.08, 0]), color=LIN, stroke_width=4,
                      buff=0, max_tip_length_to_length_ratio=0.3)
            n = T(str(l + 1), size=18, color=MUTED).move_to(np.array([x + 0.16, y + 1.25, 0]))
            blocks.add(VGroup(a, m, n))
        leg = VGroup(T("attention update", size=20, color=MINK), T("MLP update", size=20, color=LIN))
        leg.arrange(RIGHT, buff=0.6).move_to(np.array([0, y + 1.75, 0]))
        form = VGroup(M(r"x \;=\; e \;+", size=44), M(r"\sum_{\ell=1}^{12} a_\ell", size=44), M("+", size=44),
                      M(r"\sum_{\ell=1}^{12} m_\ell", size=44)).arrange(RIGHT, buff=0.2)
        form.move_to(np.array([0, -1.6, 0]))
        self.say("rs_third")
        self.play(FadeIn(head), GrowArrow(stream), FadeIn(e_t), run_time=0.9)
        self.play(LaggedStart(*[FadeIn(b, shift=0.2 * DOWN) for b in blocks], lag_ratio=0.1), FadeIn(leg),
                  FadeIn(f_t), run_time=1.8)
        self.play(Write(form), run_time=1.3)
        self.sync()

        cov = T("covered by the convexity argument", size=22, color=MINK)
        nc = T("not covered: not weighted averages", size=22, color=LIN)
        VGroup(cov, nc).arrange(RIGHT, buff=1.0).next_to(form, DOWN, buff=0.5)
        self.say("rs_mlp")
        self.play(form[1].animate.set_color(MINK), FadeIn(cov), run_time=0.8)
        self.play(form[3].animate.set_color(LIN), FadeIn(nc), run_time=0.8)
        self.sync()

        # share of a term along the token
        self.play(FadeOut(VGroup(stream, e_t, f_t, blocks, leg, cov, nc)), form.animate.scale(0.75).to_edge(UP, buff=1.1),
                  run_time=0.7)
        O = np.array([-5.6, -2.2, 0])
        av, mv = np.array([3.2, 1.6, 0]), np.array([2.4, -0.9, 0])
        xv = av + mv
        xa = arrow_vec(O, O + xv, color=INK, sw=6)
        aa = arrow_vec(O, O + av, color=MINK, sw=5)
        ma = arrow_vec(O + av, O + xv, color=LIN, sw=5)
        u = xv / np.linalg.norm(xv)
        pa = O + np.dot(av, u) * u
        proj = DashedLine(O + av, pa, color=MUTED, stroke_width=2)
        segA = Line(O, pa, color=MINK, stroke_width=10).shift(0.18 * np.array([u[1], -u[0], 0]))
        segM = Line(pa, O + xv, color=LIN, stroke_width=10).shift(0.18 * np.array([u[1], -u[0], 0]))
        xl = M("x", size=36).next_to(O + xv, RIGHT, buff=0.12)
        sf = VGroup(M(r"\text{share of a term} \;=\; \frac{\text{its length along } x}{\text{length of } x}", size=34),
                    M(r"\text{shares add up to } 1", size=34, color=ACC)).arrange(DOWN, buff=0.35)
        sf.to_edge(RIGHT, buff=0.5).shift(0.6 * DOWN)
        idt = T("identity checked on the model: error ~ 10⁻⁷ (relative)", size=20, color=GOOD)
        idt.next_to(form, DOWN, buff=0.2)
        self.say("rs_share")
        self.play(FadeIn(idt), run_time=0.6)
        self.play(GrowArrow(xa), FadeIn(xl), run_time=0.7)
        self.play(GrowArrow(aa), GrowArrow(ma), run_time=0.9)
        self.play(Create(proj), FadeIn(segA), FadeIn(segM), run_time=0.9)
        self.play(FadeIn(sf[0]), run_time=0.7)
        self.hold(1.5)
        self.play(FadeIn(sf[1]), run_time=0.5)
        self.sync()

        # the measured shares
        self.play(FadeOut(VGroup(xa, aa, ma, proj, segA, segM, xl, sf, idt)), run_time=0.6)
        dec = R4["ii_decomposition"]
        raw, cen = dec["raw"]["pooled"], dec["centred_within_image"]["pooled"]
        b1 = stacked_bar([raw["f_attn"], raw["f_mlp"]]).move_to(np.array([0.9, 0.6, 0]))
        l1 = T("tokens as they are", size=24).next_to(b1, LEFT, buff=0.4)
        self.say("rs_raw")
        self.play(FadeIn(l1), LaggedStart(*[GrowFromEdge(p, LEFT) for p in b1], lag_ratio=0.5), run_time=1.2)
        self.sync()
        b2 = stacked_bar([cen["f_attn"], cen["f_mlp"]]).next_to(b1, DOWN, buff=0.9).align_to(b1, LEFT)
        l2 = T("minus the image's\nmean token", size=24).next_to(b2, LEFT, buff=0.4)
        self.say("rs_centred")
        self.hold(4.0)
        self.play(FadeIn(l2), LaggedStart(*[GrowFromEdge(p, LEFT) for p in b2], lag_ratio=0.5), run_time=1.2)
        self.sync()

        # per block: the last block carries most
        self.play(FadeOut(VGroup(b1, b2, l1, l2)), run_time=0.5)
        per = [a + m for a, m in zip(raw["f_attn_per_layer"], raw["f_mlp_per_layer"])]
        perc = [a + m for a, m in zip(cen["f_attn_per_layer"], cen["f_mlp_per_layer"])]
        base = np.array([-5.2, -3.2, 0])
        bw, bh = 0.5, 3.2
        bars = VGroup()
        for i, (v, w) in enumerate(zip(per, perc)):
            x = base + np.array([i * bw * 2.1, 0, 0])
            bars.add(VGroup(
                Rectangle(width=bw * 0.9, height=max(bh * v, 0.02), stroke_width=0, fill_color=INK, fill_opacity=0.8)
                .move_to(x + np.array([0, bh * max(v, 0.005) / 2, 0])),
                Rectangle(width=bw * 0.9, height=max(bh * w, 0.02), stroke_width=0, fill_color=ACC, fill_opacity=0.8)
                .move_to(x + np.array([bw, bh * max(w, 0.005) / 2, 0])),
                T(str(i + 1), size=18, color=MUTED).move_to(x + np.array([bw / 2, -0.25, 0]))))
        lg = VGroup(T("share of the token", size=20, color=INK), T("share of its within-image part", size=20, color=ACC))
        lg.arrange(DOWN, buff=0.12, aligned_edge=LEFT).move_to(np.array([-2.6, -0.2, 0]))
        bl = T("block", size=20, color=MUTED).next_to(bars, DOWN, buff=0.45)
        big = VGroup(T("last block: 82%", size=26, color=INK, weight=BOLD),
                     T("(70% of the within-image part)", size=22, color=ACC)).arrange(DOWN, buff=0.12)
        big.next_to(bars[-1], LEFT, buff=0.3).shift(0.9 * UP)
        mm = T("more than half of the within-image structure:\nfrom maps that are not weighted averages", size=24,
               color=LIN).move_to(np.array([0, 1.1, 0]))
        self.say("rs_meaning")
        self.play(FadeIn(mm), run_time=0.8)
        self.hold(3.0)
        self.play(LaggedStart(*[FadeIn(b, shift=0.1 * UP) for b in bars], lag_ratio=0.06), FadeIn(lg), FadeIn(bl),
                  run_time=1.4)
        self.play(FadeIn(big), run_time=0.6)
        self.sync()

        cav = tag("an accounting, not a causal claim", color=MUTED).to_edge(RIGHT, buff=0.4).shift(2.1 * UP)
        self.say("rs_caveat")
        self.play(FadeIn(cav), run_time=0.6)
        self.sync()

        # 4. heads as tiles?
        h4 = self.section("C2", "4 · Are heads the tiles?")
        self.play(FadeOut(VGroup(bars, lg, bl, big, mm, cav, form)), ReplacementTransform(head, h4), run_time=0.6)
        part = R4["vi_heads_per_token"]["participation"]
        ax = Axes(x_range=[0, 12.6, 1], y_range=[0, 12, 2], x_length=7.2, y_length=4.0, tips=False,
                  axis_config={"color": MUTED, "font_size": 22},
                  x_axis_config={"numbers_to_include": list(range(1, 13))},
                  y_axis_config={"numbers_to_include": list(range(0, 13, 2))})
        ax.move_to(np.array([-2.0, -0.3, 0]))
        xl_ = T("block", size=20, color=MUTED).next_to(ax.x_axis, RIGHT, buff=0.2)
        yl_ = T("heads used per token\n(effective number)", size=20, color=MUTED).next_to(ax.y_axis, UP, buff=0.2)
        yl_.shift(0.6 * RIGHT)
        top = DashedLine(ax.c2p(0, 12), ax.c2p(12.6, 12), color=BAD, stroke_width=2)
        topl = T("all 12 heads", size=20, color=BAD).next_to(top, RIGHT, buff=0.1)
        pb = VGroup(*[Rectangle(width=0.45, height=ax.c2p(0, v)[1] - ax.c2p(0, 0)[1], stroke_width=0,
                                fill_color=MINK, fill_opacity=0.8).move_to(ax.c2p(i + 1, v / 2))
                      for i, v in enumerate(part)])
        note = para(["from block 5 on: every head", "contributes to every token"], size=22, color=INK)
        note.to_edge(RIGHT, buff=0.4).shift(0.3 * DOWN)
        concl = T("tiles = heads  →  almost every tile always active; the hypothesis asks for few", size=24,
                  color=ACC).to_edge(DOWN, buff=0.25)
        self.say("rs_heads")
        self.play(Create(ax), FadeIn(xl_), FadeIn(yl_), Create(top), FadeIn(topl), run_time=1.0)
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in pb], lag_ratio=0.08), run_time=1.4)
        self.play(FadeIn(note), run_time=0.6)
        self.hold(4.0)
        self.play(FadeIn(concl), run_time=0.6)
        self.end()


# ================================================================== S17
class S17_LayerNorm(RScene):
    def construct(self):
        head = self.section("C2", "The last step: layer normalisation")
        boxes = VGroup(
            boxed(T("residual stream\n(the 25 terms)", size=24), color=MUTED),
            boxed(T("layer normalisation", size=26, color=ACC), color=ACC),
            boxed(T("the tokens analysed\n(standard output)", size=24), color=MUTED)).arrange(RIGHT, buff=1.0)
        boxes.move_to(0.6 * UP)
        arrs = VGroup(Arrow(boxes[0].get_right(), boxes[1].get_left(), buff=0.1, color=MUTED),
                      Arrow(boxes[1].get_right(), boxes[2].get_left(), buff=0.1, color=MUTED))
        fn = T("paper, footnote 5: a guess at an “ellipsoidal” geometry  →  we make it exact", size=24,
               color=MUTED).next_to(boxes, DOWN, buff=0.8)
        self.say("ln_intro")
        self.play(FadeIn(head), FadeIn(boxes[0]), run_time=0.6)
        self.play(GrowArrow(arrs[0]), FadeIn(boxes[1]), GrowArrow(arrs[1]), FadeIn(boxes[2]), run_time=1.2)
        self.hold(4.0)
        self.play(FadeIn(fn), run_time=0.6)
        self.sync()

        # three steps
        self.play(FadeOut(VGroup(boxes, arrs, fn)), run_time=0.5)
        s1 = VGroup(T("1 · centre", size=28, color=ACC), M(r"x - \mu", size=40))
        s2 = VGroup(T("2 · scale", size=28, color=ACC), M(r"u = \frac{x - \mu}{\sigma}", size=40))
        s3 = VGroup(T("3 · stretch & shift", size=28, color=ACC), M(r"\gamma \odot u + \beta", size=40))
        for s in (s1, s2, s3):
            s.arrange(DOWN, buff=0.3)
        steps = VGroup(s1, s2, s3).arrange(RIGHT, buff=1.4).move_to(1.2 * UP)
        n1 = T("μ: mean of its numbers", size=20, color=MUTED).next_to(s1, DOWN, buff=0.3)
        n2 = T("σ: their standard deviation", size=20, color=MUTED).next_to(s2, DOWN, buff=0.3)
        n3 = T("γ, β: fixed, learned,\none per coordinate", size=20, color=MUTED).next_to(s3, DOWN, buff=0.3)
        self.say("ln_steps")
        self.play(FadeIn(s1), FadeIn(n1), run_time=0.7)
        self.hold(2.0)
        self.play(FadeIn(s2), FadeIn(n2), run_time=0.7)
        self.hold(3.5)
        self.play(FadeIn(s3), FadeIn(n3), run_time=0.7)
        self.sync()

        # worked example
        ex = VGroup(M(r"x = (1,\ 2,\ 6)", size=38),
                    M(r"\mu = 3", size=38),
                    M(r"x - \mu = (-2,\ -1,\ 3)", size=38),
                    M(r"\sigma = \sqrt{14/3} \approx 2.16", size=38),
                    M(r"u = (-0.926,\ -0.463,\ 1.389)", size=38, color=ACC)).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        ex.move_to(np.array([-2.6, -1.9, 0]))
        self.play(VGroup(steps, n1, n2, n3).animate.scale(0.7).to_edge(UP, buff=1.0), run_time=0.6)
        ex.next_to(steps, DOWN, buff=0.5).to_edge(LEFT, buff=1.0)
        self.say("ln_example")
        for i, m in enumerate(ex):
            self.play(FadeIn(m, shift=0.1 * RIGHT), run_time=0.5)
            self.hold([1.2, 1.2, 1.8, 3.2, 1.0][i])
        self.sync()
        cons = VGroup(M(r"u_1 + u_2 + u_3 = 0", size=38, color=MINK),
                      M(r"u_1^2 + u_2^2 + u_3^2 = 3", size=38, color=TILE_C)).arrange(DOWN, buff=0.4)
        cons.next_to(ex, RIGHT, buff=1.2)
        cn = VGroup(T("we removed the mean", size=20, color=MUTED), T("we divided by σ", size=20, color=MUTED))
        cn[0].next_to(cons[0], DOWN, buff=0.1)
        cn[1].next_to(cons[1], DOWN, buff=0.1)
        self.say("ln_constraints")
        self.play(FadeIn(cons[0]), FadeIn(cn[0]), run_time=0.7)
        self.hold(2.0)
        self.play(FadeIn(cons[1]), FadeIn(cn[1]), run_time=0.7)
        self.sync()

        # plane + sphere = circle
        self.play(FadeOut(VGroup(steps, n1, n2, n3, ex, cn)), cons.animate.scale(0.8).to_corner(UR, buff=0.6).shift(0.5 * DOWN),
                  run_time=0.7)
        C = np.array([-2.5, -0.6, 0])
        R = 2.1
        sphere = Circle(radius=R, color=TILE_C, stroke_width=2, fill_opacity=0.06).move_to(C)
        sph_eq = DashedVMobject(Ellipse(width=2 * R, height=0.6 * R, color=TILE_C, stroke_width=1.5).move_to(C),
                                num_dashes=40)
        plane = Polygon(C + np.array([-3.4, -0.9, 0]), C + np.array([2.2, -1.5, 0]), C + np.array([3.4, 0.9, 0]),
                        C + np.array([-2.2, 1.5, 0]), color=MINK, fill_opacity=0.12, stroke_width=2)
        circ = Ellipse(width=2 * R, height=1.0 * R, color=ACC, stroke_width=5).rotate(0.18).move_to(C)
        ptheta = 2.2
        upt = Dot(circ.point_from_proportion(ptheta / TAU), color=ACC, radius=0.1)
        tp = T("sum zero: a plane", size=24, color=MINK)
        ts = T("fixed squared distance\nto the origin: a sphere", size=24, color=TILE_C)
        tc = T("both: a circle", size=26, color=ACC, weight=BOLD)
        txt = VGroup(tp, ts, tc).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to(np.array([3.6, -1.2, 0]))
        self.say("ln_circle")
        self.play(FadeIn(plane), FadeIn(tp), run_time=0.9)
        self.hold(2.0)
        self.play(FadeIn(sphere), Create(sph_eq), FadeIn(ts), run_time=0.9)
        self.hold(2.5)
        self.play(Create(circ), FadeIn(tc), run_time=1.0)
        self.play(FadeIn(upt, scale=1.5), run_time=0.4)
        self.sync()

        dbl = VGroup(M(r"(1,2,6) \mapsto u", size=32), M(r"(2,4,12) \mapsto u", size=32)).arrange(DOWN, buff=0.2)
        dbl.next_to(txt, DOWN, buff=0.4)
        dbl.align_to(txt, LEFT)
        self.say("ln_scale")
        self.play(FadeIn(dbl[0]), run_time=0.5)
        self.play(FadeIn(dbl[1]), Indicate(upt), run_time=0.8)
        self.sync()

        # stretch: circle -> ellipse, in the plane
        self.play(FadeOut(VGroup(sphere, sph_eq, plane, circ, upt, txt, dbl, cons)), run_time=0.6)
        c0 = np.array([-3.2, -0.5, 0])
        flat = Circle(radius=1.5, color=ACC, stroke_width=5).move_to(c0)
        lab_c = T("the circle of all u", size=24, color=ACC).next_to(flat, DOWN, buff=0.3)
        el = Ellipse(width=6.0, height=1.6, color=ACC, stroke_width=5).rotate(0.25).move_to(np.array([1.0, 0.0, 0]))
        lab_e = T("γ ⊙ u + β: an ellipse", size=24, color=ACC).next_to(el, DOWN, buff=0.4)
        d768 = T("in 768 dimensions: the surface of an ellipsoid", size=28, weight=BOLD).to_edge(DOWN, buff=0.6)
        self.say("ln_ellipse")
        self.play(Create(flat), FadeIn(lab_c), run_time=0.8)
        self.play(Transform(flat, el), Transform(lab_c, lab_e), run_time=2.0)
        self.hold(1.5)
        self.play(FadeIn(d768), run_time=0.6)
        self.sync()

        ms = bullets(["256,000 tokens of DINOv2: the two constraints hold to 1 part in 10 million",
                      "stretch factors γ from 0.19 to 14.9; none is zero",
                      "the ellipsoid is real, and very elongated"], size=24)
        ms.to_edge(UP, buff=1.2)
        self.say("ln_measured")
        self.play(FadeOut(d768), FadeIn(ms[0]), run_time=0.7)
        self.hold(3.0)
        self.play(FadeIn(ms[1]), run_time=0.6)
        self.hold(2.5)
        self.play(FadeIn(ms[2]), run_time=0.6)
        self.sync()

        # chord: midpoint strictly inside
        self.play(FadeOut(VGroup(flat, lab_c, ms)), run_time=0.6)
        cc = np.array([-3.4, -0.4, 0])
        circle2 = Circle(radius=1.9, color=ACC, stroke_width=4).move_to(cc)
        A_ = cc + 1.9 * np.array([np.cos(2.4), np.sin(2.4), 0])
        B_ = cc + 1.9 * np.array([np.cos(0.5), np.sin(0.5), 0])
        ch = Line(A_, B_, color=WHITE, stroke_width=4)
        mid = Dot((A_ + B_) / 2, color=BAD, radius=0.1)
        dA, dB = Dot(A_, radius=0.09), Dot(B_, radius=0.09)
        cht = T("midpoint: strictly inside\nno segment lies on a circle", size=24).next_to(circle2, DOWN, buff=0.3)
        Mx = np.array([[1.7, 0.5, 0], [0.0, 0.55, 0], [0, 0, 1]])
        grp2 = VGroup(circle2, ch, mid, dA, dB).copy()
        self.say("ln_chord")
        self.play(Create(circle2), FadeIn(dA), FadeIn(dB), run_time=0.8)
        self.play(Create(ch), run_time=0.6)
        self.play(FadeIn(mid, scale=1.5), FadeIn(cht), run_time=0.6)
        self.hold(3.0)
        grp2.apply_matrix(Mx).move_to(np.array([3.4, -0.2, 0]))
        et = T("stretch: segments stay segments,\nthe circle becomes the ellipse", size=24).next_to(grp2, DOWN, buff=0.5)
        self.play(TransformFromCopy(VGroup(circle2, ch, mid, dA, dB), grp2), FadeIn(et), run_time=1.6)
        self.sync()

        # proof
        self.play(FadeOut(VGroup(circle2, ch, mid, dA, dB, cht, grp2, et)), run_time=0.6)
        pf = VGroup(
            M(r"\text{Suppose } \mathcal X = \mathcal P_1 \oplus \dots \oplus \mathcal P_m, \quad p \ne p' \in \mathcal P_1",
              size=34),
            M(r"\text{fix } q_2 \in \mathcal P_2,\ \dots,\ q_m \in \mathcal P_m", size=34),
            M(r"\big((1-t)\,p + t\,p'\big) + q_2 + \dots + q_m \;\in\; \mathcal X \quad \text{for all } t \in [0,1]",
              size=34, color=ACC),
            T("→ a whole segment inside the set", size=24, color=ACC)).arrange(DOWN, buff=0.35)
        pf.move_to(0.8 * UP)
        self.say("ln_proof")
        self.play(FadeIn(pf[0]), run_time=0.8)
        self.hold(2.0)
        self.play(FadeIn(pf[1]), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(pf[2]), FadeIn(pf[3]), run_time=0.8)
        self.sync()
        contra = T("but the set lies on the ellipsoid, which contains no segment:  contradiction", size=26,
                   color=BAD).next_to(pf, DOWN, buff=0.6)
        self.say("ln_proof2")
        self.play(FadeIn(contra), run_time=0.7)
        self.sync()

        prop = boxed(VGroup(T("Proposition", size=28, color=ACC, weight=BOLD),
                           T("After layer normalisation, the set of tokens cannot be a Minkowski sum", size=26),
                           T("unless every tile is a single point", size=26),
                           T("(neither the full sum, nor the union version)", size=22, color=MUTED))
                    .arrange(DOWN, buff=0.2), color=ACC, buff=0.4)
        prop.move_to(0.3 * DOWN)
        self.say("ln_prop")
        self.play(FadeOut(VGroup(pf, contra)), run_time=0.5)
        self.play(FadeIn(prop, scale=0.95), run_time=0.8)
        self.sync()

        # depth of the midpoint
        self.play(FadeOut(prop), run_time=0.5)
        cd = np.array([-3.6, -3.5, 0])
        Rd = 4.2
        th = np.deg2rad(56)
        arc = Arc(radius=Rd, start_angle=PI / 2 - th / 2 - 0.25, angle=th + 0.5, color=ACC, stroke_width=4,
                  arc_center=cd)
        P1 = cd + Rd * np.array([np.cos(PI / 2 + th / 2), np.sin(PI / 2 + th / 2), 0])
        P2 = cd + Rd * np.array([np.cos(PI / 2 - th / 2), np.sin(PI / 2 - th / 2), 0])
        r1, r2 = DashedLine(cd, P1, color=MUTED), DashedLine(cd, P2, color=MUTED)
        ang = Angle(Line(cd, P2), Line(cd, P1), radius=0.7, color=MUTED)
        angl = M(r"56^\circ", size=30, color=MUTED).next_to(ang, UP, buff=0.1)
        chd = Line(P1, P2, color=WHITE, stroke_width=4)
        midp = (P1 + P2) / 2
        top = cd + Rd * UP
        depth = DoubleArrow(midp, top, buff=0, color=BAD, stroke_width=4, tip_length=0.15)
        half = BraceBetweenPoints(midp, P2, direction=DOWN, color=MUTED)
        hl = T("half chord", size=20, color=MUTED).next_to(half, DOWN, buff=0.1)
        dt = VGroup(T("two tokens of one image:\n~56° apart, seen from the centre", size=22),
                    T("sphere: the midpoint sinks by\n25% of the half chord", size=22, color=TILE_C),
                    T("the real, elongated ellipsoid:\nonly ~10%", size=22, color=BAD)).arrange(DOWN, buff=0.35,
                                                                                            aligned_edge=LEFT)
        dt.to_edge(RIGHT, buff=0.5).shift(0.6 * DOWN)
        self.say("ln_depth")
        self.play(Create(arc), Create(r1), Create(r2), Create(ang), FadeIn(angl), FadeIn(dt[0]), run_time=1.0)
        self.play(Create(chd), run_time=0.6)
        self.hold(1.0)
        self.play(GrowFromCenter(depth), FadeIn(half), FadeIn(hl), FadeIn(dt[1]), run_time=0.8)
        self.hold(2.0)
        self.play(FadeIn(dt[2]), run_time=0.6)
        self.sync()

        # scope
        self.play(FadeOut(VGroup(arc, r1, r2, ang, angl, chd, depth, half, hl, dt)), run_time=0.6)
        exc = VGroup(T("excluded", size=28, color=BAD, weight=BOLD),
                     T("the exact claim about the set,\nafter the final normalisation", size=24)).arrange(DOWN, buff=0.25)
        stand = VGroup(T("still standing", size=28, color=GOOD, weight=BOLD),
                       bullets(["each token: a weighted combination of archetypes",
                                "earlier layers",
                                "an approximation, where the ellipsoid looks flat"], size=22)).arrange(DOWN, buff=0.25)
        cols = VGroup(exc, stand).arrange(RIGHT, buff=1.2, aligned_edge=UP).move_to(0.4 * UP)
        lin = T("the linear picture meets the same wall: on an ellipsoid, a token cannot simply be doubled",
                size=22, color=MUTED).to_edge(DOWN, buff=0.5)
        self.say("ln_scope")
        self.play(FadeIn(exc), run_time=0.7)
        self.sync()
        self.say("ln_scope2")
        self.play(FadeIn(stand[0]), run_time=0.5)
        for b in stand[1]:
            self.play(FadeIn(b, shift=0.1 * UP), run_time=0.5)
            self.hold(2.2)
        self.play(FadeIn(lin), run_time=0.6)
        self.end()
