"""Chapter 25, postgraduate tier: what AIC, BIC, ridge, and the lasso estimate.

Teaches from content/chapters/25-model-selection-and-regularisation/postgrad.md.
Numbers (checked with numpy and scipy):

- Optimism (illustration): Gaussian linear model with sigma = 1 known,
  fixed design n = 40 (seed 2601), models with the first k = 1..6 columns.
  E[sum (Y0 - fit)^2 - sum (Y - fit)^2] = 2k exactly in this setting;
  20000 replications give 2.05, 4.18, 5.95, 7.89, 10.06, 11.83 (Monte
  Carlo s.e. about 0.1). In log-likelihood units the in-sample value
  exceeds the fresh-data value by about k.
- Laplace (illustration): 21 successes in n = 30 Bernoulli trials, uniform
  prior. -2 log p(y | M) = 39.82 exactly (Beta function); the Laplace
  approximation gives 39.78; -2 l_hat = 36.65 and BIC = 36.65 + ln 30 =
  40.05.
- AIC against BIC with one superfluous parameter (sigma known, so the
  likelihood-ratio statistic is exactly chi-square with 1 df): P(AIC picks
  the larger model) = P(chi2_1 > 2) = 0.157 for every n; P(BIC does) =
  P(chi2_1 > ln n) = 0.129, 0.032, 0.0086, 0.0024 at n = 10, 100, 1000,
  10000. e^2 = 7.39.
- Cross-validation selection bias (illustration): pure-noise response,
  n = 40, 50 candidate one-predictor models, 5-fold CV, 400 data sets
  (seed 2611): mean reported minimum CV error 0.90; true test error of the
  chosen model 1.18 (irreducible 1); nested CV estimate 1.23.
- Ridge as Bayes (illustration): one predictor, sum x^2 = 10, sigma = 1,
  tau^2 = 0.25, so lambda = sigma^2/tau^2 = 4; OLS estimate 1.2; posterior
  mean = ridge = 10 x 1.2 / (10 + 4) = 0.857; posterior variance
  1/(10 + 4) = 0.0714.
- Restricted eigenvalue (illustration): n = 1, X = (4, 1), S = {1}, cone
  |d_2| <= 3 |d_1|. The null direction (-1, 4) has |d_2| = 4 |d_1|, outside
  the cone. Over the cone, ||X d||^2 / ||d||^2 is smallest at d = (1, -3):
  1/10 = 0.1 > 0.
- Oracle inequality (illustration): n = 100, s = 5 coefficients equal to 1,
  sigma = 1, Gaussian design, lasso with lambda = sqrt(2 log p / n) on the
  (1/2n) RSS scale, 100 data sets per p (seed 2621). Mean of
  (1/n)||X(beta_hat - beta*)||^2 at p = 50, 100, 200, 400, 800: 0.426,
  0.544, 0.612, 0.707, 0.768; oracle least squares on the true support
  0.044, 0.050, 0.044, 0.048, 0.052 (theory s/n = 0.05); s log p / n =
  0.196, 0.230, 0.265, 0.300, 0.334.
- Leave-one-out between nested models (true model intercept + x1, candidate
  adds a null x2; 4000 data sets per n, seed 2631): P(LOOCV picks the
  larger model) = 0.175, 0.168, 0.153, 0.145 at n = 20, 100, 500, 2000.
- Selection then naive inference (illustration): 10 null predictors,
  n = 50, keep the one with the largest |t| and report its usual 95%
  interval; 4000 data sets (seed 2612): coverage 0.596 (0.95^10 = 0.599).
"""

from manim import *
from scipy import special, stats

import kit
from kit import theme as th

ORACLE_P = [50, 100, 200, 400, 800]
ORACLE_LASSO = [0.426, 0.544, 0.612, 0.707, 0.768]
ORACLE_OLS = [0.044, 0.050, 0.044, 0.048, 0.052]
SHAO_N = [20, 100, 500, 2000]
SHAO_P = [0.175, 0.168, 0.153, 0.145]


def optimism(reps=20000):
    r = kit.rng(2601)
    n = 40
    X = r.normal(size=(n, 8))
    mu = X @ np.array([1, 0.5, -0.5, 0.3, 0, 0, 0, 0.0])
    out = []
    for k in range(1, 7):
        Xk = X[:, :k]
        P = Xk @ np.linalg.solve(Xk.T @ Xk, Xk.T)
        Y = mu + r.normal(size=(reps, n))
        Y0 = mu + r.normal(size=(reps, n))
        F = Y @ P
        out.append(float((((Y0 - F) ** 2).sum(1) - ((Y - F) ** 2).sum(1)).mean()))
    return out


