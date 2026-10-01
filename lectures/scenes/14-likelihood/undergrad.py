"""Chapter 14, undergraduate tier: the likelihood function, the score, and Fisher information.

Teaches from content/chapters/14-likelihood/undergrad.md. Numbers (checked
with numpy and scipy):

- Two readings: five readings 4.1, 5.3, 4.6, 6.0, 5.2 from N(mu, 1). The
  likelihood prod phi(x_i - mu) peaks at x-bar = 5.04, where it is 0.00355.
- Score: the clinic counts 3, 5, 4, 6, 2 (Poisson). l(lambda) = 20 ln lambda
  - 5 lambda + const, score 20/lambda - 5 = 0 at lambda-hat = 4, and
  l''(4) = -20/16 = -1.25 < 0.
- Normal, both unknown: the same five readings give mu-hat = 5.04 and
  sigma-hat^2 = 0.4184 (S^2 = 0.523). Contours drawn at 0.25, 0.75, and 1.5
  below the maximum, l_max = -4.916.
- Bias: 20,000 samples of n = 5 from N(10, 2^2) (seed 1402) give a mean
  sigma-hat^2 of 3.197; theory (n-1)/n * 4 = 3.2.
- Uniform: data 1.2, 3.1, 0.6, 2.7, 3.8, so theta-hat = x_(n) = 3.8 and
  L(3.8) = 3.8^-5 = 0.00126.
- Invariance: sigma-hat = sqrt(0.4184) = 0.647.
- Information: for a Bernoulli trial I(p) = 1/(p(1-p)) = 4.76 at p = 0.7;
  7 heads in 10 gives observed information 47.6, 70 in 100 gives 476. The
  relative log-likelihood at p = 0.5 is -0.82 for n = 10 and -8.23 for n =
  100.
- Asymptotic normality: 4,000 samples of n = 40 from Exponential(1) (seed
  1403) give lambda-hat with mean 1.028 and standard deviation 0.163, against
  1/sqrt(40) = 0.158.
- Worked example: 2.1, 0.7, 3.4, 1.2, 0.9 sum to 8.3, lambda-hat = 5/8.3 =
  0.602, observed information 5/0.602^2 = 13.8, SE = 1/sqrt(13.8) = 0.269,
  l(lambda-hat) = -7.534.
"""

from manim import *
from scipy import optimize, stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

READINGS = np.array([4.1, 5.3, 4.6, 6.0, 5.2])
CLINIC = np.array([3, 5, 4, 6, 2])
WAITS = np.array([2.1, 0.7, 3.4, 1.2, 0.9])
UNIFORM = np.array([1.2, 3.1, 0.6, 2.7, 3.8])

EXTRA_SAY = [
    ("Kullback-Leibler", "Kullback Libe-ler"),
]


def voiced(text: str) -> str:
    out = []
    for sentence in split_sentences(text):
        for a, b in EXTRA_SAY:
            sentence = sentence.replace(a, b)
        v = spoken(sentence)
        out.append(v[:1].upper() + v[1:])
    return " ".join(out)


def ll_axes(x_range, lo: float, hi: float, step: float, **kw):
    """Axes for a log-likelihood or a score, which can be negative.

    Manim draws the x-axis line at y = 0, which would sit inside or above a
    negative range. These axes run from 0 to `hi - lo` instead; plot with
    `ll_plot` and place points with `at`, which subtract `lo`.
    """
    ax = kit.axes(x_range, [0, hi - lo, step], **kw)
    ax.y0 = lo
    return ax


def at(ax, x: float, y: float):
    return ax.c2p(x, y - ax.y0)


def ll_plot(ax, f, x_range, color, stroke=th.STROKE_CURVE):
    """Plots `f` on `ll_axes`, keeping only the stretch that fits the range."""
    lo, hi = x_range
    grid = np.linspace(lo, hi, 600)
    vals = np.array([f(v) for v in grid]) - ax.y0
    ok = (vals >= 0) & (vals <= ax.y_range[1])
    idx = np.flatnonzero(ok)
    a, b = grid[idx[0]], grid[idx[-1]]
    return ax.plot(lambda v: float(np.clip(f(v) - ax.y0, 0, ax.y_range[1])), x_range=[a, b, (b - a) / 300],
                   color=color, stroke_width=stroke)


def normal_lik(mu: float) -> float:
    return float(np.prod(stats.norm.pdf(READINGS, mu, 1.0)))


