"""
Pictures shared by the scenes of the Lecture 4 film (scenes_part1.py, scenes_part2*.py).
Every number comes from data/l4.json or a data/*.npz file (data/compute.py).

  D                         the numbers (data/l4.json)
  chapter_card(scene, ...)  full-screen chapter title card, then the numbered header of its first section
  Shipping                  the three warehouses (orange squares) and three shops (blue circles), routes, plan
                            arrows, price tags
  Table3                    a 3 x 3 table with orange row labels and blue column labels
  recap_box(lines)          the box of a chapter recap (lines revealed with scene.reveal)
  num(x)                    a number as the film writes it (0.3, 4.4, -2)
"""
from common import *

D = load_json("l4.json")

# the shipping example
A = np.array(D["sh_a"])
B = np.array(D["sh_b"])
C = np.array(D["sh_C"])
P_OPT = np.array(D["sh_P"])
F_OPT = np.array(D["sh_f"])
G_OPT = np.array(D["sh_g"])


def num(x, nd=2):
    """0.30 -> '0.3', 4.40 -> '4.4', -2.0 -> '−2' (true minus sign), 0 -> '0'."""
    x = float(x)
    if abs(x) < 1e-12:
        x = 0.0
    s = f"{x:.{nd}f}".rstrip("0").rstrip(".")
    return s.replace("-", "−")


def chapter_card(scene, n, title, key, header=None):
    """Full-screen chapter card during clip `key`; returns the numbered header of the first section, already
    on screen (header = (number, title) of that section; default: the chapter itself)."""
    big = T(f"Chapter {n}", size=34, color=ACC, weight=BOLD)
    ttl = T(title, size=50, weight=BOLD)
    fit(ttl, 12.5)
    card = VGroup(big, ttl).arrange(DOWN, buff=0.35)
    line = Line(LEFT * 1.6, RIGHT * 1.6, color=ACC, stroke_width=3).next_to(card, DOWN, buff=0.35)
    scene.say(key)
    scene.play(FadeIn(big, shift=0.2 * DOWN), FadeIn(ttl, shift=0.2 * UP), Create(line), run_time=1.0)
    scene.sync(-0.4)
    num_, t_ = header if header else (f"{n}", title)
    head = scene.section(num_, t_)
    scene.play(FadeOut(VGroup(card, line)), FadeIn(head), run_time=0.7)
    return head


def recap_box(lines, title="Recap", size=26, width=11.5):
    """A titled box with bullet lines; returns (box_group, [line mobjects]) so lines can be revealed."""
    head = T(title, size=30, color=ACC, weight=BOLD)
    items = bullets(lines, size=size, buff=0.26)
    for it in items:
        fit(it, width)
    body = VGroup(head, items).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
    frame = SurroundingRectangle(body, buff=0.4, corner_radius=0.15, color=DIM, stroke_width=1.5)
    g = VGroup(frame, head)
    return g, list(items), VGroup(frame, head, items)


