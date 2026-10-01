"""Chapter 12, undergraduate tier: two kinds of convergence, the weak law, the CLT, Slutsky, delta method.

Teaches from content/chapters/12-large-samples/undergrad.md.
Numbers (checked with scipy):

- Convergence in probability and the weak law use an Exponential(1)
  population (mu = 1, sigma^2 = 1) and epsilon = 0.25, so X-bar_n is exactly
  Gamma(n, scale 1/n). P(|X-bar_n - 1| > 0.25) = 0.814 (n = 1), 0.425
  (n = 10), 0.206 (n = 25), 0.075 (n = 50), 0.013 (n = 100). Chebyshev's
  bound sigma^2/(n eps^2) = 16/n: 1.6 at n = 10, 0.16 at n = 100.
- CLT picture: the exact density of sqrt(n)(X-bar_n - 1) for Exponential(1)
  against phi, animated from n = 2 to 30. Kolmogorov distance
  sup|F_n - Phi| = 0.159 (n = 1), 0.060
  (n = 5), 0.024 (n = 30).
- Root-n picture: Y = +-1 with probability 1/2 (mean 0, variance 1,
  M_Y(s) = cosh s). log M of n^(-a) sum Y_i at t = 1 is n log cosh(n^-a):
  at n = 200 it is 4.13 for a = 0.3, 0.500 for a = 1/2 (limit t^2/2 = 0.5),
  and 0.060 for a = 0.7.
- Cauchy: the mean of 100 standard Cauchy draws is standard Cauchy; 20000
  simulated means (kit.rng(1211)) have quartiles -0.98 and 1.01, against
  -1 and 1 for one observation.
- Worked example: theta-hat = 1/4 = 0.25; g'(4) = -1/16 = -0.0625;
  Var = 0.0625^2 * 4/100 = 0.00015625; SE = 0.0125.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

EPS = 0.25


def mean_density(n: int):
    """The exact density of the mean of n Exponential(1) draws."""
    return lambda x: stats.gamma.pdf(x, n, scale=1 / n) if x > 0 else 0.0


def p_outside(n: int) -> float:
    g = stats.gamma(n, scale=1 / n)
    return float(g.cdf(1 - EPS) + g.sf(1 + EPS))


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Large samples, proved. "
                "Why does nearly everything become normal when the sample is big enough?"
            )
        )
        self.already()
        self.in_probability()
        self.in_distribution()
        self.weak_law()
        self.clt()
        self.clt_proof()
        self.root_n()
        self.slutsky()
        self.delta_method()
        self.cauchy()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"$\xrightarrow{p}$ is about values; $\xrightarrow{d}$ is about shape.",
                r"Weak law: Chebyshev gives $P(|\bar X_n - \mu| \ge \varepsilon) \le \sigma^2/(n\varepsilon^2)$.",
                r"CLT: $\sqrt n(\bar X_n - \mu)/\sigma \xrightarrow{d} N(0,1)$, by MGFs.",
                r"Slutsky lets $S$ replace $\sigma$; the delta method carries $g$.",
            ],
            narration=(
                "Here is what to keep. Convergence in probability is about the values of a statistic, and "
                "convergence in distribution is only about its shape. "
                "Chebyshev's inequality proves the weak law in one line, given a finite variance. "
                "Moment generating functions prove the central limit theorem, and root n is the only scaling "
                "that gives a non-trivial limit. "
                "Slutsky's theorem lets you plug in S for σ, and the delta method carries the normal limit "
                "through a smooth function. "
                "The next chapter uses these tools to compare estimators."
            ),
            stepping_up=(
                "The postgraduate lecture proves the strong law, drops identical distributions with "
                "Lindeberg-Feller, and puts a rate on the normal approximation."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def already(self):
        self.slide("two-claims", "Two claims, and the tools to prove them", book_section="s-what-you-already-know")
        claims = kit.callout(
            "note",
            VGroup(
                kit.prose(r"Averages \textbf{settle} on $\mu$.", size=th.SIZE_SMALL, width=None),
                kit.prose(r"Averages take a \textbf{bell shape}.", size=th.SIZE_SMALL, width=None),
            ).arrange(DOWN, buff=0.25, aligned_edge=LEFT),
            self.tier,
            title="Two claims from school",
            width=5.4,
        )
        tools = kit.bullets(
            [
                r"Chebyshev: $P(|Y - \nu| \ge k) \le \tau^2/k^2$.",
                r"$\mathbb{E}[\bar X] = \mu$ and $\operatorname{Var}(\bar X) = \sigma^2/n$.",
                r"MGFs near $0$ determine a law, and their limits give limits of laws.",
                r"Independent variances add.",
            ],
            size=th.SIZE_SMALL,
            width=6.6,
            buff=0.3,
        )
        head = kit.label("Tools you already have", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        right = VGroup(head, tools).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(claims, right).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "The school lecture made two claims without proving either. "
            "Averages settle down on μ, and averages take a bell shape. "
            "This lecture makes both claims precise and proves them. "
            "The tools are ones you already have: Chebyshev's inequality, "
            "the mean and variance of x̄, "
            "the fact that moment generating functions determine distributions, "
            "and the rule that variances of independent terms add."
        ) as t:
            self.play(FadeIn(claims, shift=UP * 0.1), run_time=0.9)
            t.wait_until("The tools are")
            self.play(FadeIn(head), FadeIn(tools[0], shift=RIGHT * 0.15), run_time=0.7)
            for i, cue in enumerate(["the mean and variance", "the fact that moment", "and the rule"], start=1):
                t.wait_until(cue)
                self.play(FadeIn(tools[i], shift=RIGHT * 0.15), run_time=0.6)

    def in_probability(self):
        self.slide("in-probability", "Convergence in probability", book_section="s-two-ways-to-converge")
        defn = kit.formula(r"X_n \xrightarrow{p} c", r"\iff",
                           r"P(|X_n - c| > \varepsilon) \to 0 \ \text{ for every } \varepsilon > 0",
                           size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 3, 0.25], [0, 4.4, 1], width=8.0, height=3.4, show_y_axis=False)
        for v, txt in [(0, "0"), (0.75, "0.75"), (1, "1"), (1.25, "1.25"), (2, "2"), (3, "3")]:
            ax.add(kit.math_label(txt, size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, buff=0.16))
        cap = kit.prose(r"$\bar X_n$ for an Exponential$(1)$ population, $\mu = 1$, $\varepsilon = 0.25$",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        n = ValueTracker(1)
        side_head = kit.prose(r"$P(|\bar X_n - 1| > 0.25)$", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        cap.next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        plot = VGroup(ax, cap)
        spacer = Rectangle(width=2.4, height=1.4, stroke_width=0, fill_opacity=0)
        side = VGroup(side_head, spacer).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.8)
        col = VGroup(defn, row).arrange(DOWN, buff=0.5)
        self.place(col)
        band = Rectangle(width=ax.c2p(1 + EPS, 0)[0] - ax.c2p(1 - EPS, 0)[0], height=ax.y_length,
                         fill_color=th.MARK, fill_opacity=0.8, stroke_width=0)
        band.move_to([ax.c2p(1, 0)[0], ax.c2p(0, 0)[1] + ax.y_length / 2, 0]).set_z_index(-2)

        def k():
            return max(1, int(round(n.get_value())))

        def curve():
            d = kit.density(ax, mean_density(k()), x_range=[0.005, 3], color=self.color, fill_opacity=0.0)
            outside = VGroup(kit.tail(ax, d.curve, 0.005, 1 - EPS, color=th.BAD, opacity=0.4),
                             kit.tail(ax, d.curve, 1 + EPS, 3, color=th.BAD, opacity=0.4))
            return VGroup(outside, d)

        def readout():
            v = kit.math_label(rf"{p_outside(k()):.3f}", size=th.SIZE_MATH, color=th.BAD)
            nlab = kit.math_label(rf"n = {k()}", size=th.SIZE_BODY, color=th.INK)
            g = VGroup(nlab, v).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
            g.next_to(side_head, DOWN, buff=0.3, aligned_edge=LEFT)
            return g

        live = always_redraw(curve)
        live_read = always_redraw(readout)
        with self.narrate(
            "The first kind of convergence is about values. "
            "A sequence X n converges in probability to a constant c if, for every epsilon, the chance of "
            "landing more than epsilon from c goes to zero. "
            "Here X n is the mean of n draws from an exponential population with mean 1, and the band is "
            "1 plus or minus a quarter. "
            "With one observation, the chance of falling outside the band is 0.81. "
            "As n grows, the whole distribution piles into the band. "
            "By n equal to 100, the chance outside is about 0.013. "
            "This is the right notion for saying that x̄ settles down on μ."
        ) as t:
            self.play(Write(defn), run_time=1.4)
            t.wait_until("Here X n is")
            self.play(Create(ax), FadeIn(cap), FadeIn(band), run_time=1.0)
            self.add(live)
            t.wait_until("With one observation")
            self.play(FadeIn(side_head), run_time=0.5)
            self.add(live_read)
            t.wait_until("As n grows")
            self.play(n.animate.set_value(100), run_time=t.until("By n equal") - 0.2, rate_func=rate_functions.ease_in_quad)

    def in_distribution(self):
        self.slide("in-distribution", "Convergence in distribution", book_section="s-two-ways-to-converge")
        defn = kit.formula(r"X_n \xrightarrow{d} X", r"\iff",
                           r"F_n(x) \to F(x) \ \text{ wherever } F \text{ is continuous}",
                           size=th.SIZE_MATH_SMALL)
        r = kit.rng(1212)
        xs = np.clip(r.normal(0, 1, 9), -2.6, 2.6)
        top = NumberLine(x_range=[-3, 3, 1], length=7.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                         include_numbers=False)
        bot = top.copy()
        lines = VGroup(top, bot).arrange(DOWN, buff=1.6)
        lt = kit.math_label(r"X \sim N(0,1)", size=th.SIZE_LABEL, color=self.colors[1]).next_to(top, LEFT, 0.3)
        lb = kit.math_label(r"X_n = -X", size=th.SIZE_LABEL, color=self.color).next_to(bot, LEFT, 0.3)
        ticks = VGroup(*[kit.math_label(str(v), size=th.SIZE_LABEL - 2).next_to(bot.n2p(v), DOWN, 0.15)
                         for v in (-2, 0, 2)])
        dx = VGroup(*[Dot(top.n2p(v), radius=0.08, color=self.colors[1]) for v in xs])
        dn = VGroup(*[Dot(bot.n2p(-v), radius=0.08, color=self.color) for v in xs])
        links = VGroup(*[Line(a.get_center(), b.get_center(), color=th.INK_4, stroke_width=1.5)
                         for a, b in zip(dx, dn)])
        picture = VGroup(lines, lt, lb, ticks, dx, dn, links)
        notes = kit.bullets(
            [
                r"Same law for every $n$, so $X_n \xrightarrow{d} X$.",
                r"But $|X_n - X| = |2X|$ never shrinks.",
                r"$\xrightarrow{p}$ implies $\xrightarrow{d}$. The converse holds only for a constant limit.",
            ],
            size=th.SIZE_SMALL,
            width=4.6,
            buff=0.3,
        )
        row = VGroup(picture, notes).arrange(RIGHT, buff=0.6)
        col = VGroup(defn, row).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The second kind is about shape alone. "
            "X n converges in distribution to X if its distribution function converges to X's at every point "
            "where that function is continuous. "
            "It says nothing about whether X n and X are close on any outcome. "
            "Take X standard normal, and let every X n be minus X. "
            "Each X n has exactly the standard normal distribution, so X n converges to X in distribution. "
            "Yet the gap between them is twice X, which never shrinks. "
            "Convergence in probability is the stronger notion. "
            "It implies convergence in distribution, and the reverse holds only when the limit is a constant."
        ) as t:
            self.play(Write(defn), run_time=1.4)
            t.wait_until("Take X standard")
            self.play(Create(top), FadeIn(lt), LaggedStart(*[FadeIn(d, scale=0.5) for d in dx], lag_ratio=0.08),
                      run_time=1.2)
            self.play(Create(bot), FadeIn(lb), FadeIn(ticks), run_time=0.6)
            self.play(LaggedStart(*[TransformFromCopy(a, b) for a, b in zip(dx, dn)], lag_ratio=0.08),
                      run_time=1.4)
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Yet the gap")
            self.play(Create(links), FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.9)
            t.wait_until("Convergence in probability is")
            self.play(FadeIn(notes[2], shift=RIGHT * 0.15), run_time=0.6)

    def weak_law(self):
        self.slide("weak-law", "The weak law, in one line", book_section="s-the-weak-law-of-large-numbers")
        d = kit.Derivation(
            [
                r"P(|\bar X_n - \mu| \ge \varepsilon) &\le \frac{\operatorname{Var}(\bar X_n)}{\varepsilon^2}",
                r"&= \frac{\sigma^2}{n\varepsilon^2} \;\to\; 0",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        claim = kit.prose(r"i.i.d., mean $\mu$, finite variance $\sigma^2$ $\Rightarrow$ "
                          r"$\bar X_n \xrightarrow{p} \mu$", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        used = kit.prose(r"Used: independence, for $\operatorname{Var}(\bar X_n) = \sigma^2/n$, and "
                         r"$\sigma^2 < \infty$, for a finite bound.", size=th.SIZE_SMALL, color=th.INK_3, width=5.4)
        left = VGroup(claim, d, used).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = kit.axes([0, 200, 25], [0, 1, 0.25], width=5.6, height=3.4, x_numbers=[0, 50, 100, 150, 200],
                      y_numbers=[0, 1], x_label=r"n")
        ns = np.arange(1, 201)
        exact_pts = [ax.c2p(m, p_outside(int(m))) for m in ns]
        bound_pts = [ax.c2p(m, min(1.0, 1 / (m * EPS ** 2))) for m in ns]
        exact = VMobject(color=self.color, stroke_width=th.STROKE_CURVE).set_points_smoothly(exact_pts)
        bound = DashedVMobject(VMobject(stroke_width=3).set_points_as_corners(bound_pts), num_dashes=60)
        bound.set_color(self.colors[1])
        key = kit.legend([(r"\text{bound } 16/n", self.colors[1]), (r"\text{exact}", self.color)])
        key.move_to(ax.c2p(140, 0.78))
        cap = kit.prose(r"Exponential$(1)$, $\varepsilon = 0.25$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        cap.next_to(ax, UP, buff=0.25).align_to(ax, LEFT)
        plot = VGroup(ax, exact, bound, key, cap)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Now the proof. "
            "Take an i.i.d. sample with mean μ and finite variance σ². "
            "Apply Chebyshev's inequality to x̄ n, whose variance is σ² over n. "
            "The chance of missing μ by epsilon or more is at most σ² over n epsilon squared, and that goes to "
            "zero. "
            "That is the weak law of large numbers. "
            "The bound is crude: for this exponential example at n equal to 100 it allows 0.16, and the true "
            "chance is about 0.013. "
            "Crude is enough for a limit. "
            "The proof used independence, to add the variances, and a finite variance, to make the bound finite."
        ) as t:
            self.play(FadeIn(claim), run_time=0.7)
            t.wait_until("Apply Chebyshev")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The chance of missing")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The bound is crude")
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            self.play(Create(bound), Create(exact), FadeIn(key), run_time=1.6)
            t.wait_until("The proof used")
            self.play(FadeIn(used), run_time=0.7)

    def clt(self):
        self.slide("clt", "The central limit theorem", book_section="s-the-central-limit-theorem")
        f = kit.formula(r"\frac{\sqrt{n}\,(\bar X_n - \mu)}{\sigma} \xrightarrow{d} N(0,1)")
        cond = kit.prose(r"i.i.d., mean $\mu$, finite variance $\sigma^2 > 0$", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        ax = kit.axes([-3.5, 4.5, 1], [0, 0.6, 0.1], width=8.4, height=3.4, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3, 4])
        phi = kit.density(ax, stats.norm.pdf, color=th.INK_4, fill_opacity=0)
        n = ValueTracker(2)

        def k():
            return max(2, int(round(n.get_value())))

        def curve():
            m = k()
            g = stats.gamma(m, scale=1 / m)
            return kit.density(ax, lambda z: g.pdf(1 + z / np.sqrt(m)) / np.sqrt(m),
                               x_range=[max(-np.sqrt(m) + 0.002, -3.5), 4.5], color=self.color, fill_opacity=0.15)

        live = always_redraw(curve)
        tag = always_redraw(lambda: kit.math_label(rf"n = {k()}", size=th.SIZE_BODY, color=th.INK)
                            .move_to(ax.c2p(3.0, 0.42)))
        key = kit.legend([(r"\text{exact, Exponential}(1)", self.color), (r"\phi", th.INK_4)])
        plot = VGroup(ax, phi)
        key.move_to(ax.c2p(3.0, 0.55))
        plot.add(key)
        top = VGroup(f, cond).arrange(DOWN, buff=0.25)
        col = VGroup(top, plot).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "The central limit theorem makes the bell shape precise. "
            "For an i.i.d. sample with finite, positive variance, root n times x̄ minus μ, over σ, converges "
            "in distribution to a standard normal. "
            "Here is the exact distribution of that quantity for an exponential population. "
            "With two observations it is still strongly skewed. "
            "As n grows, the skew drains away and the curve closes in on φ. "
            "Notice the claim is about the shape of the standardised mean, not about any one sample."
        ) as t:
            self.play(Write(f), run_time=1.4)
            self.play(FadeIn(cond), run_time=0.5)
            t.wait_until("Here is the exact")
            self.play(Create(ax), Create(phi.curve), FadeIn(key), run_time=1.0)
            self.add(live, tag)
            t.wait_until("As n grows")
            self.play(n.animate.set_value(30), run_time=t.until_end("As n grows"), rate_func=rate_functions.ease_in_quad)

    def clt_proof(self):
        self.slide("clt-proof", "The proof, by moment generating functions", book_section="s-the-central-limit-theorem")
        setup = kit.prose(r"$Y_i = (X_i - \mu)/\sigma$: mean $0$, variance $1$. Assume $M_Y$ exists near $0$.",
                          size=th.SIZE_SMALL, width=None)
        d = kit.Derivation(
            [
                r"M_Y(s) &= 1 + \tfrac{s^2}{2} + o(s^2)",
                r"Z_n &= \frac{\sqrt n(\bar X_n - \mu)}{\sigma} = \frac{1}{\sqrt n}\sum_{i=1}^n Y_i",
                r"M_{Z_n}(t) &= \left[M_Y\!\left(\tfrac{t}{\sqrt n}\right)\right]^n "
                r"= \left[1 + \tfrac{t^2}{2n} + o\!\left(\tfrac1n\right)\right]^n",
                r"&\to e^{t^2/2}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.38,
        )
        notes = ["Taylor at $0$", "standardise", "independence: product", "MGF of $N(0,1)$"]
        tags = VGroup(*[kit.prose(s, size=th.SIZE_LABEL, color=self.color, width=None) for s in notes])
        col = VGroup(setup, d).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "left")
        for tag, line in zip(tags, d.lines):
            tag.move_to([th.SAFE_RIGHT - tag.width / 2, line.get_center()[1], 0])
        with self.narrate(
            "Here is the proof, assuming the moment generating function of the standardised variable Y "
            "exists near zero. "
            "Y has mean zero and variance one, so a Taylor expansion gives one plus s² over 2, plus a "
            "smaller term. "
            "Write the standardised mean Z n as the sum of the Y's, divided by root n. "
            "By independence, its MGF is the MGF of Y at t over root n, raised to the power n. "
            "That is one plus t² over 2n, plus a smaller term, all to the power n. "
            "As n grows, this tends to e to the t² over 2, the MGF of the standard normal. "
            "Convergence of MGFs gives convergence in distribution."
        ) as t:
            self.play(FadeIn(setup), run_time=0.7)
            t.wait_until("Y has mean zero")
            self.play(d.show(0), FadeIn(tags[0]), run_time=1.0)
            t.wait_until("Write the standardised")
            self.play(d.show(1), FadeIn(tags[1]), run_time=1.0)
            t.wait_until("By independence")
            self.play(d.show(2), FadeIn(tags[2]), run_time=1.2)
            t.wait_until("As n grows")
            self.play(d.show(3), FadeIn(tags[3]), run_time=1.0)
            t.wait_until("Convergence of MGFs")
            self.play(Circumscribe(d.lines[3], color=self.color, buff=0.12), run_time=1.2)

    def root_n(self):
        self.slide("root-n", "Why the scaling is root n", book_section="s-the-central-limit-theorem")
        f = kit.formula(r"\log M_{n^{-a}\sum Y_i}(t) = n \log M_Y\!\left(\tfrac{t}{n^{a}}\right) "
                        r"\approx \tfrac{t^2}{2}\, n^{1-2a}", size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 200, 25], [0, 4.5, 1], width=7.6, height=3.4, x_numbers=[0, 50, 100, 150, 200],
                      y_numbers=[0, 1, 2, 3, 4], x_label=r"n")
        ns = np.arange(1, 201)
        cols = {0.3: self.colors[1], 0.5: self.color, 0.7: self.colors[2]}
        paths = VGroup()
        tags = VGroup()
        for a, c in cols.items():
            pts = [ax.c2p(m, m * np.log(np.cosh(1 / m ** a))) for m in ns]
            paths.add(VMobject(color=c, stroke_width=th.STROKE_CURVE).set_points_smoothly(pts))
            end = pts[-1]
            name = {0.3: r"a = 0.3", 0.5: r"a = 0.5", 0.7: r"a = 0.7"}[a]
            tag = kit.math_label(name, size=th.SIZE_LABEL, color=c).next_to(end, RIGHT, buff=0.12)
            tag.shift(UP * {0.3: 0, 0.5: 0.14, 0.7: -0.06}[a])
            tags.add(tag)
        cap = kit.prose(r"$Y = \pm 1$ with probability $\tfrac12$ each, $M_Y(s) = \cosh s$; $t = 1$.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        side = kit.bullets(
            [
                r"$a < \tfrac12$: blows up.",
                r"$a = \tfrac12$: settles at $t^2/2$, the normal.",
                r"$a > \tfrac12$: collapses to $0$, a point mass.",
            ],
            size=th.SIZE_SMALL,
            width=4.0,
            buff=0.3,
        )
        plot = VGroup(ax, paths, tags)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.9)
        col = VGroup(f, row, cap).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Why root n, and not some other power of n? "
            "Scale the sum by n to the minus a instead. "
            "The log of its MGF is n times the log MGF of Y at t over n to the a, which behaves like t² over 2 "
            "times n to the power 1 minus 2a. "
            "Here it is computed for a fair plus or minus one variable. "
            "If a is below a half, the exponent grows without bound. "
            "If a is above a half, it collapses to zero, the MGF of a point mass. "
            "Only at a half does it settle on t² over 2. "
            "Root n is exactly the rate that keeps the middle term alive."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("Here it is computed")
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            t.wait_until("If a is below")
            self.play(Create(paths[0]), FadeIn(tags[0]), FadeIn(side[0]), run_time=1.4)
            t.wait_until("If a is above")
            self.play(Create(paths[2]), FadeIn(tags[2]), FadeIn(side[2]), run_time=1.4)
            t.wait_until("Only at a half")
            self.play(Create(paths[1]), FadeIn(tags[1]), FadeIn(side[1]), run_time=1.4)

    def slutsky(self):
        self.slide("slutsky", "Slutsky's theorem: replacing σ by S",
                   book_section="s-slutsky-s-theorem-and-replacing-sigma-by-s")
        thm = kit.callout(
            "theorem",
            kit.formula(r"X_n \xrightarrow{d} X,\ \ Y_n \xrightarrow{p} c \ \Rightarrow\ "
                        r"X_nY_n \xrightarrow{d} cX,\ \ X_n + Y_n \xrightarrow{d} X + c",
                        size=th.SIZE_MATH_SMALL),
            self.tier,
            title="Slutsky's theorem",
            width=11.6,
        )
        use = kit.formula(r"\frac{\sqrt n(\bar X_n - \mu)}{S_n}", r"=",
                          r"\frac{\sqrt n(\bar X_n - \mu)}{\sigma}", r"\cdot", r"\frac{\sigma}{S_n}",
                          size=th.SIZE_MATH_SMALL)
        b1 = Brace(use[2], DOWN, color=self.color)
        b2 = Brace(use[4], DOWN, color=self.colors[1])
        t1 = kit.math_label(r"\xrightarrow{d} N(0,1)", size=th.SIZE_LABEL + 2, color=self.color).next_to(b1, DOWN, 0.12)
        t2 = kit.math_label(r"\xrightarrow{p} 1", size=th.SIZE_LABEL + 2, color=self.colors[1]).next_to(b2, DOWN, 0.12)
        eq = VGroup(use, b1, b2, t1, t2)
        res = kit.prose(r"So $\sqrt n(\bar X_n - \mu)/S_n \xrightarrow{d} N(0,1)$: plugging in $S$ changes nothing "
                        r"in the limit.", size=th.SIZE_SMALL, color=th.INK_2, width=11.0)
        col = VGroup(thm, eq, res).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The theorem needs σ, which you rarely know. "
            "Slutsky's theorem fixes that. "
            "If X n converges in distribution and Y n converges in probability to a constant c, then the "
            "product converges to c times X, and the sum to X plus c. "
            "Split the studentised mean into two factors. "
            "The first is the standardised mean, which converges to a standard normal. "
            "The second is σ over S n, which converges in probability to one, because S n converges to σ. "
            "So the statistic with S in it has the same normal limit. "
            "This licenses every large-sample interval and test that plugs in S for σ."
        ) as t:
            t.wait_until("Slutsky's theorem fixes")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Split the studentised")
            self.play(Write(use), run_time=1.4)
            t.wait_until("The first is")
            self.play(GrowFromCenter(b1), FadeIn(t1), run_time=0.8)
            t.wait_until("The second is")
            self.play(GrowFromCenter(b2), FadeIn(t2), run_time=0.8)
            t.wait_until("So the statistic")
            self.play(FadeIn(res), run_time=0.7)

    def delta_method(self):
        self.slide("delta-method", "The delta method", book_section="s-the-delta-method")
        thm = kit.formula(r"\sqrt n(\hat\theta_n - \theta) \xrightarrow{d} N(0, \sigma^2)", r"\ \Rightarrow\ ",
                          r"\sqrt n\bigl(g(\hat\theta_n) - g(\theta)\bigr) \xrightarrow{d} N\bigl(0, g'(\theta)^2\sigma^2\bigr)",
                          size=th.SIZE_MATH_SMALL)
        cond = kit.prose(r"$g$ differentiable at $\theta$, with $g'(\theta) \ne 0$", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        theta, s = 2.0, 0.32
        g = lambda x: 2 * np.sqrt(x)
        gp = 1 / np.sqrt(theta)
        ax = kit.axes([0, 4, 1], [0, 4, 1], width=5.4, height=3.6)
        curve = ax.plot(g, x_range=[0.05, 4], color=th.INK_3, stroke_width=3)
        tangent = ax.plot(lambda x: g(theta) + gp * (x - theta), x_range=[0.6, 3.6], color=self.color,
                          stroke_width=3)
        h = 0.55  # bell height in axis units
        xb = ax.plot(lambda x: h * np.exp(-0.5 * ((x - theta) / s) ** 2), x_range=[theta - 3.2 * s, theta + 3.2 * s],
                     color=self.colors[1], stroke_width=3)
        sy = gp * s
        yb = ParametricFunction(lambda y: ax.c2p(h * np.exp(-0.5 * ((y - g(theta)) / sy) ** 2), y),
                                t_range=[g(theta) - 3.2 * sy, g(theta) + 3.2 * sy], color=self.color, stroke_width=3)
        guide_v = DashedLine(ax.c2p(theta, 0), ax.c2p(theta, g(theta)), color=th.INK_4, stroke_width=2)
        guide_h = DashedLine(ax.c2p(0, g(theta)), ax.c2p(theta, g(theta)), color=th.INK_4, stroke_width=2)
        lt = kit.math_label(r"\theta", size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(theta, 0), DOWN, 0.15)
        lg = kit.math_label(r"g(\theta)", size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(0, g(theta)), LEFT, 0.15)
        lslope = kit.math_label(r"\text{slope } g'(\theta)", size=th.SIZE_LABEL, color=self.color)
        lslope.next_to(ax.c2p(2.9, g(theta) + gp * 0.9), UL, buff=0.1)
        lcurve = kit.math_label(r"g", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(4, g(4)), UP, 0.1)
        plot = VGroup(ax, curve, tangent, xb, yb, guide_v, guide_h, lt, lg, lslope, lcurve)
        why = kit.bullets(
            [
                r"Near $\theta$, $g$ is its tangent line.",
                r"A line scales a normal spread by $|g'(\theta)|$.",
                r"Slutsky controls the Taylor error.",
            ],
            size=th.SIZE_SMALL,
            width=4.6,
            buff=0.3,
        )
        row = VGroup(plot, why).arrange(RIGHT, buff=0.7)
        col = VGroup(VGroup(thm, cond).arrange(DOWN, buff=0.2), row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Often you want a smooth function of the estimate, such as a rate estimated as one over x̄. "
            "The delta method says that if θ hat is asymptotically normal with variance σ² over n, "
            "then g of θ hat is too, with the variance multiplied by g prime of θ, squared. "
            "It needs g differentiable at θ, with a nonzero derivative. "
            "Here is why. "
            "For large n, θ hat sits close to θ, where g is almost its tangent line. "
            "A straight line maps a normal spread to a normal spread, stretched by the slope. "
            "Slutsky's theorem takes care of the error in that first-order approximation."
        ) as t:
            self.play(Write(thm), run_time=1.6)
            t.wait_until("It needs g")
            self.play(FadeIn(cond), run_time=0.5)
            t.wait_until("Here is why")
            self.play(Create(ax), Create(curve), FadeIn(lcurve), run_time=1.0)
            t.wait_until("For large n")
            self.play(Create(xb), Create(guide_v), FadeIn(lt), run_time=0.9)
            self.play(Create(tangent), Create(guide_h), FadeIn(lg), FadeIn(lslope), FadeIn(why[0]), run_time=1.0)
            t.wait_until("A straight line")
            self.play(TransformFromCopy(xb, yb), FadeIn(why[1]), run_time=1.4)
            t.wait_until("Slutsky's theorem takes")
            self.play(FadeIn(why[2]), run_time=0.6)

    def cauchy(self):
        self.slide("cauchy", "Without a finite variance, averaging buys nothing",
                   book_section="s-assumptions-and-when-they-fail")
        r = kit.rng(1211)
        means = r.standard_cauchy((20000, 100)).mean(axis=1)
        edges = np.arange(-6, 6.01, 0.4)
        inside = means[(means >= -6) & (means <= 6)]
        counts, _ = np.histogram(inside, bins=edges)
        ax = kit.axes([-6, 6, 1], [0, 0.36, 0.1], width=7.6, height=3.4, show_y_axis=False,
                      x_numbers=[-6, -4, -2, 0, 2, 4, 6])
        hist = kit.bars(ax, edges, counts / (len(means) * 0.4), color=self.colors[1], fill_opacity=0.3)
        one = kit.density(ax, stats.cauchy.pdf, color=self.color, fill_opacity=0)
        key = kit.legend([(r"\bar X_{100}\text{, simulated}", self.colors[1]), (r"\text{one observation}", self.color)])
        key.move_to(ax.c2p(3.6, 0.3))
        plot = VGroup(ax, hist, one, key)
        side = VGroup(
            kit.prose(r"For a standard Cauchy population, $\bar X_n$ is standard Cauchy for every $n$.",
                      size=th.SIZE_SMALL, width=4.4),
            kit.table([[r"one draw", r"$-1,\ 1$"], [r"$\bar X_{100}$", r"$-0.98,\ 1.01$"]],
                      header=["", "quartiles"], align=["l", "r"], size=th.SIZE_SMALL),
            kit.prose(r"No finite variance: neither theorem applies.", size=th.SIZE_SMALL, color=th.BAD, width=4.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Both theorems need a finite variance. "
            "A Cauchy population has none, and there the mean of n observations has exactly the same "
            "distribution as one observation, for every n. "
            "Here are twenty thousand means of 100 Cauchy draws, against the density of a single draw. "
            "They match. "
            "The quartiles of the means sit at about minus 1 and plus 1, the same as for one draw. "
            "Averaging a hundred values bought nothing at all."
        ) as t:
            t.wait_until("A Cauchy population")
            self.play(FadeIn(side[0]), run_time=0.7)
            t.wait_until("Here are twenty")
            self.play(Create(ax), Create(one.curve), FadeIn(key), run_time=1.0)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.6)
            t.wait_until("The quartiles")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("Averaging a hundred")
            self.play(FadeIn(side[2]), run_time=0.6)

    def assumptions(self):
        self.slide("assumptions", "What else the proofs assumed", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Independence.} Positively correlated data push $\operatorname{Var}(\bar X)$ above "
                r"$\sigma^2/n$, so assuming independence understates the spread.",
                r"\textbf{An MGF near $0$.} Some finite-variance laws have none; the theorem still holds, by "
                r"characteristic functions.",
                r"\textbf{How large $n$ is.} A limit gives no bound at a given $n$; skewed populations converge "
                r"more slowly.",
                r"\textbf{$g'(\theta) \ne 0$.} Otherwise the delta method's limit is degenerate, and the second "
                r"derivative takes over.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.38,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four more assumptions carried the proofs. "
            "Independence made the variance of a sum a sum of variances. "
            "Positively correlated data, such as repeated measurements on the same people, inflate the true "
            "variance of x̄ above σ² over n. "
            "The MGF proof needed an MGF near zero. "
            "Some finite-variance distributions have none, and the theorem still holds, through characteristic "
            "functions. "
            "The theorem is about a limit, so it gives no bound on the error at your n. "
            "And the delta method needs a nonzero derivative, or its limit is degenerate."
        ) as t:
            for i, cue in enumerate(["Independence made", "The MGF proof", "The theorem is about a limit",
                                     "And the delta method"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "A worked example: a service rate", book_section="s-a-worked-example")
        given = kit.prose(r"A call centre logs $n = 100$ calls: $\bar x = 4$ minutes, $s = 2$ minutes. "
                          r"Estimate the rate $\theta = 1/\mu$ and its standard error.",
                          size=th.SIZE_SMALL, width=12.6)
        d = kit.Derivation(
            [
                r"\hat\theta &= 1/\bar x = 0.25",
                r"g'(\mu) &= -1/\mu^2, \quad g'(4) = -0.0625",
                r"\operatorname{Var}(\hat\theta) &\approx g'(\mu)^2\,\frac{\sigma^2}{n} \approx (0.0625)^2 \times "
                r"\frac{2^2}{100} = 0.00015625",
                r"\operatorname{SE}(\hat\theta) &\approx \sqrt{0.00015625} = 0.0125",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.38,
        )
        res = kit.prose(r"Rate: $0.25 \pm 0.0125$ calls per minute, from the mean's sampling variability alone.",
                        size=th.SIZE_SMALL, color=self.color, width=12.6)
        col = VGroup(given, d, res).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "A call centre logs 100 calls, with a mean handling time of 4 minutes and a standard deviation "
            "of 2. "
            "Management wants the service rate, calls per minute, which is one over μ. "
            "The estimate is one over 4, which is 0.25. "
            "The function is one over μ, so its derivative is minus one over μ², which at 4 is minus 0.0625. "
            "The delta method multiplies the variance of x̄ by that derivative squared, with s² standing in "
            "for σ². "
            "That gives a variance of about 0.000156, and its square root, the standard error, is 0.0125. "
            "So the rate is 0.25, give or take 0.0125 calls per minute. "
            "Nobody sampled the rate directly; its uncertainty came through the derivative."
        ) as t:
            self.play(FadeIn(given), run_time=0.8)
            t.wait_until("The estimate is")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("The function is")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("The delta method multiplies")
            self.play(d.show(2), run_time=1.1)
            t.wait_until("That gives a variance")
            self.play(d.show(3), run_time=0.9)
            t.wait_until("So the rate is")
            self.play(FadeIn(res), run_time=0.7)
