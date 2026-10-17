"""Chapter 8, advanced undergraduate tier: expectation as a working tool.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (continuous expectation,
the law of the unconscious statistician, moments, the MGF and its product
rule, Markov, Chebyshev, Jensen, the Cauchy, the Poisson error counts) nor
the postgraduate lecture (the Lebesgue integral, the convergence theorems,
L^p, uniform integrability, characteristic functions, the moment problem)
covers: linearity with indicators and the tail-sum formula, generating
functions worked in full with cumulants, sharper tail bounds up to Chernoff,
Jensen's inequality at work, heavy tails in data, and the sticker album as
an extended example.

Numbers (checked with numpy and scipy):

- Foundations: X = heads in 3 fair tosses, p = 1/8, 3/8, 3/8, 1/8.
  E[X] = 1.5, E[X^2] = 3, Var = 0.75. M(t) = ((1 + e^t)/2)^3, M'(0) = 1.5.
  Markov P(X >= 3) <= 1.5/3 = 0.5 (exact 0.125). Chebyshev
  P(|X - 1.5| >= 1.5) <= 0.75/2.25 = 0.333 (exact 0.25). Cantelli
  P(X - 1.5 >= 1.5) <= 0.75/(0.75 + 2.25) = 0.25 at u = sigma^2/t = 0.5;
  at u = 0 the expression is 0.333.
- Distinct digits in 10 uniform digits: E = 10(1 - 0.9^10) = 6.513, each
  indicator 0.651. Simulation of 20,000 (seed 811): mean 6.509; shares
  0.132, 0.343, 0.354, 0.137 for 5 to 8.
- Geometric, success probability 0.2: P(X >= k) = 0.8^(k-1), E = 5,
  E[X^2] = 2/p^2 - 1/p = 45, Var = 20. Censored exponential mean 1000 at
  1500: 1000(1 - e^-1.5) = 776.9.
- Exponential(1): E[X^k] = k!: 1, 2, 6, 24. K(t) = -log(1 - t), cumulants
  (k-1)!: 1, 1, 2, 6, so skewness 2, excess kurtosis 6. Normal E[Z^4] =
  4!/(2^2 2!) = 3. Sum of 5 Exp(1), 20,000 sums (seed 812): mean 5.02,
  variance 5.01, skewness 0.905 (theory 2/sqrt(5) = 0.894). Skewness of a
  standardised sum of n Exp(1): 2/sqrt(n) = 2, 1, 0.5, 0.25 for n = 1, 4,
  16, 64; excess kurtosis 6/n.
- Tight examples: Y = 10 w.p. 0.2, else 0: E = 2, P(Y >= 10) = 0.2 = 2/10.
  X = +-2 w.p. 1/8 each, 0 w.p. 3/4: mean 0, variance 1, P(|X| >= 2) = 1/4.
- 100 fair tosses, at least 70 heads: exact 3.93e-5; Markov 50/70 = 0.714;
  Chebyshev 25/400 = 0.0625; Cantelli 25/425 = 0.0588; Chernoff
  exp(-100 D(0.7||0.5)) = 2.67e-4 with D = 0.0823, best s = 0.847. Ratios to
  exact: 18,200, 1,590, 1,500, 6.8. log10 of e^{-70s}M(s) at s = 0, 0.5,
  1, 1.5, 2: 0, -3.00, -3.47, -1.81, 1.47. Thresholds 55 to 80: exact
  0.184, 0.0284, 1.76e-3, 3.93e-5, 2.8e-7, 5.6e-10; Chebyshev 1, 0.25,
  0.111, 0.0625, 0.04, 0.0278; Chernoff 0.606, 0.134, 0.0104, 2.67e-4,
  2.1e-6, 4.3e-9.
- Speeds 30 and 60 km/h, a kilometre each: 2 and 1 minutes per km, mean
  1.5; 60/45 = 1.33; overall speed 40 km/h, average speed 45.
- Growth factors 1.5 and 0.6 equally likely: AM 1.05, GM sqrt(0.9) = 0.949,
  E[log] = -0.0527. After 50 years: mean 1.05^50 = 11.5, median 0.9^25 =
  0.0718, P(W > 1) = P(K >= 28) = 0.240. 10,000 investors (seed 813): median
  0.0718, 76.2% below 1, sample mean 8.2.
- Gibbs: D(0.7||0.5) = 0.0823, 100 D = 8.23, e^-8.23 = 2.67e-4.
- Cubic: X in {-2, 1} w.p. 1/3, 2/3: E[X] = 0, E[X^3] = -2.
- Cauchy partial integral from -R to cR: (1/2pi) log((1 + c^2R^2)/(1 + R^2))
  -> log(c)/pi: 0, 0.221, 0.350 for c = 1, 2, 3.
- Running means, 100,000 draws (seed 814): normal -0.033, -0.044, -0.018,
  -0.002 at 100, 1000, 10,000, 100,000; Cauchy -5.27, -3.56, -1.26, -1.52.
- Pareto P(X > x) = x^-1.5: mean 1 + 2 = 3, variance infinite. Running mean
  (seed 815): 2.68, 2.84, 2.91, 3.06 at the same checkpoints.
- Largest of 10,000 draws as a share of the total (seed 816): exponential
  with mean 3, 0.10%; Pareto 1.5, 2.3% (sample mean 2.80).
- St Petersburg: sum of 2^k 2^-k diverges. E[log2 payoff] = E[K] = 2, so the
  log-utility certainty equivalent is 2^2 = 4 rupees.
- Sticker album, n = 50: H_50 = 4.4992, E[T] = 224.96; the last sticker 50
  packets, the first 30 together 45.07. Var(T) = n^2 sum 1/k^2 - n H_n =
  3837.9, SD 61.95. 20,000 albums (seed 817): mean 225.6, SD 62.5, median
  215, range 94 to 640, share >= 450 0.63%. P(T >= 450): Markov 0.500,
  Chebyshev 0.0758, Cantelli 0.0704, exact (inclusion-exclusion) 0.00573,
  union bound 50 x 0.98^449 = 0.00575.
"""

from math import comb

from manim import *
from scipy import stats

import kit
from kit import theme as th

# Numbers ---------------------------------------------------------------------

TOSS_P = np.array([1, 3, 3, 1]) / 8
TOSS_MEAN = float(np.sum(np.arange(4) * TOSS_P))  # 1.5
TOSS_VAR = float(np.sum(np.arange(4) ** 2 * TOSS_P)) - TOSS_MEAN**2  # 0.75

DIGIT_EACH = 1 - 0.9**10  # 0.651
DIGIT_MEAN = 10 * DIGIT_EACH  # 6.51

GEO_P = 0.2
CENSORED = 1000 * (1 - np.exp(-1.5))  # 776.9

COIN_N, COIN_A = 100, 70
COIN_Q = COIN_A / COIN_N


def kl(q: float, p: float) -> float:
    return q * np.log(q / p) + (1 - q) * np.log((1 - q) / (1 - p))


COIN_EXACT = float(stats.binom.sf(COIN_A - 1, COIN_N, 0.5))  # 3.93e-5
COIN_KL = kl(COIN_Q, 0.5)  # 0.0823
COIN_CHERNOFF = float(np.exp(-COIN_N * COIN_KL))  # 2.67e-4
COIN_S = float(np.log(COIN_Q / (1 - COIN_Q)))  # 0.847


def coin_log10_bound(s: float) -> float:
    return float((-COIN_A * s + COIN_N * np.log(0.5 + 0.5 * np.exp(s))) / np.log(10))


ALBUM_N = 50
ALBUM_H = sum(1 / k for k in range(1, ALBUM_N + 1))
ALBUM_MEAN = ALBUM_N * ALBUM_H  # 224.96
ALBUM_VAR = ALBUM_N**2 * sum(1 / k**2 for k in range(1, ALBUM_N + 1)) - ALBUM_N * ALBUM_H  # 3837.9
ALBUM_SD = float(np.sqrt(ALBUM_VAR))  # 61.95
ALBUM_EXACT = sum((-1) ** (j + 1) * comb(ALBUM_N, j) * (1 - j / ALBUM_N) ** 449 for j in range(1, ALBUM_N + 1))
ALBUM_UNION = ALBUM_N * (1 - 1 / ALBUM_N) ** 449  # 0.00575


def sax(x_range, lo, hi, step, **kw):
    """Axes whose baseline sits at the bottom for a y range that crosses zero.

    Manim draws the x-axis at y = 0, so these axes run from 0 to `hi - lo`;
    place points with `pt(ax, x, y)`.
    """
    ax = kit.axes(x_range, [0, hi - lo, step], **kw)
    ax.y0 = lo
    return ax


def pt(ax, x, y):
    return ax.c2p(x, y - getattr(ax, "y0", 0))


def log_ticks(ax, values, x0, fmt=None, size=th.SIZE_LABEL - 2):
    """Tick labels 10^v on the left edge of axes that plot log10 values."""
    out = VGroup()
    for v in values:
        tex = fmt(v) if fmt else (r"1" if v == 0 else rf"10^{{{v}}}")
        out.add(kit.math_label(tex, size=size, color=th.INK_3).next_to(pt(ax, x0, v), LEFT, buff=0.14))
    return out


def y_ticks(ax, values, x0, decimals=1, size=th.SIZE_LABEL - 2):
    out = VGroup()
    for v in values:
        out.add(kit.math_label(f"{v:.{decimals}f}", size=size, color=th.INK_3).next_to(pt(ax, x0, v), LEFT,
                                                                                      buff=0.14))
    return out


