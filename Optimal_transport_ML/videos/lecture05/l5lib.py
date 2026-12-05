"""
Pictures shared by the scenes of the Lecture 5 film (scenes_part1a/1b.py, scenes_part2a/2b.py).
Every number comes from data/l5.json or a data/*.npz file (data/compute.py).

  D                         the numbers (data/l5.json)
  num(x)                    a number as the film writes it (0.3, 4.4, −2)
  chapter_card(scene, ...)  full-screen chapter title card, then the numbered header of its first section
  recap_box(lines)          the box of a chapter recap (lines revealed with scene.reveal)
  plot_axes(P, ...)         axes of a Plane with ticks and labels
  dots(P, pts, colour)      a cloud of points of a Plane
  dir_line(P, deg)          the purple line of a direction through the origin of a Plane
  feet(P, pts, deg)         the perpendicular feet of points on that line, and the dashes to them
  NumberLine1(...)          a horizontal number line (orange above, blue below) with bars and matchings
  profile_plane(...)        a Plane for a slice-cost profile over 0..360 degrees
  log_plane(...)            a Plane in log10 coordinates with power-of-ten ticks
  upto(scene, key, phrase)  wait until the narration of beat `key` reaches `phrase`
  claim(scene, what, value, ok, baseline)
                            a statement the narration makes about a picture, computed from the drawn array:
                            printed, logged in timeline/claims_<Scene>.txt, and asserted (a false one stops
                            the render)
"""
from common import *

D = load_json("l5.json")
C4_MU = np.array(D["c4_mu"], dtype=float)
C4_NU = np.array(D["c4_nu"], dtype=float)
C4_PERM = list(D["c4_perm"])
WHITE_PT = INK          # a single point / measured object / xi


def claim(scene, what, value, ok, baseline=None):
    """Check a statement that the narration makes about a picture, computed from the array the scene draws.

    `value` is what the computation gives (shown in the log), `ok` whether the statement holds, `baseline`
    what chance or a uniform spread would give, when there is one. The render stops if `ok` is false."""
    name = type(scene).__name__
    line = f"{name} | {what} | {value}" + (f" | baseline {baseline}" if baseline is not None else "")
    log = HERE / "timeline" / f"claims_{name}.txt"
    log.parent.mkdir(exist_ok=True)
    first = not getattr(scene, "_claims_started", False)
    scene._claims_started = True
    with open(log, "w" if first else "a") as f:
        f.write(("ok   " if ok else "FAIL ") + line + "\n")
    print("[claim]", "ok  " if ok else "FAIL", line)
    assert ok, f"picture claim fails: {line}"


def num(x, nd=2):
    """0.30 -> '0.3', 4.40 -> '4.4', -2.0 -> '−2' (true minus sign), 0 -> '0'."""
    x = float(x)
    if abs(x) < 1e-12:
        x = 0.0
    s = f"{x:.{nd}f}".rstrip("0").rstrip(".")
    return s.replace("-", "−")


def outlined(mob, width=6):
    """A dark outline behind text, so that it stays legible over lines and fills."""
    mob.set_stroke(BG, width=width, background=True)
    return mob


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


def new_section(scene, head, number, title, run_time=0.6):
    """Replace the section header `head` by a new one; returns the new header."""
    h = scene.section(number, title)
    scene.play(FadeOut(head), FadeIn(h), run_time=run_time)
    return h


def recap_box(lines, title="Recap", size=26, width=11.5):
    """A titled box with bullet lines; returns (box_group, [line mobjects], everything)."""
    head = T(title, size=30, color=ACC, weight=BOLD)
    items = bullets(lines, size=size, buff=0.26)
    for it in items:
        fit(it, width)
    items.arrange(DOWN, buff=0.26, aligned_edge=LEFT)   # fit scales about the centre: re-align the bullets
    body = VGroup(head, items).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
    frame = SurroundingRectangle(body, buff=0.4, corner_radius=0.15, color=DIM, stroke_width=1.5)
    g = VGroup(frame, head)
    return g, list(items), VGroup(frame, head, items)


def recap(scene, key, lines, title=None, size=26):
    """A whole chapter recap: clear the screen, show the box, reveal its lines over clip `key`, end."""
    scene.clear_all()
    g, items, allg = recap_box(lines, title=title or "Recap", size=size)
    allg.move_to(ORIGIN)
    if allg.height > 6.8:
        allg.scale_to_fit_height(6.8)
    scene.play(FadeIn(g), run_time=0.5)
    scene.reveal(key, items)
    return allg


