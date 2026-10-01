"""Chapter 13, postgraduate tier: loss, risk, Bayes and minimax, admissibility, superefficiency.

Teaches from content/chapters/13-what-makes-an-estimator-good/postgrad.md.
Numbers (checked with numpy/scipy):

- Risk pictures use one observation X ~ N(theta, 1) (equivalently X-bar with
  sigma^2/n = 1) under squared error. Linear rules aX have risk
  a^2 + (1 - a)^2 theta^2: X has 1; the constant 0 has theta^2; X/2 has
  0.25 + 0.25 theta^2; 1.2X has 1.44 + 0.04 theta^2 > 1, so X dominates it.
- Bayes risk under the prior N(0, tau^2): a^2 + (1 - a)^2 tau^2, minimised
  by a = tau^2/(1 + tau^2). With tau = 1: X/2, Bayes risk 0.5 (X has 1).
  Worst case: sup over theta is 1 for X and infinite for every a < 1.
- James-Stein in p = 5 dimensions, X ~ N(theta, I_5), shrinking to 0 by
  (1 - 3/|X|^2): risk 5 - 9 E[1/chi^2_5(|theta|^2)] = 2.00, 2.52, 3.47,
  4.48, 4.86 at |theta| = 0, 1, 2, 4, 8 (Poisson-mixture formula; a 10^6
  draw simulation at |theta| = 1 gives 2.515). X has risk 5 everywhere.
- Least favourable prior example (binomial, n = 16, squared error): the
  Bayes rule under Beta(2, 2), (X + 2)/20, has constant risk
  n/(4(n + sqrt n)^2) = 0.01; X/n has risk p(1 - p)/16, maximum 0.0156.
- Hodges: theta-hat = X-bar if |X-bar| > n^(-1/4), else 0, with
  X-bar ~ N(theta, 1/n). Exact n * MSE at theta = 0: 0.17 (n = 25), 0.019
  (n = 100), 0.0002 (n = 400); its maximum over theta: 3.0 at 0.47,
  5.6 at 0.30, 11.4 at 0.20. A 10^6 draw check at n = 100, theta = 0.25
  gives 5.13 against 5.13 exact. X-bar has n * MSE = 1 everywhere.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


def hodges_nmse(theta, n):
    a, s = n ** -0.25, 1 / np.sqrt(n)
    lo, hi = (-a - theta) / s, (a - theta) / s

    def ez2(u):
        return stats.norm.cdf(u) - u * stats.norm.pdf(u)

    out = s * s * (1 - (ez2(hi) - ez2(lo)))
    pin = stats.norm.cdf(hi) - stats.norm.cdf(lo)
    return n * (out + theta ** 2 * pin)


def js_risk(norm, p=5):
    k = np.arange(0, 400)
    w = stats.poisson.pmf(k, norm ** 2 / 2)
    return float(p - (p - 2) ** 2 * np.sum(w / (p + 2 * k - 2)))


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "What makes an estimator good, as decision theory. "
                "You have several recipes for guessing a parameter. Which do you use?"
            )
        )
        self.already()
        self.loss_and_risk()
        self.risks_cross()
        self.two_escapes()
        self.bayes_minimax()
        self.admissibility()
        self.james_stein()
        self.least_favourable()
        self.asymptotic_efficiency()
        self.hodges()
        self.consistency_bites()
        self.closing_slide(
            [
                r"Risk $R(\theta, \hat\theta) = \mathbb{E}_\theta L(\theta, \hat\theta)$ is a function, and risks cross.",
                r"Restrict the class (unbiased, equivariant) or summarise the risk (Bayes, minimax).",
                r"$\bar X$ is inadmissible for a normal mean vector once $p \ge 3$.",
                r"Efficiency must hold uniformly, or Hodges breaks it.",
            ],
            narration=(
                "Here is what to keep. Risk is the expected loss, it is a function of θ, and the risk functions "
                "of different estimators usually cross. "
                "So best needs a definition: restrict the class of estimators, or summarise the risk by an "
                "average or a worst case. "
                "Admissibility is a weak requirement, and even the sample mean fails it for a normal mean vector "
                "in three or more dimensions. "
                "And efficiency has to be stated uniformly over θ, or Hodges' estimator appears to beat it. "
                "The next chapter defines Fisher information and the bound behind efficiency."
            ),
            stepping_up=(
                "The research lecture asks how well any estimator can do over a whole class of models, through "
                "minimax rates and lower bounds."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def already(self):
        self.slide("one-choice", "Squared error is one choice", book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"$\operatorname{MSE}(\hat\theta) = \operatorname{Var}(\hat\theta) + \operatorname{Bias}(\hat\theta)^2$ "
            r"under squared error, and both terms are functions of $\theta$, not single numbers. Consistency: "
            r"$\hat\theta_n \xrightarrow{p} \theta$.",
            self.tier,
            title="Already known",
            width=12.6,
            size=th.SIZE_SMALL,
        )
        q = kit.bullets(
            [
                r"Absolute error, or a loss that punishes overestimates more, ranks the same estimators differently.",
                r"Risk functions of different estimators almost always cross.",
                r"So ``the best estimator'' is not well posed until you say what best means.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
            marker_color=self.color,
            buff=0.3,
        )
        col = VGroup(known, q).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The undergraduate tier ranked estimators by mean squared error. "
            "That number is not neutral. "
            "It is one choice of how to penalise an error, and its two parts are functions of θ, not single "
            "numbers. "
            "A different loss, such as absolute error, can rank the same estimators differently. "
            "Worse, the risk functions of competing estimators almost always cross. "
            "So the best estimator is not a well-posed question until you say what best means."
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=0.9)
            for i, cue in enumerate(["A different loss", "Worse, the risk", "So the best"]):
                t.wait_until(cue)
                self.play(FadeIn(q[i], shift=RIGHT * 0.15), run_time=0.6)

    def loss_and_risk(self):
        self.slide("loss-and-risk", "Loss, and the risk function", book_section="s-the-decision-theoretic-frame")
        ax = kit.axes([-2, 2, 1], [0, 4, 1], width=5.6, height=3.4, y_numbers=[0, 1, 2, 3, 4])
        ax.add(kit.math_label(r"a - \theta", size=th.SIZE_LABEL).next_to(ax.c2p(2, 0), DOWN, buff=0.2))
        for v in (-2, -1, 1, 2):
            ax.add(kit.math_label(str(v), size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, 0.15))
        sq = ax.plot(lambda e: e * e, x_range=[-2, 2], color=self.color, stroke_width=th.STROKE_CURVE)
        ab = ax.plot(lambda e: abs(e), x_range=[-2, 2], color=self.colors[1], stroke_width=3, use_smoothing=False)
        asym = ax.plot(lambda e: 2 * e if e > 0 else -0.5 * e, x_range=[-2, 2], color=self.colors[2], stroke_width=3,
                       use_smoothing=False)
        key = kit.legend([(r"(a-\theta)^2", self.color), (r"|a-\theta|", self.colors[1]),
                          (r"\text{asymmetric}", self.colors[2])])
        key.move_to(ax.c2p(-1.0, 3.2))
        plot = VGroup(ax, sq, ab, asym, key)
        defs = VGroup(
            kit.prose(r"A \textbf{loss} $L(\theta, a) \ge 0$ is the cost of reporting $a$ when the truth is $\theta$.",
                      size=th.SIZE_SMALL, width=5.6),
            kit.formula(r"R(\theta, \hat\theta) = \mathbb{E}_\theta\big[L(\theta, \hat\theta(X))\big]",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"Squared error: $R(\theta, \hat\theta) = \operatorname{MSE}(\hat\theta)$.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=5.6),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, defs).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "A loss function measures the cost of reporting a when the truth is θ. "
            "Squared error is one choice. "
            "Absolute error is another, and an asymmetric loss can charge more for overestimates than for "
            "underestimates. "
            "Given an estimator, its risk function is the expected loss when the data come from P θ. "
            "Under squared error the risk is the mean squared error, so everything at the undergraduate tier is "
            "a special case. "
            "The risk is a function of θ, and that is where the trouble starts."
        ) as t:
            self.play(FadeIn(defs[0]), Create(ax), run_time=0.9)
            t.wait_until("Squared error is one")
            self.play(Create(sq), FadeIn(key[0]), run_time=0.8)
            t.wait_until("Absolute error is")
            self.play(Create(ab), FadeIn(key[1]), run_time=0.7)
            self.play(Create(asym), FadeIn(key[2]), run_time=0.7)
            t.wait_until("Given an estimator")
            self.play(Write(defs[1]), run_time=1.2)
            t.wait_until("Under squared error")
            self.play(FadeIn(defs[2]), run_time=0.6)

    def _risk_axes(self, width=6.8, height=3.4, ymax=3.0):
        ax = kit.axes([-3, 3, 1], [0, ymax, 1], width=width, height=height, x_numbers=[-3, -2, -1, 0, 1, 2, 3],
                      y_numbers=list(range(0, int(ymax) + 1)))
        ax.add(kit.math_label(r"\theta", size=th.SIZE_LABEL).next_to(ax.c2p(3, 0), DOWN, buff=0.55))
        return ax

    def risks_cross(self):
        self.slide("risks-cross", "Risk functions cross", book_section="s-the-decision-theoretic-frame")
        ax = self._risk_axes()
        clip = lambda f: (lambda th_: min(f(th_), 3.0))
        r_x = ax.plot(lambda t_: 1.0, x_range=[-3, 3], color=self.color, stroke_width=th.STROKE_CURVE)
        r_c = ax.plot(clip(lambda t_: t_ ** 2), x_range=[-3, 3], color=th.BAD, stroke_width=3)
        r_h = ax.plot(clip(lambda t_: 0.25 + 0.25 * t_ ** 2), x_range=[-3, 3], color=self.colors[1], stroke_width=3)
        key = kit.legend([(r"\hat\theta = X:\ 1", self.color), (r"\hat\theta \equiv 0:\ \theta^2", th.BAD),
                          (r"\hat\theta = X/2:\ \tfrac14 + \tfrac14\theta^2", self.colors[1])])
        cap = kit.prose(r"$X \sim N(\theta, 1)$, squared error", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        cap.next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        plot = VGroup(ax, r_x, r_c, r_h, cap)
        side = VGroup(
            key,
            kit.prose(r"The constant has zero risk at $\theta = 0$ and unbounded risk elsewhere. No rule wins at "
                      r"every $\theta$.", size=th.SIZE_SMALL, color=th.INK_2, width=4.8),
        ).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Here is the trouble, for a single normal observation with variance one. "
            "The observation itself has risk one at every θ. "
            "The constant estimator that always reports zero has risk θ²: zero at θ equal to zero, unbounded "
            "elsewhere. "
            "Halving the observation gives a quarter plus a quarter θ²: better near zero, worse far away. "
            "Neither dominates the others across the whole parameter space. "
            "An estimator tuned to do well near one value typically pays for it elsewhere."
        ) as t:
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            t.wait_until("The observation itself")
            self.play(Create(r_x), FadeIn(key[0]), run_time=0.8)
            t.wait_until("The constant estimator")
            self.play(Create(r_c), FadeIn(key[1]), run_time=0.9)
            t.wait_until("Halving the observation")
            self.play(Create(r_h), FadeIn(key[2]), run_time=0.9)
            t.wait_until("Neither dominates")
            self.play(FadeIn(side[1]), run_time=0.7)

    def two_escapes(self):
        self.slide("two-escapes", "Two ways out", book_section="s-restricting-the-class-or-summarising-the-risk")
        a = kit.callout(
            "definition",
            VGroup(
                kit.prose(r"\textbf{Unbiased}: $\mathbb{E}_\theta[\hat\theta] = \theta$ for every $\theta$. Then seek the "
                          r"uniformly minimum variance unbiased estimator.", size=th.SIZE_SMALL, width=5.2),
                kit.prose(r"\textbf{Equivariant} (location): $\hat\theta(x_1 + c, \dots, x_n + c) = "
                          r"\hat\theta(x_1, \dots, x_n) + c$.", size=th.SIZE_SMALL, width=5.2),
            ).arrange(DOWN, buff=0.3, aligned_edge=LEFT),
            self.tier,
            title="Restrict the class",
            width=6.0,
        )
        b = kit.callout(
            "definition",
            VGroup(
                kit.prose(r"\textbf{Bayes}: average the risk over a prior $\pi$.", size=th.SIZE_SMALL, width=5.2),
                kit.formula(r"r(\pi, \hat\theta) = \int_\Theta R(\theta, \hat\theta)\,\pi(d\theta)",
                            size=th.SIZE_MATH_SMALL - 2),
                kit.prose(r"\textbf{Minimax}: minimise the worst case, $\sup_\theta R(\theta, \hat\theta)$.",
                          size=th.SIZE_SMALL, width=5.2),
            ).arrange(DOWN, buff=0.3, aligned_edge=LEFT),
            self.tier,
            title="Summarise the risk",
            width=6.0,
        )
        row = VGroup(a, b).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Because a single best estimator over all of θ rarely exists, there are two standard escapes. "
            "The first restricts the class. "
            "Requiring unbiasedness at every θ rules out the constant estimator, and within the unbiased class "
            "you can look for the one with uniformly smallest variance. "
            "Equivariance is a different restriction: shift the data, and a location estimate must shift with it. "
            "The second escape summarises the risk function as one number. "
            "A Bayes estimator minimises the average risk under a prior. "
            "A minimax estimator minimises the worst-case risk."
        ) as t:
            t.wait_until("The first restricts")
            self.play(FadeIn(a.panel), FadeIn(a[1]), FadeIn(a.tag), run_time=0.7)
            t.wait_until("Requiring unbiasedness")
            self.play(FadeIn(a.content[0]), run_time=0.6)
            t.wait_until("Equivariance is")
            self.play(FadeIn(a.content[1]), run_time=0.6)
            t.wait_until("The second escape")
            self.play(FadeIn(b.panel), FadeIn(b[1]), FadeIn(b.tag), run_time=0.7)
            t.wait_until("A Bayes estimator")
            self.play(FadeIn(b.content[0]), Write(b.content[1]), run_time=1.0)
            t.wait_until("A minimax estimator")
            self.play(FadeIn(b.content[2]), run_time=0.6)

    def bayes_minimax(self):
        self.slide("average-or-worst", "Average risk, or worst-case risk",
                   book_section="s-restricting-the-class-or-summarising-the-risk")
        ax = self._risk_axes(ymax=3.0)
        r_x = ax.plot(lambda t_: 1.0, x_range=[-3, 3], color=self.color, stroke_width=th.STROKE_CURVE)
        r_h = ax.plot(lambda t_: min(0.25 + 0.25 * t_ ** 2, 3.0), x_range=[-3, 3], color=self.colors[1],
                      stroke_width=3)
        prior = ax.plot(lambda t_: 2.2 * stats.norm.pdf(t_), x_range=[-3, 3], color=th.INK_4, stroke_width=2)
        prior_area = ax.get_area(prior, x_range=[-3, 3], color=th.INK_4, opacity=0.12).set_stroke(width=0)
        p_lab = kit.math_label(r"\pi = N(0,1)", size=th.SIZE_LABEL, color=th.INK_3).move_to(ax.c2p(-1.9, 0.55))
        sup_tag = kit.math_label(r"\sup = \infty", size=th.SIZE_LABEL, color=self.colors[1]).next_to(
            ax.c2p(2.9, 3.0), LEFT, buff=0.1)
        plot = VGroup(ax, prior_area, prior, r_x, r_h, p_lab, sup_tag)
        tab = kit.table([[r"$X$", "$1$", "$1$"], [r"$X/2$", "$0.5$", r"$\infty$"]],
                        header=["", "Bayes risk", "worst case"], align=["l", "r", "r"], size=th.SIZE_SMALL)
        notes = VGroup(
            tab,
            kit.prose(r"Under this prior the Bayes rule among $aX$ is $a = \tau^2/(1+\tau^2) = \tfrac12$.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.8),
            kit.prose(r"The two criteria pick different estimators.", size=th.SIZE_SMALL, color=self.color, width=4.8),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, notes).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Here the two summaries disagree. "
            "Put a standard normal prior on θ and average each risk function against it. "
            "The observation has Bayes risk one, and its half has Bayes risk one half. "
            "Among multiples of the observation, the half is in fact the Bayes rule for this prior. "
            "Now look at the worst case instead. "
            "The observation's risk never exceeds one, while the halved rule's risk grows without bound. "
            "Averaging prefers one estimator; guarding against the worst value of θ prefers the other."
        ) as t:
            self.play(Create(ax), Create(r_x), Create(r_h), run_time=1.0)
            t.wait_until("Put a standard")
            self.play(Create(prior), FadeIn(prior_area), FadeIn(p_lab), run_time=0.9)
            t.wait_until("The observation has")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1][:2])),
                      FadeIn(VGroup(*tab.cells[2][:2])), run_time=0.8)
            t.wait_until("Among multiples")
            self.play(FadeIn(notes[1]), run_time=0.6)
            t.wait_until("The observation's risk")
            self.play(FadeIn(tab.cells[1][2]), FadeIn(tab.cells[2][2]), FadeIn(sup_tag), run_time=0.8)
            t.wait_until("Averaging prefers")
            self.play(FadeIn(notes[2]), run_time=0.6)

    def admissibility(self):
        self.slide("admissibility", "Domination and admissibility",
                   book_section="s-admissibility-domination-and-a-limit-on-the-sample-mean")
        defs = VGroup(
            kit.prose(r"$\hat\theta$ \textbf{dominates} $\hat\theta'$ if $R(\theta, \hat\theta) \le R(\theta, \hat\theta')$ "
                      r"for every $\theta$, with strict inequality somewhere.", size=th.SIZE_SMALL, width=5.4),
            kit.prose(r"$\hat\theta$ is \textbf{admissible} if nothing dominates it.", size=th.SIZE_SMALL, width=5.4),
            kit.prose(r"A weak property: it says nothing was found that beats $\hat\theta$ everywhere, not that its "
                      r"risk is small.", size=th.SIZE_SMALL, color=th.INK_3, width=5.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        ax = kit.axes([-3, 3, 1], [0, 2, 0.5], width=6.0, height=3.2, x_numbers=[-3, -2, -1, 0, 1, 2, 3],
                      y_numbers=[0, 1, 2])
        ax.add(kit.math_label(r"\theta", size=th.SIZE_LABEL).next_to(ax.c2p(3, 0), DOWN, buff=0.55))
        r_x = ax.plot(lambda t_: 1.0, x_range=[-3, 3], color=self.color, stroke_width=th.STROKE_CURVE)
        r_b = ax.plot(lambda t_: 1.44 + 0.04 * t_ ** 2, x_range=[-3, 3], color=th.BAD, stroke_width=3)
        gap = ax.get_area(r_b, x_range=[-3, 3], bounded_graph=r_x, color=th.BAD, opacity=0.15).set_stroke(width=0)
        key = kit.legend([(r"X:\ 1", self.color), (r"1.2X:\ 1.44 + 0.04\theta^2", th.BAD)])
        key.move_to(ax.c2p(0, 0.45))
        plot = VGroup(ax, gap, r_x, r_b, key)
        row = VGroup(defs, plot).arrange(RIGHT, buff=0.6)
        foot = kit.prose(r"$X$ dominates $1.2X$, so $1.2X$ is inadmissible. For one normal mean, $\bar X$ itself is "
                         r"admissible under squared error.", size=th.SIZE_SMALL, color=th.INK_2, width=12.4)
        col = VGroup(row, foot).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "One estimator dominates another if its risk is no larger at every θ, and strictly smaller somewhere. "
            "An estimator is admissible if nothing dominates it. "
            "That is a weak property. "
            "It says only that nothing beats the estimator everywhere, not that its risk is small. "
            "Inflating the observation by 20 percent gives a rule whose risk sits above one at every θ, so the "
            "observation dominates it and it is inadmissible. "
            "For a single normal mean, the sample mean itself is admissible under squared error."
        ) as t:
            self.play(FadeIn(defs[0]), run_time=0.8)
            t.wait_until("An estimator is admissible")
            self.play(FadeIn(defs[1]), run_time=0.6)
            t.wait_until("It says only")
            self.play(FadeIn(defs[2]), run_time=0.6)
            t.wait_until("Inflating the")
            self.play(Create(ax), Create(r_x), Create(r_b), FadeIn(key), run_time=1.2)
            self.play(FadeIn(gap), run_time=0.6)
            t.wait_until("For a single normal")
            self.play(FadeIn(foot), run_time=0.7)

    def james_stein(self):
        self.slide("james-stein", "In three or more dimensions, the mean loses",
                   book_section="s-admissibility-domination-and-a-limit-on-the-sample-mean")
        p = 5
        ax = kit.axes([0, 8, 1], [0, 6, 1], width=7.4, height=3.6, x_numbers=[0, 2, 4, 6, 8], y_numbers=[0, 2, 4, 6])
        ax.add(kit.math_label(r"\lVert\theta\rVert", size=th.SIZE_LABEL).next_to(ax.c2p(8, 0), DOWN, buff=0.55))
        r_x = ax.plot(lambda t_: p, x_range=[0, 8], color=th.INK_3, stroke_width=3)
        norms = np.linspace(0, 8, 161)
        r_js = VMobject(color=self.color, stroke_width=th.STROKE_CURVE).set_points_smoothly(
            [ax.c2p(v, js_risk(v, p)) for v in norms])
        gap = Polygon(*[ax.c2p(v, js_risk(v, p)) for v in norms], *[ax.c2p(v, p) for v in norms[::-1]],
                      fill_color=self.color, fill_opacity=0.12, stroke_width=0)
        key = kit.legend([(r"\bar X:\ p = 5", th.INK_3), (r"\text{James-Stein}", self.color)])
        key.move_to(ax.c2p(5.6, 1.4))
        cap = kit.prose(r"$X \sim N(\theta, I_5)$, shrink towards $0$: $\big(1 - \frac{3}{\lVert X\rVert^2}\big)X$",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        cap.next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        plot = VGroup(ax, gap, r_x, r_js, key, cap)
        side = VGroup(
            kit.prose(r"James and Stein (1961): a shrinkage rule has strictly smaller risk than $\bar X$ at "
                      r"\textbf{every} $\theta$ once $p \ge 3$.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"Here: risk $2.00$ at $\theta = 0$, $3.47$ at $\lVert\theta\rVert = 2$, rising towards $5$.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=4.6),
            kit.prose(r"The unbiased, maximum-likelihood $\bar X$ is inadmissible.", size=th.SIZE_SMALL,
                      color=th.BAD, width=4.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "For a normal mean vector the story changes. "
            "James and Stein showed in 1961 that, in three or more dimensions, a shrinkage estimator that pulls "
            "the sample mean towards a common point has strictly smaller risk at every value of the parameter. "
            "Here is five dimensions, shrinking towards zero. "
            "The sample mean has risk 5 everywhere. "
            "The shrinkage rule has risk 2 at the origin, and stays below 5 however far away θ is. "
            "So the natural, unbiased, maximum-likelihood estimator is dominated everywhere. "
            "The research tier returns to this."
        ) as t:
            self.play(FadeIn(side[0]), run_time=0.9)
            t.wait_until("Here is five")
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            t.wait_until("The sample mean has")
            self.play(Create(r_x), FadeIn(key[0]), run_time=0.7)
            t.wait_until("The shrinkage rule")
            self.play(Create(r_js), FadeIn(key[1]), run_time=1.2)
            self.play(FadeIn(gap), FadeIn(side[1]), run_time=0.7)
            t.wait_until("So the natural")
            self.play(FadeIn(side[2]), run_time=0.6)

    def least_favourable(self):
        self.slide("least-favourable", "Minimax through a least favourable prior", book_section="s-minimaxity")
        route = kit.callout(
            "result",
            r"A Bayes estimator for the prior that maximises the Bayes risk, the \textbf{least favourable prior}, is "
            r"typically minimax, with constant risk equal to the minimax value. A search over estimators becomes a "
            r"search over priors.",
            self.tier,
            width=12.4,
            size=th.SIZE_SMALL,
        )
        n = 16
        ax = kit.axes([0, 1, 0.25], [0, 0.018, 0.005], width=6.4, height=2.8, x_numbers=[0, 0.5, 1],
                      decimals=1)
        ax.add(kit.math_label("p", size=th.SIZE_LABEL).next_to(ax.c2p(1, 0), DOWN, buff=0.55))
        mle = ax.plot(lambda q: q * (1 - q) / n, x_range=[0, 1], color=th.INK_3, stroke_width=3)
        flat = ax.plot(lambda q: n / (4 * (n + np.sqrt(n)) ** 2), x_range=[0, 1], color=self.color,
                       stroke_width=th.STROKE_CURVE)
        key = kit.legend([(r"X/n:\ p(1-p)/16", th.INK_3), (r"(X+2)/20:\ 0.01", self.color)])
        key.next_to(ax, RIGHT, buff=0.4).align_to(ax, UP)
        plot = VGroup(ax, mle, flat)
        side = VGroup(
            key,
            kit.prose(r"Binomial, $n = 16$: the Bayes rule for a Beta$(2,2)$ prior has constant risk $0.01$; the "
                      r"worst risk of $X/n$ is $0.0156$.", size=th.SIZE_SMALL, color=th.INK_2, width=4.8),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.4)
        col = VGroup(route, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Minimax estimators are rarely found by computing worst cases directly. "
            "The standard route goes through Bayes estimators. "
            "Find the prior that makes the Bayes risk as large as possible, the least favourable prior. "
            "Its Bayes estimator is typically minimax, with constant risk equal to the minimax value. "
            "A standard example is a binomial proportion with 16 trials. "
            "The Bayes rule for a Beta 2, 2 prior has risk 0.01 at every p. "
            "The sample proportion beats it near the edges, but its worst risk, at a half, is about 0.0156."
        ) as t:
            t.wait_until("The standard route")
            self.play(FadeIn(route, shift=UP * 0.1), run_time=0.9)
            t.wait_until("A standard example")
            self.play(Create(ax), Create(mle), FadeIn(key[0]), run_time=1.0)
            t.wait_until("The Bayes rule for")
            self.play(Create(flat), FadeIn(key[1]), run_time=0.9)
            t.wait_until("The sample proportion")
            self.play(FadeIn(side[1]), run_time=0.7)

    def asymptotic_efficiency(self):
        self.slide("asymptotic-efficiency", "Asymptotic efficiency", book_section="s-asymptotic-efficiency")
        f = kit.formula(r"\sqrt n(\hat\theta_n - \theta) \xrightarrow{d} N\big(0, c(\theta)\big), \qquad "
                        r"\operatorname{Var}(\hat\theta_n) \approx \frac{c(\theta)}{n}", size=th.SIZE_MATH_SMALL)
        box = kit.callout(
            "definition",
            r"Among a suitable class, an estimator with the smallest $c(\theta)$ is \textbf{asymptotically "
            r"efficient}. The smallest possible value comes from a bound tied to the Fisher information "
            r"$I(\theta)$, defined in the next chapter.",
            self.tier,
            width=12.0,
            size=th.SIZE_SMALL,
        )
        warn = kit.prose(r"``Efficient'' and ``consistent'' are not two ends of one question, and a pointwise "
                         r"reading of efficiency breaks.", size=th.SIZE_SMALL, color=th.BAD, width=12.0)
        col = VGroup(f, box, warn).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "As n grows, many reasonable estimators are asymptotically normal, with variance shrinking like a "
            "constant c of θ over n. "
            "The constant depends on the model and on the estimator. "
            "Within a suitable class, the estimator with the smallest constant is called asymptotically "
            "efficient. "
            "The smallest possible constant comes from a bound tied to the Fisher information, which the next "
            "chapter defines. "
            "But efficiency read one θ at a time can mislead, as the next example shows."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("Within a suitable")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.9)
            t.wait_until("But efficiency")
            self.play(FadeIn(warn), run_time=0.6)

    def hodges(self):
        self.slide("hodges", "Hodges' estimator: superefficiency at a price", book_section="s-where-the-conditions-bite")
        defn = kit.formula(r"\hat\theta_n = \begin{cases} \bar X_n & |\bar X_n| > n^{-1/4} \\ 0 & "
                           r"|\bar X_n| \le n^{-1/4} \end{cases}", size=th.SIZE_MATH_SMALL - 2)
        ax = kit.axes([0, 1, 0.25], [0, 12, 2], width=7.2, height=3.6, y_numbers=[0, 2, 4, 6, 8, 10, 12])
        for v, txt in [(0, "0"), (0.5, "0.5"), (1, "1")]:
            ax.add(kit.math_label(txt, size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, 0.16))
        ax.add(kit.math_label(r"\theta", size=th.SIZE_LABEL).next_to(ax.c2p(1, 0), DOWN, buff=0.55))
        base = ax.plot(lambda t_: 1.0, x_range=[0, 1], color=th.INK_3, stroke_width=3)
        grid = np.linspace(0, 1, 801)
        curves = VGroup()
        cols = [self.colors[1], self.colors[2], self.color]
        for m, c in zip((25, 100, 400), cols):
            curves.add(VMobject(color=c, stroke_width=3).set_points_smoothly(
                [ax.c2p(v, hodges_nmse(v, m)) for v in grid]))
        key = kit.legend([(r"\bar X:\ 1", th.INK_3), (r"n = 25", cols[0]), (r"n = 100", cols[1]),
                          (r"n = 400", cols[2])])
        key.move_to(ax.c2p(0.8, 8.5))
        ylab = kit.prose(r"$n \times \operatorname{MSE}$, data $N(\theta, 1)$", size=th.SIZE_LABEL, color=th.INK_3,
                         width=None)
        ylab.next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        plot = VGroup(ax, base, curves, key, ylab)
        side = VGroup(
            defn,
            kit.prose(r"At $\theta = 0$: $n\,\operatorname{MSE} \to 0$, below the usual bound.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.prose(r"Near $0$: peaks of $3.0$, $5.6$, $11.4$, growing with $n$.", size=th.SIZE_SMALL,
                      color=th.BAD, width=4.6),
            kit.prose(r"The fix: state efficiency uniformly over compact sets of $\theta$.", size=th.SIZE_SMALL,
                      color=self.color, width=4.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Hodges built an estimator that shrinks x̄ towards zero, here all the way to zero, whenever x̄ falls "
            "inside a window that narrows as n grows. "
            "Scale the mean squared error by n, so the sample mean scores one everywhere. "
            "At θ equal to zero, Hodges' estimator scores far below one, and the score goes to zero: it appears "
            "to beat the efficiency bound. "
            "The cost appears close to zero, but not at it. "
            "There the scaled risk spikes, to about 3, then 5.6, then 11.4, as n goes from 25 to 400. "
            "The cost does not vanish as n grows; it gets worse. "
            "The resolution is to state efficiency uniformly over compact sets of θ, and Hodges' estimator fails "
            "that version."
        ) as t:
            self.play(Write(defn), run_time=1.2)
            t.wait_until("Scale the mean")
            self.play(Create(ax), FadeIn(ylab), Create(base), FadeIn(key[0]), run_time=0.9)
            t.wait_until("At θ equal")
            self.play(Create(curves[0]), FadeIn(key[1]), FadeIn(side[1]), run_time=1.2)
            t.wait_until("There the scaled")
            self.play(Create(curves[1]), FadeIn(key[2]), run_time=1.0)
            self.play(Create(curves[2]), FadeIn(key[3]), FadeIn(side[2]), run_time=1.0)
            t.wait_until("The resolution")
            self.play(FadeIn(side[3]), run_time=0.6)

    def consistency_bites(self):
        self.slide("consistency-bites", "Consistency bounds a limit, not a sample size",
                   book_section="s-where-the-conditions-bite")
        box = kit.callout(
            "warning",
            r"Consistency is defined as $n \to \infty$, so it puts no bound on the risk at the $n$ you have. A "
            r"consistent estimator can have arbitrarily large risk at every realistic sample size, provided its bad "
            r"behaviour sits on an event whose probability shrinks to $0$ slowly enough.",
            self.tier,
            title="Where the conditions bite",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        ax = kit.axes([0, 1, 0.25], [0, 1, 0.5], width=9.0, height=2.2, show_y_axis=False)
        lim = kit.prose(r"$n \to \infty$: what consistency controls", size=th.SIZE_SMALL, color=self.color, width=None)
        here = kit.prose(r"your $n$: what it does not", size=th.SIZE_SMALL, color=th.BAD, width=None)
        arrow = Arrow(ax.c2p(0.05, 0.5), ax.c2p(0.98, 0.5), buff=0, color=th.INK_3, stroke_width=4)
        tick = Line(ax.c2p(0.2, 0.3), ax.c2p(0.2, 0.7), color=th.BAD, stroke_width=5)
        here.next_to(tick, DOWN, buff=0.15)
        lim.next_to(ax.c2p(0.98, 0.5), UP, buff=0.2).align_to(arrow, RIGHT)
        pic = VGroup(arrow, tick, here, lim)
        foot = kit.prose(r"Saying ``my estimator is consistent'' and stopping there says nothing about the sample "
                         r"on the table.", size=th.SIZE_SMALL, color=th.INK_2, width=12.0)
        col = VGroup(box, pic, foot).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The second place the conditions bite is consistency itself. "
            "Consistency is defined as n goes to infinity, so it places no bound on the risk at the n you actually "
            "have. "
            "You can build a consistent estimator whose risk is arbitrarily large at every realistic sample size, "
            "as long as its bad behaviour sits on an event whose probability shrinks to zero slowly enough. "
            "A statistician who reports that an estimator is consistent, and stops there, has said nothing about "
            "whether it works on the sample at hand."
        ) as t:
            t.wait_until("Consistency is defined")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.9)
            self.play(GrowArrow(arrow), FadeIn(lim), run_time=0.8)
            t.wait_until("You can build")
            self.play(Create(tick), FadeIn(here), run_time=0.7)
            t.wait_until("A statistician")
            self.play(FadeIn(foot), run_time=0.6)
