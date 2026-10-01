"""Chapter 16, postgraduate tier: confidence sets as inverted tests, and their limits.

Teaches from content/chapters/16-confidence-intervals/postgrad.md. Numbers
(checked with scipy; the simulation uses numpy's default_rng(1621) in a
scratch script, 20000 samples per n, and its results are typed in below):

- Normal mean with sigma/sqrt(n) = 1 throughout the pictures. Acceptance
  region A(theta_0) = [theta_0 - 1.96, theta_0 + 1.96]; observed x = 1.2
  gives C(x) = (-0.76, 3.16).
- Accuracy picture, true theta = 0: lower bound from all the data,
  L = Xbar - 1.645, covers theta' with probability Phi(theta' + 1.645);
  lower bound from half the data, L' = Xbar_half - 1.645 sqrt(2), with
  Phi(theta'/sqrt(2) + 1.645). Both equal 0.95 at theta' = 0; at
  theta' = -2 they are 0.361 and 0.591.
- Exact Wald coverage at p = 0.1, n = 10, ..., 150: minimum 0.650 at
  n = 10, 0.879 at n = 50, 0.885 at n = 51, 0.932 at n = 100, maximum 0.954
  at n = 120; 14 jumps larger than 0.02 between consecutive n.
- Chi-square interval for sigma^2 under a Laplace population (excess
  kurtosis 3), simulated coverage: n = 10: 0.841, 20: 0.815, 50: 0.799,
  100: 0.794, 200: 0.786, 500: 0.784. Limit 2 Phi(1.96 sqrt(2/5)) - 1 =
  0.785. Normal population, n = 20: 0.953.
- Confidence distribution H(theta) = Phi(theta - 1.2): 2.5% and 97.5%
  quantiles -0.76 and 3.16; 5% and 95% quantiles -0.445 and 2.845.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

Z = stats.norm.ppf(0.975)
ZA = stats.norm.ppf(0.95)
XOBS = 1.2

WALD_P = 0.1
LAPLACE_N = [10, 20, 50, 100, 200, 500]
LAPLACE_COVER = [0.841, 0.815, 0.799, 0.794, 0.786, 0.784]
LAPLACE_LIMIT = 2 * stats.norm.cdf(Z * np.sqrt(2 / 5)) - 1


def polyline(ax, xs, ys, color, stroke=3.0):
    line = VMobject(color=color, stroke_width=stroke)
    line.set_points_as_corners([ax.c2p(x, y) for x, y in zip(xs, ys)])
    return line


def framed_axes(x_range, y_range, width, height, x_numbers, y_numbers, x_label=None, y_label=None, decimals=0,
                y_decimals=None):
    """Axes whose lines sit on the left and bottom edges.

    `kit.axes` crosses its axes at the origin when 0 lies inside a range, which
    puts the y-axis mid-plot for a parameter that can be negative. This draws
    the frame lines and numbers by hand on the plot edges instead.
    """
    ax = kit.axes(x_range, y_range, width=width, height=height, show_y_axis=False, x_numbers=x_numbers,
                  x_label=x_label, decimals=decimals)
    ax.x_axis.set_opacity(0)
    x0, x1 = x_range[0], x_range[1]
    y0, y1 = y_range[0], y_range[1]
    style = dict(color=th.INK_3, stroke_width=th.STROKE_AXIS)
    frame = VGroup(Line(ax.c2p(x0, y0), ax.c2p(x1, y0), **style), Line(ax.c2p(x0, y0), ax.c2p(x0, y1), **style))
    for v in np.arange(x0, x1 + 1e-9, x_range[2]):
        p = ax.c2p(v, y0)
        frame.add(Line(p, p + DOWN * 0.06, **style))
    yd = decimals if y_decimals is None else y_decimals
    for v in y_numbers:
        p = ax.c2p(x0, v)
        frame.add(Line(p, p + LEFT * 0.06, **style))
        txt = f"{v:.{yd}f}" if yd else f"{int(round(v))}"
        frame.add(kit.math_label(txt, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(p, LEFT, buff=0.14))
    if y_label:
        frame.add(kit.math_label(y_label, size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(x0, y1), UP, buff=0.15))
    ax.add(frame)
    return ax


def wald_coverage(n, p):
    x = np.arange(n + 1)
    ph = x / n
    h = Z * np.sqrt(ph * (1 - ph) / n)
    return stats.binom.pmf(x, n, p)[(ph - h <= p) & (p <= ph + h)].sum()


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Confidence intervals, as inverted tests. How do you report a guess together with how wrong it "
                "might be?"
            )
        )
        self.where_it_stops()
        self.belt()
        self.inversion_theorem()
        self.accuracy()
        self.uma_theorem()
        self.groups()
        self.exact_asymptotic()
        self.credible()
        self.confidence_distribution()
        self.chi_square_bites()
        self.more_conditions()
        self.closing_slide(
            [
                r"$C(x) = \{\theta_0 : x \in A(\theta_0)\}$: coverage is the test's acceptance probability.",
                r"Invert a UMP family to get a uniformly most accurate bound.",
                r"Pivots come from group invariance.",
                r"Asymptotic coverage can fail badly at every finite $n$.",
            ],
            narration=(
                "Here is what to keep. A confidence set is a family of tests inverted, and its coverage is exactly "
                "each test's acceptance probability. "
                "Inverting uniformly most powerful tests gives uniformly most accurate bounds. "
                "Pivots exist because the model is invariant under a group. "
                "And asymptotic coverage is a limit, which can be far off at the sample size you have. "
                "The next chapter takes up the coherent alternative: give the parameter itself a distribution."
            ),
            stepping_up=(
                "The research lecture drops the fixed sample size, the parametric model, and the pre-named target: "
                "confidence sequences, conformal prediction, and post-selection inference."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def where_it_stops(self):
        self.slide("where-it-stops", "Where the pivot search stops", book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"Find a pivot, recognise its distribution, invert. That built the $z$, $t$, chi-square, and Wilson "
            r"intervals, one case at a time.",
            self.tier,
            title="The undergraduate method",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        qs = kit.bullets(
            [
                r"Among all valid $1-\alpha$ intervals, is there a \textbf{best} one?",
                r"What \textbf{is} a confidence statement, for an arbitrary parameter in an arbitrary model?",
            ],
            size=th.SIZE_BODY,
            width=12.0,
            marker_color=self.color,
        )
        answer = kit.prose(r"Both answers come from one theorem connecting confidence sets to hypothesis tests.",
                           size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        col = VGroup(known, qs, answer).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The undergraduate tier built every interval from a pivot found by trial: standardise, recognise the "
            "distribution, invert. "
            "That method hides two questions it has no language for. "
            "Is there a best interval among all the valid ones, the way there is a best estimator among unbiased "
            "ones? "
            "And what, precisely, is a confidence statement, once you strip away the mean and the normal "
            "distribution? "
            "This lecture answers both with one theorem, connecting confidence sets to hypothesis tests."
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Is there a best")
            self.play(FadeIn(qs[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("And what, precisely")
            self.play(FadeIn(qs[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("This lecture answers")
            self.play(FadeIn(answer), run_time=0.7)

    def belt(self):
        self.slide("belt", "Confidence sets are inverted acceptance regions",
                   book_section="s-confidence-sets-as-inverted-acceptance-regions")
        ax = framed_axes([-3, 5, 1], [-2, 4, 1], 7.4, 4.9, x_numbers=[-2, 0, 2, 4],
                         y_numbers=[-2, -1, 0, 1, 2, 3, 4], x_label="x", y_label=r"\theta_0")
        thetas = np.arange(-1.5, 3.51, 0.5)
        segs = VGroup(*[Line(ax.c2p(max(t0 - Z, -3), t0), ax.c2p(min(t0 + Z, 5), t0), color=self.colors[1],
                             stroke_width=4) for t0 in thetas])
        belt = Polygon(*[ax.c2p(x, y) for x, y in
                         [(-3, -2), (-3, -3 + Z), (4 - Z, 4), (5, 4), (5, 5 - Z), (-2 + Z, -2)]],
                       stroke_width=0, fill_color=self.colors[1], fill_opacity=0.15)
        xline = DashedLine(ax.c2p(XOBS, -2), ax.c2p(XOBS, 4), color=th.INK, stroke_width=2.5)
        cset = Line(ax.c2p(XOBS, XOBS - Z), ax.c2p(XOBS, XOBS + Z), color=self.color, stroke_width=9)
        x_tag = kit.math_label(r"x = 1.2", size=th.SIZE_LABEL, color=th.INK).next_to(ax.c2p(XOBS, -2), DOWN, 0.5)
        c_tag = kit.math_label(r"C(x)", size=th.SIZE_BODY, color=self.color).next_to(cset, LEFT, buff=0.15)
        c_tag.add_background_rectangle(color=th.CANVAS, opacity=0.9, buff=0.06)
        a_tag = kit.math_label(r"A(\theta_0)", size=th.SIZE_LABEL, color=self.colors[1])
        a_tag.next_to(segs[-1], UP, buff=0.08).align_to(segs[-1], LEFT)
        plot = VGroup(ax, belt, segs, xline, cset, x_tag, c_tag, a_tag)
        side = kit.bullets(
            [
                r"For each $\theta_0$: a level-$\alpha$ test of $H_0: \theta = \theta_0$ with acceptance region "
                r"$A(\theta_0)$.",
                r"Observe $x$. Read \textit{down} the belt: $C(x) = \{\theta_0 : x \in A(\theta_0)\}$.",
                r"Here $A(\theta_0) = \theta_0 \pm 1.96$, so $C(1.2) = (-0.76,\ 3.16)$.",
            ],
            size=th.SIZE_SMALL,
            width=5.0,
        )
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Fix a model, and for each candidate value θ nought, take a level α test of the hypothesis that θ "
            "equals θ nought. "
            "Its acceptance region is the set of data the test does not reject. "
            "For a normal mean with unit standard error, it is θ nought plus or minus 1.96. "
            "Stack one acceptance region for every θ nought, and they form a belt. "
            "Now observe the data, say x equal to 1.2, and read the belt the other way. "
            "The confidence set is every θ nought whose acceptance region contains x. "
            "Here that runs from about minus 0.76 to 3.16."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=1.0)
            t.wait_until("For a normal mean")
            self.play(Create(segs[len(segs) // 2]), FadeIn(a_tag), run_time=0.8)
            t.wait_until("Stack one acceptance")
            self.play(LaggedStart(*[Create(s) for i, s in enumerate(segs) if i != len(segs) // 2], lag_ratio=0.12),
                      FadeIn(belt), run_time=2.0)
            t.wait_until("Now observe")
            self.play(Create(xline), FadeIn(x_tag), FadeIn(side[1]), run_time=1.0)
            t.wait_until("The confidence set is")
            self.play(Create(cset), FadeIn(c_tag), run_time=1.0)
            t.wait_until("Here that runs")
            self.play(FadeIn(side[2]), run_time=0.7)

    def inversion_theorem(self):
        self.slide("inversion-theorem", "Coverage is the test's acceptance probability",
                   book_section="s-confidence-sets-as-inverted-acceptance-regions")
        thm = kit.callout(
            "theorem",
            r"If $P_{\theta_0}(X \in A(\theta_0)) \ge 1-\alpha$ for every $\theta_0$, then $C(x) = \{\theta_0 : x \in "
            r"A(\theta_0)\}$ satisfies $P_\theta(\theta \in C(X)) \ge 1-\alpha$ for every $\theta$.",
            self.tier,
            width=12.4,
            size=th.SIZE_SMALL,
        )
        d = kit.Derivation(
            [
                r"\{\theta \in C(X)\} &= \{X \in A(\theta)\}",
                r"P_\theta(\theta \in C(X)) &= P_\theta(X \in A(\theta)) \ge 1 - \alpha",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        conv = kit.prose(r"Conversely, any $1-\alpha$ set $C$ gives a level-$\alpha$ test family: "
                         r"$A(\theta_0) = \{x : \theta_0 \in C(x)\}$.", size=th.SIZE_SMALL, color=th.INK_2, width=12.4)
        ex = kit.prose(r"So the $t$ interval is the set of $\mu_0$ the one-sample $t$-test keeps, and the chi-square "
                       r"interval is the set of $\sigma_0^2$ its test keeps.", size=th.SIZE_SMALL, color=th.INK_3,
                       width=12.4)
        col = VGroup(thm, d, conv, ex).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        d.shift(RIGHT * 0.6)
        self.place(col)
        with self.narrate(
            "The theorem: if every test has level α, the inverted set covers the true θ with probability at "
            "least one minus α, whatever θ is. "
            "The proof is one line. "
            "θ lies in C of X exactly when X lies in θ's own acceptance region, by the definition of C. "
            "So the coverage probability at the true θ is literally the acceptance probability of θ's own test. "
            "The converse holds too: any confidence set defines a valid test family. "
            "Building a good confidence set and building a good family of tests are the same problem."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.9)
            t.wait_until("θ lies in C")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("So the coverage")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The converse")
            self.play(FadeIn(conv), run_time=0.7)
            t.wait_until("Building a good")
            self.play(FadeIn(ex), run_time=0.7)

    def accuracy(self):
        self.slide("accuracy", "Uniformly most accurate: rarely cover a false value",
                   book_section="s-optimality-uniformly-most-accurate-sets")
        defn = kit.formula(r"P_\theta(\theta' \in C^\star(X)) \le P_\theta(\theta' \in C(X))", r"\quad \theta' \ne \theta",
                           size=th.SIZE_MATH_SMALL)
        useless = kit.prose(r"Coverage alone cannot rank sets: $C(X) = \Theta$ has coverage 1.", size=th.SIZE_SMALL,
                            color=th.INK_3, width=None)
        ax = framed_axes([-4, 0.5, 0.5], [0, 1.0, 0.25], 7.0, 3.4, x_numbers=[-4, -3, -2, -1, 0],
                         y_numbers=[0, 0.5, 1.0], x_label=r"\theta'", y_decimals=1)
        xs = np.linspace(-4, 0.5, 200)
        full = polyline(ax, xs, stats.norm.cdf(xs + ZA), self.color, stroke=4)
        half = polyline(ax, xs, stats.norm.cdf(xs / np.sqrt(2) + ZA), self.colors[1], stroke=4)
        truth = DashedLine(ax.c2p(0, 0), ax.c2p(0, 1.0), color=th.INK_4, stroke_width=2)
        t_tag = kit.math_label(r"\theta", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, 1.0), UP, 0.08)
        key = kit.legend([(r"\bar X - 1.645", self.color), (r"\text{half the data}", self.colors[1])])
        key.move_to(ax.c2p(-2.9, 0.78))
        ylab = kit.prose(r"$P_\theta(L \le \theta')$, true $\theta = 0$", size=th.SIZE_LABEL, color=th.INK_3,
                         width=None)
        plot = VGroup(ylab, VGroup(ax, full, half, truth, t_tag, key)).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        side = kit.prose(r"Two valid 95\% lower bounds. Both cover the truth 95\% of the time; the one using all "
                         r"the data covers false values $\theta' < \theta$ far less often.", size=th.SIZE_SMALL,
                         color=th.INK_2, width=4.6)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        col = VGroup(VGroup(defn, useless).arrange(DOWN, buff=0.2), row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Coverage alone does not rule out useless sets: the whole parameter space always has coverage one. "
            "A good set should also make it unlikely to cover values other than the truth. "
            "Call a set uniformly most accurate if, for every true θ and every false value θ prime, it covers θ "
            "prime with the smallest probability among all valid sets. "
            "Here are two valid 95 percent lower bounds for a normal mean, with the true θ at zero. "
            "One uses all the data, the other only half. "
            "Both cover the truth 95 percent of the time. "
            "But at a false value two below the truth, the first covers it 36 percent of the time, and the "
            "second 59 percent."
        ) as t:
            self.play(FadeIn(useless), run_time=0.7)
            t.wait_until("Call a set")
            self.play(Write(defn), run_time=1.4)
            t.wait_until("Here are two")
            self.play(FadeIn(ylab), Create(ax), Create(truth), FadeIn(t_tag), run_time=1.0)
            t.wait_until("One uses all")
            self.play(Create(full), Create(half), FadeIn(key), run_time=1.6)
            t.wait_until("But at a false")
            self.play(FadeIn(side), run_time=0.8)

    def uma_theorem(self):
        self.slide("uma-theorem", "Invert a uniformly most powerful test",
                   book_section="s-optimality-uniformly-most-accurate-sets")
        thm = kit.callout(
            "theorem",
            r"If a uniformly most powerful level-$\alpha$ test of $H_0: \theta = \theta_0$ against a one-sided "
            r"alternative exists for every $\theta_0$, inverting the family gives a uniformly most accurate "
            r"one-sided confidence bound.",
            self.tier,
            width=12.4,
            size=th.SIZE_SMALL,
        )
        chain = VGroup(
            kit.prose(r"cover $\theta'$ when $\theta$ is true", size=th.SIZE_SMALL, color=th.INK_2, width=None),
            kit.prose(r"accept $H_0: \theta = \theta'$ when $\theta$ is true", size=th.SIZE_SMALL, color=th.INK_2,
                      width=None),
            kit.prose(r"$1 - $ power at $\theta$", size=th.SIZE_SMALL, color=self.color, width=None),
        )
        eqs = VGroup(*[kit.formula(r"=", size=th.SIZE_MATH_SMALL, color=th.INK_3) for _ in range(2)])
        line = VGroup(chain[0], eqs[0], chain[1], eqs[1], chain[2]).arrange(RIGHT, buff=0.3)
        note = kit.prose(r"Two-sided problems rarely have a UMP test: restrict to \textbf{unbiased} tests, and get "
                         r"uniformly most accurate \textbf{unbiased} sets.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=12.4)
        col = VGroup(thm, line, note).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "When is a set uniformly most accurate? "
            "If a uniformly most powerful test exists against a one-sided alternative, for every θ nought, "
            "inverting that family gives a uniformly most accurate one-sided bound. "
            "The proof is the same correspondence, read through power. "
            "Covering a false θ prime when θ is true is the same event as accepting the hypothesis θ prime "
            "when θ is true. "
            "So minimising that probability is maximising the power of the test of θ prime against θ, and a "
            "uniformly most powerful test does it for every alternative at once. "
            "Two-sided problems rarely have such a test, so the theory falls back on unbiased tests and "
            "uniformly most accurate unbiased sets."
        ) as t:
            t.wait_until("If a uniformly")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Covering a false")
            self.play(FadeIn(chain[0]), run_time=0.5)
            self.play(FadeIn(eqs[0]), FadeIn(chain[1]), run_time=0.7)
            t.wait_until("So minimising")
            self.play(FadeIn(eqs[1]), FadeIn(chain[2]), run_time=0.7)
            t.wait_until("Two-sided problems")
            self.play(FadeIn(note), run_time=0.7)

    def groups(self):
        self.slide("groups", "Pivots come from group structure", book_section="s-pivots-from-group-structure")
        f = stats.gumbel_r.pdf
        top = kit.axes([-3, 7, 1], [0, 0.42, 0.1], width=7.0, height=1.8, show_y_axis=False,
                       x_numbers=[-2, 0, 2, 4, 6], x_label="x")
        bot = kit.axes([-3, 7, 1], [0, 0.42, 0.1], width=7.0, height=1.8, show_y_axis=False,
                       x_numbers=[-2, 0, 2, 4, 6], x_label=r"y = x - \theta")
        h_top = kit.prose(r"$X \sim f(x - \theta)$ moves with $\theta$", size=th.SIZE_LABEL, color=self.colors[1],
                          width=None)
        h_bot = kit.prose(r"$Y = X - \theta \sim f(y)$, the same for every $\theta$", size=th.SIZE_LABEL,
                          color=self.color, width=None)
        pics = VGroup(h_top, top, h_bot, bot).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        theta = ValueTracker(0.0)
        items = kit.bullets(
            [
                r"\textbf{Location}: translations. $\bar X - \mu$ is a pivot in any location family.",
                r"\textbf{Scale}: rescalings. A ratio such as $S^2/\sigma^2$ is the natural pivot.",
                r"\textbf{Location-scale}: both. $(\bar X - \mu)/S$ is invariant under both.",
            ],
            size=th.SIZE_SMALL,
            width=5.0,
        )
        row = VGroup(pics, items).arrange(RIGHT, buff=0.5)
        self.place(row)
        fixed = kit.density(bot, f, color=self.color, fill_opacity=0.15)

        def moving():
            th_ = theta.get_value()
            return kit.density(top, lambda x: f(x - th_), color=self.colors[1], fill_opacity=0.15)

        def tag():
            return kit.math_label(rf"\theta = {theta.get_value():.1f}", size=th.SIZE_LABEL, color=self.colors[1]
                                  ).move_to(top.c2p(5.6, 0.32))

        live, live_tag = always_redraw(moving), always_redraw(tag)
        with self.narrate(
            "The pivots of the undergraduate tier were not found by luck. "
            "Take a location family: densities f of x minus θ, for some fixed f that need not be normal. "
            "As θ changes, the distribution of X slides along the axis. "
            "But Y equal to X minus θ has density f for every θ, so its distribution is free of θ automatically. "
            "That is why x̄ minus μ is a pivot in any location family. "
            "A scale family is invariant under rescaling, which makes a ratio the natural pivot. "
            "And a location-scale family combines both, which is why the studentised mean is a pivot."
        ) as t:
            t.wait_until("Take a location")
            self.play(FadeIn(h_top), Create(top), run_time=0.8)
            self.add(live, live_tag)
            t.wait_until("As θ changes")
            self.play(theta.animate.set_value(2.5), run_time=2.0)
            t.wait_until("But Y equal")
            self.play(FadeIn(h_bot), Create(bot), FadeIn(fixed), run_time=1.0)
            self.play(theta.animate.set_value(-1.0), run_time=2.2)
            t.wait_until("That is why")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A scale family")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("And a location-scale")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.6)

    def exact_asymptotic(self):
        self.slide("exact-asymptotic", "Exact and asymptotic coverage", book_section="s-exact-versus-asymptotic-coverage")
        d1 = kit.prose(r"\textbf{Exact}: $P_\theta(\theta \in C(X)) = 1-\alpha$ at every $n$ and $\theta$, as for $t$ and "
                       r"chi-square with a normal population.", size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
        d2 = kit.prose(r"\textbf{Asymptotic}: this holds only as $n \to \infty$, as for Wald under the CLT.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
        d3 = kit.prose(r"A limit is not monotone: a small change in $n$ moves which counts fall inside.",
                       size=th.SIZE_SMALL, color=th.BAD, width=4.6)
        side = VGroup(d1, d2, d3).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        ns = np.arange(10, 151)
        cov = np.array([wald_coverage(n, WALD_P) for n in ns])
        ax = framed_axes([10, 150, 10], [0.6, 1.0, 0.1], 7.4, 4.0, x_numbers=[10, 50, 100, 150],
                         y_numbers=[0.6, 0.7, 0.8, 0.9, 1.0], x_label="n", y_decimals=1)
        line = polyline(ax, ns, cov, th.BAD, stroke=2.6)
        dots = VGroup(*[Dot(ax.c2p(n, c), radius=0.03, color=th.BAD) for n, c in zip(ns, cov)])
        nominal = DashedLine(ax.c2p(10, 0.95), ax.c2p(150, 0.95), color=th.INK, stroke_width=2)
        exact = Line(ax.c2p(10, 0.95), ax.c2p(150, 0.95), color=self.color, stroke_width=5)
        n_tag = kit.math_label(r"0.95", size=th.SIZE_LABEL, color=th.INK).next_to(ax.c2p(150, 0.95), RIGHT, 0.1)
        ylab = kit.prose(rf"Exact Wald coverage at $p = {WALD_P}$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        key = kit.legend([(r"\text{Wald}", th.BAD), (r"\text{an exact interval}", self.color)])
        key.move_to(ax.c2p(110, 0.7))
        plot = VGroup(ylab, VGroup(ax, nominal, n_tag, line, dots, exact, key)).arrange(DOWN, buff=0.2,
                                                                                        aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "An interval has exact coverage when the equality holds at every sample size and every parameter "
            "value, as the t and chi-square intervals do for a normal population. "
            "It has only asymptotic coverage when the equality holds in the limit, as the Wald interval does "
            "under the central limit theorem. "
            "These are not two sizes of the same guarantee. "
            "Here is the Wald interval's exact coverage at p equal to 0.1, as n runs from 10 to 150. "
            "It does not rise smoothly. It oscillates, jumping as n changes which counts fall inside. "
            "At 50 it covers about 88 percent, and even at 100 only about 93. "
            "Asymptotically valid is not the same as valid enough for the n you have."
        ) as t:
            self.play(FadeIn(d1), run_time=0.7)
            t.wait_until("It has only")
            self.play(FadeIn(d2), run_time=0.7)
            t.wait_until("Here is the Wald")
            self.play(FadeIn(ylab), Create(ax), Create(nominal), FadeIn(n_tag), run_time=1.0)
            self.play(Create(exact), FadeIn(key[1]), run_time=0.6)
            t.wait_until("It does not rise")
            self.play(Create(line), FadeIn(dots), FadeIn(key[0]), run_time=2.4)
            t.wait_until("At 50 it covers")
            self.play(FadeIn(d3), run_time=0.7)

    def credible(self):
        self.slide("credible", "Credible sets are not confidence sets", book_section="s-credible-sets-are-not-confidence-sets")
        c1 = kit.callout("definition", r"$P(\theta \in C \mid X = x) \ge 1-\alpha$: about $\theta$, given the data "
                         r"seen, under a prior.", self.tier, title="Credible set", width=6.0, size=th.SIZE_SMALL)
        c2 = kit.callout("note", r"$P_\theta(\theta \in C(X)) \ge 1-\alpha$: about the \textit{set}, over repeated "
                         r"data, for whichever $\theta$ is true.", self.tier, title="Confidence set", width=6.0,
                         size=th.SIZE_SMALL)
        boxes = VGroup(c1, c2).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        mu = 0.3
        ax = kit.axes([-3, 4.5, 1], [0, 0.46, 0.1], width=9.0, height=2.6, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3, 4])
        samp = kit.density(ax, lambda x: stats.norm.pdf(x, mu, 1), color=self.colors[1], fill_opacity=0.08)
        post = kit.density(ax, lambda x: stats.norm.pdf(x, XOBS, 1), color=self.color, fill_opacity=0.16)
        ci = Line(ax.c2p(XOBS - Z, -0.04), ax.c2p(XOBS + Z, -0.04), color=self.color, stroke_width=8)
        k = VGroup(*kit.legend([(r"\text{sampling distribution of } \bar X \text{, centred on } \mu", self.colors[1]),
                                (r"\text{flat-prior posterior } N(\bar x,\ \sigma^2/n)", self.color)])
                   ).arrange(RIGHT, buff=0.6)
        plot = VGroup(ax, samp, post, ci)
        lower = VGroup(k, plot).arrange(DOWN, buff=0.25)
        foot = kit.prose(r"Same shape, so $\bar x \pm 1.96\,\sigma/\sqrt n$ is both. Change the prior, the "
                         r"parameterisation, or the model, and the match is gone.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=12.4)
        col = VGroup(boxes, lower, foot).arrange(DOWN, buff=0.45)
        self.place(col)
        ci.put_start_and_end_on(ax.c2p(XOBS - Z, 0.44), ax.c2p(XOBS + Z, 0.44))
        with self.narrate(
            "A credible set is a probability statement about θ, given the data actually observed, computed from "
            "a prior. "
            "A confidence set makes no reference to a prior, and its probability is about the set, over "
            "hypothetical repetitions. "
            "They answer different questions, and for a fixed data set they need not even overlap. "
            "They agree in special cases. "
            "For a normal mean with a flat, improper prior, the posterior is normal, centred on x̄ with variance "
            "σ² over n. "
            "That is exactly the shape of the sampling distribution of x̄, shifted. "
            "So the 95 percent credible interval and the 95 percent confidence interval are numerically "
            "identical, even though they answer different questions. "
            "The coincidence is fragile."
        ) as t:
            self.play(FadeIn(c1, shift=UP * 0.1), run_time=0.8)
            t.wait_until("A confidence set")
            self.play(FadeIn(c2, shift=UP * 0.1), run_time=0.8)
            t.wait_until("For a normal mean")
            self.play(Create(ax), FadeIn(post), FadeIn(k[1]), run_time=1.0)
            t.wait_until("That is exactly")
            self.play(FadeIn(samp), FadeIn(k[0]), run_time=1.0)
            t.wait_until("So the 95 percent")
            self.play(Create(ci), run_time=0.8)
            t.wait_until("The coincidence")
            self.play(FadeIn(foot), run_time=0.7)

    def confidence_distribution(self):
        self.slide("confidence-distribution", "Fiducial ideas, reworked as confidence distributions",
                   book_section="s-fiducial-inference-and-confidence-distributions")
        ax = framed_axes([-3, 5.5, 0.5], [0, 1.0, 0.25], 7.4, 3.8, x_numbers=[-2, 0, 2, 4],
                         y_numbers=[0, 0.25, 0.5, 0.75, 1.0], x_label=r"\theta", y_decimals=2)
        cdf = ax.plot(lambda v: stats.norm.cdf(v - XOBS), x_range=[-3, 5.5, 0.02], color=self.color,
                      stroke_width=th.STROKE_CURVE)
        h_tag = kit.math_label(r"H(\theta) = \Phi\!\left(\frac{\theta - \bar x}{\sigma/\sqrt n}\right)",
                               size=th.SIZE_LABEL, color=self.color)
        h_tag.move_to(ax.c2p(-0.9, 0.8))
        level = ValueTracker(0.95)

        def guides():
            a = 1 - level.get_value()
            lo, hi = XOBS + stats.norm.ppf(a / 2), XOBS + stats.norm.ppf(1 - a / 2)
            g = VGroup()
            for q, x in ((a / 2, lo), (1 - a / 2, hi)):
                g.add(DashedLine(ax.c2p(-3, q), ax.c2p(x, q), color=th.INK_4, stroke_width=1.8))
                g.add(DashedLine(ax.c2p(x, q), ax.c2p(x, 0), color=th.INK_4, stroke_width=1.8))
            g.add(Line(ax.c2p(lo, 0), ax.c2p(hi, 0), color=self.color, stroke_width=9))
            readout = kit.math_label(rf"{round(100 * level.get_value())}\%:\ ({lo:.2f},\ {hi:.2f})",
                                     size=th.SIZE_LABEL, color=self.color)
            readout.next_to(ax.c2p(-3, 1.0), UP, buff=0.08).align_to(ax.c2p(-3, 0), LEFT)
            g.add(readout)
            return g

        live = always_redraw(guides)
        plot = VGroup(ax, cdf, h_tag)
        items = kit.bullets(
            [
                r"Fisher: invert the pivot into a distribution for $\theta$ with no prior, the \textbf{fiducial} "
                r"distribution.",
                r"It failed for several parameters: different pivots disagree, as in Behrens--Fisher.",
                r"A \textbf{confidence distribution} keeps only the claim that its quantiles give valid intervals "
                r"at every level.",
            ],
            size=th.SIZE_SMALL,
            width=4.9,
        )
        row = VGroup(plot, items).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Fisher proposed treating the pivot itself as defining a distribution for θ, with no prior: the "
            "fiducial distribution. "
            "For one normal mean, it is this curve, a normal distribution function centred on x̄. "
            "Its 2.5 and 97.5 percent quantiles are the 95 percent confidence limits. "
            "Its 5 and 95 percent quantiles give the 90 percent interval, and so on, at every level at once. "
            "The idea failed for problems with several parameters, because different valid pivots gave "
            "inconsistent answers, most famously for two normal means with unequal variances. "
            "It survives as a confidence distribution: a compact encoding of a whole family of confidence "
            "intervals, which claims to be nobody's posterior."
        ) as t:
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("For one normal mean")
            self.play(Create(ax), Create(cdf), FadeIn(h_tag), run_time=1.2)
            t.wait_until("Its 2.5 and")
            self.add(live)
            self.play(FadeIn(live), run_time=0.8)
            t.wait_until("Its 5 and 95")
            self.play(level.animate.set_value(0.90), run_time=1.4)
            t.wait_until("The idea failed")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("It survives")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.6)

    def chi_square_bites(self):
        self.slide("chi-square-bites", "The chi-square interval is not robust", book_section="s-where-the-conditions-bite")
        ax = framed_axes([0, 520, 50], [0.7, 1.0, 0.05], 7.4, 3.8, x_numbers=[10, 100, 200, 300, 400, 500],
                         y_numbers=[0.7, 0.8, 0.9, 1.0], x_label="n", y_decimals=1)
        nominal = DashedLine(ax.c2p(0, 0.95), ax.c2p(520, 0.95), color=th.INK, stroke_width=2)
        n_tag = kit.math_label(r"0.95", size=th.SIZE_LABEL, color=th.INK).next_to(ax.c2p(520, 0.95), RIGHT, 0.1)
        limit = DashedLine(ax.c2p(0, LAPLACE_LIMIT), ax.c2p(520, LAPLACE_LIMIT), color=th.BAD, stroke_width=2)
        l_tag = kit.math_label(rf"{LAPLACE_LIMIT:.3f}", size=th.SIZE_LABEL, color=th.BAD
                               ).next_to(ax.c2p(520, LAPLACE_LIMIT), RIGHT, 0.1)
        pts = VGroup(*[Dot(ax.c2p(n, c), radius=0.08, color=th.BAD) for n, c in zip(LAPLACE_N, LAPLACE_COVER)])
        path = polyline(ax, LAPLACE_N, LAPLACE_COVER, th.BAD, stroke=3)
        ylab = kit.prose(r"Coverage of the 95\% chi-square interval for $\sigma^2$, Laplace population",
                         size=th.SIZE_LABEL, color=th.INK_3, width=None)
        plot = VGroup(ylab, VGroup(ax, nominal, n_tag, limit, l_tag, pts, path)).arrange(DOWN, buff=0.2,
                                                                                         aligned_edge=LEFT)
        f = kit.formula(r"\operatorname{Var}(S^2) \approx \frac{\mu_4 - \sigma^4}{n}", size=th.SIZE_MATH_SMALL)
        txt = kit.prose(r"This equals $2\sigma^4/n$ only when the excess kurtosis is zero. The CLT protects "
                        r"$\bar X$, not $S^2$.", size=th.SIZE_SMALL, color=th.INK_2, width=4.4)
        res = kit.prose(r"Wrong at every sample size, not merely slow.", size=th.SIZE_SMALL, color=th.BAD, width=4.4)
        side = VGroup(f, txt, res).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The conditions bite in three places. "
            "First, the chi-square interval for σ² is not protected by the central limit theorem. "
            "The variance of S² is about μ four minus σ to the fourth, over n, which depends on the population's "
            "fourth moment. "
            "It equals 2 σ to the fourth over n only when the excess kurtosis is zero, as for the normal. "
            "Here is a Laplace population, with excess kurtosis 3. "
            "The nominal 95 percent interval covers about 84 percent at n equal to 10. "
            "As n grows, coverage does not recover. It settles near 78 percent. "
            "A heavy-tailed population makes this interval wrong at every sample size."
        ) as t:
            t.wait_until("The variance of S²")
            self.play(Write(f), run_time=1.0)
            t.wait_until("It equals 2")
            self.play(FadeIn(txt), run_time=0.7)
            t.wait_until("Here is a Laplace")
            self.play(FadeIn(ylab), Create(ax), Create(nominal), FadeIn(n_tag), run_time=1.0)
            t.wait_until("The nominal 95")
            self.play(FadeIn(pts[0], scale=0.5), run_time=0.6)
            t.wait_until("As n grows")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts[1:]], lag_ratio=0.3), Create(path),
                      run_time=1.6)
            self.play(Create(limit), FadeIn(l_tag), run_time=0.7)
            t.wait_until("A heavy-tailed")
            self.play(FadeIn(res), run_time=0.6)

    def more_conditions(self):
        self.slide("more-conditions", "Two more conditions that bite", book_section="s-where-the-conditions-bite")
        c1 = kit.callout("warning", r"A uniformly most accurate set needs a UMP test to invert. Two-sided and "
                         r"multi-parameter problems usually lack one, so the theory restricts to unbiased or "
                         r"equivariant procedures, or gives up a clean optimality statement.", self.tier,
                         title="Optimality needs a UMP test", width=12.4, size=th.SIZE_SMALL)
        c2 = kit.callout("warning", r"A pivot exists because the model is invariant under a group. A correlation "
                         r"coefficient or a tail index is not a location or scale parameter, has no exact pivot in "
                         r"general, and falls back on asymptotic intervals with no finite-sample guarantee.",
                         self.tier, title="Equivariance needs the group", width=12.4, size=th.SIZE_SMALL)
        col = VGroup(c1, c2).arrange(DOWN, buff=0.5)
        self.place(col, "top")
        with self.narrate(
            "Second, a uniformly most accurate set needs a uniformly most powerful test to invert, and most "
            "problems do not have one. "
            "Two-sided hypotheses and several parameters routinely lack it, and the theory then restricts to "
            "unbiased or equivariant procedures, or gives up a clean optimality statement. "
            "Third, equivariance needs the group structure to be present. "
            "A correlation coefficient or a tail index is not a location or scale parameter. "
            "It generally has no exact pivot, and its interval falls back on an asymptotic one, whose finite-sample "
            "coverage no invariance argument guarantees."
        ) as t:
            self.play(FadeIn(c1, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Third, equivariance")
            self.play(FadeIn(c2, shift=UP * 0.1), run_time=0.9)
