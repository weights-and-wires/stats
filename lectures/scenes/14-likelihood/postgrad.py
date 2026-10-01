"""Chapter 14, postgraduate tier: the score identity, consistency, asymptotic normality, and failures.

Teaches from content/chapters/14-likelihood/postgrad.md. Numbers (checked
with numpy and scipy):

- Score identity: 5,000 samples of n = 20 from Exponential(rate 2) (seed
  1451). The total score U = n/lambda - sum x has simulated mean 0.03 and
  variance 4.95, against 0 and nI = 20 * (1/4) = 5.
- Consistency: Poisson(3). E[ln X!] = 2.2273, so the population objective
  3 ln lambda - lambda - 2.2273 peaks at lambda = 3 with value -1.931. One
  stream of draws (seed 1452) has x-bar 2.3, 3.1, 3.046 after 10, 100, 1000
  observations. KL(Poisson 3 || Poisson lambda) = 3 ln(3/lambda) - 3 +
  lambda: 0.216 at lambda = 2 and 0.137 at lambda = 4, equal to the gaps in
  the population objective.
- Normality: sqrt(n)(lambda-hat - 1) for Exponential(1), 4,000 samples each:
  n = 10 (seed 1453) has sd 1.20 and skewness 1.35; n = 200 (seed 1454) has
  sd 1.02 and skewness 0.31; the limit is N(0, 1) since I(lambda) = 1.
- Boundary: Uniform(0, 1), n = 50, 4,000 samples (seed 1455): n(1 - X_(n))
  has mean 0.98 against the Exponential(mean 1) limit.
- Neyman-Scott: sigma^2 = 1, pair means drawn N(0, 5^2) (seed 1456).
  sigma-hat^2 = sum (X_i1 - X_i2)^2 / (4n) is 0.340, 0.568, 0.534, 0.497
  after 10, 100, 1000, 10,000 pairs, settling at sigma^2 / 2 = 0.5.
- Misspecification: negative binomial counts with mean 4 and variance 12
  (r = 2, p = 1/3), n = 100, fitted as Poisson; 4,000 samples (seed 1457).
  Model SE sqrt(lambda-hat / n) averages 0.200; sandwich SE sqrt(s^2 / n)
  averages 0.342; true sd of lambda-hat 0.341 (theory sqrt(12/100) = 0.346).
  Nominal 95% intervals cover 75% (model, theory 74%) and 95% (sandwich).
"""

from manim import *
from scipy import special, stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

