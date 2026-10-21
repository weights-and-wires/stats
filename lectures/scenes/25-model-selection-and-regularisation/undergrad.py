"""Chapter 25, undergraduate tier: bias-variance, cross-validation, AIC/BIC, ridge, lasso.

Teaches from content/chapters/25-model-selection-and-regularisation/undergrad.md.
Numbers (checked with numpy and scipy; the helper functions below are the
ones the slides call):

- Curved truth used for illustration: f(x) = 30 + 60(1 - e^{-x/3}),
  noise N(0, 6^2), 20 equally spaced x on [0, 12]. Averaged over the 20
  design points and 4000 training samples (seed 2599): degree 1 has
  squared bias 58.1 and variance 3.6; degree 3 has 0.4 and 7.2; degree 8
  has 0.0 and 16.2 (variance = 36(d + 1)/20 exactly). The panels show 12
  training samples each (seed 2592).
- Training and test error by degree 1 to 10 (4000 simulated samples,
  seed 2551, test error on fresh responses at the same x): training 90.6,
  36.8, 29.4, 27.2, 25.3, 23.5, 21.7, 19.9, 18.1, 16.3; test 97.9, 47.4,
  43.4, 44.9, 46.8, 48.7, 50.6, 52.3, 54.0, 55.8. Gap 7.3 at degree 1,
  39.5 at degree 10.
- The tier's simulated data (seed 0, n = 30, p = 5, standardised X,
  beta = (2, -1, 0, 0, 0.5), noise sd 1.5). OLS with an intercept:
  training MSE 1.590; leave-one-out CV by 30 refits 2.5443 and by the
  hat-matrix shortcut 2.5443; largest leverage 0.445, leverages sum to 6.
- AIC against BIC penalty per parameter: 2 against ln n; ln n > 2 once
  n > e^2 = 7.39, that is n >= 8.
- AIC/BIC example: curved truth above with n = 40 equally spaced x on
  [0, 12] (seed 2584), polynomial degree 1 to 6, k = degree + 1,
  n ln(RSS/n) + 2k = 176.6, 146.1, 140.2, 139.5, 140.8, 142.8 (minimum at
  degree 4) and n ln(RSS/n) + k ln n = 180.0, 151.1, 147.0, 148.0,
  150.9, 154.6 (minimum at degree 3). This is not the quadratic example
  in deep/undergrad.md and the teacher deck (y = 1 + 2x - 3x^2, seed 1),
  where AIC, BIC, and LOO all pick degree 2; the truth here is not a
  polynomial, so there is no true degree. Rechecked 2026-10-17.
- Ridge on the tier's data (no intercept, as in the tier's code):
  lambda = 0: (1.971, -0.713, -0.286, -0.725, 0.596); lambda = 1:
  (1.891, -0.673, -0.281, -0.735, 0.563); lambda = 10: (1.415, -0.452,
  -0.243, -0.727, 0.368); lambda = 100: (0.450, -0.111, -0.099, -0.322,
  0.060).
- Lasso on the same data, objective RSS + lambda sum |beta_j|, coordinate
  descent: coefficients reach zero at lambda of about 16.5 (beta_3), 24.5
  (beta_5), 38.5 (beta_2), 76.5 (beta_4), and 123.5 (beta_1, the value
  2 max_j |x_j' y|).
- Geometry illustration: RSS contours (b - b_hat)' A (b - b_hat) with
  A = [[1, 0.5], [0.5, 1]], b_hat = (1.9, 0.9), budget t = 1. The lasso
  solution is the corner (1, 0) (contour level 2.43); the ridge solution
  is (0.820, 0.572) (level 1.628).
"""

from manim import *

import kit
from kit import theme as th

DEGREES = list(range(1, 11))
TRAIN = [90.6, 36.8, 29.4, 27.2, 25.3, 23.5, 21.7, 19.9, 18.1, 16.3]
TEST = [97.9, 47.4, 43.4, 44.9, 46.8, 48.7, 50.6, 52.3, 54.0, 55.8]
A_MAT = np.array([[1.0, 0.5], [0.5, 1.0]])
B_HAT = np.array([1.9, 0.9])


def left_axis(ax, ticks, fmt="{:g}"):
    """Draws the y-axis at the left edge, for axes whose x-range straddles zero."""
    ax.y_axis.set_opacity(0)
    x0 = ax.x_range[0]
    line = Line(ax.c2p(x0, ax.y_range[0]), ax.c2p(x0, ax.y_range[1]), color=th.INK_3, stroke_width=th.STROKE_AXIS)
    labels = VGroup(*[kit.math_label(fmt.format(v), size=th.SIZE_LABEL - 2, color=th.INK_3)
                      .next_to(ax.c2p(x0, v), LEFT, buff=0.14) for v in ticks])
    ax.add(line, labels)
    return ax


def truth(x):
    return 30 + 60 * (1 - np.exp(-x / 3))


def tier_data():
    rng = np.random.default_rng(0)
    n, p = 30, 5
    X = rng.normal(size=(n, p))
    X = (X - X.mean(0)) / X.std(0)
    beta_true = np.array([2.0, -1.0, 0.0, 0.0, 0.5])
    y = X @ beta_true + rng.normal(scale=1.5, size=n)
    return X, y


def ridge(X, y, lam):
    return np.linalg.solve(X.T @ X + lam * np.eye(X.shape[1]), X.T @ y)


def lasso_path(X, y, lams, sweeps=300):
    b = np.zeros(X.shape[1])
    out = []
    a = (X ** 2).sum(0)
    for lam in lams:
        for _ in range(sweeps):
            for j in range(X.shape[1]):
                r = y - X @ b + X[:, j] * b[j]
                z = X[:, j] @ r
                b[j] = np.sign(z) * max(abs(z) - lam / 2, 0) / a[j]
        out.append(b.copy())
    return np.array(out)


