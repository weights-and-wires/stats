"""Chapter 4, undergraduate tier: the linear model, distribution-free properties, R².

Teaches from content/chapters/04-fitting-a-line/undergrad.md. Numbers
(checked with numpy/scipy): same eight students as the school tier give
slope ≈ 3.7619, intercept ≈ 43.560 (the school figure 43.57 comes from
rounding the slope to 3.76 before 64.25 − 3.76×5.5), R² ≈ 0.9882, RSS ≈ 7.119,
sigma-hat ≈ 1.089, SE(slope) = sigma-hat/sqrt(S_xx) ≈ 0.168, so
slope/SE ≈ 22.4. SST = SSR + SSE splits as 98.8% against 1.2%. With r ≈ 0.994,
a student at z_x = 2 is predicted at z_y ≈ 1.988. The regression-to-the-mean
picture uses an illustrative r = 0.6 (the eight-student line would cover the
identity line): z_x = 2 predicts z_y = 1.2. The variance slide's two designs
(seed 4202) have S_xx ≈ 3 (tight x's, 3.11) and S_xx = 42 (x = 2..9).
"""

from manim import *

import kit
from kit import theme as th

HOURS = np.array([2, 3, 4, 5, 6, 7, 8, 9], dtype=float)
MARKS = np.array([50, 55, 59, 64, 66, 70, 72, 78], dtype=float)
XB = float(HOURS.mean())
YB = float(MARKS.mean())
SXX = float(((HOURS - XB) ** 2).sum())
SXY = float(((HOURS - XB) * (MARKS - YB)).sum())
SYY = float(((MARKS - YB) ** 2).sum())
B = SXY / SXX
A = YB - B * XB
R2 = SXY**2 / (SXX * SYY)
R = float(np.sqrt(R2))
R_DEMO = 0.6  # illustrative r for the regression-to-the-mean picture
YHATS = A + B * HOURS
RSS = float(((MARKS - YHATS) ** 2).sum())
SIGMA = float(np.sqrt(RSS / (len(HOURS) - 2)))
SE_B = SIGMA / np.sqrt(SXX)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Fitting a line, derived. Given one measurement, what is your best guess at the other?"
            )
        )
        self.known()
        self.model()
        self.derive()
        self.unbiased()
        self.variance()
        self.sigma_hat()
        self.partition()
        self.regression_mean()
        self.assumptions()
        self.worked()
        self.closing_slide(
            [
                r"$Y_i = \beta_0 + \beta_1 x_i + \varepsilon_i$ with mean-zero, equal-variance errors.",
                r"$\hat\beta_1 = S_{xy}/S_{xx}$ is unbiased; $\operatorname{Var}(\hat\beta_1)=\sigma^2/S_{xx}$.",
                r"$\hat\sigma^2 = \operatorname{RSS}/(n-2)$; $\operatorname{SST}=\operatorname{SSR}+\operatorname{SSE}$.",
                r"$\hat z_y = r\, z_x$: predictions shrink towards the mean whenever $|r|<1$.",
            ],
            narration=(
                "Here is what to keep. The simple linear model writes each mark as a line plus mean-zero error. "
                "Least squares gives an unbiased slope whose variance is σ squared over S x x. "
                "Estimate σ squared by the residual sum of squares over n minus 2, and partition total variation "
                "into explained and leftover. "
                "And the fitted line always pulls predictions towards the mean of y, whenever correlation is "
                "imperfect. "
                "Keep the model, the standard error formula, and the n minus 2 divisor. "
                "The next chapter is probability as a measure. A fitted line is a guess, and calling a guess good "
                "means saying how it would behave on data you have not seen, which needs a language for uncertainty."
            ),
            stepping_up=(
                r"The postgraduate lecture treats least squares as orthogonal projection, proves Gauss-Markov, "
                r"and reads $R^2$ as a squared cosine."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def known(self):
        self.slide("known", "What the school tier asserted", book_section="s-what-you-already-know")
        before = kit.callout(
            "note",
            r"School tier: $b = S_{xy}/S_{xx}$ and $a = \bar y - b\bar x$, used but not derived.",
            self.tier,
            title="Asserted so far",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        head = kit.label("What this lecture earns", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        facts = kit.bullets(
            [
                r"A model for how the marks were generated.",
                r"The slope and intercept from calculus, not from a shortcut.",
                r"Why $\hat\beta_1$ is unbiased, and how precise it is.",
                r"Why predictions shrink towards the mean: regression to the mean.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
            marker_color=self.color,
        )
        col = VGroup(before, VGroup(head, facts).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The school lecture handed you b equals S x y over S x x, and a equals y bar minus b x bar. "
            "Neither formula was derived. "
            "This lecture earns them. "
            "It sets up a model for how the marks were generated. "
            "It derives the slope and intercept by calculus. "
            "It shows why the slope estimate is unbiased, and how precise it is. "
            "And it shows why predictions shrink towards the mean: regression to the mean. "
            "Those four facts turn the school formulas into a statistical model."
        ) as t:
            self.play(FadeIn(before, shift=UP * 0.1), run_time=0.9)
            t.wait_until("This lecture earns")
            self.play(FadeIn(head), run_time=0.4)
            for row, cue in zip(facts, ["It sets up", "It derives the", "It shows why the slope",
                                        "And it shows why"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.55)

    def model(self):
        self.slide("model", "The model behind the line", book_section="s-the-model-behind-the-line")
        f = kit.formula(r"Y_i = \beta_0 + \beta_1 x_i + \varepsilon_i")
        assume = kit.bullets(
            [
                r"$x_i$ fixed and known; $Y_i$ random through $\varepsilon_i$.",
                r"$\mathbb{E}[\varepsilon_i] = 0$, \ $\operatorname{Var}(\varepsilon_i)=\sigma^2$, independent across $i$.",
                r"So $\mathbb{E}[Y_i] = \beta_0 + \beta_1 x_i$ and $\operatorname{Var}(Y_i)=\sigma^2$.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
        )
        ax = kit.axes([1, 10, 1], [45, 85, 5], width=7.5, height=2.6,
                      x_numbers=[2, 4, 6, 8, 10], y_numbers=[50, 70], show_y_axis=False)
        true = ax.plot(lambda v: 44 + 3.5 * v, x_range=[1.5, 9.5], color=th.INK_3, stroke_width=3)
        r = kit.rng(4201)
        xs = np.linspace(2, 9, 12)
        ys = 44 + 3.5 * xs + r.normal(0, 2.2, len(xs))
        pts = kit.scatter(ax, xs, ys, color=self.color, radius=0.06, opacity=0.9)
        true_tag = kit.math_label(r"\beta_0+\beta_1 x", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            ax.c2p(9.5, 44 + 3.5 * 9.5), RIGHT, 0.1)
        plot = VGroup(ax, true, pts, true_tag)
        col = VGroup(f, assume, plot).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Treat the hours as fixed, known numbers, and treat the marks as random. "
            "The simple linear regression model says Y i equals beta 0 plus beta 1 times x i, plus an error "
            "epsilon i. "
            "The errors are independent, mean zero, with the same variance σ squared. "
            "The line through the population is the average mark at each hours value. "
            "A real student's mark scatters around it by epsilon i. "
            "That scatter is the reason a ninth student with the same hours need not land exactly on the line."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("The errors are")
            for row in assume:
                self.play(FadeIn(row, shift=RIGHT * 0.12), run_time=0.5)
            t.wait_until("The line through")
            self.play(Create(ax), Create(true), FadeIn(true_tag), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.08), run_time=1.2)

    def derive(self):
        self.slide("derive", "Least squares from the normal equations",
                   book_section="s-deriving-the-least-squares-estimates")
        crit = kit.formula(r"S(\beta_0,\beta_1)=\sum_i(y_i-\beta_0-\beta_1 x_i)^2", size=th.SIZE_MATH_SMALL)
        d = kit.Derivation(
            [
                r"\frac{\partial S}{\partial\beta_0}=0 &\Longrightarrow \hat\beta_0=\bar y-\hat\beta_1\bar x",
                r"\frac{\partial S}{\partial\beta_1}=0 &\Longrightarrow S_{xy}=\hat\beta_1 S_{xx}",
                r"\hat\beta_1 &= \frac{S_{xy}}{S_{xx}}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.38,
        )
        note = kit.prose(
            r"No distributional assumption on $\varepsilon_i$: calculus and algebra only.",
            size=th.SIZE_SMALL, color=th.INK_3, width=11.5,
        )
        col = VGroup(crit, d, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Least squares minimises the sum of squared vertical gaps. "
            "Differentiate with respect to each parameter and set both derivatives to zero. "
            "Those are the normal equations. "
            "The first forces the fitted line through the point of means. "
            "Substitute into the second, rewrite in deviations, and the slope collapses to S x y over S x x. "
            "Nothing here used a distributional assumption on the errors."
        ) as t:
            self.play(Write(crit), run_time=1.0)
            t.wait_until("Differentiate with")
            self.play(d.show(0), run_time=1.1)
            t.wait_until("Those are the")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Substitute into")
            self.play(d.show(2), FadeIn(note), run_time=1.1)

    def unbiased(self):
        self.slide("unbiased", "The slope estimate is unbiased",
                   book_section="s-the-estimator-s-mean-and-variance")
        weights = kit.formula(r"c_i=\frac{x_i-\bar x}{S_{xx}},\qquad \hat\beta_1=\sum_i c_i Y_i",
                              size=th.SIZE_MATH_SMALL)
        props = kit.prose(r"$\sum c_i = 0$ and $\sum c_i x_i = 1$.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        d = kit.Derivation(
            [
                r"\mathbb{E}[\hat\beta_1] &= \sum_i c_i(\beta_0+\beta_1 x_i)",
                r"&= \beta_0\sum_i c_i + \beta_1\sum_i c_i x_i = \beta_1",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        note = kit.prose(
            r"Only linearity of expectation and $\mathbb{E}[\varepsilon_i]=0$ entered, not normality.",
            size=th.SIZE_SMALL, color=th.INK_3, width=11.5,
        )
        col = VGroup(weights, props, d, note).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Write the slope estimate as a weighted sum of the Y i, with weights c i equal to x i minus x bar, "
            "over S x x. "
            "The weights sum to zero, and the weighted sum of the x i is one. "
            "Take the expectation: each Y i has mean beta 0 plus beta 1 x i. "
            "The beta 0 terms cancel, and the beta 1 terms add to beta 1. "
            "So the slope estimate is unbiased. "
            "Only linearity of expectation and mean-zero errors entered. Normality did not."
        ) as t:
            self.play(Write(weights), FadeIn(props), run_time=1.4)
            t.wait_until("Take the expectation")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The beta 0")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Only linearity")
            self.play(FadeIn(note), run_time=0.7)

    def variance(self):
        self.slide("variance", "Precision comes from spreading the x's",
                   book_section="s-the-estimator-s-mean-and-variance")
        f = kit.formula(r"\operatorname{Var}(\hat\beta_1)=\frac{\sigma^2}{S_{xx}}", color=self.color)
        # Two designs, same n, different Sxx
        ax1 = kit.axes([1, 10, 1], [45, 85, 5], width=4.4, height=3.0,
                       x_numbers=[2, 6, 10], y_numbers=[50, 70], show_y_axis=False)
        ax2 = kit.axes([1, 10, 1], [45, 85, 5], width=4.4, height=3.0,
                       x_numbers=[2, 6, 10], y_numbers=[50, 70], show_y_axis=False)
        r = kit.rng(4202)
        x_close = np.array([4.5, 5, 5.5, 6, 6.5, 5.2, 5.8, 4.8])
        x_spread = np.array([2, 3, 4, 5, 6, 7, 8, 9], dtype=float)
        y_close = 44 + 3.5 * x_close + r.normal(0, 2.0, 8)
        y_spread = 44 + 3.5 * x_spread + r.normal(0, 2.0, 8)
        p1 = kit.scatter(ax1, x_close, y_close, color=th.BAD, radius=0.07)
        p2 = kit.scatter(ax2, x_spread, y_spread, color=self.color, radius=0.07)
        s1 = float(((x_close - x_close.mean()) ** 2).sum())
        s2 = float(((x_spread - x_spread.mean()) ** 2).sum())
        h1 = kit.prose(rf"tight $x$'s: $S_{{xx}}\approx {s1:.0f}$", size=th.SIZE_LABEL, color=th.BAD, width=None)
        h2 = kit.prose(rf"spread $x$'s: $S_{{xx}}\approx {s2:.0f}$", size=th.SIZE_LABEL, color=self.color,
                       width=None)
        col1 = VGroup(h1, VGroup(ax1, p1)).arrange(DOWN, buff=0.2)
        col2 = VGroup(h2, VGroup(ax2, p2)).arrange(DOWN, buff=0.2)
        plots = VGroup(col1, col2).arrange(RIGHT, buff=0.7)
        note = kit.prose(r"Same $n$, larger $S_{xx}$: smaller variance for $\hat\beta_1$. Where you place $x$ matters.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=11.5)
        col = VGroup(f, plots, note).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Because the Y i are independent, the variance of the weighted sum is the sum of the weighted "
            "variances. "
            "It simplifies to σ squared over S x x. "
            "Spreading the x values out increases S x x and shrinks the variance, without changing n. "
            "Where you place your measurements matters, not only how many you take. "
            "The next step is estimating the unknown σ squared from the residuals."
        ) as t:
            self.play(Write(f), run_time=1.0)
            t.wait_until("Spreading the x")
            self.play(FadeIn(h1), Create(ax1), FadeIn(p1), FadeIn(h2), Create(ax2), FadeIn(p2), run_time=1.6)
            t.wait_until("Where you place")
            self.play(FadeIn(note), run_time=0.7)

    def sigma_hat(self):
        self.slide("sigma-hat", "Estimating σ² costs two degrees of freedom",
                   book_section="s-estimating-sigma-2")
        f = kit.formula(r"\hat\sigma^2 = \frac{\operatorname{RSS}}{n-2},\qquad \operatorname{RSS}=\sum_i(y_i-\hat y_i)^2")
        why = kit.bullets(
            [
                r"Fitting spends two degrees of freedom: $\hat\beta_0$ and $\hat\beta_1$.",
                r"Normal equations force $\sum e_i = 0$ and $\sum e_i x_i = 0$.",
                r"Only $n-2$ residuals are free, so divide by $n-2$, not $n$.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
        )
        col = VGroup(f, why).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "σ squared is rarely known, so estimate it from the residual sum of squares. "
            "Fitting the line spends two degrees of freedom. "
            "The normal equations force the residuals to sum to zero, and to be uncorrelated with x. "
            "Only n minus 2 of the n residuals are free once those constraints hold. "
            "That is why the unbiased estimator divides by n minus 2, not by n."
        ) as t:
            self.play(Write(f), run_time=1.3)
            t.wait_until("Fitting the line")
            self.play(FadeIn(why[0], shift=RIGHT * 0.12), run_time=0.6)
            t.wait_until("The normal equations")
            self.play(FadeIn(why[1], shift=RIGHT * 0.12), run_time=0.6)
            t.wait_until("Only n minus")
            self.play(FadeIn(why[2], shift=RIGHT * 0.12), run_time=0.6)

    def partition(self):
        self.slide("partition", "SST = SSR + SSE", book_section="s-partitioning-variance-sst-ssr-sse-and-r")
        d = kit.Derivation(
            [
                r"y_i-\bar y &= (\hat y_i-\bar y) + (y_i-\hat y_i)",
                r"\underbrace{\sum(y_i-\bar y)^2}_{\mathrm{SST}} &= "
                r"\underbrace{\sum(\hat y_i-\bar y)^2}_{\mathrm{SSR}} + "
                r"\underbrace{\sum(y_i-\hat y_i)^2}_{\mathrm{SSE}}",
                r"R^2 &= \mathrm{SSR}/\mathrm{SST} = r^2",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        # Visual bar
        sst = SYY
        ssr = R2 * sst
        sse = sst - ssr
        total_w = 10.0
        bar_ssr = Rectangle(width=total_w * ssr / sst, height=0.55, fill_color=self.color,
                            fill_opacity=0.85, stroke_width=0)
        bar_sse = Rectangle(width=total_w * sse / sst, height=0.55, fill_color=th.INK_4,
                            fill_opacity=0.85, stroke_width=0)
        bar = VGroup(bar_ssr, bar_sse).arrange(RIGHT, buff=0)
        lab_ssr = kit.label(f"SSR ({100*R2:.1f}%)", size=th.SIZE_LABEL, color=self.color)
        lab_sse = kit.label(f"SSE ({100*(1-R2):.1f}%)", size=th.SIZE_LABEL, color=th.INK_3)
        lab_ssr.next_to(bar_ssr, UP, buff=0.15)
        lab_sse.next_to(bar_sse, UP, buff=0.15)
        bar_group = VGroup(bar, lab_ssr, lab_sse)
        col = VGroup(d, bar_group).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Every deviation of y from its mean splits into a piece the line explains and a piece it does not. "
            "Square and sum: the cross term vanishes, leaving SST equal to SSR plus SSE. "
            "R squared is SSR over SST, which is the same number as r squared. "
            "For the eight students, almost all of the bar is explained variation. "
            "R squared near 1 is a claim about the sample fit, not a guarantee for a new student."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Square and sum")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("R squared is")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("For the eight")
            self.play(FadeIn(bar_ssr), FadeIn(lab_ssr), run_time=0.7)
            self.play(FadeIn(bar_sse), FadeIn(lab_sse), run_time=0.6)

    def regression_mean(self):
        self.slide("regression-mean", "Regression to the mean", book_section="s-regression-to-the-mean")
        f = kit.formula(r"\hat z_y = r\, z_x", color=self.color)
        ax = kit.axes([-3, 3, 1], [-3, 3, 1], width=5.2, height=5.2, x_numbers=[-2, 0, 2], y_numbers=[-2, 0, 2])
        # identity and r*z lines
        ident = ax.plot(lambda v: v, x_range=[-2.8, 2.8], color=th.INK_4, stroke_width=2)
        shrink = ax.plot(lambda v: R_DEMO * v, x_range=[-2.8, 2.8], color=self.color, stroke_width=th.STROKE_CURVE)
        # example point
        zx = 2.0
        zy = R_DEMO * zx
        p_x = Dot(ax.c2p(zx, 0), radius=0.08, color=th.WARN)
        p_y = Dot(ax.c2p(0, zy), radius=0.08, color=self.color)
        p_fit = Dot(ax.c2p(zx, zy), radius=0.09, color=self.color)
        guides = VGroup(
            DashedLine(ax.c2p(zx, 0), ax.c2p(zx, zy), color=th.INK_3, stroke_width=th.STROKE_HAIRLINE),
            DashedLine(ax.c2p(0, zy), ax.c2p(zx, zy), color=th.INK_3, stroke_width=th.STROKE_HAIRLINE),
            DashedLine(ax.c2p(zx, zx), ax.c2p(zx, zy), color=th.BAD, stroke_width=3),
        )
        key = kit.legend([(r"z_y=z_x", th.INK_4), (r"\hat z_y=0.6\,z_x", self.color)])
        plot = VGroup(ax, ident, shrink, guides, p_x, p_y, p_fit, key)
        key.next_to(ax, DOWN, buff=0.25).align_to(ax, LEFT)
        notes = kit.bullets(
            [
                r"With $r=0.6$, $z_x=2$ predicts $\hat z_y=1.2$. For the eight students ($r\approx0.994$) it is $\approx1.99$.",
                r"This is algebra of the fitted line whenever $|r|<1$, not evidence that an effect is fading.",
            ],
            size=th.SIZE_SMALL,
            width=5.8,
        )
        right = VGroup(f, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.55)
        self.place(row)
        with self.narrate(
            "Standardise both variables. The fitted line rewrites as z hat of y equals r times z of x. "
            "Because the size of r is at most 1, a predicted z-score is never larger in magnitude than the "
            "z-score that produced it, whenever r is imperfect. "
            "On this picture r is 0.6, so a student two standard deviations above average on hours is predicted 1.2 above "
            "on marks. "
            "For the eight students, r is so close to 1 that the prediction is about 1.99. "
            "This is not a claim that anything is fading. "
            "It is what the fitted line does whenever the two variables are not perfectly correlated. "
            "The same algebra applies to any imperfectly correlated pair, not only hours and marks."
        ) as t:
            self.play(Create(ax), Create(ident), Create(shrink), FadeIn(key), Write(f), run_time=1.6)
            t.wait_until("On this picture")
            self.play(FadeIn(p_x, scale=0.5), Create(guides[0]), FadeIn(p_fit, scale=0.5),
                      Create(guides[1]), Create(guides[2]), FadeIn(p_y, scale=0.5),
                      FadeIn(notes[0]), run_time=1.6)
            t.wait_until("This is not a claim")
            self.play(FadeIn(notes[1]), run_time=0.7)

    def assumptions(self):
        self.slide("assumptions", "Assumptions and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Linearity.} A curve leaves a curved residual plot.",
                r"\textbf{Independence.} Clustered or time-ordered errors understate the SE.",
                r"\textbf{Constant variance.} Unequal spread keeps $\hat\beta_1$ unbiased but breaks the SE formula.",
                r"\textbf{$x$ without error.} Noise in $x$ biases the slope towards zero.",
                r"\textbf{No missing confounder.} A left-out factor correlated with $x$ biases $\hat\beta_1$.",
            ],
            size=th.SIZE_SMALL,
            width=12.3,
            buff=0.32,
            marker_color=th.BAD,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five assumptions carry the model. "
            "Linearity: if the truth curves, residuals against x show a curve. "
            "Independence: clustered or time-ordered errors make the reported standard error too small. "
            "Constant variance: unequal spread keeps the slope unbiased but breaks the variance formula. "
            "x measured without error: noise in x biases the slope towards zero. "
            "And no missing confounder: a left-out factor correlated with x biases the slope, not only its noise. "
            "Plot residuals against x before you trust the line."
        ) as t:
            for row, cue in zip(items, ["Linearity:", "Independence:", "Constant variance:",
                                        "x measured without", "And no missing"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.55)

    def worked(self):
        self.slide("worked", "Eight students: slope, σ estimate, and SE", book_section="s-a-worked-example")
        d = kit.Derivation(
            [
                rf"\hat\beta_1 &\approx {B:.2f},\quad \hat\beta_0 \approx {A:.2f},\quad R^2\approx {R2:.3f}",
                rf"\operatorname{{RSS}} &\approx {RSS:.2f},\quad \hat\sigma \approx {SIGMA:.2f}",
                rf"\operatorname{{SE}}(\hat\beta_1)=\hat\sigma/\sqrt{{S_{{xx}}}}\approx {SE_B:.2f}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        ax = kit.axes([1, 10, 1], [45, 85, 5], width=5.4, height=3.8,
                      x_numbers=[2, 4, 6, 8, 10], y_numbers=[50, 60, 70, 80])
        pts = kit.scatter(ax, HOURS, MARKS, color=self.color, radius=0.07)
        line = ax.plot(lambda v: A + B * v, x_range=[1.5, 9.5], color=self.color, stroke_width=th.STROKE_CURVE)
        plot = VGroup(ax, pts, line)
        read = kit.prose(
            r"Unrounded intercept about $43.56$. Rounding the slope to $3.76$ is what produced the school figure $43.57$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=5.8,
        )
        left = VGroup(d, read).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.55)
        self.place(row)
        with self.narrate(
            "Return to the eight students. "
            "The slope is about 3.76 and R squared about 0.988. "
            "The unrounded intercept is about 43.56. Rounding the slope to 3.76 is what produced the school figure 43.57. "
            "The residual sum of squares is about 7.12, so σ hat is about 1.09 marks. "
            "The standard error of the slope is σ hat over root S x x, about 0.17. "
            "The slope sits many standard errors from zero: a hint of a test statistic that a later chapter "
            "turns into a confidence interval. "
            "With eight points the direction is clear; the exact size of the slope still wobbles a little."
        ) as t:
            self.play(Create(ax), FadeIn(pts), Create(line), run_time=1.0)
            t.wait_until("The slope is about 3.76")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The unrounded intercept")
            self.play(FadeIn(read), run_time=0.7)
            t.wait_until("The residual sum")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The standard error")
            self.play(d.show(2), run_time=1.1)
