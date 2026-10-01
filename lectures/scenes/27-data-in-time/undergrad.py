"""Chapter 27, undergraduate tier: dependence, stationarity, and AR models.

Teaches from content/chapters/27-data-in-time/undergrad.md. Numbers (checked
with numpy and scipy):

- Worked example (the tier's): AR(1) with phi = 0.6, sigma_eps^2 = 4.
  Var(X_t) = 4 / 0.64 = 6.25; rho_1 = 0.6, rho_2 = 0.36; inflation factor
  1 + 2(0.6 / 0.4) = 4; n_eff = 100 / 4 = 25; naive SE sqrt(6.25 / 100) =
  0.25. The exact finite-n factor is 3.925, giving sd(Xbar) = 0.495.
- Simulation check (seed 2711): 4000 series of n = 100 give sd(Xbar) =
  0.50, twice the naive 0.25 (the scene prints the simulated value).
- MA(1) with theta = 0.6: rho_1 = 0.6 / 1.36 = 0.441, rho_k = 0 for k >= 2.
- Forecast error variance for the worked AR(1): 4 at h = 1, rising towards
  6.25 (5.44 at h = 2, 5.96 at h = 3).
- Spurious regression (seed 2712): 1000 pairs of independent Gaussian random
  walks of length 100; the t-test of zero slope rejects at the 5% level in
  79% of pairs (the scene prints the simulated rate).
- Exponential smoothing weights alpha (1 - alpha)^j with alpha = 0.3:
  0.30, 0.21, 0.147, 0.103, ...
- Series on the stationarity, correlogram, AR(1), and differencing slides
  are seeded illustrations; the correlogram prints nothing numeric.
"""

from manim import *
from scipy import signal, stats

import kit
from kit import theme as th

# Spoken forms for this scene's acronyms. The kit's `say=` bypasses its own
# pronunciation rules, so apply them here first and then the kit's.
SAY = [("AR(1)", "A R one"), ("MA(1)", "M A one"), ("ARMA", "arma"), ("ACF", "A C F")]


def spoken_form(text):
    from kit.narration import spoken, split_sentences

    out = []
    for sentence in split_sentences(text):
        for a, b in SAY:
            sentence = sentence.replace(a, b)
        voiced = spoken(sentence)
        out.append(voiced[:1].upper() + voiced[1:])
    return " ".join(out)


def ar1(r, n, phi, sd=2.0, burn=200):
    e = r.normal(0, sd, n + burn)
    return signal.lfilter([1.0], [1.0, -phi], e)[burn:]


def polyline(ax, xs, ys, col, width=2.5):
    pts = [ax.c2p(x, y) for x, y in zip(xs, ys)]
    return VMobject(color=col, stroke_width=width).set_points_as_corners(pts)


def acf(x, kmax):
    x = np.asarray(x) - np.mean(x)
    d = np.sum(x * x)
    return np.array([np.sum(x[: len(x) - k] * x[k:]) / d for k in range(kmax + 1)])