def log_axis_x(ax, values, labels):
    return VGroup(*[kit.math_label(lab, size=th.SIZE_LABEL - 2).next_to(ax.c2p(np.log10(v), ax.y_range[0]), DOWN,
                                                                         0.16)
                    for v, lab in zip(values, labels)])


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Model selection and regularisation, as theorems. "
                "How do you choose among models without fooling yourself?"
            )
        )
        self.four_targets()
        self.aic_derivation()
        self.aic_optimism()
        self.laplace()
        self.consistency()
        self.yang()
        self.cv_bias()
        self.ridge_bayes()
        self.restricted_eigenvalue()
        self.oracle()
        self.shao()
        self.post_selection()
        self.closing_slide(
            [
                r"AIC estimates Kullback-Leibler predictive risk; BIC a log marginal likelihood.",
                r"No rule is both consistent and minimax-rate optimal (Yang 2005).",
                r"Ridge is the posterior mean under $N(0, \tau^2 I)$, with $\lambda = \sigma^2/\tau^2$.",
                r"Under restricted eigenvalues the lasso pays only $\log p$ over the oracle.",
            ],
            narration=(
                "Here is what to keep. "
                "AIC estimates predictive risk in Kullback-Leibler terms, and BIC approximates a log marginal "
                "likelihood, so their disagreement is a difference of target. "
                "No selection rule can be both consistent and minimax-rate optimal. "
                "Ridge is exactly the posterior mean under a Gaussian prior, with λ equal to σ² over τ². "
                "And under a restricted eigenvalue condition, the lasso pays only a log p factor for not knowing "
                "which variables matter. "
                "The next chapter asks what a model that predicts well can say about changing something."
            ),
            stepping_up=(
                "The research lecture asks why heavily overparameterised models can interpolate harmlessly, follows "
                "post-selection inference further, and traces these penalties into how large models are trained."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def four_targets(self):
        self.slide("four-targets", "Four recipes, four targets", book_section="s-what-you-already-know")
        rows = [
            ["AIC", r"$-2\hat\ell + 2k$", r"expected Kullback-Leibler predictive risk"],
            ["BIC", r"$-2\hat\ell + k\log n$", r"$-2\log p(y \mid M)$, by a Laplace approximation"],
            ["Ridge", r"$\ell_2$ penalty", r"the posterior mean under a Gaussian prior"],
            ["Lasso", r"$\ell_1$ penalty", r"near-oracle risk under restricted eigenvalues"],
        ]
        tab = kit.table(rows, header=["Recipe", "Below", "What this tier shows it estimates"],
                        align=["l", "l", "l"], size=th.SIZE_SMALL, row_gap=0.34)
        known = kit.prose(r"Already in hand: $\mathbb{E}[(Y_0 - \hat f(x_0))^2] = \sigma^2 + \text{bias}^2 + "
                          r"\text{variance}$; cross-validation; the MLE is asymptotically normal with curvature "
                          r"$I(\theta)$.", size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        col = VGroup(known, tab).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The undergraduate tier treated AIC, BIC, ridge, and the lasso as four recipes, each with a formula "
            "and an intuition. "
            "This lecture asks what each one is estimating. "
            "AIC turns out to estimate a predictive risk. "
            "BIC approximates a marginal likelihood. "
            "Ridge is exactly a Bayes estimator. "
            "And the lasso comes within a log factor of an oracle, under a condition on the design."
        ) as t:
            self.play(FadeIn(known), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=1.0)
            for i, cue in enumerate(["AIC turns out", "BIC approximates", "Ridge is exactly", "And the lasso"]):
                t.wait_until(cue)
                self.play(FadeIn(VGroup(*tab.cells[i + 1]), shift=RIGHT * 0.1), run_time=0.6)

    def aic_derivation(self):
        self.slide("aic-risk", "AIC as an estimate of predictive risk",
                   book_section="s-aic-as-an-estimate-of-predictive-risk")
        d = kit.Derivation(
            [
                r"\text{risk} &= -2\,\mathbb{E}_{Y_0}\big[\log f(Y_0 \mid \hat\theta)\big]",
                r"&= 2\,\mathrm{KL}\big(g \,\Vert\, f(\cdot \mid \hat\theta)\big) + \text{constant}",
                r"\mathbb{E}[\hat\ell] &\approx \mathbb{E}_{Y_0}\big[\log f(Y_0 \mid \hat\theta)\big] + k",
                r"\text{AIC} &= -2\hat\ell + 2k \ \approx\ \text{unbiased for risk}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.42,
        )
        notes = ["fresh $Y_0$, independent of the fit", "$g$: the true density", "Taylor expansion at $\\theta_0$",
                 "correct the optimism"]
        tags = VGroup(*[kit.prose(n_, size=th.SIZE_LABEL, color=self.color, width=None) for n_ in notes])
        stone = kit.prose(r"Stone (1977): minimising AIC is asymptotically equivalent to minimising leave-one-out "
                          r"cross-validation error.", size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        col = VGroup(d, stone).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col, "top-left")
        for tag, line in zip(tags, d.lines):
            tag.move_to([th.SAFE_RIGHT - tag.width / 2, line.get_center()[1], 0])
        with self.narrate(
            "Akaike's target is the expected log-likelihood of a fresh observation under the fitted model. "
            "Up to a constant that does not depend on the model, that is the Kullback-Leibler divergence from "
            "the truth to the fitted density. "
            "A Taylor expansion around the true parameter, with the asymptotic normality of the estimator, shows "
            "that the in-sample log-likelihood overestimates its fresh-data counterpart by about k, one unit of "
            "optimism per free parameter. "
            "Correcting for that gives AIC, an approximately unbiased estimate of the risk. "
            "Stone showed in 1977 that minimising AIC is asymptotically the same as minimising leave-one-out "
            "cross-validation."
        ) as t:
            self.play(d.show(0), FadeIn(tags[0]), run_time=1.2)
            t.wait_until("Up to a constant")
            self.play(d.show(1), FadeIn(tags[1]), run_time=1.2)
            t.wait_until("A Taylor expansion")
            self.play(d.show(2), FadeIn(tags[2]), run_time=1.2)
            t.wait_until("Correcting for that")
            self.play(d.show(3), FadeIn(tags[3]), run_time=1.2)
            t.wait_until("Stone showed")
            self.play(FadeIn(stone), run_time=0.8)

    def aic_optimism(self):
        self.slide("optimism", "One unit of optimism per parameter",
                   book_section="s-aic-as-an-estimate-of-predictive-risk")
        gaps = optimism()
        ax = kit.axes([0.4, 6.6, 1], [0, 14, 2], width=7.0, height=3.8, x_numbers=[1, 2, 3, 4, 5, 6],
                      y_numbers=[0, 4, 8, 12], x_label="k")
        bars, tags = VGroup(), VGroup()
        for k, g in zip(range(1, 7), gaps):
            rect = Rectangle(width=ax.x_axis.get_unit_size() * 0.55, height=g * ax.y_axis.get_unit_size(),
                             fill_color=self.color, fill_opacity=0.35, stroke_color=self.color, stroke_width=2)
            rect.move_to(ax.c2p(k, 0), aligned_edge=DOWN)
            bars.add(rect)
            tags.add(kit.math_label(f"{g:.1f}", size=th.SIZE_LABEL - 2, color=self.color).next_to(rect, UP, buff=0.08))
        line = DashedLine(ax.c2p(0.4, 0.8), ax.c2p(6.6, 13.2), color=th.INK_2, stroke_width=2.5)
        l_tag = kit.math_label(r"2k", size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(6.6, 13.2), RIGHT, buff=0.1)
        ylab = kit.math_label(r"-2\,\mathbb{E}\big[\log f(Y_0 \mid \hat\theta) - \log f(Y \mid \hat\theta)\big]",
                              size=th.SIZE_LABEL)
        plot = VGroup(ax, bars, tags, line, l_tag)
        ylab.next_to(plot, UP, buff=0.25).align_to(plot, LEFT)
        side = VGroup(
            kit.prose(r"Gaussian linear model, $\sigma$ known, $n = 40$, models with the first $k$ columns; 20{,}000 "
                      r"simulated samples each.", size=th.SIZE_SMALL, color=th.INK_3, width=4.4),
            kit.prose(r"The in-sample fit flatters itself by about $2k$ on the $-2\log$ scale: $k$ in "
                      r"log-likelihood units.", size=th.SIZE_SMALL, color=th.INK_2, width=4.4),
            kit.prose(r"That is exactly the penalty AIC adds.", size=th.SIZE_SMALL, color=self.color, width=4.4),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(VGroup(ylab, plot), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Here is the optimism measured. "
            "Fit Gaussian linear models with k coefficients, then compare minus twice the log-likelihood on the "
            "fitting data with the same quantity on fresh data from the same design. "
            "The gap grows in a straight line with k: about 2, 4, 6, and so on. "
            "In log-likelihood units that is one per parameter, the same flattery that made training error "
            "optimistic in the tier below. "
            "AIC's penalty of 2 k removes it."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), FadeIn(side[0]), run_time=1.0)
            t.wait_until("The gap grows")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.2), FadeIn(tags),
                      run_time=1.6)
            self.play(Create(line), FadeIn(l_tag), run_time=0.8)
            t.wait_until("In log-likelihood")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("AIC's penalty")
            self.play(FadeIn(side[2]), run_time=0.6)

    def laplace(self):
        self.slide("laplace", "BIC as a Laplace approximation",
                   book_section="s-bic-as-a-laplace-approximation-to-the-marginal-likelihood")
        n, s = 30, 21
        th_hat = s / n
        ll = s * np.log(th_hat) + (n - s) * np.log(1 - th_hat)
        exact = -2 * np.log(special.beta(s + 1, n - s + 1))
        info = n / (th_hat * (1 - th_hat))
        lap = -2 * (ll + 0.5 * np.log(2 * np.pi / info))
        bic = -2 * ll + np.log(n)
        f = kit.formula(r"p(y \mid M) = \int f(y \mid \theta)\,\pi(\theta)\,d\theta", r"\ \Rightarrow\ ",
                        r"-2\log p(y \mid M) \approx -2\hat\ell + k\log n", size=th.SIZE_MATH_SMALL - 2)
        f[2].set_color(self.color)
        ax = kit.axes([0.3, 1.0, 0.1], [0, 5.2, 1], width=6.4, height=3.2, show_y_axis=False,
                      x_numbers=[0.4, 0.5, 0.6, 0.7, 0.8, 0.9], decimals=1, x_label=r"\theta")
        post = stats.beta(s + 1, n - s + 1)
        integrand = kit.density(ax, post.pdf, x_range=[0.3, 1.0], color=self.colors[1], fill_opacity=0.15)
        gauss = kit.density(ax, lambda v: stats.norm.pdf(v, th_hat, 1 / np.sqrt(info)), x_range=[0.3, 1.0],
                            color=self.color, fill_opacity=0)
        width = DoubleArrow(ax.c2p(th_hat - 1 / np.sqrt(info), 2.9), ax.c2p(th_hat + 1 / np.sqrt(info), 2.9), buff=0,
                            color=th.INK_3, stroke_width=2.5, tip_length=0.14)
        w_tag = kit.math_label(r"\propto 1/\sqrt{n}", size=th.SIZE_LABEL, color=th.INK_3).next_to(width, RIGHT,
                                                                                               buff=0.1)
        key = kit.legend([(r"f(y \mid \theta)\pi(\theta) \text{, normalised}", self.colors[1]),
                          (r"\text{Gaussian at } \hat\theta \text{, curvature } nI(\hat\theta)", self.color)])
        plot = VGroup(ax, integrand, gauss, width, w_tag)
        rows = [["Exact", f"${exact:.2f}$"], ["Laplace", f"${lap:.2f}$"], [r"BIC, $-2\hat\ell + \log n$",
                                                                          f"${bic:.2f}$"]]
        tab = kit.table(rows, header=[r"$-2\log p(y \mid M)$", ""], align=["l", "r"])
        cap = kit.prose(rf"21 successes in 30 trials, uniform prior.", size=th.SIZE_LABEL, color=th.INK_3,
                        width=None)
        side = VGroup(key, cap, tab).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        foot = kit.prose(r"$k\log n$ comes from the volume the approximation gives the parameter space, not from an "
                         r"optimism correction. It exceeds $2k$ once $n > e^2 \approx 7.4$.", size=th.SIZE_SMALL,
                         color=th.INK_2, width=12.4)
        col = VGroup(f, row, foot).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "BIC targets a different quantity: the marginal likelihood of the model, with the parameter integrated "
            "out against a prior. "
            "A Laplace approximation expands the log-likelihood to second order around its maximum. "
            "The integrand becomes a Gaussian bump whose width shrinks like one over root n, set by the curvature "
            "n times the Fisher information. "
            "Integrating it in closed form and keeping only the terms that grow with n leaves minus twice the "
            "maximised log-likelihood plus k log n. "
            "For 21 successes in 30 trials, the exact value, the Laplace value, and BIC all land near 40. "
            "The log n penalty measures volume in parameter space, not optimism."
        ) as t:
            self.play(Write(f[0]), run_time=1.2)
            t.wait_until("A Laplace approximation")
            self.play(Create(ax), FadeIn(integrand), FadeIn(key[0]), FadeIn(cap), run_time=1.0)
            t.wait_until("The integrand becomes")
            self.play(Create(gauss.curve), FadeIn(key[1]), GrowFromCenter(width), FadeIn(w_tag), run_time=1.2)
            t.wait_until("Integrating it")
            self.play(FadeIn(f[1]), Write(f[2]), run_time=1.2)
            t.wait_until("For 21 successes")
            self.play(FadeIn(tab), run_time=0.9)
            t.wait_until("The log n penalty")
            self.play(FadeIn(foot), run_time=0.7)

    def consistency(self):
        self.slide("consistency", "BIC is consistent; AIC is not",
                   book_section="s-bic-as-a-laplace-approximation-to-the-marginal-likelihood")
        ax = kit.axes([1, 4, 1], [0, 0.2, 0.05], width=7.4, height=3.6, y_numbers=[0, 0.05, 0.1, 0.15, 0.2],
                      decimals=2)
        ticks = log_axis_x(ax, [10, 100, 1000, 10000], ["10", "100", "1000", "10^4"])
        xl = kit.math_label(r"n", size=th.SIZE_LABEL).next_to(ticks, DOWN, buff=0.1).align_to(ax, RIGHT)
        aic_p = stats.chi2.sf(2, 1)
        aic = Line(ax.c2p(1, aic_p), ax.c2p(4, aic_p), color=self.colors[1], stroke_width=th.STROKE_CURVE)
        bic = ax.plot(lambda lg: stats.chi2.sf(np.log(10 ** lg), 1), x_range=[1, 4, 0.01], color=self.color,
                      stroke_width=th.STROKE_CURVE)
        l_aic = kit.math_label(rf"\text{{AIC: }} P(\chi^2_1 > 2) = {aic_p:.3f}", size=th.SIZE_LABEL,
                               color=self.colors[1]).next_to(ax.c2p(2.5, aic_p), UP, buff=0.12)
        l_bic = kit.math_label(r"\text{BIC: } P(\chi^2_1 > \log n) \to 0", size=th.SIZE_LABEL, color=self.color)
        l_bic.next_to(ax.c2p(3.0, stats.chi2.sf(np.log(1000), 1)), UR, buff=0.12)
        ylab = kit.label("chance of keeping one useless parameter", size=th.SIZE_LABEL, color=th.INK_3)
        plot = VGroup(ax, ticks, xl, aic, bic, l_aic, l_bic)
        ylab.next_to(plot, UP, buff=0.2).align_to(plot, LEFT)
        side = VGroup(
            kit.prose(r"True model among the candidates; a rival adds one parameter that is truly zero. With "
                      r"$\sigma$ known, twice the log-likelihood gain is exactly $\chi^2_1$.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=4.4),
            kit.prose(r"AIC keeps a positive chance of the larger model forever; BIC's penalty eventually "
                      r"overwhelms any spurious gain.", size=th.SIZE_SMALL, color=th.INK_2, width=4.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(VGroup(ylab, plot), side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Because AIC and BIC estimate different things, they disagree as n grows, and neither is a bug. "
            "Suppose the true model is among the candidates, and a rival adds one parameter that is truly zero. "
            "Twice the gain in log-likelihood is then chi-square with one degree of freedom. "
            "AIC picks the larger model when that gain beats 2, which happens about 16 percent of the time, at "
            "every sample size. "
            "BIC needs it to beat log n, and that chance goes to zero. "
            "BIC is consistent: it selects the true model with probability tending to one."
        ) as t:
            self.play(Create(ax), FadeIn(ticks), FadeIn(xl), FadeIn(ylab), FadeIn(side[0]), run_time=1.0)
            t.wait_until("AIC picks")
            self.play(Create(aic), FadeIn(l_aic), run_time=1.0)
            t.wait_until("BIC needs")
            self.play(Create(bic), FadeIn(l_bic), run_time=1.4)
            t.wait_until("BIC is consistent")
            self.play(FadeIn(side[1]), run_time=0.7)

    def yang(self):
        self.slide("trade-off", "No penalty does both", book_section="s-the-consistency-efficiency-trade-off")
        box = kit.callout(
            "theorem",
            r"No model-selection procedure, penalised or data-driven, can be simultaneously \textbf{consistent} for "
            r"identifying the true model and asymptotically \textbf{minimax-rate optimal} for estimation risk. "
            r"Bayesian model averaging cannot be minimax-rate optimal either.",
            self.tier,
            title="Yang (2005)",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        left = kit.callout("note", r"Consistency needs a penalty that grows fast enough in $n$ to rule out every "
                                   r"overfit model, so it sometimes rejects a useful larger model at finite $n$.",
                           self.tier, title="BIC-like", width=6.0, size=th.SIZE_SMALL)
        right = kit.callout("note", r"Risk optimality needs a penalty small enough to keep a larger model whenever it "
                                    r"helps, so it picks overly complex models with positive probability forever.",
                            self.tier, title="AIC-like", width=6.0, size=th.SIZE_SMALL)
        pair = VGroup(left, right).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        foot = kit.prose(r"The goals need different \textit{rates}. A better constant does not reconcile them.",
                         size=th.SIZE_SMALL, color=self.color, width=None)
        col = VGroup(box, pair, foot).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Could a cleverer penalty have both properties? "
            "Yang showed in 2005 that it cannot. "
            "No selection procedure can be consistent for finding the true model and also minimax-rate optimal for "
            "estimation risk, and Bayesian model averaging cannot be minimax-rate optimal either. "
            "Consistency needs a penalty that grows fast enough to rule out every overfit model. "
            "Risk optimality needs a penalty small enough to keep a larger model whenever it buys a real "
            "reduction in error. "
            "The two goals need different rates, and no choice of constant reconciles them."
        ) as t:
            t.wait_until("Yang showed")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Consistency needs")
            self.play(FadeIn(left, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Risk optimality")
            self.play(FadeIn(right, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The two goals")
            self.play(FadeIn(foot), run_time=0.6)

    def cv_bias(self):
        self.slide("cv-bias", "Reusing folds to select and to report",
                   book_section="s-cross-validation-as-an-estimator-and-where-it-strains")
        vals = [("Reported: minimum CV error", 0.90, th.BAD), ("True test error of the choice", 1.18, th.INK_3),
                ("Nested CV estimate", 1.23, self.color)]
        ax = kit.axes([0, 3.3, 1], [0, 1.4, 0.2], width=6.4, height=3.6, y_numbers=[0, 0.4, 0.8, 1.2], decimals=1)
        bars, tags, names = VGroup(), VGroup(), VGroup()
        for i, (name, v, col) in enumerate(vals):
            x = 0.6 + 1.05 * i
            rect = Rectangle(width=ax.x_axis.get_unit_size() * 0.7, height=v * ax.y_axis.get_unit_size(),
                             fill_color=col, fill_opacity=0.35, stroke_color=col, stroke_width=2)
            rect.move_to(ax.c2p(x, 0), aligned_edge=DOWN)
            bars.add(rect)
            tags.add(kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL, color=col).next_to(rect, UP, buff=0.08))
            names.add(kit.prose(name, size=th.SIZE_LABEL - 2, color=th.INK_3, width=1.9, align="center")
                      .next_to(ax.c2p(x, 0), DOWN, buff=0.15))
        floor = DashedLine(ax.c2p(0, 1), ax.c2p(3.3, 1), color=th.INK_4, stroke_width=2)
        f_tag = kit.label("irreducible error 1", size=th.SIZE_LABEL - 2, color=th.INK_4)
        f_tag.next_to(ax.c2p(3.3, 1), RIGHT, buff=0.12)
        plot = VGroup(ax, floor, f_tag, bars, tags, names)
        side = VGroup(
            kit.prose(r"Pure-noise response, $n = 40$, 50 candidate one-predictor models, 5-fold CV; 400 data sets.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=4.6),
            kit.prose(r"The selection step already searched for the folds' best performer, so its CV error is "
                      r"optimistic, exactly as training error is.", size=th.SIZE_SMALL, color=th.INK_2, width=4.6),
            kit.prose(r"Nested CV repeats the whole selection inside each outer training fold, at $k$ times the "
                      r"cost.", size=th.SIZE_SMALL, color=self.color, width=4.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        foot = kit.prose(r"Comparisons strain too: a difference of two noisy CV estimates can be smaller than the "
                         r"procedure's own variability (Lei's stability theory).", size=th.SIZE_SMALL, color=th.INK_3,
                         width=12.4)
        col = VGroup(row, foot).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Cross-validation estimates the risk of a fitting procedure, and its reliability rests on how stable "
            "that procedure is. "
            "Reuse the same folds to choose among candidates and to report the error, and the report is "
            "optimistic. "
            "Here the response is pure noise, and fifty candidate predictors compete. "
            "The winning model's cross-validated error averages 0.9, below the irreducible error of 1. "
            "Its true test error is about 1.18. "
            "Nested cross-validation, with the whole selection repeated inside each outer fold, gives an honest "
            "1.23. "
            "Comparisons strain as well: a gap between two close models can be smaller than the procedure's own "
            "variability."
        ) as t:
            self.play(Create(ax), Create(floor), FadeIn(f_tag), FadeIn(names), run_time=1.0)
            t.wait_until("Here the response")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("The winning model")
            self.play(GrowFromEdge(bars[0], DOWN), FadeIn(tags[0]), FadeIn(side[1]), run_time=0.9)
            t.wait_until("Its true test")
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(tags[1]), run_time=0.8)
            t.wait_until("Nested cross-validation")
            self.play(GrowFromEdge(bars[2], DOWN), FadeIn(tags[2]), FadeIn(side[2]), run_time=0.9)
            t.wait_until("Comparisons strain")
            self.play(FadeIn(foot), run_time=0.7)

    def ridge_bayes(self):
        self.slide("ridge-bayes", "Ridge is a posterior mean", book_section="s-ridge-as-a-bayes-estimator")
        d = kit.Derivation(
            [
                r"y \mid X, \beta \sim N(X\beta, \sigma^2 I), \quad \beta \sim N(0, \tau^2 I)",
                r"\log \pi(\beta \mid y) &= -\tfrac{1}{2\sigma^2}\lVert y - X\beta\rVert^2 - "
                r"\tfrac{1}{2\tau^2}\lVert\beta\rVert^2 + \text{const}",
                r"\arg\max &= \arg\min\ \lVert y - X\beta\rVert^2 + \tfrac{\sigma^2}{\tau^2}\lVert\beta\rVert^2",
                r"\lambda &= \sigma^2/\tau^2",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.38,
        )
        sxx, sigma, tau2, ols = 10.0, 1.0, 0.25, 1.2
        lam = sigma ** 2 / tau2
        post_mean = sxx * ols / (sxx + lam)
        post_sd = np.sqrt(sigma ** 2 / (sxx + lam))
        ax = kit.axes([-1.5, 2.5, 0.5], [0, 1.8, 0.5], width=5.6, height=2.6, show_y_axis=False,
                      x_numbers=[-1, 0, 1, 2], x_label=r"\beta")
        prior = kit.density(ax, lambda v: stats.norm.pdf(v, 0, np.sqrt(tau2)), color=th.INK_4, fill_opacity=0.08)
        lik = kit.density(ax, lambda v: stats.norm.pdf(v, ols, sigma / np.sqrt(sxx)), color=self.colors[1],
                          fill_opacity=0.08)
        post = kit.density(ax, lambda v: stats.norm.pdf(v, post_mean, post_sd), color=self.color, fill_opacity=0.2)
        m_line = kit.vline(ax, post_mean, 1.65, color=self.color)
        key = kit.legend([(r"\text{prior } N(0, 0.25)", th.INK_4), (r"\text{likelihood, OLS } 1.2", self.colors[1]),
                          (rf"\text{{posterior, mean }} {post_mean:.3f}", self.color)])
        plot = VGroup(ax, prior, lik, post, m_line)
        calc = kit.formula(rf"\hat\beta_{{\text{{ridge}}}} = \frac{{\sum x_i y_i}}{{\sum x_i^2 + \lambda}} = "
                           rf"\frac{{12}}{{10 + 4}} = {post_mean:.3f}", size=th.SIZE_MATH_SMALL - 4, color=self.color)
        side = VGroup(key, calc).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        low = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        col = VGroup(d, low).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Give the coefficients an independent Gaussian prior with variance τ², and keep Gaussian errors. "
            "The posterior is Gaussian by conjugacy, so its mean equals its mode. "
            "The log posterior is minus the residual sum of squares over 2 σ², minus the squared length of β over "
            "2 τ². "
            "Maximising it is the ridge problem, with λ equal to σ² over τ². "
            "Here is one predictor: a prior with variance a quarter, so λ is 4, and least squares at 1.2. "
            "The posterior mean, 0.857, is exactly the ridge estimate. "
            "So the penalty has a frequentist justification, reduced variance, and a Bayesian one at once."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The log posterior")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Maximising it")
            self.play(d.show(2), run_time=1.0)
            self.play(d.show(3), run_time=0.8)
            t.wait_until("Here is one predictor")
            self.play(Create(ax), FadeIn(prior), FadeIn(lik), FadeIn(key[0]), FadeIn(key[1]), run_time=1.2)
            t.wait_until("The posterior mean")
            self.play(FadeIn(post), Create(m_line), FadeIn(key[2]), Write(calc), run_time=1.4)

    def restricted_eigenvalue(self):
        self.slide("restricted-eigenvalue", "The restricted eigenvalue condition",
                   book_section="s-lasso-theory-the-restricted-eigenvalue-condition-and-the-oracle-inequality")
        f = kit.formula(r"\frac{\lVert X\delta\rVert^2}{n\lVert\delta\rVert^2} \ge \kappa > 0 \quad \text{for every "
                        r"} \delta \text{ with } \lVert\delta_{S^c}\rVert_1 \le c\,\lVert\delta_S\rVert_1",
                        size=th.SIZE_MATH_SMALL - 2)
        ax = kit.axes([-2, 2, 1], [-2, 2, 1], width=4.2, height=4.2, x_numbers=[-1, 1], y_numbers=[-1, 1],
                      x_label=r"\delta_1", y_label=r"\delta_2")
        o = ax.c2p(0, 0)
        # The cone |d2| <= 3|d1|, clipped to the box [-2, 2]^2.
        right = Polygon(o, ax.c2p(2 / 3, 2), ax.c2p(2, 2), ax.c2p(2, -2), ax.c2p(2 / 3, -2), fill_color=self.color,
                        fill_opacity=0.18, stroke_width=0)
        left = Polygon(o, ax.c2p(-2 / 3, 2), ax.c2p(-2, 2), ax.c2p(-2, -2), ax.c2p(-2 / 3, -2), fill_color=self.color,
                       fill_opacity=0.18, stroke_width=0)
        edges = VGroup(Line(ax.c2p(-2 / 3, -2), ax.c2p(2 / 3, 2), color=self.color, stroke_width=2),
                       Line(ax.c2p(-2 / 3, 2), ax.c2p(2 / 3, -2), color=self.color, stroke_width=2))
        null = Line(ax.c2p(0.5, -2), ax.c2p(-0.5, 2), color=th.BAD, stroke_width=4)
        # Above the box, clear of the y-axis, the cone edges, and the shading.
        n_tag = kit.math_label(r"X\delta = 0", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(-0.5, 2), UP,
                                                                                       buff=0.15)
        n_tag.align_to(ax.c2p(-0.35, 0), RIGHT)
        c_tag = kit.label("cone", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD).move_to(ax.c2p(1.35, 0.6))
        plot = VGroup(ax, right, left, edges, null, n_tag, c_tag)
        side = VGroup(
            kit.prose(r"Toy case: $n = 1$, $p = 2$, $X = (4, 1)$, $S = \{1\}$, $c = 3$.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=5.6),
            kit.prose(r"$X^\top X$ is singular, as it is whenever $p > n$: the direction $(-1, 4)$ has "
                      r"$X\delta = 0$.", size=th.SIZE_SMALL, color=th.BAD, width=5.6),
            kit.prose(r"But that direction is not approximately sparse. Over the cone the ratio is at least "
                      r"$1/10$, at $\delta = (1, -3)$.", size=th.SIZE_SMALL, color=self.color, width=5.6),
            kit.prose(r"The condition asks for good behaviour only where sparse errors live, so it can hold with "
                      r"$p \gg n$.", size=th.SIZE_SMALL, color=th.INK_2, width=5.6),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        col = VGroup(f, row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Least squares needs X transpose X invertible, which fails whenever p exceeds n. "
            "The lasso's guarantees ask for less. "
            "The restricted eigenvalue condition bounds the quadratic form away from zero only on a cone of "
            "approximately sparse directions, those whose l 1 mass off the support is at most a constant multiple "
            "of their mass on it. "
            "In this toy case with one observation and two coefficients, X has a null direction. "
            "But that direction lies outside the cone, and on the cone the ratio never drops below a tenth. "
            "That is why the condition can hold even when p is far larger than n."
        ) as t:
            t.wait_until("The restricted eigenvalue")
            self.play(Write(f), run_time=1.6)
            t.wait_until("In this toy case")
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            self.play(Create(null), FadeIn(n_tag), FadeIn(side[1]), run_time=1.0)
            t.wait_until("But that direction")
            self.play(FadeIn(right), FadeIn(left), Create(edges), FadeIn(c_tag), FadeIn(side[2]), run_time=1.2)
            t.wait_until("That is why")
            self.play(FadeIn(side[3]), run_time=0.7)

    def oracle(self):
        self.slide("oracle", "The oracle inequality",
                   book_section="s-lasso-theory-the-restricted-eigenvalue-condition-and-the-oracle-inequality")
        f = kit.formula(r"\frac{1}{n}\lVert X(\hat\beta_{\text{lasso}} - \beta^\star)\rVert^2 = "
                        r"O\!\left(\frac{s\log p}{n}\right) \ \text{ w.h.p., with } \lambda \asymp "
                        r"\sigma\sqrt{\log p/n}", size=th.SIZE_MATH_SMALL - 2)
        lg = [np.log10(p) for p in ORACLE_P]
        ax = kit.axes([1.6, 3.0, 0.1], [0, 0.9, 0.2], width=6.6, height=3.4, y_numbers=[0, 0.2, 0.4, 0.6, 0.8],
                      decimals=1)
        ticks = log_axis_x(ax, ORACLE_P, [str(p) for p in ORACLE_P])
        xl = kit.math_label(r"p \text{ (log scale)}", size=th.SIZE_LABEL).next_to(ticks, DOWN, buff=0.1)
        xl.align_to(ax, RIGHT)

        def series(vals, color):
            pts = [ax.c2p(x, v) for x, v in zip(lg, vals)]
            return VGroup(VMobject(color=color, stroke_width=3).set_points_as_corners(pts),
                          VGroup(*[Dot(p, radius=0.07, color=color) for p in pts]))

        lasso = series(ORACLE_LASSO, self.color)
        ols = series(ORACLE_OLS, self.colors[1])
        rate = series([2.3 * 5 * np.log(p) / 100 for p in ORACLE_P], th.INK_4)
        rate[0].set_stroke(width=2)
        key = kit.legend([(r"\text{lasso}", self.color), (r"\text{oracle OLS on } S", self.colors[1]),
                          (r"2.3 \times s\log p/n", th.INK_4)])
        # In the empty band between the oracle line (about 0.05) and the lasso line (above 0.4).
        key.next_to(ax.c2p(3.0, 0.1), UL, buff=0.1)
        plot = VGroup(ax, ticks, xl, lasso, ols, rate, key)
        side = VGroup(
            kit.prose(r"$n = 100$, $s = 5$, $\sigma = 1$; 100 data sets per $p$.", size=th.SIZE_SMALL, color=th.INK_3,
                      width=4.4),
            kit.prose(r"The oracle, who knows $S$, pays $s/n = 0.05$ whatever $p$ is.", size=th.SIZE_SMALL,
                      color=self.colors[1], width=4.4),
            kit.prose(r"The lasso grows with $\log p$: the price of searching for which variables matter.",
                      size=th.SIZE_SMALL, color=self.color, width=4.4),
            kit.prose(r"The debiased lasso (2014) restores valid intervals.", size=th.SIZE_SMALL, color=th.INK_3,
                      width=4.4),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        col = VGroup(f, row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Under the restricted eigenvalue condition, with λ of order σ root log p over n, Bickel, Ritov, and "
            "Tsybakov showed in 2009 that the lasso's prediction error is of order s log p over n with high "
            "probability. "
            "An oracle who knew the support would run least squares on those s variables and pay s over n. "
            "Here that oracle error stays at about 0.05 as p grows from 50 to 800. "
            "The lasso's error grows, and it tracks a constant times s log p over n. "
            "The extra log p is the price of not knowing which variables matter. "
            "Shrinkage does break classical inference, and the debiased lasso adds back a correction to recover "
            "valid intervals."
        ) as t:
            self.play(Write(f), run_time=1.6)
            t.wait_until("An oracle who")
            self.play(Create(ax), FadeIn(ticks), FadeIn(xl), FadeIn(side[0]), run_time=0.9)
            t.wait_until("Here that oracle")
            self.play(Create(ols[0]), FadeIn(ols[1]), FadeIn(key[1]), FadeIn(side[1]), run_time=1.0)
            t.wait_until("The lasso's error grows")
            self.play(Create(lasso[0]), FadeIn(lasso[1]), FadeIn(key[0]), run_time=1.0)
            self.play(Create(rate[0]), FadeIn(rate[1]), FadeIn(key[2]), run_time=0.8)
            t.wait_until("The extra log p")
            self.play(FadeIn(side[2]), run_time=0.6)
            t.wait_until("Shrinkage does")
            self.play(FadeIn(side[3]), run_time=0.6)

    def shao(self):
        self.slide("shao", "Leave-one-out keeps the extra variable", book_section="s-where-the-conditions-bite")
        ax = kit.axes([0, 4.4, 1], [0, 0.25, 0.05], width=6.4, height=3.4, y_numbers=[0, 0.05, 0.1, 0.15, 0.2],
                      decimals=2)
        bars, tags, names = VGroup(), VGroup(), VGroup()
        for i, (n, pr) in enumerate(zip(SHAO_N, SHAO_P)):
            x = 0.6 + 1.05 * i
            rect = Rectangle(width=ax.x_axis.get_unit_size() * 0.65, height=pr * ax.y_axis.get_unit_size(),
                             fill_color=self.color, fill_opacity=0.35, stroke_color=self.color, stroke_width=2)
            rect.move_to(ax.c2p(x, 0), aligned_edge=DOWN)
            bars.add(rect)
            tags.add(kit.math_label(f"{pr:.3f}", size=th.SIZE_LABEL - 2, color=self.color).next_to(rect, UP,
                                                                                                buff=0.08))
            names.add(kit.math_label(f"n = {n}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(x, 0), DOWN, buff=0.18))
        ref = DashedLine(ax.c2p(0, 0.157), ax.c2p(4.4, 0.157), color=th.INK_4, stroke_width=2)
        r_tag = kit.label("AIC's limit 0.157", size=th.SIZE_LABEL - 2, color=th.INK_4)
        r_tag.next_to(ax.c2p(4.4, 0.157), RIGHT, buff=0.12)
        ylab = kit.label("P(leave-one-out keeps a null variable)", size=th.SIZE_LABEL, color=th.INK_3)
        plot = VGroup(ax, bars, tags, names, ref, r_tag)
        ylab.next_to(plot, UP, buff=0.2).align_to(plot, LEFT)
        side = VGroup(
            kit.prose(r"Nested linear models: the true one, and one with an extra null predictor. 4000 data sets "
                      r"per $n$.", size=th.SIZE_SMALL, color=th.INK_3, width=4.6),
            kit.prose(r"Shao (1993): leave-one-out picks the overly large model with probability bounded away from "
                      r"zero.", size=th.SIZE_SMALL, color=th.INK_2, width=4.6),
            kit.prose(r"Training sets of size $n - 1$ are nearly the whole sample. Consistency needs the held-out "
                      r"fraction to grow with $n$.", size=th.SIZE_SMALL, color=self.color, width=4.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(VGroup(ylab, plot), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Here is where the conditions bite. "
            "Leave-one-out cross-validation is not consistent for choosing between nested linear models. "
            "Shao showed in 1993 that it picks an overly large model with probability bounded away from zero. "
            "In simulation the rate stays near 15 percent from 20 observations to two thousand, close to AIC's "
            "limit. "
            "The training sets of size n minus 1 are so similar to the full sample that the procedure behaves "
            "like an in-sample criterion. "
            "Consistent selection by cross-validation needs the held-out fraction to grow with n."
        ) as t:
            self.play(Create(ax), FadeIn(names), FadeIn(ylab), FadeIn(side[0]), run_time=1.0)
            t.wait_until("Shao showed")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("In simulation")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.25), FadeIn(tags), run_time=1.6)
            self.play(Create(ref), FadeIn(r_tag), run_time=0.7)
            t.wait_until("Consistent selection")
            self.play(FadeIn(side[2]), run_time=0.7)

    def post_selection(self):
        self.slide("post-selection", "Selection changes the distribution", book_section="s-where-the-conditions-bite")
        ax = kit.axes([0, 2.4, 1], [0, 1.0, 0.25], width=4.4, height=3.4, y_numbers=[0, 0.25, 0.5, 0.75, 1],
                      decimals=2)
        vals = [("nominal", 0.95, th.INK_4), ("after selecting", 0.596, th.BAD)]
        bars, tags, names = VGroup(), VGroup(), VGroup()
        for i, (name, v, col) in enumerate(vals):
            x = 0.65 + 1.1 * i
            rect = Rectangle(width=ax.x_axis.get_unit_size() * 0.7, height=v * ax.y_axis.get_unit_size(),
                             fill_color=col, fill_opacity=0.35, stroke_color=col, stroke_width=2)
            rect.move_to(ax.c2p(x, 0), aligned_edge=DOWN)
            bars.add(rect)
            tags.add(kit.math_label(f"{v:.3f}".rstrip("0"), size=th.SIZE_LABEL, color=col).next_to(rect, UP,
                                                                                                   buff=0.08))
            names.add(kit.label(name, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(x, 0), DOWN, buff=0.18))
        ylab = kit.label("coverage of a 95% interval", size=th.SIZE_LABEL, color=th.INK_3)
        plot = VGroup(ax, bars, tags, names)
        ylab.next_to(plot, UP, buff=0.2).align_to(plot, LEFT)
        cap = kit.prose(r"10 null predictors, $n = 50$: keep the largest $|t|$, report its usual interval.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=4.6)
        left = VGroup(ylab, plot, cap).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        notes = VGroup(
            kit.callout("warning", r"Selection changes the statistic's law. Lee, Sun, Sun, and Taylor (2016) "
                                   r"condition on the selection event.", self.tier,
                        title="Testing after selecting", width=6.8, size=th.SIZE_SMALL),
            kit.callout("warning", r"The lasso may pick either of two near-twins; the theory bounds only prediction "
                                   r"error.", self.tier, title="Strong collinearity", width=6.8, size=th.SIZE_SMALL),
            kit.callout("warning", r"Otherwise it converges to the candidate closest in Kullback-Leibler divergence.",
                        self.tier, title="BIC needs the truth among the candidates", width=6.8, size=th.SIZE_SMALL),
        ).arrange(DOWN, buff=0.25)
        row = VGroup(left, notes).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Three more conditions are easy to forget. "
            "Testing a coefficient after selecting it, with ordinary theory, is invalid. "
            "Pick the most significant of ten useless predictors and report its usual 95 percent interval: it "
            "covers the truth only about 60 percent of the time. "
            "Exact post-selection inference repairs this by conditioning on the selection event. "
            "Under strong collinearity, the lasso can pick either of two near-identical predictors, and the theory "
            "says nothing about which. "
            "And BIC's consistency needs the true model among the candidates."
        ) as t:
            self.play(Create(ax), FadeIn(names), FadeIn(ylab), FadeIn(cap), run_time=0.9)
            t.wait_until("Pick the most")
            self.play(GrowFromEdge(bars[0], DOWN), FadeIn(tags[0]), run_time=0.7)
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(tags[1]), run_time=0.8)
            t.wait_until("Exact post-selection")
            self.play(FadeIn(notes[0], shift=UP * 0.1), run_time=0.8)
            t.wait_until("Under strong")
            self.play(FadeIn(notes[1], shift=UP * 0.1), run_time=0.8)
            t.wait_until("And BIC's")
            self.play(FadeIn(notes[2], shift=UP * 0.1), run_time=0.8)
