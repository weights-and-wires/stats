"""Chapter 22, undergraduate tier: the linear model in matrix form.

Teaches from content/chapters/22-the-linear-model/undergrad.md. Numbers
(checked with numpy/scipy): fertiliser data y = (10, 12, 11, 13, 14, 16,
15, 15, 9, 11, 10, 8) with A as baseline gives beta-hat = (11.5, 3.5,
-2.0); RSS_full = 12 = SSW; RSS_reduced = 74 = SST; q = 2, n - p = 9;
F = ((74 - 12)/2)/(12/9) = 31/1.333 = 23.25.

Illustrations (seeded, no numbers shown on screen):
- least squares (seed 2201): 10 points, x = 1..9 evenly spaced,
  y = 3 + 1.2x + N(0, 1.5^2); fitted slope 1.221, intercept 2.552.
- Gauss-Markov (seed 2203): x = 1..10, y = 1 + 2x + U(-3, 3) errors,
  20 000 samples. OLS slope sd 0.190 (theory sqrt(3/82.5) = 0.191);
  endpoint slope (y_10 - y_1)/9 sd 0.271 (theory sqrt(6/81) = 0.272); both
  have mean 2.00.
- intervals (seed 2202): 20 points, x ~ U(0, 10), y = 5 + 0.8x +
  N(0, 1.2^2); fitted 4.385 + 0.878x, sigma-hat 1.546, t_{18, 0.025} = 2.101.
- diagnostics (seeds 2204-2207): synthetic residual patterns.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

GROUPS = {"A": [10, 12, 11, 13], "B": [14, 16, 15, 15], "C": [9, 11, 10, 8]}
NAMES = list(GROUPS)
MEANS = {g: float(np.mean(v)) for g, v in GROUPS.items()}
Y = np.array([v for g in NAMES for v in GROUPS[g]], dtype=float)
GRAND = float(Y.mean())
JITTER = [-0.15, -0.05, 0.05, 0.15]


def dot_plot(color, width=6.0, height=4.2):
    """Heights by fertiliser, built at the axes' position: group before placing."""
    ax = kit.axes([0.4, 3.6, 1], [6, 18, 2], width=width, height=height, y_numbers=[6, 10, 14, 18],
                  y_label=r"\text{cm}")
    ax.x_axis.ticks.set_opacity(0)
    dots, names = VGroup(), VGroup()
    for i, g in enumerate(NAMES):
        for j, v in zip(JITTER, GROUPS[g]):
            dots.add(Dot(ax.c2p(i + 1 + j, v), radius=0.07, color=color))
        names.add(kit.label(g, size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(i + 1, 6), DOWN, buff=0.2))
    return ax, dots, names


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "The linear model, in matrix form. How do you fit and test a relationship with many inputs at once?"
            )
        )
        self.known()
        self.matrix_form()
        self.least_squares()
        self.normal_equations()
        self.properties()
        self.gauss_markov()
        self.testing()
        self.anova_is_regression()
        self.intervals()
        self.diagnostics()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"$\mathbf y = X\boldsymbol\beta + \boldsymbol\varepsilon$; least squares gives "
                r"$\hat{\boldsymbol\beta} = (X^\top X)^{-1}X^\top\mathbf y$.",
                r"Unbiased with variance $\sigma^2(X^\top X)^{-1}$; BLUE by Gauss-Markov.",
                r"$t$ for one coefficient, $F$ from full and reduced fits for several.",
                r"ANOVA is regression on indicator columns.",
            ],
            narration=(
                "Here is what to keep. Every linear model is y equals X beta plus epsilon, and least squares "
                "solves it in one formula. "
                "The estimator is unbiased, its variance is σ² times X transpose X inverse, and Gauss-Markov "
                "makes it the best linear unbiased estimator. "
                "A t statistic tests one coefficient, and an F statistic from two fitted models tests several. "
                "And analysis of variance is regression on indicator columns. "
                "The next chapter keeps the linear predictor and drops the demand for a continuous, roughly normal "
                "response."
            ),
            stepping_up=(
                r"The postgraduate lecture reads least squares as a projection and gets the whole distribution "
                r"theory from Cochran's theorem."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def known(self):
        self.slide("one-technique", "Two recipes, one technique", book_section="s-what-you-already-know")
        anova = kit.callout("note", kit.formula(r"F = \frac{\text{SSB}/(k-1)}{\text{SSW}/(N-k)}",
                                                size=th.SIZE_MATH_SMALL),
                            self.tier, title="School: compare group means", width=5.6)
        reg = kit.callout("note", kit.formula(r"\hat y = b_0 + b_1 x_1 + \dots + b_p x_p", size=th.SIZE_MATH_SMALL),
                          self.tier, title="School: multiple regression", width=5.6)
        pair = VGroup(anova, reg).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        model = kit.formula(r"\mathbf y = X\boldsymbol\beta + \boldsymbol\varepsilon")
        model_box = SurroundingRectangle(model, color=self.color, buff=0.3, corner_radius=0.1, stroke_width=3)
        col = VGroup(pair, VGroup(model, model_box)).arrange(DOWN, buff=1.2)
        self.place(col)
        arrows = VGroup(
            Arrow(anova.get_bottom(), model_box.get_top() + LEFT * 0.4, color=th.INK_4, stroke_width=3, buff=0.15),
            Arrow(reg.get_bottom(), model_box.get_top() + RIGHT * 0.4, color=th.INK_4, stroke_width=3, buff=0.15),
        )
        with self.narrate(
            "The school lecture gave you two recipes. "
            "One compared several group means with an F ratio. "
            "The other fitted a regression with several inputs. "
            "They looked alike, and they are the same technique. "
            "This lecture writes both as one matrix equation, and every formula the school lecture asked you "
            "to trust drops out of it."
        ) as t:
            t.wait_until("One compared")
            self.play(FadeIn(anova, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The other fitted")
            self.play(FadeIn(reg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture writes")
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.2), Write(model), Create(model_box),
                      run_time=1.6)

    def matrix_form(self):
        self.slide("design-matrix", "The model in matrix form", book_section="s-the-model-in-matrix-form")
        rows = [
            ["1", r"r_1", "0", "0"],
            ["1", r"r_2", "1", "0"],
            ["1", r"r_3", "0", "1"],
            [r"\vdots", r"\vdots", r"\vdots", r"\vdots"],
            ["1", r"r_n", "0", "1"],
        ]
        mat = Matrix(rows, element_to_mobject=lambda s: kit.math_label(s, size=th.SIZE_SMALL, color=th.INK),
                     v_buff=0.62, h_buff=1.45, bracket_h_buff=0.2)
        mat.get_brackets().set_color(th.INK_3)
        cols = mat.get_columns()
        heads = ["ones", "rainfall", "is B", "is C"]
        col_colors = [th.INK_3, self.colors[1], self.color, self.color]
        tags = VGroup(*[kit.label(h, size=th.SIZE_LABEL, color=c).next_to(cols[i], UP, buff=0.35)
                        for i, (h, c) in enumerate(zip(heads, col_colors))])
        tags[1].align_to(tags[0], DOWN)
        for tg in tags[2:]:
            tg.align_to(tags[0], DOWN)
        lhs = kit.formula(r"\mathbf y =", size=th.SIZE_MATH)
        rhs = kit.formula(r"\boldsymbol\beta + \boldsymbol\varepsilon", size=th.SIZE_MATH)
        eq = VGroup(lhs, VGroup(mat, tags), rhs).arrange(RIGHT, buff=0.3)
        lhs.match_y(mat)
        rhs.match_y(mat)
        dim = kit.math_label(r"X:\ n \times p", size=th.SIZE_LABEL, color=th.INK_3).next_to(mat, DOWN, buff=0.2)
        assume = kit.bullets(
            [
                r"$\mathbb{E}[\boldsymbol\varepsilon] = \mathbf 0$ and $\operatorname{Var}(\boldsymbol\varepsilon)"
                r" = \sigma^2 I$: mean zero, equal variance, uncorrelated.",
                r"$X$ is fixed and known, with full column rank $p$.",
                r"A category with $k$ levels fills $k-1$ indicator columns, against a baseline.",
            ],
            size=th.SIZE_SMALL,
            width=4.8,
        )
        row = VGroup(VGroup(eq, dim), assume).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Collect the n responses into a vector y, and every input into an n by p design matrix X. "
            "A column of ones supplies the intercept. "
            "A continuous input, such as rainfall, fills a column with its own values. "
            "A category with k levels fills k minus 1 columns of indicators, one per level other than a chosen "
            "baseline. "
            "The linear model says y equals X beta plus epsilon. "
            "The errors have mean zero and variance σ² times the identity: equal variances, and no correlation "
            "between them. "
            "X is treated as fixed, with linearly independent columns, so it has full column rank p."
        ) as t:
            self.play(FadeIn(lhs), FadeIn(mat.get_brackets()), FadeIn(dim), run_time=0.8)
            t.wait_until("A column of ones")
            self.play(FadeIn(cols[0]), FadeIn(tags[0]), run_time=0.7)
            t.wait_until("A continuous input")
            self.play(FadeIn(cols[1]), FadeIn(tags[1]), run_time=0.7)
            t.wait_until("A category with")
            self.play(FadeIn(cols[2]), FadeIn(cols[3]), FadeIn(tags[2:]), FadeIn(assume[2]), run_time=0.9)
            t.wait_until("The linear model says")
            self.play(Write(rhs), run_time=0.9)
            t.wait_until("The errors have")
            self.play(FadeIn(assume[0], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("X is treated")
            self.play(FadeIn(assume[1], shift=RIGHT * 0.1), run_time=0.7)

    def least_squares(self):
        self.slide("least-squares", "Least squares: the smallest residual sum of squares",
                   book_section="s-least-squares-and-the-normal-equations")
        r = kit.rng(2201)
        xs = np.linspace(1, 9, 10)
        ys = 3 + 1.2 * xs + r.normal(0, 1.5, len(xs))
        xb, yb = xs.mean(), ys.mean()
        sxx = ((xs - xb) ** 2).sum()
        sxy = ((xs - xb) * (ys - yb)).sum()
        syy = ((ys - yb) ** 2).sum()
        bhat = sxy / sxx

        def rss(b):
            return syy - 2 * b * sxy + b * b * sxx

        ax = kit.axes([0, 10, 1], [0, 15, 5], width=6.0, height=4.2, x_label="x", y_label="y")
        pts = kit.scatter(ax, xs, ys, color=th.INK_2, radius=0.065, opacity=1.0)
        slope = ValueTracker(bhat - 1.0)

        def fit_line():
            b = slope.get_value()
            a = yb - b * xb
            return Line(ax.c2p(0.3, a + b * 0.3), ax.c2p(9.7, a + b * 9.7), color=self.color, stroke_width=4)

        def residuals():
            b = slope.get_value()
            a = yb - b * xb
            return VGroup(*[Line(ax.c2p(x, y), ax.c2p(x, a + b * x), color=th.BAD, stroke_width=2.5)
                            for x, y in zip(xs, ys)])

        line = always_redraw(fit_line)
        res = always_redraw(residuals)
        left = VGroup(ax, pts)
        lo, hi = bhat - 1.2, bhat + 1.2
        ax2 = kit.axes([lo, hi, 0.4], [0, rss(lo) * 1.05, 20], width=4.6, height=3.4, show_y_axis=True,
                       x_label=r"\text{slope}", y_label=r"\operatorname{RSS}")
        bowl = ax2.plot(rss, x_range=[lo, hi, 0.01], color=th.INK_3, stroke_width=3)
        marker = always_redraw(lambda: Dot(ax2.c2p(slope.get_value(), rss(slope.get_value())), radius=0.09,
                                           color=self.color))
        right = VGroup(ax2, bowl)
        formula = kit.formula(r"\operatorname{RSS}(\boldsymbol\beta) = (\mathbf y - X\boldsymbol\beta)^\top"
                              r"(\mathbf y - X\boldsymbol\beta)", size=th.SIZE_MATH_SMALL)
        row = VGroup(left, right).arrange(RIGHT, buff=0.9)
        col = VGroup(row, formula).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Least squares chooses beta to make the residual sum of squares as small as possible. "
            "For one predictor, you can watch it happen. "
            "Each red segment is a residual: the vertical gap between a point and the line. "
            "Tilt the line, and the sum of the squared gaps changes. "
            "Plotted against the slope, it traces a bowl. "
            "The least-squares line sits at the bottom of that bowl. "
            "With many predictors the bowl lives in more dimensions, and the residual sum of squares is y minus "
            "X beta, transposed, times itself."
        ) as t:
            self.play(Create(ax), FadeIn(pts), run_time=1.0)
            t.wait_until("Each red segment")
            self.add(line, res)
            self.play(FadeIn(line), FadeIn(res), run_time=0.8)
            t.wait_until("Tilt the line")
            self.play(Create(ax2), run_time=0.6)
            self.add(marker)
            self.play(slope.animate.set_value(bhat + 1.0), run_time=t.until("Plotted against") or 2.5)
            self.play(Create(bowl), run_time=1.0)
            t.wait_until("The least-squares line")
            self.play(slope.animate.set_value(bhat), run_time=2.0)
            t.wait_until("With many predictors")
            self.play(Write(formula), run_time=1.2)

    def normal_equations(self):
        self.slide("normal-equations", "The normal equations", book_section="s-least-squares-and-the-normal-equations")
        d = kit.Derivation(
            [
                r"\operatorname{RSS}(\boldsymbol\beta) &= \mathbf y^\top\mathbf y - 2\boldsymbol\beta^\top X^\top"
                r"\mathbf y + \boldsymbol\beta^\top X^\top X\boldsymbol\beta",
                r"\frac{\partial\operatorname{RSS}}{\partial\boldsymbol\beta} &= -2X^\top\mathbf y + 2X^\top X"
                r"\boldsymbol\beta = \mathbf 0",
                r"X^\top X\boldsymbol\beta &= X^\top\mathbf y",
                r"\hat{\boldsymbol\beta} &= (X^\top X)^{-1}X^\top\mathbf y",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        notes = ["expand", "differentiate", "the normal equations", "full column rank"]
        tags = VGroup(*[kit.label(n, size=th.SIZE_LABEL, color=self.color) for n in notes])
        self.place(d, "left")
        d.shift(RIGHT * 0.3)
        for tag, line in zip(tags, d.lines):
            tag.move_to([th.SAFE_RIGHT - tag.width / 2, line.get_center()[1], 0])
        with self.narrate(
            "Expand the residual sum of squares. "
            "Differentiate with respect to beta, and set the result to zero. "
            "That gives the normal equations: X transpose X beta equals X transpose y. "
            "Because X has full column rank, X transpose X is invertible. "
            "So the solution is unique: beta hat equals X transpose X inverse, times X transpose y."
        ) as t:
            self.play(d.show(0), FadeIn(tags[0]), run_time=1.2)
            t.wait_until("Differentiate")
            self.play(d.show(1), FadeIn(tags[1]), run_time=1.2)
            t.wait_until("That gives")
            self.play(d.show(2), FadeIn(tags[2]), run_time=1.2)
            t.wait_until("So the solution")
            self.play(d.show(3), FadeIn(tags[3]), run_time=1.2)
            self.play(Circumscribe(d.lines[3], color=self.color, buff=0.12), run_time=1.0)

    def properties(self):
        self.slide("unbiased", "Unbiased, with a known variance", book_section="s-properties-of-the-estimator")
        d = kit.Derivation(
            [
                r"\hat{\boldsymbol\beta} &= (X^\top X)^{-1}X^\top(X\boldsymbol\beta + \boldsymbol\varepsilon)"
                r" = \boldsymbol\beta + (X^\top X)^{-1}X^\top\boldsymbol\varepsilon",
                r"\mathbb{E}[\hat{\boldsymbol\beta}] &= \boldsymbol\beta + (X^\top X)^{-1}X^\top\,"
                r"\mathbb{E}[\boldsymbol\varepsilon] = \boldsymbol\beta",
                r"\operatorname{Var}(\hat{\boldsymbol\beta}) &= (X^\top X)^{-1}X^\top(\sigma^2 I)X(X^\top X)^{-1}"
                r" = \sigma^2(X^\top X)^{-1}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=1.05,
        )
        uses = VGroup(
            kit.prose(r"uses only $\mathbb{E}[\boldsymbol\varepsilon] = \mathbf 0$", size=th.SIZE_LABEL,
                      color=self.color, width=None),
            kit.prose(r"uses $\operatorname{Var}(\boldsymbol\varepsilon) = \sigma^2 I$", size=th.SIZE_LABEL,
                      color=self.color, width=None),
        )
        uses[0].next_to(d.lines[1], DOWN, buff=0.12).align_to(d.lines[1][1], LEFT)
        uses[1].next_to(d.lines[2], DOWN, buff=0.12).align_to(d.lines[2][1], LEFT)
        note = kit.callout("note", r"Neither step needs the errors to be normal.", self.tier, width=7.0,
                           size=th.SIZE_SMALL)
        note.next_to(uses[1], DOWN, buff=0.45).align_to(d, LEFT)
        self.place(VGroup(d, uses, note))
        with self.narrate(
            "Substitute the model into the estimator. "
            "It splits into the truth, beta, plus a linear function of the noise. "
            "Take expectations. "
            "The noise has mean zero, so beta hat is unbiased, and that is the only assumption this step uses. "
            "For the variance, use the rule for a linear transformation, with σ² times the identity in the "
            "middle. "
            "The matrices collapse, leaving σ² times X transpose X inverse. "
            "Neither result needs the errors to be normal."
        ) as t:
            self.play(d.show(0), run_time=1.4)
            t.wait_until("Take expectations")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("The noise has")
            self.play(FadeIn(uses[0]), run_time=0.6)
            t.wait_until("For the variance")
            self.play(d.show(2), run_time=1.4)
            t.wait_until("The matrices collapse")
            self.play(FadeIn(uses[1]), run_time=0.6)
            t.wait_until("Neither result")
            self.play(FadeIn(note, shift=UP * 0.1), run_time=0.8)

    def gauss_markov(self):
        self.slide("gauss-markov", "Gauss-Markov: best among linear unbiased estimators",
                   book_section="s-properties-of-the-estimator")
        r = kit.rng(2203)
        xs = np.arange(1, 11, dtype=float)
        reps = 20000
        e = r.uniform(-3, 3, size=(reps, len(xs)))
        Ys = 1 + 2 * xs + e
        xc = xs - xs.mean()
        ols = (Ys * xc).sum(axis=1) / (xc ** 2).sum()
        endp = (Ys[:, -1] - Ys[:, 0]) / (xs[-1] - xs[0])
        edges = np.arange(1.0, 3.0001, 0.05)
        ax = kit.axes([1, 3, 0.25], [0, 2.4, 0.5], width=7.0, height=3.6, show_y_axis=False,
                      x_numbers=[1.0, 1.5, 2.0, 2.5, 3.0], decimals=1)
        h_ols = kit.bars(ax, edges, np.histogram(ols, bins=edges)[0] / (reps * 0.05), color=self.color,
                         fill_opacity=0.35)
        h_end = kit.bars(ax, edges, np.histogram(endp, bins=edges)[0] / (reps * 0.05), color=self.colors[1],
                         fill_opacity=0.25)
        truth = kit.vline(ax, 2.0, 2.35, color=th.INK)
        truth_tag = kit.math_label(r"\beta_1 = 2", size=th.SIZE_LABEL, color=th.INK).next_to(truth, UP, buff=0.08)
        key = kit.legend([(r"\text{least squares}", self.color), (r"(y_{10} - y_1)/9", self.colors[1])])
        key.move_to(ax.c2p(2.62, 1.75))
        plot = VGroup(ax, h_end, h_ols, truth, truth_tag, key)
        thm = kit.callout("theorem", r"With $\mathbb{E}[\boldsymbol\varepsilon] = \mathbf 0$ and "
                          r"$\operatorname{Var}(\boldsymbol\varepsilon) = \sigma^2 I$, and no normality, "
                          r"$\hat{\boldsymbol\beta}$ has the smallest variance among all linear unbiased "
                          r"estimators.", self.tier, title="Gauss-Markov", width=4.9, size=th.SIZE_SMALL)
        narrow = kit.prose(r"A biased or nonlinear estimator may still beat it.", size=th.SIZE_SMALL,
                           color=th.INK_3, width=4.9)
        side = VGroup(thm, narrow).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Gauss-Markov says least squares is the best linear unbiased estimator. "
            "Under mean-zero, equal-variance, uncorrelated errors, with no normality required, it has the "
            "smallest variance of any estimator that is linear in y and unbiased for beta. "
            "Here is a competitor: the slope through the first and last points only. "
            "It is linear in y, and it is unbiased too. "
            "Simulate twenty thousand samples with uniform errors, not normal ones. "
            "Both estimators centre on the true slope of 2, and least squares is visibly narrower. "
            "Best is a narrow claim, though. "
            "A biased estimator, or a nonlinear one built for a particular error distribution, is allowed to "
            "beat it."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Here is a competitor")
            self.play(Create(ax), Create(truth), FadeIn(truth_tag), FadeIn(key), run_time=1.0)
            t.wait_until("Simulate twenty")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in h_end], lag_ratio=0.02), run_time=1.6)
            t.wait_until("Both estimators")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in h_ols], lag_ratio=0.02), run_time=1.6)
            t.wait_until("Best is a narrow")
            self.play(FadeIn(narrow), run_time=0.8)

    def testing(self):
        self.slide("testing", "Testing one coefficient, or several",
                   book_section="s-testing-individual-coefficients-and-groups-of-them")
        assume = kit.prose(r"Add normality: $\boldsymbol\varepsilon \sim N(\mathbf 0, \sigma^2 I)$, and "
                           r"$\hat\sigma^2 = \operatorname{RSS}/(n-p)$.", size=th.SIZE_SMALL, color=th.INK_3,
                           width=None)
        t_stat = kit.formula(r"t = \frac{\hat\beta_j}{\hat\sigma\sqrt{[(X^\top X)^{-1}]_{jj}}} \sim t_{n-p}",
                             size=th.SIZE_MATH_SMALL)
        t_note = kit.prose(r"$H_0: \beta_j = 0$, two-sided.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        hyp = kit.prose(r"Several at once: $H_0: C\boldsymbol\beta = \mathbf d$, with $q$ constraints. Fit the "
                        r"full model, and the reduced model that obeys the constraint.", size=th.SIZE_SMALL,
                        color=th.INK_2, width=11.5)
        f_stat = kit.formula(r"F = \frac{(\operatorname{RSS}_{\text{reduced}} - \operatorname{RSS}_{\text{full}})/q}"
                             r"{\operatorname{RSS}_{\text{full}}/(n-p)} \sim F_{q,\,n-p}", size=th.SIZE_MATH_SMALL)
        special = kit.prose(r"A single coefficient's $t$-test is the case $q = 1$.", size=th.SIZE_SMALL,
                            color=self.color, width=None)
        top = VGroup(t_stat, t_note).arrange(RIGHT, buff=0.6)
        col = VGroup(assume, top, hyp, f_stat, special).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "To test, add normality: the errors are normal with variance σ², and σ² is estimated by the "
            "residual sum of squares over n minus p. "
            "One coefficient is tested with a t statistic: the estimate over its standard error, against t with "
            "n minus p degrees of freedom. "
            "Several coefficients at once need the general linear hypothesis, C beta equals d, with q "
            "constraints. "
            "Fit the model twice, once as given and once forced to obey the constraint. "
            "If the constraint is true, the reduced fit should be barely worse. "
            "The F statistic measures how much worse, per constraint, against the full model's noise. "
            "A single coefficient's t-test is the special case with one constraint."
        ) as t:
            self.play(FadeIn(assume), run_time=0.8)
            t.wait_until("One coefficient")
            self.play(Write(t_stat), FadeIn(t_note), run_time=1.4)
            t.wait_until("Several coefficients")
            self.play(FadeIn(hyp), run_time=0.8)
            t.wait_until("The F statistic")
            self.play(Write(f_stat), run_time=1.4)
            t.wait_until("A single coefficient's")
            self.play(FadeIn(special), run_time=0.7)

    def anova_is_regression(self):
        self.slide("anova-is-regression", "ANOVA is regression on indicators",
                   book_section="s-anova-is-regression-on-indicator-variables")
        model = kit.formula(r"y = \beta_0 + \beta_1 D_B + \beta_2 D_C + \varepsilon", size=th.SIZE_MATH_SMALL)
        ax, dots, names = dot_plot(th.INK_2, width=5.6, height=3.8)
        full_bars = VGroup(*[Line(ax.c2p(i + 0.7, MEANS[g]), ax.c2p(i + 1.3, MEANS[g]), color=self.color,
                                  stroke_width=5) for i, g in enumerate(NAMES)])
        full_res = VGroup(*[Line(ax.c2p(i + 1 + j, v), ax.c2p(i + 1 + j, MEANS[g]), color=self.color,
                                 stroke_width=3) for i, g in enumerate(NAMES) for j, v in zip(JITTER, GROUPS[g])
                            if v != MEANS[g]])
        red_line = Line(ax.c2p(0.5, GRAND), ax.c2p(3.5, GRAND), color=self.colors[1], stroke_width=4)
        red_res = VGroup(*[Line(ax.c2p(i + 1 + j + 0.035, v), ax.c2p(i + 1 + j + 0.035, GRAND),
                                color=self.colors[1], stroke_width=2.5)
                           for i, g in enumerate(NAMES) for j, v in zip(JITTER, GROUPS[g]) if v != GRAND])
        plot = VGroup(ax, names, dots, full_bars, full_res, red_line, red_res)
        fits = kit.Derivation(
            [
                r"\hat\beta_0 = \bar x_A,\ \ \hat\beta_1 = \bar x_B - \bar x_A,\ \ \hat\beta_2 = \bar x_C - \bar x_A",
                r"\operatorname{RSS}_{\text{full}} &= \text{SSW}",
                r"\operatorname{RSS}_{\text{reduced}} &= \text{SST}",
            ],
            size=th.SIZE_MATH_SMALL - 4,
            buff=0.35,
            dim=False,
        )
        fits.lines[1].set_color(self.color)
        fits.lines[2].set_color(self.colors[1])
        f = kit.formula(r"F = \frac{(\text{SST} - \text{SSW})/2}{\text{SSW}/(N-3)} = "
                        r"\frac{\text{SSB}/(k-1)}{\text{SSW}/(N-k)}", size=th.SIZE_MATH_SMALL - 4)
        right = VGroup(fits, f).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        col = VGroup(model, row).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Take the school lecture's three fertilisers, with A as the baseline and indicators for B and C. "
            "Least squares sets the intercept to group A's mean, and each indicator's weight to that group's gap "
            "from A. "
            "Those are exactly the weights that make every fitted value its own group's mean. "
            "So the full model's residuals are each plant's deviation from its group mean, and their sum of "
            "squares is SSW. "
            "Now drop both indicators. "
            "The reduced model fits the grand mean everywhere, so its residual sum of squares is SST. "
            "Test that both weights are zero, with 2 constraints. "
            "The general F statistic becomes the school ANOVA F, unchanged. "
            "ANOVA is not like regression on indicators. It is regression on indicators."
        ) as t:
            self.play(Write(model), Create(ax), FadeIn(names), FadeIn(dots), run_time=1.2)
            t.wait_until("Least squares sets")
            self.play(fits.show(0), run_time=1.0)
            t.wait_until("Those are exactly")
            self.play(LaggedStart(*[Create(b) for b in full_bars], lag_ratio=0.3), run_time=1.0)
            t.wait_until("So the full model's")
            self.play(LaggedStart(*[Create(s) for s in full_res], lag_ratio=0.05), fits.show(1), run_time=1.4)
            t.wait_until("The reduced model")
            self.play(Create(red_line), LaggedStart(*[Create(s) for s in red_res], lag_ratio=0.05),
                      fits.show(2), run_time=1.6)
            t.wait_until("The general F")
            self.play(Write(f), run_time=1.4)

    def intervals(self):
        self.slide("intervals", "Confidence and prediction intervals",
                   book_section="s-confidence-intervals-and-prediction-intervals")
        r = kit.rng(2202)
        xs = np.sort(r.uniform(0, 10, 20))
        ys = 5 + 0.8 * xs + r.normal(0, 1.2, 20)
        b1, b0 = np.polyfit(xs, ys, 1)
        s = float(np.sqrt(((ys - b0 - b1 * xs) ** 2).sum() / 18))
        tc = float(stats.t.ppf(0.975, 18))
        xb, sxx = xs.mean(), ((xs - xs.mean()) ** 2).sum()
        ax = kit.axes([0, 10, 2], [0, 18, 4], width=6.4, height=4.2, x_label="x", y_label="y")
        grid = np.linspace(0, 10, 120)

        def band(extra, color, opacity):
            half = tc * s * np.sqrt(extra + 1 / 20 + (grid - xb) ** 2 / sxx)
            upper = [ax.c2p(x, b0 + b1 * x + h) for x, h in zip(grid, half)]
            lower = [ax.c2p(x, b0 + b1 * x - h) for x, h in zip(grid, half)]
            return Polygon(*upper, *lower[::-1], fill_color=color, fill_opacity=opacity, stroke_width=0)

        pi_band = band(1, self.colors[1], 0.16)
        ci_band = band(0, self.color, 0.3)
        line = Line(ax.c2p(0, b0), ax.c2p(10, b0 + b1 * 10), color=self.color, stroke_width=4)
        pts = kit.scatter(ax, xs, ys, color=th.INK_2, radius=0.06, opacity=1.0)
        plot = VGroup(ax, pi_band, ci_band, line, pts)
        ci = kit.formula(r"\hat y_0 \pm t_{n-p,\,\alpha/2}\,\hat\sigma\sqrt{x_0^\top (X^\top X)^{-1} x_0}",
                         size=th.SIZE_MATH_SMALL - 2, color=self.color)
        pi = kit.formula(r"\hat y_0 \pm t_{n-p,\,\alpha/2}\,\hat\sigma\sqrt{1 + x_0^\top (X^\top X)^{-1} x_0}",
                         size=th.SIZE_MATH_SMALL - 2, color=self.colors[1])
        ci_l = kit.prose(r"Mean response $\mathbb E[Y \mid x_0]$", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        pi_l = kit.prose(r"One new observation at $x_0$", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        extra = kit.prose(r"The extra $1$ is the new point's own error variance.", size=th.SIZE_SMALL,
                          color=th.INK_2, width=5.4)
        side = VGroup(ci_l, ci, pi_l, pi, extra).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        extra.shift(DOWN * 0.15)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "At a new input x nought, the fitted value is x nought transposed times beta hat. "
            "A confidence interval for the mean response accounts only for uncertainty in the fitted line. "
            "Across x, it traces a narrow band that pinches near the middle of the data. "
            "A prediction interval for one new observation adds a 1 under the square root. "
            "That 1 is the new point's own error variance, on top of the uncertainty in the mean. "
            "So the prediction band is always wider. "
            "It answers a harder question: not where the average is, but where one more point will land."
        ) as t:
            self.play(Create(ax), FadeIn(pts), Create(line), run_time=1.2)
            t.wait_until("A confidence interval")
            self.play(FadeIn(ci_l), Write(ci), run_time=1.2)
            t.wait_until("Across x")
            self.play(FadeIn(ci_band), run_time=1.0)
            t.wait_until("A prediction interval")
            self.play(FadeIn(pi_l), Write(pi), run_time=1.2)
            t.wait_until("That 1 is")
            self.play(FadeIn(pi_band), FadeIn(extra), run_time=1.0)

    def diagnostics(self):
        self.slide("diagnostics", "Reading the residuals", book_section="s-diagnostics")

        def panel(seed, kind, title, color):
            r = kit.rng(seed)
            ax = kit.axes([0, 10, 2], [-4, 4, 2], width=3.6, height=2.2, show_y_axis=True)
            zero = DashedLine(ax.c2p(0, 0), ax.c2p(10, 0), color=th.INK_4, stroke_width=1.5)
            f = np.sort(r.uniform(0.5, 9.5, 40))
            if kind == "none":
                e = r.normal(0, 1.0, 40)
            elif kind == "curve":
                e = 0.16 * (f - 5) ** 2 - 1.3 + r.normal(0, 0.45, 40)
            else:
                e = r.normal(0, 1, 40) * (0.12 + 0.3 * f)
            e = np.clip(e, -3.8, 3.8)
            dots = kit.scatter(ax, f, e, color=color, radius=0.045, opacity=0.9)
            name = kit.label(title, size=th.SIZE_LABEL, color=th.INK_2)
            name.next_to(ax, UP, buff=0.15)
            return VGroup(name, ax, zero, dots)

        p1 = panel(2204, "none", "No pattern: fine", self.color)
        p2 = panel(2205, "curve", "A curve: missing term", th.BAD)
        p3 = panel(2206, "fan", "A fan: unequal variance", th.BAD)
        panels = VGroup(p1, p2, p3).arrange(RIGHT, buff=0.5)
        axis_note = kit.prose(r"Residuals against fitted values.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        r = kit.rng(2207)
        lx = r.uniform(1, 4, 12)
        ly = 2 + 0.5 * lx + r.normal(0, 0.4, 12)
        ax4 = kit.axes([0, 10, 2], [0, 8, 2], width=3.6, height=2.2)
        all_x, all_y = np.append(lx, 9.0), np.append(ly, 1.0)
        b_with = np.polyfit(all_x, all_y, 1)
        b_without = np.polyfit(lx, ly, 1)
        l_with = Line(ax4.c2p(0, b_with[1]), ax4.c2p(10, b_with[1] + 10 * b_with[0]), color=th.BAD, stroke_width=3)
        l_without = DashedLine(ax4.c2p(0, b_without[1]), ax4.c2p(10, b_without[1] + 10 * b_without[0]),
                               color=th.INK_3, stroke_width=3)
        dots4 = kit.scatter(ax4, lx, ly, color=th.INK_2, radius=0.045)
        lever = Dot(ax4.c2p(9.0, 1.0), radius=0.08, color=th.BAD)
        lev_plot = VGroup(ax4, l_without, l_with, dots4, lever)
        lev_text = kit.prose(r"\textbf{Leverage}: the diagonal of $H = X(X^\top X)^{-1}X^\top$, how unusual a "
                             r"point's inputs are. \textbf{Cook's distance} combines leverage with the residual, "
                             r"flagging points whose removal would move $\hat{\boldsymbol\beta}$ a lot.",
                             size=th.SIZE_SMALL, color=th.INK_2, width=7.6)
        lower = VGroup(lev_plot, lev_text).arrange(RIGHT, buff=0.6)
        col = VGroup(VGroup(panels, axis_note).arrange(DOWN, buff=0.2), lower).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Plot the residuals against the fitted values. "
            "A healthy fit shows no pattern at all. "
            "A curve suggests a missing term, such as a square. "
            "A fan suggests the error variance is not constant. "
            "Leverage, the diagonal of the hat matrix, measures how unusual a point's inputs are. "
            "One point far out on its own can pull the whole line towards itself. "
            "Cook's distance combines leverage with the size of the residual, and flags points whose removal "
            "would move the coefficients substantially."
        ) as t:
            self.play(FadeIn(axis_note), Create(p1[1]), Create(p2[1]), Create(p3[1]), run_time=0.8)
            t.wait_until("A healthy fit")
            self.play(FadeIn(p1[0]), FadeIn(p1[2]), LaggedStart(*[FadeIn(d) for d in p1[3]], lag_ratio=0.02),
                      run_time=1.0)
            t.wait_until("A curve suggests")
            self.play(FadeIn(p2[0]), FadeIn(p2[2]), LaggedStart(*[FadeIn(d) for d in p2[3]], lag_ratio=0.02),
                      run_time=1.0)
            t.wait_until("A fan suggests")
            self.play(FadeIn(p3[0]), FadeIn(p3[2]), LaggedStart(*[FadeIn(d) for d in p3[3]], lag_ratio=0.02),
                      run_time=1.0)
            t.wait_until("Leverage, the diagonal")
            self.play(Create(ax4), FadeIn(dots4), Create(l_without), FadeIn(lev_text), run_time=1.2)
            t.wait_until("One point far out")
            self.play(FadeIn(lever, scale=0.5), ReplacementTransform(l_without.copy(), l_with), run_time=1.4)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Linearity} in the parameters, not the raw inputs: a squared term or an interaction "
                r"still fits.",
                r"\textbf{Independence.} Clustered or time-ordered data make the standard errors too small.",
                r"\textbf{Constant variance.} Without it $\hat{\boldsymbol\beta}$ stays unbiased, but it is no "
                r"longer best and $\sigma^2(X^\top X)^{-1}$ is wrong.",
                r"\textbf{Normality.} Needed for exact $t$ and $F$; without it they are approximately valid for "
                r"large $n$.",
                r"\textbf{Full column rank.} An exact linear dependence makes $X^\top X$ singular: no unique "
                r"$\hat{\boldsymbol\beta}$.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five assumptions carry this lecture. "
            "Linearity means linear in the parameters, not in the raw inputs, so a squared term or an "
            "interaction still fits the framework. "
            "Independence fails for clustered or time-ordered data, and then the standard errors understate the "
            "real uncertainty. "
            "Constant variance: without it, beta hat stays unbiased, but it is no longer best, and the variance "
            "formula is wrong. "
            "Normality is needed for the t and F distributions to be exact. Without it, they are approximately "
            "valid for large n. "
            "And full column rank: if one column is an exact combination of others, X transpose X is singular "
            "and beta hat has no unique solution."
        ) as t:
            for i, cue in enumerate(["Linearity means", "Independence fails", "Constant variance",
                                     "Normality is needed", "And full column"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "Worked example: the fertiliser fit", book_section="s-a-worked-example")
        rows = [["1", "0", "0"], [r"\vdots", r"\vdots", r"\vdots"], ["1", "1", "0"], [r"\vdots", r"\vdots", r"\vdots"],
                ["1", "0", "1"], [r"\vdots", r"\vdots", r"\vdots"]]
        mat = Matrix(rows, element_to_mobject=lambda s: kit.math_label(s, size=th.SIZE_SMALL, color=th.INK),
                     v_buff=0.5, h_buff=0.8, bracket_h_buff=0.15)
        mat.get_brackets().set_color(th.INK_3)
        x_eq = VGroup(kit.formula(r"X =", size=th.SIZE_MATH_SMALL), mat).arrange(RIGHT, buff=0.2)
        braces = VGroup()
        labels = ["A", "B", "C"]
        ents = mat.get_rows()
        for k in range(3):
            block = VGroup(ents[2 * k], ents[2 * k + 1])
            br = Brace(block, RIGHT, buff=0.35, color=th.INK_4)
            lab = kit.label(f"4 plants, {labels[k]}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(br, RIGHT, 0.1)
            braces.add(VGroup(br, lab))
        y_vec = kit.formula(r"\mathbf y = (10,12,11,13,\ 14,16,15,15,\ 9,11,10,8)^\top", size=th.SIZE_MATH_SMALL - 4)
        left = VGroup(x_eq, braces)
        res = kit.Derivation(
            [
                r"\hat{\boldsymbol\beta} &= (11.5,\ 3.5,\ -2.0)",
                r"\operatorname{RSS}_{\text{full}} &= 12 = \text{SSW}",
                r"\operatorname{RSS}_{\text{reduced}} &= 74 = \text{SST}",
                r"F &= \frac{(74 - 12)/2}{12/9} = 23.25",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.38,
        )
        row = VGroup(left, res).arrange(RIGHT, buff=0.7)
        col = VGroup(y_vec, row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Run the school lecture's data through the matrix machinery. "
            "The response vector holds the twelve heights, four plants per fertiliser. "
            "The design matrix has a column of ones, a column marking fertiliser B, and a column marking C. "
            "Least squares gives 11.5, 3.5, and minus 2: group A's mean, and the gaps from it to B and to C. "
            "The full model's residual sum of squares is 12, which is SSW. "
            "The intercept-only model's is 74, which is SST. "
            "With 2 constraints and 9 residual degrees of freedom, F is 62 over 2, divided by 12 over 9: 23.25. "
            "That matches the school ANOVA table to the decimal."
        ) as t:
            self.play(FadeIn(y_vec), run_time=0.8)
            t.wait_until("The design matrix")
            self.play(FadeIn(x_eq), LaggedStart(*[FadeIn(b) for b in braces], lag_ratio=0.3), run_time=1.4)
            t.wait_until("Least squares gives")
            self.play(res.show(0), run_time=1.0)
            t.wait_until("The full model's")
            self.play(res.show(1), run_time=0.9)
            t.wait_until("The intercept-only")
            self.play(res.show(2), run_time=0.9)
            t.wait_until("With 2 constraints")
            self.play(res.show(3), run_time=1.1)
            t.wait_until("That matches")
            self.play(Circumscribe(res.lines[3], color=self.color, buff=0.12), run_time=1.0)
