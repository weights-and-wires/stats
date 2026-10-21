"""Chapter 23a, postgraduate tier: random effects, BLUP, REML, boundary tests, partial pooling.

Teaches from content/chapters/23a-mixed-and-hierarchical-models/postgrad.md.
Checked with numpy and scipy:
- Batches (m = 5, n = 4): means 68, 59, 71, 63, 56; grand mean 63.4;
  SSA = 612.8, SSE = 248; MSA = 153.2 on 4 df, MSE = 16.533 on 15 df;
  sigma_u^2 hat = (153.2 - 16.533)/4 = 34.17; rho hat = 0.674;
  F = 9.266, p = 0.00056.
- BLUP factor 1 - 1/F = 0.8921; predictions 67.50, 59.47, 70.18, 63.04, 56.80
  (batch 3: 63.4 + 0.892 x 7.6 = 70.18; batch 5: 56.80).
- ML estimate [(1 - 1/m) MSA - MSE]/n = 26.51 (confirmed by numerical
  maximisation of the profile likelihood), against REML 34.17.
- Likelihood ratio statistic for sigma_u^2 = 0 at the ML fit: 9.119; mixture
  p-value 0.00126 (0.0013), naive chi-square-1 p-value 0.00253 (0.0025).
  chi2_1 upper 0.10 point 2.706 (2.71); upper 0.05 point 3.841 (3.84).
  P(max(Z,0)^2 = 0) = 0.4998 in 2e6 draws.
- Boundary failure case m = 5, n = 4: P(F_{4,15} <= 1.25) = 0.6676 (0.668).
- Eight schools: precision-weighted mean 7.686 (7.69); Q = 4.707 on 7 df;
  posterior of tau on a grid: median 5.24 (5.2), 97.5th percentile 20.72
  (20.7); school A posterior mean 11.40 (11.4), sd 8.34 (8.3).
- Empirical Bayes weights: (m-3) MSE/SSA = 0.0540 (0.054), (m-1) MSE/SSA =
  0.1079 (0.108).
- Logistic random intercept: c = 16 sqrt(3)/(15 pi) = 0.5881 (0.588);
  1/sqrt(1 + c^2 sigma_u^2) with sigma_u = 2 is 0.6477 (0.65).
"""

from manim import *
from scipy import stats

import re

import numpy as np

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

BATCHES = np.array(
    [[62, 70, 66, 74], [58, 63, 55, 60], [71, 66, 75, 72], [64, 59, 68, 61], [54, 61, 57, 52]], dtype=float
)
MEANS = BATCHES.mean(axis=1)  # 68, 59, 71, 63, 56
GRAND = 63.4
FACTOR = 0.8920800696257615  # 1 - 1/F
BLUP = GRAND + FACTOR * (MEANS - GRAND)

SCHOOL_Y = np.array([28, 8, -3, 7, -1, 1, 18, 12], dtype=float)
SCHOOL_S = np.array([15, 10, 16, 11, 9, 11, 10, 18], dtype=float)


def school_a_given_tau(tau: float) -> float:
    """E[theta_A | tau, y] under the flat prior on mu."""
    w = 1 / (SCHOOL_S**2 + tau**2)
    mu = (w * SCHOOL_Y).sum() / w.sum()
    b = SCHOOL_S[0] ** 2 / (SCHOOL_S[0] ** 2 + tau**2)
    return (1 - b) * SCHOOL_Y[0] + b * mu


# Spoken forms for this lecture's acronyms, applied through `say=`.
_SAY = [(r"\bBLUP\b", "blup"), (r"\bREML\b", "R E M L"), (r"\bGLS\b", "G L S"), (r"\bANOVA\b", "anova")]


