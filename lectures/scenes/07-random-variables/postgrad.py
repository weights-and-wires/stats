"""Chapter 7, postgraduate tier: laws, densities, and the Lebesgue decomposition.

Teaches from content/chapters/07-random-variables/postgrad.md. Numbers and
facts (checked with numpy and exact arithmetic):

- Measurable-map picture (an added illustration): Omega = unit square with
  area as P, X = w1 + w2, so P_X is the triangular law on [0, 2];
  P_X((0.5, 1.0]) = 0.5 - 0.125 = 0.375.
- Radon-Nikodym illustration (added): Gamma(3, 1) density x^2 e^-x / 2
  against Lebesgue measure, Poisson(3) mass function against counting
  measure, A = [2, 5] in both: P(A) = 0.552 and 0.717.
- Decomposition panels, each a normalised distribution function on [0, 1]:
  atoms at 0.2, 0.45, 0.65, 0.8 with masses 0.25, 0.35, 0.25, 0.15 (sum 1,
  F climbs 0.25, 0.60, 0.85, 1.00); 3x^2 - 2x^3 (0 to 1); the Cantor function.
- Cantor construction: after k steps, 2^k intervals of length 3^-k remain,
  total length (2/3)^k (k = 5: 0.132); the removed intervals have total
  length 1/3 + 2/9 + 4/27 + ... = 1. The Cantor function is 1/2 on
  [1/3, 2/3], 1/4 on [1/9, 2/9], 3/4 on [7/9, 8/9]. 20000 simulated draws of
  sum_{i<=12} D_i 3^-i (seed 704) fill only the Cantor-set clusters: with
  243 bins (edges nudged by 1e-12 against floating-point error), exactly the
  32 bins of the k = 5 intervals are non-empty.
- Generalised inverse example: F = 0.3x on [0, 1), jump to 0.6 at 1, rising to
  0.8 at 2, flat on [2, 3], rising to 1 at 4. F^{-1}(u) = 1 for 0.3 < u <= 0.6,
  F^{-1}(0.8) = 2, and F^{-1} jumps from 2 to 3 at u = 0.8.
- Skorokhod example: X_n uniform on {1/n, ..., 1} tends in law to
  Uniform(0, 1); with U = 0.62, F_n^{-1}(U) = ceil(nU)/n = 1, 0.667, 0.8, 0.7,
  0.625 for n = 2, 3, 5, 10, 40, within 1/n of U.
"""

import math

from manim import *

import kit
from kit import narration as kn
from kit import theme as th

# Spoken forms for names the voice misreads. Applied before the kit's rules.
SAY = [
    ("Radon-Nikodym", "Raydon Nikodim"),
    ("Lebesgue", "Lebeg"),
    ("Skorokhod", "Skorohod"),
    ("π-system", "pie system"),
    ("σ-field", "sigma field"),
    ("Ω", "omega"),
]


def say(text: str) -> str:
    for a, b in SAY:
        text = text.replace(a, b)
    return " ".join(kn.spoken(s) for s in kn.split_sentences(text))


