"""Chapter 18, postgraduate tier: test functions, randomisation, p-values.

Teaches from content/chapters/18-hypothesis-tests/postgrad.md. Numbers
(checked with scipy):

- X ~ Binomial(10, 0.5): P(X >= 7) = 176/1024 = 0.172, P(X >= 8) = 56/1024
  = 0.0547, P(X >= 9) = 11/1024 = 0.0107, P(X = 10) = 1/1024 = 0.001.
- Randomised test at alpha = 0.05: k* = 8, gamma = (0.05 - 11/1024) /
  (45/1024) = 0.893; size exactly 0.05. Power at p = 0.7: 0.358, against
  0.149 for the nonrandomised test that rejects only when X >= 9. Power
  function: 0.0014, 0.011, 0.05, 0.154, 0.358, 0.646, 0.909 at
  p = 0.3, ..., 0.9.
- Super-uniform p-values for that binomial, p(x) = P(X >= x):
  P(P <= 0.05) = 0.0107, P(P <= 0.1) = 0.0547, P(P <= 0.2) = 0.172,
  P(P <= 0.5) = 0.377.
- Unbiasedness, normal mean, H1: mu != mu_0, shift d = delta sqrt(n)/sigma:
  the one-sided test Z > 1.645 has power 0.016 at d = -0.5 and 0.004 at
  d = -1 (below alpha), while |Z| > 1.96 has 0.079 and 0.170.
- Optional stopping: 4000 null paths of N(0, 1) increments, kit.rng(1803),
  looking after every observation, P(|z_n| > 1.96 for some n <= N) = 0.052,
  0.195, 0.378, 0.542 for N = 1, 10, 100, 1000.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

N_BIN, P0, ALPHA = 10, 0.5, 0.05
B0 = stats.binom(N_BIN, P0)
KSTAR = 8
GAMMA = (ALPHA - B0.sf(KSTAR)) / B0.pmf(KSTAR)

_FIX = [("H₀", "H nought"), ("H₁", "H one"), ("Θ₀", "theta nought"), ("θ₀", "theta nought"),
        ("θ₁", "theta one"), ("μ₀", "mew nought"), ("φ", "fie"), ("k*", "k star"), ("γ", "gamma")]


def voice(text: str) -> str:
    """The spoken form of `text`, with the chapter's symbols read aloud."""
    out = []
    for s in split_sentences(text):
        for a, b in _FIX:
            s = s.replace(a, b)
        out.append(spoken(s))
    return " ".join(out)


def pmf_bars(ax, probs, color, opacity=0.3, width=0.7):
    """Bars of a mass function on 0..len(probs)-1, in axis coordinates."""
    group = VGroup()
    for k, h in enumerate(probs):
        p0, p1 = ax.c2p(k - width / 2, 0), ax.c2p(k + width / 2, h)
        r = Rectangle(width=p1[0] - p0[0], height=max(p1[1] - p0[1], 1e-3), fill_color=color,
                      fill_opacity=opacity, stroke_color=color, stroke_width=1.5)
        r.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
        group.add(r)
    return group


