"""Part 1 of the Lecture 4 film, scenes S00 to S06: the transport problem and the discrete dual.
Every number on screen comes from data/l4.json (data/compute.py), through l4lib."""

from l4lib import *

SH_COL_P = np.array(D["sh_col_P"])


def bill_terms(f, g, size=30):
    """'0.5·1 + 0.3·3 + ... = 4.4' as a list of Text pieces (for building term by term)."""
    parts = [f"{num(A[i])}·{num(f[i])}" for i in range(3)] + [f"{num(B[j])}·{num(g[j])}" for j in range(3)]
    return parts


# ================================================================== S00
class S00_Intro(RScene):
    def construct(self):
        sup = T("Optimal Transport for Machine Learning  ·  Lecture 4", size=28, color=MUTED)
        t1 = T("Duality", size=72, weight=BOLD)
        sub = T("only school mathematics is assumed", size=26, color=MUTED)
        title = VGroup(sup, t1, sub).arrange(DOWN, buff=0.35)
        self.say("intro_hello")
        self.play(FadeIn(sup), run_time=0.8)
        self.play(FadeIn(t1, shift=0.2 * UP), run_time=1.0)
        self.hold(1.5)
        self.play(FadeIn(sub), run_time=0.6)
        self.sync()

        cards = VGroup(
            boxed(para(["Handwritten notes", "of the lecture", "21 October 2026"], size=26), color=DIM),
            boxed(para(["Course book OT4ML", "Optimal Transport for", "Machine Learners, ch. 5–7"], size=26),
                  color=DIM),
            boxed(para(["Exercise sheet", "Wasserstein distances", "and duality"], size=26), color=DIM),
        ).arrange(RIGHT, buff=0.5).shift(0.5 * DOWN)
        for c in cards:
            c[1][0].set_color(ACC)
        self.say("intro_source")
        self.play(FadeOut(sup), FadeOut(sub), t1.animate.scale(0.6).to_edge(UP, buff=0.6), run_time=0.9)
        for c in cards:
            self.play(FadeIn(c, shift=0.1 * UP), run_time=0.6)
            self.hold(1.2)
        self.sync()

        sh = Shipping(xw=-2.2, xs=1.6)
        routes = sh.all_routes(opacity=0.35)
        arrows = sh.plan_arrows(P_OPT)
        cost = T(f"cost {num(D['sh_cost_opt'])}", size=34, color=PLAN, weight=BOLD).move_to([4.6, 0, 0])
        self.say("intro_problem")
        self.play(FadeOut(cards), FadeOut(t1), run_time=0.6)
        self.play(FadeIn(sh.W), FadeIn(sh.wa), run_time=0.7)
        self.play(FadeIn(sh.S), FadeIn(sh.sb), run_time=0.7)
        self.hold(1.0)
        self.play(FadeIn(routes), LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.2), run_time=1.6)
        self.play(FadeIn(cost, shift=0.1 * LEFT), run_time=0.6)
        self.sync()

        q = T("?", size=90, color=ACC, weight=BOLD).next_to(cost, DOWN, buff=0.3)
        cap = T("is it really the cheapest plan?", size=30, color=ACC).to_edge(DOWN, buff=0.6)
        self.say("intro_question")
        self.play(FadeIn(q, scale=0.6), run_time=0.6)
        self.play(FadeIn(cap), run_time=0.6)
        self.sync()

        ft = sh.f_tags(["?", "?", "?"], prefix=True)
        gt = sh.g_tags(["?", "?", "?"], prefix=True)
        ft = VGroup(*[T(f"f{i + 1}", size=26, color=SRC).next_to(sh.wa[i], LEFT, buff=0.3) for i in range(3)])
        gt = VGroup(*[T(f"g{j + 1}", size=26, color=TGT).next_to(sh.sb[j], RIGHT, buff=0.3) for j in range(3)])
        cap2 = T("a second problem, about prices: the dual problem", size=30).to_edge(DOWN, buff=0.6)
        pot = tag("best prices = potentials", PHI, size=26).move_to([0.0, 2.7, 0])
        self.say("intro_answer")
        self.play(FadeOut(q), FadeOut(cap), FadeOut(cost), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(t, shift=0.1 * RIGHT) for t in ft], lag_ratio=0.2),
                  LaggedStart(*[FadeIn(t, shift=0.1 * LEFT) for t in gt], lag_ratio=0.2), run_time=1.2)
        self.play(FadeIn(cap2), run_time=0.6)
        self.hold(2.0)
        self.play(FadeIn(pot, shift=0.1 * UP), run_time=0.6)
        self.sync()

        labels = ["Brenier's theorem:\noptimal maps", "fast algorithms", "the W1 distance",
                  "training generative\nnetworks (GANs)"]
        why = VGroup(*[boxed(T(s, size=26, line_spacing=0.9), color=PHI) for s in labels])
        why.arrange_in_grid(2, 2, buff=(0.6, 0.5)).move_to(0.2 * DOWN)
        self.say("intro_why")
        self.play(FadeOut(VGroup(sh, routes, arrows, ft, gt, cap2)), pot.animate.to_edge(UP, buff=0.7),
                  run_time=0.8)
        self.hold(0.8)
        for w in why:
            self.play(FadeIn(w, shift=0.1 * UP), run_time=0.5)
            self.hold(1.0)
        self.sync()

        p1 = boxed(para(["Part 1", "prices that certify a plan"], size=32), color=PLAN)
        p2 = boxed(para(["Part 2", "what duality gives"], size=32), color=PHI)
        for c in (p1, p2):
            c[1][0].set_color(ACC)
        parts = VGroup(p1, p2).arrange(RIGHT, buff=1.0)
        self.say("intro_parts")
        self.play(FadeOut(why), FadeOut(pot), run_time=0.6)
        self.play(FadeIn(p1, shift=0.1 * UP), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(p2, shift=0.1 * UP), run_time=0.6)
        self.sync()

        plan = bullets(["1  The transport problem, recalled",
                        "2  Prices: the dual problem, on a shipping example",
                        "3  Duality for distributions",
                        "4  The best answer to a price list: the c-transform"], size=30)
        head = T("Part 1", size=34, color=ACC, weight=BOLD).next_to(plan, UP, buff=0.5).align_to(plan, LEFT)
        self.play(FadeOut(parts), run_time=0.5)
        self.reveal("intro_plan1", [head] + list(plan))
        self.end()