def plot_axes(P, xticks=(), yticks=(), xlabel=None, ylabel=None, size=22, fmt="{:g}", color=DIM, xlab_pos=None):
    """Axes for a Plane P: a horizontal line at y = P.y0 and a vertical one at x = P.x0, with tick labels.
    A tick may be a number or a (value, label) pair."""
    g = VGroup(Line(P.p(P.x0, P.y0), P.p(P.x1, P.y0), color=color, stroke_width=2),
               Line(P.p(P.x0, P.y0), P.p(P.x0, P.y1), color=color, stroke_width=2))
    for tk in xticks:
        v, lab = tk if isinstance(tk, tuple) else (tk, fmt.format(tk))
        pt = P.p(v, P.y0)
        g.add(Line(pt + 0.06 * UP, pt + 0.06 * DOWN, color=color, stroke_width=2))
        g.add(T(lab, size=size, color=MUTED).next_to(pt, DOWN, buff=0.12))
    for tk in yticks:
        v, lab = tk if isinstance(tk, tuple) else (tk, fmt.format(tk))
        pt = P.p(P.x0, v)
        g.add(Line(pt + 0.06 * LEFT, pt + 0.06 * RIGHT, color=color, stroke_width=2))
        g.add(T(lab, size=size, color=MUTED).next_to(pt, LEFT, buff=0.12))
    if xlabel:
        xl = T(xlabel, size=size, color=MUTED)
        if xlab_pos == "below":
            xl.next_to(P.p((P.x0 + P.x1) / 2, P.y0), DOWN, buff=0.5)
        else:
            xl.next_to(P.p(P.x1, P.y0), UP, buff=0.15).align_to(P.p(P.x1, P.y0), RIGHT)
        g.add(xl)
    if ylabel:
        g.add(T(ylabel, size=size, color=MUTED).next_to(P.p(P.x0, P.y1), UP, buff=0.15).align_to(
            P.p(P.x0, P.y1), LEFT))
    return g


def atom(P, x, y, height, color=TGT, width=0.12, down=False):
    """A point mass drawn as a bar of the given scene height standing on (or hanging from) the line y."""
    r = Rectangle(width=width, height=height, stroke_width=0, fill_color=color, fill_opacity=0.9)
    return r.move_to(P.p(x, y), aligned_edge=UP if down else DOWN)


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


# ---------------------------------------------------------------- points, directions, projections
def unit(deg):
    a = np.radians(deg)
    return np.array([np.cos(a), np.sin(a)])


def dots(P, pts, color, r=0.09, opacity=1.0):
    return VGroup(*[Dot(P.p(*q), radius=r, color=color, fill_opacity=opacity) for q in np.atleast_2d(pts)])


def grid_lines(P, step=1.0, color="#252B38", sw=1):
    g = VGroup()
    for x in np.arange(np.ceil(P.x0 / step) * step, P.x1 + 1e-9, step):
        g.add(Line(P.p(x, P.y0), P.p(x, P.y1), color=color, stroke_width=sw))
    for y in np.arange(np.ceil(P.y0 / step) * step, P.y1 + 1e-9, step):
        g.add(Line(P.p(P.x0, y), P.p(P.x1, y), color=color, stroke_width=sw))
    return g


def dir_line(P, deg, color=DIR, sw=3, center=(0.0, 0.0), extent=None):
    """The line through `center` (data coordinates) along the direction at angle `deg`, clipped to the Plane."""
    u = unit(deg)
    c = np.array(center, float)
    if extent is None:
        t0, t1 = -1e9, 1e9
        for k, (lo, hi) in enumerate(((P.x0, P.x1), (P.y0, P.y1))):
            if abs(u[k]) > 1e-9:
                a_, b_ = sorted([(lo - c[k]) / u[k], (hi - c[k]) / u[k]])
                t0, t1 = max(t0, a_), min(t1, b_)
    else:
        t0, t1 = -extent, extent
    return Line(P.p(*(c + t0 * u)), P.p(*(c + t1 * u)), color=color, stroke_width=sw)


def foot_pt(x, deg, center=(0.0, 0.0)):
    u = unit(deg)
    c = np.array(center, float)
    return c + np.dot(np.asarray(x, float) - c, u) * u