def stems(ax, xs, ps, color, radius=0.08):
    """A stem plot of a mass function."""
    g = VGroup()
    for x, p in zip(xs, ps):
        g.add(Line(ax.c2p(x, 0), ax.c2p(x, p), color=color, stroke_width=5))
        g.add(Dot(ax.c2p(x, p), radius=radius, color=color))
    return g


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Expectation and moments, put to work. "
                "What is a random quantity worth on average, and how far does it stray?"
            )
        )
        self.recap()
        self.balance()
        self.two_tools()
        self.plan()
        # Linearity and the tail-sum formula.
        self.linearity()
        self.distinct_digits()
        self.tail_sum()
        self.survival_area()
        self.second_moment()
        # Generating functions at work.
        self.series_moments()
        self.normal_moments()
        self.cumulants()
        self.cumulants_add()
        self.gamma_sum()
        self.skew_shrinks()
        # Sharper tail bounds.
        self.markov_tight()
        self.chebyshev_tight()
        self.cantelli()
        self.chernoff_idea()
        self.chernoff_curve()
        self.seventy_heads()
        self.decay_rates()
        # Jensen at work.
        self.speed()
        self.growth_trap()
        self.growth_sim()
        self.gibbs()
        self.jensen_fails()
        # Heavy tails.
        self.limits_matter()
        self.running_means()
        self.pareto()
        self.max_share()
        self.st_petersburg()
        self.heavy_practice()
        # Sticker album.
        self.album()
        self.album_mean()
        self.album_variance()
        self.album_sim()
        self.album_tail()
        self.album_union()
        self.checklist()
        self.closing_slide(
            [
                r"Linearity needs no independence: count with indicators.",
                r"$\mathbb{E}[X] = \sum_k P(X \ge k)$, or the area under the survival curve.",
                r"Cumulants, $\log M_X$, add over independent sums.",
                r"Markov and Chebyshev are tight; Chernoff uses the whole MGF.",
                r"Check the tail before you trust an average.",
            ],
            narration=(
                "Here is what to keep. "
                "Linearity of expectation needs no independence, so you can count almost anything by adding "
                "indicators. "
                "The tail-sum formula turns a survival curve into a mean, and a censored mean into an area. "
                "Taking the log of a moment generating function gives cumulants, which add over independent "
                "sums and explain why sums look normal. "
                "Markov and Chebyshev cannot be improved with what they know, and Chernoff improves on them "
                "by using the whole generating function. "
                "Jensen's inequality hides inside average speeds, growth rates, and divergences. "
                "And before you trust an average, check the tail. "
                "The next chapter meets the standard families, and moments are how you tell them apart."
            ),
            stepping_up=(
                r"The postgraduate lecture rebuilds expectation as one integral, and asks when limits and "
                r"expectations may be swapped."
            ),
            book_section="s-stepping-up",
        )

    # Opening -----------------------------------------------------------------

    def recap(self):
        self.slide("recap", "Where this lecture sits", book_section="s-what-you-already-know")

        def card(head, color, body, filled=False):
            h = kit.label(head, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            b = kit.prose(body, size=th.SIZE_LABEL, color=th.INK_2, width=3.5)
            col = VGroup(h, b).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
            panel = RoundedRectangle(width=4.15, height=5.0, corner_radius=0.12,
                                     fill_color=th.tint(color, 0.10 if filled else 0.05), fill_opacity=1,
                                     stroke_color=color if filled else th.RULE, stroke_width=2.5 if filled else 1.5)
            col.move_to(panel).align_to(panel, UP).shift(DOWN * 0.3)
            col.align_to(panel, LEFT).shift(RIGHT * 0.22)
            return VGroup(panel, col)

        ug = card("Undergraduate lecture", th.tier_color("undergrad"),
                  r"Expectation as an integral; the law of the unconscious statistician; moments; the moment "
                  r"generating function and its product rule; Markov, Chebyshev, and Jensen; the Cauchy, "
                  r"which has no mean.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Expectation as one Lebesgue integral; monotone and dominated convergence; $L^p$ spaces; "
                  r"uniform integrability; characteristic functions; moments that fail to fix a law.")
        me = card("This lecture", self.color,
                  r"Material neither covers: counting with indicators; tail sums; cumulants; tight and sharper "
                  r"tail bounds; Jensen at work; heavy tails in data; a sticker album, end to end.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture covers expectation as an integral, the law of the unconscious "
            "statistician, moments, the moment generating function and its product rule, the inequalities of "
            "Markov, Chebyshev, and Jensen, and the Cauchy distribution, which has no mean. "
            "The postgraduate lecture covers the theory: one Lebesgue integral, the convergence theorems, "
            "uniform integrability, characteristic functions, and moments that fail to pin down a distribution. "
            "Everything in this lecture is new material. "
            "It is about using expectation as a tool: for counting, for bounding tails, and for spotting when "
            "an average cannot be trusted. "
            "If the inequalities are unfamiliar, watch the undergraduate slides on the moment generating "
            "function, Markov's inequality, Chebyshev, and Jensen first. "
            "The next two slides rebuild the minimum you need."
        ) as t:
            t.wait_until("The undergraduate lecture covers")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture covers")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Everything in this lecture")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def balance(self):
        self.slide("balance", "Three tosses: a balance point and a spread",
                   book_section="s-moments-and-central-moments")
        ax = kit.axes([-0.6, 3.6, 1], [0, 0.56, 0.1], width=6.2, height=3.8, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3], x_label=r"x \text{ heads}")
        side = VGroup(
            kit.formula(r"\mathbb{E}[X] = \sum_x x\,p(x) = 1.5", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}[X^2] = \sum_x x^2\,p(x) = 3", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\operatorname{Var}(X) = 3 - 1.5^2 = 0.75", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        bars = VGroup()
        for x, p in enumerate(TOSS_P):
            p0, p1 = ax.c2p(x - 0.3, 0), ax.c2p(x + 0.3, p)
            bars.add(Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=self.color, fill_opacity=0.35,
                               stroke_color=self.color, stroke_width=2).move_to((p0 + p1) / 2))
        plabs = VGroup(*[kit.math_label(tex, color=th.INK_3).next_to(b, UP, buff=0.08)
                         for tex, b in zip([r"\tfrac18", r"\tfrac38", r"\tfrac38", r"\tfrac18"], bars)])
        pivot = Triangle(color=th.ORANGE, fill_color=th.ORANGE, fill_opacity=1).scale(0.14)
        pivot.next_to(ax.c2p(TOSS_MEAN, 0), DOWN, buff=0.02).shift(DOWN * 0.42)
        span = Line(ax.c2p(TOSS_MEAN - np.sqrt(TOSS_VAR), 0.52), ax.c2p(TOSS_MEAN + np.sqrt(TOSS_VAR), 0.52),
                    color=th.ORANGE, stroke_width=6)
        span_t = kit.math_label(r"\mu \pm \sigma", color=th.ORANGE).next_to(span, RIGHT, buff=0.12)
        with self.narrate(
            "Start from scratch with a small example. "
            "Toss a fair coin three times and let X count the heads. "
            "X is 0 or 3 with probability one eighth each, and 1 or 2 with probability three eighths each. "
            "The expectation weights each value by its probability, and here it is 1.5. "
            "Picture the probabilities as weights on a rod: the expectation is where the rod balances. "
            "To average a function of X, weight that function the same way. "
            "The average of X squared is 3. "
            "The variance is that minus the squared mean: 0.75, so the standard deviation is about 0.87."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("X is 0 or 3")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.2), FadeIn(plabs),
                      run_time=1.2)
            t.wait_until("The expectation weights")
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("Picture the probabilities")
            self.play(FadeIn(pivot, shift=UP * 0.2), run_time=0.7)
            t.wait_until("The average of X squared")
            self.play(Write(side[1]), run_time=1.0)
            t.wait_until("The variance is")
            self.play(Write(side[2]), Create(span), FadeIn(span_t), run_time=1.2)

    def two_tools(self):
        self.slide("two-tools", "A generating function and two bounds",
                   book_section="s-bounding-a-tail-without-knowing-the-distribution")
        d = kit.Derivation([
            r"M_X(t) = \mathbb{E}[e^{tX}] &= \big(\tfrac{1 + e^t}{2}\big)^3",
            r"M_X'(0) &= 3 \times \tfrac12 = 1.5 = \mathbb{E}[X]",
        ])
        tab = kit.table(
            [
                [r"Markov", r"$P(X \ge 3) \le 1.5/3$", "$0.5$", "$0.125$"],
                [r"Chebyshev", r"$P(|X - 1.5| \ge 1.5) \le 0.75/1.5^2$", "$0.333$", "$0.25$"],
            ],
            header=["", "bound", "value", "exact"],
            align=["l", "l", "r", "r"],
            size=th.SIZE_SMALL,
        )
        note = kit.prose(r"Valid for every distribution with this mean and variance, and loose for this one.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(d, tab, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Two more tools complete the foundation. "
            "The moment generating function is the expectation of e to the t X. "
            "For three tosses it is one plus e to the t, over 2, all cubed. "
            "Its slope at zero is the mean, 1.5. "
            "Markov's inequality bounds a tail using only the mean: the chance of three heads is at most 1.5 "
            "over 3, which is one half. "
            "The truth is one eighth. "
            "Chebyshev uses the variance too: the chance of landing 1.5 or more from the mean is at most a "
            "third, against a true value of a quarter. "
            "Both bounds hold for every distribution with these moments, which is why they are loose for any "
            "one of them."
        ) as t:
            t.wait_until("The moment generating function")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Its slope")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Markov's inequality")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1][:3])),
                      run_time=0.9)
            t.wait_until("The truth is")
            self.play(FadeIn(tab.cells[1][3]), run_time=0.5)
            t.wait_until("Chebyshev uses")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("Both bounds")
            self.play(FadeIn(note), run_time=0.7)

    def plan(self):
        self.slide("plan", "Six ways to put expectation to work", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"Count with indicators, and read a mean off a survival curve.",
                r"Get every moment from one series, and see why sums turn normal.",
                r"Know when a tail bound is the best possible, and how Chernoff beats it.",
                r"Spot Jensen's inequality in speeds, growth rates, and divergences.",
                r"Recognise heavy tails before an average misleads you.",
                r"Put it all together on a sticker album.",
            ],
            size=th.SIZE_BODY,
            width=11.8,
            marker_color=self.color,
        )
        self.place(rows)
        with self.narrate(
            "Six themes organise the rest of the lecture. "
            "First, linearity and indicators turn hard counting problems into sums, and the tail-sum formula "
            "reads a mean off a survival curve. "
            "Second, a generating function hands you every moment at once, and its logarithm explains why sums "
            "look normal. "
            "Third, you will see that Markov and Chebyshev cannot be improved without more information, and "
            "how Chernoff's method uses that information. "
            "Fourth, Jensen's inequality turns up in average speeds, investment growth, and divergences. "
            "Fifth, heavy tails, and how to notice them before an average misleads you. "
            "Sixth, a sticker album that uses every tool at once."
        ) as t:
            for row, frag in zip(rows, ["First, linearity", "Second, a generating", "Third, you will",
                                        "Fourth, Jensen's", "Fifth, heavy", "Sixth, a sticker"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Linearity and the tail-sum formula --------------------------------------

    def linearity(self):
        sec = "s-linearity-the-tail-sum-formula-and-the-unconscious-statistician"
        self.slide("linearity", "Linearity needs no independence", book_section=sec)
        d = kit.Derivation([
            r"\mathbb{E}[X + Y] &= \sum_{x,y} (x + y)\,p(x, y)",
            r"&= \sum_x x \sum_y p(x, y) + \sum_y y \sum_x p(x, y)",
            r"&= \sum_x x\,p_X(x) + \sum_y y\,p_Y(y) = \mathbb{E}[X] + \mathbb{E}[Y]",
        ])
        box = kit.callout(
            "result",
            r"$\mathbb{E}[X_1 + \cdots + X_n] = \mathbb{E}[X_1] + \cdots + \mathbb{E}[X_n]$ whenever each mean "
            r"is finite, however the $X_i$ depend on each other.",
            self.tier, width=11.5, size=th.SIZE_SMALL,
        )
        col = VGroup(d, box).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The first theme starts from a fact that sounds modest. "
            "Take any two random variables with a joint mass function, and average their sum over the joint "
            "table. "
            "Split the sum into two pieces. "
            "Summing the joint probabilities over one variable gives the other variable's own distribution. "
            "So the expectation of the sum is the sum of the expectations. "
            "Look at what the argument never used: independence. "
            "The variables can be tangled together in any way at all, as long as each mean is finite. "
            "That freedom is what makes linearity the most useful fact in the chapter."
        ) as t:
            t.wait_until("Take any two")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Split the sum")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So the expectation")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The variables can be")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.9)

    def distinct_digits(self):
        sec = "s-linearity-the-tail-sum-formula-and-the-unconscious-statistician"
        self.slide("distinct-digits", "Counting with indicators", book_section=sec)
        r = kit.rng(811)
        D = np.array([len(np.unique(r.integers(0, 10, 10))) for _ in range(20000)])
        share = np.bincount(D, minlength=11) / len(D)
        side = VGroup(
            kit.formula(r"D = \sum_{d=0}^{9} \mathbf{1}\{d \text{ appears}\}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}\,\mathbf{1}\{d \text{ appears}\} = 1 - 0.9^{10} = 0.651",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}[D] = 10 \times 0.651 = 6.51", size=th.SIZE_MATH_SMALL),
            kit.prose(rf"$20{{,}}000$ simulated draws: average ${D.mean():.2f}$.", size=th.SIZE_SMALL, width=5.6,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        ax = kit.axes([2.5, 10.5, 1], [0, 0.4, 0.1], width=5.6, height=3.6, show_y_axis=False,
                      x_numbers=[3, 4, 5, 6, 7, 8, 9, 10], x_label=r"D")
        group = VGroup(side, ax).arrange(RIGHT, buff=0.7)
        self.place(group)
        bars = VGroup()
        for v in range(3, 11):
            p0, p1 = ax.c2p(v - 0.38, 0), ax.c2p(v + 0.38, max(share[v], 0.002))
            bars.add(Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=self.color, fill_opacity=0.35,
                               stroke_color=self.color, stroke_width=1.5).move_to((p0 + p1) / 2))
        mline = kit.vline(ax, DIGIT_MEAN, 0.39, color=th.ORANGE)
        mtag = kit.math_label(r"6.51", color=th.ORANGE).next_to(ax.c2p(DIGIT_MEAN, 0.39), UL, buff=0.05)
        with self.narrate(
            "Here is linearity at work. "
            "A random generator produces ten digits, each equally likely to be any of 0 to 9. "
            "How many different digits do you expect to see? "
            "The distribution of that count is messy. "
            "Its mean is not. "
            "Write the count as a sum of ten indicators, one for each digit, equal to 1 if that digit appears. "
            "A given digit is missed by all ten draws with probability 0.9 to the tenth, so it appears with "
            "probability about 0.651. "
            "The indicators are dependent: if nine digits were missing, the tenth would have to appear. "
            "Linearity does not care. "
            "The expected count is ten times 0.651, about 6.51, and a simulation of twenty thousand draws "
            "agrees."
        ) as t:
            t.wait_until("How many different")
            self.play(Create(ax), run_time=0.7)
            t.wait_until("The distribution of that")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.15), run_time=1.4)
            t.wait_until("Write the count")
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("A given digit")
            self.play(Write(side[1]), run_time=1.0)
            t.wait_until("The expected count")
            self.play(Write(side[2]), Create(mline), FadeIn(mtag), run_time=1.0)
            self.play(FadeIn(side[3]), run_time=0.6)

    def tail_sum(self):
        sec = "s-linearity-the-tail-sum-formula-and-the-unconscious-statistician"
        self.slide("tail-sum", "The tail-sum formula", book_section=sec)
        ks = np.arange(1, 16)
        surv = (1 - GEO_P) ** (ks - 1)
        ax = kit.axes([0, 16, 1], [0, 1.05, 0.25], width=6.6, height=3.6, x_numbers=[1, 5, 10, 15],
                      x_label=r"k", y_label=r"P(X \ge k)")
        ax.add(y_ticks(ax, [0.5, 1.0], 0))
        side = VGroup(
            kit.formula(r"X = \sum_{k \ge 1} \mathbf{1}\{X \ge k\}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}[X] = \sum_{k \ge 1} P(X \ge k)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\sum_{k \ge 1} 0.8^{k-1} = \frac{1}{0.2} = 5", size=th.SIZE_MATH_SMALL),
            kit.prose(r"For $X$ on $0, 1, 2, \dots$; no series to differentiate.", size=th.SIZE_SMALL, width=4.8,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        bars = VGroup()
        for k, s in zip(ks, surv):
            p0, p1 = ax.c2p(k - 0.4, 0), ax.c2p(k + 0.4, s)
            bars.add(Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=self.color, fill_opacity=0.35,
                               stroke_color=self.color, stroke_width=1.5).move_to((p0 + p1) / 2))
        with self.narrate(
            "The same idea gives a second way to compute a mean. "
            "A count X equals the number of whole numbers k from 1 up to X, so it is a sum of indicators: X is "
            "at least 1, X is at least 2, and so on. "
            "Take expectations term by term. "
            "The mean is the sum of the tail probabilities. "
            "Try it on a salesperson whose calls each succeed with probability 0.2, independently, with X the "
            "number of calls up to the first success. "
            "Needing at least k calls means the first k minus 1 all failed, which has probability 0.8 to the k "
            "minus 1. "
            "Add those bars: a geometric series, summing to 5. "
            "You get the mean of a geometric variable without differentiating a series."
        ) as t:
            t.wait_until("A count X equals")
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("The mean is the sum")
            self.play(Write(side[1]), run_time=1.0)
            t.wait_until("Try it on")
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Needing at least")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.12), run_time=1.8)
            t.wait_until("Add those bars")
            self.play(Write(side[2]), run_time=1.0)
            t.wait_until("You get the mean")
            self.play(FadeIn(side[3]), run_time=0.6)

    def survival_area(self):
        sec = "s-linearity-the-tail-sum-formula-and-the-unconscious-statistician"
        self.slide("survival-area", "A mean is the area under the survival curve", book_section=sec)
        ax = kit.axes([0, 4000, 500], [0, 1.05, 0.25], width=6.8, height=3.6,
                      x_numbers=[0, 1000, 2000, 3000, 4000], x_label=r"x \text{ (hours)}", y_label=r"P(T > x)")
        ax.add(y_ticks(ax, [0.5, 1.0], 0))
        side = VGroup(
            kit.formula(r"\mathbb{E}[X] = \int_0^\infty P(X > x)\,dx", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}[\min(T, 1500)] = \int_0^{1500} e^{-x/1000}\,dx", size=th.SIZE_MATH_SMALL),
            kit.formula(r"= 1000\,(1 - e^{-1.5}) \approx 777", size=th.SIZE_MATH_SMALL),
            kit.prose(r"For $X \ge 0$. The whole area is $\mathbb{E}[T] = 1000$.", size=th.SIZE_SMALL, width=5.0,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(lambda x: np.exp(-x / 1000), x_range=[0, 4000, 10], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        whole = kit.tail(ax, curve, 0, 4000, color=self.color, opacity=0.08)
        cens = kit.tail(ax, curve, 0, 1500, color=th.ORANGE, opacity=0.35)
        cut = kit.vline(ax, 1500, 1.0, color=th.ORANGE)
        ctag = kit.math_label(r"1500", color=th.ORANGE).next_to(ax.c2p(1500, 1.0), UP, buff=0.08)
        atag = kit.math_label(r"777", color=th.INK).move_to(ax.c2p(650, 0.3))
        with self.narrate(
            "For a non-negative continuous variable the sum becomes an integral. "
            "The mean is the area under the survival curve, the probability of lasting beyond x. "
            "Take a bulb whose lifetime T is exponential with mean 1000 hours. "
            "Its survival curve is e to the minus x over 1000, and the whole area under it is 1000. "
            "Suppose instead a test stops at 1500 hours, so you record the smaller of T and 1500. "
            "The survival curve of the recorded time stops at 1500. "
            "So its mean is the area up to 1500: one thousand times one minus e to the minus 1.5, about 777 "
            "hours. "
            "Censoring cuts the area off, exactly as it cuts the data off."
        ) as t:
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("Take a bulb")
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Its survival curve")
            self.play(Create(curve), FadeIn(whole), FadeIn(side[3]), run_time=1.2)
            t.wait_until("Suppose instead")
            self.play(Create(cut), FadeIn(ctag), run_time=0.7)
            t.wait_until("The survival curve of the recorded")
            self.play(FadeIn(cens), Write(side[1]), run_time=1.2)
            t.wait_until("So its mean")
            self.play(Write(side[2]), FadeIn(atag), run_time=1.0)

    def second_moment(self):
        sec = "s-linearity-the-tail-sum-formula-and-the-unconscious-statistician"
        self.slide("second-moment", "A second moment from the same trick", book_section=sec)
        n = 4
        cols = [self.color, th.ORANGE, th.PURPLE, th.TEAL]
        grid = VGroup()
        for i in range(n):
            for j in range(n):
                layer = max(i, j)
                sq = Square(side_length=0.62, stroke_color=th.CANVAS, stroke_width=3, fill_color=cols[layer],
                            fill_opacity=0.55)
                sq.move_to(np.array([j * 0.62, -i * 0.62, 0]))
                grid.add(sq)
        cap = kit.math_label(r"4^2 = 1 + 3 + 5 + 7", color=th.INK).next_to(grid, DOWN, buff=0.3)
        pic = VGroup(grid, cap)
        d = kit.Derivation([
            r"X^2 &= \sum_{k=1}^{X} (2k - 1)",
            r"\mathbb{E}[X^2] &= \sum_{k \ge 1} (2k - 1)\,P(X \ge k)",
            r"&= \frac{2}{p^2} - \frac{1}{p} = 50 - 5 = 45",
            r"\operatorname{Var}(X) &= 45 - 5^2 = 20 = \frac{1 - p}{p^2}",
        ])
        group = VGroup(pic, d).arrange(RIGHT, buff=0.9)
        self.place(group)
        layers = [VGroup(*[grid[i * n + j] for i in range(n) for j in range(n) if max(i, j) == L]) for L in range(n)]
        with self.narrate(
            "A variance needs the second moment, and the same counting trick supplies it. "
            "A square of side X is built from L-shaped layers of 1, 3, 5, and so on, up to 2 X minus 1. "
            "So X squared is a sum of odd numbers, one for each k up to X. "
            "Take expectations again, and the second moment is a weighted sum of tail probabilities. "
            "For the salesperson, with success probability 0.2, the sum works out to 2 over p squared minus 1 "
            "over p, which is 45. "
            "Subtract the squared mean, 25, and the variance is 20. "
            "That is the general geometric formula, 1 minus p over p squared, and the sticker album at the end "
            "of the lecture needs it."
        ) as t:
            t.wait_until("A square of side")
            for L in layers:
                self.play(FadeIn(L, scale=0.8), run_time=0.45)
            self.play(FadeIn(cap), run_time=0.5)
            t.wait_until("So X squared")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Take expectations again")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("For the salesperson")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Subtract the squared")
            self.play(d.show(3), run_time=1.0)

    # Generating functions ----------------------------------------------------

    def series_moments(self):
        sec = "s-moment-generating-functions-worked-in-full"
        self.slide("series-moments", "Read every moment off one series", book_section=sec)
        d = kit.Derivation([
            r"M_X(t) &= \sum_{k \ge 0} \mathbb{E}[X^k]\,\frac{t^k}{k!}",
            r"\text{Exponential, rate } \lambda: \quad M_X(t) &= \frac{\lambda}{\lambda - t} = "
            r"\sum_{k \ge 0} \Big(\frac{t}{\lambda}\Big)^k, \quad t < \lambda",
            r"\mathbb{E}[X^k] &= \frac{k!}{\lambda^k}",
        ])
        tab = kit.table(
            [["$\\mathbb{E}[X^k]$, $\\lambda = 1$", "$1$", "$2$", "$6$", "$24$"]],
            header=["$k$", "$1$", "$2$", "$3$", "$4$"],
            align=["l", "c", "c", "c", "c"],
            size=th.SIZE_SMALL,
        )
        col = VGroup(d, tab).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The second theme is generating functions, used in earnest. "
            "When the moment generating function is finite near zero, it equals a power series whose k-th "
            "coefficient is the k-th moment divided by k factorial. "
            "So if you can expand the function, you can read every moment off at once. "
            "For an exponential with rate λ, the generating function is λ over λ minus t. "
            "It is finite only for t below λ, but an interval around zero is all you need. "
            "It is a geometric series in t over λ. "
            "Match coefficients, and the k-th moment is k factorial over λ to the k. "
            "With rate 1 the moments are 1, 2, 6, and 24, with no integration by parts."
        ) as t:
            t.wait_until("When the moment")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("For an exponential")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Match coefficients")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("With rate 1")
            self.play(FadeIn(tab), run_time=0.8)

    def normal_moments(self):
        sec = "s-moment-generating-functions-worked-in-full"
        self.slide("normal-moments", "Why the normal's kurtosis is 3", book_section=sec)
        d = kit.Derivation([
            r"tz - \tfrac{z^2}{2} &= \tfrac{t^2}{2} - \tfrac{(z - t)^2}{2}",
            r"M_Z(t) &= e^{t^2/2}\int \phi(z - t)\,dz = e^{t^2/2}",
            r"e^{t^2/2} &= \sum_{k \ge 0} \frac{t^{2k}}{2^k\,k!} \;\Rightarrow\; "
            r"\mathbb{E}[Z^{2k}] = \frac{(2k)!}{2^k\,k!}",
            r"\mathbb{E}[Z^4] &= \frac{24}{4 \times 2} = 3",
        ])
        self.place(d)
        with self.narrate(
            "The same move works for the standard normal, Z. "
            "To find its generating function, complete the square in the exponent: t z minus z squared over 2 "
            "equals t squared over 2, minus z minus t all squared over 2. "
            "What is left inside the integral is a normal density shifted by t, which integrates to 1. "
            "So the generating function is e to the t squared over 2. "
            "Expand that exponential. "
            "Only even powers of t appear, so every odd moment is zero, and the even moments have a closed form. "
            "The fourth moment is 24 over 8, which is 3. "
            "Since Z has variance 1, that 3 is the kurtosis of every normal distribution: the benchmark the "
            "undergraduate lecture quoted, here derived."
        ) as t:
            t.wait_until("To find its")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("What is left")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Expand that")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("The fourth moment")
            self.play(d.show(3), run_time=0.9)

    def cumulants(self):
        sec = "s-moment-generating-functions-worked-in-full"
        self.slide("cumulants", "Take the log: cumulants", book_section=sec)
        d = kit.Derivation([
            r"K_X(t) &= \log M_X(t)",
            r"K_X'(0) &= \mathbb{E}[X], \qquad K_X''(0) = \operatorname{Var}(X)",
            r"\frac{\kappa_3}{\sigma^3} &= \text{skewness}, \qquad \frac{\kappa_4}{\sigma^4} = "
            r"\text{kurtosis} - 3",
        ])
        ex = kit.callout(
            "example",
            r"Exponential, rate $1$: $K(t) = -\log(1 - t) = \sum_k t^k/k$, so $\kappa_k = (k-1)!$: "
            r"$1, 1, 2, 6$. Skewness $2$, excess kurtosis $6$.",
            self.tier, width=11.5, size=th.SIZE_SMALL,
        )
        col = VGroup(d, ex).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Next, take the logarithm of the generating function. "
            "The result is the cumulant generating function, K. "
            "Its first derivative at zero is the mean, and its second is the variance, with no subtraction "
            "needed. "
            "Its higher derivatives at zero are the cumulants, kappa 3, kappa 4, and on. "
            "Scaled by powers of σ, the third cumulant is the skewness, and the fourth is the excess kurtosis, "
            "kurtosis minus 3. "
            "For an exponential with rate 1, K is minus the log of 1 minus t. "
            "Its series gives cumulants 1, 1, 2, and 6. "
            "So the skewness is 2 and the kurtosis is 6 plus 3, which is 9, the values the undergraduate "
            "lecture quoted."
        ) as t:
            t.wait_until("The result is")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Its first derivative")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Scaled by powers")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("For an exponential")
            self.play(FadeIn(ex, shift=UP * 0.1), run_time=0.9)

    def cumulants_add(self):
        sec = "s-moment-generating-functions-worked-in-full"
        self.slide("cumulants-add", "Cumulants add over independent sums", book_section=sec)
        f = kit.formula(r"M_{X+Y} = M_X M_Y \;\Longrightarrow\; K_{X+Y} = K_X + K_Y", size=th.SIZE_MATH_SMALL)
        tab = kit.table(
            [
                ["Poisson($\\lambda$)", r"$\lambda(e^t - 1)$", r"$\lambda$", r"$\lambda$", r"$\lambda$",
                 r"$\lambda$"],
                ["Normal($\\mu, \\sigma^2$)", r"$\mu t + \sigma^2 t^2/2$", r"$\mu$", r"$\sigma^2$", "$0$", "$0$"],
                ["Exponential, rate 1", r"$-\log(1 - t)$", "$1$", "$1$", "$2$", "$6$"],
            ],
            header=["", "$K(t)$", r"$\kappa_1$", r"$\kappa_2$", r"$\kappa_3$", r"$\kappa_4$"],
            align=["l", "l", "c", "c", "c", "c"],
            size=th.SIZE_SMALL,
        )
        note = kit.prose(r"The normal is the only distribution whose cumulants stop after the second.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(f, tab, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Why bother with the logarithm? "
            "For independent variables the generating functions multiply, so their logarithms add. "
            "Every cumulant of an independent sum is the sum of the cumulants. "
            "Means and variances adding is the first two cases of a rule that holds all the way up. "
            "For a Poisson with mean λ, K is λ times e to the t minus 1, and every cumulant equals λ. "
            "For a normal, K is a quadratic, so every cumulant past the second is zero. "
            "The normal is the only distribution with that property. "
            "That fact is the key to the next slide."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("For a Poisson")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      run_time=0.9)
            t.wait_until("For a normal")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(VGroup(*tab.cells[3])), run_time=0.9)
            t.wait_until("The normal is the only")
            self.play(FadeIn(note), run_time=0.7)

    def gamma_sum(self):
        sec = "s-moment-generating-functions-worked-in-full"
        self.slide("gamma-sum", "Five exponential waits make a gamma", book_section=sec)
        r = kit.rng(812)
        S = r.exponential(1.0, (20000, 5)).sum(1)
        edges = np.arange(0, 16.01, 0.5)
        ax = kit.axes([0, 16, 1], [0, 0.22, 0.05], width=7.0, height=3.6, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16], x_label=r"X_1 + \cdots + X_5")
        side = VGroup(
            kit.formula(r"\Big(\frac{\lambda}{\lambda - t}\Big)^{5}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"is the gamma$(5, \lambda)$ generating function, so by uniqueness the sum is gamma.",
                      size=th.SIZE_SMALL, width=4.6),
            kit.prose(rf"$20{{,}}000$ sums, $\lambda = 1$: mean ${S.mean():.2f}$, variance ${S.var():.2f}$.",
                      size=th.SIZE_SMALL, width=4.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        hist = kit.RunningHistogram(ax, edges, color=self.color, fill_opacity=0.35)
        self.add(hist.bars)
        dens = kit.density(ax, lambda v: stats.gamma.pdf(v, 5), x_range=[0.01, 16], color=th.ORANGE,
                           fill_opacity=0.0)
        with self.narrate(
            "Generating functions also identify distributions. "
            "Add five independent exponential waiting times with rate λ. "
            "The generating function of the sum is λ over λ minus t, to the fifth power. "
            "That is exactly the generating function of a gamma distribution with shape 5. "
            "A generating function that exists near zero determines the distribution, so the sum is gamma. "
            "Simulate twenty thousand such sums with rate 1, and the histogram sits on the gamma curve, with "
            "mean and variance both close to 5. "
            "This is why the waiting time for the fifth event of a Poisson process is gamma."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("The generating function of the sum")
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("That is exactly")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("Simulate twenty")
            for c in np.array_split(S, 5):
                hist.add(np.clip(c, 0, 15.99))
                self.play(hist.update(), run_time=0.4)
            self.play(Create(dens.curve), FadeIn(side[2]), run_time=1.0)

    def skew_shrinks(self):
        sec = "s-moment-generating-functions-worked-in-full"
        self.slide("skew-shrinks", "Why standardised sums look normal", book_section=sec)
        ax = kit.axes([-3, 4, 1], [0, 1.05, 0.25], width=6.6, height=3.7, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3, 4], x_label=r"z")
        tab = kit.table(
            [["$1$", "$2$", "$6$"], ["$4$", "$1$", "$1.5$"], ["$16$", "$0.5$", "$0.375$"],
             ["$64$", "$0.25$", "$0.094$"]],
            header=["$n$", r"skew $2/\sqrt n$", r"$\kappa_4/\sigma^4 = 6/n$"],
            align="c", size=th.SIZE_SMALL,
        )
        f = kit.formula(r"\kappa_k\Big(\tfrac{S_n - n\mu}{\sigma\sqrt n}\Big) = n^{1 - k/2}\,\frac{\kappa_k}{\sigma^k}",
                        size=th.SIZE_MATH_SMALL)
        right = VGroup(f, tab).arrange(DOWN, buff=0.45)
        group = VGroup(ax, right).arrange(RIGHT, buff=0.6)
        self.place(group)
        cols = [th.INK_4, th.ORANGE, self.color]

        def std_gamma(n):
            return lambda z: float(np.sqrt(n) * stats.gamma.pdf(n + np.sqrt(n) * z, n))

        curves = [ax.plot(std_gamma(n), x_range=[-np.sqrt(n) + 1e-3 if n == 1 else -3, 4, 0.01], color=c,
                          stroke_width=3.5) for n, c in zip([1, 4, 16], cols)]
        normal = DashedVMobject(ax.plot(stats.norm.pdf, x_range=[-3, 4, 0.01], color=th.INK, stroke_width=2.5),
                                num_dashes=60)
        leg = kit.legend([(r"n = 1", cols[0]), (r"n = 4", cols[1]), (r"n = 16", cols[2]), (r"\text{normal}", th.INK)])
        leg.next_to(ax.c2p(1.6, 1.0), RIGHT, buff=0).shift(DOWN * 0.1)
        with self.narrate(
            "Standardise a sum of n independent copies: subtract its mean and divide by its standard deviation. "
            "The k-th cumulant of the result is the k-th standardised cumulant of one copy, times n to the "
            "power 1 minus k over 2. "
            "The first two are fixed at 0 and 1. "
            "Every later one shrinks: the skewness like one over root n, the excess kurtosis like one over n. "
            "For exponential pieces, the skewness falls from 2 to 1 to a half as n goes from 1 to 4 to 16. "
            "Watch the standardised gamma curves close in on the normal. "
            "With every cumulant past the second going to zero, the limit is the one distribution whose higher "
            "cumulants are all zero. "
            "That is the central limit theorem in outline, and the chapter on large samples proves it."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("The k-th cumulant")
            self.play(Write(f), run_time=1.2)
            t.wait_until("For exponential pieces")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Watch the standardised")
            self.play(Create(normal), FadeIn(leg), run_time=0.8)
            for i, c in enumerate(curves):
                self.play(Create(c), FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.9)
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.5)

    # Sharper tails -----------------------------------------------------------

    def markov_tight(self):
        sec = "s-sharper-tails-from-chebyshev-to-chernoff"
        self.slide("markov-tight", "Markov's bound cannot be improved", book_section=sec)
        ax = kit.axes([-1, 12, 1], [0, 1.0, 0.25], width=6.4, height=3.4, x_numbers=[0, 2, 4, 6, 8, 10],
                      x_label=r"y", y_label=r"P(Y = y)")
        ax.add(y_ticks(ax, [0.2, 0.8], -1))
        side = VGroup(
            kit.prose(r"$Y = 10$ with probability $0.2$, otherwise $0$.", size=th.SIZE_SMALL, width=5.0),
            kit.formula(r"\mathbb{E}[Y] = 2, \qquad P(Y \ge 10) = 0.2 = \tfrac{2}{10}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Equality. Any bound that uses only $\mathbb{E}[Y]$ must allow this law.", size=th.SIZE_SMALL,
                      width=5.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        st = stems(ax, [0, 10], [0.8, 0.2], self.color)
        mean = kit.vline(ax, 2, 0.95, color=th.ORANGE)
        mtag = kit.math_label(r"\mathbb{E}[Y] = 2", color=th.ORANGE).next_to(ax.c2p(2, 0.95), RIGHT, buff=0.1)
        with self.narrate(
            "The third theme is tail bounds, and it starts with a surprise: the bounds you know are already "
            "the best possible for what they use. "
            "Suppose all you know is that Y is non-negative with mean 2, and you want the chance that Y is at "
            "least 10. "
            "Markov says at most 2 over 10, a fifth. "
            "Let Y be 10 with probability 0.2, and 0 otherwise. "
            "Its mean is 2, and the chance it reaches 10 is exactly a fifth. "
            "The bound holds with equality. "
            "So no inequality that knows only the mean can promise anything smaller, because this law is "
            "consistent with everything it knows."
        ) as t:
            t.wait_until("Suppose all you know")
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Let Y be 10")
            self.play(Create(st), FadeIn(side[0]), run_time=1.2)
            t.wait_until("Its mean is 2")
            self.play(Create(mean), FadeIn(mtag), Write(side[1]), run_time=1.2)
            t.wait_until("So no inequality")
            self.play(FadeIn(side[2]), run_time=0.7)

    def chebyshev_tight(self):
        sec = "s-sharper-tails-from-chebyshev-to-chernoff"
        self.slide("chebyshev-tight", "Nor can Chebyshev's", book_section=sec)
        ax = kit.axes([-3, 3, 1], [0, 0.9, 0.25], width=6.0, height=3.4, x_numbers=[-3, -2, -1, 0, 1, 2, 3],
                      x_label=r"x", y_label=r"P(X = x)")
        ax.add(y_ticks(ax, [0.125, 0.75], -3, decimals=3))
        side = VGroup(
            kit.prose(r"$X = \pm 2$ with probability $\tfrac18$ each, otherwise $0$.", size=th.SIZE_SMALL, width=5.2),
            kit.formula(r"\mu = 0, \quad \sigma^2 = 4 \times \tfrac14 = 1", size=th.SIZE_MATH_SMALL),
            kit.formula(r"P(|X| \ge 2) = \tfrac14 = \tfrac{1}{2^2}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"For any $k > 1$: put $\tfrac{1}{2k^2}$ at $\pm k$. Beating $1/k^2$ needs more than two "
                      r"moments.", size=th.SIZE_SMALL, width=5.2, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        st = stems(ax, [-2, 0, 2], [0.125, 0.75, 0.125], self.color)
        band = VGroup(
            Rectangle(width=ax.c2p(3, 0)[0] - ax.c2p(2, 0)[0], height=ax.c2p(0, 0.85)[1] - ax.c2p(0, 0)[1],
                      fill_color=th.BAD, fill_opacity=0.10, stroke_width=0).move_to(ax.c2p(2, 0), aligned_edge=DL),
            Rectangle(width=ax.c2p(3, 0)[0] - ax.c2p(2, 0)[0], height=ax.c2p(0, 0.85)[1] - ax.c2p(0, 0)[1],
                      fill_color=th.BAD, fill_opacity=0.10, stroke_width=0).move_to(ax.c2p(-2, 0), aligned_edge=DR),
        )
        with self.narrate(
            "Chebyshev is tight in the same way. "
            "Take k equal to 2. "
            "Let X be plus or minus 2 with probability one eighth each, and 0 the rest of the time. "
            "Its mean is 0, and its variance is 4 times a quarter, which is 1. "
            "The chance of landing 2 or more standard deviations away is a quarter: exactly 1 over k squared. "
            "The same construction works for every k above 1. "
            "So a bound that knows only a mean and a variance cannot beat Chebyshev. "
            "To do better you must know more about the distribution, and the next slides show what extra "
            "knowledge buys."
        ) as t:
            t.wait_until("Let X be")
            self.play(Create(ax), Create(st), FadeIn(side[0]), run_time=1.2)
            t.wait_until("Its mean is 0")
            self.play(Write(side[1]), run_time=0.9)
            t.wait_until("The chance of landing")
            self.play(FadeIn(band), Write(side[2]), run_time=1.0)
            t.wait_until("The same construction")
            self.play(FadeIn(side[3]), run_time=0.7)

    def cantelli(self):
        sec = "s-sharper-tails-from-chebyshev-to-chernoff"
        self.slide("cantelli", "One tail at a time: Cantelli", book_section=sec)
        d = kit.Derivation([
            r"P(X - \mu \ge t) &\le P\big((X - \mu + u)^2 \ge (t + u)^2\big)",
            r"&\le \frac{\sigma^2 + u^2}{(t + u)^2} \qquad (u \ge 0)",
            r"u = \sigma^2/t: \quad P(X - \mu \ge t) &\le \frac{\sigma^2}{\sigma^2 + t^2}",
        ], size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 1.5, 0.25], [0.2, 0.36, 0.04], width=4.6, height=2.9, x_numbers=[0, 0.5, 1, 1.5], decimals=1,
                      x_label=r"u")
        ax.add(y_ticks(ax, [0.25, 0.33], 0, decimals=2))
        note = kit.prose(r"Three tosses, $t = 1.5$: $0.25$ for the upper tail, against $0.333$ from Chebyshev "
                         r"and $0.125$ exact.", size=th.SIZE_SMALL, width=4.8, color=th.INK_3)
        right = VGroup(ax, note).arrange(DOWN, buff=0.35)
        group = VGroup(d, right).arrange(RIGHT, buff=0.6)
        self.place(group)
        g = lambda u: (TOSS_VAR + u * u) / (1.5 + u) ** 2
        curve = ax.plot(g, x_range=[0, 1.5, 0.005], color=self.color, stroke_width=th.STROKE_CURVE)
        best = Dot(ax.c2p(0.5, 0.25), radius=0.08, color=th.ORANGE)
        btag = kit.math_label(r"u = 0.5", color=th.ORANGE).next_to(best, DR, buff=0.12)
        with self.narrate(
            "Here is a small gain you get for free. "
            "Chebyshev bounds both tails at once, but often you care about only one. "
            "For any shift u at least zero, the event that X exceeds its mean by t implies that X minus μ plus u "
            "squared is at least t plus u squared. "
            "Markov on that squared variable gives a bound for every u. "
            "Pick the best u, which is σ squared over t, and you get Cantelli's inequality: σ squared over σ "
            "squared plus t squared. "
            "For three tosses, the chance of three heads is at most a quarter by Cantelli, against a third by "
            "Chebyshev. "
            "The curve shows the bound as u varies, lowest at u equal to 0.5."
        ) as t:
            t.wait_until("For any shift")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Markov on that")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Pick the best")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("For three tosses")
            self.play(Create(ax), FadeIn(note), run_time=0.8)
            t.wait_until("The curve shows")
            self.play(Create(curve), run_time=1.0)
            self.play(FadeIn(best, scale=0.5), FadeIn(btag), run_time=0.6)

    def chernoff_idea(self):
        sec = "s-sharper-tails-from-chebyshev-to-chernoff"
        self.slide("chernoff-idea", "Chernoff: apply Markov to an exponential", book_section=sec)
        d = kit.Derivation([
            r"P(X \ge a) = P(e^{sX} \ge e^{sa}) &\le e^{-sa}\,M_X(s) \qquad (s > 0)",
            r"P(X \ge a) &\le \inf_{s > 0}\; e^{-sa}\,M_X(s)",
            r"X \sim \text{Binomial}(n, p),\ a = nq: \quad P(X \ge nq) &\le e^{-n\,D(q\,\|\,p)}",
            r"D(q\,\|\,p) &= q\log\frac{q}{p} + (1 - q)\log\frac{1 - q}{1 - p}",
        ])
        self.place(d)
        with self.narrate(
            "Chernoff's method uses the whole generating function instead of two moments. "
            "For any positive s, X is at least a exactly when e to the s X is at least e to the s a. "
            "Markov on that exponential gives e to the minus s a, times the generating function at s. "
            "The bound holds for every positive s, so take the best one. "
            "For a sum of independent pieces the generating function is a product, which makes the bound easy "
            "to compute. "
            "For a binomial with n trials and success probability p, minimising over s gives e to the minus n "
            "times D, where D is the Kullback-Leibler divergence between the two coin biases q and p. "
            "The bound falls exponentially in n."
        ) as t:
            t.wait_until("For any positive")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("The bound holds")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("For a binomial")
            self.play(d.show(2), run_time=1.2)
            self.play(d.show(3), run_time=1.0)

    def chernoff_curve(self):
        sec = "s-sharper-tails-from-chebyshev-to-chernoff"
        self.slide("chernoff-curve", "Choosing the best s", book_section=sec)
        ax = sax([0, 2, 0.25], -5, 2, 1, width=6.8, height=3.9, x_numbers=[0, 0.5, 1, 1.5, 2], decimals=1,
                 x_label=r"s", y_label=r"e^{-70s}M(s)")
        ax.add(log_ticks(ax, [2, 1, 0, -1, -2, -3, -4, -5], 0))
        side = VGroup(
            kit.prose(r"$100$ fair tosses, at least $70$ heads.", size=th.SIZE_SMALL, width=4.6),
            kit.formula(r"M(s) = \big(\tfrac{1 + e^s}{2}\big)^{100}", size=th.SIZE_MATH_SMALL),
            kit.prose(rf"Best $s = {COIN_S:.3f}$, bound $2.7 \times 10^{{-4}}$.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"Exact: $3.9 \times 10^{-5}$.", size=th.SIZE_SMALL, width=4.6, color=th.BAD),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(lambda v: coin_log10_bound(v) - ax.y0, x_range=[0, 2, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        s = ValueTracker(0.05)
        dot = always_redraw(lambda: Dot(pt(ax, s.get_value(), coin_log10_bound(s.get_value())), radius=0.08,
                                        color=th.ORANGE))
        exact = DashedLine(pt(ax, 0, np.log10(COIN_EXACT)), pt(ax, 2, np.log10(COIN_EXACT)), color=th.BAD,
                           stroke_width=2.5)
        with self.narrate(
            "Here is the choice of s, made visible. "
            "Toss a fair coin 100 times and ask for the chance of at least 70 heads. "
            "The curve is the Chernoff bound for each s, on a logarithmic scale. "
            "At s equal to zero it is 1, which says nothing. "
            "As s grows the bound falls, reaches a minimum, and then rises again. "
            "The minimum sits at s equal to the log of 0.7 over 0.3, about 0.85, where the bound is about 2.7 "
            "in ten thousand. "
            "The exact probability, the red line, is about 3.9 in a hundred thousand. "
            "So the best Chernoff bound is within a factor of about 7 of the truth."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), Write(side[1]), run_time=1.2)
            t.wait_until("The curve is")
            self.play(Create(curve), run_time=1.2)
            t.wait_until("At s equal")
            self.add(dot)
            t.wait_until("As s grows")
            self.play(s.animate.set_value(1.6), run_time=1.6)
            self.play(s.animate.set_value(COIN_S), run_time=1.0)
            t.wait_until("The minimum sits")
            self.play(FadeIn(side[2]), run_time=0.7)
            t.wait_until("The exact probability")
            self.play(Create(exact), FadeIn(side[3]), run_time=0.8)

    def seventy_heads(self):
        sec = "s-sharper-tails-from-chebyshev-to-chernoff"
        self.slide("seventy-heads", "Four bounds on seventy heads", book_section=sec)
        rows = [
            ["Markov", r"mean", r"$0.714$", r"$18{,}200$"],
            ["Chebyshev", r"mean, variance", r"$0.0625$", r"$1{,}600$"],
            ["Cantelli", r"mean, variance, one tail", r"$0.0588$", r"$1{,}500$"],
            ["Chernoff", r"whole MGF", r"$2.7 \times 10^{-4}$", r"$7$"],
            ["exact", r"binomial", r"$3.9 \times 10^{-5}$", r"$1$"],
        ]
        tab = kit.table(rows, header=["bound", "uses", r"$P(X \ge 70) \le$", "times the truth"],
                        align=["l", "l", "r", "r"], size=th.SIZE_SMALL)
        note = kit.prose(r"Each step up in information buys a factor; the jump to the MGF buys the most.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Put all four side by side for the seventy heads. "
            "Markov, knowing only the mean of 50, gives 0.71: about eighteen thousand times too large. "
            "Chebyshev adds the variance and gives one sixteenth, about sixteen hundred times too large. "
            "Cantelli, using one tail, shaves that to 0.059. "
            "Chernoff, using the whole generating function, gives 2.7 in ten thousand, about 7 times the truth. "
            "Every step up in what you know buys a tighter bound. "
            "The jump from two moments to the generating function buys the most by far."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for i, frag in enumerate(["Markov, knowing", "Chebyshev adds", "Cantelli, using", "Chernoff, using"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.6)
            self.play(FadeIn(VGroup(*tab.cells[5])), run_time=0.5)
            t.wait_until("The jump from")
            self.play(FadeIn(note), FadeIn(kit.mark(tab.cells[4][3])), run_time=0.7)

    def decay_rates(self):
        sec = "s-sharper-tails-from-chebyshev-to-chernoff"
        self.slide("decay-rates", "Polynomial against exponential decay", book_section=sec)
        ax = sax([55, 80, 5], -10, 0.5, 2, width=7.4, height=4.0, x_numbers=[55, 60, 65, 70, 75, 80],
                 x_label=r"a \text{ heads}", y_label=r"P(X \ge a)")
        ax.add(log_ticks(ax, [0, -2, -4, -6, -8, -10], 55))
        a = np.arange(55, 81)
        cheb = np.log10(np.minimum(1, 25 / (a - 50.0) ** 2))
        cher = np.log10([np.exp(-100 * kl(v / 100, 0.5)) for v in a])
        ex = np.log10(stats.binom.sf(a - 1, 100, 0.5))
        leg = kit.legend([(r"\text{Chebyshev}", th.ORANGE), (r"\text{Chernoff}", self.color),
                          (r"\text{exact}", th.BAD)])
        side = kit.prose(r"Chebyshev falls like $1/(a - 50)^2$; Chernoff and the truth fall exponentially.",
                         size=th.SIZE_SMALL, width=4.0, color=th.INK_3)
        right = VGroup(leg, side).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, right).arrange(RIGHT, buff=0.6)
        self.place(group)

        def line(ys, col):
            m = VMobject(color=col, stroke_width=3.5)
            m.set_points_smoothly([pt(ax, x, y) for x, y in zip(a, ys)])
            return m

        lc, lh, le = line(cheb, th.ORANGE), line(cher, self.color), line(ex, th.BAD)
        with self.narrate(
            "Move the threshold from 55 heads to 80. "
            "Chebyshev's bound falls like one over the squared distance from 50, a slow polynomial decay. "
            "By 80 heads it still says about 3 percent. "
            "The Chernoff bound falls exponentially, and so does the truth. "
            "At 80 heads the truth is about six in ten billion, and Chernoff is within a factor of 8 of it. "
            "This gap between polynomial and exponential decay is what the concentration inequalities of the "
            "research tier are built on."
        ) as t:
            self.play(Create(ax), FadeIn(leg), run_time=0.9)
            t.wait_until("Chebyshev's bound falls")
            self.play(Create(lc), run_time=1.2)
            t.wait_until("The Chernoff bound")
            self.play(Create(lh), Create(le), run_time=1.4)
            t.wait_until("This gap")
            self.play(FadeIn(side), run_time=0.7)

    # Jensen at work ----------------------------------------------------------

    def speed(self):
        sec = "s-jensen-at-work"
        self.slide("speed", "The average speed trap", book_section=sec)
        ax = kit.axes([20, 70, 10], [0, 3.2, 1], width=6.4, height=3.8, x_numbers=[20, 30, 40, 50, 60, 70],
                      y_numbers=[0, 1, 2, 3], x_label=r"v \text{ (km/h)}", y_label=r"60/v \text{ (min/km)}")
        side = VGroup(
            kit.prose(r"One kilometre at $30$, one at $60$: $V$ is either, equally often.", size=th.SIZE_SMALL,
                      width=5.0),
            kit.formula(r"\mathbb{E}[60/V] = 1.5 \;\ge\; 60/\mathbb{E}[V] = 1.33", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Overall speed $60/1.5 = 40$ km/h, not $45$. The harmonic mean never exceeds the "
                      r"arithmetic mean.", size=th.SIZE_SMALL, width=5.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(lambda v: 60 / v, x_range=[20, 70, 0.2], color=self.color, stroke_width=th.STROKE_CURVE)
        pts = VGroup(Dot(ax.c2p(30, 2), radius=0.08, color=th.ORANGE), Dot(ax.c2p(60, 1), radius=0.08, color=th.ORANGE))
        chord = Line(ax.c2p(30, 2), ax.c2p(60, 1), color=th.ORANGE, stroke_width=3)
        avg = Dot(ax.c2p(45, 1.5), radius=0.08, color=th.ORANGE)
        atag = kit.math_label(r"1.5", color=th.ORANGE).next_to(avg, UR, buff=0.08)
        on = Dot(ax.c2p(45, 60 / 45), radius=0.08, color=th.BAD)
        otag = kit.math_label(r"1.33", color=th.BAD).next_to(on, DL, buff=0.08)
        with self.narrate(
            "The fourth theme is Jensen's inequality, which hides inside everyday calculations. "
            "You drive one kilometre at 30 kilometres an hour and the next at 60. "
            "What was your average speed? "
            "Not 45. "
            "The first kilometre takes 2 minutes and the second takes 1, so the trip takes 3 minutes for 2 "
            "kilometres: 40 kilometres an hour. "
            "Time per kilometre is 60 over v, a convex function. "
            "Its average over the two kilometres is 1.5 minutes, the midpoint of the chord. "
            "Sixty over the average speed is only 1.33, a point on the curve below the chord. "
            "Jensen says the chord always lies above, so the overall speed never exceeds the average of the "
            "speeds."
        ) as t:
            t.wait_until("You drive")
            self.play(Create(ax), FadeIn(side[0]), run_time=0.9)
            t.wait_until("Time per kilometre")
            self.play(Create(curve), FadeIn(pts), run_time=1.0)
            t.wait_until("Its average over")
            self.play(Create(chord), FadeIn(avg), FadeIn(atag), run_time=0.9)
            t.wait_until("Sixty over the average")
            self.play(FadeIn(on), FadeIn(otag), Write(side[1]), run_time=1.0)
            t.wait_until("Jensen says")
            self.play(FadeIn(side[2]), run_time=0.7)

    def growth_trap(self):
        sec = "s-jensen-at-work"
        self.slide("growth-trap", "A gain on average, a loss for most", book_section=sec)
        d = kit.Derivation([
            r"\mathbb{E}[F] &= \tfrac12(1.5) + \tfrac12(0.6) = 1.05",
            r"\mathbb{E}[\log F] &= \tfrac12\log 1.5 + \tfrac12\log 0.6 = -0.053",
            r"\mathbb{E}[\log F] &\le \log \mathbb{E}[F] \qquad (\log \text{ is concave})",
            r"\sqrt{1.5 \times 0.6} &= 0.949 \;\le\; 1.05",
        ])
        note = kit.prose(r"The geometric mean of the growth factors, not the arithmetic mean, sets the typical "
                         r"path. This is the AM--GM inequality.", size=th.SIZE_SMALL, width=11.0, color=th.INK_3)
        col = VGroup(d, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Jensen also explains a trap in investing. "
            "Each year your wealth is multiplied by a factor F: 1.5 or 0.6, each with probability one half. "
            "The expected factor is 1.05, a five percent gain a year on average. "
            "But wealth compounds, so what matters for a typical path is the average of the log of F. "
            "That is minus 0.053, a loss. "
            "The log is concave, so Jensen runs the other way: the average log is at most the log of the "
            "average. "
            "Equivalently, the geometric mean of the factors, the square root of 1.5 times 0.6, is 0.949, below "
            "the arithmetic mean. "
            "This is the inequality between the arithmetic and geometric means, as a case of Jensen."
        ) as t:
            t.wait_until("The expected factor")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("That is minus")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The log is concave")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Equivalently")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("This is the inequality")
            self.play(FadeIn(note), run_time=0.7)

    def growth_sim(self):
        sec = "s-jensen-at-work"
        self.slide("growth-sim", "Ten thousand investors, fifty years", book_section=sec)
        r = kit.rng(813)
        K = (r.random((10000, 50)) < 0.5).sum(1)
        logw = K * np.log10(1.5) + (50 - K) * np.log10(0.6)
        below = float((logw < 0).mean())
        ax = kit.axes([-5, 4, 1], [0, 0.13, 0.05], width=7.4, height=3.6, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4], x_label=r"\text{wealth after 50 years}")
        ax.remove(ax.number_labels)
        ax.add(VGroup(*[kit.math_label(tex, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(v, 0), DOWN,
                                                                                             buff=0.16)
                        for v, tex in [(-4, r"10^{-4}"), (-2, r"10^{-2}"), (0, r"1"), (2, r"10^{2}"),
                                       (4, r"10^{4}")]]))
        side = VGroup(
            kit.prose(r"Median $0.9^{25} = 0.072$.", size=th.SIZE_SMALL, width=4.0),
            kit.prose(rf"${100 * below:.0f}\%$ end below their start.", size=th.SIZE_SMALL, width=4.0),
            kit.prose(r"Yet $\mathbb{E}[W] = 1.05^{50} = 11.5$.", size=th.SIZE_SMALL, width=4.0, color=th.BAD),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        share = np.bincount(K, minlength=51) / len(K)
        step = np.log10(2.5)
        bars = VGroup()
        for k in range(51):
            if share[k] <= 0:
                continue
            x = k * np.log10(1.5) + (50 - k) * np.log10(0.6)
            if not -5 <= x <= 4:
                continue
            p0, p1 = ax.c2p(x - step * 0.4, 0), ax.c2p(x + step * 0.4, share[k])
            col = th.BAD if x < 0 else self.color
            bars.add(Rectangle(width=p1[0] - p0[0], height=max(p1[1] - p0[1], 0.01), fill_color=col,
                               fill_opacity=0.4, stroke_color=col, stroke_width=1.2).move_to((p0 + p1) / 2))
        one = kit.vline(ax, 0, 0.125, color=th.INK)
        mean = kit.vline(ax, np.log10(1.05**50), 0.125, color=th.ORANGE)
        mtag = kit.math_label(r"\text{mean}", color=th.ORANGE).next_to(ax.c2p(np.log10(1.05**50), 0.125), UR,
                                                                    buff=0.05)
        with self.narrate(
            "Simulate it. "
            "Ten thousand investors each face fifty years of these factors, independently. "
            "The histogram shows final wealth on a logarithmic scale, starting from 1. "
            "The typical investor ends with about 7 percent of their starting wealth: the median is 0.9 to the "
            "25. "
            "About three quarters end below where they started, shown in red. "
            "Yet the expected wealth is 1.05 to the fiftieth, about 11.5 times the start. "
            "The mean is carried by a few lucky investors far out in the right tail. "
            "A positive expected return is not the same as a good bet for you."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("The histogram shows")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.05), Create(one),
                      run_time=1.8)
            t.wait_until("The typical investor")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("About three quarters")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Yet the expected")
            self.play(Create(mean), FadeIn(mtag), FadeIn(side[2]), run_time=0.9)

    def gibbs(self):
        sec = "s-jensen-at-work"
        self.slide("gibbs", "Divergence is never negative", book_section=sec)
        d = kit.Derivation([
            r"-D(p\,\|\,q) &= \mathbb{E}_p\Big[\log\frac{q(X)}{p(X)}\Big]",
            r"&\le \log \mathbb{E}_p\Big[\frac{q(X)}{p(X)}\Big]",
            r"&= \log \sum_{x:\,p(x) > 0} q(x) \;\le\; \log 1 = 0",
        ])
        notes = kit.bullets([
            r"So $D(p\,\|\,q) \ge 0$, with equality only when $p = q$: Gibbs' inequality.",
            rf"The Chernoff exponent for $70$ heads is $100 \times D(0.7\,\|\,0.5) = {100 * COIN_KL:.2f}$.",
            r"The same fact makes maximum likelihood consistent (chapter on likelihood).",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(d, notes).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The divergence in the Chernoff exponent is itself an expectation, and Jensen tells you its sign. "
            "Take two mass functions, p and q. "
            "Minus the divergence is the average, under p, of the log of q over p. "
            "The log is concave, so that average is at most the log of the average of q over p. "
            "Under p, the average of q over p is the total of q, which is at most 1. "
            "So the divergence is never negative, and it is zero only when the two distributions agree. "
            "That is Gibbs' inequality. "
            "For the coin, 100 times the divergence between 0.7 and 0.5 is about 8.23, and e to the minus 8.23 "
            "is the Chernoff bound you saw. "
            "The same inequality is why maximum likelihood finds the truth, as the chapter on likelihood shows."
        ) as t:
            t.wait_until("Minus the divergence")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The log is concave")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Under p, the average")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("So the divergence")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("For the coin")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("The same inequality")
            self.play(FadeIn(notes[2], shift=RIGHT * 0.15), run_time=0.7)

    def jensen_fails(self):
        sec = "s-jensen-at-work"
        self.slide("jensen-fails", "When convexity covers only part of the range", book_section=sec)
        ax = kit.axes([-2.5, 2, 0.5], [-9, 4, 1], width=5.8, height=4.0, x_numbers=[-2, -1, 0, 1, 2],
                      y_numbers=[-8, -4, 0, 4], x_label=r"x")
        side = VGroup(
            kit.prose(r"$g(x) = x^3$: concave for $x < 0$, convex for $x > 0$.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"$X = -2$ with probability $\tfrac13$, $X = 1$ with probability $\tfrac23$.",
                      size=th.SIZE_SMALL, width=5.2),
            kit.formula(r"\mathbb{E}[X^3] = -\tfrac83 + \tfrac23 = -2 \;<\; 0 = g(\mathbb{E}[X])",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"Jensen needs convexity wherever $X$ can land.", size=th.SIZE_SMALL, width=5.2,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(lambda x: x**3, x_range=[-2.08, 1.58, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        pts = VGroup(Dot(ax.c2p(-2, -8), radius=0.08, color=th.ORANGE), Dot(ax.c2p(1, 1), radius=0.08, color=th.ORANGE))
        chord = Line(ax.c2p(-2, -8), ax.c2p(1, 1), color=th.ORANGE, stroke_width=3)
        avg = Dot(ax.c2p(0, -2), radius=0.09, color=th.ORANGE)
        atag = kit.math_label(r"\mathbb{E}[X^3] = -2", color=th.ORANGE).next_to(avg, RIGHT, buff=0.15)
        g0 = Dot(ax.c2p(0, 0), radius=0.09, color=th.BAD)
        with self.narrate(
            "Jensen's inequality comes with a condition that is easy to forget. "
            "Take g of x equal to x cubed, which is concave for negative x and convex for positive x. "
            "Let X be minus 2 with probability one third and 1 with probability two thirds, so its mean is 0. "
            "The average of X cubed is minus 8 thirds plus 2 thirds, which is minus 2. "
            "That is below g of the mean, which is 0. "
            "The weighted average sits on the chord, and here the chord passes below the curve at zero. "
            "Jensen's direction failed because X spends time where g is concave."
        ) as t:
            self.play(Create(ax), Create(curve), FadeIn(side[0]), run_time=1.2)
            t.wait_until("Let X be")
            self.play(FadeIn(pts), FadeIn(side[1]), run_time=0.8)
            t.wait_until("The average of X cubed")
            self.play(Create(chord), FadeIn(avg), FadeIn(atag), run_time=1.0)
            t.wait_until("That is below")
            self.play(FadeIn(g0, scale=0.5), Write(side[2]), run_time=1.0)
            t.wait_until("Jensen's direction")
            self.play(FadeIn(side[3]), run_time=0.7)

    # Heavy tails -------------------------------------------------------------

    def limits_matter(self):
        sec = "s-heavy-tails-when-the-mean-is-fragile-or-missing"
        self.slide("limits-matter", "The Cauchy integral depends on its limits", book_section=sec)
        ax = sax([0, 20, 5], -0.05, 0.4, 0.1, width=6.6, height=3.8, x_numbers=[0, 5, 10, 15, 20],
                 x_label=r"R")
        ax.add(y_ticks(ax, [0, 0.1, 0.2, 0.3], 0))
        f = kit.formula(r"\int_{-R}^{cR} \frac{x\,dx}{\pi(1 + x^2)} = \frac{1}{2\pi}\log\frac{1 + c^2R^2}{1 + R^2}"
                        r"\;\to\; \frac{\log c}{\pi}", size=th.SIZE_MATH_SMALL)
        cols = [th.INK_3, self.color, th.ORANGE]
        leg = kit.legend([(r"c = 1 \to 0", cols[0]), (r"c = 2 \to 0.221", cols[1]), (r"c = 3 \to 0.350", cols[2])])
        side = VGroup(leg, kit.prose(r"Choose $c$ and you can reach any number. A value that depends on how you "
                                     r"take the limit is not a property of the distribution.",
                                     size=th.SIZE_SMALL, width=4.6, color=th.INK_3)).arrange(DOWN, buff=0.5,
                                                                                            aligned_edge=LEFT)
        row = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        col = VGroup(f, row).arrange(DOWN, buff=0.45)
        self.place(col)
        curves = [ax.plot(lambda R, c=c: np.log((1 + c * c * R * R) / (1 + R * R)) / (2 * np.pi) - ax.y0,
                          x_range=[0, 20, 0.05],
                          color=k, stroke_width=3.5) for c, k in zip([1, 2, 3], cols)]
        with self.narrate(
            "The fifth theme is heavy tails. "
            "The undergraduate lecture showed that the Cauchy distribution has no mean. "
            "Here is what that means in a calculation. "
            "Integrate x times the Cauchy density from minus R to R: by symmetry you get zero for every R. "
            "Stretch only the right limit, to 2 R. "
            "As R grows the integral settles at log 2 over pi, about 0.22. "
            "Stretch it to 3 R and you get about 0.35. "
            "By choosing the stretch you can reach any number you like. "
            "A value that depends on how you take the limit is not a property of the distribution, and that is "
            "exactly what the condition E of absolute X finite rules out."
        ) as t:
            self.play(Write(f), Create(ax), run_time=1.2)
            t.wait_until("Integrate x times")
            self.play(Create(curves[0]), run_time=0.9)
            t.wait_until("Stretch only the right")
            self.play(Create(curves[1]), run_time=1.2)
            t.wait_until("Stretch it to 3")
            self.play(Create(curves[2]), FadeIn(leg), run_time=1.0)
            t.wait_until("By choosing")
            self.play(FadeIn(side[1]), run_time=0.7)

    def _log_n_axes(self, y_lo, y_hi, step, nums, width=7.4, height=3.8):
        ax = sax([1, 5, 1], y_lo, y_hi, step, width=width, height=height)
        ax.add(VGroup(*[kit.math_label(tex, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(pt(ax, v, y_lo), DOWN,
                                                                                             buff=0.16)
                        for v, tex in [(1, "10"), (2, "100"), (3, "10^3"), (4, "10^4"), (5, "10^5")]]))
        ax.add(VGroup(*[kit.math_label(f"{v:g}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(pt(ax, 1, v), LEFT,
                                                                                                 buff=0.14)
                        for v in nums]))
        ax.add(kit.math_label("n", size=th.SIZE_LABEL, color=th.INK_3).next_to(pt(ax, 5, y_lo), DOWN, buff=0.6)
               .align_to(pt(ax, 5, y_lo), RIGHT))
        return ax

    def _running_path(self, ax, means, lo, hi, color):
        grid = np.unique(np.round(np.logspace(1, 5, 500)).astype(int))
        pts = [pt(ax, np.log10(n), float(np.clip(means[n - 1], lo, hi))) for n in grid]
        m = VMobject(color=color, stroke_width=3)
        m.set_points_as_corners(pts)
        return m

    def running_means(self):
        sec = "s-heavy-tails-when-the-mean-is-fragile-or-missing"
        self.slide("running-means", "One running mean settles; the other never does", book_section=sec)
        r = kit.rng(814)
        m = 100000
        steps = np.arange(1, m + 1)
        nm = np.cumsum(r.standard_normal(m)) / steps
        cm = np.cumsum(r.standard_cauchy(m)) / steps
        ax = self._log_n_axes(-24, 2, 2, [-20, -10, 0])
        tab = kit.table(
            [[f"${k:,}$".replace(",", "{,}"), f"${nm[k - 1]:.3f}$", f"${cm[k - 1]:.2f}$"]
             for k in [100, 1000, 10000, 100000]],
            header=["$n$", "normal", "Cauchy"], align="r", size=th.SIZE_SMALL,
        )
        group = VGroup(ax, tab).arrange(RIGHT, buff=0.6)
        self.place(group)
        zero = DashedLine(pt(ax, 1, 0), pt(ax, 5, 0), color=th.INK_4, stroke_width=1.5)
        pn = self._running_path(ax, nm, -24, 2, th.INK_3)
        pc = self._running_path(ax, cm, -24, 2, self.color)
        leg = kit.legend([(r"\text{normal}", th.INK_3), (r"\text{Cauchy}", self.color)])
        leg.next_to(pt(ax, 3.4, -16), RIGHT, buff=0)
        with self.narrate(
            "The same failure shows up in data. "
            "Draw a hundred thousand values from a standard normal and a hundred thousand from a standard "
            "Cauchy, and track the running mean of each. "
            "The horizontal axis is logarithmic. "
            "The normal running mean closes in on zero: by a hundred thousand draws it is within a few "
            "thousandths. "
            "The Cauchy running mean lurches each time an enormous value arrives, and it never settles. "
            "It never will. "
            "The postgraduate pages prove that the mean of n independent standard Cauchy values is again "
            "standard Cauchy, whatever n is. "
            "Averaging a thousand Cauchy readings tells you no more than one."
        ) as t:
            self.play(Create(ax), Create(zero), FadeIn(leg), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      run_time=1.0)
            t.wait_until("The normal running")
            self.play(Create(pn), *[FadeIn(row[1]) for row in tab.cells[1:]], *[FadeIn(row[0]) for row in tab.cells[1:]],
                      run_time=1.6)
            t.wait_until("The Cauchy running")
            self.play(Create(pc), *[FadeIn(row[2]) for row in tab.cells[1:]], run_time=2.4)

    def pareto(self):
        sec = "s-heavy-tails-when-the-mean-is-fragile-or-missing"
        self.slide("pareto", "A mean but no variance", book_section=sec)
        r = kit.rng(815)
        m = 100000
        P = r.random(m) ** (-1 / 1.5)
        pm = np.cumsum(P) / np.arange(1, m + 1)
        ax = self._log_n_axes(1, 5, 1, [1, 2, 3, 4, 5], width=6.6)
        side = VGroup(
            kit.formula(r"P(X > x) = x^{-1.5}, \quad x \ge 1", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}[X] = 1 + \int_1^\infty x^{-1.5}\,dx = 3", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}[X^2] = \infty", size=th.SIZE_MATH_SMALL, color=th.BAD),
            kit.prose(r"The law of large numbers needs only the mean; Chebyshev needs the variance and is silent.",
                      size=th.SIZE_SMALL, width=4.8, color=th.INK_3),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        three = DashedLine(pt(ax, 1, 3), pt(ax, 5, 3), color=th.ORANGE, stroke_width=2)
        path = self._running_path(ax, pm, 1, 5, self.color)
        with self.narrate(
            "Between the normal and the Cauchy sit distributions with a mean but no variance. "
            "Take the Pareto law whose chance of exceeding x is x to the minus 1.5, for x at least 1. "
            "The tail-sum formula gives its mean: 1 plus the integral of the survival curve beyond 1, which is "
            "3. "
            "Its second moment is infinite, so it has no variance. "
            "The law of large numbers needs only a finite mean, so the running mean does head for 3. "
            "But Chebyshev is silent, and the approach is slow and jumpy: after ten thousand draws this run is "
            "at 2.91, after a hundred thousand at 3.06. "
            "City sizes, file sizes, and insurance losses often have tails like this, which is why their "
            "averages need care."
        ) as t:
            self.play(Write(side[0]), Create(ax), run_time=1.0)
            t.wait_until("The tail-sum formula")
            self.play(Write(side[1]), run_time=1.0)
            t.wait_until("Its second moment")
            self.play(Write(side[2]), run_time=0.7)
            t.wait_until("The law of large")
            self.play(Create(three), Create(path), run_time=2.2)
            t.wait_until("But Chebyshev")
            self.play(FadeIn(side[3]), run_time=0.7)

    def max_share(self):
        sec = "s-heavy-tails-when-the-mean-is-fragile-or-missing"
        self.slide("max-share", "A diagnostic: what does the largest value carry?", book_section=sec)
        r = kit.rng(816)
        E = r.exponential(3.0, 10000)
        P = r.random(10000) ** (-1 / 1.5)
        se, sp = E.max() / E.sum(), P.max() / P.sum()
        ax = kit.axes([0, 3, 0.5], [0, 2, 1], width=6.4, height=2.2, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3], x_label=r"\text{share of the total (\%)}")
        tab = kit.table(
            [["exponential", "$3$", "every moment finite", f"${100 * se:.2f}\\%$"],
             ["Pareto, $1.5$", "$3$", "no variance", f"${100 * sp:.1f}\\%$"]],
            header=["$10{,}000$ draws", "mean", "", "largest value's share"],
            align=["l", "c", "l", "r"], size=th.SIZE_SMALL,
        )
        col = VGroup(tab, ax).arrange(DOWN, buff=0.6)
        self.place(col)
        b1 = Rectangle(width=ax.c2p(100 * se, 0)[0] - ax.c2p(0, 0)[0] + 0.02, height=0.45, fill_color=th.INK_3,
                       fill_opacity=0.5, stroke_width=0).move_to(ax.c2p(0, 1.45), aligned_edge=LEFT)
        b2 = Rectangle(width=ax.c2p(100 * sp, 0)[0] - ax.c2p(0, 0)[0], height=0.45, fill_color=self.color,
                       fill_opacity=0.5, stroke_width=0).move_to(ax.c2p(0, 0.55), aligned_edge=LEFT)
        l1 = kit.label("exponential", size=th.SIZE_LABEL, color=th.INK_3).next_to(b1, RIGHT, buff=0.15)
        l2 = kit.label("Pareto", size=th.SIZE_LABEL, color=self.color).next_to(b2, RIGHT, buff=0.15)
        with self.narrate(
            "How do you notice a heavy tail in your own data? "
            "One quick check is the share of the total carried by the single largest value. "
            "Draw ten thousand values from an exponential with mean 3, and the largest is about a tenth of a "
            "percent of the sum. "
            "Draw ten thousand from the Pareto law, also with mean 3, and the largest alone carries about 2.3 "
            "percent, more than twenty times as much. "
            "When one observation can move the total that much, the sample mean is fragile, and its usual "
            "standard error, which needs a variance, may not mean anything."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), Create(ax), run_time=0.8)
            t.wait_until("Draw ten thousand values from")
            self.play(FadeIn(VGroup(*tab.cells[1])), GrowFromEdge(b1, LEFT), FadeIn(l1), run_time=0.9)
            t.wait_until("Draw ten thousand from the Pareto")
            self.play(FadeIn(VGroup(*tab.cells[2])), GrowFromEdge(b2, LEFT), FadeIn(l2), run_time=1.2)

    def st_petersburg(self):
        sec = "s-heavy-tails-when-the-mean-is-fragile-or-missing"
        self.slide("st-petersburg", "An infinite mean from a fair coin", book_section=sec)
        ax = kit.axes([0, 11, 1], [0, 10.5, 2], width=5.8, height=3.6, x_numbers=[1, 2, 4, 6, 8, 10],
                      y_numbers=[0, 2, 4, 6, 8, 10], x_label=r"\text{terms}", y_label=r"\text{partial sum}")
        side = VGroup(
            kit.prose(r"Toss until the first head; $k$ tosses pay $2^k$ rupees.", size=th.SIZE_SMALL, width=5.4),
            kit.formula(r"\mathbb{E}[\text{payoff}] = \sum_{k \ge 1} 2^k \cdot 2^{-k} = 1 + 1 + \cdots = \infty",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}[\log_2 \text{payoff}] = \mathbb{E}[K] = 2", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Under log utility the game is worth $2^2 = 4$ rupees: Jensen, with a concave utility.",
                      size=th.SIZE_SMALL, width=5.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        bars = VGroup()
        for k in range(1, 11):
            p0, p1 = ax.c2p(k - 0.38, 0), ax.c2p(k + 0.38, k)
            bars.add(Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=self.color, fill_opacity=0.35,
                               stroke_color=self.color, stroke_width=1.5).move_to((p0 + p1) / 2))
        with self.narrate(
            "A mean can also be infinite. "
            "Toss a fair coin until the first head, and receive 2 to the k rupees if that takes k tosses. "
            "Each outcome contributes its payoff times its probability, 2 to the k times 2 to the minus k, "
            "which is 1. "
            "The partial sums climb by 1 forever, so the expectation is infinite. "
            "This is the St Petersburg game, and nobody would pay a large fee to play it. "
            "That mismatch is how expected utility entered economics. "
            "Value the payoff by its logarithm instead: the expected log, base 2, is the expected number of "
            "tosses, 2. "
            "So under log utility the game is worth 2 squared, 4 rupees. "
            "A concave utility pulls the value down, which is Jensen's inequality again."
        ) as t:
            self.play(FadeIn(side[0]), run_time=0.7)
            t.wait_until("Each outcome")
            self.play(Create(ax), run_time=0.7)
            t.wait_until("The partial sums")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.2), Write(side[1]),
                      run_time=1.8)
            t.wait_until("Value the payoff")
            self.play(Write(side[2]), run_time=1.0)
            t.wait_until("So under log")
            self.play(FadeIn(side[3]), run_time=0.7)

    def heavy_practice(self):
        sec = "s-heavy-tails-when-the-mean-is-fragile-or-missing"
        self.slide("heavy-practice", "Working with heavy tails", book_section=sec)
        rows = kit.bullets([
            r"Ask whether $\mathbb{E}|X| < \infty$ before you average; a model can lack a mean.",
            r"Plot the running mean. A curve that lurches after thousands of points is a warning.",
            r"Check how much of the total the largest few values carry.",
            r"Report the median, or a trimmed mean, beside the mean.",
            r"Without a finite variance, $\bar X \pm 2\,\widehat{\operatorname{SE}}$ has no guarantee.",
        ], size=th.SIZE_SMALL, width=11.8, marker_color=th.BAD, buff=0.32)
        self.place(rows)
        with self.narrate(
            "Here is the practice in five lines. "
            "Before you average, ask whether the quantity has a mean at all; a model can lack one. "
            "Plot the running mean: a curve that still lurches after thousands of points is a warning. "
            "Check how much of the total the largest few values carry. "
            "Report a median or a trimmed mean beside the mean, since neither is moved much by one wild value. "
            "And remember that the familiar interval, the mean plus or minus two standard errors, rests on a "
            "finite variance."
        ) as t:
            for row, frag in zip(rows, ["Before you average", "Plot the running", "Check how much", "Report a median",
                                        "And remember"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Sticker album -----------------------------------------------------------

    def album(self):
        sec = "s-an-extended-example-completing-a-sticker-album"
        self.slide("album", "Worked example: fifty stickers, one per packet", book_section=sec)
        q = kit.callout(
            "example",
            r"An album has $n = 50$ stickers. Each packet holds one, equally likely to be any of the $50$, "
            r"independently. $T$ is the number of packets needed to fill the album.",
            self.tier, width=11.5, size=th.SIZE_SMALL,
        )
        d = kit.Derivation([
            r"T &= G_1 + G_2 + \cdots + G_{50}",
            r"G_i &\sim \text{Geometric}(p_i), \qquad p_i = \frac{50 - i + 1}{50}",
        ])
        dots = VGroup(*[Circle(radius=0.11, stroke_color=self.color, stroke_width=2,
                               fill_color=self.color, fill_opacity=0.0) for _ in range(25)]).arrange(RIGHT, buff=0.12)
        col = VGroup(q, d, dots).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The sixth theme puts everything together on one example. "
            "An album has 50 stickers. "
            "Each packet holds one sticker, equally likely to be any of the 50, independently of other packets. "
            "Let T be the number of packets needed to fill the album. "
            "Split the wait into stages. "
            "Once you hold i minus 1 different stickers, each packet brings one you lack with probability 50 minus "
            "i plus 1, over 50. "
            "The number of packets that stage takes is geometric with that success probability, and T is the "
            "sum of the fifty stages. "
            "Early stages are quick, because almost every packet brings a sticker you lack. "
            "Late stages drag."
        ) as t:
            self.play(FadeIn(q, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Split the wait")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Once you hold")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Early stages")
            self.play(FadeIn(dots), run_time=0.4)
            self.play(LaggedStart(*[d_.animate.set_fill(opacity=0.7) for d_ in dots], lag_ratio=0.08), run_time=1.6)

    def album_mean(self):
        sec = "s-an-extended-example-completing-a-sticker-album"
        self.slide("album-mean", "The mean by linearity", book_section=sec)
        stage = np.array([ALBUM_N / (ALBUM_N - i + 1) for i in range(1, ALBUM_N + 1)])
        first30 = float(stage[:30].sum())
        ax = kit.axes([0, 51, 5], [0, 52, 10], width=7.0, height=3.7, x_numbers=[1, 10, 20, 30, 40, 50],
                      y_numbers=[0, 10, 20, 30, 40, 50], x_label=r"\text{stage } i", y_label=r"\mathbb{E}[G_i]")
        side = VGroup(
            kit.formula(r"\mathbb{E}[T] = \sum_{i=1}^{50} \frac{50}{50 - i + 1} = 50\,H_{50}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"= 50 \times 4.499 \approx 225", size=th.SIZE_MATH_SMALL),
            kit.prose(rf"The first $30$ stickers: ${first30:.0f}$ packets. The last one alone: $50$.",
                      size=th.SIZE_SMALL, width=4.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        bars = VGroup()
        for i, h in enumerate(stage, start=1):
            p0, p1 = ax.c2p(i - 0.4, 0), ax.c2p(i + 0.4, h)
            col = th.ORANGE if i <= 30 else self.color
            bars.add(Rectangle(width=p1[0] - p0[0], height=max(p1[1] - p0[1], 0.01), fill_color=col, fill_opacity=0.45,
                               stroke_width=0).move_to((p0 + p1) / 2))
        with self.narrate(
            "A geometric stage with success probability p takes 1 over p packets on average. "
            "Each bar is one stage's mean, 50 over the number of stickers still missing. "
            "By linearity the expected total is the sum of the bars: 50 times the harmonic number H 50, the sum "
            "of one over k up to 50. "
            "That comes to about 225 packets. "
            "Look at where the packets go. "
            "The first thirty stickers, in orange, take about 45 packets together. "
            "The very last sticker alone takes 50 on average. "
            "Most of the cost of an album is the last few stickers."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Each bar")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.04), run_time=2.0)
            t.wait_until("By linearity")
            self.play(Write(side[0]), run_time=1.1)
            t.wait_until("That comes to")
            self.play(Write(side[1]), run_time=0.8)
            t.wait_until("The first thirty")
            self.play(FadeIn(side[2]), run_time=0.7)

    def album_variance(self):
        sec = "s-an-extended-example-completing-a-sticker-album"
        self.slide("album-variance", "Independent stages: the variances add", book_section=sec)
        d = kit.Derivation([
            r"\operatorname{Var}(G_i) &= \frac{1 - p_i}{p_i^2}",
            r"\operatorname{Var}(T) &= \sum_{i=1}^{50} \frac{1 - p_i}{p_i^2} = 50^2 \sum_{k=1}^{50} \frac{1}{k^2} "
            r"- 50\,H_{50}",
            rf"&= {ALBUM_VAR:.0f}, \qquad \operatorname{{SD}}(T) \approx {ALBUM_SD:.0f}",
        ])
        note = kit.bullets([
            r"The mean needed only linearity. The variance needs independence: each stage starts afresh.",
            r"The geometric variance came from the tail-sum trick earlier.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(d, note).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The spread needs one more ingredient. "
            "Each stage's variance is the geometric formula from the tail-sum slide: 1 minus p over p squared. "
            "Each stage starts afresh on packets that are independent of everything before it, so the stages "
            "are independent and their variances add. "
            "The sum simplifies to 50 squared times the sum of one over k squared, minus 50 times H 50. "
            "That is about 3838, so the standard deviation is about 62 packets. "
            "Notice the different demands: the mean needed only linearity, but adding variances needed "
            "independence."
        ) as t:
            t.wait_until("Each stage's variance")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("The sum simplifies")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("That is about")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("Notice the different")
            self.play(FadeIn(note[0], shift=RIGHT * 0.15), FadeIn(note[1], shift=RIGHT * 0.15), run_time=0.8)

    def _album_sim(self):
        if hasattr(self, "_asim"):
            return self._asim
        r = kit.rng(817)
        reps = 20000
        T = np.zeros(reps, dtype=int)
        for i in range(1, ALBUM_N + 1):
            T += r.geometric((ALBUM_N - i + 1) / ALBUM_N, reps)
        self._asim = T
        return T

    def album_sim(self):
        sec = "s-an-extended-example-completing-a-sticker-album"
        self.slide("album-sim", "Twenty thousand albums", book_section=sec)
        T = self._album_sim()
        edges = np.arange(50, 700.1, 20)
        ax = kit.axes([50, 700, 50], [0, 0.0075, 0.0025], width=8.0, height=3.6, show_y_axis=False,
                      x_numbers=[100, 200, 300, 400, 500, 600, 700], x_label=r"T \text{ packets}")
        side = VGroup(
            kit.prose(rf"Mean ${T.mean():.0f}$, SD ${T.std():.0f}$.", size=th.SIZE_SMALL, width=3.6),
            kit.prose(rf"Median ${np.median(T):.0f}$: skewed right.", size=th.SIZE_SMALL, width=3.6),
            kit.prose(rf"${100 * (T >= 450).mean():.2f}\%$ need $450$ or more.", size=th.SIZE_SMALL, width=3.6,
                      color=th.BAD),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        hist = kit.RunningHistogram(ax, edges, color=self.color, fill_opacity=0.35)
        self.add(hist.bars)
        mline = kit.vline(ax, ALBUM_MEAN, 0.0072, color=th.ORANGE)
        mtag = kit.math_label(r"225", color=th.ORANGE).next_to(ax.c2p(ALBUM_MEAN, 0.0072), UR, buff=0.05)
        cut = kit.vline(ax, 450, 0.0072, color=th.BAD)
        ctag = kit.math_label(r"450", color=th.BAD).next_to(ax.c2p(450, 0.0072), UR, buff=0.05)
        with self.narrate(
            "Check the algebra by simulation. "
            "Fill twenty thousand albums and record how many packets each one took. "
            "The average is about 226 and the standard deviation about 62, matching the formulas. "
            "The histogram is skewed to the right: the median, 215, sits below the mean, and a few unlucky "
            "collectors need more than 600 packets. "
            "Only about 6 albums in a thousand need 450 packets or more, twice the mean. "
            "What can the inequalities say about that tail?"
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("Fill twenty")
            for c in np.array_split(T, 6):
                hist.add(np.clip(c, 50, 699))
                self.play(hist.update(), run_time=0.4)
            t.wait_until("The average is")
            self.play(Create(mline), FadeIn(mtag), FadeIn(side[0]), run_time=0.8)
            t.wait_until("The histogram is skewed")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Only about")
            self.play(Create(cut), FadeIn(ctag), FadeIn(side[2]), run_time=0.8)

    def album_tail(self):
        sec = "s-an-extended-example-completing-a-sticker-album"
        self.slide("album-tail", "How likely is a wait of 450 packets?", book_section=sec)
        mk = ALBUM_MEAN / 450
        ch = ALBUM_VAR / (450 - ALBUM_MEAN) ** 2
        ca = ALBUM_VAR / (ALBUM_VAR + (450 - ALBUM_MEAN) ** 2)
        T = self._album_sim()
        tab = kit.table(
            [
                ["Markov", r"$225/450$", f"${mk:.3f}$"],
                ["Chebyshev", r"$3838/225^2$", f"${ch:.3f}$"],
                ["Cantelli", r"$3838/(3838 + 225^2)$", f"${ca:.3f}$"],
                ["exact", "inclusion--exclusion", f"${ALBUM_EXACT:.4f}$"],
                ["simulation", r"$20{,}000$ albums", f"${(T >= 450).mean():.4f}$"],
            ],
            header=["", "computation", r"$P(T \ge 450)$"],
            align=["l", "l", "r"], size=th.SIZE_SMALL,
        )
        note = kit.prose(r"Valid, and more than ten times too large: two moments cannot see an exponential tail.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Ask for the chance of needing at least 450 packets. "
            "Markov, from the mean alone, says at most one half. "
            "Chebyshev, with a deviation of 225 packets, says at most 0.076. "
            "Cantelli, for the upper tail only, says 0.070. "
            "The exact answer, from inclusion and exclusion over the stickers still missing, is about 0.0057, "
            "and the simulation agrees. "
            "Every bound is valid, and the best is more than ten times too large. "
            "Two moments cannot see that the tail of T decays exponentially."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for i, frag in enumerate(["Markov, from", "Chebyshev, with", "Cantelli, for", "The exact answer"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.6)
            self.play(FadeIn(VGroup(*tab.cells[5])), run_time=0.5)
            t.wait_until("Every bound")
            self.play(FadeIn(note), run_time=0.7)

    def album_union(self):
        sec = "s-an-extended-example-completing-a-sticker-album"
        self.slide("album-union", "Structure beats moments", book_section=sec)
        d = kit.Derivation([
            r"\{T > t\} &= \bigcup_{j=1}^{50} \{\text{sticker } j \text{ missing after } t \text{ packets}\}",
            r"P(T > t) &\le \sum_{j=1}^{50} \Big(1 - \tfrac{1}{50}\Big)^{t} = 50 \times 0.98^{t}",
            rf"t = 449: \quad P(T \ge 450) &\le {ALBUM_UNION:.5f} \qquad (\text{{exact }} {ALBUM_EXACT:.5f})",
        ])
        notes = kit.bullets([
            r"Use what you know about how $T$ arises, not only its mean and variance.",
            r"This bound is the first term of the inclusion--exclusion sum, which is why it is so close.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(d, notes).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "You can do far better by using how T arises. "
            "The album is still incomplete after t packets exactly when at least one sticker is missing. "
            "The chance that one particular sticker is missing is 0.98 to the t. "
            "The chance of a union of events is at most the sum of their chances, so the chance of an "
            "incomplete album is at most 50 times 0.98 to the t. "
            "At 449 packets that gives 0.00575, against an exact value of 0.00573. "
            "It is the first term of the inclusion-exclusion sum, and here it is almost the whole answer. "
            "The lesson of the album is the lesson of the lecture: expectation and two moments give quick, "
            "safe answers, and knowing the structure gives sharp ones."
        ) as t:
            t.wait_until("The album is still")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The chance of a union")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("At 449")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("It is the first term")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("The lesson")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)

    def checklist(self):
        self.slide("checklist", "A checklist for expectation in practice",
                   book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets([
            r"For a mean, write the quantity as a sum of indicators; independence is not needed.",
            r"For a non-negative variable, try the tail sum $\sum_k P(X \ge k)$ or $\int P(X > x)\,dx$.",
            r"For a variance, check independence before adding; otherwise include covariances.",
            r"For moments of a sum, expand $\log M$ and add cumulants.",
            r"For a tail, use the most you know: Markov, Chebyshev, Chernoff, or the structure itself.",
            r"Before averaging, check that the mean exists and the tail is not too heavy.",
        ], size=th.SIZE_SMALL, width=11.8, marker_color=self.color, buff=0.3)
        self.place(rows)
        with self.narrate(
            "Here is the lecture as a checklist. "
            "For a mean, look for a way to write the quantity as a sum of indicators, and remember that "
            "linearity needs no independence. "
            "For a non-negative variable, try the tail-sum formula. "
            "For a variance, check independence before you add, and include the covariances when it fails. "
            "For the moments of a sum, take the log of the generating function and add cumulants. "
            "For a tail probability, use the most you know: Markov with a mean, Chebyshev with a variance, "
            "Chernoff with the generating function, or the structure of the problem itself. "
            "And before you average anything, check that the mean exists and that the tail is not too heavy to "
            "trust."
        ) as t:
            for row, frag in zip(rows, ["For a mean", "For a non-negative", "For a variance", "For the moments",
                                        "For a tail", "And before"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