# ================================================================== S01
class S01_Transport(RScene):
    def construct(self):
        head = chapter_card(self, 1, "The transport problem, recalled", "tp_title",
                            header=("1.1", "Warehouses, shops and a plan"))
        sh = Shipping()

        # supplies
        self.say("tp_supply")
        self.play(LaggedStart(*[FadeIn(w) for w in sh.W], lag_ratio=0.25), run_time=1.0)
        self.play(LaggedStart(*[FadeIn(t) for t in sh.wa], lag_ratio=0.25), run_time=1.0)
        va = M(r"a = (0.5,\ 0.3,\ 0.2)", size=38, color=SRC).move_to([3.4, 2.2, 0])
        vi = M(r"a_i,\quad i = 1, 2, 3", size=36, color=SRC).next_to(va, DOWN, buff=0.3)
        self.hold(1.5)
        self.play(FadeIn(va), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(vi), run_time=0.6)
        self.sync()

        # demands
        vb = M(r"b = (0.4,\ 0.4,\ 0.2)", size=38, color=TGT).next_to(vi, DOWN, buff=0.55)
        vj = M(r"b_j,\quad j = 1, 2, 3", size=36, color=TGT).next_to(vb, DOWN, buff=0.3)
        self.say("tp_demand")
        self.play(LaggedStart(*[FadeIn(s) for s in sh.S], lag_ratio=0.25),
                  LaggedStart(*[FadeIn(t) for t in sh.sb], lag_ratio=0.25), run_time=1.2)
        self.play(FadeIn(vb), run_time=0.6)
        self.hold(1.0)
        self.play(FadeIn(vj), run_time=0.6)
        self.sync()

        sa = M(r"0.5 + 0.3 + 0.2 = 1", size=34, color=SRC)
        sb = M(r"0.4 + 0.4 + 0.2 = 1", size=34, color=TGT)
        sums = VGroup(sa, sb).arrange(DOWN, buff=0.3).move_to([3.4, -1.6, 0])
        dd = tag("discrete distribution", ACC, size=24).next_to(sums, DOWN, buff=0.35)
        self.say("tp_sum")
        self.play(FadeIn(sa), run_time=0.5)
        self.play(FadeIn(sb), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(dd, shift=0.1 * UP), run_time=0.5)
        self.sync()

        # cost matrix
        routes = sh.all_routes(opacity=0.45)
        tc = Table3(C, center=[3.6, 1.0, 0], color=COST, title="cost per unit C_ij", title_color=COST)
        self.say("tp_cost")
        self.play(FadeOut(VGroup(va, vi, vb, vj, sums, dd)), run_time=0.5)
        self.play(Create(routes), run_time=1.0)
        self.play(FadeIn(tc), run_time=0.8)
        self.hold(max(self.dur("tp_cost") * 0.42 - 2.3, 0.3))
        rest = max(self.remaining() - 0.6, 3.0) / 3
        hl = None
        for i in range(3):
            box_ = SurroundingRectangle(VGroup(*[tc.E[i][j] for j in range(3)]), color=ACC, buff=0.18,
                                        stroke_width=3)
            rr = VGroup(*[sh.route(i, j, color=ACC, sw=4, opacity=1) for j in range(3)])
            new = VGroup(box_, rr)
            if hl is None:
                self.play(Create(box_), Create(rr), run_time=0.5)
            else:
                self.play(ReplacementTransform(hl, new), run_time=0.5)
            hl = new
            self.wait(max(rest - 0.5, 0.05))
        hl13 = hl

        # the plan table
        tp = Table3(None, center=[3.6, -1.75, 0], color=PLAN, cols=None)
        lab_p = M(r"P_{ij}", size=34, color=PLAN).next_to(tp.grid, LEFT, buff=0.75)
        lab_p2 = T("amount from i to j", size=22, color=PLAN).next_to(tp.grid, DOWN, buff=0.15)
        self.say("tp_plan")
        self.play(FadeOut(hl13), run_time=0.4)
        self.play(Create(tp.grid), FadeIn(tp.rlab), run_time=0.8)
        self.play(FadeIn(lab_p), FadeIn(lab_p2), run_time=0.6)
        self.sync()

        # rules
        rs = tp.row_sums(["= a1", "= a2", "= a3"], size=22)
        cs = tp.col_sums(["b1", "b2", "b3"], size=22)
        cs_eq = T("column sums =", size=22, color=TGT).next_to(cs, LEFT, buff=0.3)
        nonneg = M(r"P_{ij} \ge 0", size=32, color=PLAN).move_to([-2.7, -3.0, 0])
        self.say("tp_rules")
        self.play(FadeOut(lab_p2), run_time=0.3)
        self.hold(0.8)
        self.play(FadeIn(rs), run_time=0.6)
        self.hold(1.8)
        self.play(FadeIn(cs), FadeIn(cs_eq), run_time=0.6)
        self.hold(1.8)
        uab0 = T("these plans form the set U(a, b)", size=24, color=MUTED).next_to(nonneg, DOWN, buff=0.2)
        self.play(FadeIn(nonneg), run_time=0.5)
        self.hold(max(self.remaining() - 1.2, 0.3))
        self.play(FadeIn(uab0), run_time=0.5)
        self.sync()

        # total cost formula
        tot = M(r"\langle C, P\rangle = \sum_{i,j} C_{ij}\,P_{ij}", size=38).move_to([-2.7, -3.0, 0])
        one = VGroup(tc.frame_cell(0, 0), tp.frame_cell(0, 0))
        onel = T("one route: 4 × its amount", size=24, color=ACC).move_to([-2.7, -2.2, 0])
        self.say("tp_total")
        self.play(FadeOut(nonneg), FadeOut(uab0), run_time=0.3)
        self.play(Create(one), FadeIn(onel), run_time=0.6)
        upto(self, "tp_total", "We write it")
        self.play(Write(tot), run_time=1.2)
        self.hold(max(self.remaining() - 0.6, 0.3))
        self.play(FadeOut(one), FadeOut(onel), run_time=0.4)
        self.sync()

        # the plan
        ent, E = tp.new_entries(P_OPT, color=PLAN)
        arrows = sh.plan_arrows(P_OPT)
        rs2 = tp.row_sums(A, size=24)
        cs2 = tp.col_sums(B, size=24)
        self.say("tp_example")
        self.play(FadeOut(routes), run_time=0.4)
        order = [(0, 0), (0, 2), (1, 0), (1, 1), (2, 1)]
        arrow_of = {}
        k = 0
        for i in range(3):
            for j in range(3):
                if P_OPT[i][j] > 0:
                    arrow_of[(i, j)] = arrows[k]
                    k += 1
        step = max((self.dur("tp_example") - 3.0) / 5, 0.6)
        for (i, j) in order:
            self.play(GrowArrow(arrow_of[(i, j)]), FadeIn(E[i][j]), run_time=0.5)
            self.wait(max(step - 0.5, 0.05))
        zeros = VGroup(*[E[i][j] for i in range(3) for j in range(3) if P_OPT[i][j] == 0])
        self.play(FadeIn(zeros), Transform(rs, rs2), Transform(cs, cs2), FadeOut(cs_eq), run_time=0.7)
        self.sync()

        # its cost
        terms = ["0.3·4", "0.2·2", "0.1·6", "0.2·7", "0.2·4"]
        pieces = [T(t, size=30) for t in terms]
        line = VGroup()
        for n_, p in enumerate(pieces):
            line.add(p)
            if n_ < 4:
                line.add(T("+", size=30, color=MUTED))
        res = T(f"= {num(D['sh_P_cost'])}", size=32, color=PLAN, weight=BOLD)
        line.add(res)
        line.arrange(RIGHT, buff=0.15).move_to([-2.3, -3.0, 0])
        fit(line, 8.6)
        self.say("tp_example_cost")
        self.play(FadeOut(tot), run_time=0.3)
        step = max((self.dur("tp_example_cost") - 2.0) / 5, 0.5)
        for (i, j), n_ in zip(order, range(5)):
            fr = tp.frame_cell(i, j)
            grp = [line[2 * n_]] + ([line[2 * n_ + 1]] if n_ < 4 else [])
            self.play(FadeIn(VGroup(*grp)), Create(fr), run_time=0.4)
            self.play(FadeOut(fr), run_time=0.2)
            self.wait(max(step - 0.6, 0.05))
        self.play(FadeIn(res), run_time=0.5)
        self.sync()

        # linear program
        lp = M(r"\min_{P \in U(a,b)} \ \langle C, P\rangle", size=36).move_to([-4.3, 2.75, 0])
        lpt = tag("linear program", ACC, size=24).next_to(lp, RIGHT, buff=0.35)
        uab = T("U(a, b): all plans obeying the rules", size=22, color=MUTED).next_to(lp, DOWN, buff=0.2)
        uab.align_to(lp, LEFT)
        sol = T(f"solver: {num(D['sh_cost_opt'])}, with this plan", size=26, color=PLAN).next_to(uab, DOWN,
                                                                                                buff=0.2)
        sol.align_to(lp, LEFT)
        self.say("tp_lp")
        self.play(sh.animate.shift(1.0 * DOWN), arrows.animate.shift(1.0 * DOWN), FadeOut(line), run_time=0.6)
        self.play(Write(lp), run_time=1.0)
        self.play(FadeIn(lpt), FadeIn(uab), run_time=0.6)
        self.hold(max(self.remaining() - 3.0, 0.5))
        self.play(FadeIn(sol), run_time=0.6)
        self.sync()

        # certificate?
        ghosts = VGroup()
        rng = np.random.default_rng(3)
        for k in range(6):
            g = Table3(None, cw=0.36, ch=0.26, rows=None, cols=None, grid_color=PLAN)
            for i in range(3):
                for j in range(3):
                    g.add(g.fill_cell(i, j, PLAN, float(rng.uniform(0.05, 0.6))))
            g.move_to([-6.2 + 1.24 * k, 2.5, 0]).set_opacity(0.0)
            ghosts.add(g)
        cert = T("a certificate: no plan costs less than 4.4", size=28, color=ACC)
        fit(cert, 7.2).move_to([-2.7, -3.45, 0])
        self.say("tp_check")
        self.play(FadeOut(VGroup(lp, lpt, uab, sol)), run_time=0.4)
        self.play(LaggedStart(*[g.animate.set_opacity(0.35) for g in ghosts], lag_ratio=0.15), run_time=1.6)
        self.play(FadeIn(cert), run_time=0.6)
        self.sync()

        # recap
        frame, items, box = recap_box(["supplies a and demands b: discrete distributions",
                                       "plan P: rows add up to a, columns to b",
                                       "cost ⟨C, P⟩: amount × cost per unit, added up",
                                       "cheapest plan: a linear program",
                                       "question: how to certify it?"])
        box.move_to(ORIGIN)
        self.play(FadeOut(VGroup(sh, arrows, tc, tp, rs, cs, ent, lab_p, ghosts, cert)), run_time=0.6)
        self.play(FadeIn(frame), run_time=0.4)
        self.reveal("tp_recap", items)
        self.end()