def feet(P, pts, deg, color, r=0.07, center=(0.0, 0.0), dash_color=None):
    """(feet dots, dashed perpendiculars) of the points on the line of direction `deg` through `center`."""
    fs, ds = VGroup(), VGroup()
    for q in np.atleast_2d(pts):
        f = foot_pt(q, deg, center)
        fs.add(Dot(P.p(*f), radius=r, color=color))
        if np.linalg.norm(f - q) > 1e-6:
            ds.add(DashedLine(P.p(*q), P.p(*f), color=dash_color or color, stroke_width=2, dash_length=0.08,
                              stroke_opacity=0.7))
    return fs, ds


def theta_arrow(P, deg, length=1.0, color=DIR, sw=5, origin=(0.0, 0.0)):
    o = np.array(origin, float)
    return arrow_vec(P.p(*o), P.p(*(o + length * unit(deg))), color=color, sw=sw, tip=0.2)


# ---------------------------------------------------------------- a number line with two distributions
class NumberLine1:
    """A horizontal number line for slices: orange marks above, blue marks below, green matchings between.

    x0..x1 data range shown between scene x = left..right at scene height y."""

    def __init__(self, x0, x1, left, right, y=0.0, ticks=(), size=22, label_ticks=True, color=DIM, label_buff=0.14):
        self.P = Plane(x0, x1, -1, 1, left, right, y - 1, y + 1)
        self.y = y
        self.line = Line(self.P.p(x0, 0), self.P.p(x1, 0), color=color, stroke_width=2)
        self.ticks = VGroup()
        for tk in ticks:
            v, lab = tk if isinstance(tk, tuple) else (tk, num(tk))
            pt = self.P.p(v, 0)
            self.ticks.add(Line(pt + 0.07 * UP, pt + 0.07 * DOWN, color=color, stroke_width=2))
            if label_ticks:
                self.ticks.add(outlined(T(lab, size=size, color=MUTED).next_to(pt, DOWN, buff=label_buff)))
        self.axis = VGroup(self.line, self.ticks)

    def x(self, v):
        return self.P.p(v, 0)

    def dots(self, xs, color, side=1, off=0.32, r=0.1):
        return VGroup(*[Dot(self.x(v) + side * off * UP, radius=r, color=color) for v in xs])

    def bars(self, xs, ws, color, side=1, scale=1.5, width=0.13):
        """Point masses as bars: above the line (side = 1) or below (side = -1); height = scale * weight."""
        g = VGroup()
        for v, w in zip(xs, ws):
            r = Rectangle(width=width, height=max(scale * w, 0.02), stroke_width=0, fill_color=color,
                          fill_opacity=0.9)
            r.move_to(self.x(v), aligned_edge=DOWN if side > 0 else UP)
            g.add(r)
        return g

    def match(self, xa, xb, color=PLAN, off=0.32, sw=4, tip=0.16):
        """Arrows from orange marks above (xa) to blue marks below (xb), pairwise."""
        g = VGroup()
        for a, b in zip(xa, xb):
            s = self.x(a) + (off - 0.12) * UP
            e = self.x(b) + (off - 0.12) * DOWN
            g.add(Arrow(s, e, buff=0, color=color, stroke_width=sw, tip_length=tip,
                        max_tip_length_to_length_ratio=0.3, max_stroke_width_to_length_ratio=20))
        return g

    def density(self, xs, dens, color, scale=1.0, down=False, fill=0.35):
        return self.P.density(xs, dens, 0, scale, color, fill=fill, down=down)


# ---------------------------------------------------------------- plots
def profile_plane(left, right, bottom, top, ymax=1.0):
    """A Plane for a profile over the angle 0..360 degrees."""
    return Plane(0, 360, 0, ymax, left, right, bottom, top)


def profile_axes(P, yticks=(0, 1), size=20, xlabel="angle φ (degrees)", ylabel="slice cost"):
    return plot_axes(P, xticks=[0, 90, 180, 270, 360], yticks=yticks, xlabel=None, ylabel=ylabel, size=size) \
        .add(T(xlabel, size=size, color=MUTED).next_to(P.p(180, 0), DOWN, buff=0.45))


def log_plane(lx0, lx1, ly0, ly1, left, right, bottom, top):
    """A Plane in log10 coordinates: P.p(log10(x), log10(y)); use lp(P, x, y) for raw values."""
    return Plane(lx0, lx1, ly0, ly1, left, right, bottom, top)


def lp(P, x, y):
    return P.p(np.log10(x), np.log10(y))