class Shipping(VGroup):
    """Warehouses W1..W3 (orange squares, left) and shops S1..S3 (blue circles, right).

    Positions: warehouses at x = xw, shops at x = xs, rows at y = y0 + (1 - i) * dy.
    Methods return new mobjects (add them yourself): route(i, j), plan_arrows(P), f_tags(f), g_tags(g)."""

    def __init__(self, xw=-4.2, xs=-1.2, y0=0.0, dy=1.55, size=0.62, amounts=True):
        super().__init__()
        self.xw, self.xs, self.y0, self.dy, self.size = xw, xs, y0, dy, size
        self.W, self.S, self.wa, self.sb = VGroup(), VGroup(), VGroup(), VGroup()
        for i in range(3):
            sq = Square(side_length=size, color=SRC, fill_color=SRC, fill_opacity=0.25, stroke_width=3)
            sq.move_to(self.pw(i))
            lab = T(f"W{i + 1}", size=22, color=INK, weight=BOLD).move_to(sq)
            self.W.add(VGroup(sq, lab))
            ci = Circle(radius=size / 2, color=TGT, fill_color=TGT, fill_opacity=0.25, stroke_width=3)
            ci.move_to(self.ps(i))
            lab = T(f"S{i + 1}", size=22, color=INK, weight=BOLD).move_to(ci)
            self.S.add(VGroup(ci, lab))
            self.wa.add(T(num(A[i]), size=24, color=SRC).next_to(sq, LEFT, buff=0.15))
            self.sb.add(T(num(B[i]), size=24, color=TGT).next_to(ci, RIGHT, buff=0.15))
        self.add(self.W, self.S)
        if amounts:
            self.add(self.wa, self.sb)

    def pw(self, i):
        return np.array([self.xw, self.y0 + (1 - i) * self.dy, 0.0])

    def ps(self, j):
        return np.array([self.xs, self.y0 + (1 - j) * self.dy, 0.0])

    def route(self, i, j, color=COST, sw=2, opacity=0.6):
        a, b = self.pw(i), self.ps(j)
        d = (b - a) / np.linalg.norm(b - a)
        return Line(a + d * self.size * 0.55, b - d * self.size * 0.55, color=color, stroke_width=sw,
                    stroke_opacity=opacity)

    def all_routes(self, **kw):
        return VGroup(*[self.route(i, j, **kw) for i in range(3) for j in range(3)])

    def plan_arrows(self, P, color=PLAN, scale=28, min_w=2.5):
        g = VGroup()
        for i in range(3):
            for j in range(3):
                if P[i][j] > 1e-9:
                    a, b = self.pw(i), self.ps(j)
                    d = (b - a) / np.linalg.norm(b - a)
                    g.add(Arrow(a + d * self.size * 0.55, b - d * self.size * 0.6, buff=0, color=color,
                                stroke_width=max(min_w, scale * P[i][j]), tip_length=0.18,
                                max_stroke_width_to_length_ratio=40))
        return g

    def f_tags(self, f, size=24, color=SRC, prefix=True):
        """'f1 = 1' left of each warehouse amount (or just the values); entries may be strings ('?')."""
        g = VGroup()
        for i in range(3):
            v = f[i] if isinstance(f[i], str) else num(f[i])
            s = f"f{i + 1} = {v}" if prefix else v
            t = T(s, size=size, color=color)
            anchor = self.wa[i] if len(self.wa) else self.W[i]
            t.next_to(anchor, LEFT, buff=0.3)
            g.add(t)
        return g

    def g_tags(self, g_, size=24, color=TGT, prefix=True):
        g = VGroup()
        for j in range(3):
            v = g_[j] if isinstance(g_[j], str) else num(g_[j])
            s = f"g{j + 1} = {v}" if prefix else v
            t = T(s, size=size, color=color)
            anchor = self.sb[j] if len(self.sb) else self.S[j]
            t.next_to(anchor, RIGHT, buff=0.3)
            g.add(t)
        return g