def edge_axes(ax):
    """Moves an axis line that would cross the plot's interior to the plot's edge.

    Manim draws each axis through the origin. When the origin is inside the
    plot, the line splits the plot while the kit's tick numbers sit at the
    edge, so this hides that line and draws one along the edge instead.
    """
    (x0, x1), (y0, y1) = ax.x_range[:2], ax.y_range[:2]
    if y0 < 0 < y1:
        ax.x_axis.set_opacity(0)
        ax.add(Line(ax.c2p(x0, y0), ax.c2p(x1, y0), color=th.INK_3, stroke_width=th.STROKE_AXIS))
    if x0 < 0 < x1 and ax.y_axis.get_stroke_opacity() > 0:
        ax.y_axis.set_opacity(0)
        ax.add(Line(ax.c2p(x0, y0), ax.c2p(x0, y1), color=th.INK_3, stroke_width=th.STROKE_AXIS))
    return ax


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kw):
        return super().narrate(text, say=say or voice(text), **kw)

    def construct(self):
        self.title_slide(
            narration=(
                "Hypothesis tests, as functions on the sample space. When is a difference big enough to "
                "believe?"
            )
        )
        self.where_it_breaks()
        self.test_function()
        self.power_function()
        self.sizes_in_steps()
        self.randomise()
        self.unbiased()
        self.similar_invariant()
        self.p_random()
        self.super_uniform()
        self.peeking()
        self.fisher_np()
        self.closing_slide(
            [
                r"A test is $\phi: \mathcal X \to [0,1]$; its power function $\beta(\theta) = \mathbb E_\theta"
                r"[\phi(X)]$ says everything.",
                r"Discrete data: randomise on the boundary to hit size $\alpha$ exactly.",
                r"Unbiased, similar, and invariant tests narrow the search.",
                r"Discrete p-values are super-uniform; peeking breaks the size guarantee.",
            ],
            narration=(
                "Here is what to keep. A test is a function from the sample space to the unit interval, and its "
                "power function describes everything about it. "
                "With discrete data, randomising at one boundary point hits the size exactly. "
                "Unbiasedness, similarity, and invariance narrow the search for a good test. "
                "A discrete null makes the p-value super-uniform, and optional stopping breaks the fixed-α "
                "guarantee altogether. "
                "The next chapter asks which of the many valid tests is the most powerful."
            ),
            stepping_up=(
                "The research lecture introduces e-values and test martingales, which stay valid under "
                "continuous monitoring, and follows testing into machine learning."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def where_it_breaks(self):
        self.slide("where-it-breaks", "Where the rejection region breaks", book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"A test is a region $R$; its size is $\sup_{\theta \in \Theta_0} P_\theta(X \in R)$; the power "
            r"function equals the size on $\Theta_0$; a continuous null makes the p-value $\mathrm{Uniform}(0,1)$.",
            self.tier, title="Already in hand", width=12.4, size=th.SIZE_SMALL,
        )
        ax = kit.axes([5.5, 10.5, 1], [0, 0.42, 0.1], width=6.4, height=2.8, x_numbers=[6, 7, 8, 9, 10],
                      y_numbers=[0, 0.1, 0.2, 0.3, 0.4], decimals=1, x_label=r"k")
        tails = [B0.sf(k - 1) for k in range(6, 11)]
        steps = VGroup(*[Dot(ax.c2p(k, v), radius=0.08, color=self.color) for k, v in zip(range(6, 11), tails)])
        stems = VGroup(*[Line(ax.c2p(k, 0), ax.c2p(k, v), color=self.color, stroke_width=3)
                         for k, v in zip(range(6, 11), tails)])
        aline = DashedLine(ax.c2p(5.5, ALPHA), ax.c2p(10.5, ALPHA), color=th.BAD, stroke_width=2.5)
        atag = kit.math_label(r"\alpha = 0.05", color=th.BAD).next_to(ax.c2p(10.5, ALPHA), UP, buff=0.1)
        atag.shift(LEFT * 0.6)
        ylab = kit.math_label(r"P_{0.5}(X \ge k)", color=th.INK_3).next_to(ax, UP, buff=0.1).align_to(ax, LEFT)
        plot = VGroup(ax, stems, steps, aline, atag, ylab)
        note = kit.prose(
            r"$X \sim \mathrm{Binomial}(10, 0.5)$. The achievable sizes $P(X \ge k)$ jump from $0.0547$ to "
            r"$0.0107$: no region of the form $\{X \ge k\}$ has size $0.05$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=5.2,
        )
        row = VGroup(plot, note).arrange(RIGHT, buff=0.6)
        col = VGroup(known, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "The undergraduate tier built a test as a rejection region carved from a known sampling "
            "distribution. "
            "That works when the sample space is rich enough to put the boundary anywhere. "
            "It breaks the moment the data are discrete. "
            "Take ten tosses of a fair coin and reject for many heads. "
            "The achievable sizes form a finite set: about 0.17, then 0.055, then 0.011. "
            "The target 0.05 falls strictly between two of them, and no rejection region hits it. "
            "This lecture replaces the region with an object general enough to survive that."
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Take ten tosses")
            self.play(Create(ax), FadeIn(ylab), run_time=0.8)
            t.wait_until("The achievable sizes")
            self.play(LaggedStart(*[AnimationGroup(Create(s), FadeIn(d)) for s, d in zip(stems, steps)],
                                  lag_ratio=0.3), run_time=1.8)
            t.wait_until("The target 0.05")
            self.play(Create(aline), FadeIn(atag), FadeIn(note), run_time=1.0)

    def test_function(self):
        self.slide("test-function", "A test is a function", book_section="s-a-test-as-a-function")
        defn = kit.callout(
            "definition",
            r"A \textbf{test function} $\phi: \mathcal X \to [0,1]$ gives the probability of rejecting $H_0$ "
            r"on data $x$. It is \textbf{nonrandomised} if $\phi(x) \in \{0, 1\}$ for every $x$, with "
            r"$R = \{x : \phi(x) = 1\}$; otherwise it is \textbf{randomised}: on such an $x$, flip an "
            r"independent coin with bias $\phi(x)$.",
            self.tier, width=12.4, size=th.SIZE_SMALL,
        )
        ax = kit.axes([-0.5, 10.5, 1], [0, 1.1, 0.5], width=8.0, height=2.5, x_numbers=list(range(11)),
                      y_numbers=[0, 1], x_label=r"x", y_label=r"\phi(x)")
        edge_axes(ax)
        vals = [0.0] * 8 + [1.0, 1.0, 1.0]
        hard = pmf_bars(ax, [max(v, 0.0) for v in vals], th.INK_3, opacity=0.25)
        soft_vals = [0.0] * 8 + [GAMMA, 1.0, 1.0]
        soft = pmf_bars(ax, soft_vals, self.color, opacity=0.35)
        gtag = kit.math_label(r"\phi(8) = \gamma", color=self.color).next_to(soft[8], LEFT, buff=0.15)
        gtag.shift(UP * 0.35)
        cap = VGroup(kit.prose("nonrandomised: an indicator", size=th.SIZE_LABEL, color=th.INK_3, width=None),
                     kit.prose("randomised: one value strictly between", size=th.SIZE_LABEL, color=self.color,
                               width=None)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, hard, soft, gtag), cap).arrange(RIGHT, buff=0.5)
        col = VGroup(defn, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Generalise the rejection region to a test function, φ, from the sample space to the unit "
            "interval. "
            "φ of x is the probability of rejecting the null when you observe x. "
            "A nonrandomised test only takes the values zero and one, and recovers the region as the set where "
            "φ is one. "
            "A randomised test takes a value strictly between somewhere. "
            "On observing that data, you flip an independent coin with that bias to decide."
        ) as t:
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=1.0)
            t.wait_until("A nonrandomised test")
            self.play(Create(ax), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hard], lag_ratio=0.05), FadeIn(cap[0]),
                      run_time=1.2)
            t.wait_until("A randomised test")
            self.play(FadeOut(hard), FadeIn(soft), FadeIn(gtag), FadeIn(cap[1]), run_time=1.2)

    def power_function(self):
        self.slide("power-function", "The power function says everything", book_section="s-a-test-as-a-function")
        f = kit.formula(r"\beta(\theta) = \mathbb{E}_\theta[\phi(X)]")
        ax = kit.axes([-3, 3, 1], [0, 1.05, 0.25], width=7.0, height=3.4, x_numbers=[-2, 0, 2],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"\theta")
        edge_axes(ax)
        # A one-sided normal-mean test, theta measured in standard errors from theta_0 = 0.
        za = stats.norm.isf(ALPHA)
        curve = ax.plot(lambda d: stats.norm.sf(za - d), x_range=[-3, 3, 0.01], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        null_zone = Rectangle(width=ax.c2p(0, 0)[0] - ax.c2p(-3, 0)[0], height=ax.c2p(0, 1.05)[1] - ax.c2p(0, 0)[1],
                              fill_color=th.INK_4, fill_opacity=0.1, stroke_width=0)
        null_zone.move_to([(ax.c2p(-3, 0)[0] + ax.c2p(0, 0)[0]) / 2, (ax.c2p(0, 0)[1] + ax.c2p(0, 1.05)[1]) / 2, 0])
        ztag = kit.math_label(r"\Theta_0", color=th.INK_3).move_to(ax.c2p(-1.5, 0.85))
        top = Dot(ax.c2p(0, ALPHA), radius=0.08, color=th.BAD)
        ttag = kit.math_label(r"\sup_{\Theta_0} \beta = \alpha", color=th.BAD).next_to(top, UL, buff=0.1)
        p1 = Dot(ax.c2p(2, stats.norm.sf(za - 2)), radius=0.08, color=self.color)
        p1tag = kit.math_label(r"\beta(\theta_1)", color=self.color).next_to(p1, RIGHT, buff=0.12)
        plot = VGroup(null_zone, ax, curve, ztag, top, ttag, p1, p1tag)
        notes = kit.bullets(
            [r"\textbf{Size}: $\sup_{\theta \in \Theta_0} \beta(\theta)$.",
             r"\textbf{Level}: any bound you claim for the size.",
             r"\textbf{Power} at $\theta_1 \in \Theta_1$: $\beta(\theta_1)$.",
             r"Two tests with the same power function are, for this theory, the same test."],
            size=th.SIZE_SMALL, width=4.8, buff=0.3,
        )
        right = VGroup(f, notes).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Every property of a test is a property of its power function: the expected value of φ under θ. "
            "Here is one for a one-sided test, with the null region shaded. "
            "The size is the largest value the power function takes on the null. "
            "The level is any upper bound you claim for that size. "
            "The power against a particular alternative θ₁ is the height of the curve there. "
            "Two tests with identical power functions are, for every purpose this framework cares about, the "
            "same test."
        ) as t:
            self.play(Write(f), run_time=1.0)
            t.wait_until("Here is one")
            self.play(FadeIn(null_zone), Create(ax), FadeIn(ztag), run_time=0.8)
            self.play(Create(curve), run_time=1.4)
            t.wait_until("The size is")
            self.play(FadeIn(top, scale=0.5), FadeIn(ttag), FadeIn(notes[0]), run_time=0.8)
            t.wait_until("The level is")
            self.play(FadeIn(notes[1]), run_time=0.6)
            t.wait_until("The power against")
            self.play(FadeIn(p1, scale=0.5), FadeIn(p1tag), FadeIn(notes[2]), run_time=0.8)
            t.wait_until("Two tests with")
            self.play(FadeIn(notes[3]), run_time=0.6)

    def sizes_in_steps(self):
        self.slide("sizes-in-steps", "Discrete data: sizes come in steps",
                   book_section="s-randomised-tests-and-exact-size")
        ax = kit.axes([-0.5, 10.5, 1], [0, 0.27, 0.05], width=8.4, height=3.6, x_numbers=list(range(11)),
                      y_numbers=[0, 0.1, 0.2], decimals=1, x_label=r"x")
        edge_axes(ax)
        probs = [B0.pmf(k) for k in range(11)]
        bars = pmf_bars(ax, probs, th.INK_3, opacity=0.2)
        title = kit.math_label(r"P_{0.5}(X = x),\ \ X \sim \mathrm{Binomial}(10,\ p)", color=th.INK_3)
        title.next_to(ax, UP, buff=0.1).align_to(ax, LEFT)
        plot = VGroup(ax, bars, title)
        rows = [[r"$\{X \ge 9\}$", r"$11/1024 \approx 0.0107$"], [r"$\{X \ge 8\}$", r"$56/1024 \approx 0.0547$"]]
        tab = kit.table(rows, header=["Region", "Size"], align=["l", "r"], size=th.SIZE_SMALL)
        gap = kit.prose(r"$\alpha = 0.05$ sits strictly between.", size=th.SIZE_SMALL, color=th.BAD, width=4.0)
        side = VGroup(tab, gap).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Here is the standard example. "
            "X is binomial with 10 trials, and you test p equal to a half against p above a half. "
            "Under the null, the mass function is symmetric about 5. "
            "Rejecting on 9 or 10 heads has size 11 over 1024, about 0.011. "
            "Adding 8 heads raises the size to 56 over 1024, about 0.055. "
            "The target 0.05 falls between the two, so no nonrandomised test of this shape has size exactly "
            "0.05."
        ) as t:
            t.wait_until("X is binomial")
            self.play(Create(ax), FadeIn(title), run_time=0.8)
            t.wait_until("Under the null")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.06), run_time=1.4)
            t.wait_until("Rejecting on 9")
            self.play(bars[9].animate.set_fill(th.BAD, 0.5).set_stroke(th.BAD),
                      bars[10].animate.set_fill(th.BAD, 0.5).set_stroke(th.BAD),
                      FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("Adding 8 heads")
            self.play(bars[8].animate.set_fill(th.BAD, 0.5).set_stroke(th.BAD), FadeIn(VGroup(*tab.cells[2])),
                      run_time=1.0)
            t.wait_until("The target 0.05")
            self.play(FadeIn(gap), run_time=0.7)

    def randomise(self):
        self.slide("randomise", "Randomise at the boundary", book_section="s-randomised-tests-and-exact-size")
        ax = kit.axes([5.5, 10.5, 1], [0, 0.07, 0.01], width=5.4, height=3.4, x_numbers=[6, 7, 8, 9, 10],
                      y_numbers=[0, 0.02, 0.04, 0.06], decimals=2, x_label=r"x")
        probs = [B0.pmf(k) for k in range(11)]
        # Bars for x = 6..10 only (x = 6, 7 are too tall for this axis and stay out of view).
        full = VGroup()
        for k in (9, 10):
            p0, p1 = ax.c2p(k - 0.35, 0), ax.c2p(k + 0.35, probs[k])
            full.add(Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=th.BAD, fill_opacity=0.5,
                               stroke_color=th.BAD, stroke_width=1.5).move_to([(p0[0] + p1[0]) / 2,
                                                                               (p0[1] + p1[1]) / 2, 0]))
        p0, p1 = ax.c2p(8 - 0.35, 0), ax.c2p(8 + 0.35, probs[8])
        outline = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_opacity=0, stroke_color=th.INK_3,
                            stroke_width=1.5).move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
        g = ValueTracker(0.0)
        part = always_redraw(lambda: Rectangle(
            width=p1[0] - p0[0], height=max((p1[1] - p0[1]) * g.get_value(), 1e-3), fill_color=self.color,
            fill_opacity=0.55, stroke_width=0).move_to([(p0[0] + p1[0]) / 2,
                                                        p0[1] + (p1[1] - p0[1]) * g.get_value() / 2, 0]))
        gtag = kit.math_label(r"\gamma \approx 0.893", color=self.color).next_to(outline, LEFT, buff=0.15)
        plot = VGroup(ax, outline, full, gtag)
        d = kit.Derivation(
            [
                r"\gamma &= \frac{\alpha - P_{p_0}(X > k^\ast)}{P_{p_0}(X = k^\ast)}",
                r"&= \frac{0.05 - 11/1024}{45/1024} \approx 0.893",
                r"\text{size} &= P(X > 8) + \gamma\,P(X = 8) = 0.05",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        rule = kit.prose(r"Reject if $X \ge 9$; if $X = 8$, reject with probability $\gamma$; else keep $H_0$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=6.6)
        pw = kit.prose(r"Power at $p = 0.7$: $0.358$, against $0.149$ for rejecting only when $X \ge 9$.",
                       size=th.SIZE_LABEL, color=th.INK_3, width=6.6)
        right = VGroup(rule, d, pw).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The fix is to randomise at the boundary. "
            "Take k*, the largest k whose upper tail is still at least α: here, 8. "
            "Reject outright above 8, never reject below 8, and at exactly 8 reject with probability γ. "
            "Choose γ to fill the gap: α minus the probability above 8, over the probability at 8. "
            "That is about 0.893. "
            "The size is then exactly 0.05 by construction. "
            "Against p equal to 0.7, this test has power about 0.36, where rejecting only on 9 or 10 has 0.15. "
            "Randomisation is a device for hitting an exact target. In applied work you report the exact "
            "p-value and a conservative decision instead."
        ) as t:
            self.play(Create(ax), Create(outline), run_time=0.8)
            t.wait_until("Take k*")
            self.play(FadeIn(rule), run_time=0.6)
            t.wait_until("Reject outright")
            self.play(FadeIn(full), run_time=0.8)
            t.wait_until("Choose γ")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("That is about")
            self.add(part)
            self.play(g.animate.set_value(GAMMA), d.show(1), FadeIn(gtag), run_time=1.4)
            t.wait_until("The size is then")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Against p equal")
            self.play(FadeIn(pw), run_time=0.7)

    def unbiased(self):
        self.slide("unbiased", "Unbiased tests never favour the null", book_section=(
            "s-restricting-the-class-unbiased-similar-and-invariant-tests"))
        ax = kit.axes([-3, 3, 1], [0, 1.05, 0.25], width=7.4, height=3.6, x_numbers=[-2, 0, 2],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"\delta\sqrt{n}/\sigma")
        edge_axes(ax)
        one = ax.plot(lambda d: stats.norm.sf(1.645 - d), x_range=[-3, 3, 0.01], color=th.BAD,
                      stroke_width=th.STROKE_CURVE)
        two = ax.plot(lambda d: stats.norm.sf(1.96 - d) + stats.norm.cdf(-1.96 - d), x_range=[-3, 3, 0.01],
                      color=self.color, stroke_width=th.STROKE_CURVE)
        aline = DashedLine(ax.c2p(-3, ALPHA), ax.c2p(3, ALPHA), color=th.INK_4, stroke_width=2)
        atag = kit.math_label(r"\alpha", color=th.INK_3).next_to(ax.c2p(-3, ALPHA), LEFT, buff=0.1)
        key = kit.legend([(r"Z > 1.645\ \text{(biased here)}", th.BAD), (r"|Z| > 1.96\ \text{(unbiased)}",
                                                                          self.color)])
        key.move_to(ax.c2p(0, 0.86))
        plot = VGroup(ax, aline, atag, one, two, key)
        defn = kit.callout(
            "definition",
            r"Unbiased at level $\alpha$: $\beta(\theta) \le \alpha$ on $\Theta_0$ and $\beta(\theta) \ge \alpha$ "
            r"on $\Theta_1$. It is at least as likely to reject when $H_1$ holds as when $H_0$ does.",
            self.tier, width=4.9, size=th.SIZE_SMALL,
        )
        row = VGroup(plot, defn).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Searching every test of the right size is too large a search: no single test is most powerful "
            "against every alternative. "
            "So the theory restricts the class, and asks for the best test inside it. "
            "The first restriction is unbiasedness: the power must be at least α everywhere on the "
            "alternative. "
            "Take the two-sided problem for a normal mean. "
            "The one-sided test has its size right, but on the left its power drops below α. "
            "It is more likely to reject when the null holds than when this alternative does. "
            "The equal-tailed test never dips below α, so it is unbiased."
        ) as t:
            t.wait_until("The first restriction")
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Take the two-sided")
            self.play(Create(ax), Create(aline), FadeIn(atag), run_time=0.8)
            t.wait_until("The one-sided test")
            self.play(Create(one), FadeIn(key[0]), run_time=1.4)
            t.wait_until("It is more likely")
            self.play(Indicate(one, color=th.BAD, scale_factor=1.0), run_time=1.0)
            t.wait_until("The equal-tailed")
            self.play(Create(two), FadeIn(key[1]), run_time=1.4)

    def similar_invariant(self):
        self.slide("similar-invariant", "Similar and invariant tests", book_section=(
            "s-restricting-the-class-unbiased-similar-and-invariant-tests"))
        sim = kit.callout(
            "definition",
            r"$\beta(\theta) = \alpha$ exactly on the boundary of $\Theta_0$, not merely $\le \alpha$. With a "
            r"nuisance parameter, conditioning on a statistic sufficient for it often gives a test whose "
            r"conditional law does not depend on it: the standard route to similar, and then most powerful, "
            r"tests.",
            self.tier, title="Similar", width=12.4, size=th.SIZE_SMALL,
        )
        inv = kit.callout(
            "definition",
            r"$\phi(gx) = \phi(x)$ for every $g$ in a group $G$ that maps $\Theta_0$ to itself and $\Theta_1$ to "
            r"itself. Testing two variances is unchanged by rescaling both samples by one constant, so the test "
            r"should be too.",
            self.tier, title="Invariant", width=12.4, size=th.SIZE_SMALL,
        )
        demo = kit.formula(r"\frac{s_1^2}{s_2^2}", r"\;\to\;", r"\frac{(c\,s_1)^2}{(c\,s_2)^2}", r"=",
                           r"\frac{s_1^2}{s_2^2}", size=th.SIZE_MATH_SMALL)
        col = VGroup(sim, inv, demo).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Two more restrictions do similar work. "
            "A test is similar on the boundary of the null if its power is exactly α there, not merely at most "
            "α. "
            "This matters when the null carries a nuisance parameter. Conditioning on a statistic sufficient "
            "for it often yields a test whose conditional distribution does not depend on it at all. "
            "A test is invariant under a group of transformations that leave both hypotheses unchanged. "
            "Testing whether two variances are equal does not change if you rescale both samples by the same "
            "constant, and the variance ratio does not change either. "
            "Restricting to invariant tests builds in a symmetry the problem already has."
        ) as t:
            t.wait_until("A test is similar")
            self.play(FadeIn(sim, shift=UP * 0.1), run_time=0.9)
            t.wait_until("A test is invariant")
            self.play(FadeIn(inv, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Testing whether two")
            self.play(FadeIn(demo[0]), run_time=0.5)
            self.play(FadeIn(demo[1:3]), run_time=0.8)
            self.play(FadeIn(demo[3:]), run_time=0.8)

    def p_random(self):
        self.slide("p-random", "The p-value is a random variable", book_section="s-p-values-as-random-variables")
        f = kit.formula(r"p(x) = \sup_{\theta \in \Theta_0} P_\theta\big(T(X) \ge T(x)\big)", size=th.SIZE_MATH_SMALL)
        sub = kit.prose(r"Large $T$ favours $H_1$. Before the data arrive, $P = p(X)$ is random.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=6.4)
        ax = kit.axes([0, 1, 0.25], [0, 1, 0.25], width=4.4, height=4.0, x_numbers=[0, 0.5, 1], y_numbers=[0.5, 1],
                      decimals=1, x_label=r"u", y_label=r"P_\theta(P \le u)")
        diag = ax.plot(lambda u: u, x_range=[0, 1, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        ctag = kit.prose(r"continuous null: $P_\theta(P \le u) = u$", size=th.SIZE_LABEL, color=self.color,
                         width=None)
        ctag.next_to(ax, DOWN, buff=0.55)
        plot = VGroup(ax, diag, ctag)
        why = kit.prose(r"Then ``reject when $p \le \alpha$'' has size exactly $\alpha$.", size=th.SIZE_SMALL,
                        color=th.INK_2, width=5.6)
        right = VGroup(f, sub, why).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(right, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Define the p-value as a function of the data: the largest probability, over the null, of a test "
            "statistic at least as large as the one observed. "
            "Before the data are seen, P equals p of X, and it is itself a random variable. "
            "Its distribution under the null is what makes the rule reject when p is at most α behave as it "
            "does. "
            "Under a continuous null, P is exactly uniform: the probability that P is at most u is u, the "
            "diagonal. "
            "So that rule has size exactly α."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("Before the data")
            self.play(FadeIn(sub), run_time=0.7)
            t.wait_until("Under a continuous")
            self.play(Create(ax), run_time=0.7)
            self.play(Create(diag), FadeIn(ctag), run_time=1.2)
            t.wait_until("So that rule")
            self.play(FadeIn(why), run_time=0.7)

    def super_uniform(self):
        self.slide("super-uniform", "Discrete nulls make p-values super-uniform",
                   book_section="s-p-values-as-random-variables")
        ax = kit.axes([0, 1, 0.25], [0, 1, 0.25], width=4.8, height=4.2, x_numbers=[0, 0.5, 1], y_numbers=[0.5, 1],
                      decimals=1, x_label=r"u", y_label=r"P(P \le u)")
        diag = ax.plot(lambda u: u, x_range=[0, 1, 0.01], color=th.INK_4, stroke_width=2.5)
        pv = np.array([B0.sf(x - 1) for x in range(N_BIN + 1)])
        mass = np.array([B0.pmf(x) for x in range(N_BIN + 1)])

        def cdf(u):
            return float(mass[pv <= u + 1e-12].sum())

        jumps = sorted(set(np.round(pv, 12)))
        segs = VGroup()
        prev = 0.0
        for j in jumps + [1.0]:
            lo, hi = prev, min(j, 1.0)
            if hi > lo:
                y = cdf(lo)
                segs.add(Line(ax.c2p(lo, y), ax.c2p(hi, y), color=self.color, stroke_width=th.STROKE_CURVE))
            prev = hi
        dots = VGroup(*[Dot(ax.c2p(j, cdf(j)), radius=0.055, color=self.color) for j in jumps])
        plot = VGroup(ax, diag, segs, dots)
        tab = kit.table(
            [[r"$0.05$", r"$0.0107$"], [r"$0.10$", r"$0.0547$"], [r"$0.20$", r"$0.172$"], [r"$0.50$", r"$0.377$"]],
            header=[r"$u$", r"$P(P \le u)$"], align=["l", "r"], size=th.SIZE_SMALL,
        )
        cap = kit.prose(r"$X \sim \mathrm{Binomial}(10, 0.5)$, $p(x) = P(X \ge x)$.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=4.8)
        f = kit.formula(r"P_\theta(P \le u) \le u", size=th.SIZE_MATH_SMALL, color=self.color)
        note = kit.prose(r"Still valid, but no longer exactly calibrated for combining or comparing p-values.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=5.0)
        side = VGroup(cap, f, tab, note).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Under a discrete null, the p-value can only take finitely many values. "
            "For the binomial test, its distribution function is a staircase, and the staircase sits on or "
            "below the diagonal. "
            "That is super-uniformity: for every u, the probability that P is at most u is at most u. "
            "For example, P is at most 0.05 with probability only 0.0107. "
            "The rule reject when p is at most α still has size at most α, so the decision stays valid. "
            "What is lost is exact calibration, which a procedure that combines or compares several p-values "
            "relies on."
        ) as t:
            self.play(Create(ax), Create(diag), FadeIn(cap), run_time=0.9)
            t.wait_until("For the binomial")
            self.play(LaggedStart(*[Create(s) for s in segs], lag_ratio=0.15), FadeIn(dots), run_time=2.0)
            t.wait_until("That is super-uniformity")
            self.play(Write(f), run_time=1.0)
            t.wait_until("For example")
            self.play(FadeIn(tab.rules), *[FadeIn(VGroup(*r)) for r in tab.cells], run_time=1.0)
            t.wait_until("What is lost")
            self.play(FadeIn(note), run_time=0.7)

    def peeking(self):
        self.slide("peeking", "Peeking until significant", book_section="s-where-the-conditions-bite")
        r = kit.rng(1803)
        paths, nmax = 4000, 1000
        x = r.normal(size=(paths, nmax))
        ns = np.arange(1, nmax + 1)
        z = np.cumsum(x, axis=1) / np.sqrt(ns)
        crossed = np.maximum.accumulate(np.abs(z) > 1.96, axis=1)
        frac = crossed.mean(axis=0)
        ax = kit.axes([0, 3, 1], [-4, 4, 2], width=6.0, height=3.4, y_numbers=[-2, 0, 2],
                      x_label=r"\log_{10} n", x_numbers=[0, 1, 2, 3], y_label=r"z_n")
        edge_axes(ax)
        band = VGroup(DashedLine(ax.c2p(0, 1.96), ax.c2p(3, 1.96), color=th.BAD, stroke_width=2),
                      DashedLine(ax.c2p(0, -1.96), ax.c2p(3, -1.96), color=th.BAD, stroke_width=2))
        lx = np.log10(ns)
        idx = np.unique(np.round(np.geomspace(1, nmax, 160)).astype(int)) - 1
        lines = VGroup()
        for i in range(12):
            pts = [ax.c2p(lx[j], float(np.clip(z[i, j], -4, 4))) for j in idx]
            colour = th.BAD if crossed[i, -1] else th.INK_4
            lines.add(VMobject(stroke_color=colour, stroke_width=2, stroke_opacity=0.8).set_points_as_corners(pts))
        left = VGroup(ax, band, lines)
        ax2 = kit.axes([0, 3, 1], [0, 0.7, 0.1], width=5.2, height=3.4, y_numbers=[0, 0.2, 0.4, 0.6], decimals=1,
                       x_label=r"\log_{10} n", x_numbers=[0, 1, 2, 3])
        curve = VMobject(stroke_color=th.BAD, stroke_width=th.STROKE_CURVE).set_points_as_corners(
            [ax2.c2p(lx[j], frac[j]) for j in idx])
        aline = DashedLine(ax2.c2p(0, ALPHA), ax2.c2p(3, ALPHA), color=th.INK_4, stroke_width=2)
        marks = VGroup()
        for n_ in (10, 100, 1000):
            v = frac[n_ - 1]
            dot = Dot(ax2.c2p(np.log10(n_), v), radius=0.07, color=th.BAD)
            tag = kit.math_label(f"{v:.2f}", color=th.BAD).next_to(dot, UL, buff=0.08)
            marks.add(VGroup(dot, tag))
        ylab = kit.prose(r"share of null paths that have crossed", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        ylab.next_to(ax2, UP, buff=0.15).align_to(ax2, LEFT)
        right = VGroup(ax2, aline, curve, marks, ylab)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        cap = kit.prose(r"$H_0$ true throughout; the running $z$ statistic checked after every observation.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        col = VGroup(row, cap).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "The fixed-α guarantee is a statement about one stopping rule: n fixed in advance, and one test. "
            "Now suppose you monitor the running z statistic and stop as soon as it crosses 1.96. "
            "Here are twelve paths with the null true. Several of them cross at some point. "
            "Count the share of four thousand null paths that have crossed by each n. "
            "After 10 looks it is about 0.2, after 100 about 0.38, and after a thousand more than half. "
            "Under the null, the running statistic crosses any fixed threshold infinitely often with "
            "probability one, so peeking drives the true Type I error rate towards one. "
            "The fixed-α framework does not become approximate here. It stops describing the procedure."
        ) as t:
            t.wait_until("Here are twelve")
            self.play(Create(ax), Create(band), FadeIn(cap), run_time=0.8)
            self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.1), run_time=2.4)
            t.wait_until("Count the share")
            self.play(Create(ax2), Create(aline), FadeIn(ylab), run_time=0.8)
            self.play(Create(curve), run_time=1.8)
            t.wait_until("After 10 looks")
            self.play(LaggedStart(*[FadeIn(m) for m in marks], lag_ratio=0.4), run_time=1.4)

    def fisher_np(self):
        self.slide("fisher-np", "Fisher and Neyman–Pearson ask different questions",
                   book_section="s-where-the-conditions-bite")
        fisher = kit.callout(
            "note",
            r"A continuous measure of how incompatible \textit{this} dataset is with \textit{this} null, read "
            r"after the data, with no fixed alternative or threshold.",
            self.tier, title="Fisher: evidence", width=6.0, size=th.SIZE_SMALL,
        )
        np_ = kit.callout(
            "result",
            r"Fix $\alpha$, choose $R$, ideally most powerful against a stated alternative. The guarantee is "
            r"the rule's long-run error rate, not the strength of any one result.",
            self.tier, title="Neyman–Pearson: decision", width=6.0, size=th.SIZE_SMALL,
        )
        top = VGroup(fisher, np_).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        cards = VGroup()
        for txt, verdict, colour in (("0.0001", "reject", th.BAD), ("0.048", "reject", th.BAD),
                                     ("0.052", "do not reject", th.GOOD)):
            val = kit.math_label(rf"p = {txt}", size=th.SIZE_BODY, color=th.INK)
            ver = kit.label(verdict, size=th.SIZE_LABEL, color=colour)
            inner = VGroup(val, ver).arrange(DOWN, buff=0.15)
            box = RoundedRectangle(width=2.9, height=inner.height + 0.4, corner_radius=0.1, fill_color=th.SUNK,
                                   fill_opacity=1, stroke_width=0)
            inner.move_to(box)
            cards.add(VGroup(box, inner))
        cards.arrange(RIGHT, buff=0.5)
        b_np = Brace(VGroup(cards[0], cards[1]), UP, color=self.color, buff=0.12)
        l_np = kit.label("Neyman–Pearson at α = 0.05: the same verdict", size=th.SIZE_LABEL, color=self.color)
        l_np.next_to(b_np, UP, buff=0.1)
        b_f = Brace(VGroup(cards[1], cards[2]), DOWN, color=th.INK_3, buff=0.12)
        l_f = kit.label("Fisher: nearly the same evidence", size=th.SIZE_LABEL, color=th.INK_3)
        l_f.next_to(b_f, DOWN, buff=0.1)
        pic = VGroup(cards, b_np, l_np, b_f, l_f)
        cap = kit.prose(r"Reporting ``$p = 0.048$, significant'' borrows Fisher's number to answer Neyman's "
                        r"question.", size=th.SIZE_SMALL, color=th.INK_2, width=12.4)
        col = VGroup(top, pic, cap).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "The second place the conditions bite is in what a p-value means. "
            "Fisher's use is evidential: a continuous measure of how incompatible one dataset is with one null, "
            "read after the data, with no fixed alternative. "
            "Neyman and Pearson built a decision procedure fixed before the data: choose α and a region, and "
            "interpret the guarantee as a long-run error rate. "
            "Take three p-values. "
            "A fixed-α rule is indifferent between 0.048 and 0.0001, since both fall in the same rejection "
            "region, but it gives opposite verdicts at 0.048 and 0.052. "
            "An evidential reading treats 0.048 and 0.052 as nearly the same evidence. "
            "Reporting p equal to 0.048, significant, borrows Fisher's number to answer Neyman's question, "
            "which is why the same p-value gets criticised from both sides."
        ) as t:
            t.wait_until("Fisher's use")
            self.play(FadeIn(fisher, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Neyman and Pearson")
            self.play(FadeIn(np_, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Take three")
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in cards], lag_ratio=0.3), run_time=1.2)
            t.wait_until("A fixed-α rule")
            self.play(GrowFromCenter(b_np), FadeIn(l_np), run_time=0.9)
            t.wait_until("An evidential reading")
            self.play(GrowFromCenter(b_f), FadeIn(l_f), run_time=0.9)
            t.wait_until("Reporting p equal")
            self.play(FadeIn(cap), run_time=0.8)
