"""Chapter 17, postgraduate tier: Bayes rules, admissibility, Stein, and limits.

Teaches from content/chapters/17-the-bayesian-account/postgrad.md. Numbers
(checked with scipy):

- Risk illustration, X ~ N(theta, 1), squared error: R(theta, X) = 1;
  R(theta, X + 0.5) = 1.25; R(theta, X/2) = 1/4 + theta^2/4. X/2 is the
  posterior mean, so the unique Bayes rule, for the prior N(0, 1); its Bayes
  risk is 0.5 against 1 for X.
- Stein picture (kit.rng(1721)): p = 10, theta_i ~ N(0, 1), X_i = theta_i +
  N(0, 1). Shrinkage factor 1 - 8/||X||^2 = 0.755; total squared error
  13.03 for X and 6.01 for James-Stein.
- Exact James-Stein risk for p = 10, R = p - (p-2)^2 E[1/||X||^2] with
  ||X||^2 noncentral chi-square: 2.00 at ||theta|| = 0, 2.74 at 1, 4.38 at
  2, 5.99 at 3, 7.17 at 4, 8.49 at 6, 9.09 at 8, 9.40 at 10.
- Bernstein-von Mises picture: uniform prior, x = 0.3 n successes. Total
  variation between Beta(1 + x, 1 + n - x) and N(0.3, 0.21/n): 0.084 at
  n = 10, 0.035 at n = 50, 0.011 at n = 500.
- Jeffreys prior for a binomial proportion: I(theta) = 1/(theta(1-theta))
  per trial, so pi_J is Beta(1/2, 1/2).
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

P = 10


def js_risk(p, norm):
    k = np.arange(400)
    w = stats.poisson.pmf(k, norm ** 2 / 2)
    return p - (p - 2) ** 2 * (w / (p + 2 * k - 2)).sum()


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


def polyline(ax, xs, ys, color, stroke=3.0):
    line = VMobject(color=color, stroke_width=stroke)
    line.set_points_as_corners([ax.c2p(x, y) for x, y in zip(xs, ys)])
    return line


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "The Bayesian account, through decision theory. What changes when the parameter itself has a "
                "distribution?"
            )
        )
        self.where_it_stops()
        self.bayes_risk()
        self.admissibility()
        self.uniqueness()
        self.stein_setup()
        self.stein_risk()
        self.stein_proof()
        self.empirical_bayes()
        self.bvm()
        self.jeffreys()
        self.conditions()
        self.closing_slide(
            [
                r"Bayes rule: minimise posterior expected loss, pointwise in $x$.",
                r"A unique Bayes rule is admissible; admissible rules are (limits of) Bayes rules.",
                r"For $p \ge 3$, James-Stein dominates $X$: shrinkage pays.",
                r"Bernstein-von Mises: credible $\approx$ confidence, in regular models.",
            ],
            narration=(
                "Here is what to keep. A Bayes rule minimises posterior expected loss at every x, and that one "
                "fact gives the mean, the median, and the mode. "
                "A unique Bayes rule is admissible, and by the complete class theorem every admissible rule is a "
                "Bayes rule or a limit of them. "
                "In three or more dimensions, James-Stein dominates the sample mean. "
                "And in regular models, credible and confidence intervals agree for large n. "
                "The next chapter asks a different question: whether there is anything there at all."
            ),
            stepping_up=(
                "The research lecture follows the posterior into approximate computation, misspecified likelihoods, "
                "and in-context learning read as an implicit Bayesian update."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def where_it_stops(self):
        self.slide("where-it-stops", "Why these summaries, and are they any good?", book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"Loss $L(\theta, a)$; risk $R(\theta, \delta) = \mathbb{E}_\theta[L(\theta, \delta(X))]$. The posterior "
            r"mean, median, and mode minimise posterior expected squared, absolute, and 0-1 loss.",
            self.tier,
            title="Already in hand",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        qs = kit.bullets(
            [
                r"What makes one posterior summary the right one?",
                r"Is a Bayes estimator good by \textbf{frequentist} lights too?",
                r"Why is $\bar X$ inadmissible once you estimate three or more means at once?",
            ],
            size=th.SIZE_BODY,
            width=12.0,
            marker_color=self.color,
        )
        col = VGroup(known, qs).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The undergraduate tier reported the posterior mean, median, or mode, without asking what makes any "
            "one of them the right choice. "
            "Nor did it ask whether a Bayes estimator is a good estimator by frequentist lights. "
            "Decision theory answers both. "
            "And the same framework explains a result that looks unrelated: the sample mean, the most natural "
            "estimator there is, is inadmissible once you estimate three or more means at once."
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Decision theory")
            self.play(FadeIn(qs[0], shift=RIGHT * 0.15), FadeIn(qs[1], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("And the same")
            self.play(FadeIn(qs[2], shift=RIGHT * 0.15), run_time=0.7)

    def bayes_risk(self):
        self.slide("bayes-risk", "Bayes risk, and one theorem three ways",
                   book_section="s-bayes-estimators-and-bayes-risk")
        steps = [
            (r"r(\pi, \delta) = \int_\Theta R(\theta, \delta)\,\pi(d\theta) = \mathbb{E}_\pi\big[\mathbb{E}_\theta[L(\theta, \delta(X))]\big]",
             "average risk over the prior"),
            (r"= \mathbb{E}_X\big[\,\mathbb{E}[L(\theta, \delta(X)) \mid X]\,\big]",
             "Fubini: swap the order"),
            (r"\delta^\pi(x) = \operatorname*{arg\,min}_a\ \mathbb{E}[L(\theta, a) \mid X = x]",
             r"minimise inside, at each $x$"),
        ]
        rows = []
        for tex, cap in steps:
            line = kit.formula(tex, size=th.SIZE_MATH_SMALL - 4)
            tag = kit.prose(cap, size=th.SIZE_LABEL, color=self.color, width=None)
            tag.next_to(line, DOWN, buff=0.06).align_to(line, RIGHT)
            rows.append(VGroup(line, tag))
        stack = VGroup(*rows).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        table_rows = [["squared error", "posterior mean"], ["absolute error", "posterior median"],
                      ["0-1 loss", "posterior mode"]]
        tab = kit.table(table_rows, header=["loss", "Bayes estimator"], align=["l", "l"], size=th.SIZE_SMALL)
        col = VGroup(stack, tab).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Fix a prior and a loss. "
            "The Bayes risk of an estimator is its risk averaged over the prior. "
            "Fubini's theorem swaps the order of integration, so the Bayes risk is also the average, over the "
            "data, of the posterior expected loss. "
            "To minimise an average of non-negative pieces, minimise each piece. "
            "So the Bayes estimator is defined pointwise: at each x, report the action with the smallest "
            "posterior expected loss. "
            "Squared error gives the posterior mean, absolute error the median, and zero-one loss the mode. "
            "That is one theorem specialised three ways, not three separate facts."
        ) as t:
            t.wait_until("The Bayes risk of")
            self.play(FadeIn(rows[0]), run_time=1.2)
            t.wait_until("Fubini's theorem")
            self.play(FadeIn(rows[1]), run_time=1.2)
            t.wait_until("So the Bayes estimator")
            self.play(FadeIn(rows[2]), run_time=1.2)
            t.wait_until("Squared error gives")
            self.play(FadeIn(tab), run_time=0.9)

    def admissibility(self):
        self.slide("admissibility", "Admissibility: never beaten everywhere",
                   book_section="s-admissibility-and-the-uniqueness-argument")
        ax = framed_axes([-3, 3, 1], [0, 2.6, 0.5], 7.2, 3.9, x_numbers=[-3, -2, -1, 0, 1, 2, 3],
                         y_numbers=[0, 1, 2], x_label=r"\theta", y_label=r"R(\theta, \delta)")
        xs = np.linspace(-3, 3, 200)
        r_x = polyline(ax, xs, np.ones_like(xs), self.color, stroke=4)
        r_shift = polyline(ax, xs, 1.25 * np.ones_like(xs), th.BAD, stroke=4)
        r_half = polyline(ax, xs, np.minimum(0.25 + 0.25 * xs ** 2, 2.6), self.colors[1], stroke=4)
        tags = VGroup(
            kit.math_label(r"X", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(3, 1), RIGHT, 0.1),
            kit.math_label(r"X + 0.5", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(3, 1.25), RIGHT, 0.1),
            kit.math_label(r"X/2", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax.c2p(3, 2.5), RIGHT, 0.1),
        )
        plot = VGroup(ax, r_x, r_shift, r_half, tags)
        defn = kit.prose(r"$\delta$ is \textbf{admissible} if no $\delta'$ has $R(\theta, \delta') \le R(\theta, \delta)$ "
                         r"for all $\theta$, strictly for some.", size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
        n1 = kit.prose(r"$X + 0.5$ is beaten by $X$ everywhere: inadmissible.", size=th.SIZE_SMALL, color=th.BAD,
                       width=4.6)
        n2 = kit.prose(r"$X$ and $X/2$ cross: neither dominates the other.", size=th.SIZE_SMALL, color=th.INK_2,
                       width=4.6)
        cap = kit.prose(r"$X \sim N(\theta, 1)$, squared error", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        side = VGroup(defn, n1, n2, cap).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "An estimator is admissible if no other estimator is at least as good at every θ and strictly better "
            "at some θ. "
            "It is a minimal requirement. "
            "Take one normal observation with unit variance, under squared error. "
            "Reporting X has constant risk 1. "
            "Reporting X plus a half has constant risk 1.25, so X beats it everywhere, and it is inadmissible. "
            "Reporting half of X has risk a quarter plus a quarter θ squared. "
            "It is better than X near zero and worse far away, so neither dominates the other."
        ) as t:
            self.play(FadeIn(defn), run_time=0.8)
            t.wait_until("Take one normal")
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            t.wait_until("Reporting X has")
            self.play(Create(r_x), FadeIn(tags[0]), run_time=0.8)
            t.wait_until("Reporting X plus")
            self.play(Create(r_shift), FadeIn(tags[1]), FadeIn(n1), run_time=1.0)
            t.wait_until("Reporting half")
            self.play(Create(r_half), FadeIn(tags[2]), run_time=1.0)
            t.wait_until("It is better than")
            self.play(FadeIn(n2), run_time=0.6)

    def uniqueness(self):
        self.slide("uniqueness", "A unique Bayes rule is admissible",
                   book_section="s-admissibility-and-the-uniqueness-argument")
        thm = kit.callout("theorem", r"If $\delta^\pi$ is the unique Bayes estimator for a prior $\pi$, then "
                          r"$\delta^\pi$ is admissible.", self.tier, width=12.4, size=th.SIZE_SMALL)
        d = kit.Derivation(
            [
                r"R(\theta, \delta') \le R(\theta, \delta^\pi)\ \ \forall\theta &\implies r(\pi, \delta') \le r(\pi, \delta^\pi)",
                r"&\implies \delta' \text{ is also Bayes for } \pi",
                r"&\implies \delta' = \delta^\pi \ \ \text{(uniqueness)}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        ex = kit.prose(r"Example: under the prior $N(0, 1)$, the posterior mean is $X/2$, the unique Bayes rule. So "
                       r"$X/2$ is admissible. Its Bayes risk is $0.5$, against $1$ for $X$.", size=th.SIZE_SMALL,
                       color=th.INK_2, width=12.4)
        cc = kit.callout("result", r"Every admissible estimator is a Bayes estimator, or a limit of Bayes estimators, "
                         r"for some (possibly improper) prior.", self.tier, title="Complete class theorem (Wald)",
                         width=12.4, size=th.SIZE_SMALL)
        col = VGroup(thm, d, ex, cc).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        d.shift(RIGHT * 0.4)
        self.place(col)
        with self.narrate(
            "The bridge between the two philosophies is a short argument. "
            "Suppose some estimator is never worse than the unique Bayes rule. "
            "Averaging over the prior, its Bayes risk is no larger, so it is also a Bayes rule. "
            "By uniqueness it equals the Bayes rule, so it cannot be strictly better anywhere. "
            "For the normal example, half of X is the unique Bayes rule for a standard normal prior, so it is "
            "admissible. "
            "The converse direction is Wald's complete class theorem: every admissible estimator is a Bayes "
            "estimator, or a limit of them. "
            "So the search for good frequentist estimators can be restricted to Bayes estimators, even by someone "
            "who does not believe in the prior."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Averaging over")
            self.play(d.show(0), run_time=1.0)
            self.play(d.show(1), run_time=0.8)
            t.wait_until("By uniqueness")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("For the normal example")
            self.play(FadeIn(ex), run_time=0.7)
            t.wait_until("The converse direction")
            self.play(FadeIn(cc, shift=UP * 0.1), run_time=0.8)

    def stein_setup(self):
        self.slide("stein", "The Stein phenomenon", book_section="s-the-stein-phenomenon")
        r = kit.rng(1721)
        theta = r.normal(0, 1, P)
        x = theta + r.normal(0, 1, P)
        shrink = 1 - (P - 2) / np.sum(x ** 2)
        js = shrink * x
        f = kit.formula(r"\delta_{JS}(X) = \left(1 - \frac{p-2}{\lVert X\rVert^2}\right)X", size=th.SIZE_MATH_SMALL)
        setup = kit.prose(r"$X \sim N_p(\theta, I)$: $p$ problems at once. The MLE $X$ has risk $p$.",
                          size=th.SIZE_SMALL, color=th.INK_2, width=None)
        top = VGroup(setup, f).arrange(RIGHT, buff=0.7)
        ax = kit.axes([-4.5, 3, 1], [0, P + 0.5, 1], width=9.4, height=3.9, show_y_axis=False,
                      x_numbers=[-4, -3, -2, -1, 0, 1, 2, 3])
        zero = DashedLine(ax.c2p(0, 0), ax.c2p(0, P + 0.5), color=th.INK_4, stroke_width=1.8)
        rows = [i + 0.75 for i in range(P)]
        truths = VGroup(*[Line(ax.c2p(t_, y) + DOWN * 0.13, ax.c2p(t_, y) + UP * 0.13, color=th.INK, stroke_width=4)
                          for t_, y in zip(theta, rows)])
        xs = VGroup(*[Dot(ax.c2p(v, y), radius=0.08, color=self.colors[1]) for v, y in zip(x, rows)])
        jss = VGroup(*[Dot(ax.c2p(v, y), radius=0.08, color=self.color) for v, y in zip(js, rows)])
        key = kit.legend([(r"\theta_i", th.INK), (r"X_i", self.colors[1]), (r"\delta_{JS}", self.color)])
        plot = VGroup(ax, zero, truths, xs)
        res = VGroup(
            kit.prose(rf"$\sum (X_i - \theta_i)^2 = {np.sum((x - theta) ** 2):.1f}$", size=th.SIZE_SMALL,
                      color=self.colors[1], width=None),
            kit.prose(rf"$\sum (\delta_i - \theta_i)^2 = {np.sum((js - theta) ** 2):.1f}$", size=th.SIZE_SMALL,
                      color=self.color, width=None),
            kit.prose(rf"factor ${shrink:.2f}$", size=th.SIZE_LABEL, color=th.INK_3, width=None),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        side = VGroup(key, res).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.4)
        col = VGroup(top, row).arrange(DOWN, buff=0.4)
        self.place(col)
        for d_, v, y in zip(jss, js, rows):
            d_.move_to(ax.c2p(v, y))
        with self.narrate(
            "Take a single observation of a p-dimensional normal mean with identity covariance: p separate "
            "estimation problems bundled together. "
            "The maximum likelihood estimate is X itself, unbiased, with risk p. "
            "James and Stein showed that for p at least 3, this estimator does better at every θ. "
            "It shrinks every coordinate towards zero by the same factor, estimated from the length of X. "
            "Here are ten true means, and one noisy observation of each. "
            "The factor here is about three quarters. "
            "The total squared error falls from about 13 to about 6."
        ) as t:
            self.play(FadeIn(setup), run_time=0.7)
            t.wait_until("James and Stein")
            self.play(Write(f), run_time=1.4)
            t.wait_until("Here are ten")
            self.play(Create(ax), Create(zero), LaggedStart(*[FadeIn(m) for m in truths], lag_ratio=0.1),
                      FadeIn(key[0]), run_time=1.2)
            self.play(LaggedStart(*[FadeIn(m, scale=0.5) for m in xs], lag_ratio=0.1), FadeIn(key[1]),
                      FadeIn(res[0]), run_time=1.2)
            t.wait_until("The factor here")
            self.play(*[TransformFromCopy(a, b) for a, b in zip(xs, jss)], FadeIn(key[2]), FadeIn(res[2]),
                      run_time=1.6)
            t.wait_until("The total squared")
            self.play(FadeIn(res[1]), run_time=0.7)

    def stein_risk(self):
        self.slide("stein-risk", "Lower risk at every θ", book_section="s-the-stein-phenomenon")
        norms = np.linspace(0, 12, 121)
        risk = np.array([js_risk(P, v) for v in norms])
        ax = kit.axes([0, 12, 1], [0, 11, 1], width=8.4, height=4.2, x_numbers=[0, 2, 4, 6, 8, 10, 12],
                      y_numbers=[0, 2, 4, 6, 8, 10], x_label=r"\lVert\theta\rVert", y_label="risk")
        mle = Line(ax.c2p(0, P), ax.c2p(12, P), color=self.colors[1], stroke_width=4)
        js = polyline(ax, norms, risk, self.color, stroke=4)
        m_tag = kit.math_label(r"X:\ p = 10", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax.c2p(12, P), UP, 0.1
                                                                                                ).align_to(ax.c2p(12, 0), RIGHT)
        j_tag = kit.math_label(r"\delta_{JS}", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(5, js_risk(P, 5)), DR,
                                                                                             0.1)
        zero_tag = kit.math_label(r"2", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(0, 2), RIGHT, 0.15)
        plot = VGroup(ax, mle, js, m_tag, j_tag, zero_tag)
        notes = kit.bullets(
            [
                r"Exact risk, $p = 10$: $2$ at $\theta = 0$, rising towards $10$ but never reaching it.",
                r"The gain is a frequentist fact, for every fixed $\theta$.",
                r"Each coordinate takes a little bias; the pooled variance saving more than pays.",
            ],
            size=th.SIZE_SMALL,
            width=4.0,
        )
        row = VGroup(plot, notes).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Here is the exact risk for p equal to 10, as a function of the distance of θ from the origin. "
            "The maximum likelihood estimator has risk 10 everywhere. "
            "James-Stein has risk 2 at the origin, and rises towards 10 as θ moves away, but never reaches it. "
            "So it is strictly better at every θ, and X is inadmissible. "
            "This is not a statement about averaging over a prior. It holds for every fixed θ."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("The maximum likelihood")
            self.play(Create(mle), FadeIn(m_tag), run_time=0.8)
            t.wait_until("James-Stein has")
            self.play(Create(js), FadeIn(j_tag), FadeIn(zero_tag), FadeIn(notes[0]), run_time=1.8)
            t.wait_until("This is not")
            self.play(FadeIn(notes[1]), FadeIn(notes[2]), run_time=0.8)

    def stein_proof(self):
        self.slide("stein-proof", "Why three dimensions: Stein's identity", book_section="s-the-stein-phenomenon")
        ident = kit.formula(r"\mathbb{E}[(X-\theta)^\top g(X)] = \mathbb{E}[\nabla\cdot g(X)]", size=th.SIZE_MATH_SMALL,
                            color=self.color)
        d = kit.Derivation(
            [
                r"g(x) &= -(p-2)\,x/\lVert x\rVert^2, \qquad \nabla\cdot g(x) = -(p-2)^2/\lVert x\rVert^2",
                r"\mathbb{E}\lVert\delta_{JS}-\theta\rVert^2 &= \mathbb{E}\lVert X-\theta\rVert^2 + 2\,\mathbb{E}[(X-\theta)^\top g] + \mathbb{E}\lVert g\rVert^2",
                r"&= p - (p-2)^2\,\mathbb{E}\big[1/\lVert X\rVert^2\big]",
            ],
            size=th.SIZE_MATH_SMALL - 2,
        )
        conds = kit.bullets(
            [
                r"$\nabla\cdot(x/\lVert x\rVert^2) = (p-2)/\lVert x\rVert^2$ has the sign that lowers risk only for $p > 2$.",
                r"$\mathbb{E}[1/\lVert X\rVert^2]$ is finite only for $p > 2$: $1/\lVert x\rVert^2$ is not integrable "
                r"near $0$ in one or two dimensions.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
        )
        col = VGroup(ident, d, conds).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ident.shift(RIGHT * 0.3)
        self.place(col)
        with self.narrate(
            "The proof turns on Stein's identity: for a smooth enough g, the expected inner product of X minus θ "
            "with g of X equals the expected divergence of g. "
            "Write James-Stein as X plus g, with g equal to minus p minus 2 times x over its squared length. "
            "Its divergence is minus p minus 2 squared, over the squared length of x. "
            "Expand the risk, and apply the identity to the cross term. "
            "The risk is p, minus p minus 2 squared, times the expected reciprocal of the squared length. "
            "Two conditions both collapse to p greater than 2. "
            "The divergence has the useful sign only then, and the expectation is finite only then."
        ) as t:
            self.play(Write(ident), run_time=1.4)
            t.wait_until("Write James-Stein")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Expand the risk")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("The risk is p")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Two conditions")
            self.play(FadeIn(conds[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("The divergence has")
            self.play(FadeIn(conds[1], shift=RIGHT * 0.15), run_time=0.7)

    def empirical_bayes(self):
        self.slide("empirical-bayes", "Why shrinkage pays: empirical Bayes", book_section="s-the-stein-phenomenon")
        d = kit.Derivation(
            [
                r"\theta_i \sim N(0, \tau^2) &\implies \mathbb{E}[\theta_i \mid X] = \left(1 - \tfrac{1}{\tau^2+1}\right) X_i",
                r"X \sim N(0, (\tau^2+1)I) &\implies \lVert X\rVert^2/(\tau^2+1) \sim \chi^2_p",
                r"\mathbb{E}[1/\chi^2_p] = \tfrac{1}{p-2} &\implies \mathbb{E}\left[\tfrac{p-2}{\lVert X\rVert^2}\right] = \tfrac{1}{\tau^2+1}",
                r"\text{plug in} &\implies \left(1 - \tfrac{p-2}{\lVert X\rVert^2}\right)X = \delta_{JS}(X)",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.4,
        )
        foot = kit.prose(r"\textbf{Empirical Bayes}: estimate the prior's hyperparameters from the marginal "
                         r"distribution of the data, then apply that prior's Bayes rule. The same move drives the "
                         r"two-group model behind the false discovery rate.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=12.4)
        col = VGroup(d, foot).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Why does shrinkage pay? "
            "Imagine each θ i drawn from a normal with mean zero and variance τ². "
            "Then the Bayes posterior mean shrinks X i by the factor τ² over τ² plus 1. "
            "Marginally, X is normal with variance τ² plus 1 in every coordinate, so its squared length, scaled, "
            "is chi-square with p degrees of freedom. "
            "The reciprocal of a chi-square has mean one over p minus 2, so p minus 2 over the squared length of X "
            "is an unbiased estimate of one over τ² plus 1. "
            "Plug that in, and you recover James-Stein exactly, without assuming the prior is true. "
            "Pooling the coordinates to estimate one shared factor trades a little bias for a variance reduction "
            "that, from three dimensions on, more than pays for itself."
        ) as t:
            t.wait_until("Imagine each")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Marginally")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("The reciprocal")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("Plug that in")
            self.play(d.show(3), run_time=1.2)
            t.wait_until("Pooling the")
            self.play(FadeIn(foot), run_time=0.8)

    def bvm(self):
        self.slide("bernstein-von-mises", "Bernstein-von Mises: the prior washes out",
                   book_section="s-bernstein-von-mises")
        thm = kit.callout(
            "theorem",
            r"In a regular parametric model, with prior density positive and continuous at $\theta_0$, the posterior "
            r"of $\sqrt n(\theta - \hat\theta_n)$ tends to $N(0, I(\theta_0)^{-1})$ in total variation.",
            self.tier,
            title="Bernstein-von Mises (informal)",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        ns, tvs = [10, 50, 500], [0.084, 0.035, 0.011]
        panels = VGroup()
        for n, tv in zip(ns, tvs):
            x = int(0.3 * n)
            sd = np.sqrt(0.21 / n)
            lo, hi = 0.3 - 4.2 * sd, 0.3 + 4.2 * sd
            peak = max(stats.beta.pdf(0.3, 1 + x, 1 + n - x), stats.norm.pdf(0, 0, sd)) * 1.15
            ax = kit.axes([lo, hi, (hi - lo) / 4], [0, peak, peak / 4], width=3.7, height=2.2, show_y_axis=False)
            post = kit.density(ax, lambda v, x=x, n=n: stats.beta.pdf(v, 1 + x, 1 + n - x) if 0 < v < 1 else 0.0,
                               color=self.color, fill_opacity=0.15)
            norm = ax.plot(lambda v, sd=sd: stats.norm.pdf(v, 0.3, sd), x_range=[lo, hi, (hi - lo) / 200],
                           color=th.INK, stroke_width=2.5)
            norm = DashedVMobject(norm, num_dashes=40)
            head = kit.prose(rf"$n = {n}$: TV $= {tv:.3f}$", size=th.SIZE_LABEL, color=th.INK_2, width=None)
            head.next_to(ax, UP, buff=0.15)
            panels.add(VGroup(head, ax, post, norm))
        panels.arrange(RIGHT, buff=0.45, aligned_edge=DOWN)
        key = kit.legend([(r"\text{posterior, uniform prior, } \hat\theta = 0.3", self.color),
                          (r"N(\hat\theta,\ \hat\theta(1-\hat\theta)/n)", th.INK)], size=th.SIZE_LABEL - 2)
        foot = kit.prose(r"So credible and confidence intervals report the same set, asymptotically, in regular models.",
                         size=th.SIZE_SMALL, color=self.color, width=None)
        col = VGroup(thm, panels, key, foot).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "The Bernstein-von Mises theorem says that in a regular parametric model, the posterior looks normal "
            "for large n, centred on the maximum likelihood estimate, with the inverse Fisher information as its "
            "variance. "
            "The prior only has to put positive, continuous density at the truth, which is why it disappears from "
            "the limit. "
            "Here is a binomial proportion with a uniform prior and 30 percent successes. "
            "At n equal to 10, the posterior and its normal approximation differ by about 0.08 in total variation. "
            "At 50, about 0.035, and at 500, about 0.01. "
            "The step that carries the proof is a Laplace approximation around the mode. "
            "The consequence: credible and confidence intervals agree for large n, in the regular case."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Here is a binomial")
            self.play(FadeIn(key), run_time=0.5)
            t.wait_until("At n equal to 10")
            self.play(FadeIn(panels[0]), run_time=0.9)
            t.wait_until("At 50")
            self.play(FadeIn(panels[1]), run_time=0.7)
            self.play(FadeIn(panels[2]), run_time=0.7)
            t.wait_until("The consequence")
            self.play(FadeIn(foot), run_time=0.7)

    def jeffreys(self):
        self.slide("jeffreys", "Jeffreys' prior: invariant by construction",
                   book_section="s-objective-priors-and-jeffreys-prior")
        f = kit.formula(r"\pi_J(\theta) \propto \sqrt{\det I(\theta)}", color=self.color)
        d = kit.Derivation(
            [
                r"\phi = h(\theta): \quad I(\phi) &= I(\theta)\left(\tfrac{d\theta}{d\phi}\right)^2",
                r"\sqrt{I(\phi)} &= \sqrt{I(\theta)}\,\left|\tfrac{d\theta}{d\phi}\right|",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        why = kit.prose(r"That Jacobian is exactly how a density transforms, so no parameterisation is privileged.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=5.6)
        ref = kit.prose(r"Reference priors (Bernardo; Berger and Sun) extend this to nuisance parameters, and agree "
                        r"with Jeffreys for one parameter.", size=th.SIZE_SMALL, color=th.INK_3, width=5.6)
        left = VGroup(f, d, why, ref).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        ax = kit.axes([0, 1, 0.1], [0, 3.2, 1], width=5.4, height=3.0, show_y_axis=False,
                      x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0], decimals=1, x_label=r"\theta")
        dens = kit.density(ax, lambda v: stats.beta.pdf(v, 0.5, 0.5), x_range=[0.012, 0.988], color=self.color,
                           fill_opacity=0.15)
        cap = kit.prose(r"Binomial: $I(\theta) = 1/\{\theta(1-\theta)\}$ per trial, so $\pi_J$ is "
                        r"$\text{Beta}(\tfrac12, \tfrac12)$.", size=th.SIZE_LABEL, color=th.INK_3, width=5.4)
        right = VGroup(VGroup(ax, dens), cap).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "An objective prior tries to let the data dominate without injecting one analyst's belief. "
            "Jeffreys' prior is proportional to the square root of the determinant of the Fisher information. "
            "Its virtue is invariance. "
            "Reparameterise smoothly, and the information picks up the square of the Jacobian. "
            "So its square root picks up the Jacobian itself, which is exactly how a density transforms. "
            "For a binomial proportion, Jeffreys' prior is beta a half, a half, which leans towards the ends. "
            "Reference priors generalise the idea to models with nuisance parameters."
        ) as t:
            t.wait_until("Jeffreys' prior is proportional")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Reparameterise")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("So its square root")
            self.play(d.show(1), FadeIn(why), run_time=1.0)
            t.wait_until("For a binomial")
            self.play(Create(ax), FadeIn(dens), FadeIn(cap), run_time=1.2)
            t.wait_until("Reference priors")
            self.play(FadeIn(ref), run_time=0.7)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Objective is not good under squared error.} Jeffreys' prior for $N_p(\theta, I)$ is flat; its "
                r"Bayes rule is $X$, inadmissible for $p \ge 3$.",
                r"\textbf{Bernstein-von Mises needs regularity.} In nonparametric models a consistent posterior can "
                r"still give credible intervals with the wrong coverage.",
                r"\textbf{Uniqueness does real work.} A non-unique Bayes rule can tie on average yet be beaten at some "
                r"$\theta$.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.4,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Three conditions bite. "
            "First, objective does not mean good under squared error. "
            "Jeffreys' prior for a p-dimensional normal mean is flat, so its Bayes rule is X itself, the very "
            "estimator Stein showed is inadmissible from three dimensions on. "
            "Second, Bernstein-von Mises needs regularity that infinite-dimensional models lack. "
            "A posterior can be consistent and still give credible intervals with the wrong frequentist coverage. "
            "Third, uniqueness is doing real work in the admissibility theorem. "
            "A Bayes rule that is not unique can tie another on average, and still lose at some θ."
        ) as t:
            for i, cue in enumerate(["First, objective", "Second, Bernstein", "Third, uniqueness"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