def loocv(X, y):
    Xi = np.c_[np.ones(len(y)), X]
    H = Xi @ np.linalg.solve(Xi.T @ Xi, Xi.T)
    h = np.diag(H)
    res = y - H @ y
    short = np.mean((res / (1 - h)) ** 2)
    brute = []
    for i in range(len(y)):
        m = np.arange(len(y)) != i
        b = np.linalg.lstsq(Xi[m], y[m], rcond=None)[0]
        brute.append((y[i] - Xi[i] @ b) ** 2)
    return short, float(np.mean(brute)), float(np.mean(res ** 2)), h


def aic_bic():
    n = 40
    x = np.linspace(0, 12, n)
    xs = (x - 6) / 6
    y = truth(x) + kit.rng(2584).normal(0, 6, n)
    rows = []
    for d in range(1, 7):
        k = d + 1
        rss = np.sum((y - np.polyval(np.polyfit(xs, y, d), xs)) ** 2)
        base = n * np.log(rss / n)
        rows.append((d, base + 2 * k, base + k * np.log(n)))
    return rows


def ellipse(level):
    # Points b with (b - b_hat)' A (b - b_hat) = level, in coefficient units.
    vals, vecs = np.linalg.eigh(A_MAT)
    ts = np.linspace(0, 2 * np.pi, 200)
    pts = [B_HAT + vecs @ (np.sqrt(level / vals) * np.array([np.cos(t), np.sin(t)])) for t in ts]
    return pts


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Model selection and regularisation, derived. "
                "How do you choose among models without fooling yourself?"
            )
        )
        self.decomposition()
        self.bias_variance()
        self.optimism()
        self.k_fold()
        self.leave_one_out()
        self.penalties()
        self.aic_example()
        self.ridge_slide()
        self.geometry()
        self.lasso_slide()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"Expected prediction error $= \sigma^2 + \text{bias}^2 + \text{variance}$.",
                r"Training error is optimistic; cross-validation estimates test error.",
                r"AIC adds $2k$, BIC adds $k\ln n$: BIC prefers smaller models once $n > 7$.",
                r"Ridge shrinks every coefficient; the lasso sets some to exactly zero.",
            ],
            narration=(
                "Here is what to keep. "
                "Expected prediction error splits into irreducible noise, squared bias, and variance. "
                "Training error is optimistic, and cross-validation estimates test error by holding data back. "
                "AIC and BIC penalise parameters, and BIC's heavier penalty prefers smaller models once n is above "
                "7. "
                "Ridge regression shrinks every coefficient, and the lasso sets some to exactly zero. "
                "The next chapter asks what a model that predicts well can say about changing something."
            ),
            stepping_up=(
                "The postgraduate lecture derives AIC from Kullback-Leibler risk and BIC from a Laplace "
                "approximation, gives ridge a Bayesian reading, and states when the lasso finds the right variables."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def decomposition(self):
        self.slide("decomposition", "Expected prediction error, decomposed",
                   book_section="s-expected-prediction-error-decomposed")
        setup = kit.prose(r"$Y_0 = f(x_0) + \varepsilon$, with $\mathbb{E}[\varepsilon] = 0$, "
                          r"$\operatorname{Var}(\varepsilon) = \sigma^2$, and $\varepsilon$ independent of the data "
                          r"that built $\hat f$.", size=th.SIZE_SMALL, width=12.4)
        d = kit.Derivation(
            [
                r"\mathbb{E}\big[(Y_0 - \hat f(x_0))^2\big] &= \mathbb{E}\big[(\varepsilon + f(x_0) - "
                r"\mathbb{E}\hat f(x_0) + \mathbb{E}\hat f(x_0) - \hat f(x_0))^2\big]",
                r"&= \sigma^2 + \big(\mathbb{E}\hat f(x_0) - f(x_0)\big)^2 + \mathbb{E}\big[(\hat f(x_0) - "
                r"\mathbb{E}\hat f(x_0))^2\big]",
                r"&= \sigma^2 + \operatorname{Bias}(\hat f(x_0))^2 + \operatorname{Var}(\hat f(x_0))",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.45,
        )
        last = d.lines[2]
        parts = kit.formula(r"\sigma^2", r"\operatorname{Bias}^2", r"\operatorname{Var}", size=th.SIZE_SMALL)
        notes = VGroup(
            kit.prose(r"\textbf{irreducible}: noise no function of $x_0$ can predict", size=th.SIZE_LABEL,
                      color=th.INK_3, width=3.8),
            kit.prose(r"\textbf{bias}: a model too rigid to represent $f$", size=th.SIZE_LABEL, color=th.INK_3,
                      width=3.8),
            kit.prose(r"\textbf{variance}: a model that moves with its training sample", size=th.SIZE_LABEL,
                      color=th.INK_3, width=3.8),
        ).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        col = VGroup(setup, d, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Fix a point x nought, and suppose a fresh response there is the true function plus noise with mean "
            "zero and variance σ², independent of the training data. "
            "Inside the expected squared error, add and subtract the average prediction. "
            "Expand the square. "
            "The cross terms vanish, because the noise has mean zero and is independent of the fit, and because "
            "the fit minus its own mean has mean zero. "
            "Three terms remain. "
            "σ² is the irreducible error. "
            "Squared bias is the price of a model too rigid to represent f. "
            "Variance is the price of a model sensitive enough to move with whichever sample it saw."
        ) as t:
            self.play(FadeIn(setup), run_time=0.8)
            t.wait_until("Inside the expected")
            self.play(d.show(0), run_time=1.4)
            t.wait_until("The cross terms")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("Three terms remain")
            self.play(d.show(2), run_time=1.2)
            for i, cue in enumerate(["σ² is the irreducible", "Squared bias is", "Variance is the price"]):
                t.wait_until(cue)
                self.play(FadeIn(notes[i], shift=UP * 0.1), run_time=0.6)

    def bias_variance(self):
        self.slide("bias-variance", "Bias and variance, seen", book_section="s-expected-prediction-error-decomposed")
        n = 20
        x = np.linspace(0, 12, n)
        xs = (x - 6) / 6
        panels = VGroup()
        stats_ = {1: (58.1, 3.6), 8: (0.0, 16.2)}
        for d in (1, 8):
            ax = kit.axes([0, 12, 2], [0, 110, 20], width=5.6, height=3.4, x_numbers=[0, 4, 8, 12],
                          y_numbers=[0, 50, 100])
            r = kit.rng(2592)
            fits = VGroup()
            for _ in range(12):
                y = truth(x) + r.normal(0, 6, n)
                coef = np.polyfit(xs, y, d)
                fits.add(ax.plot(lambda v, c=coef: float(np.polyval(c, (v - 6) / 6)), x_range=[0, 12, 0.05],
                                 color=self.color, stroke_width=1.8, stroke_opacity=0.6))
            true = ax.plot(truth, x_range=[0, 12, 0.05], color=th.INK, stroke_width=3.5)
            b2, var = stats_[d]
            head = kit.label(f"Degree {d}: " + ("rigid" if d == 1 else "flexible"), size=th.SIZE_LABEL + 2,
                             color=th.INK_2, weight=SEMIBOLD)
            nums = kit.prose(rf"bias$^2$ $\approx {b2:.1f}$, \ variance $\approx {var:.1f}$", size=th.SIZE_SMALL,
                             color=self.color, width=None)
            panels.add(VGroup(head, VGroup(ax, fits, true), nums).arrange(DOWN, buff=0.25, aligned_edge=LEFT))
        panels.arrange(RIGHT, buff=0.8, aligned_edge=UP)
        key = kit.legend([(r"\text{true } f", th.INK), (r"\text{fits to 12 training samples}", self.color)])
        foot = kit.prose(r"Averaged over the 20 inputs, with $\sigma^2 = 36$.", size=th.SIZE_LABEL, color=th.INK_3,
                         width=None)
        bottom = VGroup(key, foot).arrange(RIGHT, buff=0.8)
        col = VGroup(panels, bottom).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Here are the two terms you can control, seen directly. "
            "Draw twelve training samples from the same curved truth, and fit a model to each. "
            "Straight lines all agree with each other, so their variance is small, but all of them miss the curve "
            "in the same way: that is bias, and no amount of data removes it. "
            "Degree-8 polynomials follow the curve on average, so their bias is close to zero, but they disagree "
            "with each other, especially near the edges: that is variance. "
            "It shrinks only as the sample grows, and it is what produced the wiggly curve of the school tier."
        ) as t:
            self.play(FadeIn(panels[0][0]), FadeIn(panels[1][0]), Create(panels[0][1][0]), Create(panels[1][1][0]),
                      Create(panels[0][1][2]), Create(panels[1][1][2]), FadeIn(key), FadeIn(foot), run_time=1.2)
            t.wait_until("Straight lines")
            self.play(LaggedStart(*[Create(c) for c in panels[0][1][1]], lag_ratio=0.12), run_time=2.0)
            self.play(FadeIn(panels[0][2]), run_time=0.6)
            t.wait_until("Degree-8")
            self.play(LaggedStart(*[Create(c) for c in panels[1][1][1]], lag_ratio=0.12), run_time=2.0)
            self.play(FadeIn(panels[1][2]), run_time=0.6)

    def optimism(self):
        self.slide("optimism", "Why training error is optimistic", book_section="s-why-training-error-is-optimistic")
        ax = kit.axes([0.5, 10.5, 1], [0, 105, 20], width=7.4, height=4.0, x_numbers=DEGREES,
                      y_numbers=[0, 20, 40, 60, 80, 100], x_label=r"\text{polynomial degree}",
                      y_label=r"\text{mean squared error}")
        tr_pts = [ax.c2p(d, v) for d, v in zip(DEGREES, TRAIN)]
        te_pts = [ax.c2p(d, v) for d, v in zip(DEGREES, TEST)]
        tr = VMobject(color=self.colors[1], stroke_width=th.STROKE_CURVE).set_points_as_corners(tr_pts)
        te = VMobject(color=self.color, stroke_width=th.STROKE_CURVE).set_points_as_corners(te_pts)
        gap = Polygon(*te_pts, *reversed(tr_pts), fill_color=th.MARK, fill_opacity=0.7, stroke_width=0)
        gap.set_z_index(-1)
        floor = DashedLine(ax.c2p(0.5, 36), ax.c2p(10.5, 36), color=th.INK_4, stroke_width=2)
        f_tag = kit.math_label(r"\sigma^2 = 36", size=th.SIZE_LABEL, color=th.INK_4).next_to(ax.c2p(10.5, 36), UR,
                                                                                         buff=0.05)
        k_tr = kit.label("training", size=th.SIZE_LABEL, color=self.colors[1]).next_to(tr_pts[-1], DOWN, buff=0.12)
        k_te = kit.label("test", size=th.SIZE_LABEL, color=self.color).next_to(te_pts[-1], UP, buff=0.12)
        g_tag = kit.label("optimism", size=th.SIZE_LABEL, color=th.WARN, weight=SEMIBOLD).move_to(ax.c2p(8.3, 36))
        plot = VGroup(ax, gap, floor, f_tag, tr, te, k_tr, k_te, g_tag)
        side = VGroup(
            kit.prose(r"Fitting minimises training error directly, so it is a downward-biased estimate of "
                      r"$\mathbb{E}[(Y_0 - \hat f(x_0))^2]$.", size=th.SIZE_SMALL, color=th.INK_2, width=4.4),
            kit.prose(r"Training error falls monotonically. Test error falls, bottoms out, then rises.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.4),
            kit.prose(r"Here the gap grows from about 7 at degree 1 to about 40 at degree 10.", size=th.SIZE_SMALL,
                      color=th.WARN, width=4.4),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Training error is computed on the same data used to choose the fit. "
            "The fitting procedure has already minimised it, so it underestimates the error at a fresh point. "
            "As flexibility grows, training error falls every time, towards zero for a model that can interpolate. "
            "Test error falls while extra flexibility removes bias faster than it adds variance, then turns up. "
            "The gap between the two curves is the optimism of training error, and it widens as flexibility grows: "
            "here from about 7 to about 40."
        ) as t:
            self.play(Create(ax), Create(floor), FadeIn(f_tag), FadeIn(side[0]), run_time=1.0)
            t.wait_until("As flexibility grows")
            self.play(Create(tr), FadeIn(k_tr), run_time=1.4)
            t.wait_until("Test error falls")
            self.play(Create(te), FadeIn(k_te), FadeIn(side[1]), run_time=1.4)
            t.wait_until("The gap between")
            self.play(FadeIn(gap), FadeIn(g_tag), FadeIn(side[2]), run_time=1.0)

    def k_fold(self):
        self.slide("k-fold", "k-fold cross-validation",
                   book_section="s-estimating-test-error-without-a-separate-population")
        k = 5
        grid = VGroup()
        for row in range(k):
            cells = VGroup(*[RoundedRectangle(width=1.5, height=0.5, corner_radius=0.06, stroke_width=0,
                                              fill_color=th.BAD if col == row else self.colors[1],
                                              fill_opacity=0.65 if col == row else 0.35)
                             for col in range(k)]).arrange(RIGHT, buff=0.08)
            name = kit.label(f"Fit {row + 1}", size=th.SIZE_LABEL, color=th.INK_3)
            name.next_to(cells, LEFT, buff=0.3)
            grid.add(VGroup(name, cells))
        grid.arrange(DOWN, buff=0.18, aligned_edge=RIGHT)
        heads = VGroup(*[kit.label(f"fold {i + 1}", size=th.SIZE_LABEL - 2, color=th.INK_4)
                         .next_to(grid[0][1][i], UP, buff=0.12) for i in range(k)])
        key = kit.legend([(r"\text{train on these}", self.colors[1]), (r"\text{score on this}", th.BAD)])
        left = VGroup(VGroup(heads, grid), key).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        f = kit.formula(r"\text{CV}_{(k)} = \frac{1}{k}\sum_{j=1}^{k} \text{MSE}_j", size=th.SIZE_MATH_SMALL)
        fn = kit.prose(r"$\text{MSE}_j$: the error on fold $j$ of the model fitted without fold $j$.",
                       size=th.SIZE_SMALL, color=th.INK_3, width=4.4)
        why = kit.prose(r"Every point is held out exactly once, so no data is wasted and no single split decides.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=4.4)
        right = VGroup(f, fn, why).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "A single train-test split wastes data and depends on which rows land in the test set. "
            "k-fold cross-validation splits the data into k roughly equal folds. "
            "Fit the model with the first fold held out, and score it on that fold. "
            "Then hold out the second fold, and so on, until every fold has been held out once. "
            "Average the k held-out errors. "
            "Every point is used for scoring exactly once, and for fitting k minus 1 times."
        ) as t:
            t.wait_until("k-fold cross-validation")
            self.play(FadeIn(heads), run_time=0.6)
            t.wait_until("Fit the model")
            self.play(FadeIn(grid[0]), FadeIn(key), run_time=0.8)
            t.wait_until("Then hold out")
            self.play(LaggedStart(*[FadeIn(g, shift=DOWN * 0.1) for g in grid[1:]], lag_ratio=0.3), run_time=2.0)
            t.wait_until("Average the k")
            self.play(Write(f), FadeIn(fn), run_time=1.2)
            t.wait_until("Every point")
            self.play(FadeIn(why), run_time=0.7)

    def leave_one_out(self):
        self.slide("leave-one-out", "Leave-one-out from a single fit",
                   book_section="s-estimating-test-error-without-a-separate-population")
        X, y = tier_data()
        short, brute, train, h = loocv(X, y)
        f = kit.formula(r"\text{CV}_{(n)} = \frac{1}{n}\sum_{i=1}^{n}\left(\frac{y_i - \hat y_i}{1 - h_{ii}}\right)^2",
                        size=th.SIZE_MATH_SMALL)
        hn = kit.prose(r"$h_{ii}$: the $i$-th diagonal entry of $H = X(X^\top X)^{-1}X^\top$, the leverage of point "
                       r"$i$.", size=th.SIZE_SMALL, color=th.INK_3, width=5.4)
        ax = kit.axes([0, 31, 5], [0, 0.5, 0.1], width=6.0, height=2.6, y_numbers=[0, 0.25, 0.5], decimals=2,
                      x_numbers=[1, 10, 20, 30])
        bars = VGroup()
        for i, hv in enumerate(h):
            rect = Rectangle(width=ax.x_axis.get_unit_size() * 0.7, height=hv * ax.y_axis.get_unit_size(),
                             fill_color=self.color, fill_opacity=0.4, stroke_color=self.color, stroke_width=1.2)
            rect.move_to(ax.c2p(i + 1, 0), aligned_edge=DOWN)
            bars.add(rect)
        ylab = kit.math_label(r"h_{ii}", size=th.SIZE_LABEL).next_to(ax, UP, buff=0.1).align_to(ax, LEFT)
        xlab = kit.label("observation", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, DOWN, buff=0.1)
        xlab.align_to(ax, RIGHT)
        plot = VGroup(ax, bars, ylab, xlab)
        rows = [["Training error", f"${train:.3f}$"], ["Leave-one-out, 30 refits", f"${brute:.4f}$"],
                ["Leave-one-out, one fit", f"${short:.4f}$"]]
        tab = kit.table(rows, header=["The tier's data, $n = 30$, OLS", "MSE"], align=["l", "r"])
        left = VGroup(f, hn, tab).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Leave-one-out cross-validation is the case k equals n. "
            "Refitting n times looks expensive, but for a linear model it is not. "
            "One fit on the full data gives every leave-one-out residual, through the hat matrix. "
            "The leverage h i i measures how strongly point i pulls the fit towards itself. "
            "Dividing its residual by one minus h i i undoes that pull. "
            "On the tier's data, 30 refits and the single-fit formula agree to every digit shown, and both sit "
            "well above the training error."
        ) as t:
            t.wait_until("One fit on")
            self.play(Write(f), run_time=1.4)
            t.wait_until("The leverage")
            self.play(FadeIn(hn), Create(ax), FadeIn(ylab), FadeIn(xlab),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.03), run_time=1.6)
            t.wait_until("On the tier's data")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)

    def penalties(self):
        self.slide("penalties", "AIC and BIC: penalties from one fit", book_section="s-penalising-complexity-directly")
        f = kit.formula(r"\text{AIC} = -2\hat\ell + 2k", r"\qquad", r"\text{BIC} = -2\hat\ell + k\ln n",
                        size=th.SIZE_MATH_SMALL)
        f[0].set_color(self.colors[1])
        f[2].set_color(self.color)
        normal = kit.prose(r"Normal errors, linear model: $-2\hat\ell = n\ln(\text{RSS}/n) + \text{constant}$, so "
                           r"compare $n\ln(\text{RSS}/n) + \text{penalty}$.", size=th.SIZE_SMALL, color=th.INK_3,
                           width=12.0)
        ax = kit.axes([0, 30, 5], [0, 4, 1], width=7.0, height=2.8, x_numbers=[0, 5, 10, 15, 20, 25, 30],
                      y_numbers=[0, 1, 2, 3, 4], x_label="n", y_label=r"\text{penalty per parameter}")
        aic = Line(ax.c2p(0, 2), ax.c2p(30, 2), color=self.colors[1], stroke_width=th.STROKE_CURVE)
        bic = ax.plot(np.log, x_range=[1, 30, 0.05], color=self.color, stroke_width=th.STROKE_CURVE)
        cross = Dot(ax.c2p(np.e ** 2, 2), radius=0.08, color=th.INK)
        c_tag = kit.math_label(r"n = e^2 \approx 7.39", size=th.SIZE_LABEL, color=th.INK).next_to(cross, DR,
                                                                                                buff=0.1)
        l_aic = kit.math_label(r"2", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax.c2p(30, 2), RIGHT, buff=0.1)
        l_bic = kit.math_label(r"\ln n", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(30, np.log(30)), RIGHT,
                                                                                       buff=0.1)
        plot = VGroup(ax, aic, bic, cross, c_tag, l_aic, l_bic)
        side = kit.prose(r"Once $n > 7$, BIC charges more per parameter, so it prefers smaller models than AIC as the "
                         r"sample grows. The two estimate different things.", size=th.SIZE_SMALL, color=th.INK_2,
                         width=4.4)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        col = VGroup(f, normal, row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Cross-validation estimates test error by simulation. "
            "AIC and BIC instead use a single fit, and penalise the number of parameters k. "
            "AIC adds 2 k to minus twice the maximised log-likelihood. "
            "BIC adds k times the log of n. "
            "With normal errors in a linear model, minus twice the log-likelihood is n log of RSS over n plus a "
            "constant, so you compare that plus the penalty. "
            "Per parameter, AIC charges 2 and BIC charges log n. "
            "They cross at e squared, about 7.4, so once n exceeds 7, BIC charges more and prefers smaller models. "
            "The choice between them is a choice about what each is trying to estimate."
        ) as t:
            t.wait_until("AIC adds")
            self.play(Write(f[0]), run_time=1.0)
            t.wait_until("BIC adds")
            self.play(Write(f[2]), run_time=1.0)
            t.wait_until("With normal errors")
            self.play(FadeIn(normal), run_time=0.8)
            t.wait_until("Per parameter")
            self.play(Create(ax), Create(aic), FadeIn(l_aic), Create(bic), FadeIn(l_bic), run_time=1.4)
            t.wait_until("They cross")
            self.play(FadeIn(cross, scale=0.5), FadeIn(c_tag), FadeIn(side), run_time=0.9)

    def aic_example(self):
        self.slide("aic-example", "AIC and BIC disagree by one degree", book_section="s-penalising-complexity-directly")
        rows = aic_bic()
        ax = kit.axes([0.5, 6.5, 1], [135, 185, 10], width=6.6, height=3.8, x_numbers=[1, 2, 3, 4, 5, 6],
                      y_numbers=[140, 160, 180], x_label=r"\text{degree}")
        a_pts = [ax.c2p(d, a) for d, a, _ in rows]
        b_pts = [ax.c2p(d, b) for d, _, b in rows]
        la = VGroup(VMobject(color=self.colors[1], stroke_width=th.STROKE_CURVE).set_points_as_corners(a_pts),
                    VGroup(*[Dot(p, radius=0.06, color=self.colors[1]) for p in a_pts]))
        lb = VGroup(VMobject(color=self.color, stroke_width=th.STROKE_CURVE).set_points_as_corners(b_pts),
                    VGroup(*[Dot(p, radius=0.06, color=self.color) for p in b_pts]))
        ia = int(np.argmin([a for _, a, _ in rows]))
        ib = int(np.argmin([b for _, _, b in rows]))
        ring_a = Circle(radius=0.16, color=self.colors[1], stroke_width=3).move_to(a_pts[ia])
        ring_b = Circle(radius=0.16, color=self.color, stroke_width=3).move_to(b_pts[ib])
        key = kit.legend([(r"n\ln(\text{RSS}/n) + 2k", self.colors[1]), (r"n\ln(\text{RSS}/n) + k\ln n", self.color)])
        key.next_to(ax.c2p(6.5, 185), DL, buff=0.1)
        plot = VGroup(ax, la, lb, ring_a, ring_b, key)
        side = VGroup(
            kit.prose(r"40 points from the earlier saturating curve, not a polynomial; degree 1 to 6, $k$ = degree $+ 1$.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=4.6),
            kit.prose(rf"AIC is smallest at degree {rows[ia][0]}.", size=th.SIZE_SMALL, color=self.colors[1],
                      width=4.6),
            kit.prose(rf"BIC, with $\ln 40 \approx 3.7$ per parameter, is smallest at degree {rows[ib][0]}.",
                      size=th.SIZE_SMALL, color=self.color, width=4.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Here the two criteria are applied to the same data. "
            "Forty noisy points from the same saturating curve as before, which no polynomial matches exactly, and fits of degree 1 to 6. "
            "Both curves drop sharply after degree 1, as the residual sum of squares falls. "
            "AIC keeps falling a little longer, and is smallest at degree 4. "
            "BIC charges about 3.7 per parameter at this sample size, and stops at degree 3. "
            "Neither is wrong: they answer different questions, which the postgraduate tier makes precise."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.9)
            t.wait_until("Both curves")
            self.play(Create(la[0]), FadeIn(la[1]), Create(lb[0]), FadeIn(lb[1]), FadeIn(key), run_time=1.6)
            t.wait_until("AIC keeps")
            self.play(Create(ring_a), FadeIn(side[1]), run_time=0.8)
            t.wait_until("BIC charges")
            self.play(Create(ring_b), FadeIn(side[2]), run_time=0.8)

    def ridge_slide(self):
        self.slide("ridge", "Ridge regression shrinks every coefficient", book_section="s-ridge-regression")
        X, y = tier_data()
        f1 = kit.formula(r"\hat\beta_{\text{ridge}} = \operatorname*{arg\,min}_\beta \sum_{i=1}^n (y_i - "
                         r"x_i^\top\beta)^2 + \lambda\sum_{j=1}^p \beta_j^2", size=th.SIZE_MATH_SMALL - 2)
        f2 = kit.formula(r"= (X^\top X + \lambda I)^{-1}X^\top y", size=th.SIZE_MATH_SMALL - 2, color=self.color)
        lg = np.linspace(-1, 3, 120)
        path = np.array([ridge(X, y, 10 ** v) for v in lg])
        ax = kit.axes([-1, 3, 1], [-1, 2.2, 0.5], width=7.0, height=3.4, x_numbers=[-1, 0, 1, 2, 3],
                      x_label=r"\log_{10}\lambda")
        left_axis(ax, [-1, 0, 1, 2])
        cols = [self.color, self.colors[1], self.colors[2], self.colors[3], th.INK_3]
        curves = VGroup(*[VMobject(color=cols[j], stroke_width=3.5).set_points_smoothly(
            [ax.c2p(v, b) for v, b in zip(lg, path[:, j])]) for j in range(5)])
        key = kit.legend([(rf"\beta_{j + 1}", cols[j]) for j in range(5)], size=th.SIZE_LABEL - 4)
        zero = DashedLine(ax.c2p(-1, 0), ax.c2p(3, 0), color=th.INK_4, stroke_width=1.5)
        plot = VGroup(ax, zero, curves)
        side = VGroup(
            key,
            kit.prose(r"$\lambda \to 0$: ordinary least squares. $\lambda \to \infty$: every coefficient towards "
                      r"zero, never exactly.", size=th.SIZE_SMALL, color=th.INK_2, width=4.6),
            kit.prose(r"Adding $\lambda I$ conditions $X^\top X$: a little bias buys less variance, most of all "
                      r"when predictors are correlated.", size=th.SIZE_SMALL, color=th.INK_3, width=4.6),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        col = VGroup(VGroup(f1, f2).arrange(RIGHT, buff=0.25), row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Ridge regression adds a penalty on the size of the coefficients to the residual sum of squares. "
            "Unlike most penalised problems, it has a closed form for every λ. "
            "Here are the five coefficients from the tier's data as λ grows. "
            "Near zero they match least squares. "
            "As λ grows they all shrink towards zero, but none of them reaches it. "
            "The penalty introduces bias, but adding λ times the identity before inverting makes the problem "
            "better conditioned, so the estimate moves less from sample to sample."
        ) as t:
            self.play(Write(f1), run_time=1.4)
            t.wait_until("Unlike most")
            self.play(FadeIn(f2, shift=LEFT * 0.1), run_time=0.8)
            t.wait_until("Here are the five")
            self.play(Create(ax), Create(zero), FadeIn(key), run_time=0.9)
            t.wait_until("As λ grows")
            self.play(LaggedStart(*[Create(c) for c in curves], lag_ratio=0.15), FadeIn(side[1]), run_time=2.0)
            t.wait_until("The penalty introduces")
            self.play(FadeIn(side[2]), run_time=0.8)

    def geometry(self):
        self.slide("geometry", "Why the lasso hits zero", book_section="s-the-lasso")
        panels = VGroup()
        sol = {"lasso": np.array([1.0, 0.0]), "ridge": np.array([0.8201, 0.5722])}
        level = {"lasso": 2.43, "ridge": 1.628}
        for name in ("ridge", "lasso"):
            ax = kit.axes([-1.5, 3.7, 1], [-1.5, 2.6, 1], width=5.2 * 0.8, height=4.1 * 0.8, x_numbers=[-1, 0, 1, 2, 3],
                          y_numbers=[-1, 0, 1, 2], x_label=r"\beta_1", y_label=r"\beta_2")
            if name == "ridge":
                shape = Circle(radius=ax.x_axis.get_unit_size(), color=self.color, fill_color=self.color,
                               fill_opacity=0.18, stroke_width=3).move_to(ax.c2p(0, 0))
            else:
                shape = Polygon(ax.c2p(1, 0), ax.c2p(0, 1), ax.c2p(-1, 0), ax.c2p(0, -1), color=self.color,
                                fill_color=self.color, fill_opacity=0.18, stroke_width=3)
            contours = VGroup()
            for lv, op in ((level[name], 1.0), (level[name] * 0.45, 0.6), (level[name] * 0.12, 0.4)):
                contours.add(VMobject(color=self.colors[1], stroke_width=2.5, stroke_opacity=op)
                             .set_points_smoothly([ax.c2p(*p) for p in ellipse(lv)]))
            centre = Dot(ax.c2p(*B_HAT), radius=0.06, color=self.colors[1])
            c_tag = kit.math_label(r"\hat\beta_{\text{OLS}}", size=th.SIZE_LABEL, color=self.colors[1])
            c_tag.next_to(centre, UR, buff=0.05)
            touch = Dot(ax.c2p(*sol[name]), radius=0.1, color=th.BAD)
            t_tag = kit.math_label(rf"({sol[name][0]:.2f},\ {sol[name][1]:.2f})", size=th.SIZE_LABEL, color=th.BAD)
            t_tag.next_to(touch, DL if name == "ridge" else DOWN, buff=0.12)
            head = kit.prose(r"Ridge: $\beta_1^2 + \beta_2^2 \le t$" if name == "ridge"
                             else r"Lasso: $|\beta_1| + |\beta_2| \le t$", size=th.SIZE_SMALL, color=th.INK_2,
                             width=None)
            panels.add(VGroup(head, VGroup(ax, shape, contours, centre, c_tag, touch, t_tag)).arrange(
                DOWN, buff=0.2))
        panels.arrange(RIGHT, buff=0.9)
        cap = kit.prose(r"The fit sits where the smallest RSS ellipse first touches the budget. A diamond is touched at "
                        r"a corner, where a coordinate is exactly zero; a disc almost never is.", size=th.SIZE_SMALL,
                        color=th.INK_2, width=12.0)
        col = VGroup(panels, cap).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "The lasso replaces the squared penalty with absolute values, and that changes everything. "
            "Write each penalised problem as least squares under a budget. "
            "For ridge, the budget is a disc. For the lasso, it is a diamond with its corners on the axes. "
            "The residual sum of squares has elliptical contours around the least-squares estimate. "
            "The fitted coefficients sit where the smallest ellipse first touches the budget. "
            "On the disc, that point has both coordinates nonzero. "
            "On the diamond, the ellipse first touches a corner, where β 2 is exactly zero."
        ) as t:
            for p in panels:
                self.play(FadeIn(p[0]), Create(p[1][0]), run_time=0.6)
            t.wait_until("For ridge, the budget")
            self.play(FadeIn(panels[0][1][1]), run_time=0.6)
            self.play(FadeIn(panels[1][1][1]), run_time=0.6)
            t.wait_until("The residual sum")
            self.play(*[FadeIn(p[1][3]) for p in panels], *[FadeIn(p[1][4]) for p in panels],
                      *[Create(p[1][2][2]) for p in panels], *[Create(p[1][2][1]) for p in panels], run_time=1.2)
            t.wait_until("The fitted coefficients")
            self.play(*[Create(p[1][2][0]) for p in panels], run_time=1.2)
            t.wait_until("On the disc")
            self.play(FadeIn(panels[0][1][5], scale=0.5), FadeIn(panels[0][1][6]), run_time=0.7)
            t.wait_until("On the diamond")
            self.play(FadeIn(panels[1][1][5], scale=0.5), FadeIn(panels[1][1][6]), FadeIn(cap), run_time=0.8)

    def lasso_slide(self):
        self.slide("lasso-path", "The lasso selects as it fits", book_section="s-the-lasso")
        X, y = tier_data()
        lams = np.linspace(0, 130, 66)
        path = lasso_path(X, y, lams)
        f = kit.formula(r"\hat\beta_{\text{lasso}} = \operatorname*{arg\,min}_\beta \sum_{i=1}^n (y_i - "
                        r"x_i^\top\beta)^2 + \lambda\sum_{j=1}^p |\beta_j|", size=th.SIZE_MATH_SMALL - 2)
        ax = kit.axes([0, 130, 10], [-1, 2.2, 0.5], width=7.6, height=3.4, x_numbers=[0, 20, 40, 60, 80, 100, 120],
                      y_numbers=[-1, 0, 1, 2], x_label=r"\lambda")
        cols = [self.color, self.colors[1], self.colors[2], self.colors[3], th.INK_3]
        curves = VGroup(*[VMobject(color=cols[j], stroke_width=3.5).set_points_as_corners(
            [ax.c2p(v, b) for v, b in zip(lams, path[:, j])]) for j in range(5)])
        key = kit.legend([(rf"\beta_{j + 1}", cols[j]) for j in range(5)], size=th.SIZE_LABEL - 4)
        zero = DashedLine(ax.c2p(0, 0), ax.c2p(130, 0), color=th.INK_4, stroke_width=1.5)
        plot = VGroup(ax, zero, curves)
        side = VGroup(
            key,
            kit.prose(r"No general closed form; computed here by coordinate descent.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=4.2),
            kit.prose(r"Coefficients reach exactly zero one at a time: variable selection as a side effect of "
                      r"fitting.", size=th.SIZE_SMALL, color=th.INK_2, width=4.2),
            kit.prose(r"$\beta_4$ is truly zero but its estimate is large in this sample, so it survives long.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=4.2),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        col = VGroup(f, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Here is the lasso on the same data. "
            "There is no general closed form, so the path is computed numerically. "
            "As λ grows, the coefficients do not merely shrink: they hit zero exactly, one at a time, and stay "
            "there. "
            "The lasso performs variable selection as a side effect of fitting. "
            "It can only see the data, though. "
            "β 4 is truly zero, but this sample gives it a large estimate, so it survives longer than β 2."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("There is no general")
            self.play(Create(ax), Create(zero), FadeIn(key), FadeIn(side[1]), run_time=0.9)
            t.wait_until("As λ grows")
            self.play(LaggedStart(*[Create(c) for c in curves], lag_ratio=0.15), run_time=2.4)
            t.wait_until("The lasso performs")
            self.play(FadeIn(side[2]), run_time=0.7)
            t.wait_until("β 4 is truly")
            self.play(FadeIn(side[3]), Indicate(key[3], color=self.colors[3]), run_time=0.9)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Exchangeable folds.} Time-ordered data needs a forward-chaining split, or the model sees "
                r"the future.",
                r"\textbf{The future resembles the past.} Under distribution shift, every test-error estimate "
                r"targets the wrong quantity.",
                r"\textbf{Regularity, for AIC and BIC.} Under misspecification they still compare, but stop "
                r"estimating what their names promise.",
                r"\textbf{A common scale, for ridge and the lasso.} Standardise every predictor first.",
                r"\textbf{Separate data for choosing $\lambda$ and reporting error.} Otherwise the reported error "
                r"is optimistic again.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five assumptions sit under these tools. "
            "Cross-validation assumes exchangeable data points, so time-ordered data needs a forward-chaining "
            "split instead. "
            "Every test-error estimate assumes the future resembles the past. "
            "AIC and BIC rely on standard regularity conditions, and under misspecification they stop estimating "
            "what their names promise. "
            "Ridge and the lasso penalise coefficients in whatever units the predictors arrived in, so standardise "
            "first. "
            "And choosing λ by cross-validation, then reporting that same minimised error, repeats the "
            "training-error mistake one level up."
        ) as t:
            for i, cue in enumerate(["Cross-validation assumes", "Every test-error", "AIC and BIC rely",
                                     "Ridge and the lasso penalise", "And choosing λ"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "A worked example: ridge at three strengths", book_section="s-a-worked-example")
        X, y = tier_data()
        lams = [0.0, 1.0, 10.0]
        coefs = [ridge(X, y, lam) for lam in lams]
        truth_b = [2.0, -1.0, 0.0, 0.0, 0.5]
        header = ["", r"$\beta_1$", r"$\beta_2$", r"$\beta_3$", r"$\beta_4$", r"$\beta_5$"]
        rows = [["truth"] + [f"${v:g}$" for v in truth_b]]
        for lam, c in zip(lams, coefs):
            rows.append([rf"$\lambda = {lam:g}$"] + [f"${v:.2f}$" for v in c])
        tab = kit.table(rows, header=header, align=["l", "r", "r", "r", "r", "r"], size=th.SIZE_SMALL, col_gap=0.8,
                        row_gap=0.32)
        setup = kit.prose(r"$n = 30$, $p = 5$, standardised predictors, $\beta = (2, -1, 0, 0, 0.5)$, noise "
                          r"s.d.\ $1.5$. $\lambda = 0$ is ordinary least squares.", size=th.SIZE_SMALL, width=12.4)
        notes = kit.bullets(
            [
                r"The large coefficients lose most: $\beta_1$ falls from $1.97$ to $1.42$.",
                r"The truly zero $\beta_3$ and $\beta_4$ barely move; $\beta_4$ even grows slightly, because ridge "
                r"shrinks along the design's principal directions, not coordinate by coordinate.",
                r"Ridge cannot tell a zero coefficient from a small one, so it never sets one to zero.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.25,
        )
        col = VGroup(setup, tab, notes).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        b1 = VGroup(tab.cells[2][1], tab.cells[4][1])
        b4 = VGroup(tab.cells[2][4], tab.cells[4][4])
        with self.narrate(
            "Here is the tier's worked example. "
            "Thirty observations, five standardised predictors, and two coefficients that are truly zero. "
            "At λ equal to zero, ridge matches least squares exactly. "
            "As λ rises to 1 and then 10, the large coefficients lose the most in absolute terms: the first "
            "falls from about 1.97 to 1.42. "
            "The two truly zero coefficients barely move, and the fourth ends slightly larger in magnitude, "
            "because ridge shrinks along the principal directions of the design. "
            "Ridge cannot tell a truly zero coefficient from a small one, which is why it never sets any "
            "coefficient to zero."
        ) as t:
            self.play(FadeIn(setup), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      run_time=1.0)
            t.wait_until("At λ equal")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("As λ rises")
            self.play(FadeIn(VGroup(*tab.cells[3])), FadeIn(VGroup(*tab.cells[4])), run_time=0.9)
            self.play(Circumscribe(b1, color=self.color, buff=0.08), FadeIn(notes[0]), run_time=1.0)
            t.wait_until("The two truly zero")
            self.play(Circumscribe(b4, color=self.colors[1], buff=0.08), FadeIn(notes[1]), run_time=1.0)
            t.wait_until("Ridge cannot tell")
            self.play(FadeIn(notes[2]), run_time=0.7)