def normal_ll(mu: float, v: float) -> float:
    n = len(READINGS)
    return -n / 2 * np.log(2 * np.pi) - n / 2 * np.log(v) - ((READINGS - mu) ** 2).sum() / (2 * v)


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in EXTRA_SAY):
            say = voiced(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Likelihood, as a function. Which parameter value makes the data you actually saw least surprising?"
            )
        )
        self.two_readings()
        self.score()
        self.normal_model()
        self.bias()
        self.exponential()
        self.uniform()
        self.invariance()
        self.information()
        self.asymptotic()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"$L(\theta \mid x) = \prod_i f(x_i;\theta)$: a function of $\theta$, data fixed.",
                r"Solve the score equation $\ell'(\theta) = 0$, then check it is a maximum.",
                r"$\hat\mu = \bar x$, $\hat\sigma^2$ divides by $n$, $\hat\lambda = 1/\bar x$, uniform: $x_{(n)}$.",
                r"$\widehat{\operatorname{SE}}(\hat\theta) = 1/\sqrt{-\ell''(\hat\theta)}$.",
            ],
            narration=(
                "Here is what to keep. The likelihood is the joint density read as a function of the parameter, "
                "with the data held fixed. "
                "The maximum likelihood estimate solves the score equation, and you check that it is a maximum. "
                "For a normal sample the variance estimate divides by n, for an exponential the rate is one over "
                "x̄, and for a uniform the answer sits at the largest observation, where no derivative vanishes. "
                "The curvature at the peak is the information, and one over its square root is the standard "
                "error. "
                "The next chapter notices that the likelihood kept depending on the data through a few numbers, "
                "and asks what that means."
            ),
            stepping_up=(
                r"The postgraduate lecture proves the score identity, consistency, and asymptotic normality, and "
                r"shows exactly what breaks when the conditions fail."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def two_readings(self):
        self.slide("two-readings", "One formula, two readings", book_section="s-the-likelihood-function")
        f = kit.formula(r"L(\theta \mid x_1,\dots,x_n) = \prod_{i=1}^{n} f(x_i;\theta)", size=th.SIZE_MATH_SMALL)
        ax1 = kit.axes([2, 8, 1], [0, 0.45, 0.1], width=5.6, height=2.9, show_y_axis=False,
                       x_numbers=[2, 3, 4, 5, 6, 7, 8], x_label="x")
        ax2 = kit.axes([3.5, 6.5, 0.5], [0, 0.0042, 0.001], width=5.4, height=2.9, show_y_axis=False,
                       x_numbers=[4, 5, 6], x_label=r"\mu")
        cap1 = kit.prose(r"$\mu$ fixed: the density $f(x;\mu)$ over possible data", size=th.SIZE_LABEL,
                         color=th.INK_3, width=None)
        cap2 = kit.prose(r"Data fixed: $L(\mu)$ as $\mu$ moves", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        p1 = VGroup(cap1, ax1).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        p2 = VGroup(cap2, ax2).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        panels = VGroup(p1, p2).arrange(RIGHT, buff=0.9, aligned_edge=DOWN)
        col = VGroup(f, panels).arrange(DOWN, buff=0.5)
        self.place(col)

        mu = ValueTracker(3.6)
        reach = ValueTracker(3.6)
        dens = always_redraw(lambda: kit.density(ax1, lambda x: stats.norm.pdf(x, mu.get_value(), 1.0),
                                                 color=self.colors[1], fill_opacity=0.12))
        data = kit.dots_on_axis(ax1, READINGS, color=th.INK, radius=0.07)
        sticks = always_redraw(lambda: VGroup(*[
            Line(ax1.c2p(x, 0), ax1.c2p(x, stats.norm.pdf(x, mu.get_value(), 1.0)), color=self.color, stroke_width=4)
            for x in READINGS
        ]))
        trace = always_redraw(lambda: ax2.plot(normal_lik, x_range=[3.5, max(3.52, reach.get_value()), 0.01],
                                               color=self.color, stroke_width=th.STROKE_CURVE))
        dot = always_redraw(lambda: Dot(ax2.c2p(mu.get_value(), normal_lik(mu.get_value())), radius=0.08,
                                        color=self.color))
        peak = kit.vline(ax2, 5.04, normal_lik(5.04), color=self.color)
        tag = kit.math_label(r"\hat\mu = \bar x = 5.04", size=th.SIZE_LABEL, color=self.color)
        tag.next_to(ax2.c2p(5.04, normal_lik(5.04)), UR, buff=0.08)
        with self.narrate(
            "Take the joint density of an independent sample and read it two ways. "
            "With the parameter fixed, it is a density over possible datasets: here a normal curve with mean μ "
            "and standard deviation 1. "
            "Now hold the data fixed instead: five readings you have already taken. "
            "Each reading contributes one factor, the height of the density above it. "
            "Multiply the five heights and you get one number for this value of μ. "
            "Slide μ along, and that product traces out a function of μ. "
            "That function is the likelihood. "
            "It is a function of the parameter with the data held fixed, and it is not a probability of anything. "
            "For these readings it peaks at their mean, 5.04."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("With the parameter fixed")
            self.play(Create(ax1), FadeIn(cap1), FadeIn(dens), run_time=1.0)
            t.wait_until("Now hold the data")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in data], lag_ratio=0.2), run_time=1.0)
            t.wait_until("Each reading")
            self.play(Create(sticks), run_time=1.0)
            t.wait_until("Multiply the five")
            self.play(Create(ax2), FadeIn(cap2), run_time=0.8)
            self.add(trace, dot)
            t.wait_until("Slide μ along")
            self.play(mu.animate.set_value(6.4), reach.animate.set_value(6.4), run_time=max(2.0, t.until("That function") - 0.2),
                      rate_func=linear)
            t.wait_until("For these readings")
            self.play(mu.animate.set_value(5.04), run_time=1.4)
            self.play(Create(peak), FadeIn(tag), run_time=0.7)

    def score(self):
        self.slide("score", "The score, and where it vanishes", book_section="s-the-score-and-the-maximum")
        top = ll_axes([1.5, 8, 0.5], 0.4, 8.4, 1, width=5.8, height=2.0, show_y_axis=False)
        bot = ll_axes([1.5, 8, 0.5], -3.5, 9, 1, width=5.8, height=2.0, show_y_axis=False,
                      x_numbers=[2, 3, 4, 5, 6, 7, 8], x_label=r"\lambda")
        cap1 = kit.prose(r"$\ell(\lambda)$", size=th.SIZE_LABEL, color=self.colors[1], width=None)
        cap2 = kit.prose(r"score $\ell'(\lambda)$", size=th.SIZE_LABEL, color=self.color, width=None)
        plots = VGroup(top, bot).arrange(DOWN, buff=0.45)
        rows = VGroup(
            kit.prose(r"Clinic counts $3, 5, 4, 6, 2$, Poisson:", size=th.SIZE_SMALL, color=th.INK_2, width=None),
            kit.formula(r"\ell(\lambda) = 20\ln\lambda - 5\lambda + \text{const}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\ell'(\lambda) = \frac{20}{\lambda} - 5 = 0 \ \Longrightarrow\ \hat\lambda = 4",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(r"\ell''(\lambda) = -\frac{20}{\lambda^2} < 0", size=th.SIZE_MATH_SMALL),
            kit.prose("Solving the score equation is necessary. Checking the second derivative confirms a maximum.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=5.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plots, rows).arrange(RIGHT, buff=0.6)
        self.place(row)
        cap1.next_to(top, UP, buff=0.05).align_to(top, LEFT)
        cap2.next_to(bot, UP, buff=0.05).align_to(bot, LEFT)

        def ell(lam):
            return 20 * np.log(lam) - 5 * lam - (20 * np.log(4) - 20) + 8.0  # shifted so the peak sits at 8

        def sc(lam):
            return 20 / lam - 5

        c1 = ll_plot(top, ell, [1.5, 8], self.colors[1])
        c2 = ll_plot(bot, sc, [1.5, 8], self.color)
        zero = DashedLine(at(bot, 1.5, 0), at(bot, 8, 0), color=th.INK_4, stroke_width=th.STROKE_AXIS)
        zlab = kit.math_label("0", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(at(bot, 1.5, 0), LEFT, buff=0.1)
        lam = ValueTracker(2.0)
        d1 = always_redraw(lambda: Dot(at(top, lam.get_value(), ell(lam.get_value())), radius=0.07,
                                       color=self.colors[1]))
        d2 = always_redraw(lambda: Dot(at(bot, lam.get_value(), sc(lam.get_value())), radius=0.07, color=self.color))
        link = always_redraw(lambda: DashedLine(at(top, lam.get_value(), ell(lam.get_value())),
                                                at(bot, lam.get_value(), sc(lam.get_value())),
                                                color=th.INK_4, stroke_width=th.STROKE_HAIRLINE))
        with self.narrate(
            "The log-likelihood is a sum, one log density per observation. "
            "Its derivative with respect to the parameter has a name: the score. "
            "Take the clinic counts from the school lecture, modelled as Poisson. "
            "The log-likelihood is 20 log λ minus 5 λ, plus a constant, and the score is 20 over λ minus 5. "
            "Where the log-likelihood climbs, the score is positive. "
            "At the peak the score crosses zero, at λ hat equal to 4, the average count. "
            "Solving the score equation is necessary but not sufficient. "
            "You still check that the second derivative is negative, so the point is a maximum and not a minimum."
        ) as t:
            t.wait_until("Its derivative")
            self.play(Create(top), FadeIn(cap1), Create(bot), FadeIn(cap2), run_time=1.0)
            t.wait_until("Take the clinic")
            self.play(FadeIn(rows[0]), run_time=0.6)
            t.wait_until("The log-likelihood is 20")
            self.play(FadeIn(rows[1]), Create(c1), run_time=1.0)
            self.play(Create(c2), Create(zero), FadeIn(zlab), run_time=1.0)
            t.wait_until("Where the log-likelihood climbs")
            self.add(link, d1, d2)
            self.play(FadeIn(d1), FadeIn(d2), run_time=0.4)
            t.wait_until("At the peak")
            self.play(lam.animate.set_value(4.0), run_time=1.8)
            self.play(FadeIn(rows[2]), run_time=0.8)
            t.wait_until("You still check")
            self.play(FadeIn(rows[3]), FadeIn(rows[4]), run_time=0.9)

    def normal_model(self):
        self.slide("normal", "Normal, both parameters unknown",
                   book_section="s-three-models-where-the-score-equation-earns-its-keep")
        d = kit.Derivation(
            [
                r"\ell &= -\tfrac{n}{2}\ln(2\pi) - \tfrac{n}{2}\ln\sigma^2 - \tfrac{1}{2\sigma^2}\textstyle\sum_i (x_i-\mu)^2",
                r"\frac{\partial\ell}{\partial\mu} &= \tfrac{1}{\sigma^2}\textstyle\sum_i (x_i - \mu) = 0 "
                r"\ \Rightarrow\ \hat\mu = \bar x",
                r"\frac{\partial\ell}{\partial\sigma^2} &= -\tfrac{n}{2\sigma^2} + \tfrac{1}{2\sigma^4}"
                r"\textstyle\sum_i (x_i-\bar x)^2 = 0",
                r"\hat\sigma^2 &= \tfrac{1}{n}\textstyle\sum_i (x_i - \bar x)^2",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.42,
        )
        ax = kit.axes([4.3, 5.8, 0.25], [0, 1.7, 0.25], width=4.4, height=4.0, x_numbers=[4.5, 5.0, 5.5],
                      y_numbers=[0.5, 1.0, 1.5], decimals=1, x_label=r"\mu", y_label=r"\sigma^2")
        cap = kit.prose(r"$\ell(\mu, \sigma^2)$ for the five readings", size=th.SIZE_LABEL, color=th.INK_3,
                        width=None)
        tag = kit.math_label(r"\text{peak at } (\hat\mu, \hat\sigma^2) = (5.04,\ 0.418)", size=th.SIZE_LABEL,
                             color=self.color)
        right = VGroup(cap, ax, tag).arrange(DOWN, buff=0.3)
        row = VGroup(d, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        xb, s2 = READINGS.mean(), READINGS.var()
        lmax = normal_ll(xb, s2)
        n = len(READINGS)
        rings = VGroup()
        for gap, op in [(1.5, 0.45), (0.75, 0.7), (0.25, 1.0)]:
            lev = lmax - gap

            def rhs(v, lev=lev):
                return (2 * v / n) * (-lev - n / 2 * np.log(2 * np.pi) - n / 2 * np.log(v)) - s2

            a = optimize.brentq(rhs, 0.02, s2)
            b = optimize.brentq(rhs, s2, 10)
            vs = a + (b - a) * (1 - np.cos(np.linspace(0, np.pi, 160))) / 2
            half = np.sqrt(np.clip([rhs(v) for v in vs], 0, None))
            pts = [ax.c2p(xb + h, v) for h, v in zip(half, vs)] + [ax.c2p(xb - h, v) for h, v in
                                                                    zip(half[::-1], vs[::-1])]
            ring = VMobject(color=self.color, stroke_width=3, stroke_opacity=op)
            ring.set_points_smoothly(pts + [pts[0]])
            rings.add(ring)
        top = Dot(ax.c2p(xb, s2), radius=0.08, color=self.color)
        with self.narrate(
            "With two unknowns, the log-likelihood is a surface over μ and σ², and its peak is a point. "
            "Here are its contour lines for the five readings. "
            "Differentiate with respect to μ and set the result to zero: the estimate of μ is x̄. "
            "Substitute x̄ back, and differentiate with respect to σ². "
            "Setting that to zero gives σ hat squared, the average squared deviation from x̄. "
            "For these readings the peak sits at 5.04 and 0.418."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Here are its contour")
            self.play(Create(ax), FadeIn(cap), LaggedStart(*[Create(r) for r in rings], lag_ratio=0.3), run_time=1.8)
            t.wait_until("Differentiate with respect to μ")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Substitute")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Setting that")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("For these readings")
            self.play(FadeIn(top, scale=0.5), FadeIn(tag), run_time=0.8)

    def bias(self):
        self.slide("divides-by-n", "Dividing by n, not n − 1",
                   book_section="s-three-models-where-the-score-equation-earns-its-keep")
        n, sigma2 = 5, 4.0
        r = kit.rng(1402)
        x = r.normal(10, 2, size=(20000, n))
        v = x.var(axis=1)
        edges = np.arange(0, 16.01, 0.5)
        counts, _ = np.histogram(v, bins=edges)
        ax = kit.axes([0, 16, 2], [0, 0.26, 0.05], width=7.4, height=3.6, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8, 10, 12, 14, 16], x_label=r"\hat\sigma^2")
        hist = kit.bars(ax, edges, counts / (len(v) * 0.5), color=self.colors[1], fill_opacity=0.3)
        truth = kit.vline(ax, sigma2, 0.25, color=th.INK)
        mean = kit.vline(ax, v.mean(), 0.25, color=self.color)
        lt = kit.math_label(r"\sigma^2 = 4", size=th.SIZE_LABEL, color=th.INK).next_to(ax.c2p(sigma2, 0.25), UR,
                                                                                         buff=0.05)
        lm = kit.math_label(r"\text{average } 3.2", size=th.SIZE_LABEL, color=self.color).next_to(
            ax.c2p(v.mean(), 0.25), UL, buff=0.05)
        plot = VGroup(ax, hist, truth, mean, lt, lm)
        side = VGroup(
            kit.formula(r"\mathbb{E}[\hat\sigma^2] = \frac{n-1}{n}\,\sigma^2", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$20{,}000$ normal samples of $n = 5$ with $\sigma^2 = 4$: $\frac{4}{5}\times 4 = 3.2$.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.6),
            kit.prose(r"Maximum likelihood maximises the probability of the data you saw. It never promised "
                      r"unbiasedness. $S^2$ divides by $n-1$ to buy it.", size=th.SIZE_SMALL, color=th.INK_3,
                      width=4.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Look at the variance estimate again. It divides by n, not by n minus 1. "
            "Unlike the sample variance S², it is biased downward, by a factor of n minus 1 over n. "
            "Simulate twenty thousand normal samples of size 5, with σ² equal to 4, and compute σ hat squared "
            "for each. "
            "Their average lands near 3.2, four fifths of the truth. "
            "This is not a mistake. "
            "Maximum likelihood was built to maximise the probability of the data you saw, not to be unbiased."
        ) as t:
            self.play(Write(side[0]), run_time=1.2)
            t.wait_until("Simulate")
            self.play(Create(ax), FadeIn(side[1]), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.6)
            self.play(Create(truth), FadeIn(lt), run_time=0.6)
            t.wait_until("Their average")
            self.play(Create(mean), FadeIn(lm), run_time=0.8)
            t.wait_until("Maximum likelihood was built")
            self.play(FadeIn(side[2]), run_time=0.8)

    def exponential(self):
        self.slide("exponential", "Exponential: the rate is one over the mean",
                   book_section="s-three-models-where-the-score-equation-earns-its-keep")
        d = kit.Derivation(
            [
                r"f(x;\lambda) &= \lambda e^{-\lambda x}, \quad x > 0",
                r"\ell(\lambda) &= n\ln\lambda - \lambda\textstyle\sum_i x_i",
                r"\ell'(\lambda) &= \frac{n}{\lambda} - \textstyle\sum_i x_i = 0",
                r"\hat\lambda &= \frac{n}{\sum_i x_i} = \frac{1}{\bar x}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.42,
        )
        ax = ll_axes([0.1, 1.6, 0.1], -11.2, -7.0, 1, width=5.4, height=3.4, show_y_axis=False,
                     x_numbers=[0.2, 0.6, 1.0, 1.4], decimals=1, x_label=r"\lambda")
        cap = kit.prose(r"Five waiting times summing to $8.3$ minutes", size=th.SIZE_LABEL, color=th.INK_3,
                        width=None)
        right = VGroup(cap, ax).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(d, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        lam = 5 / WAITS.sum()

        def ell(v):
            return 5 * np.log(v) - WAITS.sum() * v

        curve = ll_plot(ax, ell, [0.12, 1.6], self.colors[1])
        peak = DashedLine(at(ax, lam, ax.y0), at(ax, lam, ell(lam)), color=self.color, stroke_width=th.STROKE_AXIS)
        tag = kit.math_label(r"\hat\lambda = 0.602", size=th.SIZE_LABEL, color=self.color)
        tag.next_to(at(ax, lam, ell(lam)), UR, buff=0.1)
        with self.narrate(
            "Next, the exponential distribution, with density λ times e to the minus λ x. "
            "The log-likelihood is n log λ, minus λ times the sum of the observations. "
            "The score is n over λ minus that sum. "
            "Setting it to zero gives λ hat equal to n over the sum, which is one over x̄. "
            "For five waiting times that add up to 8.3 minutes, the peak sits at about 0.602 arrivals per minute."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The log-likelihood is n")
            self.play(d.show(1), Create(ax), FadeIn(cap), Create(curve), run_time=1.4)
            t.wait_until("The score is")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Setting it to zero")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("For five waiting")
            self.play(Create(peak), FadeIn(tag), run_time=0.8)

    def uniform(self):
        self.slide("uniform", "Uniform on [0, θ]: where calculus fails",
                   book_section="s-three-models-where-the-score-equation-earns-its-keep")
        top = kit.axes([0, 7, 1], [0, 1, 1], width=6.8, height=0.9, show_y_axis=False,
                       x_numbers=[0, 1, 2, 3, 4, 5, 6, 7])
        bot = kit.axes([0, 7, 1], [0, 0.0016, 0.0005], width=6.8, height=2.6, show_y_axis=False,
                       x_numbers=[0, 1, 2, 3, 4, 5, 6, 7], x_label=r"\theta")
        cap1 = kit.prose(r"Five observations and the interval $[0, \theta]$", size=th.SIZE_LABEL, color=th.INK_3,
                         width=None)
        cap2 = kit.prose(r"$L(\theta)$", size=th.SIZE_LABEL, color=self.color, width=None)
        plots = VGroup(VGroup(cap1, top).arrange(DOWN, buff=0.2, aligned_edge=LEFT),
                       VGroup(cap2, bot).arrange(DOWN, buff=0.2, aligned_edge=LEFT)).arrange(DOWN, buff=0.45,
                                                                                            aligned_edge=LEFT)
        side = VGroup(
            kit.formula(r"L(\theta) = \begin{cases} \theta^{-n} & \theta \ge x_{(n)} \\ 0 & \theta < x_{(n)}"
                        r"\end{cases}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$\theta^{-n}$ only decreases, so no derivative vanishes. The peak is the smallest "
                      r"$\theta$ the data allow:", size=th.SIZE_SMALL, color=th.INK_2, width=4.6),
            kit.formula(r"\hat\theta = x_{(n)} = 3.8", size=th.SIZE_MATH_SMALL, color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plots, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        theta = ValueTracker(2.5)
        xmax = UNIFORM.max()

        def lik(v):
            return v ** -5 if v >= xmax else 0.0

        def interval():
            w = max(top.c2p(theta.get_value(), 0)[0] - top.c2p(0, 0)[0], 0.01)
            box = Rectangle(width=w, height=0.42, fill_color=self.color, fill_opacity=0.15, stroke_width=0)
            return box.move_to(top.c2p(0, 0.3) + RIGHT * w / 2)

        band = always_redraw(interval)
        pts = always_redraw(lambda: VGroup(*[
            Dot(top.c2p(x, 0.3), radius=0.08, color=th.INK if x <= theta.get_value() else th.BAD) for x in UNIFORM
        ]))
        zero = Line(bot.c2p(0, 0), bot.c2p(xmax, 0), color=self.color, stroke_width=6)
        curve = bot.plot(lambda v: v ** -5, x_range=[xmax, 7, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        jump = DashedLine(bot.c2p(xmax, 0), bot.c2p(xmax, xmax ** -5), color=th.INK_4, stroke_width=th.STROKE_AXIS)
        cur = always_redraw(lambda: Dot(bot.c2p(theta.get_value(), lik(theta.get_value())), radius=0.08,
                                        color=self.color))
        with self.narrate(
            "The third model breaks the recipe. "
            "A uniform distribution on zero to θ has density one over θ, but only inside that interval. "
            "If θ is smaller than any observation, that observation was impossible, and the likelihood is zero. "
            "Once θ passes the largest observation, the likelihood is θ to the minus n. "
            "That function only decreases, so it never has a point where its derivative vanishes. "
            "The maximum sits at the smallest value the data allow: the largest observation, 3.8. "
            "You find it by looking at where the likelihood is defined, not by differentiating."
        ) as t:
            self.play(Create(top), FadeIn(cap1), run_time=0.8)
            self.add(band, pts)
            self.play(FadeIn(band), FadeIn(pts), run_time=0.6)
            t.wait_until("If θ is smaller")
            self.play(Create(bot), FadeIn(cap2), Create(zero), run_time=1.0)
            self.add(cur)
            t.wait_until("Once θ passes")
            self.play(theta.animate.set_value(6.5), run_time=2.4, rate_func=linear)
            self.play(Create(curve), Create(jump), FadeIn(side[0]), run_time=1.2)
            t.wait_until("That function only")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("The maximum sits")
            self.play(theta.animate.set_value(xmax), run_time=1.6)
            self.play(FadeIn(side[2]), run_time=0.8)

    def invariance(self):
        self.slide("invariance", "Relabel the axis, keep the peak",
                   book_section="s-invariance-of-the-maximum-likelihood-estimate")
        n, s2 = len(READINGS), READINGS.var()

        def prof(v):  # profile log-likelihood in sigma^2, relative to its maximum
            return -n / 2 * np.log(v) - n * s2 / (2 * v) - (-n / 2 * np.log(s2) - n / 2)

        top = ll_axes([0.1, 1.6, 0.1], -4.6, 0.5, 1, width=6.4, height=1.9, show_y_axis=False,
                      x_numbers=[0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6], decimals=1, x_label=r"\sigma^2")
        bot = ll_axes([0.3, 1.3, 0.1], -4.6, 0.5, 1, width=6.4, height=1.9, show_y_axis=False,
                      x_numbers=[0.4, 0.6, 0.8, 1.0, 1.2], decimals=1, x_label=r"\sigma")
        plots = VGroup(top, bot).arrange(DOWN, buff=0.75)
        side = VGroup(
            kit.formula(r"\eta = g(\theta) \ \Longrightarrow\ \hat\eta = g(\hat\theta)", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$g$ one-to-one. The curve keeps its shape; only the labels on its axis change.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.6),
            kit.formula(r"\hat\sigma = \sqrt{\hat\sigma^2} = \sqrt{0.418} = 0.647", size=th.SIZE_MATH_SMALL,
                        color=self.color),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plots, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        c1 = ll_plot(top, prof, [0.1, 1.6], self.colors[1])
        c2 = ll_plot(bot, lambda s: prof(s * s), [0.3, 1.3], self.color)
        p1 = Dot(at(top, s2, 0), radius=0.07, color=self.colors[1])
        p2 = Dot(at(bot, np.sqrt(s2), 0), radius=0.07, color=self.color)
        t1 = kit.math_label(r"0.418", size=th.SIZE_LABEL, color=self.colors[1]).next_to(p1, UR, buff=0.08)
        t2 = kit.math_label(r"0.647", size=th.SIZE_LABEL, color=self.color).next_to(p2, UR, buff=0.08)
        arrow = Arrow(p1.get_center(), p2.get_center(), buff=0.14, color=th.INK_4, stroke_width=3,
                      max_tip_length_to_length_ratio=0.12)
        with self.narrate(
            "The normal model gave an estimate of the variance. What about the standard deviation? "
            "Here is the log-likelihood as a function of σ², with μ set to x̄. "
            "Relabel the horizontal axis by σ, the square root of σ². "
            "The curve keeps its height at every point; only the labels underneath it change. "
            "So the peak moves to the square root of the old peak, and nowhere else. "
            "That is the invariance property: for any one-to-one function g, the estimate of g of θ is g of "
            "theta hat. "
            "Here σ hat is the square root of 0.418, about 0.647, with no separate derivation."
        ) as t:
            t.wait_until("Here is the log-likelihood")
            self.play(Create(top), Create(c1), FadeIn(p1), FadeIn(t1), run_time=1.4)
            t.wait_until("Relabel")
            self.play(Create(bot), TransformFromCopy(c1, c2), run_time=1.8)
            t.wait_until("So the peak moves")
            self.play(GrowArrow(arrow), FadeIn(p2), FadeIn(t2), run_time=1.0)
            t.wait_until("That is the invariance")
            self.play(FadeIn(side[0]), FadeIn(side[1]), run_time=1.0)
            t.wait_until("Here σ hat")
            self.play(Write(side[2]), run_time=1.2)

    def information(self):
        self.slide("information", "Fisher information: the sharpness of the peak",
                   book_section="s-fisher-information-and-the-spread-of-the-estimate")
        ax = ll_axes([0.4, 0.95, 0.05], -4.0, 0.4, 1, width=6.6, height=3.8, show_y_axis=False,
                     x_numbers=[0.4, 0.5, 0.6, 0.7, 0.8, 0.9], decimals=1, x_label="p")

        def rel(p, n):
            x = 0.7 * n
            return x * np.log(p) + (n - x) * np.log(1 - p) - (x * np.log(0.7) + (n - x) * np.log(0.3))

        key = kit.legend([(r"7 \text{ heads in } 10", self.colors[1]), (r"70 \text{ heads in } 100", self.color)])
        cap = kit.prose(r"$\ell(p) - \ell(\hat p)$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        side = VGroup(
            kit.formula(r"I(\theta) = -\mathbb{E}\!\left[\frac{\partial^2}{\partial\theta^2}\ln f(X;\theta)\right]",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"A sample of $n$ carries $nI(\theta)$: the log-likelihood is a sum of $n$ terms.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.8),
            kit.prose(r"One toss: $I(p) = \dfrac{1}{p(1-p)} = 4.76$ at $p = 0.7$.", size=th.SIZE_SMALL,
                      color=th.INK_2, width=4.8),
            kit.prose(r"Total: $47.6$ for $10$ tosses, $476$ for $100$.", size=th.SIZE_SMALL, color=self.color,
                      width=4.8),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        head = VGroup(cap, key).arrange(RIGHT, buff=0.8, aligned_edge=UP)
        plot = VGroup(head, ax).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        c10 = ll_plot(ax, lambda p: rel(p, 10), [0.4, 0.95], self.colors[1])
        c100 = ll_plot(ax, lambda p: rel(p, 100), [0.4, 0.95], self.color)
        with self.narrate(
            "The peak gives the estimate. Its sharpness says how firmly the data pin the parameter down. "
            "Compare seven heads in ten tosses with seventy in a hundred. "
            "Both peak at 0.7, but the larger sample falls away ten times faster. "
            "The Fisher information measures that curvature: minus the expected second derivative of one "
            "observation's log density. "
            "A sample of n carries n times as much, because its log-likelihood is a sum of n identical terms. "
            "For one toss at p equal to 0.7 the information is about 4.76, so ten tosses carry 47.6, and a "
            "hundred carry 476."
        ) as t:
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            t.wait_until("Compare seven")
            self.play(Create(c10), run_time=1.0)
            self.play(Create(c100), FadeIn(key), run_time=1.0)
            t.wait_until("The Fisher information")
            self.play(Write(side[0]), run_time=1.4)
            t.wait_until("A sample of n")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("For one toss")
            self.play(FadeIn(side[2]), run_time=0.7)
            self.play(FadeIn(side[3]), run_time=0.7)

    def asymptotic(self):
        self.slide("approximately-normal", "Approximately normal, with variance 1/nI(θ)",
                   book_section="s-fisher-information-and-the-spread-of-the-estimate")
        n, reps = 40, 4000
        r = kit.rng(1403)
        est = 1 / r.exponential(1.0, size=(reps, n)).mean(axis=1)
        edges = np.arange(0.5, 1.75, 0.05)
        counts, _ = np.histogram(est, bins=edges)
        ax = kit.axes([0.5, 1.7, 0.1], [0, 3.0, 0.5], width=7.0, height=3.6, show_y_axis=False,
                      x_numbers=[0.6, 0.8, 1.0, 1.2, 1.4, 1.6], decimals=1, x_label=r"\hat\lambda")
        hist = kit.bars(ax, edges, counts / (reps * 0.05), color=self.colors[1], fill_opacity=0.3)
        curve = kit.density(ax, lambda v: stats.norm.pdf(v, 1.0, 1 / np.sqrt(n)), color=self.color, fill_opacity=0)
        key = kit.legend([(r"4000 \text{ simulated } \hat\lambda", self.colors[1]),
                          (r"N\!\left(1, \tfrac{1}{40}\right)", self.color)])
        key.move_to(ax.c2p(1.47, 2.4))
        plot = VGroup(ax, hist, curve, key)
        side = VGroup(
            kit.formula(r"\sqrt n\,(\hat\theta - \theta) \xrightarrow{d} N\!\left(0, \frac{1}{I(\theta)}\right)",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"Exponential: $I(\lambda) = 1/\lambda^2$. With $\lambda = 1$ and $n = 40$, the predicted "
                      r"spread is $1/\sqrt{40} = 0.158$.", size=th.SIZE_SMALL, color=th.INK_2, width=4.6),
            kit.prose(r"Simulated: $0.163$.", size=th.SIZE_SMALL, color=self.color, width=4.6),
            kit.prose("This holds under conditions the postgraduate tier states.", size=th.SIZE_LABEL,
                      color=th.INK_3, width=4.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "For large samples, the information also sets the spread of the estimate. "
            "Under conditions the postgraduate tier states, root n times the error is approximately normal, with "
            "variance one over the information. "
            "Check it on the exponential model, where the information per observation is one over λ². "
            "Draw four thousand samples of 40 from an exponential with rate 1, and estimate the rate each time. "
            "The theory predicts a standard deviation of one over root 40, about 0.158. "
            "The simulation gives 0.163, close, with a slight lean to the right that fades as n grows."
        ) as t:
            self.play(Write(side[0]), run_time=1.4)
            t.wait_until("Check it")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("Draw four thousand")
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.8)
            t.wait_until("The theory predicts")
            self.play(Create(curve.curve), FadeIn(key), run_time=1.0)
            t.wait_until("The simulation gives")
            self.play(FadeIn(side[2]), FadeIn(side[3]), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{An interior true parameter.} At a boundary, as for the uniform, $\hat\theta$ converges at "
                r"rate $n$, not $\sqrt n$, with no normal limit.",
                r"\textbf{Support free of $\theta$.} The uniform's support $[0, \theta]$ moves with $\theta$, which is "
                r"why differentiating missed its maximum.",
                r"\textbf{Finite, positive information.} With $I(\theta) = 0$ the variance formula has no finite "
                r"scale.",
                r"\textbf{Identifiability.} Two parameter values giving one distribution leave the score equation "
                r"unable to choose.",
                r"\textbf{The family contains the truth.} Otherwise $\hat\theta$ converges to the best-fitting member, "
                r"not to a population quantity.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five assumptions carry these results. "
            "First, the true parameter sits in the interior. The uniform fails this: its estimate converges at "
            "rate n rather than root n, with no normal limit. "
            "Second, the support does not depend on the parameter, which is exactly why differentiating missed "
            "the uniform's maximum. "
            "Third, the information is finite and positive. "
            "Fourth, the model is identifiable: two parameter values must not give the same distribution. "
            "And fifth, the fitted family contains the truth. "
            "Fit a normal to markedly skewed data and you still get an estimate, but it converges to the "
            "parameter of the best-fitting normal."
        ) as t:
            for i, cue in enumerate(["First, the true", "Second, the support", "Third, the information",
                                     "Fourth, the model", "And fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "Five waiting times, an estimate, and its error",
                   book_section="s-a-worked-example")
        lam = 5 / WAITS.sum()
        info = 5 / lam**2
        se = 1 / np.sqrt(info)
        d = kit.Derivation(
            [
                r"\hat\lambda &= \frac{5}{8.3} \approx 0.602",
                r"-\ell''(\hat\lambda) &= \frac{n}{\hat\lambda^2} \approx 13.8",
                r"\widehat{\operatorname{SE}}(\hat\lambda) &= \frac{1}{\sqrt{13.8}} \approx 0.269",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        given = kit.prose(r"Waiting times (minutes): $2.1,\ 0.7,\ 3.4,\ 1.2,\ 0.9$", size=th.SIZE_SMALL,
                          color=th.INK_2, width=None)
        read = kit.prose(r"About $0.6$ arrivals per minute, give or take about $0.27$.", size=th.SIZE_SMALL,
                         color=self.color, width=5.4)
        left = VGroup(given, d, read).arrange(DOWN, buff=0.5, aligned_edge=LEFT)

        def ell(v):
            return 5 * np.log(v) - WAITS.sum() * v

        ax = ll_axes([0.1, 1.4, 0.1], -10.2, -7.1, 1, width=5.4, height=3.6, show_y_axis=False,
                     x_numbers=[0.2, 0.4, 0.6, 0.8, 1.0, 1.2], decimals=1, x_label=r"\lambda")
        key = kit.legend([(r"\ell(\lambda)", self.colors[1]), (r"\text{parabola with curvature } 13.8", self.color)])
        right = VGroup(key, ax).arrange(DOWN, buff=0.3, aligned_edge=RIGHT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        curve = ll_plot(ax, ell, [0.1, 1.4], self.colors[1])
        quad = ll_plot(ax, lambda v: ell(lam) - 0.5 * info * (v - lam) ** 2, [0.1, 1.4], self.color, stroke=3)
        quad.set_stroke(opacity=0.8)
        band = Rectangle(width=at(ax, lam + se, 0)[0] - at(ax, lam - se, 0)[0], height=ax.y_length,
                         fill_color=self.color, fill_opacity=0.1, stroke_width=0)
        band.move_to(at(ax, lam, ax.y0), aligned_edge=DOWN)
        with self.narrate(
            "An engineer records five waiting times for a queue believed to be exponential: "
            "2.1, 0.7, 3.4, 1.2, and 0.9 minutes. "
            "They add up to 8.3, so λ hat is 5 over 8.3, about 0.602 arrivals per minute. "
            "The second derivative of the log-likelihood is minus n over λ², so the observed information is n "
            "over λ hat squared, about 13.8. "
            "That is the curvature of the parabola that hugs the peak. "
            "The standard error is one over its square root, about 0.269. "
            "So the arrival rate runs at about 0.6 per minute, give or take about 0.27."
        ) as t:
            self.play(FadeIn(given), Create(ax), Create(curve), run_time=1.2)
            t.wait_until("They add up")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The second derivative")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("That is the curvature")
            self.play(Create(quad), FadeIn(key), run_time=1.2)
            t.wait_until("The standard error")
            self.play(d.show(2), FadeIn(band), run_time=1.0)
            t.wait_until("So the arrival")
            self.play(FadeIn(read), run_time=0.8)