class Table3(VGroup):
    """A 3 x 3 table of numbers with orange row labels (W1..W3) and blue column labels (S1..S3).

    cell(i, j) is the centre of a cell; entry(i, j) the number mobject (may be absent); frame_cell(i, j) a
    rectangle around one cell; set_values(M) returns animations that replace the numbers."""

    def __init__(self, M=None, center=ORIGIN, cw=1.05, ch=0.72, size=28, color=INK, rows=("W1", "W2", "W3"),
                 cols=("S1", "S2", "S3"), title=None, title_color=INK, grid_color=DIM, fmt=num):
        super().__init__()
        self.cw, self.ch, self.size, self.color, self.fmt = cw, ch, size, color, fmt
        self.c0 = np.array(center, dtype=float)
        grid = VGroup()
        for k in range(4):
            y = self.c0[1] + (1.5 - k) * ch
            grid.add(Line([self.c0[0] - 1.5 * cw, y, 0], [self.c0[0] + 1.5 * cw, y, 0], color=grid_color,
                          stroke_width=1.5))
            x = self.c0[0] + (k - 1.5) * cw
            grid.add(Line([x, self.c0[1] - 1.5 * ch, 0], [x, self.c0[1] + 1.5 * ch, 0], color=grid_color,
                          stroke_width=1.5))
        self.grid = grid
        self.rlab = VGroup(*[T(r, size=22, color=SRC, weight=BOLD).move_to(self.cell(i, 0) + LEFT * (cw * 0.5 + 0.38))
                             for i, r in enumerate(rows)]) if rows else VGroup()
        self.clab = VGroup(*[T(c, size=22, color=TGT, weight=BOLD).move_to(self.cell(0, j) + UP * (ch * 0.5 + 0.28))
                             for j, c in enumerate(cols)]) if cols else VGroup()
        self.add(grid, self.rlab, self.clab)
        self.title = None
        if title:
            self.title = T(title, size=26, color=title_color).next_to(self.clab if cols else grid, UP, buff=0.22)
            self.add(self.title)
        self.entries = VGroup()
        self.E = [[None] * 3 for _ in range(3)]
        if M is not None:
            for i in range(3):
                for j in range(3):
                    if M[i][j] is not None:
                        e = self.make_entry(M[i][j], i, j)
                        self.E[i][j] = e
                        self.entries.add(e)
            self.add(self.entries)

    def cell(self, i, j):
        return self.c0 + np.array([(j - 1) * self.cw, (1 - i) * self.ch, 0.0])

    def make_entry(self, v, i, j, color=None, size=None):
        s = v if isinstance(v, str) else self.fmt(v)
        return T(s, size=size or self.size, color=color or self.color).move_to(self.cell(i, j))

    def frame_cell(self, i, j, color=ACC, sw=3, buff=0.05):
        return Rectangle(width=self.cw - 2 * buff, height=self.ch - 2 * buff, color=color,
                         stroke_width=sw).move_to(self.cell(i, j))

    def fill_cell(self, i, j, color=PLAN, opacity=0.25):
        return Rectangle(width=self.cw - 0.04, height=self.ch - 0.04, stroke_width=0, fill_color=color,
                         fill_opacity=opacity).move_to(self.cell(i, j))

    def new_entries(self, M, color=None, size=None, skip_none=True):
        g = VGroup()
        E = [[None] * 3 for _ in range(3)]
        for i in range(3):
            for j in range(3):
                if M[i][j] is None and skip_none:
                    continue
                E[i][j] = self.make_entry(M[i][j], i, j, color=color, size=size)
                g.add(E[i][j])
        return g, E

    def row_sums(self, vals, color=SRC, size=24):
        return VGroup(*[T(v if isinstance(v, str) else num(v), size=size, color=color)
                        .move_to(self.cell(i, 2) + RIGHT * (self.cw * 0.5 + 0.45)) for i, v in enumerate(vals)])

    def col_sums(self, vals, color=TGT, size=24):
        return VGroup(*[T(v if isinstance(v, str) else num(v), size=size, color=color)
                        .move_to(self.cell(2, j) + DOWN * (self.ch * 0.5 + 0.3)) for j, v in enumerate(vals)])


def plot_axes(P, xticks=(), yticks=(), xlabel=None, ylabel=None, size=22, fmt="{:g}", color=DIM):
    """Axes for a Plane P: a horizontal line at y = P.y0 and a vertical one at x = P.x0, with tick labels."""
    g = VGroup(Line(P.p(P.x0, P.y0), P.p(P.x1, P.y0), color=color, stroke_width=2),
               Line(P.p(P.x0, P.y0), P.p(P.x0, P.y1), color=color, stroke_width=2))
    for tk in xticks:
        pt = P.p(tk, P.y0)
        g.add(Line(pt + 0.06 * UP, pt + 0.06 * DOWN, color=color, stroke_width=2))
        g.add(T(tk if isinstance(tk, str) else fmt.format(tk), size=size, color=MUTED).next_to(pt, DOWN, buff=0.12))
    for tk in yticks:
        pt = P.p(P.x0, tk)
        g.add(Line(pt + 0.06 * LEFT, pt + 0.06 * RIGHT, color=color, stroke_width=2))
        g.add(T(fmt.format(tk), size=size, color=MUTED).next_to(pt, LEFT, buff=0.12))
    if xlabel:
        g.add(T(xlabel, size=size, color=MUTED).next_to(P.p(P.x1, P.y0), RIGHT, buff=0.15))
    if ylabel:
        g.add(T(ylabel, size=size, color=MUTED).next_to(P.p(P.x0, P.y1), UP, buff=0.15))
    return g