# ================================================================== S02
class S02_Prices(RScene):
    def construct(self):
        head = chapter_card(self, 2, "Prices: the dual problem", "pr_title",
                            header=("2.1", "A shipping company's price list"))
        sh = Shipping()
        routes = sh.all_routes(opacity=0.35)
        self.add(sh, routes)
        ftag = VGroup(*[T(f"f{i + 1}", size=26, color=SRC).next_to(sh.wa[i], LEFT, buff=0.3) for i in range(3)])
        gtag = VGroup(*[T(f"g{j + 1}", size=26, color=TGT).next_to(sh.sb[j], RIGHT, buff=0.3) for j in range(3)])
        lf = T("loading price", size=22, color=SRC).next_to(ftag, UP, buff=0.35)
        lg = T("unloading price", size=22, color=TGT).next_to(gtag, UP, buff=0.35).shift(0.3 * RIGHT)
        self.say("pr_company")
        self.play(FadeIn(sh), FadeIn(routes), run_time=0.8)
        self.hold(2.5)
        self.play(LaggedStart(*[FadeIn(t, shift=0.1 * RIGHT) for t in ftag], lag_ratio=0.2), FadeIn(lf),
                  run_time=1.0)
        self.hold(1.5)
        self.play(LaggedStart(*[FadeIn(t, shift=0.1 * LEFT) for t in gtag], lag_ratio=0.2), FadeIn(lg),
                  run_time=1.0)
        self.sync()

        r12 = sh.route(0, 1, color=ACC, sw=5, opacity=1)
        rp = M(r"\text{route price } f_1 + g_2", size=34, color=ACC).move_to([3.6, 2.4, 0])
        self.say("pr_route")
        self.play(Create(r12), run_time=0.6)
        self.play(FadeIn(rp), run_time=0.6)
        self.sync()

        bill = M(r"\text{bill} = \sum_i f_i\,a_i \;+\; \sum_j g_j\,b_j", size=40).move_to([3.6, 1.0, 0])
        bill[0][5:12].set_color(SRC)
        bill[0][13:].set_color(TGT)
        bill2 = M(r"= \langle f, a\rangle + \langle g, b\rangle", size=36).next_to(bill, DOWN, buff=0.3)
        brk = T("brackets: add up the products, as in ⟨C, P⟩", size=22, color=MUTED).next_to(bill2, DOWN, buff=0.15)
        self.say("pr_bill")
        self.play(FadeOut(r12), FadeOut(rp), run_time=0.4)
        self.play(Write(bill), run_time=1.6)
        self.hold(max(self.remaining() - 2.0, 0.3))
        self.play(FadeIn(bill2), FadeIn(brk), run_time=0.6)
        self.sync()

        nop = T("no plan needed", size=28, color=ACC).next_to(bill2, DOWN, buff=0.4)
        self.say("pr_noplan")
        self.play(routes.animate.set_stroke(opacity=0.12), run_time=0.8)
        self.play(FadeOut(brk), FadeIn(nop), run_time=0.6)
        self.sync()

        rule = M(r"f_i + g_j \le C_{ij}\ \ \text{for every route } (i, j)", size=36).move_to([3.4, -1.3, 0])
        adm = tag("admissible", ACC, size=24).next_to(rule, DOWN, buff=0.3)
        self.say("pr_rule")
        self.play(FadeOut(nop), run_time=0.3)
        self.play(Write(rule), run_time=1.2)
        self.hold(max(self.remaining() - 2.0, 0.3))
        self.play(FadeIn(adm), run_time=0.5)
        self.sync()

        # the cheap price list, shown on the cost table
        tc = Table3(C, center=[3.6, 0.9, 0], color=COST, title="cost C", title_color=COST)
        rule_s = VGroup(rule, adm)
        f0 = sh.f_tags([0, 0, 0])
        g0 = sh.g_tags(D["sh_cheap_g"])
        self.say("pr_cheap")
        rule_c = T("admissible:  f_i + g_j ≤ C_ij", size=24, color=ACC).move_to([4.0, -2.7, 0])
        self.play(FadeOut(VGroup(bill, bill2)), ReplacementTransform(rule_s, rule_c), FadeOut(lf), FadeOut(lg),
                  run_time=0.7)
        rule_s = rule_c
        self.play(FadeIn(tc), run_time=0.6)
        self.play(*[Transform(ftag[i], f0[i]) for i in range(3)], run_time=0.7)
        self.hold(1.0)
        mins = VGroup(*[Circle(radius=0.3, color=TGT, stroke_width=3).move_to(tc.cell(i, j))
                        for j, i in enumerate(np.argmin(C, axis=0))])
        self.play(Create(mins), run_time=0.8)
        self.play(*[Transform(gtag[j], g0[j]) for j in range(3)], run_time=0.7)
        self.sync()

        cb = T(f"bill = 0.4·4 + 0.4·4 + 0.2·2 = {num(D['sh_cheap_bill'])}", size=28)
        fit(cb, 5.6).move_to([4.0, -1.4, 0])
        cb[-3:].set_color(ACC)
        self.say("pr_cheap_bill")
        self.play(FadeIn(cb), run_time=0.8)
        self.sync()

        # greedy prices
        fb = sh.f_tags(D["sh_bad_f"])
        gb = sh.g_tags(D["sh_g"])
        gr = T(f"bill = {num(D['sh_bad_bill'])}", size=30).move_to([4.0, -1.4, 0])
        bad = [(0, 0), (0, 2)]
        reds = VGroup(*[tc.fill_cell(i, j, BAD, 0.45) for i, j in bad])
        why = VGroup(T("W1 → S1:  2 + 3 = 5 > 4", size=24, color=BAD), T("W1 → S3:  2 + 1 = 3 > 2", size=24, color=BAD)) \
            .arrange(DOWN, buff=0.12, aligned_edge=LEFT).move_to([4.0, -2.05, 0])
        no = tag("not admissible", BAD, size=22).move_to([4.0, -2.68, 0])
        self.say("pr_greedy")
        self.play(FadeOut(mins), FadeOut(cb), run_time=0.4)
        self.play(*[Transform(ftag[i], fb[i]) for i in range(3)], *[Transform(gtag[j], gb[j]) for j in range(3)],
                  run_time=0.8)
        self.hold(1.5)
        self.play(FadeIn(gr), run_time=0.5)
        self.play(rule_s.animate.move_to([4.0, -3.3, 0]), run_time=0.4)
        self.hold(max(self.dur("pr_greedy") * 0.4 - 3.8, 0.3))
        r11 = sh.route(0, 0, color=BAD, sw=5, opacity=1)
        r13 = sh.route(0, 2, color=BAD, sw=5, opacity=1)
        self.play(FadeIn(reds[0]), Create(r11), FadeIn(why[0]), run_time=0.6)
        self.hold(max(self.dur("pr_greedy") * 0.25 - 0.6, 0.3))
        self.play(FadeIn(reds[1]), Create(r13), FadeIn(why[1]), run_time=0.6)
        self.hold(max(self.remaining() - 1.2, 0.3))
        self.play(FadeIn(no), run_time=0.5)
        self.sync()

        # the dual problem
        dual = M(r"\max_{(f, g)\ \text{admissible}} \ \langle f, a\rangle + \langle g, b\rangle", size=38)
        fit(dual, 5.6).move_to([4.0, -1.3, 0])
        dt = tag("dual problem", ACC, size=24).next_to(dual, DOWN, buff=0.25)
        cnt = T("6 unknowns (any sign), 9 rules", size=24, color=MUTED).next_to(dt, DOWN, buff=0.2)
        self.say("pr_dual")
        self.play(FadeOut(VGroup(gr, no, reds, r11, r13, why, rule_s)), run_time=0.5)
        self.play(Write(dual), run_time=1.2)
        self.play(FadeIn(dt), run_time=0.4)
        self.hold(1.5)
        self.play(FadeIn(cnt), run_time=0.4)
        self.sync()

        # better prices: route price / cost in each cell
        fo = sh.f_tags(F_OPT)
        go = sh.g_tags(G_OPT)
        billed = np.array(D["sh_billed"])
        twol = VGroup()
        for i in range(3):
            for j in range(3):
                twol.add(T(num(billed[i][j]), size=22, color=PLAN).move_to(tc.cell(i, j) + 0.2 * DOWN + 0.27 * RIGHT))
        leg = T("small green: route price f_i + g_j", size=22, color=PLAN).next_to(tc.grid, DOWN, buff=0.15)
        self.say("pr_best")
        self.play(FadeOut(VGroup(dual, dt, cnt)), run_time=0.4)
        self.play(*[Transform(ftag[i], fo[i]) for i in range(3)], *[Transform(gtag[j], go[j]) for j in range(3)],
                  run_time=0.8)
        self.hold(1.5)
        self.play(*[e.animate.shift(0.13 * UP + 0.2 * LEFT).scale(0.85) for e in tc.entries], run_time=0.5)
        self.play(LaggedStart(*[FadeIn(t) for t in twol], lag_ratio=0.08), FadeIn(leg), run_time=1.2)
        ok = tag("all ≤ cost: admissible", PLAN, size=22).move_to([4.0, -1.75, 0])
        self.hold(max(self.remaining() - 1.5, 0.3))
        self.play(FadeIn(ok), run_time=0.4)
        self.sync()

        bb = VGroup(T("bill = 0.5·1 + 0.3·3 + 0.2·0", size=26), T("+ 0.4·3 + 0.4·4 + 0.2·1", size=26)) \
            .arrange(DOWN, buff=0.1, aligned_edge=LEFT).move_to([4.0, -2.45, 0])
        eq = T(f"= {num(D['sh_bill'])}", size=34, color=ACC, weight=BOLD)
        same = T("= the cost of our plan?", size=26, color=ACC)
        VGroup(eq, same).arrange(RIGHT, buff=0.3).next_to(bb, DOWN, buff=0.2)
        self.say("pr_best_bill")
        self.play(FadeIn(bb), run_time=1.0)
        self.hold(max(self.remaining() - 4.0, 0.3))
        self.play(FadeIn(eq), run_time=0.5)
        pa = sh.plan_arrows(P_OPT)
        self.hold(1.0)
        self.play(FadeIn(same), LaggedStart(*[GrowArrow(a) for a in pa], lag_ratio=0.12), run_time=1.0)
        self.end(linger=1.5)