def _voice(text: str) -> str:
    out = []
    for sentence in split_sentences(text):
        for pat, rep_ in _SAY:
            sentence = re.sub(pat, rep_, sentence)
        out.append(spoken(sentence))
    return " ".join(out)


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kw):
        return super().narrate(text, say=say if say is not None else _voice(text), **kw)

    def construct(self):
        self.title_slide(
            narration=(
                "Mixed and hierarchical models. "
                "What do you do when observations come in groups that share something you never measured?"
            )
        )
        self.one_way_model()
        self.mean_squares()
        self.batches()
        self.mixed_model()
        self.blup_henderson()
        self.shrinkage()
        self.reml()
        self.boundary()
        self.schools_model()
        self.partial_pooling()
        self.empirical_bayes()
        self.glmm()
        self.conditions()
        self.closing_slide(
            [
                r"A random effect makes the variance component the target.",
                r"BLUP shrinks each group towards the mean; REML estimates without the bias.",
                r"Test $\sigma_u^2 = 0$ against a boundary mixture, not $\chi^2_1$.",
                r"Hierarchical Bayes reaches the same shrinkage, with the uncertainty in $\tau$.",
            ],
            narration=(
                "A random effect is a group coefficient with a distribution, and its variance is what you estimate. "
                "The best linear unbiased predictor shrinks each group towards the grand mean, and REML estimates "
                "the variance components without the downward bias. "
                "A test of a zero variance component sits on a boundary, so its null distribution is a mixture. "
                "And hierarchical Bayes reaches the same shrinkage while carrying the uncertainty in tau. "
                "The next chapter asks what happens when a study ends before the event."
            ),
            stepping_up=(
                "This chapter has no research tier. Its open questions live in neighbouring chapters: "
                "regularisation, Monte Carlo, and empirical Bayes at scale."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def one_way_model(self):
        self.slide("one-way-model", "Groups share something unmeasured",
                   book_section="s-the-one-way-random-effects-model")
        fixed = VGroup(
            kit.label("Fixed", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD),
            kit.prose(r"the levels are the ones you care about, such as three named drugs", size=th.SIZE_SMALL,
                      width=None),
        ).arrange(RIGHT, buff=0.3)
        rand = VGroup(
            kit.label("Random", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD),
            kit.prose(r"the levels are a sample from a population, such as five batches", size=th.SIZE_SMALL,
                      width=None),
        ).arrange(RIGHT, buff=0.3)
        types = VGroup(fixed, rand).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        model = kit.formula(r"Y_{ij}", r"=", r"\mu", r"+", r"u_i", r"+", r"\varepsilon_{ij}", size=th.SIZE_MATH)
        model[4].set_color(self.color)
        model[6].set_color(self.colors[1])
        dists = kit.prose(
            r"$u_i \sim N(0, \sigma_u^2)$ and $\varepsilon_{ij} \sim N(0, \sigma^2)$, all independent.",
            size=th.SIZE_SMALL, width=None)
        rho = kit.formula(
            r"\operatorname{Cov}(Y_{ij}, Y_{ik}) = \sigma_u^2, \qquad "
            r"\rho = \frac{\sigma_u^2}{\sigma_u^2 + \sigma^2}",
            size=th.SIZE_MATH_SMALL, color=self.color)
        col = VGroup(types, model, dists, rho).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "A factor's effects are fixed when the levels in the data are the ones you care about, "
            "such as three named drugs. "
            "They are random when the levels are a sample from a population you want to describe, "
            "such as five of a plant's batches. "
            "A random factor costs one parameter, the between-group variance, instead of m minus 1. "
            "The one-way model writes each response as a grand mean, plus a group effect u, plus noise. "
            "Every effect and every error is independent and normal. "
            "Two observations in one group share the same u, so they covary by sigma u squared. "
            "The intraclass correlation, rho, is both their correlation and the between-group share of the variance."
        ) as t:
            self.play(FadeIn(fixed, shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("They are random")
            self.play(FadeIn(rand, shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("The one-way model")
            self.play(Write(model), run_time=1.6)
            t.wait_until("Every effect")
            self.play(FadeIn(dists), run_time=0.8)
            t.wait_until("Two observations")
            self.play(Write(rho), run_time=1.6)

    def mean_squares(self):
        self.slide("mean-squares", "Expected mean squares", book_section="s-the-one-way-random-effects-model")
        thm_body = VGroup(
            kit.formula(
                r"\frac{\mathrm{SSE}}{\sigma^2} \sim \chi^2_{m(n-1)}, \qquad "
                r"\frac{\mathrm{SSA}}{\sigma^2 + n\sigma_u^2} \sim \chi^2_{m-1}, \quad \text{independent}",
                size=th.SIZE_MATH_SMALL),
            kit.formula(
                r"\mathbb{E}[\mathrm{MSE}] = \sigma^2, \qquad \mathbb{E}[\mathrm{MSA}] = \sigma^2 + n\sigma_u^2",
                size=th.SIZE_MATH_SMALL, color=self.color),
        ).arrange(DOWN, buff=0.35)
        thm = kit.callout("theorem", thm_body, self.tier, title="Theorem (expected mean squares, balanced design)", width=12.4)
        why = kit.prose(
            r"The group means $\bar Y_{i\cdot}$ are independent $N(\mu, \sigma_u^2 + \sigma^2/n)$, "
            r"and SSE uses only within-group deviations.",
            size=th.SIZE_SMALL, width=12.0)
        est = kit.formula(
            r"\hat\sigma^2 = \mathrm{MSE}, \qquad \hat\sigma_u^2 = \frac{\mathrm{MSA} - \mathrm{MSE}}{n}",
            size=th.SIZE_MATH_SMALL)
        neg = kit.prose(
            r"Both are unbiased. $\hat\sigma_u^2 < 0$ whenever $F = \mathrm{MSA}/\mathrm{MSE} < 1$.",
            size=th.SIZE_SMALL, width=12.0)
        col = VGroup(thm, why, est, neg).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "With the same n in every group, the error sum of squares over sigma squared is chi-square with m times n minus 1 "
            "degrees of freedom. "
            "The group sum of squares, scaled by sigma squared plus n sigma u squared, is chi-square with m minus 1. "
            "So the expected mean square for error is sigma squared, and for groups it is sigma squared plus n sigma u "
            "squared. "
            "The group means are independent normals, with variance sigma u squared plus sigma squared over n. "
            "Matching moments gives the ANOVA estimators, which need this balanced design. "
            "The estimator of the group variance is a difference, so it goes negative whenever F falls below 1."
        ) as t:
            self.play(FadeIn(thm.panel), FadeIn(thm.tag), FadeIn(thm.panel), run_time=0.6)
            self.play(Write(thm_body[0]), run_time=1.8)
            t.wait_until("So the expected")
            self.play(Write(thm_body[1]), run_time=1.6)
            t.wait_until("The group means are independent")
            self.play(FadeIn(why, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Matching moments")
            self.play(Write(est), run_time=1.4)
            t.wait_until("The estimator of the group")
            self.play(FadeIn(neg, shift=UP * 0.1), run_time=0.8)

    def batch_axes(self, width=6.6, height=4.3):
        ax = kit.axes([0.4, 5.6, 1], [48, 78, 10], width=width, height=height, x_numbers=[1, 2, 3, 4, 5],
                      y_numbers=[50, 60, 70], x_label=r"\text{Batch}", y_label=r"\text{Purity}")
        return ax

    def batches(self):
        self.slide("batches", "Five batches, four measurements each", book_section="s-the-one-way-random-effects-model")
        ax = self.batch_axes()
        grand = kit.vline(ax, 0.4, 0)  # placeholder to keep types simple
        grand = DashedLine(ax.c2p(0.4, GRAND), ax.c2p(5.6, GRAND), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        glabel = kit.math_label(r"63.4", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(5.6, GRAND), UR, buff=0.08)
        dots = VGroup()
        ticks = VGroup()
        for i in range(5):
            offs = np.array([-0.18, -0.06, 0.06, 0.18])
            col = VGroup(*[Dot(ax.c2p(i + 1 + o, v), radius=0.07, color=self.colors[i % 2 == 1 and 1 or 0],
                               fill_opacity=0.9, stroke_width=0)
                           for o, v in zip(offs, BATCHES[i])])
            dots.add(col)
            ticks.add(Line(ax.c2p(i + 1 - 0.3, MEANS[i]), ax.c2p(i + 1 + 0.3, MEANS[i]), color=th.INK,
                           stroke_width=th.STROKE_CURVE))
        plot = VGroup(ax, dots, ticks, grand, glabel)
        res = VGroup(
            kit.formula(r"\mathrm{MSA} = 153.2 \ (4\ \mathrm{df})", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathrm{MSE} = 16.53 \ (15\ \mathrm{df})", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\hat\sigma_u^2 = \frac{153.2 - 16.53}{4} = 34.17", size=th.SIZE_MATH_SMALL,
                        color=self.color),
            kit.formula(r"\hat\rho = 0.674", size=th.SIZE_MATH_SMALL, color=self.color),
            kit.formula(r"F = 9.27, \quad p = 0.00056", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.34, aligned_edge=LEFT)
        row = VGroup(plot, res).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "A plant measures purity four times in each of five batches. "
            "Between batches the means differ a lot: 68, 59, 71, 63, and 56, around a grand mean of 63.4. "
            "The mean square between batches is 153, on 4 degrees of freedom. "
            "The mean square within batches is 16.5, on 15. "
            "That gives a between-batch variance of about 34, and an intraclass correlation of 0.67. "
            "The F statistic is 9.3, with a p-value of about 0.0006."
        ) as t:
            self.play(Create(ax), run_time=1.0)
            for i in range(5):
                self.play(LaggedStart(*[FadeIn(d, scale=1.4) for d in dots[i]], lag_ratio=0.15), run_time=0.45)
            t.wait_until("Between batches")
            self.play(Create(ticks), Create(grand), FadeIn(glabel), run_time=1.2)
            t.wait_until("The mean square between")
            self.play(FadeIn(res[0], shift=RIGHT * 0.1), run_time=0.6)
            t.wait_until("The mean square within")
            self.play(FadeIn(res[1], shift=RIGHT * 0.1), run_time=0.6)
            t.wait_until("That gives")
            self.play(FadeIn(res[2], shift=RIGHT * 0.1), FadeIn(res[3], shift=RIGHT * 0.1), run_time=1.0)
            t.wait_until("The F statistic")
            self.play(FadeIn(res[4], shift=RIGHT * 0.1), run_time=0.6)

    def mixed_model(self):
        self.slide("mixed-model", "The linear mixed model", book_section="s-the-linear-mixed-model")
        f1 = kit.formula(r"\mathbf y = X\boldsymbol\beta + Z\mathbf u + \boldsymbol\varepsilon", size=th.SIZE_MATH)
        f2 = kit.formula(r"\mathbf u \sim N(\mathbf 0, G), \quad \boldsymbol\varepsilon \sim N(\mathbf 0, R)",
                         size=th.SIZE_MATH_SMALL)
        f3 = kit.formula(r"\mathbf y \sim N(X\boldsymbol\beta, V), \quad V = ZGZ^\top + R",
                         size=th.SIZE_MATH_SMALL, color=self.color)
        f4 = kit.prose(r"For fixed $\boldsymbol\theta$, $\hat{\boldsymbol\beta}$ is the GLS estimator with this $V$.",
                       size=th.SIZE_SMALL, width=6.4)
        left = VGroup(f1, f2, f3, f4).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        # Block structure of V for three groups of four: sigma^2 + sigma_u^2 on the
        # diagonal, sigma_u^2 off it inside a block, and zero between groups.
        cell = 0.2
        diag_c, off_c = self.color, self.colors[1]
        grid = VGroup()
        n_cells = 12
        for r in range(n_cells):
            for c in range(n_cells):
                if r // 4 != c // 4:
                    continue
                colr = diag_c if r == c else off_c
                grid.add(Square(side_length=cell * 0.92, fill_color=colr, fill_opacity=0.9 if r == c else 0.45,
                                stroke_width=0).move_to([c * cell, -r * cell, 0]))
        frame = Square(side_length=cell * n_cells, stroke_color=th.INK_4, stroke_width=2).move_to(
            [(n_cells - 1) * cell / 2, -(n_cells - 1) * cell / 2, 0])
        block = VGroup(frame, grid)
        k1 = VGroup(Square(side_length=0.22, fill_color=diag_c, fill_opacity=0.9, stroke_width=0),
                    kit.math_label(r"\sigma_u^2 + \sigma^2", size=th.SIZE_LABEL, color=th.INK_2)).arrange(
            RIGHT, buff=0.15)
        k2 = VGroup(Square(side_length=0.22, fill_color=off_c, fill_opacity=0.45, stroke_width=0),
                    kit.math_label(r"\sigma_u^2", size=th.SIZE_LABEL, color=th.INK_2)).arrange(RIGHT, buff=0.15)
        key = VGroup(k1, k2).arrange(RIGHT, buff=0.5)
        cap = kit.prose(r"One-way blocks: $\sigma^2 I_n + \sigma_u^2 J_n$.", size=th.SIZE_LABEL, color=th.INK_3,
                        width=None)
        right = VGroup(block, key, cap).arrange(DOWN, buff=0.3)
        row = VGroup(left, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "The general model has fixed effects, X beta, random effects, Z u, and an error. "
            "The random effects have covariance G, and the errors have covariance R. "
            "Marginally, the response is normal with mean X beta and covariance V, equal to Z G Z transpose plus R. "
            "For fixed variance parameters, the fixed effects are the generalised least squares estimate with this V. "
            "In the one-way model, V is block diagonal. "
            "Inside a block, the diagonal is sigma squared plus sigma u squared, and everything else is sigma u "
            "squared. "
            "Between groups, it is zero."
        ) as t:
            self.play(Write(f1), run_time=1.4)
            t.wait_until("The random effects have")
            self.play(Write(f2), run_time=1.4)
            t.wait_until("Marginally")
            self.play(Write(f3), run_time=1.6)
            t.wait_until("For fixed variance")
            self.play(FadeIn(f4, shift=UP * 0.1), run_time=0.8)
            t.wait_until("In the one-way")
            self.play(Create(frame), run_time=0.6)
            t.wait_until("Inside a block")
            self.play(LaggedStart(*[FadeIn(g) for g in grid], lag_ratio=0.02), FadeIn(key), FadeIn(cap), run_time=2.6)

    def blup_henderson(self):
        self.slide("blup-henderson", "Predicting the group effects", book_section="s-the-linear-mixed-model")
        thm_body = VGroup(
            kit.prose(
                r"Let $G$ and $R$ be known and $\mathbf k^\top\boldsymbol\beta$ estimable. Among unbiased linear "
                r"predictors, the smallest mean squared prediction error comes from",
                size=th.SIZE_SMALL, width=11.2),
            kit.formula(r"\hat{\mathbf u} = GZ^\top V^{-1}(\mathbf y - X\hat{\boldsymbol\beta})",
                        size=th.SIZE_MATH_SMALL, color=self.color),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        thm = kit.callout("theorem", thm_body, self.tier, title="Theorem (BLUP)", width=12.4)
        hend = kit.formula(
            r"\begin{bmatrix} X^\top R^{-1}X & X^\top R^{-1}Z \\ Z^\top R^{-1}X & Z^\top R^{-1}Z + G^{-1} "
            r"\end{bmatrix}\begin{bmatrix} \hat{\boldsymbol\beta} \\ \hat{\mathbf u} \end{bmatrix} = "
            r"\begin{bmatrix} X^\top R^{-1}\mathbf y \\ Z^\top R^{-1}\mathbf y \end{bmatrix}",
            size=th.SIZE_MATH_SMALL - 4)
        ridge = kit.prose(
            r"These are the normal equations for $(\mathbf y - X\boldsymbol\beta - Z\mathbf u)^\top R^{-1}"
            r"(\cdot) + \mathbf u^\top G^{-1}\mathbf u$: BLUP is ridge regression on $\mathbf u$.",
            size=th.SIZE_SMALL, width=12.2)
        col = VGroup(thm, hend, ridge).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Suppose G and R are known, and the fixed-effect combination is estimable. "
            "Among linear predictors that are unbiased, the one with the smallest mean squared prediction error is "
            "G Z transpose V inverse, times the residual from the fitted fixed effects. "
            "Henderson's mixed model equations give both estimates at once, "
            "without inverting the full N by N matrix V. "
            "They are the normal equations of a penalised least squares problem, with penalty u transpose G inverse u. "
            "So BLUP is ridge regression on the random effects."
        ) as t:
            self.play(FadeIn(thm.panel), FadeIn(thm.tag), FadeIn(thm_body[0]), run_time=1.2)
            t.wait_until("Among linear predictors")
            self.play(Write(thm_body[1]), run_time=1.8)
            t.wait_until("Henderson's mixed")
            self.play(Write(hend), run_time=2.2)
            t.wait_until("They are the normal")
            self.play(FadeIn(ridge, shift=UP * 0.1), run_time=0.9)

    def shrinkage(self):
        self.slide("shrinkage", "Group effects shrink towards the mean", book_section="s-the-linear-mixed-model")
        ax = self.batch_axes(width=6.4, height=4.3)
        grand = DashedLine(ax.c2p(0.4, GRAND), ax.c2p(5.6, GRAND), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        raw = VGroup(*[Dot(ax.c2p(i + 1, MEANS[i]), radius=0.1, color=self.colors[1], fill_opacity=0.35,
                           stroke_width=3, stroke_color=self.colors[1]) for i in range(5)])
        pred = VGroup(*[Dot(ax.c2p(i + 1, MEANS[i]), radius=0.1, color=self.color, fill_opacity=1,
                            stroke_width=0) for i in range(5)])
        arrows = VGroup(*[Arrow(ax.c2p(i + 1, MEANS[i]), ax.c2p(i + 1, BLUP[i]), buff=0.1, color=self.color,
                                stroke_width=4, max_tip_length_to_length_ratio=0.35) for i in range(5)])
        lab3 = kit.math_label(r"71 \to 70.18", size=th.SIZE_LABEL, color=th.INK_2).next_to(
            ax.c2p(3, MEANS[2]), UP, buff=0.2)
        lab5 = kit.math_label(r"56 \to 56.80", size=th.SIZE_LABEL, color=th.INK_2).next_to(
            ax.c2p(5, MEANS[4]), DOWN, buff=0.2)
        plot = VGroup(ax, grand, raw, pred, arrows, lab3, lab5)
        right = VGroup(
            kit.formula(r"\hat u_i = \frac{n\sigma_u^2}{n\sigma_u^2 + \sigma^2}(\bar Y_{i\cdot} - \bar Y_{\cdot\cdot})",
                        size=th.SIZE_MATH_SMALL - 4),
            kit.formula(r"\frac{n\hat\sigma_u^2}{n\hat\sigma_u^2 + \hat\sigma^2} = 1 - \frac{1}{F} = 0.892",
                        size=th.SIZE_MATH_SMALL - 4, color=self.color),
            kit.prose(r"Unequal sizes: the factor is $n_i\sigma_u^2/(n_i\sigma_u^2 + \sigma^2)$, so small groups "
                      r"shrink more.", size=th.SIZE_LABEL + 2, width=5.6),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "In the balanced model, the predicted effect is the raw group deviation, multiplied by a factor below 1. "
            "The factor is n sigma u squared over n sigma u squared plus sigma squared. "
            "Plugging in the ANOVA estimates turns it into 1 minus 1 over F, which is 0.89 for the batches. "
            "Each batch mean moves towards the grand mean. "
            "Batch 3 moves from 71 to 70.18, and batch 5 from 56 to 56.80. "
            "With unequal sizes the factor depends on n i, so small groups shrink more."
        ) as t:
            self.play(Create(ax), Create(grand), FadeIn(raw), run_time=1.2)
            self.add(pred)
            self.play(FadeIn(right[0], shift=UP * 0.1), run_time=1.0)
            t.wait_until("Plugging in")
            self.play(FadeIn(right[1], shift=UP * 0.1), run_time=1.0)
            t.wait_until("Each batch mean")
            self.play(*[pred[i].animate.move_to(ax.c2p(i + 1, BLUP[i])) for i in range(5)],
                      *[GrowArrow(a) for a in arrows], run_time=2.0)
            t.wait_until("Batch 3 moves")
            self.play(FadeIn(lab3), FadeIn(lab5), run_time=0.8)
            t.wait_until("With unequal sizes")
            self.play(FadeIn(right[2], shift=UP * 0.1), run_time=0.8)

    def reml(self):
        self.slide("reml", "REML charges for the mean", book_section="s-ml-and-reml")
        why = kit.prose(
            r"Maximum likelihood treats $\hat{\boldsymbol\beta}$ as the truth, so its variance estimates are biased "
            r"down: RSS$/N$, not RSS$/(N-p)$.",
            size=th.SIZE_SMALL, width=12.0)
        lr = kit.formula(
            r"\ell_R(\boldsymbol\theta) = -\tfrac12\Big[\log\lvert V\rvert + \log\lvert X^\top V^{-1}X\rvert + "
            r"(\mathbf y - X\hat{\boldsymbol\beta})^\top V^{-1}(\mathbf y - X\hat{\boldsymbol\beta})\Big] + \text{const}",
            size=th.SIZE_MATH_SMALL - 6)
        tab = kit.table(
            [[r"ML", r"$[(1 - 1/m)\,\mathrm{MSA} - \mathrm{MSE}]/n$", r"26.51"],
             [r"REML", r"$(\mathrm{MSA} - \mathrm{MSE})/n$ when $F \ge 1$", r"34.17"]],
            header=[r"Estimator of $\sigma_u^2$", r"One-way balanced model", r"Batches"],
            align=["l", "l", "r"], size=th.SIZE_SMALL, highlight_rows=[1])
        tail = kit.prose(r"ML divides SSA by $m$, not $m-1$: the number of groups sets the bias.",
                         size=th.SIZE_SMALL, width=12.0)
        col = VGroup(why, lr, tab, tail).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Maximum likelihood treats the fitted fixed effects as if they were the truth. "
            "So it ignores the degrees of freedom spent on them, and its variance estimates are biased downwards. "
            "Restricted maximum likelihood maximises the likelihood of error contrasts, which do not involve beta. "
            "The middle term charges for the degrees of freedom spent on beta. "
            "In the balanced one-way model, REML returns the ANOVA estimate when F is at least 1. "
            "Maximum likelihood divides the group sum of squares by m rather than m minus 1. "
            "For the batches, that is 26.5 against REML's 34.2."
        ) as t:
            self.play(FadeIn(why, shift=DOWN * 0.1), run_time=1.2)
            t.wait_until("Restricted maximum")
            self.play(Write(lr), run_time=2.6)
            t.wait_until("The middle term")
            self.play(Indicate(lr, color=self.color, scale_factor=1.03), run_time=1.0)
            t.wait_until("In the balanced")
            self.play(FadeIn(tab.rules), FadeIn(tab.bands), *[FadeIn(c) for c in tab.cells[0]], run_time=0.8)
            self.play(*[FadeIn(c) for c in tab.cells[2]], run_time=0.8)
            t.wait_until("Maximum likelihood divides")
            self.play(*[FadeIn(c) for c in tab.cells[1]], FadeIn(tail), run_time=1.0)
            t.wait_until("For the batches")

    def boundary(self):
        self.slide("boundary", "A test on the boundary", book_section="s-testing-a-variance-component-on-the-boundary")
        r = kit.rng(2301)
        z = r.normal(size=20000)
        stat = np.maximum(z, 0) ** 2
        edges = np.r_[-0.5, 0.0, np.arange(0.5, 8.01, 0.5)]

        def mass(k):
            s = stat[:k]
            vals = np.where(s == 0, -0.25, s)
            counts, _ = np.histogram(vals, bins=edges)
            return counts / k

        ax = kit.axes([-0.5, 8, 2], [0, 0.55, 0.1], width=6.6, height=3.9, x_numbers=[0, 2, 4, 6, 8],
                      x_label=r"\text{statistic}", show_y_axis=False)
        hist = kit.bars(ax, edges, mass(100), color=self.color)
        curve = ax.plot(lambda x: 0.5 * 0.5 * stats.chi2.pdf(x, 1), x_range=[0.12, 8, 0.02], color=self.colors[1],
                        stroke_width=th.STROKE_CURVE)
        spike_lab = kit.prose(r"mass $\tfrac12$ at 0", size=th.SIZE_LABEL, color=th.INK_2, width=None).next_to(
            ax.c2p(0.7, 0.5), RIGHT, buff=0.1)
        crit = kit.vline(ax, 2.71, 0.3, color=th.BAD)
        crit_lab = kit.math_label(r"2.71", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(2.71, 0.3), UP, buff=0.1)
        simcap = kit.prose(r"Simulation: 20\,000 draws of $\max(Z,0)^2$, with the $\tfrac12\chi^2_1$ curve.",
                           size=th.SIZE_LABEL, color=th.INK_3, width=None).next_to(ax, DOWN, buff=0.15)
        plot = VGroup(ax, hist, curve, spike_lab, crit, crit_lab, simcap)
        right = VGroup(
            kit.prose(r"$H_0\colon \sigma_u^2 = 0$ sits on the edge of $[0, \infty)$, so Wilks' theorem fails.",
                      size=th.SIZE_SMALL, width=5.4),
            kit.formula(r"2\log\Lambda \xrightarrow{d} \tfrac12\chi^2_0 + \tfrac12\chi^2_1", size=th.SIZE_MATH_SMALL - 4,
                        color=self.color),
            kit.prose(r"The 0.05 critical value is $\chi^2_{1,0.10} = 2.71$, not $3.84$.", size=th.SIZE_SMALL, width=5.4),
            kit.prose(r"Batches: $2\log\Lambda = 9.12$. Mixture $p = 0.0013$, naive $p = 0.0025$.",
                      size=th.SIZE_SMALL, width=5.4),
            kit.prose(r"Valid for a single variance component and many groups.", size=th.SIZE_SMALL, width=5.4,
                      color=th.INK_2),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "To test whether a variance component exists, the null is that sigma u squared is zero. "
            "That value sits on the edge of the parameter space, so Wilks' theorem does not apply. "
            "The standardised estimate is asymptotically a standard normal, Z, but the constrained estimate is Z "
            "or zero, whichever is larger. "
            "Square it, and the statistic behaves like the larger of Z and zero, squared. "
            "Simulating it, half the draws land exactly at zero. "
            "The rest follow a chi-square with one degree of freedom. "
            "So the limit is an even mixture of a point mass at zero and a chi-square with one degree of freedom. "
            "The 5 percent critical value is 2.71, not 3.84. "
            "For the batches, the statistic is 9.12. "
            "The mixture p-value is 0.0013, and the naive chi-square p-value, 0.0025, is twice as large. "
            "This holds for a single variance component, with many groups."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            self.play(FadeIn(right[0], shift=UP * 0.1), run_time=0.8)
            t.wait_until("The standardised estimate")
            self.add(hist)
            t.wait_until("Simulating it")
            for k in (100, 1000, 20000):
                self.play(Transform(hist, kit.bars(ax, edges, mass(k), color=self.color)), run_time=1.2)
            self.play(FadeIn(spike_lab), FadeIn(simcap), run_time=0.5)
            t.wait_until("The rest follow")
            self.play(Create(curve), run_time=1.2)
            t.wait_until("So the limit")
            self.play(Write(right[1]), run_time=1.4)
            t.wait_until("The 5 percent")
            self.play(Create(crit), FadeIn(crit_lab), FadeIn(right[2], shift=UP * 0.1), run_time=1.0)
            t.wait_until("For the batches")
            self.play(FadeIn(right[3], shift=UP * 0.1), run_time=0.8)
            t.wait_until("This holds for")
            self.play(FadeIn(right[4], shift=UP * 0.1), run_time=0.8)

    def schools_model(self):
        self.slide("schools-model", "Eight schools", book_section="s-hierarchical-bayes-and-partial-pooling")
        letters = list("ABCDEFGH")
        header = [r"School"] + letters
        row_y = [r"$y_j$"] + [f"${int(v)}$" for v in SCHOOL_Y]
        row_s = [r"$\sigma_j$"] + [f"${int(v)}$" for v in SCHOOL_S]
        tab = kit.table([row_y, row_s], header=header, align=["l"] + ["c"] * 8, size=th.SIZE_SMALL, col_gap=0.5)
        model = VGroup(
            kit.formula(r"y_j \mid \theta_j \sim N(\theta_j, \sigma_j^2)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\theta_j \mid \mu, \tau \sim N(\mu, \tau^2)", size=th.SIZE_MATH_SMALL, color=self.color),
            kit.formula(r"p(\mu, \tau) \propto 1", size=th.SIZE_MATH_SMALL),
        ).arrange(RIGHT, buff=0.7)
        cap = kit.prose(r"Coaching effects $y_j$ with known standard errors $\sigma_j$ (Rubin, 1981).",
                        size=th.SIZE_SMALL, width=12.0)
        col = VGroup(cap, tab, model).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The eight schools data give a coaching effect for each of eight schools, with a known standard error. "
            "The hierarchical model has two levels. "
            "Each observed effect is normal around that school's true effect theta. "
            "And the true effects are themselves drawn from a normal distribution with mean mu and variance tau squared. "
            "The prior on mu and tau is flat."
        ) as t:
            self.play(FadeIn(cap), FadeIn(tab.rules), FadeIn(tab.bands), *[FadeIn(c) for c in tab.cells[0]],
                      run_time=1.0)
            for j in range(1, 3):
                self.play(*[FadeIn(c) for c in tab.cells[j]], run_time=0.8)
            t.wait_until("The hierarchical model")
            self.play(FadeIn(model[0], shift=UP * 0.1), run_time=1.2)
            t.wait_until("And the true effects")
            self.play(FadeIn(model[1], shift=UP * 0.1), run_time=1.2)
            t.wait_until("The prior on")
            self.play(FadeIn(model[2], shift=UP * 0.1), run_time=0.8)

    def partial_pooling(self):
        self.slide("partial-pooling", "Partial pooling", book_section="s-hierarchical-bayes-and-partial-pooling")
        post = kit.formula(
            r"\theta_j \mid \mu,\tau,\mathbf y \sim N\big((1 - B_j)y_j + B_j\mu,\ (1 - B_j)\sigma_j^2\big), \quad "
            r"B_j = \frac{\sigma_j^2}{\sigma_j^2 + \tau^2}",
            size=th.SIZE_MATH_SMALL - 6)
        ax = kit.axes([0, 40, 10], [0, 30, 10], width=6.2, height=3.3, x_numbers=[0, 10, 20, 30, 40],
                      y_numbers=[10, 20, 30], x_label=r"\tau", y_label=r"\mathbb{E}[\theta_A \mid \tau, \mathbf y]")
        curve = ax.plot(lambda t: school_a_given_tau(t), x_range=[0, 40, 0.2], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        none_line = DashedLine(ax.c2p(0, 28), ax.c2p(40, 28), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        none_lab = kit.math_label(r"28\ \text{(no pooling)}", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            ax.c2p(40, 28), UP, buff=0.08).shift(LEFT * 1.5)
        full = DashedLine(ax.c2p(0, 7.69), ax.c2p(40, 7.69), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        full_lab = kit.math_label(r"7.69\ \text{(complete pooling)}", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            ax.c2p(40, 7.69), DOWN, buff=0.08).shift(LEFT * 1.8)
        bayes = Dot(ax.c2p(5.2, 11.4), radius=0.11, color=self.colors[1])
        bayes_lab = kit.math_label(r"11.4", size=th.SIZE_LABEL, color=self.colors[1]).next_to(bayes, UP, buff=0.12)
        ccap = kit.prose(r"School A's posterior mean given $\tau$, computed from the data.", size=th.SIZE_LABEL,
                         color=th.INK_3, width=None).next_to(ax, DOWN, buff=0.15)
        plot = VGroup(ax, curve, none_line, none_lab, full, full_lab, bayes, bayes_lab, ccap)
        right = VGroup(
            kit.prose(r"$Q = 4.71$ on 7 df: a moment estimate of $\tau^2$ truncates to zero.", size=th.SIZE_SMALL,
                      width=5.6),
            kit.prose(r"Full Bayes averages over $p(\tau \mid \mathbf y)$: median 5.2, 97.5th percentile 20.7.",
                      size=th.SIZE_SMALL, width=5.6),
            kit.prose(r"School A: posterior mean 11.4, standard deviation 8.3.", size=th.SIZE_SMALL, width=5.6,
                      color=self.colors[1]),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        col = VGroup(post, row).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Given mu and tau, each true effect has a normal posterior. "
            "Its mean sits between the observed effect and mu, and the weight B j depends on tau. "
            "Setting tau to zero is complete pooling: every school gets the precision-weighted mean, 7.69. "
            "Letting tau grow without bound is no pooling, so school A keeps its 28. "
            "The curve shows school A's posterior mean at each tau. "
            "The homogeneity statistic is 4.71 on 7 degrees of freedom, so a moment estimate of tau squared is truncated "
            "to zero. "
            "Full Bayes averages over the posterior of tau, whose median is 5.2 and whose 97.5th percentile is 20.7. "
            "School A ends at a posterior mean of 11.4, with standard deviation 8.3. "
            "That is partial pooling, between the raw 28 and the pooled 7.69."
        ) as t:
            self.play(Write(post), run_time=2.2)
            t.wait_until("Setting tau to zero")
            self.play(Create(ax), run_time=0.8)
            self.play(Create(full), FadeIn(full_lab), run_time=1.0)
            t.wait_until("Letting tau grow")
            self.play(Create(none_line), FadeIn(none_lab), run_time=1.0)
            t.wait_until("The curve shows")
            self.play(Create(curve), FadeIn(ccap), run_time=2.2)
            t.wait_until("The homogeneity statistic")
            self.play(FadeIn(right[0], shift=UP * 0.1), run_time=0.8)
            t.wait_until("Full Bayes averages")
            self.play(FadeIn(right[1], shift=UP * 0.1), run_time=0.8)
            t.wait_until("School A ends")
            self.play(FadeIn(right[2], shift=UP * 0.1), GrowFromCenter(bayes), FadeIn(bayes_lab), run_time=1.0)

    def empirical_bayes(self):
        self.slide("empirical-bayes", "Empirical Bayes and James-Stein", book_section="s-empirical-bayes-and-james-stein")
        setup = kit.prose(
            r"With $\sigma^2$ known, $\bar Y_{i\cdot} \sim N(\mu + u_i, \sigma^2/n)$, and "
            r"$\mathbb{E}[1/\chi^2_{m-1}] = 1/(m-3)$ makes the following unbiased:",
            size=th.SIZE_SMALL, width=12.0)
        unb = kit.formula(
            r"\frac{(m-3)\,\sigma^2}{\mathrm{SSA}} \ \text{ for } \ \frac{\sigma^2}{\sigma^2 + n\sigma_u^2}",
            size=th.SIZE_MATH_SMALL, color=self.color)
        # Two bars: the weight on the grand mean under each plug-in.
        w_js, w_an = 0.054, 0.108
        bar_w = 5.2

        def bar(weight, name, color):
            full = Rectangle(width=bar_w, height=0.42, fill_color=th.SUNK, fill_opacity=1, stroke_width=0)
            part = Rectangle(width=bar_w * weight / 0.2, height=0.42, fill_color=color, fill_opacity=0.9,
                             stroke_width=0).align_to(full, LEFT)
            lab = kit.prose(name, size=th.SIZE_LABEL, color=th.INK_2, width=None)
            val = kit.math_label(rf"{weight}", size=th.SIZE_LABEL, color=th.INK_2)
            g = VGroup(lab, VGroup(full, part), val).arrange(RIGHT, buff=0.3)
            g.part = part
            return g

        b1 = bar(w_js, r"James-Stein, $m-3$", self.color)
        b2 = bar(w_an, r"ANOVA plug-in, $m-1$", self.colors[1])
        b2.arrange(RIGHT, buff=0.3)
        bars = VGroup(b1, b2).arrange(DOWN, buff=0.3, aligned_edge=RIGHT)
        cap = kit.prose(r"Weight on the grand mean for the batches, treating MSE as $\sigma^2$.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        bayes = kit.prose(
            r"BLUP with estimated variance components is parametric empirical Bayes. With weight $(m-3)\sigma^2/"
            r"\mathrm{SSA}$ it is the Efron-Morris James-Stein estimator, which dominates the group means. Shrinking to a fixed point needs $p \ge 3$ means; estimating the grand mean costs one, so $m \ge 4$.",
            size=th.SIZE_SMALL, width=12.0)
        col = VGroup(setup, unb, bayes, VGroup(bars, cap).arrange(DOWN, buff=0.25)).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "BLUP with estimated variance components is a parametric empirical Bayes rule. "
            "Take sigma squared as known. "
            "The group means are normal, and the expected value of 1 over a chi-square with m minus 1 degrees of "
            "freedom is 1 over m minus 3. "
            "So m minus 3, times sigma squared, over the group sum of squares, is unbiased for the shrinkage weight. "
            "Using it as the weight gives the Efron-Morris form of the James-Stein estimator. "
            "It dominates the group means, but only with 3 or more means to shrink. Estimating the grand mean costs one more, so you need m of 4 or more. "
            "For the batches, the two weights are 0.054 and 0.108."
        ) as t:
            self.play(FadeIn(setup), run_time=1.0)
            t.wait_until("So m minus 3")
            self.play(Write(unb), run_time=1.6)
            t.wait_until("Using it as the weight")
            self.play(FadeIn(bayes, shift=UP * 0.1), run_time=1.0)
            t.wait_until("For the batches")
            self.play(FadeIn(bars, shift=UP * 0.1), FadeIn(cap), run_time=1.2)

    def glmm(self):
        self.slide("glmm", "Conditional and marginal coefficients", book_section="s-generalised-linear-mixed-models")
        nodes, weights = np.polynomial.hermite_e.hermegauss(40)
        weights = weights / weights.sum()
        sigma_u = 2.0

        def cond(x, u):
            return 1 / (1 + np.exp(-(x + u)))

        def marg(x):
            return float((weights * cond(x, sigma_u * nodes)).sum())

        ax = kit.axes([-6, 6, 2], [0, 1, 0.5], width=5.8, height=3.7, x_numbers=[-6, -3, 0, 3, 6],
                      y_numbers=[0, 0.5, 1], x_label=r"x", y_label=r"P(Y=1)", decimals=1)
        curves = VGroup()
        for u in (-3.4, -1.7, 0, 1.7, 3.4):
            curves.add(ax.plot(lambda x, u=u: cond(x, u), x_range=[-6, 6, 0.05], color=self.colors[1],
                               stroke_width=2.5, stroke_opacity=0.55))
        mcurve = ax.plot(marg, x_range=[-6, 6, 0.05], color=self.color, stroke_width=th.STROKE_CURVE + 1)
        leg = kit.legend([(r"$\text{conditional, one cluster each}$", self.colors[1]), (r"$\text{marginal, population average}$", self.color)], size=th.SIZE_LABEL - 2)
        leg.next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        gcap = kit.prose(r"Illustration: $\beta = 1$, $\sigma_u = 2$, not fitted to data.", size=th.SIZE_LABEL,
                         color=th.INK_3, width=None).next_to(ax, DOWN, buff=0.15)
        plot = VGroup(ax, curves, mcurve, leg, gcap)
        right = VGroup(
            kit.formula(r"g(\mathbb{E}[Y_{ij} \mid \mathbf u_i]) = \mathbf x_{ij}^\top\boldsymbol\beta + "
                        r"\mathbf z_{ij}^\top\mathbf u_i", size=th.SIZE_MATH_SMALL - 6),
            kit.prose(r"The likelihood integrates $\mathbf u$ out of each cluster and has no closed form beyond the "
                      r"normal case.", size=th.SIZE_SMALL, width=6.3),
            kit.formula(r"\beta_{\text{marg}} \approx \frac{\beta}{\sqrt{1 + c^2\sigma_u^2}}, \quad c = 0.588",
                        size=th.SIZE_MATH_SMALL - 6, color=self.color),
            kit.prose(r"With $\sigma_u = 2$ the factor is about 0.65.", size=th.SIZE_SMALL, width=6.3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "A generalised linear mixed model puts the random effects inside the link function. "
            "The likelihood integrates them out of every cluster, and outside the normal case that integral has no "
            "closed form. "
            "The coefficients are conditional: they compare units in the same cluster. "
            "Each thin curve is one cluster. "
            "Averaging over clusters gives the marginal curve, which is flatter. "
            "That is what generalised estimating equations estimate. "
            "For a logistic random intercept, the marginal coefficient is about beta over the square root of 1 plus c "
            "squared sigma u squared. "
            "With sigma u equal to 2, the factor is about 0.65."
        ) as t:
            self.play(FadeIn(right[0], shift=UP * 0.1), run_time=1.2)
            t.wait_until("The likelihood integrates")
            self.play(FadeIn(right[1], shift=UP * 0.1), run_time=0.8)
            t.wait_until("The coefficients are conditional")
            self.play(Create(ax), FadeIn(leg), run_time=0.8)
            t.wait_until("Each thin curve")
            self.play(LaggedStart(*[Create(c) for c in curves], lag_ratio=0.3), run_time=2.4)
            t.wait_until("Averaging over")
            self.play(Create(mcurve), FadeIn(gcap), run_time=1.6)
            t.wait_until("For a logistic")
            self.play(Write(right[2]), run_time=1.6)
            t.wait_until("With sigma u equal")
            self.play(FadeIn(right[3], shift=UP * 0.1), run_time=0.8)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Random effects uncorrelated with covariates.} If not, GLS is biased; the within-group "
                r"estimator stays consistent, and the Hausman test compares them.",
                r"\textbf{Plug-in standard errors are too small} with few groups. Kenward-Roger adjusts the "
                r"covariance and the degrees of freedom.",
                r"\textbf{The boundary mixture needs many groups.} For $m = 5$, $n = 4$: "
                r"$P(F_{4,15} \le 1.25) = 0.668$, not one half.",
                r"\textbf{The hyperprior on $\tau$ must give a proper posterior.} The prior $1/\tau$ does not; a flat "
                r"prior on $\tau$ does.",
            ],
            size=th.SIZE_SMALL, width=12.4, marker_color=self.color, buff=0.4,
        )
        self.place(items, "top")
        with self.narrate(
            "First, the random effects must be uncorrelated with the covariates. "
            "If better schools also enrol richer pupils, GLS is biased. "
            "The within-group estimator stays consistent, and the Hausman test compares the two. "
            "Second, plug-in standard errors ignore the uncertainty in the variance components, which matters with "
            "few groups. "
            "Kenward-Roger corrects for that. "
            "Third, the boundary mixture needs many groups. "
            "With 5 groups of 4, the ML estimate is zero with probability 0.668 under the null, not one half. "
            "Fourth, the hyperprior on tau must give a proper posterior. "
            "In the eight schools, a prior proportional to 1 over tau does not, but a flat prior on tau does."
        ) as t:
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Second, plug-in")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Third, the boundary")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Fourth, the hyperprior")
            self.play(FadeIn(items[3], shift=RIGHT * 0.15), run_time=0.8)