def pow_label(k):
    """10^k as a label: 1, 10, 100, 1000, else 10^k with a superscript."""
    if 0 <= k <= 3:
        return str(10 ** k)
    sup = str(k).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return "10" + sup


def log_axes(P, xks, yks, xlabel=None, ylabel=None, size=20):
    return plot_axes(P, xticks=[(k, pow_label(k)) for k in xks], yticks=[(k, pow_label(k)) for k in yks],
                     xlabel=None, ylabel=ylabel, size=size).add(
        *([T(xlabel, size=size, color=MUTED).next_to(P.p((P.x0 + P.x1) / 2, P.y0), DOWN, buff=0.45)]
          if xlabel else []))


def log_curve(P, xs, ys, color, sw=3, **kw):
    return VMobject(color=color, stroke_width=sw, **kw).set_points_as_corners(
        [lp(P, x, y) for x, y in zip(xs, ys)])


def cost_strip(rows, left=-6.0, width=8.0, y0=0.0, kmax=13, size=22, bar_h=0.38, buff=0.25):
    """Log-scale bars of operation counts: rows = [(label, count, colour)], bar length = log10(count) / kmax."""
    g = VGroup()
    for i, (lab, cnt, col) in enumerate(rows):
        y = y0 - i * (bar_h + buff)
        L = max(width * np.log10(max(cnt, 1)) / kmax, 0.05)
        bar = Rectangle(width=L, height=bar_h, fill_color=col, fill_opacity=0.85, stroke_width=0)
        bar.move_to([left, y, 0], aligned_edge=LEFT)
        t = T(lab, size=size, color=col).next_to(bar, RIGHT, buff=0.18)
        g.add(VGroup(bar, t))
    return g


def sci(x):
    """1.7 × 10⁷ style (for counts)."""
    k = int(np.floor(np.log10(x)))
    m = x / 10 ** k
    sup = str(k).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return (f"{m:.1f} × 10" if abs(m - 1) > 0.05 else "10") + sup


def gauss_pdf(x, m=0.0, s=1.0):
    return np.exp(-0.5 * ((x - m) / s) ** 2) / (s * np.sqrt(2 * np.pi))


def bell(nl, m, s, color, scale=1.0, down=False, lo=None, hi=None, n=120):
    lo = nl.P.x0 if lo is None else lo
    hi = nl.P.x1 if hi is None else hi
    xs = np.linspace(lo, hi, n)
    return nl.density(xs, gauss_pdf(xs, m, s), color, scale=scale, down=down)


def ellipse_contours(P, center, sx, sy, angle=0.0, color=SRC, levels=(0.6, 1.2, 1.8), sw=2.5):
    g = VGroup()
    for k, lv in enumerate(levels):
        e = Ellipse(width=2 * lv * P.sx(sx), height=2 * lv * P.sy(sy), color=color, stroke_width=sw,
                    stroke_opacity=1.0 - 0.25 * k)
        e.rotate(np.radians(angle)).move_to(P.p(*center))
        g.add(e)
    return g


def slice_costs_sorted(a, b, p=2):
    """Average |a_(i) - b_(i)|^p of two equal-size lists (the slice cost of two clouds)."""
    return float(np.mean(np.abs(np.sort(a) - np.sort(b)) ** p))


def link(P, a, b, color=PLAN, sw=4, shrink=0.13, tip=0.18):
    """An arrow between two data points of a Plane, stopping short of both dots."""
    s, e = P.p(*a), P.p(*b)
    d = (e - s) / max(np.linalg.norm(e - s), 1e-9)
    return Arrow(s + d * shrink, e - d * shrink, buff=0, color=color, stroke_width=sw, tip_length=tip,
                 max_tip_length_to_length_ratio=0.3, max_stroke_width_to_length_ratio=30)


def right_angle(P, foot, deg, toward, size=0.14, color=MUTED):
    """A small right-angle mark at `foot` (data) between the line of `deg` and the direction to `toward`."""
    u = unit(deg)
    v = np.asarray(toward, float) - np.asarray(foot, float)
    if np.linalg.norm(v) < 1e-9:
        return VGroup()
    v = v / np.linalg.norm(v)
    f = P.p(*foot)
    a = f + size * np.array([u[0], u[1], 0])
    b = f + size * np.array([v[0], v[1], 0])
    c = a + size * np.array([v[0], v[1], 0])
    return VMobject(color=color, stroke_width=2).set_points_as_corners([a, c, b])