# ================================================================== S03
class S03_WeakDuality(RScene):
    def construct(self):
        head = self.section("2.2", "Weak duality: a bill never exceeds a cost")
        claim = T("for admissible prices and any plan P:   bill  ≤  cost of P", size=28).move_to(2.6 * UP)
        self.say("wd_claim")
        self.play(FadeIn(head), run_time=0.6)
        self.play(FadeIn(claim), run_time=0.8)
        self.sync()

        l1 = M(r"\text{bill} = \sum_i f_i\, a_i + \sum_j g_j\, b_j", size=36)
        l1b = M(r"= \sum_i f_i \Big(\sum_j P_{ij}\Big) + \sum_j g_j \Big(\sum_i P_{ij}\Big)", size=36)
        l2 = M(r"= \sum_{i,j} (f_i + g_j)\, P_{ij}", size=36)
        l3 = M(r"\le \sum_{i,j} C_{ij}\, P_{ij} = \text{cost of } P", size=36)
        chain = VGroup(l1, l1b, l2, l3).arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to([-0.6, -0.35, 0])
        for l in (l1b, l2, l3):
            l.shift(0.9 * RIGHT)
        self.say("wd_step1")
        self.play(Write(l1), run_time=1.0)
        self.hold(1.0)
        self.play(Write(l1b), run_time=1.4)
        self.caption("the rules of a plan: row i adds up to a_i, column j adds up to b_j", color=MUTED)
        n1 = VGroup()
        self.sync()

        self.say("wd_step2")
        self.play(Write(l2), run_time=1.2)
        self.sync()

        why = T("since  f_i + g_j ≤ C_ij  and  P_ij ≥ 0", size=24, color=ACC).next_to(l3, RIGHT, buff=0.4)
        fit(why, max(6.6 - why.get_left()[0], 2.0)) if why.get_right()[0] > 6.6 else None
        self.say("wd_step3")
        self.play(Write(l3[0][0]), run_time=0.4)
        self.play(FadeIn(why), run_time=0.6)
        self.hold(1.0)
        self.play(Write(l3[0][1:]), run_time=1.2)
        self.sync()

        self.say("wd_words")
        self.caption("paid route by route, never above the cost")
        cap = self.cap
        self.sync()

        # the same proof with numbers: the 4.6 plan and the best prices
        sh = Shipping()
        ftg, gtg = sh.f_tags(F_OPT), sh.g_tags(G_OPT)
        used = [(i, j) for i in range(3) for j in range(3) if SH_COL_P[i][j] > 1e-9]
        arr46 = sh.plan_arrows(SH_COL_P)
        tp46 = Table3(SH_COL_P, center=[3.8, 0.4, 0], color=PLAN, title="a plan that costs 4.6", title_color=PLAN)
        self.say("wd_example")
        self.play(FadeOut(VGroup(claim, l1, l1b, l2, l3, why, cap)), run_time=0.5)
        self.play(FadeIn(sh), FadeIn(tp46.grid), FadeIn(tp46.rlab), FadeIn(tp46.clab), FadeIn(tp46.title), run_time=0.7)
        step = max((self.dur("wd_example") * 0.8 - 1.2) / 5, 0.5)
        for k, (i, j) in enumerate(used):
            self.play(GrowArrow(arr46[k]), FadeIn(tp46.E[i][j]), run_time=0.45)
            self.wait(max(step - 0.45, 0.05))
        self.hold(max(self.remaining() - 1.0, 0.3))
        self.play(FadeIn(ftg), FadeIn(gtg), run_time=0.6)
        self.sync()

        cols = (1.95, 3.5, 4.6, 5.65)
        hdr = VGroup(T("route", size=22, color=MUTED).move_to([cols[0], 2.3, 0]),
                     T("billed", size=22, color=ACC).move_to([cols[1], 2.3, 0]),
                     T("cost", size=22, color=COST).move_to([cols[3], 2.3, 0]))
        billed = np.array(D["sh_billed"])
        rows = VGroup()
        for k, (i, j) in enumerate(used):
            y = 1.65 - 0.6 * k
            pr_, co_ = billed[i][j], C[i][j]
            rows.add(VGroup(T(f"W{i + 1} → S{j + 1}", size=24).move_to([cols[0], y, 0]),
                            T(f"{num(SH_COL_P[i][j])} × {num(pr_)}", size=24, color=ACC).move_to([cols[1], y, 0]),
                            T("<" if pr_ < co_ - 1e-9 else "≤", size=24, color=BAD if pr_ < co_ - 1e-9 else INK)
                            .move_to([cols[2], y, 0]),
                            T(f"{num(SH_COL_P[i][j])} × {num(co_)}", size=24, color=COST).move_to([cols[3], y, 0])))
        rows[-1][2].set_color(ACC)
        tot = VGroup(T(f"bill {num(D['sh_bill'])}", size=28, color=ACC, weight=BOLD).move_to([cols[1], -1.55, 0]),
                     T("≤", size=28).move_to([cols[2], -1.55, 0]),
                     T(f"cost {num(D['sh_col_cost'])}", size=28, color=PLAN, weight=BOLD).move_to([cols[3], -1.55, 0]))
        tline = Line([1.4, -1.15, 0], [6.8, -1.15, 0], color=DIM, stroke_width=2)
        gap = T("W3 → S3: 1 < 3, gap 0.1 × 2 = 0.2", size=24, color=ACC).move_to([3.9, -2.3, 0])
        fr33 = SurroundingRectangle(rows[-1], color=ACC, buff=0.08)
        self.say("wd_example2")
        self.play(FadeOut(tp46), FadeIn(hdr), run_time=0.6)
        self.hold(max(self.dur("wd_example2") * 0.18 - 0.6, 0.3))
        step = max((self.dur("wd_example2") * 0.42) / 5, 0.5)
        for k, (i, j) in enumerate(used):
            hl = sh.route(i, j, color=ACC, sw=7, opacity=1)
            self.play(FadeIn(rows[k]), Create(hl), run_time=0.4)
            self.play(FadeOut(hl), run_time=0.2)
            self.wait(max(step - 0.6, 0.05))
        self.play(Create(tline), FadeIn(tot), run_time=0.6)
        self.hold(max(self.remaining() - 2.6, 0.3))
        self.play(Create(fr33), FadeIn(gap), run_time=0.6)
        self.sync()
        wd_ex = VGroup(sh, ftg, gtg, arr46, hdr, rows, tline, tot, gap, fr33)

        # number line
        P = Plane(3.0, 5.2, 0, 1, -5.6, 5.6, -1.2, 0.8)
        nl = axis_line(P, 0, (3, 3.5, 4, 4.5, 5))
        bl = T("admissible bills", size=26, color=ACC).move_to(P.p(3.5, 0) + 1.3 * UP)
        cl = T("costs of plans", size=26, color=PLAN).move_to(P.p(4.85, 0) + 1.3 * UP)
        tick = lambda x, col: Line(P.p(x, 0) + 0.3 * DOWN, P.p(x, 0) + 0.3 * UP, color=col, stroke_width=5)
        t36 = VGroup(tick(D["sh_cheap_bill"], ACC), T("3.6", size=26, color=ACC).move_to(P.p(D["sh_cheap_bill"], 0) + 0.65 * UP))
        t46 = VGroup(tick(D["sh_col_cost"], PLAN), T("4.6", size=26, color=PLAN).move_to(P.p(D["sh_col_cost"], 0) + 0.65 * UP))
        q44 = VGroup(DashedLine(P.p(4.4, 0) + 0.45 * DOWN, P.p(4.4, 0) + 0.45 * UP, color=MUTED, stroke_width=3),
                     T("4.4 ?", size=26, color=MUTED).move_to(P.p(4.4, 0) + 1.0 * DOWN))
        self.say("wd_line")
        self.play(FadeOut(wd_ex), run_time=0.5)
        self.play(Create(nl), FadeIn(bl), FadeIn(cl), run_time=0.9)
        upto(self, "wd_line", "The cheap bill")
        self.play(FadeIn(q44), run_time=0.4)
        self.play(FadeIn(t36, shift=0.1 * DOWN), run_time=0.5)
        upto(self, "wd_line", "The plan we just used")
        self.play(FadeIn(t46, shift=0.1 * DOWN), run_time=0.5)
        self.sync()

        t44a = VGroup(tick(4.4, ACC), T("bill 4.4", size=26, color=ACC).move_to(P.p(4.4, 0) + 0.65 * UP + 0.55 * LEFT))
        t44b = T("plan 4.4", size=26, color=PLAN).move_to(P.p(4.4, 0) + 1.0 * DOWN + 0.2 * LEFT)
        left_zone = Rectangle(width=P.sx(4.4 - 3.0), height=0.18, stroke_width=0, fill_color=ACC,
                              fill_opacity=0.25).move_to(P.p(3.0, 0), aligned_edge=LEFT)
        right_zone = Rectangle(width=P.sx(5.2 - 4.4), height=0.18, stroke_width=0, fill_color=PLAN,
                               fill_opacity=0.25).move_to(P.p(4.4, 0), aligned_edge=LEFT)
        ct = tag("certificate of optimality", ACC, size=26).move_to(2.95 * DOWN)
        self.say("wd_certificate")
        self.play(FadeOut(q44), FadeIn(t44a), run_time=0.5)
        self.play(FadeIn(left_zone), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(t44b), FadeIn(right_zone), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(ct, shift=0.1 * UP), run_time=0.5)
        self.sync()

        chk = VGroup(T("✓  9 inequalities  f_i + g_j ≤ C_ij", size=24), T("✓  row and column sums; amounts ≥ 0", size=24),
                     T("✓  2 totals: bill and cost", size=24)).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        chk.move_to([-3.2, -2.75, 0])
        self.say("wd_check")
        self.play(ct.animate.move_to([3.9, -3.1, 0]), FadeIn(chk[0]), run_time=0.6)
        self.hold(1.0)
        self.play(FadeIn(chk[1]), run_time=0.5)
        self.hold(0.8)
        self.play(FadeIn(chk[2]), run_time=0.5)
        self.sync()

        wd = M(r"\max\ \text{bill} \ \le\ \min\ \text{cost}", size=44).move_to(2.4 * UP)
        wdt = tag("weak duality", ACC, size=26).next_to(wd, RIGHT, buff=0.4)
        self.say("wd_name")
        self.play(Write(wd), run_time=1.0)
        self.play(FadeIn(wdt), run_time=0.4)
        self.end()