EXTRA_SAY = [
    ("Kullback-Leibler", "Kullback Libe-ler"),
    ("Neyman-Scott", "Nayman Scott"),
    ("Neyman and Scott", "Nayman and Scott"),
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
    """Axes for a negative-valued curve.

    Manim draws the x-axis line at y = 0, which sits above a negative range.
    These axes run from 0 to `hi - lo` instead; plot with `ll_plot` and place
    points with `at`, which subtract `lo`.
    """
    ax = kit.axes(x_range, [0, hi - lo, step], **kw)
    ax.y0 = lo
    return ax


def at(ax, x: float, y: float):
    return ax.c2p(x, y - ax.y0)


def ll_plot(ax, f, x_range, color, stroke=th.STROKE_CURVE, opacity=1.0):
    """Plots `f` on `ll_axes`, keeping only the stretch that fits the range."""
    lo, hi = x_range
    grid = np.linspace(lo, hi, 600)
    vals = np.array([f(v) for v in grid]) - ax.y0
    idx = np.flatnonzero((vals >= 0) & (vals <= ax.y_range[1]))
    a, b = grid[idx[0]], grid[idx[-1]]
    curve = ax.plot(lambda v: float(np.clip(f(v) - ax.y0, 0, ax.y_range[1])), x_range=[a, b, (b - a) / 300],
                    color=color, stroke_width=stroke)
    curve.set_stroke(opacity=opacity)
    return curve


E_LN_FACT = float((stats.poisson.pmf(np.arange(60), 3) * special.gammaln(np.arange(60) + 1)).sum())


def population(lam):
    return 3 * np.log(lam) - lam - E_LN_FACT


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in EXTRA_SAY):
            say = voiced(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Likelihood, as theorems. Which parameter value makes the data you actually saw least surprising?"
            )
        )
        self.where_it_stops()
        self.score_identity()
        self.score_proof()
        self.score_simulated()
        self.consistency()
        self.kl_gap()
        self.normality()
        self.taylor()
        self.normality_simulated()
        self.boundary()
        self.non_identifiable()
        self.neyman_scott()
        self.misspecification()
        self.closing_slide(
            [
                r"Differentiate $\int f = 1$: $\mathbb{E}[\ell'] = 0$ and $\operatorname{Var}(\ell') = I(\theta)"
                r" = -\mathbb{E}[\ell'']$.",
                r"Consistency: the limit objective peaks at $\theta_0$ because $\operatorname{KL} \ge 0$.",
                r"Normality: Taylor-expand the score; CLT on top, LLN below, Slutsky.",
                r"Boundaries, growing parameter counts, and misspecification each break a different step.",
            ],
            narration=(
                "Here is what to keep. Differentiating the identity that a density integrates to one gives a "
                "score with mean zero and variance equal to the information. "
                "Consistency follows because the limiting objective peaks at the truth, by the non-negativity of "
                "the Kullback-Leibler divergence. "
                "Asymptotic normality follows from a Taylor expansion of the score equation, with the central "
                "limit theorem on top and the law of large numbers below. "
                "Each failure breaks a different step: a boundary, a growing number of parameters, or the wrong "
                "model. "
                "The next chapter notices that the likelihood depends on the data through a few numbers, and "
                "builds a theory on that."
            ),
            stepping_up=(
                r"The research lecture lets the number of parameters grow with $n$, and follows the "
                r"log-likelihood into the cross-entropy loss of language models."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def where_it_stops(self):
        self.slide("where-it-stops", "Where the undergraduate argument stops", book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"For an i.i.d.\ sample, $\hat\theta$ solves $\ell'(\theta) = 0$, and "
            r"$\sqrt n(\hat\theta - \theta) \xrightarrow{d} N\!\left(0, 1/I(\theta)\right)$ "
            r"was asserted under conditions not yet stated.",
            self.tier,
            title="Asserted so far",
            width=12.6,
            size=th.SIZE_SMALL,
        )
        head = kit.label("This lecture proves", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        gaps = kit.bullets(
            [
                r"The score has mean $0$ and variance $I(\theta)$.",
                r"$\hat\theta_n \xrightarrow{p} \theta_0$, by a Kullback-Leibler argument.",
                r"The normal limit, by a Taylor expansion of the score equation.",
                r"Exactly which step fails at a boundary, without identifiability, with growing parameter counts, "
                r"and under misspecification.",
            ],
            size=th.SIZE_BODY,
            width=12.0,
            marker_color=self.color,
        )
        col = VGroup(known, VGroup(head, gaps).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The undergraduate lecture asserted that the maximum likelihood estimator is approximately normal, "
            "with variance one over n times the information, and named the uniform as a case where that breaks. "
            "Nothing was proved. "
            "This lecture proves four things. "
            "The score has mean zero and variance equal to the information. "
            "The estimator is consistent. "
            "It is asymptotically normal. "
            "And each regularity condition earns its place, because removing it breaks one specific step."
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=1.0)
            t.wait_until("This lecture proves")
            self.play(FadeIn(head), run_time=0.5)
            for i, cue in enumerate(["The score has mean", "The estimator is consistent", "It is asymptotically",
                                     "And each regularity"]):
                t.wait_until(cue)
                self.play(FadeIn(gaps[i], shift=RIGHT * 0.15), run_time=0.6)

    def score_identity(self):
        self.slide("score-identity", "The score identity", book_section="s-the-score-identity")
        body = VGroup(
            kit.prose(r"Suppose the support of $f(x;\theta)$ does not depend on $\theta$, and differentiation under "
                      r"the integral sign is justified, for example by dominated convergence with an integrable "
                      r"envelope. For one observation $X \sim f(\cdot;\theta)$,", size=th.SIZE_SMALL, width=11.2),
            kit.formula(r"\mathbb{E}_\theta[\ell'(\theta;X)] = 0, \qquad "
                        r"\operatorname{Var}_\theta(\ell'(\theta;X)) = I(\theta) = -\mathbb{E}_\theta[\ell''(\theta;X)]",
                        size=th.SIZE_MATH_SMALL, color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        body[1].shift(RIGHT * 0.3)
        box = kit.callout("theorem", body, self.tier, title="Theorem (score identity)", width=12.4)
        note = kit.prose(r"The second equality is the \textbf{information equality}: the curvature definition of "
                         r"$I(\theta)$ and the variance of the score agree.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=12.0)
        col = VGroup(box, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Everything starts from one identity you can differentiate as often as you like: a density "
            "integrates to one for every value of θ. "
            "Suppose the support does not move with θ, and you may differentiate under the integral sign. "
            "Dominated convergence with an integrable envelope is the standard way to justify that. "
            "Then the score of one observation has mean zero. "
            "Its variance is the Fisher information, which also equals minus the expected second derivative. "
            "That second equality is the information equality."
        ) as t:
            self.play(FadeIn(box.panel), FadeIn(box[1]), FadeIn(box.tag), run_time=0.8)
            t.wait_until("Suppose the support")
            self.play(FadeIn(body[0]), run_time=1.0)
            t.wait_until("Then the score")
            self.play(Write(body[1]), run_time=1.8)
            t.wait_until("That second equality")
            self.play(FadeIn(note), run_time=0.8)

    def score_proof(self):
        self.slide("score-proof", "Differentiate the identity, twice", book_section="s-the-score-identity")
        d = kit.Derivation(
            [
                r"0 &= \frac{\partial}{\partial\theta}\int f(x;\theta)\,dx = \int \frac{\partial f(x;\theta)}"
                r"{\partial\theta}\,dx",
                r"&= \int \frac{\partial \ln f(x;\theta)}{\partial\theta}\, f(x;\theta)\,dx "
                r"= \mathbb{E}_\theta[\ell'(\theta;X)]",
                r"0 &= \frac{\partial}{\partial\theta}\int \ell'(\theta;x)\, f(x;\theta)\,dx "
                r"= \mathbb{E}_\theta[\ell''] + \mathbb{E}_\theta[(\ell')^2]",
                r"-\mathbb{E}_\theta[\ell''] &= \mathbb{E}_\theta[(\ell')^2] = \operatorname{Var}_\theta(\ell')",
            ],
            size=th.SIZE_MATH_SMALL - 4,
            buff=0.55,
        )
        tags = ["interchange", r"$\partial f/\partial\theta = f\,\partial\ln f/\partial\theta$",
                "product rule on $f\\cdot\\ell'$", r"since $\mathbb{E}[\ell'] = 0$"]
        notes = VGroup(*[kit.prose(s, size=th.SIZE_LABEL, color=self.color, width=None) for s in tags])
        cite = kit.prose(r"Casella and Berger \S7.3 give the full interchange argument.", size=th.SIZE_LABEL,
                         color=th.INK_4, width=None)
        col = VGroup(d, cite).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "left")
        col.shift(RIGHT * 0.1)
        for tag, line in zip(notes, d.lines):
            tag.move_to([th.SAFE_RIGHT - tag.width / 2, line.get_center()[1], 0])
        with self.narrate(
            "Here is the step that carries the proof. "
            "Differentiate the identity with respect to θ, and move the derivative inside the integral. "
            "The derivative of f is f times the derivative of log f, so the integral is the expected score, "
            "and it equals zero. "
            "Differentiate again, this time applying the product rule to the score times f. "
            "One term gives the expected second derivative, the other the expected squared score, and they sum "
            "to zero. "
            "Since the score has mean zero, its expected square is its variance. "
            "That is the information equality."
        ) as t:
            t.wait_until("Differentiate the identity")
            self.play(d.show(0), FadeIn(notes[0]), run_time=1.2)
            t.wait_until("The derivative of f")
            self.play(d.show(1), FadeIn(notes[1]), run_time=1.2)
            t.wait_until("Differentiate again")
            self.play(d.show(2), FadeIn(notes[2]), run_time=1.2)
            t.wait_until("Since the score")
            self.play(d.show(3), FadeIn(notes[3]), FadeIn(cite), run_time=1.2)
            t.wait_until("That is the information")
            self.play(Circumscribe(d.lines[3], color=self.color, buff=0.12), run_time=1.2)

    def score_simulated(self):
        self.slide("score-simulated", "The score, simulated", book_section="s-the-score-identity")
        n, lam, reps = 20, 2.0, 5000
        r = kit.rng(1451)
        x = r.exponential(1 / lam, size=(reps, n))
        u = n / lam - x.sum(axis=1)
        edges = np.arange(-8, 8.01, 0.5)
        counts, _ = np.histogram(u, bins=edges)
        ax = kit.axes([-8, 8, 2], [0, 0.2, 0.05], width=7.4, height=3.6, show_y_axis=False,
                      x_numbers=[-8, -4, 0, 4, 8], x_label=r"U")
        hist = kit.bars(ax, edges, counts / (reps * 0.5), color=self.colors[1], fill_opacity=0.3)
        curve = kit.density(ax, lambda v: stats.norm.pdf(v, 0, np.sqrt(5)), color=self.color, fill_opacity=0)
        zero = kit.vline(ax, 0, 0.19, color=th.INK_3)
        plot = VGroup(ax, hist, curve, zero)
        rows = [[r"mean", rf"${u.mean():.2f}$", "$0$"], [r"variance", rf"${u.var():.2f}$", r"$nI = 5$"]]
        tab = kit.table(rows, header=["", "simulated", "theory"], align=["l", "r", "r"])
        side = VGroup(
            kit.prose(r"Exponential, rate $\lambda = 2$, $n = 20$:", size=th.SIZE_SMALL, color=th.INK_2, width=None),
            kit.formula(r"U = \sum_{i=1}^{n} \Big(\frac{1}{\lambda} - X_i\Big), \quad I(\lambda) = \frac{1}{\lambda^2}",
                        size=th.SIZE_MATH_SMALL - 2),
            tab,
            kit.prose(r"A sum of $n$ i.i.d.\ mean-zero terms: the CLT will act on it.", size=th.SIZE_LABEL,
                      color=th.INK_3, width=4.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Check both claims by simulation. "
            "For an exponential with rate λ, one observation's score is one over λ minus x, and the information "
            "is one over λ². "
            "Take samples of 20 with λ equal to 2, and compute the total score at the true rate, five thousand "
            "times. "
            "The scores centre on zero, and their variance is about 4.95, against n times the information, 5. "
            "The total score is a sum of independent mean-zero terms, which is where the central limit theorem "
            "will enter."
        ) as t:
            t.wait_until("For an exponential")
            self.play(FadeIn(side[0]), FadeIn(side[1]), run_time=1.0)
            t.wait_until("Take samples")
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.8)
            t.wait_until("The scores centre")
            self.play(Create(zero), FadeIn(tab), Create(curve.curve), run_time=1.2)
            t.wait_until("The total score")
            self.play(FadeIn(side[3]), run_time=0.8)

    def consistency(self):
        self.slide("consistency", "Consistency: the average log-likelihood converges",
                   book_section="s-consistency-by-a-kullback-leibler-argument")
        ax = ll_axes([1, 6, 0.5], -3.6, -1.6, 0.5, width=7.0, height=3.8, show_y_axis=False,
                     x_numbers=[1, 2, 3, 4, 5, 6], x_label=r"\lambda")
        r = kit.rng(1452)
        draws = r.poisson(3, size=1000)
        curves = VGroup()
        for n, op in [(10, 0.45), (100, 0.7), (1000, 1.0)]:
            xs = draws[:n]
            m, c = xs.mean(), special.gammaln(xs + 1).mean()
            curves.add(ll_plot(ax, lambda v, m=m, c=c: m * np.log(v) - v - c, [1, 6], self.colors[1], stroke=3,
                               opacity=op))
        limit = ll_plot(ax, population, [1, 6], self.color)
        peak = DashedLine(at(ax, 3, ax.y0), at(ax, 3, population(3)), color=self.color, stroke_width=th.STROKE_AXIS)
        tag = kit.math_label(r"\theta_0 = 3", size=th.SIZE_LABEL, color=self.color).next_to(
            at(ax, 3, population(3)), UP, buff=0.12)
        key = kit.legend([(r"n^{-1}\ell_n(\lambda),\ n = 10, 100, 1000", self.colors[1]),
                          (r"\mathbb{E}_{\theta_0}[\ln f(X;\lambda)]", self.color)])
        plot = VGroup(key, VGroup(ax, curves, limit, peak, tag)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        side = VGroup(
            kit.callout("theorem", r"Identifiability, plus enough regularity for a uniform law of large numbers, "
                        r"give $\hat\theta_n \xrightarrow{p} \theta_0$.", self.tier, title="Theorem", width=4.9,
                        size=th.SIZE_SMALL),
            kit.formula(r"\frac{1}{n}\ell_n(\theta) \xrightarrow{p} \mathbb{E}_{\theta_0}[\ln f(X;\theta)]",
                        size=th.SIZE_MATH_SMALL - 2),
            kit.prose(r"Poisson, $\theta_0 = 3$: one stream of draws.", size=th.SIZE_LABEL, color=th.INK_3,
                      width=4.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Consistency needs identifiability, and enough regularity for a uniform law of large numbers. "
            "Divide the log-likelihood by n. "
            "For each fixed θ it is an average of independent terms, so it converges to the expected log density "
            "under the truth. "
            "Here the truth is a Poisson with mean 3. "
            "After ten draws the average log-likelihood is a rough guess; after a hundred and a thousand it "
            "settles onto the limiting curve. "
            "That limit peaks at the true value. "
            "The question is why."
        ) as t:
            self.play(FadeIn(side[0], shift=UP * 0.1), run_time=0.9)
            t.wait_until("Divide the log-likelihood")
            self.play(Create(ax), FadeIn(key), run_time=0.8)
            t.wait_until("For each fixed")
            self.play(Write(side[1]), run_time=1.2)
            t.wait_until("Here the truth")
            self.play(FadeIn(side[2]), run_time=0.6)
            t.wait_until("After ten draws")
            for c in curves:
                self.play(Create(c), run_time=1.0)
            self.play(Create(limit), run_time=1.0)
            t.wait_until("That limit peaks")
            self.play(Create(peak), FadeIn(tag), run_time=0.8)

    def kl_gap(self):
        self.slide("kl-gap", "Why the limit peaks at the truth",
                   book_section="s-consistency-by-a-kullback-leibler-argument")
        f = kit.formula(r"\mathbb{E}_{\theta_0}[\ln f(X;\theta_0)] - \mathbb{E}_{\theta_0}[\ln f(X;\theta)]",
                        r"=", r"\operatorname{KL}(f_{\theta_0} \,\|\, f_\theta) \ge 0", size=th.SIZE_MATH_SMALL)
        f[2].set_color(self.color)
        ax = ll_axes([1, 6, 0.5], -3.3, -1.75, 0.5, width=6.4, height=3.4, show_y_axis=False,
                     x_numbers=[1, 2, 3, 4, 5, 6], x_label=r"\theta")
        limit = ll_plot(ax, population, [1, 6], self.color)
        top = DashedLine(at(ax, 1, population(3)), at(ax, 6, population(3)), color=th.INK_4,
                         stroke_width=th.STROKE_AXIS)
        gaps = VGroup()
        tags = VGroup()
        for lam, side in [(2, LEFT), (4, RIGHT)]:
            kl = 3 * np.log(3 / lam) - 3 + lam
            g = Line(at(ax, lam, population(lam)), at(ax, lam, population(3)), color=th.BAD, stroke_width=6)
            gaps.add(g)
            tags.add(kit.math_label(rf"\operatorname{{KL}} = {kl:.3f}", size=th.SIZE_LABEL, color=th.BAD)
                     .next_to(g, side, buff=0.12))
        plot = VGroup(ax, limit, top, gaps, tags)
        side = kit.bullets(
            [
                r"Equality only when $f_\theta = f_{\theta_0}$.",
                r"Identifiability turns that into $\theta = \theta_0$: a unique maximiser.",
                r"Under regularity, convergence of the objective carries over to its maximiser (Marden \S13.2).",
            ],
            size=th.SIZE_SMALL,
            width=5.6,
        )
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        col = VGroup(f, row).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The gap between the limiting objective at the truth and at any other θ is a Kullback-Leibler "
            "divergence. "
            "A divergence is never negative. "
            "For the Poisson, the gap at 2 is about 0.216, and at 4 about 0.137. "
            "It is zero only when the two densities are equal. "
            "Identifiability says equal densities mean equal parameters, so the limit has a unique maximum at "
            "the truth. "
            "Under enough regularity, convergence of the objective then carries over to its maximiser, and the "
            "estimator converges in probability to θ nought."
        ) as t:
            self.play(Write(f), run_time=1.6)
            t.wait_until("A divergence")
            self.play(Create(ax), Create(limit), Create(top), run_time=1.0)
            t.wait_until("For the Poisson")
            self.play(Create(gaps), FadeIn(tags), run_time=1.0)
            t.wait_until("It is zero only")
            self.play(FadeIn(side[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Identifiability says")
            self.play(FadeIn(side[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Under enough regularity")
            self.play(FadeIn(side[2], shift=RIGHT * 0.15), run_time=0.6)

    def normality(self):
        self.slide("normality", "Asymptotic normality: the conditions",
                   book_section="s-asymptotic-normality-by-a-taylor-expansion")
        body = VGroup(
            kit.prose(r"Suppose $\theta_0$ is an interior point of $\Theta$, $\ell$ is three times differentiable "
                      r"with a third derivative dominated by an integrable function near $\theta_0$, and "
                      r"$0 < I(\theta_0) < \infty$. Then", size=th.SIZE_SMALL, width=11.2),
            kit.formula(r"\sqrt n\,(\hat\theta_n - \theta_0) \xrightarrow{d} N\!\left(0, \frac{1}{I(\theta_0)}\right)",
                        size=th.SIZE_MATH_SMALL, color=self.color),
        ).arrange(DOWN, buff=0.35)
        box = kit.callout("theorem", body, self.tier, title="Theorem", width=12.4)
        roles = kit.table(
            [
                ["interior point", "room for the Taylor expansion in both directions"],
                ["dominated third derivative", r"discards the $o_p$ remainder; licenses the interchange"],
                [r"$0 < I(\theta_0) < \infty$", "a denominator that neither vanishes nor explodes"],
            ],
            header=["Condition", "What it buys"],
            align=["l", "l"],
            size=th.SIZE_SMALL,
            row_gap=0.22,
        )
        col = VGroup(box, roles).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Asymptotic normality needs three conditions. "
            "The truth is an interior point, the log-likelihood has a dominated third derivative near it, and "
            "the information is finite and positive. "
            "Then root n times the error converges to a normal with variance one over the information. "
            "Each condition earns its place. "
            "The interior point gives the expansion room to run in both directions. "
            "The dominated third derivative lets you discard the remainder. "
            "And a finite, positive information keeps the limit's scale from vanishing or exploding."
        ) as t:
            self.play(FadeIn(box.panel), FadeIn(box[1]), FadeIn(box.tag), FadeIn(body[0]), run_time=1.0)
            t.wait_until("Then root n")
            self.play(Write(body[1]), run_time=1.6)
            t.wait_until("Each condition")
            self.play(FadeIn(roles.rules), FadeIn(VGroup(*roles.cells[0])), run_time=0.6)
            for i, cue in enumerate(["The interior point", "The dominated third", "And a finite"]):
                t.wait_until(cue)
                self.play(FadeIn(VGroup(*roles.cells[i + 1])), run_time=0.6)

    def taylor(self):
        self.slide("taylor", "The proof: expand the score equation",
                   book_section="s-asymptotic-normality-by-a-taylor-expansion")
        d = kit.Derivation(
            [
                r"0 &= \ell_n'(\hat\theta_n) = \ell_n'(\theta_0) + (\hat\theta_n - \theta_0)\,\ell_n''(\theta_0) "
                r"+ o_p(\hat\theta_n - \theta_0)",
                r"\sqrt n(\hat\theta_n - \theta_0) &= \frac{n^{-1/2}\,\ell_n'(\theta_0)}{-n^{-1}\,\ell_n''(\theta_0)}"
                r" + o_p(1)",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.6,
        )
        num = kit.prose(r"$\xrightarrow{d} N(0, I(\theta_0))$ by the CLT: a scaled sum of i.i.d.\ scores",
                        size=th.SIZE_SMALL, color=self.color, width=None)
        den = kit.prose(r"$\xrightarrow{p} I(\theta_0)$ by the LLN and the information equality",
                        size=th.SIZE_SMALL, color=self.colors[1], width=None)
        concl = kit.formula(r"\text{Slutsky:}\quad \frac{N(0, I)}{I} = N\!\left(0, \frac{1}{I(\theta_0)}\right)",
                            size=th.SIZE_MATH_SMALL)
        cite = kit.prose(r"Casella and Berger \S10.1 handle the $o_p$ remainder in full.", size=th.SIZE_LABEL,
                         color=th.INK_4, width=None)
        notes = VGroup(num, den).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        col = VGroup(d, notes, concl, cite).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The proof expands the score equation around the truth. "
            "At the estimate the score is zero, so the score at θ nought, plus the error times the second "
            "derivative, plus a remainder, is zero. "
            "Rearrange and multiply by root n. "
            "The numerator is n to the minus a half times a sum of n independent mean-zero scores with variance "
            "I, so the central limit theorem sends it to a normal with variance I. "
            "The denominator is an average of minus second derivatives, so the law of large numbers and the "
            "information equality send it to I. "
            "Slutsky's theorem combines the two: a normal with variance I, divided by I, has variance one over I."
        ) as t:
            t.wait_until("At the estimate")
            self.play(d.show(0), run_time=1.4)
            t.wait_until("Rearrange")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("The numerator")
            self.play(FadeIn(num, shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("The denominator")
            self.play(FadeIn(den, shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("Slutsky's theorem")
            self.play(Write(concl), FadeIn(cite), run_time=1.4)

    def normality_simulated(self):
        self.slide("normality-simulated", "How fast the limit arrives",
                   book_section="s-asymptotic-normality-by-a-taylor-expansion")
        panels = VGroup()
        stats_rows = []
        for n, seed in [(10, 1453), (200, 1454)]:
            r = kit.rng(seed)
            z = np.sqrt(n) * (1 / r.exponential(1.0, size=(4000, n)).mean(axis=1) - 1)
            edges = np.arange(-4, 6.01, 0.25)
            counts, _ = np.histogram(z, bins=edges)
            ax = kit.axes([-4, 6, 1], [0, 0.5, 0.1], width=5.6, height=2.8, show_y_axis=False,
                          x_numbers=[-4, -2, 0, 2, 4, 6])
            hist = kit.bars(ax, edges, counts / (4000 * 0.25), color=self.colors[1], fill_opacity=0.3)
            curve = kit.density(ax, stats.norm.pdf, color=self.color, fill_opacity=0)
            cap = kit.prose(rf"$n = {n}$: sd ${z.std():.2f}$, skewness ${stats.skew(z):.2f}$", size=th.SIZE_SMALL,
                            color=th.INK_2, width=None)
            panels.add(VGroup(cap, VGroup(ax, hist, curve)).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
            stats_rows.append((ax, hist, curve, cap))
        row = VGroup(*panels).arrange(RIGHT, buff=0.7, aligned_edge=DOWN)
        top = kit.prose(r"$\sqrt n(\hat\lambda - 1)$ for Exponential$(1)$, $4000$ samples each, against $N(0,1)$, "
                        r"since $I(\lambda) = 1/\lambda^2 = 1$.", size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        col = VGroup(top, row).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The theorem says nothing about how large n must be. "
            "Here is the exponential rate again, with true rate 1, so the limit is the standard normal. "
            "With ten observations per sample, the scaled error is skewed to the right, with a standard "
            "deviation of 1.2. "
            "With two hundred, the skewness has mostly gone, and the standard deviation is close to 1. "
            "The limit is a statement about large n, and how fast it arrives depends on the model."
        ) as t:
            self.play(FadeIn(top), run_time=0.8)
            for i, cue in enumerate(["With ten observations", "With two hundred"]):
                ax, hist, curve, cap = stats_rows[i]
                t.wait_until(cue)
                self.play(Create(ax), Create(curve.curve), run_time=0.6)
                self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.02), FadeIn(cap),
                          run_time=1.6)

    def boundary(self):
        self.slide("boundary", "A parameter on the boundary", book_section="s-where-the-conditions-bite")
        n, reps = 50, 4000
        r = kit.rng(1455)
        w = n * (1 - r.random(size=(reps, n)).max(axis=1))
        edges = np.arange(0, 6.01, 0.25)
        counts, _ = np.histogram(w, bins=edges)
        ax = kit.axes([0, 6, 1], [0, 1.05, 0.25], width=6.6, height=3.4, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4, 5, 6], x_label=r"n(\theta - X_{(n)})")
        hist = kit.bars(ax, edges, counts / (reps * 0.25), color=self.colors[1], fill_opacity=0.3)
        curve = kit.density(ax, lambda v: np.exp(-v), x_range=[0, 6], color=self.color, fill_opacity=0)
        key = kit.legend([(r"\text{simulated},\ \theta = 1,\ n = 50", self.colors[1]),
                          (r"\text{Exponential, mean } \theta", self.color)])
        key.move_to(ax.c2p(4.1, 0.8))
        plot = VGroup(ax, hist, curve, key)
        side = VGroup(
            kit.prose(r"Uniform$(0, \theta)$: $\hat\theta = X_{(n)}$ sits at the edge of the support, not at an "
                      r"interior stationary point.", size=th.SIZE_SMALL, color=th.INK_2, width=4.8),
            kit.formula(r"n(\theta - X_{(n)}) \xrightarrow{d} \text{Exponential(mean } \theta)",
                        size=th.SIZE_MATH_SMALL - 2, color=self.color),
            kit.prose(r"Rate $n$, not $\sqrt n$, and a limit that is not normal: the support condition changes "
                      r"both the rate and the shape.", size=th.SIZE_SMALL, color=th.INK_3, width=4.8),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Now the conditions bite. "
            "For a uniform on zero to θ, the estimate is the largest observation, which sits at the edge of the "
            "support. "
            "The Taylor expansion has no room to run. "
            "The correct scaling is n, not root n: n times the shortfall converges to an exponential with mean "
            "θ. "
            "Fifty uniform observations, four thousand times, already match that limit. "
            "The failure changes both the rate and the shape of the limit, not only the constant in front."
        ) as t:
            t.wait_until("For a uniform")
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("The correct scaling")
            self.play(Write(side[1]), run_time=1.4)
            t.wait_until("Fifty uniform")
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.4)
            self.play(Create(curve.curve), FadeIn(key), run_time=0.8)
            t.wait_until("The failure changes")
            self.play(FadeIn(side[2]), run_time=0.8)

    def non_identifiable(self):
        self.slide("non-identifiable", "Two parameters, one distribution", book_section="s-where-the-conditions-bite")
        pl = kit.axes([0, 0.5, 0.1], [-2, 3, 1], width=4.2, height=3.8, x_numbers=[0, 0.25, 0.5],
                      y_numbers=[-2, 0, 2], decimals=0, x_label=r"\pi", y_label=r"\mu")
        for lab, v in zip(pl.number_labels[:3], [0, 0.25, 0.5]):
            new = kit.math_label(f"{v:g}", size=th.SIZE_LABEL - 2, color=th.INK_3).move_to(lab)
            lab.become(new)
        flat1 = Line(pl.c2p(0, -2), pl.c2p(0, 3), color=th.BAD, stroke_width=7)
        flat2 = Line(pl.c2p(0, 0), pl.c2p(0.5, 0), color=th.BAD, stroke_width=7)
        pts = [(0, -1.5), (0, 1.0), (0, 2.5), (0.3, 0)]
        dots = VGroup(*[Dot(pl.c2p(a, b), radius=0.08, color=th.INK) for a, b in pts])
        ax = kit.axes([-4, 4, 1], [0, 0.45, 0.1], width=5.6, height=2.6, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4])
        dens = kit.density(ax, stats.norm.pdf, color=th.BAD, fill_opacity=0.12)
        model = kit.formula(r"f(x;\pi,\mu) = (1-\pi)\,\phi(x) + \pi\,\phi(x-\mu)", size=th.SIZE_MATH_SMALL - 2)
        cap = kit.prose(r"Every red point gives $N(0,1)$.", size=th.SIZE_SMALL, color=th.BAD, width=None)
        right = VGroup(model, VGroup(ax, dens), cap).arrange(DOWN, buff=0.35)
        note = kit.prose(r"The KL argument then has many maximisers, the score equation cannot choose among them, "
                         r"and the Fisher information is singular along the red lines.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=12.2)
        row = VGroup(pl, right).arrange(RIGHT, buff=0.9)
        col = VGroup(row, note).arrange(DOWN, buff=0.45)
        self.place(col)
        arrows = VGroup(*[Arrow(d.get_center(), ax.c2p(0, 0.25), buff=0.15, color=th.INK_4, stroke_width=2,
                                max_tip_length_to_length_ratio=0.05) for d in dots])
        with self.narrate(
            "Identifiability fails when two different parameter values give the same distribution. "
            "A two-component normal mixture is the standard example. "
            "Mix a standard normal with a shifted one, with weight π and shift μ. "
            "If the weight is zero, every value of μ gives the same standard normal. "
            "If the shift is zero, every weight gives it too. "
            "Along those lines the Kullback-Leibler argument has many maximisers, the score cannot tell them "
            "apart, and the information matrix is singular in that direction."
        ) as t:
            t.wait_until("Mix a standard")
            self.play(Write(model), Create(pl), run_time=1.2)
            t.wait_until("If the weight is zero")
            self.play(Create(flat1), FadeIn(dots[:3]), Create(ax), run_time=1.0)
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows[:3]], lag_ratio=0.2), FadeIn(dens), run_time=1.2)
            t.wait_until("If the shift is zero")
            self.play(Create(flat2), FadeIn(dots[3]), GrowArrow(arrows[3]), FadeIn(cap), run_time=1.0)
            t.wait_until("Along those lines")
            self.play(FadeIn(note), run_time=0.8)

    def neyman_scott(self):
        self.slide("neyman-scott", "A parameter count that grows with n", book_section="s-where-the-conditions-bite")
        r = kit.rng(1456)
        pairs = r.normal(0, 1, size=(10000, 2)) + r.normal(0, 5, size=(10000, 1))
        dif2 = (pairs[:, 0] - pairs[:, 1]) ** 2
        ns = np.unique(np.round(np.logspace(1, 4, 120)).astype(int))
        est = np.array([dif2[:k].sum() / (4 * k) for k in ns])
        ax = kit.axes([1, 4, 0.5], [0, 1.2, 0.25], width=6.6, height=3.6, x_numbers=[1, 2, 3, 4],
                      y_numbers=[0, 0.5, 1.0], decimals=1, x_label=r"\text{pairs } n")
        for lab, k in zip(ax.number_labels[:4], ["10", "100", "1000", "10^4"]):
            lab.become(kit.math_label(k, size=th.SIZE_LABEL - 2, color=th.INK_3).move_to(lab))
        truth = DashedLine(ax.c2p(1, 1), ax.c2p(4, 1), color=th.INK, stroke_width=th.STROKE_AXIS)
        half = DashedLine(ax.c2p(1, 0.5), ax.c2p(4, 0.5), color=th.BAD, stroke_width=th.STROKE_AXIS)
        lt = kit.math_label(r"\sigma^2 = 1", size=th.SIZE_LABEL, color=th.INK).next_to(ax.c2p(4, 1), UP, buff=0.08)
        lt.align_to(ax.c2p(4, 1), RIGHT)
        lh = kit.math_label(r"\sigma^2/2", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(4, 0.5), UP, buff=0.08)
        lh.align_to(ax.c2p(4, 0.5), RIGHT)
        path = VMobject(color=self.color, stroke_width=th.STROKE_CURVE)
        path.set_points_as_corners([ax.c2p(np.log10(k), v) for k, v in zip(ns, est)])
        plot = VGroup(ax, truth, half, lt, lh, path)
        side = VGroup(
            kit.prose(r"Pairs $(X_{i1}, X_{i2}) \sim N(\mu_i, \sigma^2)$, $i = 1,\dots,n$: one new mean per pair.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.8),
            kit.formula(r"\hat\sigma^2 = \frac{1}{4n}\sum_{i=1}^{n}(X_{i1} - X_{i2})^2", size=th.SIZE_MATH_SMALL - 2),
            kit.prose(r"$X_{i1} - X_{i2} \sim N(0, 2\sigma^2)$, so $\mathbb{E}[\hat\sigma^2] = \sigma^2/2$ for every "
                      r"$n$.", size=th.SIZE_SMALL, color=th.INK_2, width=4.8),
            kit.prose("Consistency fails outright, not only efficiency.", size=th.SIZE_SMALL, color=th.BAD,
                      width=4.8),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Neyman and Scott found a sharper failure. "
            "Observe pairs, each with its own mean, and one variance shared by all pairs. "
            "Maximising jointly sets each pair's mean to the pair's average, and gives this estimate of σ². "
            "Each difference within a pair has variance 2 σ², so the estimate averages to half the truth. "
            "Follow it as pairs accumulate: it settles on one half, not on one. "
            "A new nuisance parameter arrives with every pair, so the fraction lost never shrinks."
        ) as t:
            t.wait_until("Observe pairs")
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("Maximising jointly")
            self.play(Write(side[1]), run_time=1.2)
            t.wait_until("Each difference")
            self.play(FadeIn(side[2]), run_time=0.8)
            t.wait_until("Follow it")
            self.play(Create(ax), Create(truth), FadeIn(lt), Create(half), FadeIn(lh), run_time=1.0)
            self.play(Create(path), run_time=2.4, rate_func=linear)
            t.wait_until("A new nuisance")
            self.play(FadeIn(side[3]), run_time=0.8)

    def misspecification(self):
        self.slide("misspecification", "The wrong model, and the sandwich", book_section="s-where-the-conditions-bite")
        mu, var, n, reps = 4.0, 12.0, 100, 4000
        r = kit.rng(1457)
        x = r.negative_binomial(2.0, 1 / 3, size=(reps, n))
        lh = x.mean(axis=1)
        se_m = np.sqrt(lh / n)
        se_s = np.sqrt(x.var(axis=1) / n)
        cov_m = np.mean(np.abs(lh - mu) <= 1.96 * se_m)
        cov_s = np.mean(np.abs(lh - mu) <= 1.96 * se_s)
        k = 20
        top = 2 * k + 10
        ax = kit.axes([2.8, 5.2, 0.4], [0, top, 10], width=6.2, height=4.0, show_y_axis=False,
                      x_numbers=[3.2, 4.0, 4.8], decimals=1, x_label=r"\lambda")
        truth = DashedLine(ax.c2p(mu, 0), ax.c2p(mu, 2 * k + 6), color=th.INK, stroke_width=th.STROKE_AXIS)
        sets = []
        for col, se, y0 in [(0, se_m, k + 6), (1, se_s, 1)]:
            g = VGroup()
            for i in range(k):
                lo, hi = lh[i] - 1.96 * se[i], lh[i] + 1.96 * se[i]
                hit = lo <= mu <= hi
                g.add(Line(ax.c2p(max(lo, 2.8), y0 + i), ax.c2p(min(hi, 5.2), y0 + i),
                           color=self.color if hit else th.BAD, stroke_width=3))
            sets.append(g)
        l1 = kit.prose(rf"Poisson SE: covers ${100 * cov_m:.0f}\%$", size=th.SIZE_LABEL, color=th.INK_2, width=None)
        l2 = kit.prose(rf"Sandwich SE: covers ${100 * cov_s:.0f}\%$", size=th.SIZE_LABEL, color=th.INK_2, width=None)
        side = VGroup(
            kit.prose(r"If the truth $P$ is no $P_\theta$, $\hat\theta_n \to \theta^\star$, the minimiser of "
                      r"$\operatorname{KL}(P \,\|\, P_\theta)$.", size=th.SIZE_SMALL, color=th.INK_2, width=5.0),
            kit.formula(r"\operatorname{Var}(\hat\theta_n) \approx \frac{1}{n}A^{-1}BA^{-1}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"A = -\mathbb{E}[\ell''],\quad B = \operatorname{Var}(\ell') \text{ at } \theta^\star",
                        size=th.SIZE_MATH_SMALL - 4),
            kit.prose(r"Counts with mean $4$, variance $12$, fitted as Poisson, $n = 100$: the model's SE "
                      r"$\approx 0.20$; the true spread is $0.34$.", size=th.SIZE_SMALL, color=th.INK_3, width=5.0),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, truth, *sets), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        l1.move_to(ax.c2p(2.8, 2 * k + 8.0), aligned_edge=LEFT)
        l2.move_to(ax.c2p(2.8, k + 3.0), aligned_edge=LEFT)
        with self.narrate(
            "Last, the wrong model. "
            "If the truth is no member of your family, the estimator still converges, to the member closest in "
            "Kullback-Leibler divergence. "
            "But one over the model's information is the wrong variance, because the information equality only "
            "holds when the model is right. "
            "The sandwich replaces it, with A and B estimated separately, so it no longer needs A to equal B. "
            "Fit a Poisson to counts whose variance is three times their mean. "
            "Intervals built from the Poisson standard error cover the true mean only about 75 percent of the "
            "time. "
            "Intervals built from the sandwich cover about 95 percent, as promised."
        ) as t:
            t.wait_until("If the truth")
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("The sandwich replaces")
            self.play(Write(side[1]), FadeIn(side[2]), run_time=1.4)
            t.wait_until("Fit a Poisson")
            self.play(FadeIn(side[3]), Create(ax), Create(truth), run_time=1.0)
            t.wait_until("Intervals built from the Poisson")
            self.play(LaggedStart(*[Create(s) for s in sets[0]], lag_ratio=0.05), FadeIn(l1), run_time=1.6)
            t.wait_until("Intervals built from the sandwich")
            self.play(LaggedStart(*[Create(s) for s in sets[1]], lag_ratio=0.05), FadeIn(l2), run_time=1.6)