def stems(ax, values, col, width=0.32, start=0):
    group = VGroup()
    for k, v in enumerate(values, start=start):
        p0, p1 = ax.c2p(k - width / 2, 0), ax.c2p(k + width / 2, v)
        rect = Rectangle(width=abs(p1[0] - p0[0]), height=max(abs(p1[1] - p0[1]), 1e-3), fill_color=col,
                         fill_opacity=0.6, stroke_width=0)
        rect.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
        group.add(rect)
    return group


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in SAY):
            say = spoken_form(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Data in time, with dependence. What changes when the observations arrive in order?"
            )
        )
        self.covariance_grid()
        self.variance_of_mean()
        self.stationarity()
        self.correlogram()
        self.ar_one()
        self.ar_vs_ma()
        self.differencing()
        self.spurious()
        self.smoothing()
        self.widening()
        self.assumptions()
        self.worked_example()
        self.worked_check()
        self.closing_slide(
            [
                r"Positive autocorrelation inflates $\operatorname{Var}(\bar X)$ above $\sigma^2/n$.",
                r"Weak stationarity: constant mean, variance, and lag-only covariance.",
                r"AR(1) is stationary for $|\phi| < 1$, with $\rho_k = \phi^k$.",
                r"Regressing one random walk on another is spurious.",
            ],
            narration=(
                "Here is what to keep. Positive autocorrelation makes the variance of a mean larger than σ² over "
                "n, so the independent formula overstates what you know. "
                "Weak stationarity asks for a constant mean, a constant variance, and covariances that depend "
                "only on the lag. "
                "The AR(1) model is stationary exactly when the absolute value of φ is below 1, and its "
                "autocorrelations decay as φ to the k. "
                "And a strong regression between two wandering series is no evidence until the residuals are "
                "stationary. "
                "The next chapter asks where all of these ideas went once machines took over the estimating."
            ),
            stepping_up=(
                "The postgraduate lecture works in L2: spectral and Wold representations, ergodic theorems, unit "
                "roots, and sequential tests."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def covariance_grid(self):
        self.slide("covariance-grid", "Independence was hiding the covariances",
                   book_section="s-why-independence-fails-and-what-it-costs")
        n = 10
        size = 0.38
        cells = VGroup()
        for i in range(n):
            for j in range(n):
                sq = Square(side_length=size, stroke_color=th.RULE_STRONG, stroke_width=1,
                            fill_color=self.color, fill_opacity=0.85 if i == j else 0.0)
                sq.move_to([(j - (n - 1) / 2) * size, ((n - 1) / 2 - i) * size, 0])
                sq.lag = abs(i - j)
                cells.add(sq)
        cap = kit.math_label(r"\operatorname{Cov}(X_i, X_j)", size=th.SIZE_LABEL, color=th.INK_3)
        cap.next_to(cells, UP, buff=0.2)
        grid = VGroup(cells, cap)
        f = kit.formula(r"\operatorname{Var}\Big(\sum_i X_i\Big) = \sum_i \operatorname{Var}(X_i) + "
                        r"2\sum_{i<j}\operatorname{Cov}(X_i, X_j)", size=th.SIZE_MATH_SMALL)
        n1 = kit.prose(r"Independent: only the diagonal survives, and $\operatorname{Var}(\bar X) = \sigma^2/n$.",
                       size=th.SIZE_SMALL, width=6.0)
        n2 = kit.prose(r"In time, neighbours are correlated. Every off-diagonal cell adds to the variance.",
                       size=th.SIZE_SMALL, color=self.color, width=6.0)
        right = VGroup(f, n1, n2).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(grid, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        phi = 0.6
        with self.narrate(
            "Every earlier chapter's standard error rested on one identity. "
            "The variance of a sum is the sum of the variances, plus twice the sum of every covariance. "
            "Draw those covariances as a grid, one cell for each pair of observations. "
            "When the observations are independent, only the diagonal survives, and the variance of the mean "
            "is σ² over n. "
            "In a time series, neighbours resemble each other. "
            "The cells next to the diagonal light up, and every one of them adds to the variance of the mean."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("Draw those")
            self.play(FadeIn(cells), FadeIn(cap), run_time=1.0)
            t.wait_until("When the observations")
            self.play(FadeIn(n1), run_time=0.8)
            t.wait_until("The cells next")
            self.play(*[c.animate.set_fill(opacity=0.85 * phi ** c.lag) for c in cells if c.lag > 0], FadeIn(n2),
                      run_time=2.0)

    def variance_of_mean(self):
        self.slide("variance-of-mean", "The variance of a mean under dependence",
                   book_section="s-why-independence-fails-and-what-it-costs")
        defs = kit.prose(r"Same mean $\mu$, same variance $\sigma^2 = \gamma_0$, and "
                         r"$\operatorname{Cov}(X_t, X_{t+k}) = \gamma_k$, so $\rho_k = \gamma_k/\gamma_0$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        f = kit.formula(r"\operatorname{Var}(\bar X) = \frac{\sigma^2}{n}", r"\left[1 + 2\sum_{k=1}^{n-1}"
                        r"\left(1 - \frac{k}{n}\right)\rho_k\right]")
        f[1].set_color(self.color)
        brace = Brace(f[1], DOWN, color=th.INK_4)
        bnote = kit.prose(r"$n - k$ pairs sit $k$ apart; greater than 1 when every $\rho_k > 0$", size=th.SIZE_LABEL,
                          color=th.INK_3, width=None).next_to(brace, DOWN, buff=0.12)
        neff = kit.formula(r"n_{\text{eff}} \approx \frac{n}{1 + 2\sum_{k=1}^{\infty}\rho_k}",
                           size=th.SIZE_MATH_SMALL, color=self.colors[1])
        nnote = kit.prose(r"The number of independent observations carrying the same information.",
                          size=th.SIZE_SMALL, width=5.0)
        low = VGroup(neff, nnote).arrange(RIGHT, buff=0.6)
        col = VGroup(defs, VGroup(f, brace, bnote), low).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Suppose only that every observation has the same mean and variance, and that the covariance "
            "between two observations depends only on how far apart they are, the lag k. "
            "Collect the pairs that are k apart: there are n minus k of them. "
            "That gives the variance of the mean as σ² over n, times a bracket. "
            "With every autocorrelation zero, the bracket is 1. "
            "With positive autocorrelation it exceeds 1, and the independent formula understates the variance. "
            "A useful summary is the effective sample size: the number of independent observations that would "
            "carry the same information as your n dependent ones."
        ) as t:
            self.play(FadeIn(defs), run_time=0.8)
            t.wait_until("Collect the pairs")
            self.play(Write(f[0]), run_time=0.8)
            t.wait_until("That gives")
            self.play(Write(f[1]), run_time=1.2)
            t.wait_until("With positive")
            self.play(GrowFromCenter(brace), FadeIn(bnote), run_time=0.8)
            t.wait_until("A useful summary")
            self.play(Write(neff), FadeIn(nnote), run_time=1.0)

    def stationarity(self):
        self.slide("stationarity", "Weak and strict stationarity", book_section="s-stationarity-weak-and-strict")
        r = kit.rng(2713)
        n = 120
        t_ = np.arange(n)
        series = [
            ("weakly stationary", ar1(r, n, 0.5, sd=1.0), self.color, True),
            ("mean changes: a trend", 0.05 * t_ + ar1(r, n, 0.5, sd=1.0), self.colors[1], False),
            ("variance changes", (0.3 + 0.025 * t_) * r.normal(0, 1, n), self.colors[2], False),
        ]
        panels = VGroup()
        for name, ys, col, ok in series:
            ax = kit.axes([0, n, 20], [-7, 9, 2], width=3.7, height=2.0, show_y_axis=False)
            ax.x_axis.set_stroke(opacity=0.5)
            line = polyline(ax, t_, ys, col, width=2.0)
            mark_ = kit.label("✓" if ok else "✗", size=th.SIZE_BODY, color=th.GOOD if ok else th.BAD)
            title = VGroup(mark_, kit.label(name, size=th.SIZE_LABEL, color=th.INK_2)).arrange(RIGHT, buff=0.15)
            panels.add(VGroup(title, VGroup(ax, line)).arrange(DOWN, buff=0.2))
        panels.arrange(RIGHT, buff=0.5)
        conds = kit.bullets(
            [r"$\mathbb{E}[X_t] = \mu$ for every $t$",
             r"$\operatorname{Var}(X_t) = \gamma_0$, finite and constant",
             r"$\operatorname{Cov}(X_t, X_{t+k}) = \gamma_k$ depends on $k$ only"],
            size=th.SIZE_SMALL, width=6.6, buff=0.22,
        )
        strict = kit.prose(r"\textbf{Strict}: every joint distribution is unchanged by a time shift. "
                           r"\textbf{Weak}: only these three.", size=th.SIZE_SMALL, color=th.INK_3, width=5.4)
        lower = VGroup(conds, strict).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        col = VGroup(panels, lower).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The variance formula needed a series whose behaviour does not drift with time. "
            "A series is strictly stationary when the joint distribution of any set of observations is "
            "unchanged by shifting every time index by the same amount. "
            "Most analysis works with something weaker. "
            "Weak stationarity asks for three things: a constant mean, a finite constant variance, and a "
            "covariance that depends only on the lag. "
            "A series with a trend breaks the first. "
            "A series whose spread grows breaks the second."
        ) as t:
            t.wait_until("A series is strictly")
            self.play(FadeIn(strict), run_time=0.8)
            t.wait_until("Weak stationarity asks")
            self.play(LaggedStart(*[FadeIn(c_) for c_ in conds], lag_ratio=0.4), FadeIn(panels[0][0]),
                      Create(panels[0][1]), run_time=1.6)
            t.wait_until("A series with a trend")
            self.play(FadeIn(panels[1][0]), Create(panels[1][1]), run_time=1.2)
            t.wait_until("A series whose spread")
            self.play(FadeIn(panels[2][0]), Create(panels[2][1]), run_time=1.2)

    def correlogram(self):
        self.slide("correlogram", "The correlogram", book_section="s-the-autocorrelation-function-and-the-correlogram")
        r = kit.rng(2714)
        x = ar1(r, 300, 0.6, sd=2.0)
        kmax = 12
        rho = acf(x, kmax)
        ax_s = kit.axes([0, 300, 50], [-9, 9, 3], width=11.0, height=1.5, show_y_axis=False)
        ser = polyline(ax_s, np.arange(300), x, self.colors[1], width=1.8)
        ax = kit.axes([-0.6, kmax + 0.6, 1], [-0.2, 1.05, 0.25], width=6.6, height=2.6,
                      x_numbers=[0, 2, 4, 6, 8, 10, 12], y_numbers=[0, 0.5, 1], decimals=1, x_label="k")
        bars_ = stems(ax, rho, self.color)
        theory = VGroup(*[Dot(ax.c2p(k, 0.6 ** k), radius=0.05, color=th.INK) for k in range(kmax + 1)])
        f = kit.formula(r"\hat\rho_k = \frac{\sum_{t=1}^{n-k}(x_t - \bar x)(x_{t+k} - \bar x)}"
                        r"{\sum_{t=1}^{n}(x_t - \bar x)^2}", size=th.SIZE_MATH_SMALL)
        reads = kit.bullets([r"Quick decay: short-range dependence.", r"Slow decay: strong dependence, or a trend "
                             r"left in.", r"Spikes at a fixed lag: a season."], size=th.SIZE_LABEL + 2, width=4.8,
                            buff=0.18)
        key = kit.prose(r"Bars: $\hat\rho_k$ from the series above. Dots: $0.6^k$.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None)
        right = VGroup(f, reads).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        lower = VGroup(VGroup(ax, bars_, theory, key), right).arrange(RIGHT, buff=0.5)
        key.next_to(ax, UP, buff=0.05).align_to(ax, RIGHT)
        col = VGroup(VGroup(ax_s, ser), lower).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The autocorrelation function is the sequence of autocorrelations, rho 0, rho 1, rho 2, and so on, "
            "with rho 0 always 1. "
            "Estimate each one from the sample by this ratio. "
            "Plot the estimates against the lag, and you have the correlogram. "
            "For this simulated series the bars decay quickly, close to the dots of the model behind it. "
            "Its shape is a diagnostic. Quick decay suggests short-range dependence. Slow decay suggests strong "
            "dependence, or a trend that was not removed. And spikes at a fixed lag suggest a seasonal pattern."
        ) as t:
            self.play(Create(ax_s), Create(ser), run_time=1.4)
            t.wait_until("Estimate each one")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Plot the estimates")
            self.play(Create(ax), LaggedStart(*[GrowFromEdge(b_, DOWN) for b_ in bars_], lag_ratio=0.12),
                      run_time=1.6)
            t.wait_until("For this simulated")
            self.play(FadeIn(theory), FadeIn(key), run_time=0.8)
            t.wait_until("Quick decay")
            self.play(FadeIn(reads[0]), run_time=0.5)
            t.wait_until("Slow decay")
            self.play(FadeIn(reads[1]), run_time=0.5)
            t.wait_until("And spikes")
            self.play(FadeIn(reads[2]), run_time=0.5)

    def ar_one(self):
        self.slide("ar-one", "AR(1): each value built from the last",
                   book_section="s-autoregressive-and-moving-average-models")
        r = kit.rng(2715)
        n = 160
        e = r.normal(0, 1, n + 1)
        phi = ValueTracker(0.2)
        ax = kit.axes([0, n, 20], [-8, 8, 2], width=7.6, height=3.4, show_y_axis=False)

        def path():
            p = phi.get_value()
            x = np.zeros(n + 1)
            x[0] = e[0] / np.sqrt(max(1 - p * p, 0.02))
            for i in range(1, n + 1):
                x[i] = p * x[i - 1] + e[i]
            return polyline(ax, np.arange(n + 1), np.clip(x, -7.9, 7.9), self.color, width=2.2)

        live = always_redraw(path)
        tag = always_redraw(lambda: kit.math_label(rf"\phi = {phi.get_value():.2f}", size=th.SIZE_BODY,
                                                   color=self.color).next_to(ax, UP, buff=0.1).align_to(ax, LEFT))
        f = kit.formula(r"X_t = \phi X_{t-1} + \varepsilon_t", size=th.SIZE_MATH_SMALL)
        unroll = kit.formula(r"= \sum_{j=0}^{\infty}\phi^j \varepsilon_{t-j}", size=th.SIZE_MATH_SMALL)
        res = kit.formula(r"\operatorname{Var}(X_t) = \frac{\sigma_\varepsilon^2}{1 - \phi^2}, \qquad \rho_k = \phi^k",
                          size=th.SIZE_MATH_SMALL, color=self.color)
        cond = kit.prose(r"Finite variance only when $|\phi| < 1$. At $\phi = 1$: a random walk, not stationary.",
                         size=th.SIZE_SMALL, width=4.9)
        right = VGroup(f, unroll, res, cond).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(ax, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The simplest model with genuine dependence is the first-order autoregressive process. "
            "Each value is φ times the previous one, plus a fresh independent shock. "
            "Substitute the recursion into itself, and each value is a weighted sum of all past shocks, with "
            "weights φ to the j. "
            "That sum has a finite variance only when the absolute value of φ is below 1. "
            "Then the variance is σ² epsilon over one minus φ², and the autocorrelation at lag k is φ to the k. "
            "Watch the same shocks as φ grows towards 1: the series becomes sluggish, and its swings widen. "
            "At φ equal to 1 the sum no longer converges: the process is a random walk, and it is not stationary."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            self.add(live, tag)
            self.play(FadeIn(live), FadeIn(tag), run_time=0.6)
            t.wait_until("Each value is")
            self.play(Write(f), run_time=1.0)
            t.wait_until("Substitute the")
            self.play(Write(unroll), run_time=1.0)
            t.wait_until("Then the variance")
            self.play(Write(res), run_time=1.2)
            t.wait_until("Watch the same")
            self.play(phi.animate.set_value(0.95), run_time=4.0, rate_func=linear)
            t.wait_until("At φ equal")
            self.play(FadeIn(cond), run_time=0.8)

    def ar_vs_ma(self):
        self.slide("ar-vs-ma", "AR decays; MA cuts off", book_section="s-autoregressive-and-moving-average-models")
        kmax = 8
        ar = [0.6 ** k for k in range(kmax + 1)]
        th_ = 0.6
        ma = [1.0, th_ / (1 + th_ ** 2)] + [0.0] * (kmax - 1)

        def panel(vals, col, title_tex, note_tex):
            ax = kit.axes([-0.6, kmax + 0.6, 1], [0, 1.05, 0.25], width=5.0, height=2.6, x_numbers=[0, 2, 4, 6, 8],
                          y_numbers=[0, 0.5, 1], decimals=1, x_label="k")
            b_ = stems(ax, vals, col)
            title = kit.formula(title_tex, size=th.SIZE_MATH_SMALL, color=col)
            note = kit.prose(note_tex, size=th.SIZE_SMALL, color=th.INK_3, width=5.0)
            return VGroup(title, VGroup(ax, b_), note).arrange(DOWN, buff=0.3), b_

        p1, b1 = panel(ar, self.color, r"X_t = 0.6X_{t-1} + \varepsilon_t", r"$\rho_k = 0.6^k$: geometric decay.")
        p2, b2 = panel(ma, self.colors[1], r"X_t = \varepsilon_t + 0.6\,\varepsilon_{t-1}",
                       r"$\rho_1 = \theta/(1 + \theta^2) = 0.44$, then $\rho_k = 0$ for $k \ge 2$.")
        row = VGroup(p1, p2).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        foot = kit.prose(r"MA(1) is stationary for every $\theta$. Combining the two gives an ARMA model.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(row, foot).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "A moving average process is built the other way: a weighted sum of the current shock and the "
            "previous one. "
            "Its signature is in the correlogram. "
            "The AR(1) autocorrelations decay geometrically, at rate φ. "
            "The MA(1) has one non-zero autocorrelation, θ over one plus θ², which is 0.44 here, and then it cuts "
            "off to zero. "
            "The moving average is stationary for every θ, and combining the two gives an ARMA model."
        ) as t:
            self.play(FadeIn(p1[0]), Create(p1[1][0]), FadeIn(p2[0]), Create(p2[1][0]), run_time=1.2)
            t.wait_until("The AR(1) autocorrelations")
            self.play(LaggedStart(*[GrowFromEdge(b_, DOWN) for b_ in b1], lag_ratio=0.15), FadeIn(p1[2]),
                      run_time=1.4)
            t.wait_until("The MA(1) has")
            self.play(LaggedStart(*[GrowFromEdge(b_, DOWN) for b_ in b2], lag_ratio=0.15), FadeIn(p2[2]),
                      run_time=1.4)
            t.wait_until("The moving average is")
            self.play(FadeIn(foot), run_time=0.7)

    def differencing(self):
        self.slide("differencing", "Differencing removes a trend", book_section="s-differencing-to-remove-a-trend")
        r = kit.rng(2716)
        n = 150
        steps = 0.3 + r.normal(0, 1, n)
        walk = np.cumsum(steps)
        diff = np.diff(np.concatenate([[0], walk]))
        ax1 = kit.axes([0, n, 25], [-10, 60, 10], width=5.4, height=3.0, show_y_axis=False)
        ax2 = kit.axes([0, n, 25], [-4, 4.5, 1], width=5.4, height=3.0, show_y_axis=False)
        ax2.x_axis.move_to(ax2.c2p(n / 2, 0))
        l1 = polyline(ax1, np.arange(n), walk, self.colors[1], width=2.2)
        l2 = polyline(ax2, np.arange(n), diff, self.color, width=1.8)
        t1 = kit.formula(r"X_t = \delta + X_{t-1} + \varepsilon_t", size=th.SIZE_MATH_SMALL, color=self.colors[1])
        t2 = kit.formula(r"\nabla X_t = X_t - X_{t-1} = \delta + \varepsilon_t", size=th.SIZE_MATH_SMALL,
                         color=self.color)
        g1 = VGroup(t1, VGroup(ax1, l1)).arrange(DOWN, buff=0.3)
        g2 = VGroup(t2, VGroup(ax2, l2)).arrange(DOWN, buff=0.3)
        arrow = Arrow(LEFT * 0.5, RIGHT * 0.5, color=th.INK_3, stroke_width=4)
        row = VGroup(g1, arrow, g2).arrange(RIGHT, buff=0.35)
        note = kit.prose(r"A linear trend $\alpha + \beta t + \varepsilon_t$ also differences to stationarity, "
                         r"$\beta + (\varepsilon_t - \varepsilon_{t-1})$, but by subtraction, not by removing a unit "
                         r"root. A random walk's future is not pinned to any fitted line.", size=th.SIZE_SMALL,
                         color=th.INK_2, width=12.2)
        col = VGroup(row, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "A series with a trend is not stationary, because its mean changes with time. "
            "Differencing often repairs it. "
            "Here is a random walk with drift: each value is the last one, plus a constant δ, plus noise. "
            "Subtract each value from the next, and what is left is δ plus noise, which is stationary. "
            "A deterministic linear trend also differences to something stationary, but for a different reason: "
            "the trend is removed by subtraction, not by breaking a unit root. "
            "The distinction matters for forecasting, because a random walk's future is not pinned down by any "
            "fitted line."
        ) as t:
            t.wait_until("Here is a random walk")
            self.play(FadeIn(t1), Create(ax1), Create(l1), run_time=1.6)
            t.wait_until("Subtract each")
            self.play(GrowArrow(arrow), FadeIn(t2), Create(ax2), Create(l2), run_time=1.6)
            t.wait_until("A deterministic")
            self.play(FadeIn(note), run_time=0.8)

    def spurious(self):
        self.slide("spurious", "Two unrelated random walks", book_section="s-spurious-regression-between-two-"
                   "independent-random-walks")
        r = kit.rng(2712)
        rej = 0
        reps = 1000
        first = None
        for i in range(reps):
            x = np.cumsum(r.normal(size=100))
            y = np.cumsum(r.normal(size=100))
            fit = stats.linregress(x, y)
            rej += fit.pvalue < 0.05
            if first is None and fit.pvalue < 0.001:
                first = (x, y, fit)
        rate = rej / reps
        x, y, fit = first
        lo, hi = min(x.min(), y.min()) - 1, max(x.max(), y.max()) + 1
        ax1 = kit.axes([0, 100, 20], [lo, hi, 5], width=5.0, height=3.0, show_y_axis=False)
        lx = polyline(ax1, np.arange(100), x, self.color, width=2.2)
        ly = polyline(ax1, np.arange(100), y, self.colors[1], width=2.2)
        cap1 = kit.label("Two independent walks over time", size=th.SIZE_LABEL, color=th.INK_3)
        ax2 = kit.axes([x.min() - 1, x.max() + 1, 5], [y.min() - 1, y.max() + 1, 5], width=4.0, height=3.0,
                       x_label="x", y_label="y")
        pts = kit.scatter(ax2, x, y, color=th.INK_3, radius=0.04, opacity=0.7)
        line = ax2.plot(lambda v: fit.intercept + fit.slope * v, x_range=[x.min(), x.max()], color=self.color,
                        stroke_width=4)
        stat = kit.prose(rf"$R^2 = {fit.rvalue ** 2:.2f}$, $p < 0.001$", size=th.SIZE_SMALL, color=self.color,
                         width=None)
        cap2 = kit.label("One regressed on the other", size=th.SIZE_LABEL, color=th.INK_3)
        g1 = VGroup(cap1, VGroup(ax1, lx, ly)).arrange(DOWN, buff=0.2)
        g2 = VGroup(cap2, VGroup(ax2, pts, line)).arrange(DOWN, buff=0.2)
        stat.next_to(ax2, DOWN, buff=0.5).align_to(ax2, LEFT)
        g2.add(stat)
        row = VGroup(g1, g2).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        sim = kit.prose(rf"Over {reps} independent pairs, the 5\% test of zero slope rejects "
                        rf"{100 * rate:.0f}\% of the time.", size=th.SIZE_SMALL, color=th.BAD, width=None)
        why = kit.prose(r"Least squares assumes stationary, weakly dependent errors. These residuals wander.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(row, sim, why).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Generate two entirely independent random walks, and regress one on the other. "
            "There is no relationship, so a t-test of zero slope should reject about 5 percent of the time. "
            "This pair gives a high R squared and a tiny p-value. "
            f"Repeat with a thousand independent pairs, and the test rejects in about {100 * rate:.0f} percent "
            "of them. "
            "Granger and Newbold showed this by simulation. "
            "Least squares assumes stationary, weakly dependent errors, and these residuals inherit the walks' "
            "wandering, so the t-distribution does not apply."
        ) as t:
            self.play(FadeIn(cap1), Create(ax1), Create(lx), Create(ly), run_time=1.6)
            t.wait_until("This pair")
            self.play(FadeIn(cap2), Create(ax2), FadeIn(pts), run_time=1.0)
            self.play(Create(line), FadeIn(stat), run_time=0.8)
            t.wait_until("Repeat with")
            self.play(FadeIn(sim), run_time=0.8)
            t.wait_until("Least squares assumes")
            self.play(FadeIn(why), run_time=0.8)

    def smoothing(self):
        self.slide("smoothing", "Exponential smoothing", book_section="s-exponential-smoothing-and-forecasting-with-"
                   "intervals-that-widen")
        alpha = 0.3
        f = kit.formula(r"\hat X_{t+1} = \alpha X_t + (1 - \alpha)\hat X_t, \qquad 0 < \alpha < 1")
        unroll = kit.formula(r"\hat X_{t+1} = \sum_{j \ge 0} \alpha(1 - \alpha)^j X_{t-j}", size=th.SIZE_MATH_SMALL,
                             color=self.color)
        kmax = 11
        ax = kit.axes([-0.6, kmax + 0.6, 1], [0, 0.32, 0.1], width=7.0, height=2.8, x_numbers=[0, 2, 4, 6, 8, 10],
                      y_numbers=[0, 0.1, 0.2, 0.3], decimals=1, x_label="j")
        w = [alpha * (1 - alpha) ** j for j in range(kmax + 1)]
        b_ = stems(ax, w, self.color, width=0.5)
        cap = kit.prose(r"Weights on $X_{t-j}$ with $\alpha = 0.3$: $0.30, 0.21, 0.147, \dots$", size=th.SIZE_SMALL,
                        color=th.INK_3, width=None)
        col = VGroup(f, unroll, VGroup(ax, b_), cap).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Forecasting starts with a simple recursion. "
            "Simple exponential smoothing forecasts the next value as a weighted average of the latest "
            "observation and the latest forecast. "
            "Unroll the recursion, and it weights every past observation, by α times one minus α to the j. "
            "The weights decay geometrically into the past. "
            "Recent values count for more, and old ones never quite disappear."
        ) as t:
            t.wait_until("Simple exponential")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Unroll the")
            self.play(Write(unroll), Create(ax), run_time=1.2)
            t.wait_until("The weights decay")
            self.play(LaggedStart(*[GrowFromEdge(bb, DOWN) for bb in b_], lag_ratio=0.12), FadeIn(cap), run_time=1.6)

    def widening(self):
        self.slide("widening", "Forecast intervals widen", book_section="s-exponential-smoothing-and-forecasting-with-"
                   "intervals-that-widen")
        phi, s2 = 0.6, 4.0
        r = kit.rng(2717)
        past = ar1(r, 40, phi, sd=2.0)
        H = 12
        hs = np.arange(1, H + 1)
        fc = past[-1] * phi ** hs
        var = s2 * (1 - phi ** (2 * hs)) / (1 - phi ** 2)
        half = 1.96 * np.sqrt(var)
        ax = kit.axes([0, 40 + H + 1, 10], [-10, 10, 5], width=8.4, height=3.8, show_y_axis=False)
        hist_ = polyline(ax, np.arange(40), past, th.INK_3, width=2.2)
        xs = np.concatenate([[39], 39 + hs])
        upper = np.concatenate([[past[-1]], fc + half])
        lower = np.concatenate([[past[-1]], fc - half])
        band = Polygon(*[ax.c2p(x, y) for x, y in zip(xs, upper)], *[ax.c2p(x, y) for x, y in zip(xs[::-1], lower[::-1])],
                       fill_color=self.color, fill_opacity=0.18, stroke_width=0)
        fline = DashedVMobject(polyline(ax, xs, np.concatenate([[past[-1]], fc]), self.color, width=3), num_dashes=20)
        origin = kit.vline(ax, 39, 9.5, color=th.INK_4)
        lab = kit.math_label("t = 39", size=th.SIZE_LABEL, color=th.INK_4).next_to(ax.c2p(39, 9.5), UP, buff=0.06)
        plot = VGroup(ax, hist_, band, fline, origin, lab)
        n1 = kit.prose(r"$h = 1$: error variance $\sigma_\varepsilon^2 = 4$.", size=th.SIZE_SMALL, width=4.0)
        n2 = kit.prose(r"$h \to \infty$: it rises towards $\sigma_\varepsilon^2/(1 - \phi^2) = 6.25$.",
                       size=th.SIZE_SMALL, width=4.0)
        n3 = kit.prose(r"A band of constant width would not describe a dependent process honestly.",
                       size=th.SIZE_SMALL, color=th.INK_3, width=4.0)
        right = VGroup(n1, n2, n3).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "A forecast further ahead is less certain than one step ahead, and for a stationary AR(1) the "
            "widening has an exact shape. "
            "Take the worked example's model: φ is 0.6 and the shock variance is 4. "
            "One step ahead, the forecast error variance is the shock variance, 4. "
            "Further out, it grows towards the process's own variance, 6.25, and the band stops widening there. "
            "An interval that stays the same width at every horizon does not describe a dependent process "
            "honestly."
        ) as t:
            self.play(Create(ax), Create(hist_), Create(origin), FadeIn(lab), run_time=1.2)
            t.wait_until("One step ahead")
            self.play(Create(fline), run_time=0.8)
            self.play(FadeIn(band), FadeIn(n1), run_time=1.0)
            t.wait_until("Further out")
            self.play(FadeIn(n2), Indicate(band, color=self.color, scale_factor=1.0), run_time=1.2)
            t.wait_until("An interval that")
            self.play(FadeIn(n3), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Weak stationarity.} Trend or season first needs differencing or deseasonalising.",
                r"\textbf{$|\phi| < 1$.} At $\phi = 1$ the variance grows with $t$, and the usual t-statistic "
                r"has no standard limit.",
                r"\textbf{White-noise errors.} Autocorrelated residuals mean the model is under-specified.",
                r"\textbf{Finite variance.} Heavy-tailed shocks break every variance formula here.",
                r"\textbf{Constant variance over time.} Many financial returns need a time-varying variance.",
            ],
            size=th.SIZE_SMALL, width=12.2, buff=0.34,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five assumptions carried this tier. "
            "First, weak stationarity: a trend or a seasonal pattern needs differencing or deseasonalising before "
            "an ACF means anything. "
            "Second, the absolute value of φ below 1. At φ equal to 1, the variance grows with time, and the usual "
            "t-statistic has no standard normal or t limit. "
            "Third, white-noise errors. If a fitted model's residuals are still autocorrelated, the model needs a "
            "higher order. "
            "Fourth, finite variance. "
            "And fifth, a variance that is constant over time, which many financial series do not have."
        ) as t:
            for i, cue in enumerate(["First, weak", "Second, the absolute", "Third, white", "Fourth, finite",
                                     "And fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "One hundred readings, worth twenty-five", book_section="s-a-worked-example")
        given = kit.prose(r"Hourly fill deviations: AR(1) with $\phi = 0.6$, $\sigma_\varepsilon^2 = 4$, and "
                          r"$n = 100$ readings.", size=th.SIZE_BODY, width=None)
        d = kit.Derivation(
            [
                r"\operatorname{Var}(X_t) &= \frac{4}{1 - 0.6^2} = \frac{4}{0.64} = 6.25",
                r"\rho_1 &= 0.6, \quad \rho_2 = 0.36, \quad \rho_k = 0.6^k",
                r"1 + 2\sum_{k=1}^{\infty}\rho_k &\approx 1 + 2 \times \frac{0.6}{0.4} = 4",
                r"n_{\text{eff}} &\approx \frac{100}{4} = 25",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.32,
        )
        tags = ["Step 1", "Step 2", "Step 3", "Step 4"]
        tag_m = VGroup(*[kit.label(s_, size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD) for s_ in tags])
        concl = kit.prose(r"A standard error computed as if the 100 were independent is too small by a factor of "
                          r"$\sqrt 4 = 2$.", size=th.SIZE_SMALL, color=th.BAD, width=None)
        col = VGroup(given, d, concl).arrange(DOWN, buff=0.45)
        self.place(col)
        for tg, line in zip(tag_m, d.lines):
            tg.move_to([th.SAFE_LEFT + 0.1 + tg.width / 2, line.get_center()[1], 0])
        with self.narrate(
            "Here is the worked example. "
            "Bright Springs models its hourly fill deviations from target as an AR(1), with φ equal to 0.6 and a "
            "shock variance of 4. "
            "Step one: the process variance is 4 over 0.64, which is 6.25. "
            "Step two: the autocorrelations are 0.6, then 0.36, and in general 0.6 to the k. "
            "Step three: the geometric sum of the autocorrelations is 0.6 over 0.4, so the inflation factor is "
            "about 1 plus 3, which is 4. "
            "Step four: one hundred hourly readings carry as much information about the mean as 25 independent "
            "ones. "
            "A standard error computed as though all 100 were independent is too small by a factor of 2."
        ) as t:
            self.play(FadeIn(given), run_time=0.8)
            for i, cue in enumerate(["Step one", "Step two", "Step three", "Step four"]):
                t.wait_until(cue)
                self.play(d.show(i), FadeIn(tag_m[i]), run_time=0.9)
            t.wait_until("A standard error")
            self.play(FadeIn(concl), run_time=0.8)

    def worked_check(self):
        self.slide("worked-check", "Checking the factor of two", book_section="s-a-worked-example")
        r = kit.rng(2711)
        means = np.array([ar1(r, 100, 0.6, sd=2.0).mean() for _ in range(4000)])
        sd = means.std()
        ax = kit.axes([-2, 2, 0.5], [0, 1.7, 0.4], width=8.4, height=3.6, show_y_axis=False,
                      x_numbers=[-2, -1, 0, 1, 2])
        xt = kit.math_label(r"\bar X \text{ from one series of } n = 100", size=th.SIZE_LABEL, color=th.INK_3)
        xt.next_to(ax, DOWN, buff=0.55)
        edges = np.arange(-2, 2.01, 0.1)
        counts, _ = np.histogram(means, bins=edges)
        hist = kit.bars(ax, edges, counts / (len(means) * 0.1), color=self.color, fill_opacity=0.35)
        naive = kit.density(ax, lambda v: stats.norm.pdf(v, 0, 0.25), color=th.BAD, fill_opacity=0)
        true_ = kit.density(ax, lambda v: stats.norm.pdf(v, 0, 0.5), color=self.color, fill_opacity=0)
        key = kit.legend([(r"N(0,\ 0.25^2)\ \text{naive}", th.BAD), (r"N(0,\ 0.5^2)", self.color)])
        key.move_to(ax.c2p(1.35, 1.3))
        plot = VGroup(ax, xt, hist, naive, true_, key)
        res = kit.prose(rf"4000 simulated series: the spread of $\bar X$ is {sd:.2f}, against the naive "
                        rf"$\sqrt{{6.25/100}} = 0.25$.", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(plot, res).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "A simulation checks the arithmetic. "
            "Simulate four thousand series of 100 readings from this model, and record each one's mean. "
            "The independent formula predicts a standard deviation of 0.25 for those means. "
            f"The simulated means spread out with a standard deviation of about {sd:.1f}: twice as wide, as the "
            "effective sample size said."
        ) as t:
            self.play(Create(ax), FadeIn(xt), run_time=0.8)
            t.wait_until("Simulate four")
            self.play(LaggedStart(*[GrowFromEdge(b_, DOWN) for b_ in hist], lag_ratio=0.03), run_time=1.8)
            t.wait_until("The independent formula")
            self.play(Create(naive.curve), FadeIn(key[0]), run_time=1.0)
            t.wait_until("The simulated means")
            self.play(Create(true_.curve), FadeIn(key[1]), FadeIn(res), run_time=1.2)