# ================================================================== S04
class S04_StrongDuality(RScene):
    def construct(self):
        head = self.section("2.3", "Strong duality, and where the dual comes from")
        sd = M(r"\min_{P \in U(a,b)} \langle C, P\rangle \;=\; \max_{(f,g)\ \text{admissible}} "
               r"\langle f, a\rangle + \langle g, b\rangle", size=38).move_to(1.8 * UP)
        sdt = tag("strong duality · discrete Kantorovich duality (book, Proposition 5.2)", ACC, size=22)
        sdt.next_to(sd, DOWN, buff=0.35)
        self.say("sd_claim")
        self.play(FadeIn(head), run_time=0.6)
        self.play(Write(sd), run_time=1.6)
        self.hold(max(self.remaining() - 2.5, 0.3))
        self.play(FadeIn(sdt), run_time=0.5)
        self.sync()

        idea = T("replace each rule by a price for breaking it", size=32, color=ACC).move_to(0.0)
        self.say("sd_where")
        self.play(FadeOut(sdt), sd.animate.scale(0.7).to_edge(UP, buff=1.2), run_time=0.6)
        self.play(FadeIn(idea), run_time=0.6)
        self.sync()

        term = M(r"f_i\,\Big(a_i - \sum_j P_{ij}\Big)", size=40).move_to([-3.2, 0.6, 0])
        term[0][0:2].set_color(SRC)
        gap = T("gap of row i", size=22, color=MUTED).next_to(term, DOWN, buff=0.25)
        # penalty graph: max over f_i of f_i * gap
        G = Plane(-1, 1, 0, 1, 1.4, 5.8, -1.6, 1.4)
        ax = VGroup(Line(G.p(-1, 0), G.p(1, 0), color=DIM), Line(G.p(0, 0), G.p(0, 1), color=DIM))
        axl = T("gap", size=22, color=MUTED).next_to(G.p(1, 0), RIGHT, buff=0.1)
        ayl = T("max over f_i", size=22, color=MUTED).next_to(G.p(0, 1), UP, buff=0.1)
        dot0 = Dot(G.p(0, 0), color=PLAN, radius=0.09)
        zl = T("0", size=22, color=PLAN).next_to(dot0, DOWN, buff=0.12)
        upL = VGroup(*[Arrow(G.p(x, 0.05), G.p(x, 0.95), buff=0, color=BAD, stroke_width=4,
                             max_tip_length_to_length_ratio=0.12) for x in (-0.8, -0.5, -0.25, 0.25, 0.5, 0.8)])
        inf = T("+∞", size=26, color=BAD).next_to(G.p(0.6, 1), RIGHT, buff=0.1)
        self.say("sd_wall")
        self.play(FadeOut(idea), run_time=0.3)
        self.play(Write(term), FadeIn(gap), run_time=1.0)
        self.hold(max(self.dur("sd_wall") * 0.5 - 1.3, 0.3))
        self.play(Create(ax), FadeIn(axl), FadeIn(ayl), run_time=0.6)
        self.play(FadeIn(dot0), FadeIn(zl), run_time=0.4)
        self.hold(1.0)
        self.play(LaggedStart(*[GrowArrow(a) for a in upL], lag_ratio=0.1), FadeIn(inf), run_time=1.0)
        self.sync()

        w2 = VGroup(T("= 0  if P obeys the rules", size=28, color=PLAN),
                    T("= +∞  if it breaks one", size=28, color=BAD)).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        w2.move_to([-3.0, -2.5, 0])
        gcol = M(r"g_j\,\Big(b_j - \sum_i P_{ij}\Big)", size=36).move_to([-3.2, -0.75, 0])
        gcol[0][0:2].set_color(TGT)
        self.say("sd_wall2")
        self.play(FadeOut(gap), run_time=0.3)
        self.play(FadeIn(w2[0]), run_time=0.5)
        self.play(FadeIn(w2[1]), run_time=0.5)
        self.hold(max(self.remaining() - 2.0, 0.3))
        self.play(FadeIn(gcol), run_time=0.6)
        self.sync()

        lag = M(r"\min_{P \ge 0}\ \max_{f,\,g}\ \ \langle C, P\rangle + \sum_i f_i\Big(a_i - \sum_j P_{ij}\Big)"
                r" + \sum_j g_j\Big(b_j - \sum_i P_{ij}\Big)", size=34).move_to(1.5 * UP)
        fit(lag, 13.0)
        lagt = tag("the Lagrangian · f, g: Lagrange multipliers", ACC, size=22).next_to(lag, DOWN, buff=0.3)
        self.say("sd_lagrangian")
        self.play(FadeOut(VGroup(term, gcol, w2, G and ax, axl, ayl, dot0, zl, upL, inf)), run_time=0.5)
        self.play(Write(lag), run_time=2.0)
        self.hold(max(self.remaining() - 2.0, 0.3))
        self.play(FadeIn(lagt), run_time=0.5)
        self.sync()

        reg = M(r"= \langle f, a\rangle + \langle g, b\rangle \;+\; \sum_{i,j} P_{ij}\,"
                r"\big(C_{ij} - f_i - g_j\big)", size=36).next_to(lagt, DOWN, buff=0.45)
        br = Brace(reg[0][-12:], DOWN, color=COST)
        brl = T("slack", size=24, color=COST).next_to(br, DOWN, buff=0.1)
        t9 = Table3(None, center=[3.3, -2.75, 0], cw=1.2, ch=0.38, rows=None, cols=None, grid_color=COST)
        t9e = VGroup(*[M(rf"P_{{{i + 1}{j + 1}}}\cdot s_{{{i + 1}{j + 1}}}", size=24, color=COST).move_to(t9.cell(i, j))
                       for i in range(3) for j in range(3)])
        t9l = T("one term per route", size=22, color=COST).next_to(t9, UP, buff=0.12)
        billt = VGroup(T("the bill:", size=24, color=ACC), T("does not depend on P", size=22, color=ACC)) \
            .arrange(DOWN, buff=0.1).move_to([-3.4, -2.75, 0])
        plus = M(r"+", size=40).move_to([0.6, -2.75, 0])
        self.say("sd_regroup")
        self.play(Write(reg), run_time=1.6)
        upto(self, "sd_regroup", "plus a sum over routes")
        self.play(FadeIn(billt), FadeIn(plus), FadeIn(t9), FadeIn(t9l), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(e) for e in t9e], lag_ratio=0.1), run_time=1.0)
        upto(self, "sd_regroup", "the slack")
        self.play(GrowFromCenter(br), FadeIn(brl), run_time=0.6)
        self.sync()
        regt = VGroup(t9, t9e, t9l, billt, plus)

        sw = M(r"\max_{f,\,g}\ \min_{P \ge 0}\ \ \langle f, a\rangle + \langle g, b\rangle + \sum_{i,j} "
               r"P_{ij}\big(C_{ij} - f_i - g_j\big)", size=34).move_to(0.6 * UP)
        fit(sw, 13.0)
        easy = M(r"\max\,\min \ \le\ \min\,\max", size=36).next_to(sw, DOWN, buff=0.35)
        easyl = T("whoever chooses second can answer the first choice", size=24, color=MUTED).next_to(easy, DOWN, buff=0.15)
        self.say("sd_swap")
        self.play(FadeOut(VGroup(lag, lagt, reg, br, brl, regt)), FadeIn(sw), run_time=1.0)
        self.hold(max(self.dur("sd_swap") * 0.45 - 1.0, 0.3))
        self.play(FadeIn(easy), run_time=0.6)
        self.hold(max(self.remaining() - 2.0, 0.3))
        self.play(FadeIn(easyl), run_time=0.5)
        self.sync()

        # a 2 x 2 game: rows want small, columns want large
        vals = [[1, 4], [3, 2]]
        gc, cw_, ch_ = np.array([-2.2, -2.3, 0]), 1.0, 0.62
        cellp = lambda i, j: gc + np.array([(j - 0.5) * cw_, (0.5 - i) * ch_, 0])
        grid = VGroup(*[Rectangle(width=cw_, height=ch_, color=DIM, stroke_width=2).move_to(cellp(i, j))
                        for i in range(2) for j in range(2)])
        ents = VGroup(*[T(str(vals[i][j]), size=30).move_to(cellp(i, j)) for i in range(2) for j in range(2)])
        rlab = T("plans: want small", size=22, color=PLAN).next_to(grid, LEFT, buff=0.35)
        clab = T("prices: want large", size=22, color=INK).next_to(grid, UP, buff=0.15)
        rmax = VGroup(*[T(f"max {max(vals[i])}", size=24, color=INK).move_to(cellp(i, 1) + RIGHT * 1.15) for i in range(2)])
        cmin = VGroup(*[T(f"min {min(vals[0][j], vals[1][j])}", size=24, color=PLAN).move_to(cellp(1, j) + DOWN * 0.6)
                        for j in range(2)])
        rbox = SurroundingRectangle(rmax[1], color=ACC, buff=0.08)
        cbox = SurroundingRectangle(cmin[1], color=ACC, buff=0.08)
        r1 = T("plan first:  3", size=26, color=ACC).move_to([3.4, -1.9, 0])
        r2 = T("prices first:  2", size=26, color=ACC).move_to([3.4, -2.45, 0])
        r3 = T("choosing second helps", size=26, color=ACC, weight=BOLD).move_to([3.4, -3.1, 0])
        self.say("sd_game")
        self.play(FadeOut(easyl), FadeIn(grid), FadeIn(ents), FadeIn(rlab), FadeIn(clab), run_time=0.8)
        self.hold(max(self.dur("sd_game") * 0.3 - 0.8, 0.3))
        self.play(FadeIn(rmax), run_time=0.5)
        self.play(Create(rbox), FadeIn(r1), run_time=0.5)
        self.hold(max(self.dur("sd_game") * 0.33 - 1.0, 0.3))
        self.play(FadeIn(cmin), run_time=0.5)
        self.play(Create(cbox), FadeIn(r2), run_time=0.5)
        self.hold(max(self.remaining() - 1.0, 0.3))
        self.play(FadeIn(r3), run_time=0.5)
        self.sync()
        game = VGroup(grid, ents, rlab, clab, rmax, cmin, rbox, cbox, r1, r2, r3)

        ewd = T("= weak duality", size=26, color=ACC).next_to(easy, RIGHT, buff=0.35)
        swt = tag("for linear programs: equal (the deep part, proved in the book)", ACC, size=24)
        swt.move_to(1.6 * DOWN)
        self.say("sd_deep")
        self.play(FadeOut(game), run_time=0.6)
        upto(self, "sd_deep", "so this easy direction")
        self.play(FadeIn(ewd), run_time=0.5)
        upto(self, "sd_deep", "For linear programs")
        self.play(FadeIn(swt), run_time=0.6)
        self.sync()

        # inner minimum: one route, value P * slack for P >= 0
        def mini(cx, slope, col, lab, note):
            G = Plane(0, 1, -1, 1, cx - 1.7, cx + 1.7, -3.3, -0.9)
            ax = VGroup(Line(G.p(0, 0), G.p(1, 0), color=DIM), Line(G.p(0, -1), G.p(0, 1), color=DIM))
            pl = T("P", size=22, color=MUTED).next_to(G.p(1, 0), RIGHT, buff=0.1)
            vl = T("P · slack", size=22, color=MUTED).next_to(G.p(0, 1), LEFT, buff=0.1)
            ln = Line(G.p(0, 0), G.p(1, slope), color=col, stroke_width=4)
            hd = T(lab, size=24, color=col).next_to(G.p(0.5, 1), UP, buff=0.05)
            nt = T(note, size=22, color=col).next_to(G.p(1, slope), RIGHT if slope > 0 else DOWN, buff=0.1)
            return VGroup(ax, pl, vl, hd), ln, nt, G
        a1, l1_, n1_, G1 = mini(-3.4, -0.95, BAD, "slack < 0", "→ −∞")
        a2, l2_, n2_, G2 = mini(2.6, 0.7, COST, "slack ≥ 0", "")
        d0 = Dot(G2.p(0, 0), color=ACC, radius=0.09)
        d0l = T("best: P = 0, term = 0: the bill remains", size=22, color=ACC).next_to(G2.p(0.05, -0.55), RIGHT, buff=0.0)
        self.say("sd_inner")
        self.play(FadeOut(swt), FadeOut(ewd), FadeOut(easy), run_time=0.3)
        self.hold(max(self.dur("sd_inner") * 0.35 - 0.3, 0.3))
        self.play(FadeIn(a1), Create(l1_), FadeIn(n1_), run_time=0.8)
        self.hold(max(self.dur("sd_inner") * 0.25 - 0.8, 0.3))
        self.play(FadeIn(a2), Create(l2_), run_time=0.7)
        self.play(FadeIn(d0), FadeIn(d0l), run_time=0.5)
        self.sync()
        c1, c2 = VGroup(a1, l1_, n1_), VGroup(a2, l2_, d0, d0l)

        res = M(r"\max_{f_i + g_j \le C_{ij}} \ \langle f, a\rangle + \langle g, b\rangle \;=\; "
                r"\min_{P \in U(a,b)} \langle C, P\rangle", size=40).move_to(0.2 * DOWN)
        box = SurroundingRectangle(res, color=ACC, buff=0.25, corner_radius=0.1)
        self.say("sd_result")
        self.play(FadeOut(VGroup(sw, c1, c2, sd)), run_time=0.5)
        self.play(Write(res), run_time=1.4)
        self.play(Create(box), run_time=0.6)
        self.sync()

        pr = T("primal: plans", size=28, color=PLAN).next_to(box, DOWN, buff=0.45).align_to(box, RIGHT)
        du = T("dual: prices", size=28, color=ACC).next_to(box, DOWN, buff=0.45).align_to(box, LEFT)
        self.say("sd_names")
        self.play(FadeIn(du), FadeIn(pr), run_time=0.6)
        self.end()