def running_axes(P, y_src, y_tgt, ticks=(0, 1 / 3, 1), labels=("0", "1/3", "1")):
    """Two horizontal axes of a Plane: the source line (y_src) and the target line (y_tgt), with ticks."""
    g = VGroup()
    for y in (y_src, y_tgt):
        g.add(P.hline(y))
    for tk, lb in zip(ticks, labels):
        pt = P.p(tk, y_src)
        g.add(Line(pt + 0.06 * UP, pt + 0.06 * DOWN, color=DIM, stroke_width=2))
        g.add(T(lb, size=22, color=MUTED).next_to(pt, DOWN, buff=0.12))
    return g


def uniform_block(P, y, height, color=SRC, x0=0.0, x1=1.0, fill=0.35):
    """The uniform density on [x0, x1] drawn as a block of the given scene height above the line y."""
    return Rectangle(width=P.sx(x1 - x0), height=height, color=color, fill_color=color, fill_opacity=fill,
                     stroke_width=3).move_to(P.p(x0, y), aligned_edge=DL)


def atom(P, x, y, height, color=TGT, width=0.12):
    """A point mass drawn as a bar of the given scene height standing on the line y."""
    return Rectangle(width=width, height=height, stroke_width=0, fill_color=color,
                     fill_opacity=0.9).move_to(P.p(x, y), aligned_edge=DOWN)


def upto(scene, key, phrase, lead=0.3):
    """Wait until the narration of the current beat `key` reaches `phrase` (estimated by word count)."""
    text = NARRATION.get(key, "")
    if phrase not in text:
        raise ValueError(f"{phrase!r} not in beat {key}")
    frac = len(text[:text.index(phrase)].split()) / max(len(text.split()), 1)
    start = scene.voice_end - (scene.dur(key) if key in VOICE else max(2.0, len(text.split()) / 2.5))
    t = start + frac * (scene.voice_end - start) - lead
    if t - scene.renderer.time > 0.02:
        scene.wait(t - scene.renderer.time)


SLACK_STOPS = [(0.0, "#161B26"), (0.3, "#3A4150"), (0.65, "#8C95A6"), (1.0, "#E6E9EF")]   # grey: dark = slack 0


def slack_rgb(x):
    """Grey shade of a slack value scaled to [0, 1] (array or scalar), as RGB in 0..255."""
    xs = np.array([s[0] for s in SLACK_STOPS])
    cols = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for _, c in SLACK_STOPS], dtype=float)
    x = np.clip(np.asarray(x, dtype=float), 0, 1)
    return np.stack([np.interp(x, xs, cols[:, k]) for k in range(3)], axis=-1)


def slack_color(x):
    r, g, b = slack_rgb(x)
    return rgb_to_color([r / 255, g / 255, b / 255])


def slack_image(mat, height=4.0, vmax=None, gamma=1.0):
    """A slack matrix as a grey pixel image: dark where the slack is zero (same scale as slack_color)."""
    m = np.asarray(mat, dtype=float)
    hi = np.nanmax(m) if vmax is None else vmax
    img = ImageMobject(slack_rgb((np.clip(m, 0, None) / max(hi, 1e-12)) ** gamma).astype(np.uint8))
    img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    img.height = height
    return img