def cantor(x: float, depth: int = 24) -> float:
    """The Cantor function, from the ternary digits of x."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    out, scale = 0.0, 0.5
    for _ in range(depth):
        x *= 3
        d = int(x)
        x -= d
        if d == 1:
            return out + scale
        if d == 2:
            out += scale
        scale /= 2
    return out


def cantor_path(ax, color, stroke=th.STROKE_CURVE, level: int = 7):
    n = 3 ** level
    xs = np.linspace(0, 1, 2 * n + 1)
    pts = [ax.c2p(x, cantor(x)) for x in xs]
    path = VMobject(color=color, stroke_width=stroke)
    path.set_points_as_corners(pts)
    return path


def removed_intervals(level: int):
    """Middle thirds removed at steps 1..level, as (a, b, step)."""
    out, keep = [], [(0.0, 1.0)]
    for k in range(1, level + 1):
        nxt = []
        for a, b in keep:
            w = (b - a) / 3
            out.append((a + w, b - w, k))
            nxt += [(a, a + w), (b - w, b)]
        keep = nxt
    return out


def kept_intervals(level: int):
    keep = [(0.0, 1.0)]
    for _ in range(level):
        nxt = []
        for a, b in keep:
            w = (b - a) / 3
            nxt += [(a, a + w), (b - w, b)]
        keep = nxt
    return keep


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Random variables, as measurable maps. How do you turn an uncertain outcome into a number you "
                "can calculate with?"
            )
        )
        self.what_is_missing()
        self.measurable_map()
        self.f_determines()
        self.radon_nikodym()
        self.decomposition()
        self.cantor_set()
        self.cantor_function()
        self.no_density()
        self.generalised_inverse()
        self.skorokhod()
        self.conditions()
        self.closing_slide(
            [
                r"A random variable is a measurable map; its law is $P_X = P \circ X^{-1}$.",
                r"$F$ determines $P_X$, because half-lines form a generating $\pi$-system.",
                r"Mass functions and densities are both $dP_X/d\mu$.",
                r"Atomic, absolutely continuous, singular continuous: three parts, not two.",
            ],
            narration=(
                "Here is what to keep. A random variable is a measurable map, and its law is the pushforward of P. "
                "The distribution function determines that law, because half-lines form a π-system that "
                "generates the Borel sets. "
                "Mass functions and densities are both Radon-Nikodym derivatives, against counting measure or "
                "Lebesgue measure. "
                "And every law splits into three parts, not two: atomic, absolutely continuous, and singular "
                "continuous. "
                "The next chapter, Expectation and moments, asks what a random variable is worth on average, and how far it strays."
            ),
            stepping_up=(
                "The research lecture drops the real line: distributions on manifolds and function spaces with "
                "no canonical dominating measure, and the reparameterisation trick in generative models."
            ),
            book_section="s-stepping-up",
        )

    def tell(self, text: str):
        return self.narrate(text, say=say(text))

    @staticmethod
    def y_ticks(ax, values, texs, size=th.SIZE_LABEL - 2):
        return VGroup(*[kit.math_label(t, size=size, color=th.INK_3).next_to(ax.c2p(ax.x_range[0], v), LEFT, 0.14)
                        for v, t in zip(values, texs)])

    # Slides ---------------------------------------------------------------

    def what_is_missing(self):
        self.slide("what-is-missing", "Two recipes and a guess", book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"$F(x) = P(X \le x)$ is non-decreasing, right-continuous, with limits $0$ and $1$. Discrete: "
            r"$\sum_x p(x) = 1$. Continuous: $\int f = 1$. Mixed: a jump plus a slope, patched together by hand.",
            self.tier,
            title="Already derived",
            width=12.6,
            size=th.SIZE_SMALL,
        )
        head = kit.label("What the patch leaves open", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        gaps = kit.bullets(
            [
                r"Why should discrete and continuous be the only two ingredients?",
                r"What is a density, when there is no reference measure to differentiate against?",
                r"How do you couple variables that converge only in distribution?",
            ],
            size=th.SIZE_BODY,
            width=12.0,
            marker_color=self.color,
        )
        col = VGroup(known, VGroup(head, gaps).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.tell(
            "The undergraduate lecture treated a mass function and a density as two parallel recipes, and "
            "patched them together by hand when a distribution mixed both. "
            "That patch leaves three questions. "
            "Why should discrete and continuous be the only two ingredients? "
            "What is a density, when there is no reference measure to differentiate against? "
            "And how do you work pathwise with variables that converge only in distribution? "
            "This lecture replaces the patch with the object both recipes are instances of."
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=1.0)
            t.wait_until("That patch")
            self.play(FadeIn(head), run_time=0.5)
            for i, cue in enumerate(["Why should", "What is a density", "And how do you"]):
                t.wait_until(cue)
                self.play(FadeIn(gaps[i], shift=RIGHT * 0.15), run_time=0.6)

    def measurable_map(self):
        self.slide("measurable-map", "A measurable map and its law",
                   book_section="s-the-random-variable-as-a-measurable-map")
        side = 3.2
        sq = Square(side, stroke_color=th.INK_3, stroke_width=th.STROKE_AXIS, fill_color=th.RAISE, fill_opacity=1)
        om = kit.math_label(r"(\Omega, \mathcal{F}, P)", size=th.SIZE_LABEL, color=th.INK_3).next_to(sq, UP, 0.15)
        xl = kit.math_label(r"X(\omega) = \omega_1 + \omega_2", size=th.SIZE_LABEL, color=th.INK_3)
        xl.next_to(sq, DOWN, 0.2)

        def to_sq(u, v):
            return sq.get_corner(DL) + np.array([u * side, v * side, 0])

        a, b = 0.5, 1.0
        band = Polygon(to_sq(a, 0), to_sq(b, 0), to_sq(0, b), to_sq(0, a), fill_color=self.color, fill_opacity=0.35,
                       stroke_width=0)
        pre = kit.math_label(r"X^{-1}(B)", size=th.SIZE_LABEL, color=self.color).move_to(to_sq(0.28, 0.5))
        left = VGroup(sq, om, xl, band, pre)
        ax = kit.axes([0, 2, 0.5], [0, 1.1, 0.5], width=5.0, height=2.6, x_numbers=[0, 1, 2], show_y_axis=False)
        tri = kit.density(ax, lambda x: x if x <= 1 else 2 - x, x_range=[0, 2], color=self.colors[1],
                          fill_opacity=0.08)
        shade = kit.tail(ax, tri.curve, a, b, color=self.color, opacity=0.4)
        bseg = Line(ax.c2p(a, 0), ax.c2p(b, 0), color=self.color, stroke_width=8)
        bl = kit.math_label("B", size=th.SIZE_LABEL, color=self.color).next_to(bseg, DOWN, 0.42)
        pl = kit.math_label(r"P_X = P \circ X^{-1}", size=th.SIZE_LABEL, color=self.colors[1])
        pl.next_to(ax.c2p(1.35, 0.8), RIGHT, 0.1)
        right = VGroup(ax, tri, shade, bseg, bl, pl)
        top = VGroup(left, right).arrange(RIGHT, buff=1.3)
        arrow = Arrow(sq.get_right() + RIGHT * 0.15, ax.get_left() + LEFT * 0.1 + UP * 0.3, color=th.INK_3,
                      stroke_width=3, buff=0)
        xa = kit.math_label("X", size=th.SIZE_LABEL, color=th.INK_3).next_to(arrow, UP, 0.1)
        f1 = kit.formula(r"X^{-1}(B) \in \mathcal{F} \text{ for every Borel } B, \qquad P_X(B) = P(X^{-1}(B))",
                         size=th.SIZE_MATH_SMALL)
        col = VGroup(VGroup(top, arrow, xa), f1).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.tell(
            "Fix a probability space: a set Ω of outcomes, a σ-field of events, and a probability P. "
            "A random variable is a function from Ω to the real line that is measurable: the preimage of every "
            "Borel set is an event. "
            "Measurability is what makes the chance that X lands in B a well-defined number. "
            "Here Ω is the unit square, P is area, and X adds the two coordinates. "
            "The preimage of an interval B is a diagonal band, and its area is the probability that X lands in B. "
            "Doing this for every B defines a measure on the line, the law of X, written P X. "
            "Once you have it, Ω drops out of every later calculation."
        ) as t:
            self.play(FadeIn(sq), FadeIn(om), run_time=0.8)
            t.wait_until("A random variable is")
            self.play(GrowArrow(arrow), FadeIn(xa), Create(ax), run_time=1.0)
            t.wait_until("Measurability is")
            self.play(Write(f1), run_time=1.6)
            t.wait_until("Here Ω is")
            self.play(FadeIn(xl), run_time=0.6)
            t.wait_until("The preimage of an interval")
            self.play(Create(bseg), FadeIn(bl), run_time=0.6)
            self.play(FadeIn(band), FadeIn(pre), run_time=0.9)
            t.wait_until("Doing this for every")
            self.play(Create(tri.curve), FadeIn(tri.area), FadeIn(shade), FadeIn(pl), run_time=1.4)

    def f_determines(self):
        self.slide("f-determines", "Why F determines the law", book_section="s-the-random-variable-as-a-measurable-map")
        line = NumberLine(x_range=[-1, 5, 1], length=6.8, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False)
        xs = [1.2, 2.5, 3.8]
        rays = VGroup()
        for i, x in enumerate(xs):
            r = Line(line.n2p(-1), line.n2p(x), color=self.colors[i % 3], stroke_width=7)
            r.shift(UP * (0.55 * (len(xs) - i)))
            end = Dot(r.get_right(), radius=0.07, color=self.colors[i % 3])
            lab = kit.math_label(rf"(-\infty, x_{i + 1}]", size=th.SIZE_LABEL, color=self.colors[i % 3])
            lab.next_to(end, RIGHT, 0.15)
            rays.add(VGroup(r, end, lab))
        fade = Line(line.n2p(-1), line.n2p(-0.6), stroke_width=0)
        pic = VGroup(rays, line, fade)
        bullets = kit.bullets(
            [
                r"Half-lines are closed under intersection: a $\pi$-system.",
                r"They generate the Borel sets: $(a, b] = (-\infty, b] \setminus (-\infty, a]$.",
                r"Two probability measures that agree on a generating $\pi$-system agree everywhere.",
            ],
            size=th.SIZE_SMALL,
            width=6.0,
            buff=0.35,
        )
        res = kit.formula(r"F(x) = P_X((-\infty, x]) \ \text{ determines } P_X", size=th.SIZE_MATH_SMALL,
                          color=self.color)
        right = VGroup(bullets, res).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(pic, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        inter = Line(line.n2p(-1), line.n2p(xs[0]), color=th.INK, stroke_width=10).move_to(
            [rays[0][0].get_center()[0], line.get_center()[1] - 0.45, 0])
        inter_l = kit.math_label(r"\cap = (-\infty, x_1]", size=th.SIZE_LABEL, color=th.INK).next_to(inter, RIGHT, 0.15)
        with self.tell(
            "The distribution function is the law evaluated on one family of sets: the half-lines up to x. "
            "Why does that one family pin down the whole measure? "
            "First, the intersection of two half-lines is again a half-line, so the family is a π-system. "
            "Second, it generates the Borel sets: an interval from a to b is one half-line with another removed. "
            "Third, two probability measures that agree on a generating π-system agree on the σ-field it "
            "generates. "
            "So F determines the law completely, and the subject can run on a function of one real variable."
        ) as t:
            self.play(Create(line), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rays], lag_ratio=0.3), run_time=1.4)
            t.wait_until("First, the intersection")
            self.play(FadeIn(bullets[0], shift=RIGHT * 0.15), TransformFromCopy(rays[0][0], inter), FadeIn(inter_l),
                      run_time=1.2)
            t.wait_until("Second, it generates")
            self.play(FadeIn(bullets[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Third, two")
            self.play(FadeIn(bullets[2], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("So F determines")
            self.play(Write(res), run_time=1.2)

    def radon_nikodym(self):
        self.slide("radon-nikodym", "One formula, two reference measures",
                   book_section="s-densities-as-radon-nikodym-derivatives")
        top = kit.formula(r"P_X \ll \mu \ \Longrightarrow\ P_X(A) = \int_A f\,d\mu, \qquad f = \frac{dP_X}{d\mu}",
                          size=th.SIZE_MATH_SMALL)
        ax1 = kit.axes([0, 10, 1], [0, 0.3, 0.1], width=5.4, height=2.4, x_numbers=[0, 2, 4, 6, 8, 10],
                       show_y_axis=False)
        g = kit.density(ax1, lambda x: x * x * np.exp(-x) / 2, x_range=[0, 10], color=self.color, fill_opacity=0.06)
        s1 = kit.tail(ax1, g.curve, 2, 5, color=self.color, opacity=0.4)
        ax2 = kit.axes([-0.5, 10.5, 1], [0, 0.3, 0.1], width=5.4, height=2.4, x_numbers=[0, 2, 4, 6, 8, 10],
                       show_y_axis=False)
        pm = VGroup()
        for k in range(0, 11):
            p = math.exp(-3) * 3 ** k / math.factorial(k)
            inside = 2 <= k <= 5
            p0, p1 = ax2.c2p(k - 0.3, 0), ax2.c2p(k + 0.3, p)
            pm.add(Rectangle(width=p1[0] - p0[0], height=max(p1[1] - p0[1], 1e-3),
                             fill_color=self.colors[1], fill_opacity=0.5 if inside else 0.15,
                             stroke_color=self.colors[1], stroke_width=1.5).move_to((p0 + p1) / 2))
        h1 = kit.prose(r"$\mu$ = Lebesgue measure: $\int_A f(x)\,dx$, an area", size=th.SIZE_SMALL, color=self.color,
                       width=None)
        h2 = kit.prose(r"$\mu$ = counting measure: $\sum_{x \in A} f(x)$, a sum", size=th.SIZE_SMALL,
                       color=self.colors[1], width=None)
        c1 = VGroup(h1, VGroup(ax1, g, s1)).arrange(DOWN, buff=0.3)
        c2 = VGroup(h2, VGroup(ax2, pm)).arrange(DOWN, buff=0.3)
        pair = VGroup(c1, c2).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        foot = kit.prose(r"$A = [2, 5]$ in both panels. A density and a mass function are the same object: "
                         r"a Radon--Nikodym derivative.", size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        col = VGroup(top, pair, foot).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.tell(
            "Fix a dominating measure μ, one with the property that every μ-null set is also null for the law "
            "of X. "
            "The Radon-Nikodym theorem then gives a function f, unique up to μ-null sets, whose integral over "
            "any set A is the probability of A. "
            "Take μ to be Lebesgue measure, and f is the ordinary density: the probability is an area. "
            "Take μ to be counting measure on the integers, and integrating against it is summation, so f is "
            "the mass function. "
            "A density and a mass function are one object, taken against two different reference measures."
        ) as t:
            t.wait_until("The Radon-Nikodym theorem")
            self.play(Write(top), run_time=1.6)
            t.wait_until("Take μ to be Lebesgue")
            self.play(FadeIn(h1), Create(ax1), Create(g.curve), FadeIn(g.area), run_time=1.0)
            self.play(FadeIn(s1), run_time=0.6)
            t.wait_until("Take μ to be counting")
            self.play(FadeIn(h2), Create(ax2), LaggedStart(*[GrowFromEdge(b, DOWN) for b in pm], lag_ratio=0.06),
                      run_time=1.4)
            t.wait_until("A density and a mass")
            self.play(FadeIn(foot), run_time=0.8)

    def decomposition(self):
        self.slide("decomposition", "Every law has three parts", book_section="s-the-lebesgue-decomposition")
        f = kit.formula(r"P_X = a\,P_{\text{disc}} + b\,P_{\text{ac}} + c\,P_{\text{sc}}, \qquad a + b + c = 1",
                        size=th.SIZE_MATH_SMALL)
        panels = VGroup()
        specs = [
            ("Atomic", "countably many atoms", self.colors[1]),
            ("Absolutely continuous", "an ordinary density", self.color),
            ("Singular continuous", "no atoms, no density", self.colors[2]),
        ]
        for i, (name, sub, color) in enumerate(specs):
            ax = kit.axes([0, 1, 0.25], [0, 1, 0.5], width=3.4, height=2.4, x_numbers=[0, 1])
            if i == 0:
                atoms = [(0.2, 0.25), (0.45, 0.35), (0.65, 0.25), (0.8, 0.15)]  # masses sum to 1
                c = 0.0
                segs = VGroup(Line(ax.c2p(0, 0), ax.c2p(atoms[0][0], 0), color=color, stroke_width=th.STROKE_CURVE))
                for j, (x, p) in enumerate(atoms):
                    c += p
                    nx = atoms[j + 1][0] if j + 1 < len(atoms) else 1.0
                    segs.add(Line(ax.c2p(x, c), ax.c2p(nx, c), color=color, stroke_width=th.STROKE_CURVE))
                    segs.add(Dot(ax.c2p(x, c), radius=0.05, color=color))
                curve = segs
            elif i == 1:
                curve = ax.plot(lambda x: 3 * x * x - 2 * x ** 3, x_range=[0, 1, 0.01], color=color,
                                stroke_width=th.STROKE_CURVE)
            else:
                curve = cantor_path(ax, color, level=6)
            h = kit.label(name, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            s = kit.label(sub, size=th.SIZE_LABEL - 2, color=th.INK_3)
            panels.add(VGroup(h, s, VGroup(ax, curve)).arrange(DOWN, buff=0.18))
        panels.arrange(RIGHT, buff=0.55, aligned_edge=UP)
        note = kit.prose(r"Each panel is a distribution function $F$ on $[0, 1]$.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(f, panels, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.tell(
            "Here is the theorem that replaces the guess. "
            "Every probability measure on the real line splits uniquely into three parts, with weights that "
            "add to one. "
            "The atomic part lives on countably many points, and its distribution function is a staircase. "
            "The absolutely continuous part has an ordinary density, and its distribution function rises "
            "smoothly. "
            "The third part is singular continuous. It has no atoms, so its distribution function never jumps, "
            "yet it lives on a set of Lebesgue measure zero, so it has no density either. "
            "Discrete plus continuous was never the whole story."
        ) as t:
            t.wait_until("Every probability measure")
            self.play(Write(f), run_time=1.6)
            for i, cue in enumerate(["The atomic part", "The absolutely continuous", "The third part"]):
                t.wait_until(cue)
                p = panels[i]
                self.play(FadeIn(p[0]), FadeIn(p[1]), Create(p[2][0]), run_time=0.6)
                self.play(Create(p[2][1]), run_time=1.2)
            t.wait_until("Discrete plus")
            self.play(FadeIn(note), run_time=0.6)

    def cantor_set(self):
        self.slide("cantor-set", "The Cantor distribution, built from coin flips",
                   book_section="s-the-lebesgue-decomposition")
        width = 9.0
        levels = VGroup()
        for k in range(6):
            row = VGroup(*[Line([a * width, 0, 0], [b * width, 0, 0], color=self.color, stroke_width=7)
                           for a, b in kept_intervals(k)])
            row.shift(DOWN * 0.34 * k)
            levels.add(row)
        tags = VGroup(*[kit.math_label(rf"k = {k}", size=th.SIZE_LABEL - 2, color=th.INK_3)
                        .next_to(levels[k], LEFT, 0.3) for k in range(6)])
        for k in range(6):
            tags[k].set_x(-0.9)
        lens = VGroup(*[kit.math_label(rf"(2/3)^{{{k}}} = {(2 / 3) ** k:.3f}" if k else r"\text{length } 1",
                                       size=th.SIZE_LABEL - 2, color=th.INK_3)
                        .next_to(levels[k], RIGHT, 0.3) for k in range(6)])
        for k in range(6):
            lens[k].set_x(width + 1.6)
        ladder = VGroup(levels, tags, lens)
        r = kit.rng(704)
        digits = 2 * r.integers(0, 2, size=(20000, 12))
        vals = (digits * (3.0 ** -np.arange(1, 13))).sum(axis=1)
        ax = kit.axes([0, 1, 1 / 9], [0, 1, 0.5], width=width, height=1.6, x_numbers=[0, 1], show_y_axis=False)
        edges = np.linspace(0, 1, 244)
        counts, _ = np.histogram(vals + 1e-12, bins=edges)
        hist = kit.bars(ax, edges, counts / counts.max(), color=self.colors[2], fill_opacity=0.5, stroke=0.6)
        hl = kit.prose(r"20{,}000 draws of $\sum_i D_i 3^{-i}$, $D_i \in \{0, 2\}$ by fair coin flips",
                       size=th.SIZE_LABEL, color=th.INK_3, width=None)
        low = VGroup(hl, VGroup(ax, hist)).arrange(DOWN, buff=0.15)
        col = VGroup(ladder, low).arrange(DOWN, buff=0.5)
        VGroup(ax, hist).align_to(levels, LEFT)
        hl.align_to(levels, LEFT)
        self.place(col)
        with self.tell(
            "The standard example of the third kind is the Cantor distribution. "
            "Flip a fair coin for each digit of a number in base three, choosing the digit 0 or 2, never 1. "
            "The first flip puts the number in the left or the right third of the unit interval. "
            "The second puts it in the left or right third of that, and so on. "
            "After k steps, only 2 to the k intervals remain, with total length two thirds to the power k, "
            "which tends to zero. "
            "The draws pile up on a set of length zero, yet no single point ever carries positive probability."
        ) as t:
            self.play(Create(levels[0]), FadeIn(tags[0]), FadeIn(lens[0]), run_time=0.8)
            t.wait_until("The first flip")
            self.play(TransformFromCopy(levels[0], levels[1]), FadeIn(tags[1]), FadeIn(lens[1]), run_time=0.9)
            t.wait_until("The second puts")
            for k in range(2, 6):
                self.play(TransformFromCopy(levels[k - 1], levels[k]), FadeIn(tags[k]), FadeIn(lens[k]), run_time=0.7)
            t.wait_until("The draws pile")
            self.play(FadeIn(hl), Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.004),
                      run_time=2.0)

    def cantor_function(self):
        self.slide("cantor-function", "The Cantor function: continuous, flat almost everywhere",
                   book_section="s-the-lebesgue-decomposition")
        ax = kit.axes([0, 1, 1 / 9], [0, 1, 0.25], width=5.6, height=4.2, x_numbers=[0, 1], y_numbers=[0, 1])
        ylab = VGroup(
            kit.math_label(r"\tfrac12", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, 0.5), LEFT, 0.14),
        )
        path = cantor_path(ax, self.colors[2], level=7)
        plot = VGroup(ax, ylab, path)
        pts = kit.bullets(
            [
                r"Continuous and rising from $0$ to $1$: no atoms.",
                r"Constant on every removed interval: $F = \tfrac12$ on $[\tfrac13, \tfrac23]$.",
                r"Removed length $\tfrac13 + \tfrac29 + \tfrac{4}{27} + \dots = 1$, so $F' = 0$ almost everywhere.",
            ],
            size=th.SIZE_SMALL,
            width=5.8,
            buff=0.35,
        )
        row = VGroup(plot, pts).arrange(RIGHT, buff=0.7)
        self.place(row)
        flats = VGroup()
        for a, b, k in removed_intervals(4):
            y = cantor((a + b) / 2)
            flats.add(Line(ax.c2p(a, y), ax.c2p(b, y), color=self.colors[1], stroke_width=8 - k))
        with self.tell(
            "Its distribution function is the Cantor function, sometimes called the devil's staircase. "
            "It is continuous and climbs from 0 to 1, so the distribution has no atoms. "
            "But it is constant on every interval removed while building the Cantor set: one half on the "
            "middle third, a quarter and three quarters on the next two, and so on. "
            "Those removed intervals have total length one third plus two ninths plus four twenty-sevenths, "
            "and the series sums to 1. "
            "So the derivative of F is zero almost everywhere, while F itself rises from 0 to 1."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), run_time=0.6)
            self.play(Create(path), run_time=2.4)
            t.wait_until("It is continuous")
            self.play(FadeIn(pts[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("But it is constant")
            self.play(FadeIn(pts[1], shift=RIGHT * 0.15), LaggedStart(*[Create(fl) for fl in flats], lag_ratio=0.1),
                      run_time=2.0)
            t.wait_until("Those removed")
            self.play(FadeIn(pts[2], shift=RIGHT * 0.15), run_time=0.7)

    def no_density(self):
        self.slide("no-density", "Differentiating F finds nothing",
                   book_section="s-distributions-with-no-density-at-all")
        ax = kit.axes([0, 1, 1 / 9], [0, 1, 0.25], width=5.6, height=3.8, x_numbers=[0, 1], y_numbers=[0, 1])
        path = cantor_path(ax, self.colors[2], level=7)
        zero = Line(ax.c2p(0, 0), ax.c2p(1, 0), color=th.BAD, stroke_width=7)
        zl = kit.math_label(r"\int_0^x F'(t)\,dt = 0", size=th.SIZE_LABEL, color=th.BAD)
        zl.next_to(ax.c2p(0.62, 0), UP, 0.35)
        fl = kit.math_label(r"F(x)", size=th.SIZE_LABEL, color=self.colors[2]).next_to(ax.c2p(0.8, 0.82), UL, 0.1)
        plot = VGroup(ax, path, zero, zl, fl)
        d = kit.Derivation(
            [
                r"F'(x) &= 0 \quad \text{almost everywhere}",
                r"\int_0^1 F'(t)\,dt &= 0 \ne 1 = F(1) - F(0)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        n1 = kit.prose(r"If a density $f$ existed, $F(x) = \int_0^x f$ and $f = F'$ almost everywhere. "
                       r"Then $F$ would be constant. It is not.", size=th.SIZE_SMALL, color=th.INK_2, width=5.6)
        n2 = kit.prose(r"Absolute continuity is an assumption. Treating $F'$ as the density fails silently.",
                       size=th.SIZE_SMALL, color=self.color, width=5.6)
        right = VGroup(d, n1, n2).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.tell(
            "The Cantor distribution has no density at all, not merely one that is hard to write down. "
            "Try the undergraduate trick: differentiate F. "
            "The derivative is zero almost everywhere, so integrating it gives the zero function. "
            "If a density existed, it would equal the derivative almost everywhere, so F would be the integral of zero, a constant. "
            "It rises from 0 to 1, so no density exists. "
            "Nothing warns you when this happens: absolute continuity with respect to a fixed reference "
            "measure is an assumption, not a guarantee."
        ) as t:
            self.play(Create(ax), Create(path), FadeIn(fl), run_time=1.2)
            t.wait_until("The derivative is zero")
            self.play(d.show(0), Create(zero), run_time=1.0)
            self.play(d.show(1), FadeIn(zl), run_time=1.0)
            t.wait_until("If a density")
            self.play(FadeIn(n1), run_time=0.8)
            t.wait_until("Nothing warns")
            self.play(FadeIn(n2), run_time=0.8)

    def generalised_inverse(self):
        self.slide("generalised-inverse", "The generalised inverse", book_section="s-skorokhod-representation")
        ax = kit.axes([0, 4, 1], [0, 1.0, 0.2], width=6.2, height=4.0, x_numbers=[0, 1, 2, 3, 4], y_numbers=[],
                      x_label="x")
        ylab = VGroup(*[kit.math_label(s, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, v), LEFT, 0.14)
                        for v, s in [(0, "0"), (0.3, "0.3"), (0.6, "0.6"), (0.8, "0.8"), (1, "1")]])

        def F(x):
            if x < 1:
                return 0.3 * x
            if x < 2:
                return 0.6 + 0.2 * (x - 1)
            if x < 3:
                return 0.8
            return 0.8 + 0.2 * (x - 3)

        def Finv(u):
            if u <= 0.3:
                return u / 0.3
            if u <= 0.6:
                return 1.0
            if u <= 0.8:
                return 1 + (u - 0.6) / 0.2
            return 3 + (u - 0.8) / 0.2

        c = self.color
        parts = VGroup(
            Line(ax.c2p(0, 0), ax.c2p(1, 0.3), color=c, stroke_width=th.STROKE_CURVE),
            Line(ax.c2p(1, 0.6), ax.c2p(2, 0.8), color=c, stroke_width=th.STROKE_CURVE),
            Line(ax.c2p(2, 0.8), ax.c2p(3, 0.8), color=c, stroke_width=th.STROKE_CURVE),
            Line(ax.c2p(3, 0.8), ax.c2p(4, 1.0), color=c, stroke_width=th.STROKE_CURVE),
        )
        hole = Circle(radius=0.06, color=c, stroke_width=2.5, fill_color=th.CANVAS, fill_opacity=1).move_to(ax.c2p(1, 0.3))
        top = Dot(ax.c2p(1, 0.6), radius=0.06, color=c)
        plot = VGroup(ax, ylab, parts, hole, top)
        defn = kit.formula(r"F^{-1}(u) = \inf\{x : F(x) \ge u\}", size=th.SIZE_MATH_SMALL)
        n1 = kit.prose(r"A \textbf{jump} of $F$ becomes a flat stretch of $F^{-1}$: every $u \in (0.3, 0.6]$ "
                       r"maps to $1$.", size=th.SIZE_SMALL, color=th.INK_2, width=5.2)
        n2 = kit.prose(r"A \textbf{flat} stretch of $F$ becomes a jump of $F^{-1}$: from $2$ to $3$ at $u = 0.8$.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=5.2)
        right = VGroup(defn, n1, n2).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        u = ValueTracker(0.12)
        hline = always_redraw(lambda: DashedLine(ax.c2p(0, u.get_value()), ax.c2p(Finv(u.get_value()), u.get_value()),
                                                 color=self.colors[1], stroke_width=2))
        vline = always_redraw(lambda: DashedLine(ax.c2p(Finv(u.get_value()), u.get_value()),
                                                 ax.c2p(Finv(u.get_value()), 0), color=self.colors[1], stroke_width=2))
        xdot = always_redraw(lambda: Dot(ax.c2p(Finv(u.get_value()), 0), radius=0.08, color=self.colors[1]))
        with self.tell(
            "To couple random variables through one uniform draw, you need an inverse of F that survives jumps "
            "and flat stretches. "
            "Define F inverse of u as the smallest x at which F reaches u. "
            "Sweep u upwards. "
            "While u climbs through the jump of F, from 0.3 to 0.6, the inverse stays put at 1. "
            "When u reaches the flat stretch at 0.8, the inverse stops at its left end, 2, and then leaps to 3. "
            "With this definition, F inverse of a uniform draw has distribution F, whatever F looks like."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), Create(parts), FadeIn(hole), FadeIn(top), run_time=1.2)
            t.wait_until("Define F inverse")
            self.play(Write(defn), run_time=1.2)
            t.wait_until("Sweep u")
            self.add(hline, vline, xdot)
            self.play(FadeIn(xdot), run_time=0.3)
            self.play(u.animate.set_value(0.3), run_time=1.0, rate_func=linear)
            t.wait_until("While u climbs")
            self.play(u.animate.set_value(0.6), FadeIn(n1), run_time=2.0, rate_func=linear)
            t.wait_until("When u reaches")
            self.play(u.animate.set_value(0.8), run_time=1.4, rate_func=linear)
            self.play(u.animate.set_value(0.9), FadeIn(n2), run_time=1.4, rate_func=linear)

    def skorokhod(self):
        self.slide("skorokhod", "Skorokhod: one uniform drives every Xₙ", book_section="s-skorokhod-representation")
        U = 0.62
        ax = kit.axes([0, 1, 0.25], [0, 1, 0.25], width=4.8, height=4.2, x_numbers=[0, 1], y_numbers=[0, 1])
        ident = Line(ax.c2p(0, 0), ax.c2p(1, 1), color=th.INK_4, stroke_width=3)
        ulab = kit.math_label("U", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax.c2p(0, U), LEFT, 0.14)
        uline = DashedLine(ax.c2p(0, U), ax.c2p(1, U), color=self.colors[1], stroke_width=2)

        def steps(n):
            g = VGroup()
            for k in range(n):
                g.add(Line(ax.c2p(k / n, k / n), ax.c2p((k + 1) / n, k / n), color=self.color,
                           stroke_width=th.STROKE_CURVE))
            return g

        ns = [2, 3, 5, 10, 40]
        vals = [math.ceil(n * U) / n for n in ns]
        plot = VGroup(ax, ident, ulab, uline)
        rows = [[f"${n}$", f"${v:.3f}$".replace(".000", "") if v != 1 else "$1$"] for n, v in zip(ns, vals)]
        tab = kit.table(rows, header=["$n$", r"$F_n^{-1}(0.62)$"], align=["r", "r"], size=th.SIZE_SMALL, row_gap=0.16)
        st = kit.formula(r"X_n \xrightarrow{d} X \ \Longrightarrow\ Y_n = F_n^{-1}(U) \to Y = F^{-1}(U) "
                         r"\ \text{a.s.}", size=th.SIZE_MATH_SMALL)
        ex = kit.prose(r"$X_n$ uniform on $\{\tfrac1n, \dots, 1\}$, $X \sim$ Uniform$(0,1)$. Here "
                       r"$F_n^{-1}(u) = \lceil nu \rceil / n$, within $1/n$ of $u$.", size=th.SIZE_SMALL,
                       color=th.INK_3, width=12.2)
        row = VGroup(plot, tab).arrange(RIGHT, buff=1.0)
        col = VGroup(st, row, ex).arrange(DOWN, buff=0.4)
        self.place(col)
        step_objs = [steps(n) for n in ns]
        marks = [Dot(ax.c2p(v, 0), radius=0.08, color=self.colors[1]) for v in vals]
        with self.tell(
            "Convergence in distribution is a statement about laws, and it says nothing about the variables "
            "living on one probability space. "
            "Skorokhod's representation repairs this: build every variable from the same uniform draw U, "
            "through its generalised inverse. "
            "Take X n uniform on the points one over n up to 1, which converges in law to a uniform. "
            "Fix U at 0.62. For n equal to 2, F n inverse of U is 1. By n equal to 10 it is 0.7, and by 40 it is 0.625. "
            "Each lies within one over n of U, so this coupling converges almost surely, not only in "
            "distribution."
        ) as t:
            self.play(Create(ax), Create(ident), run_time=0.8)
            t.wait_until("Skorokhod's representation")
            self.play(Write(st), run_time=1.6)
            t.wait_until("Take X n")
            self.play(Create(step_objs[0]), FadeIn(ex), run_time=1.0)
            t.wait_until("Fix U at")
            self.play(Create(uline), FadeIn(ulab), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=1.0)
            t.wait_until("For n equal to 2")
            self.play(FadeIn(marks[0]), FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("By n equal to 10")
            for i in range(1, len(ns)):
                self.play(ReplacementTransform(step_objs[i - 1], step_objs[i]),
                          ReplacementTransform(marks[i - 1], marks[i]), FadeIn(VGroup(*tab.cells[i + 1])),
                          run_time=0.8)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Absolute continuity is an assumption.} Calling $F'$ the density drops any singular "
                r"component, as in some multifractal models of returns, with no error to warn you.",
                r"\textbf{The generating class must generate.} $F$ determines $P_X$ because half-lines form a "
                r"$\pi$-system generating $\mathcal{B}$; a smaller class can miss a real difference.",
                r"\textbf{Skorokhod needs a Polish space.} Explicit on $\mathbb{R}$; in general the space must be "
                r"separable and completely metrisable, or no almost-sure coupling need exist.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.4,
        )
        self.place(items, "top-left")
        with self.tell(
            "Three conditions carry this lecture, and each can fail quietly. "
            "Absolute continuity is an assumption you can violate without noticing. "
            "Differentiating F drops a singular component entirely, and such components arise in some fractal "
            "models of financial returns. "
            "The uniqueness argument needs the half-lines to form a π-system that really generates the Borel sets. "
            "Checking two laws on too small a class of sets can miss a genuine difference. "
            "And Skorokhod's theorem needs a Polish space: separable and completely metrisable. "
            "Without that structure, convergence in law need not admit an almost-sure coupling at all."
        ) as t:
            for i, cue in enumerate(["Absolute continuity is", "The uniqueness argument", "And Skorokhod's"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