# ================================================================== S05
class S05_Slackness(RScene):
    def construct(self):
        head = self.section("2.4", "Complementary slackness")
        q = M(r"(f_i + g_j)\,P_{ij} \ \le\ C_{ij}\,P_{ij}\quad\text{on every route}", size=38).move_to(1.6 * UP)
        self.say("cs_question")
        self.play(FadeIn(head), run_time=0.6)
        self.hold(max(self.dur("cs_question") * 0.5 - 0.6, 0.3))
        self.play(Write(q), run_time=1.2)
        self.sync()

        rule = M(r"P_{ij} > 0 \ \Longrightarrow\ f_i + g_j = C_{ij}", size=42).next_to(q, DOWN, buff=0.7)
        rt = tag("complementary slackness (book, Proposition 5.3)", ACC, size=22).next_to(rule, DOWN, buff=0.3)
        alt = T("each route: unused, or exact price", size=26, color=MUTED).next_to(rt, DOWN, buff=0.3)
        self.say("cs_rule")
        self.play(FadeIn(alt), run_time=0.6)
        self.hold(max(self.dur("cs_rule") * 0.45 - 0.6, 0.3))
        self.play(Write(rule), run_time=1.0)
        self.play(FadeIn(rt), run_time=0.4)
        self.sync()

        sh = Shipping()
        arrows = sh.plan_arrows(P_OPT)
        ftg, gtg = sh.f_tags(F_OPT), sh.g_tags(G_OPT)
        sdef = M(r"s_{ij} = C_{ij} - f_i - g_j \ \ge 0", size=34).move_to([3.6, 2.6, 0])
        slack = np.array(D["sh_slack"])
        ts = Table3(slack, center=[3.6, 0.2, 0], color=COST, title="slack s_ij", title_color=COST)
        self.say("cs_slack")
        self.play(FadeOut(VGroup(q, rule, rt, alt)), run_time=0.5)
        self.play(FadeIn(sh), FadeIn(ftg), FadeIn(gtg), run_time=0.8)
        self.play(Write(sdef), run_time=0.9)
        self.hold(max(self.remaining() - 2.0, 0.3))
        self.play(FadeIn(ts), run_time=0.7)
        self.sync()

        zeros = [(i, j) for i in range(3) for j in range(3) if abs(slack[i][j]) < 1e-9]
        fills = VGroup(*[ts.fill_cell(i, j, PLAN, 0.35) for i, j in zeros])
        ctag = tag("zero slack = contact", PLAN, size=22).next_to(ts.grid, DOWN, buff=0.3)
        usedc = [(i, j) for i in range(3) for j in range(3) if P_OPT[i][j] > 1e-9]
        amt = VGroup(*[T("×" + num(P_OPT[i][j]), size=20, color=PLAN).move_to(ts.cell(i, j) + 0.22 * DOWN + 0.27 * RIGHT)
                       for i, j in usedc])
        zfr = VGroup(*[ts.frame_cell(i, j, color=PLAN, sw=4) for i, j in zeros])
        self.say("cs_contact")
        self.play(Create(zfr), FadeIn(ctag), run_time=0.7)
        self.hold(max(self.dur("cs_contact") * 0.3 - 0.7, 0.3))
        self.play(*[ts.E[i][j].animate.shift(0.13 * UP + 0.2 * LEFT).scale(0.85) for i, j in usedc], run_time=0.4)
        self.play(FadeIn(amt), LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.15), run_time=1.2)
        self.hold(max(self.remaining() - 1.0, 0.3))
        self.play(FadeIn(fills), run_time=0.5)
        self.sync()

        pos = [(i, j) for i in range(3) for j in range(3) if slack[i][j] > 1e-9]
        m1 = T("used route  ⇒  price = cost", size=26, color=PLAN)
        m2 = T("company cheaper  ⇒  route empty", size=26, color=COST)
        mm = VGroup(m1, m2).arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to([3.6, -2.9, 0])
        pfr = VGroup(*[ts.frame_cell(i, j, color=COST, sw=4) for i, j in pos])
        self.say("cs_meaning")
        self.play(FadeOut(ctag), FadeIn(m1), Indicate(amt, color=PLAN, scale_factor=1.15), run_time=0.8)
        self.hold(max(self.dur("cs_meaning") * 0.5 - 0.8, 0.3))
        self.play(FadeIn(m2), FadeOut(zfr), Create(pfr), run_time=0.6)
        self.sync()

        # walk along the used routes
        blank_f = sh.f_tags(["?", "?", "?"])
        blank_g = sh.g_tags(["?", "?", "?"])
        cap = T("used routes: prices must be exact  ·  one price is free (f + s, g − s)", size=26,
                color=ACC).to_edge(DOWN, buff=0.4)
        self.say("cs_walk_intro")
        self.play(FadeOut(VGroup(ts, fills, amt, pfr, mm, sdef)), run_time=0.5)
        self.play(*[Transform(ftg[i], blank_f[i]) for i in range(3)],
                  *[Transform(gtg[j], blank_g[j]) for j in range(3)], FadeIn(cap), run_time=0.7)
        self.sync()

        steps = [("f", 0, 1, None, None), ("g", 0, 3, (0, 0), "4 − 1 = 3"), ("g", 2, 1, (0, 2), "2 − 1 = 1"),
                 ("f", 1, 3, (1, 0), "6 − 3 = 3"), ("g", 1, 4, (1, 1), "7 − 3 = 4"), ("f", 2, 0, (2, 1), "4 − 4 = 0")]
        tc = Table3(C, center=[3.6, 0.6, 0], color=COST, title="cost C", title_color=COST)
        calc = VGroup()
        self.say("cs_walk")
        self.play(FadeIn(tc), run_time=0.5)
        step = max((self.dur("cs_walk") - 1.2) / 6, 0.6)
        for kind, idx, val, route, txt in steps:
            t0 = self.renderer.time
            anims = []
            if kind == "f":
                new = T(f"f{idx + 1} = {val}", size=24, color=SRC).move_to(ftg[idx])
                anims.append(Transform(ftg[idx], new))
            else:
                new = T(f"g{idx + 1} = {val}", size=24, color=TGT).move_to(gtg[idx])
                anims.append(Transform(gtg[idx], new))
            if route is not None:
                hl = sh.route(*route, color=ACC, sw=6, opacity=1)
                fr = tc.frame_cell(*route)
                line = T(txt, size=24, color=ACC)
                calc.add(line)
                calc.arrange(DOWN, buff=0.12, aligned_edge=LEFT).move_to([3.4, -2.0, 0])
                anims += [Create(hl), Create(fr), FadeIn(line)]
                self.play(*anims, run_time=0.5)
                self.play(FadeOut(hl), FadeOut(fr), run_time=0.3)
            else:
                self.play(*anims, run_time=0.5)
            self.wait(max(step - (self.renderer.time - t0), 0.05))
        self.sync()

        unused = [(i, j) for i in range(3) for j in range(3) if P_OPT[i][j] == 0]
        sl = VGroup()
        for i, j in unused:
            sl.add(VGroup(T(f"slack {num(slack[i][j])}", size=20, color=COST), T("✓", size=20, color=ACC))
                   .arrange(RIGHT, buff=0.1).move_to(tc.cell(i, j) + 0.22 * DOWN))
        self.say("cs_walk_check")
        self.play(FadeOut(calc), *[tc.E[i][j].animate.shift(0.13 * UP).scale(0.85) for i, j in unused],
                  run_time=0.5)
        self.play(LaggedStart(*[FadeIn(s) for s in sl], lag_ratio=0.25), run_time=1.4)
        cert = tag("certified: bill = cost = 4.4", ACC, size=24).move_to([3.6, -2.2, 0])
        self.hold(max(self.remaining() - 1.5, 0.3))
        self.play(FadeIn(cert), run_time=0.5)
        self.sync()

        # the colleague's plan
        arrows_c = sh.plan_arrows(SH_COL_P)
        fc, gc = sh.f_tags(D["sh_col_f"]), sh.g_tags(D["sh_col_g"])
        tpc = Table3(SH_COL_P, center=[3.6, 0.6, 0], color=PLAN, title=f"the plan that costs {num(D['sh_col_cost'])}",
                     title_color=PLAN)
        blank_f2, blank_g2 = sh.f_tags(["?", "?", "?"]), sh.g_tags(["?", "?", "?"])
        self.say("cs_colleague")
        self.play(FadeOut(VGroup(tc, sl, cert, cap)), FadeOut(arrows), run_time=0.5)
        self.play(FadeIn(tpc), *[Transform(ftg[i], blank_f2[i]) for i in range(3)],
                  *[Transform(gtg[j], blank_g2[j]) for j in range(3)], run_time=0.8)
        self.hold(max(self.dur("cs_colleague") * 0.25 - 1.3, 0.3))
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows_c], lag_ratio=0.25), run_time=max(self.remaining() - 1.0, 1.2))
        self.sync()

        csteps = [("f", 0, 0, None, None), ("g", 0, 4, (0, 0), "4 − 0 = 4"), ("g", 2, 2, (0, 2), "2 − 0 = 2"),
                  ("f", 2, 1, (2, 2), "3 − 2 = 1"), ("g", 1, 3, (2, 1), "4 − 1 = 3"), ("f", 1, 4, (1, 1), "7 − 3 = 4")]
        calc2 = VGroup()
        self.say("cs_colleague_walk")
        step = max((self.dur("cs_colleague_walk") - 0.5) / 6, 0.5)
        for kind, idx, val, route, txt in csteps:
            t0 = self.renderer.time
            tg = ftg if kind == "f" else gtg
            new = T(f"{kind}{idx + 1} = {val}", size=24, color=SRC if kind == "f" else TGT).move_to(tg[idx])
            anims = [Transform(tg[idx], new)]
            if route is not None:
                hl = sh.route(*route, color=ACC, sw=6, opacity=1)
                line = T(txt + "   (cost − price)", size=22, color=ACC)
                calc2.add(line)
                calc2.arrange(DOWN, buff=0.1, aligned_edge=LEFT).move_to([3.6, -2.25, 0])
                self.play(*anims, Create(hl), FadeIn(line), run_time=0.45)
                self.play(FadeOut(hl), run_time=0.25)
            else:
                self.play(*anims, run_time=0.45)
            self.wait(max(step - (self.renderer.time - t0), 0.05))
        self.sync()

        csl = np.array(D["sh_col_slack"])
        tsc = Table3(csl, center=[3.6, 0.6, 0], color=COST, title="slack for these prices", title_color=COST)
        red = tsc.fill_cell(1, 0, BAD, 0.45)
        r21 = DashedLine(sh.pw(1), sh.ps(0), color=BAD, stroke_width=5, dash_length=0.12)
        why = T("route W2 → S1:  4 + 4 = 8 > 6", size=26, color=BAD).move_to([4.15, -1.6, 0])
        self.say("cs_violation")
        self.play(FadeOut(tpc), FadeOut(calc2), FadeIn(tsc), run_time=0.6)
        self.hold(max(self.dur("cs_violation") * 0.35 - 0.6, 0.3))
        self.play(FadeIn(red), Create(r21), FadeIn(why), run_time=0.7)
        nt = tag("not admissible: no certificate", BAD, size=22).next_to(why, DOWN, buff=0.25)
        b46 = T("their bill: 4.6 > 4.4, the cheapest cost", size=24, color=ACC).next_to(nt, DOWN, buff=0.25).set_x(3.7)
        upto(self, "cs_violation", "These prices are not admissible")
        self.play(FadeIn(nt), run_time=0.4)
        upto(self, "cs_violation", "Their bill is 4.6")
        self.play(FadeIn(b46), run_time=0.4)
        self.sync()

        # cycle, named route by route
        tpc2 = Table3(SH_COL_P, center=[3.6, 0.6, 0], color=PLAN, title="move ε around a cycle", title_color=ACC)
        cyc = [(1, 0, "+ε"), (0, 0, "−ε"), (0, 2, "+ε"), (2, 2, "−ε"), (2, 1, "+ε"), (1, 1, "−ε")]
        marks = [T(s_, size=20, color=ACC if s_[0] == "+" else PLAN).move_to(tpc2.cell(i, j) + 0.22 * DOWN + 0.28 * RIGHT)
                 for i, j, s_ in cyc]
        # the loop runs through the upper-left part of each cell, so that it never crosses a number
        off = np.array([-0.4, 0.23, 0])
        pts = [tpc2.cell(i, j) + off for i, j, _ in cyc] + [tpc2.cell(1, 0) + off]
        segs = [Line(pts[k], pts[k + 1], color=ACC, stroke_width=3) for k in range(6)]
        rts = [sh.route(i, j, color=ACC, sw=5, opacity=1) if s_[0] == "+" else
               DashedVMobject(sh.route(i, j, color=PLAN, sw=5, opacity=1), num_dashes=12) for i, j, s_ in cyc]
        self.say("cs_cycle")
        self.play(FadeOut(VGroup(tsc, red, why, nt, b46)), FadeIn(tpc2), run_time=0.6)
        upto(self, "cs_cycle", "Add epsilon from warehouse 2")
        step = max((self.remaining() - 2.5) / 6, 0.6)
        for k in range(6):
            t0 = self.renderer.time
            self.play(FadeIn(marks[k]), Create(rts[k]), Create(segs[k]), run_time=0.5)
            self.wait(max(step - (self.renderer.time - t0), 0.05))
        ticks = VGroup(tpc2.row_sums(["✓", "✓", "✓"], color=ACC), tpc2.col_sums(["✓", "✓", "✓"], color=ACC))
        self.play(FadeIn(ticks), run_time=0.5)
        self.sync()
        marks, loop = VGroup(*marks), VGroup(*segs, *rts, ticks)

        dc = M(r"\Delta\text{cost} = (6 - 4 + 2 - 3 + 4 - 7)\,\varepsilon = -2\,\varepsilon", size=34)
        fit(dc, 5.6).move_to([4.0, -1.55, 0])
        canc = VGroup(T("each f, g: once with +, once with −", size=22, color=MUTED),
                      T("slacks: −2, 0, 0, 0, 0, 0   →   Δcost = −2", size=22, color=MUTED)) \
            .arrange(DOWN, buff=0.1, aligned_edge=LEFT).next_to(dc, DOWN, buff=0.18)
        th = T(f"ε up to {num(D['sh_col_theta'])}:   4.6 − 0.2 = 4.4", size=28, color=ACC).next_to(canc, DOWN, buff=0.2)
        newP, E2 = tpc2.new_entries(P_OPT, color=PLAN)
        self.say("cs_cycle_cost")
        self.play(Write(dc), run_time=1.4)
        self.sync()

        s21 = tpc2.frame_cell(1, 0, color=BAD, sw=4)
        self.say("cs_cycle_why")
        self.play(FadeIn(canc[0]), run_time=0.5)
        self.hold(max(self.dur("cs_cycle_why") * 0.4 - 0.5, 0.3))
        self.play(FadeIn(canc[1]), run_time=0.5)
        self.hold(max(self.remaining() - 1.6, 0.3))
        self.play(Create(s21), run_time=0.5)
        self.sync()

        rem = VGroup(*[tpc2.frame_cell(i, j, color=ACC, sw=3) for i, j, s_ in cyc if s_[0] == "−"])
        self.say("cs_cycle_end")
        self.play(FadeOut(s21), Create(rem), run_time=0.6)
        self.hold(max(self.dur("cs_cycle_end") * 0.45 - 0.6, 0.3))
        self.play(FadeIn(th), run_time=0.5)
        self.play(FadeOut(VGroup(loop, marks, rem)), Transform(tpc2.entries, newP), FadeOut(arrows_c),
                  FadeIn(arrows), FadeOut(r21), run_time=1.0)
        self.sync()

        loop_t = VGroup(T("compute prices", size=24), T("→  find a negative slack", size=24),
                        T("→  move goods around a cycle", size=24), T("→  repeat", size=24)) \
            .arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        smp = VGroup(loop_t, tag("the simplex method", ACC, size=22)).arrange(DOWN, buff=0.25).move_to([3.6, -2.6, 0])
        self.say("cs_simplex")
        self.play(FadeOut(VGroup(dc, th, canc)), run_time=0.4)
        self.play(FadeIn(smp, shift=0.1 * UP), run_time=0.8)
        self.end()


# ================================================================== S06
class S06_Rates(RScene):
    def construct(self):
        head = self.section("2.5", "What prices mean")
        sh = Shipping(xw=-3.0, xs=1.6, y0=0.6, dy=1.3)
        ftg, gtg = sh.f_tags(F_OPT), sh.g_tags(G_OPT)
        self.say("ra_gauge")
        self.play(FadeIn(head), FadeIn(sh), FadeIn(ftg), FadeIn(gtg), run_time=0.8)
        pl = VGroup(*[T("+ s", size=26, color=ACC).next_to(ftg[i], LEFT, buff=0.15) for i in range(3)])
        mi = VGroup(*[T("− s", size=26, color=ACC).next_to(gtg[j], RIGHT, buff=0.15) for j in range(3)])
        self.hold(1.5)
        self.play(FadeIn(pl), run_time=0.5)
        self.hold(1.0)
        self.play(FadeIn(mi), run_time=0.5)
        rpt = M(r"(f_i + s) + (g_j - s) = f_i + g_j", size=34).move_to([0, -2.4, 0])
        bc = M(r"\text{bill change} = s\cdot 1 - s\cdot 1 = 0", size=34).next_to(rpt, DOWN, buff=0.25)
        r12g = sh.route(0, 1, color=ACC, sw=5, opacity=1)
        self.hold(1.0)
        self.play(FadeIn(rpt), Create(r12g), run_time=0.6)
        self.hold(max(self.remaining() - 2.5, 0.3))
        self.play(FadeIn(bc), run_time=0.6)
        self.sync()

        fl, gl = sh.f_tags(D["sh_f_lp"]), sh.g_tags(D["sh_g_lp"])
        note = T("solver's prices = ours − 1 at the warehouses, + 1 at the shops", size=26, color=MUTED)
        note.move_to([0, -2.6, 0])
        disc = tag("negative price = a discount", ACC, size=22).next_to(note, DOWN, buff=0.25)
        self.say("ra_gauge_ex")
        self.play(FadeOut(VGroup(pl, mi, rpt, bc, r12g)), run_time=0.4)
        self.play(*[Transform(ftg[i], fl[i]) for i in range(3)], *[Transform(gtg[j], gl[j]) for j in range(3)],
                  run_time=0.9)
        self.play(FadeIn(note), run_time=0.5)
        self.hold(max(self.remaining() - 1.5, 0.3))
        self.play(FadeIn(disc), run_time=0.4)
        self.sync()

        # marginal cost: move supply from W2 to W1
        at = M(r"a(t) = (0.5 + t,\ \ 0.3 - t,\ \ 0.2)", size=36, color=SRC).move_to([3.4, 2.2, 0])
        sh2 = Shipping(xw=-4.9, xs=-3.0, y0=0.3, dy=1.1, size=0.55)
        self.say("ra_rate")
        self.play(FadeOut(VGroup(note, disc, ftg, gtg, sh)), FadeIn(sh2), run_time=0.8)
        sh = sh2
        arr = CurvedArrow(sh.wa[1].get_left() + 0.1 * LEFT, sh.wa[0].get_left() + 0.1 * LEFT, angle=-PI / 2,
                          color=ACC, stroke_width=4)
        tl = T("t", size=26, color=ACC).next_to(arr, LEFT, buff=0.1)
        self.play(Create(arr), FadeIn(tl), run_time=0.6)
        self.play(FadeIn(at), run_time=0.6)
        self.sync()

        ts, Ls = np.array(D["sh_rate_t"]), np.array(D["sh_rate_L"])
        P = Plane(-0.5, 0.3, 4.0, 6.0, -1.4, 5.8, -2.6, 1.6)
        axes = plot_axes(P, xticks=(-0.4, -0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3), yticks=(4.2, 4.6, 5.0, 5.4, 5.8),
                         xlabel="t", ylabel="optimal cost")
        inmid = lambda t: -0.3 - 1e-9 <= t <= 0.1 + 1e-9
        dots = VGroup(*[Dot(P.p(t, L), radius=0.06, color=PLAN) for t, L in zip(ts, Ls)])
        line = Line(P.p(-0.3, 5.0), P.p(0.1, 4.2), color=ACC, stroke_width=4)
        slope = T("bill of our prices: slope f1 − f2 = 1 − 3 = −2", size=24, color=ACC).move_to(P.p(-0.08, 5.85))
        self.say("ra_rate_plot")
        self.play(FadeIn(axes), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(d) for d, t in zip(dots, ts) if inmid(t)], lag_ratio=0.1), run_time=1.2)
        self.play(Create(line), run_time=0.7)
        self.play(FadeIn(slope), run_time=0.5)
        self.sync()

        tt = ValueTracker(0.0)
        adj = VGroup(M(r"P_{11} = 0.3 + t", size=30, color=PLAN), M(r"P_{21} = 0.1 - t", size=30, color=PLAN)) \
            .arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to([-5.0, -2.3, 0])
        adjl = T("same routes, all zero slack", size=22, color=PLAN).next_to(adj, DOWN, buff=0.15)
        why = M(r"\text{cost}(t) = \text{bill}(t) = 4.4 + (f_1 - f_2)\,t", size=30).move_to([2.2, -3.4, 0])
        self.say("ra_rate_why")
        self.play(FadeIn(adj), run_time=0.7)
        self.play(FadeIn(adjl), run_time=0.4)
        self.hold(max(self.remaining() - 3.5, 0.3))
        self.play(FadeIn(why), run_time=0.8)
        self.sync()

        def cost_at(t):
            return float(np.interp(t, ts, Ls))
        mover = always_redraw(lambda: Dot(P.p(tt.get_value(), cost_at(tt.get_value())), radius=0.1, color=ACC))
        v11 = always_redraw(lambda: T(f"= {max(0.3 + tt.get_value(), 0):.2f}", size=26,
                                      color=ACC if 0.3 + tt.get_value() < 1e-3 else PLAN).next_to(adj[0], RIGHT, buff=0.2))
        v21 = always_redraw(lambda: T(f"= {max(0.1 - tt.get_value(), 0):.2f}", size=26,
                                      color=ACC if 0.1 - tt.get_value() < 1e-3 else PLAN).next_to(adj[1], RIGHT, buff=0.2))
        k1 = T("slope −4", size=24, color=PLAN).move_to(P.p(-0.33, 5.5))
        k2 = T("slope +1", size=24, color=PLAN).move_to(P.p(0.22, 4.62))
        kk = VGroup(*[DashedLine(P.p(t, 4.0), P.p(t, L), color=MUTED, stroke_width=2)
                      for t, L in ((-0.3, 5.0), (0.1, 4.2))])
        kl = VGroup(*[T(f"W{w} → S1 empty", size=20, color=MUTED).next_to(P.p(t_, 4.0), UP, buff=0.12)
                      .align_to(P.p(t_, 4.0) + 0.1 * RIGHT, LEFT) for w, t_ in ((1, -0.3), (2, 0.1))])
        left_pts = [P.p(t, L) for t, L in zip(ts, Ls) if t <= -0.3 + 1e-9]
        right_pts = [P.p(t, L) for t, L in zip(ts, Ls) if t >= 0.1 - 1e-9]
        cl = VMobject(color=PLAN, stroke_width=3).set_points_as_corners(left_pts[::-1])
        cr = VMobject(color=PLAN, stroke_width=3).set_points_as_corners(right_pts)
        outl = VGroup(*[d for d, t in zip(dots, ts) if t < -0.3 - 1e-9])
        outr = VGroup(*[d for d, t in zip(dots, ts) if t > 0.1 + 1e-9])

        def reroute(moves, total):
            """moves: (i, j, sign, cost): yellow = more on that route, dashed green = less."""
            rts = VGroup(*[sh.route(i, j, color=ACC, sw=5, opacity=1) if sg > 0 else
                           DashedVMobject(sh.route(i, j, color=PLAN, sw=5, opacity=1), num_dashes=14)
                           for i, j, sg, c in moves])
            rows = VGroup(*[T(f"W{i + 1} → S{j + 1}  {'more' if sg > 0 else 'less'}:  {'+' if sg > 0 else '−'}{c}",
                              size=22, color=ACC if sg > 0 else PLAN) for i, j, sg, c in moves])
            rows.arrange(DOWN, buff=0.14, aligned_edge=LEFT)
            tot = T(total, size=24, color=ACC).next_to(rows, DOWN, buff=0.22, aligned_edge=LEFT)
            grp = VGroup(rows, tot).move_to([-4.6, -2.45, 0])
            return rts, rows, tot

        rtL, rowsL, totL = reroute([(0, 2, -1, 2), (2, 2, +1, 3), (2, 1, -1, 4), (1, 1, +1, 7)],
                                   "per unit: −2 + 3 − 4 + 7 = 4")
        rtR, rowsR, totR = reroute([(0, 1, +1, 8), (1, 1, -1, 7)], "per unit: 8 − 7 = 1")

        # going left
        K = "ra_kinks"
        self.say(K)
        self.play(FadeOut(why), FadeOut(adjl), FadeIn(mover), FadeIn(v11), FadeIn(v21), run_time=0.8)
        upto(self, K, "At t equal to minus 0.3", lead=0.6)
        self.play(tt.animate.set_value(-0.3), run_time=1.8, rate_func=linear)
        self.play(Create(kk[0]), FadeIn(kl[0]), run_time=0.5)
        upto(self, K, "Warehouse 1 sends less")
        self.play(FadeOut(VGroup(adj, v11, v21)), run_time=0.4)
        for idx, phrase in enumerate(("Warehouse 1 sends less", "Warehouse 3 sends more", "and less to shop 2",
                                      "And warehouse 2 sends more")):
            upto(self, K, phrase, lead=0.1)
            self.play(Create(rtL[idx]), FadeIn(rowsL[idx]), run_time=0.5)
        upto(self, K, "Per unit")
        self.play(FadeIn(totL), run_time=0.5)
        upto(self, K, "Each unit moved to the left")
        self.play(FadeIn(outl), Create(cl), tt.animate.set_value(-0.5), run_time=1.6, rate_func=linear)
        self.play(FadeIn(k1), run_time=0.5)
        self.sync()

        # going right
        K = "ra_kinks_right"
        self.say(K)
        self.play(FadeOut(VGroup(rtL, rowsL, totL)), tt.animate.set_value(0.0), run_time=0.8)
        self.play(FadeIn(VGroup(adj, v11, v21)), run_time=0.4)
        upto(self, K, "At t equal to 0.1", lead=0.6)
        self.play(tt.animate.set_value(0.1), run_time=1.4, rate_func=linear)
        self.play(Create(kk[1]), FadeIn(kl[1]), run_time=0.5)
        upto(self, K, "Beyond that")
        self.play(FadeOut(VGroup(adj, v11, v21)), run_time=0.4)
        self.play(Create(rtR[0]), FadeIn(rowsR[0]), run_time=0.5)
        upto(self, K, "and saves 7", lead=0.1)
        self.play(Create(rtR[1]), FadeIn(rowsR[1]), run_time=0.5)
        upto(self, K, "so 1 per unit")
        self.play(FadeIn(totR), run_time=0.5)
        upto(self, K, "The slope there")
        self.play(FadeIn(outr), Create(cr), tt.animate.set_value(0.3), run_time=1.4, rate_func=linear)
        self.play(FadeIn(k2), run_time=0.5)
        self.sync()

        cv = tag("convex: the largest of straight lines", ACC, size=24).move_to([2.2, -3.4, 0])
        extra = VGroup(Line(P.p(-0.5, 5.8), P.p(-0.05, 4.0), color=ACC, stroke_width=2, stroke_opacity=0.5),
                       Line(P.p(-0.1, 4.0), P.p(0.3, 4.4), color=ACC, stroke_width=2, stroke_opacity=0.5),
                       Line(P.p(-0.5, 5.4), P.p(0.2, 4.0), color=ACC, stroke_width=2, stroke_opacity=0.5))
        chord = DashedLine(P.p(-0.48, 5.72), P.p(0.28, 4.38), color=ACC, stroke_width=3)
        self.say("ra_convex")
        self.play(FadeOut(VGroup(k1, k2, slope, kk, kl, mover, rtR, rowsR, totR)), FadeOut(line), Create(extra),
                  run_time=1.0)
        self.hold(max(self.dur("ra_convex") * 0.55 - 1.0, 0.3))
        self.play(Create(chord), FadeIn(cv), run_time=0.7)
        self.sync()

        frame, items, box = recap_box(["admissible: every route price ≤ its cost",
                                       "any admissible bill ≤ any plan's cost: a matching bill certifies",
                                       "the best bill equals the cheapest cost",
                                       "goods travel only on zero-slack routes",
                                       "prices: defined up to a shift; marginal costs"])
        box.move_to(0.2 * DOWN)
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(frame), run_time=0.4)
        self.reveal("ra_recap", items)
        self.end()
