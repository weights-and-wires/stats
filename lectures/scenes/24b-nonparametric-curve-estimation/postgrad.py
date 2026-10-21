"""Chapter 24b, postgraduate tier: kernel density estimates, local regression, splines, rates.

Teaches from content/chapters/24b-nonparametric-curve-estimation/postgrad.md.
Checked with numpy and scipy:
  Histogram, N(0,1): R(f') = 1/(4 sqrt(pi)) = 0.1410; n = 1000 gives
    h* = (6/(n R(f')))^(1/3) = 0.349 and AMISE = 0.00430.
  Kernel estimate, Gaussian K, N(0,1): mu_2 = 1, R(K) = 0.2821, R(f'') = 0.2116;
    n = 1000 gives h* = (4/(3n))^(1/5) = 0.266 and AMISE = 0.00133;
    exact MISE at h* (normal-mixture formula) = 0.00103.
  The histogram needs n = 5838 (about 5,840) observations to reach the kernel
    estimate's AMISE: n (0.00430/0.00133)^(3/2).
  Normal reference constant 1.06; at n = 1000 it gives h = 0.266 as well.
  Epanechnikov boundary bias constant: int_0^1 u K / int_0^1 K = 0.375.
  Curse of dimensionality (relative MSE at the origin below 0.1, Gaussian kernel,
    normal density, bandwidth optimised): d = 1, 2, 3, 5, 7, 10 need
    n = 4, 19, 67, 768, 10730, 841566 (recomputed exactly).
  Rates at d = 1: n^(-4/5) kernel, n^(-2/3) histogram; beta = 2 gives 2*2/(4+1) = 4/5.
  Laplace bias at 0 with a Gaussian kernel: -(h/2) E|U| = -h/sqrt(2 pi) = -0.399 h.
  Bimodal sample (n = 300, 0.5 N(-1, 0.45^2) + 0.5 N(1, 0.45^2), seed 2414) and the
    spline data (n = 40, seed 2413) are recomputed in the scene; effective degrees of
    freedom of the three spline fits are computed from the smoother matrix.
"""

from manim import *
from scipy import stats
from scipy.interpolate import make_smoothing_spline
from scipy.optimize import minimize_scalar

import kit
from kit import theme as th
from kit.narration import spoken

# Names the voice would misread, respelt for speech only (captions keep the real spelling).
SAY = [
    ("Nadaraya", "Nadda-rye-a"),
    ("Epanechnikov", "Eppa-neck-nikoff"),
    ("Hölder", "Herlder"),
    ("Le Cam", "Luh Cam"),
]

# ---------------------------------------------------------------------------
# Numerical helpers (scene-specific).


def gauss_kde(data, h, grid):
    """Gaussian kernel density estimate on a grid."""
    z = (grid[:, None] - data[None, :]) / h
    return np.exp(-0.5 * z**2).sum(axis=1) / (len(data) * h * np.sqrt(2 * np.pi))


def lscv_bandwidth(x):
    """Least-squares cross-validation bandwidth for a Gaussian kernel."""
    n = len(x)
    d = x[:, None] - x[None, :]

    def cv(h):
        t1 = np.exp(-(d**2) / (4 * h * h)).sum() / (n * n * h * 2 * np.sqrt(np.pi))
        k = np.exp(-(d**2) / (2 * h * h)) / (h * np.sqrt(2 * np.pi))
        np.fill_diagonal(k, 0.0)
        return t1 - 2 * k.sum() / (n * (n - 1))

    return minimize_scalar(cv, bounds=(0.03, 1.0), method="bounded").x


def bimodal_sample():
    r = kit.rng(2414)
    n = 300
    x = np.where(r.random(n) < 0.5, r.normal(-1, 0.45, n), r.normal(1, 0.45, n))
    return x


def bimodal_pdf(x):
    return 0.5 * stats.norm.pdf(x, -1, 0.45) + 0.5 * stats.norm.pdf(x, 1, 0.45)


def spline_data():
    r = kit.rng(2413)
    n = 40
    x = np.sort(r.uniform(0, 1, n))
    y = np.sin(2 * np.pi * x) + r.normal(0, 0.3, n)
    return x, y


def spline_fit(x, y, lam):
    fit = make_smoothing_spline(x, y, lam=lam)
    smoother = np.column_stack([make_smoothing_spline(x, e, lam=lam)(x) for e in np.eye(len(x))])
    return fit, float(np.trace(smoother))


def epan(u):
    return np.where(np.abs(u) <= 1, 0.75 * (1 - u**2), 0.0)


def population_smoothers(m, x0, h, grid):
    """Population versions of Nadaraya-Watson and local linear with a uniform design on [0, 1]."""
    w = epan((grid - x0) / h)
    dx = grid - x0
    s0, s1, s2 = w.sum(), (w * dx).sum(), (w * dx**2).sum()
    nw = (w * m(grid)).sum() / s0
    t0, t1 = (w * m(grid)).sum(), (w * dx * m(grid)).sum()
    ll = (s2 * t0 - s1 * t1) / (s0 * s2 - s1**2)
    return nw, ll


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in SAY):
            voiced = text
            for a, b in SAY:
                voiced = voiced.replace(a, b)
            say = spoken(voiced)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Nonparametric curve estimation. How do you estimate a whole curve from data, "
                "without assuming its shape, and how fast can anyone do it?"
            )
        )
        self.histogram_risk()
        self.kernel_estimate()
        self.bias_variance()
        self.amise()
        self.worked_example()
        self.bandwidth_choice()
        self.local_regression()
        self.boundary()
        self.splines()
        self.curse()
        self.minimax()
        self.conditions()
        self.closing_slide(
            [
                r"Smoothness trades bias $h^2$ against variance $1/(nh)$.",
                r"The best bandwidth gives $n^{-4/5}$, slower than $n^{-1/2}$.",
                r"Local linear and splines fix the boundary and design.",
                r"Dimension collapses the rate; no method beats $n^{-2\beta/(2\beta+d)}$.",
            ],
            narration=(
                "Every smoother has a bandwidth that trades squared bias of order h to the fourth against variance of order one over n h. "
                "The best choice gives a rate of n to the minus four fifths for a twice differentiable density, slower than the root n of a parametric problem. "
                "Local linear regression and smoothing splines repair the design and boundary bias of the simple average. "
                "Dimension destroys the rate, and over a smoothness class no estimator of any kind can do better than the minimax rate. "
                "The next chapter asks how to control averages of functions uniformly."
            ),
            stepping_up=(
                "The research lecture asks what happens when the smoothness is unknown: adaptive bandwidths, "
                "general lower-bound tools, kernel methods, and deep networks."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def histogram_risk(self):
        self.slide("histogram-risk", "Histograms and their risk", book_section="s-histograms-and-their-risk")
        r = kit.rng(2411)
        n = 200
        x = np.where(r.random(n) < 0.5, r.normal(-1, 0.45, n), r.normal(1, 0.45, n))
        h = 0.5
        plots = VGroup()
        bar_groups = []
        for k, off in enumerate([0.0, 0.25]):
            edges = np.arange(-3.0 - off, 3.0 + h, h)
            counts, _ = np.histogram(x, bins=edges)
            ax = kit.axes([-3, 3, 1], [0, 0.8, 0.2], width=5.6, height=2.4, show_y_axis=False,
                          x_numbers=[-2, 0, 2])
            b = kit.bars(ax, np.clip(edges, -3, 3), counts / (n * h), color=self.colors[k], fill_opacity=0.35)
            bar_groups.append(b)
            cap = kit.label("bins at the origin" if k == 0 else "shifted by half a width",
                            size=th.SIZE_LABEL, color=th.INK_3)
            plots.add(VGroup(VGroup(ax, b), cap).arrange(DOWN, buff=0.2))
        plots.arrange(RIGHT, buff=0.5)
        eq = kit.formula(
            r"\operatorname{MISE}(h) \approx \frac{1}{nh} + \frac{h^2}{12}R(f'), \qquad "
            r"h^* = \left\{\frac{6}{nR(f')}\right\}^{1/3}",
            size=th.SIZE_MATH_SMALL,
        )
        rate = kit.prose(r"Best MISE is of order $n^{-2/3}$.", size=th.SIZE_SMALL, color=self.color, width=None)
        col = VGroup(plots, eq, rate).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "A histogram divides the line into bins of width h and counts how many observations fall in each. "
            "Shift the bins by half a width and the picture changes. "
            "The count in a bin is binomial, so the variance of the estimate is about f over n h. "
            "The bias is of order h times f prime, because the histogram is flat across a bin while the density tilts. "
            "Integrating gives the mean integrated squared error: one over n h, plus h squared over 12 times the roughness of f prime. "
            "The best width shrinks like n to the minus one third, and the best error is of order n to the minus two thirds."
        ) as t:
            self.play(Create(plots[0][0][0]), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bar_groups[0]], lag_ratio=0.03), run_time=1.2)
            t.wait_until("Shift the bins")
            self.play(FadeIn(plots[0][1]), Create(plots[1][0][0]), FadeIn(plots[1][1]), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bar_groups[1]], lag_ratio=0.03), run_time=1.2)
            t.wait_until("Integrating gives")
            self.play(Write(eq), run_time=2.0)
            t.wait_until("The best width")
            self.play(FadeIn(rate), run_time=0.6)

    def kernel_estimate(self):
        self.slide("kernel-estimate", "A bump on every observation", book_section="s-kernel-density-estimation")
        r = kit.rng(2415)
        data = np.sort(r.normal(0, 1, 9))
        h = 0.45
        ax = kit.axes([-3, 3, 1], [0, 0.55, 0.1], width=8.0, height=3.2, show_y_axis=False,
                      x_numbers=[-2, 0, 2])
        grid = np.linspace(-3, 3, 400)
        n = len(data)
        bumps = VGroup(*[
            ax.plot(lambda v, xi=xi: float(stats.norm.pdf(v, xi, h) / n), x_range=[-3, 3, 0.015],
                    color=self.colors[1], stroke_width=2.5)
            for xi in data
        ])
        total = ax.plot(lambda v: float(gauss_kde(data, h, np.array([v]))[0]), x_range=[-3, 3, 0.015],
                        color=self.color, stroke_width=th.STROKE_CURVE)
        dots = kit.scatter(ax, data, [0] * n, color=th.INK, radius=0.07, opacity=1.0)
        plot = VGroup(ax, bumps, total, dots)
        eq = kit.formula(
            r"\hat f_h(x) = \frac{1}{nh}\sum_{i=1}^{n} K\!\left(\frac{x - X_i}{h}\right)",
            size=th.SIZE_MATH,
        )
        note = kit.prose(
            r"$K$ a symmetric density with $\mu_2(K) = \int u^2 K(u)\,du$ and $R(K)$ finite.",
            size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(plot, eq, note).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "The kernel density estimator centres a small bump on each observation, instead of fixing bins in advance. "
            "Each bump is a copy of a symmetric density K, scaled by the bandwidth h, with weight one over n. "
            "Adding the bumps gives the estimate. "
            "Its formula is one over n h times the sum of K at x minus X i, over h. "
            "K needs a finite second moment and a finite roughness."
        ) as t:
            self.play(Create(ax), FadeIn(dots), run_time=0.8)
            t.wait_until("Each bump")
            self.play(LaggedStart(*[Create(b) for b in bumps], lag_ratio=0.12), run_time=2.4)
            t.wait_until("Adding the bumps")
            self.play(Create(total), run_time=1.4)
            t.wait_until("Its formula")
            self.play(Write(eq), run_time=1.6)
            t.wait_until("K needs")
            self.play(FadeIn(note), run_time=0.6)

    def bias_variance(self):
        self.slide("bias-and-variance", "Bias of order h², variance of order 1/(nh)",
                   book_section="s-kernel-density-estimation")
        thm = kit.formula(
            r"\mathbb{E}\hat f_h(x) - f(x) = \tfrac12 h^2\mu_2(K) f''(x) + o(h^2)",
            size=th.SIZE_MATH_SMALL,
        )
        cond = kit.prose(
            r"Conditions: $f''$ continuous and square-integrable, $h \to 0$, and $nh \to \infty$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=11.5)
        thm = VGroup(
            kit.formula(r"\mathbb{E}\hat f_h(x) - f(x) = \tfrac12 h^2\mu_2(K) f''(x) + o(h^2)",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(r"\operatorname{Var}\hat f_h(x) = \frac{f(x)R(K)}{nh} + o\!\left(\frac{1}{nh}\right)",
                        size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.25)
        box = kit.callout("theorem", VGroup(thm, cond).arrange(DOWN, buff=0.3), self.tier, width=12.8)
        d = kit.Derivation(
            [
                r"\mathbb{E}\hat f_h(x) &= \int K(u)\, f(x - hu)\,du",
                r"&= f(x) - h f'(x)\!\int\! uK + \tfrac12 h^2 f''(x)\!\int\! u^2 K + o(h^2)",
                r"&= f(x) + \tfrac12 h^2\mu_2(K) f''(x) + o(h^2)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        notes = VGroup(
            kit.prose(r"Variance: $n^{-1}$ times the variance of one term, whose second moment is "
                      r"$h^{-1}\!\int K^2(u) f(x - hu)\,du$.", size=th.SIZE_SMALL, color=th.INK_2, width=11.5),
        )
        col = VGroup(box, d, notes).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Suppose f double prime is continuous and square integrable, h tends to zero, and n h tends to infinity. "
            "Then at every x, the bias is one half h squared, times the second moment of K, times f double prime. "
            "And the variance is f of x times the roughness of K, over n h. "
            "The proof is one substitution: expand f to second order inside the integral. "
            "The zeroth term gives f of x, because K integrates to 1. "
            "The first order term vanishes, because K is symmetric. "
            "The second order term is the bias. "
            "For the variance, divide the variance of one term by n; its second moment is of order one over h."
        ) as t:
            self.play(FadeIn(box, shift=UP * 0.1), run_time=1.0)
            t.wait_until("The proof is one")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The zeroth term")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("The second order term is")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("For the variance")
            self.play(FadeIn(notes[0]), run_time=0.6)

    def amise(self):
        self.slide("amise", "Balancing the two terms", book_section="s-kernel-density-estimation")
        n = 1000
        mu2, RK, Rf2 = 1.0, 1 / (2 * np.sqrt(np.pi)), 3 / (8 * np.sqrt(np.pi))
        bias2 = lambda h: h**4 / 4 * mu2**2 * Rf2
        var = lambda h: RK / (n * h)
        hstar = (RK / (mu2**2 * Rf2 * n)) ** 0.2
        ax = kit.axes([0, 0.6, 0.1], [0, 0.006, 0.002], width=5.8, height=3.6, x_numbers=[0.2, 0.4, 0.6],
                      decimals=1, show_y_axis=False)
        xr = [0.05, 0.7, 0.005]
        c_bias = ax.plot(lambda h: float(bias2(h)), x_range=[0.05, 0.48, 0.005], color=self.colors[1], stroke_width=th.STROKE_CURVE)
        c_var = ax.plot(lambda h: float(var(h)), x_range=[0.1, 0.6, 0.005], color=th.BAD, stroke_width=th.STROKE_CURVE)
        c_sum = ax.plot(lambda h: float(bias2(h) + var(h)), x_range=[0.1, 0.48, 0.005], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        vl = kit.vline(ax, hstar, float(bias2(hstar) + var(hstar)))
        key = kit.legend([(r"\text{squared bias}", self.colors[1]), (r"\text{variance}", th.BAD),
                          (r"\text{AMISE}", self.color)], size=th.SIZE_LABEL)
        key.move_to(ax.c2p(0.2, 0.0051))
        hl = kit.math_label(r"h^*", size=th.SIZE_LABEL, color=th.INK_2).next_to(vl, DOWN, buff=0.55)
        plot = VGroup(ax, c_bias, c_var, c_sum, vl, key, hl)
        eqs = VGroup(
            kit.formula(r"\operatorname{AMISE}(h) = \frac{h^4}{4}\mu_2^2R(f'') + \frac{R(K)}{nh}",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(r"h^* = \left\{\frac{R(K)}{\mu_2^2R(f'')\,n}\right\}^{1/5}", size=th.SIZE_MATH_SMALL,
                        color=self.color),
            kit.formula(r"\operatorname{AMISE}(h^*) = \tfrac54\{\mu_2^2R(K)^4R(f'')\}^{1/5}n^{-4/5}",
                        size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, eqs).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Integrating the squared bias and the variance gives the asymptotic mean integrated squared error. "
            "Squared bias rises with the bandwidth, as h to the fourth. "
            "Variance falls with it, as one over n h. "
            "The sum has a single minimum. "
            "The best bandwidth is the roughness of K over mu 2 squared, times the roughness of f double prime, times n, all to the power one fifth. "
            "At that bandwidth the error is of order n to the minus four fifths, which beats the histogram's two thirds."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("Squared bias rises")
            self.play(Create(c_bias), run_time=1.0)
            t.wait_until("Variance falls")
            self.play(Create(c_var), FadeIn(key), run_time=1.0)
            t.wait_until("The sum has")
            self.play(Create(c_sum), Create(vl), FadeIn(hl), Write(eqs[0]), run_time=1.6)
            t.wait_until("The best bandwidth is")
            self.play(Write(eqs[1]), run_time=1.4)
            t.wait_until("At that bandwidth")
            self.play(Write(eqs[2]), run_time=1.6)

    def worked_example(self):
        self.slide("worked-example", "A thousand normal draws", book_section="s-a-worked-example")
        n = 1000
        hk = (4 / (3 * n)) ** 0.2
        hh = 3.49 * n ** (-1 / 3)
        ax = kit.axes([-3.5, 3.5, 1], [0, 0.46, 0.1], width=6.0, height=3.4, show_y_axis=False,
                      x_numbers=[-3, 0, 3])
        truth = kit.density(ax, lambda v: stats.norm.pdf(v), color=th.INK_4, fill_opacity=0.0)
        r = kit.rng(2416)
        sample = r.normal(0, 1, n)
        grid = np.linspace(-3.5, 3.5, 300)
        est = ax.plot(lambda v: float(gauss_kde(sample, hk, np.array([v]))[0]), x_range=[-3.5, 3.5, 0.025],
                      color=self.color, stroke_width=th.STROKE_CURVE)
        plot = VGroup(ax, truth, est)
        tab = kit.table(
            [
                [r"best bandwidth", r"$0.266$", r"$0.349$"],
                [r"AMISE", r"$0.00133$", r"$0.00430$"],
                [r"exact MISE", r"$0.00103$", r"--"],
            ],
            header=["", "kernel", "histogram"], align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        n_line = kit.prose(r"The histogram needs about $5{,}840$ observations to match $1{,}000$.",
                           size=th.SIZE_SMALL, color=self.color, width=6.2)
        setup = kit.prose(r"$n = 1000$ draws from $N(0,1)$, Gaussian kernel: $\mu_2 = 1$, $R(K) = 0.2821$, "
                          r"$R(f'') = 0.2116$.", size=th.SIZE_SMALL, color=th.INK_2, width=6.2)
        right = VGroup(setup, tab, n_line).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Take 1000 draws from a standard normal and a Gaussian kernel. "
            "Then mu 2 is 1, the roughness of K is 0.2821, and the roughness of f double prime is 0.2116. "
            "The formula gives a best bandwidth of 0.266 and an AMISE of 0.00133. "
            "The exact error at that bandwidth is 0.00103, so the formula is conservative here. "
            "The best histogram has width 0.349 and an AMISE of 0.0043. "
            "To match the kernel estimate, the histogram needs about 5,840 observations instead of 1,000."
        ) as t:
            self.play(Create(ax), Create(truth.curve), run_time=0.8)
            self.play(FadeIn(setup), run_time=0.6)
            t.wait_until("The formula gives")
            self.play(Create(est), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), FadeIn(tab.rules),
                      run_time=1.6)
            t.wait_until("The exact error")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.8)
            t.wait_until("To match the kernel")
            self.play(FadeIn(n_line), run_time=0.8)

    def bandwidth_choice(self):
        self.slide("bandwidth-choice", "Choosing the bandwidth", book_section="s-choosing-the-bandwidth")
        x = bimodal_sample()
        s = x.std(ddof=1)
        h_ref = 1.06 * s * len(x) ** -0.2
        h_cv = lscv_bandwidth(x)
        ax = kit.axes([-2.5, 2.5, 1], [0, 0.95, 0.2], width=6.4, height=3.3, show_y_axis=False,
                      x_numbers=[-2, 0, 2])
        truth = ax.plot(lambda v: float(bimodal_pdf(v)), x_range=[-2.5, 2.5, 0.0125], color=th.INK_4,
                        stroke_width=2.5)
        ref = ax.plot(lambda v: float(gauss_kde(x, h_ref, np.array([v]))[0]), x_range=[-2.5, 2.5, 0.0125],
                      color=self.color, stroke_width=th.STROKE_CURVE)
        cv = ax.plot(lambda v: float(gauss_kde(x, h_cv, np.array([v]))[0]), x_range=[-2.5, 2.5, 0.0125],
                     color=th.BAD, stroke_width=3)
        key = kit.legend([(r"\text{true density}", th.INK_4), (r"\text{normal reference}", self.color),
                          (r"\text{cross-validation}", th.BAD)], size=th.SIZE_LABEL)
        key.move_to(ax.c2p(1.2, 0.85))
        plot = VGroup(ax, truth, ref, cv, key)
        items = kit.bullets(
            [
                r"\textbf{Normal reference:} $h = 1.06\,\hat\sigma n^{-1/5}$, and Silverman's "
                r"$0.9\min(S, \mathrm{IQR}/1.34)\,n^{-1/5}$. Both oversmooth multimodal densities.",
                r"\textbf{Cross-validation:} minimise $\int \hat f_h^2 - \frac{2}{n}\sum_i \hat f_{h,-i}(X_i)$. "
                r"Its mean is $\operatorname{MISE}(h) - R(f)$, but $\hat h/h^* - 1 = O_p(n^{-1/10})$.",
                r"\textbf{Plug-in:} estimate $R(f'')$ with a pilot; Sheather--Jones reaches $n^{-5/14}$.",
            ],
            size=th.SIZE_LABEL + 2, width=6.2, buff=0.28,
        )
        row = VGroup(plot, items).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The best bandwidth depends on the roughness of f double prime, which you do not know. "
            "The normal reference rule substitutes a normal density with the same spread, giving 1.06 sigma hat times n to the minus one fifth. "
            "Silverman's rule of thumb uses a robust spread to guard against heavy tails. "
            "Both oversmooth a multimodal density, because two peaks have much larger roughness than a normal of the same spread. "
            "Least squares cross-validation drops the term of the integrated squared error that does not depend on h. "
            "The criterion is unbiased for the MISE up to a constant, but the selected bandwidth converges at only the slow relative rate n to the minus one tenth. "
            "Plug-in methods estimate the roughness from a pilot; the Sheather and Jones selector reaches relative rate n to the minus five fourteenths."
        ) as t:
            self.play(Create(ax), Create(truth), FadeIn(key), run_time=0.9)
            t.wait_until("The normal reference rule")
            self.play(Create(ref), FadeIn(items[0], shift=RIGHT * 0.1), run_time=1.4)
            t.wait_until("Least squares cross")
            self.play(Create(cv), FadeIn(items[1], shift=RIGHT * 0.1), run_time=1.6)
            t.wait_until("Plug-in methods")
            self.play(FadeIn(items[2], shift=RIGHT * 0.1), run_time=0.8)

    def local_regression(self):
        self.slide("local-regression", "Two local fits, two biases", book_section="s-local-regression-and-boundary-bias")
        nw = kit.formula(
            r"\hat m_{\mathrm{NW}}(x) = \frac{\sum_i K_h(x - X_i)\,Y_i}{\sum_i K_h(x - X_i)}",
            size=th.SIZE_MATH_SMALL)
        ll = kit.prose(r"\textbf{Local linear:} fit $a + b(X_i - x)$ by weighted least squares with weights "
                       r"$K_h(x - X_i)$, and return $\hat a$.", size=th.SIZE_SMALL, width=12.0)
        both = kit.prose(r"Interior variance of both: $\sigma^2R(K)/(nh f_X(x))$.", size=th.SIZE_SMALL,
                         color=th.INK_2, width=12.0)
        tab = kit.table(
            [
                [r"Nadaraya--Watson",
                 r"$h^2\mu_2\left(\tfrac12 m''(x) + \dfrac{m'(x)f_X'(x)}{f_X(x)}\right)$"],
                [r"local linear", r"$\tfrac12 h^2\mu_2\,m''(x)$"],
            ],
            header=["estimator", "interior bias"], align=["l", "l"], size=th.SIZE_SMALL, highlight_rows=[1],
        )
        reason = kit.prose(
            r"Local linear is a linear smoother $\sum_i \ell_i(x)Y_i$ with $\sum_i\ell_i = 1$ and "
            r"$\sum_i \ell_i(x)(X_i - x) = 0$, so it reproduces lines. The bias is \textit{design-adaptive}.",
            size=th.SIZE_SMALL, color=self.color, width=12.0)
        col = VGroup(nw, ll, both, tab, reason).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Move to regression. "
            "You observe Y i equal to m of X i plus noise, with X drawn from a design density f X. "
            "The Nadaraya and Watson estimator is a locally weighted mean. "
            "Local linear regression instead fits a straight line by weighted least squares and keeps the intercept. "
            "In the interior both have the same variance, but their biases differ. "
            "Nadaraya and Watson has an extra term, m prime times f X prime over f X, which depends on the design. "
            "Local linear has only one half h squared mu 2 times m double prime. "
            "The reason is algebraic. "
            "Local linear is a linear smoother whose weights sum to one and have zero first moment about x. "
            "It reproduces straight lines exactly, so only the curvature contributes bias."
        ) as t:
            self.play(Write(nw), run_time=1.6)
            t.wait_until("Local linear regression instead")
            self.play(FadeIn(ll), run_time=1.0)
            t.wait_until("In the interior")
            self.play(FadeIn(both), run_time=0.6)
            t.wait_until("Nadaraya and Watson has an extra")
            self.play(FadeIn(VGroup(*tab.cells[0])), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("Local linear has only")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(tab.bands), run_time=0.8)
            t.wait_until("The reason is")
            self.play(FadeIn(reason), run_time=1.0)

    def boundary(self):
        self.slide("boundary-bias", "At the boundary the average fails", book_section="s-local-regression-and-boundary-bias")
        m = lambda v: np.sin(2.5 * v) + 0.5
        h = 0.18
        grid = np.linspace(0, 1, 4001)
        xs = np.linspace(0.0, 0.6, 61)
        nw_c = np.array([population_smoothers(m, x0, h, grid)[0] for x0 in xs])
        ll_c = np.array([population_smoothers(m, x0, h, grid)[1] for x0 in xs])
        ax = kit.axes([0, 0.6, 0.1], [0.3, 1.4, 0.2], width=6.4, height=3.6, x_numbers=[0, 0.2, 0.4, 0.6],
                      decimals=1, show_y_axis=False)
        truth = ax.plot(lambda v: float(m(v)), x_range=[0, 0.6, 0.005], color=th.INK_4, stroke_width=3)
        c_nw = ax.plot_line_graph(xs, nw_c, line_color=th.BAD, add_vertex_dots=False, stroke_width=th.STROKE_CURVE)
        c_ll = ax.plot_line_graph(xs, ll_c, line_color=self.color, add_vertex_dots=False,
                                  stroke_width=th.STROKE_CURVE)
        key = kit.legend([(r"m(x)", th.INK_4), (r"\text{Nadaraya--Watson}", th.BAD),
                          (r"\text{local linear}", self.color)], size=th.SIZE_LABEL)
        key.next_to(ax, DOWN, buff=0.5)
        plot = VGroup(ax, truth, c_nw, c_ll, key)
        side = VGroup(
            kit.prose(r"Design on $[0,1]$, $x = 0$: every observation in the window lies on one side.",
                      size=th.SIZE_SMALL, width=5.6),
            kit.formula(r"\text{NW bias} = h\,m'(0)\,\frac{\int_0^\infty uK}{\int_0^\infty K} + O(h^2)",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"Epanechnikov: $0.375\,h\,m'(0)$.", size=th.SIZE_SMALL, color=th.BAD, width=5.6),
            kit.prose(r"Local linear still satisfies both identities: bias $O(h^2)$.", size=th.SIZE_SMALL,
                      color=self.color, width=5.6),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "At the edge of the design the Nadaraya and Watson weights lose their symmetry. "
            "Take the design on the interval from 0 to 1, at x equal to 0. "
            "Every observation in the window lies on one side, so the weighted average picks up m prime times a one sided average of X minus x. "
            "That is of order h, and it no longer cancels. "
            "For the Epanechnikov kernel the bias is 0.375 times h times m prime of 0. "
            "The plot shows the expected fit: the average pulls away from the curve, and local linear stays on it. "
            "Local linear still satisfies both weight identities, so its boundary bias stays of order h squared."
        ) as t:
            self.play(Create(ax), Create(truth), FadeIn(key), run_time=0.9)
            t.wait_until("Take the design")
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("That is of order")
            self.play(Write(side[1]), run_time=1.4)
            t.wait_until("For the Epanechnikov")
            self.play(FadeIn(side[2]), run_time=0.6)
            t.wait_until("The plot shows")
            self.play(Create(c_nw), run_time=1.2)
            self.play(Create(c_ll), run_time=1.2)
            t.wait_until("Local linear still satisfies")
            self.play(FadeIn(side[3]), run_time=0.6)

    def splines(self):
        self.slide("smoothing-splines", "Penalise the roughness", book_section="s-smoothing-splines")
        x, y = spline_data()
        fits = []
        for lam in (1e-8, 1e-3, 1e3):
            fits.append(spline_fit(x, y, lam))
        ax = kit.axes([0, 1, 0.25], [-2.2, 2.2, 0.5], width=5.8, height=3.5, show_y_axis=False,
                      x_numbers=[0, 0.5, 1], decimals=1)
        dots = kit.scatter(ax, x, y, color=th.INK_3, radius=0.05, opacity=0.8)
        colors = [th.BAD, self.color, self.colors[1]]
        curves = [
            ax.plot(lambda v, f=f: float(f[0](v)), x_range=[float(x.min()), float(x.max()), 0.004],
                    color=c, stroke_width=th.STROKE_CURVE)
            for f, c in zip(fits, colors)
        ]
        names = [r"\lambda \text{ small}", r"\lambda \text{ moderate}", r"\lambda \text{ huge}"]
        key = kit.legend([(f"{nm},\\ \\operatorname{{tr}}S_\\lambda = {fits[i][1]:.1f}", colors[i])
                          for i, nm in enumerate(names)], size=th.SIZE_LABEL)
        key.next_to(ax, DOWN, buff=0.5)
        plot = VGroup(ax, dots, *curves, key)
        side = VGroup(
            kit.formula(r"\sum_{i=1}^n\{Y_i - g(x_i)\}^2 + \lambda\int g''(t)^2\,dt", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Minimiser: a natural cubic spline, knots at the $x_i$. Solution $\hat{\mathbf g} = "
                      r"S_\lambda\mathbf Y$, $S_\lambda = (I + \lambda\Omega)^{-1}$.", size=th.SIZE_SMALL, width=6.0),
            kit.prose(r"Choose $\lambda$ by $\operatorname{GCV}$.", size=th.SIZE_SMALL, color=th.INK_2, width=6.0),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "A different route to smoothness penalises roughness directly. "
            "Minimise the sum of squared residuals, plus lambda times the integrated squared second derivative of g. "
            "The minimiser is a natural cubic spline with knots at the distinct x values. "
            "The proof replaces any candidate by the spline through its values at the knots, which fits equally well and has no larger penalty. "
            "With distinct x values this is a finite problem with a ridge type solution, S lambda times Y. "
            "The trace of S lambda is the effective degrees of freedom. "
            "It falls from n as lambda tends to zero, to 2 when lambda is huge, because straight lines are unpenalised. "
            "Choose lambda by generalised cross-validation."
        ) as t:
            self.play(Create(ax), FadeIn(dots), run_time=0.8)
            t.wait_until("Minimise the sum")
            self.play(Write(side[0]), run_time=1.6)
            t.wait_until("The minimiser is")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("The trace of")
            self.play(Create(curves[0]), FadeIn(key), run_time=1.0)
            self.play(Create(curves[1]), run_time=1.0)
            t.wait_until("It falls from")
            self.play(Create(curves[2]), run_time=1.0)
            t.wait_until("Choose lambda")
            self.play(FadeIn(side[2]), run_time=0.6)

    def curse(self):
        self.slide("curse-of-dimensionality", "The curse of dimensionality",
                   book_section="s-the-curse-of-dimensionality")
        tab = kit.table(
            [[r"$n$", "4", "19", "67", "768", "10,730", "841,566"]],
            header=[r"$d$", "1", "2", "3", "5", "7", "10"],
            align="r", size=th.SIZE_SMALL,
        )
        ds = [1, 2, 3, 5, 7, 10]
        ns = [4, 19, 67, 768, 10730, 841566]
        ax = kit.axes([0, 10, 2], [0, 6, 2], width=5.6, height=3.0, x_numbers=[2, 4, 6, 8, 10], show_y_axis=False,
                      x_label=r"d")
        pts = [ax.c2p(d, np.log10(n)) for d, n in zip(ds, ns)]
        line = VMobject(color=self.color, stroke_width=th.STROKE_CURVE).set_points_as_corners(pts)
        dots = VGroup(*[Dot(p, radius=0.08, color=self.color) for p in pts])
        ylab = kit.label("log₁₀ n", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, 6), UP, buff=0.15)
        ylab.align_to(ax.c2p(0, 0), LEFT)
        plot = VGroup(ax, line, dots, ylab)
        txt = VGroup(
            kit.prose(r"A window of side $h$ holds a fraction $h^d$ of the data: variance of order "
                      r"$1/(nh^d)$, bias still $h^2$.", size=th.SIZE_SMALL, width=6.4),
            kit.formula(r"h \asymp n^{-1/(d+4)}, \qquad \operatorname{MISE} \asymp n^{-4/(d+4)}",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"Escape only through structure: an additive model $\alpha + \sum_j m_j(x_j)$ is "
                      r"estimated at rate $n^{-4/5}$ whatever $d$ is.", size=th.SIZE_SMALL, color=self.color,
                      width=6.4),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        top = VGroup(plot, txt).arrange(RIGHT, buff=0.5)
        cap = kit.prose(r"Sample size for relative mean squared error at the origin below $0.1$ "
                        r"(standard normal, Gaussian kernel):", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        col = VGroup(top, cap, tab).arrange(DOWN, buff=0.3)
        self.place(col)
        with self.narrate(
            "In d dimensions, a window with side h in every coordinate holds only a fraction h to the d of the data. "
            "The bias stays of order h squared, but the variance grows to order one over n h to the d. "
            "Balancing gives a bandwidth of order n to the minus one over d plus four, and an error of order n to the minus four over d plus four. "
            "To bring the relative error at the origin below 0.1 for a normal density, you need 4 observations in one dimension. "
            "You need 768 in five dimensions, and about 842 thousand in ten. "
            "The only escape is structure: an additive model is estimated at the one dimensional rate, whatever the dimension."
        ) as t:
            self.play(FadeIn(txt[0]), run_time=0.8)
            t.wait_until("The bias stays")
            self.play(Write(txt[1]), run_time=1.6)
            t.wait_until("Balancing gives")
            self.play(FadeIn(cap), Create(ax), run_time=0.8)
            t.wait_until("To bring the relative")
            self.play(FadeIn(tab), FadeIn(ylab), Create(line), FadeIn(dots), run_time=2.4)
            t.wait_until("The only escape")
            self.play(FadeIn(txt[2]), run_time=0.8)

    def minimax(self):
        self.slide("minimax-rate", "No estimator beats this rate", book_section="s-minimax-lower-bounds-over-h-lder-classes")
        thm = kit.callout(
            "theorem",
            VGroup(
                kit.prose(r"Over the Hölder class $\Sigma(\beta, L)$ on $[0,1]^d$, with Gaussian regression noise "
                          r"or density estimation:", size=th.SIZE_SMALL, width=11.6),
                kit.formula(r"\inf_{\hat m}\sup_{m\in\Sigma(\beta,L)}\mathbb{E}\{\hat m(x_0) - m(x_0)\}^2"
                            r"\asymp n^{-2\beta/(2\beta+d)}", size=th.SIZE_MATH_SMALL, color=self.color),
            ).arrange(DOWN, buff=0.25),
            self.tier, title="Theorem (Stone; Ibragimov and Has'minskii)", width=12.6,
        )
        ax = kit.axes([-1.5, 1.5, 1], [-0.4, 1.2, 0.5], width=4.8, height=2.4, show_y_axis=False)
        bump = ax.plot(lambda v: float(np.exp(-1 / (1 - v * v)) / np.exp(-1) if abs(v) < 1 else 0.0),
                       x_range=[-1.5, 1.5, 0.01], color=th.BAD, stroke_width=th.STROKE_CURVE)
        base = ax.plot(lambda v: 0.0, x_range=[-1.5, 1.5, 0.05], color=self.color, stroke_width=th.STROKE_CURVE)
        lab0 = kit.math_label(r"m_0 = 0", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(-1.5, 0), UP,
                                                                                         buff=0.15).shift(RIGHT * 0.5)
        lab1 = kit.math_label(r"m_1 = Lh^{\beta}\varphi((x - x_0)/h)", size=th.SIZE_LABEL, color=th.BAD)
        lab1.next_to(ax, DOWN, buff=0.15)
        pic = VGroup(ax, base, bump, lab0, lab1)
        steps = VGroup(
            kit.prose(r"Values at $x_0$ differ by $2\delta = Lh^\beta\varphi(0)$.", size=th.SIZE_SMALL, width=6.6),
            kit.prose(r"Divergence between the data laws: $K \asymp nh^{2\beta+d}$.", size=th.SIZE_SMALL, width=6.6),
            kit.formula(r"\max_{j}\mathbb{E}_j\{\hat m(x_0) - m_j(x_0)\}^2 \ge \delta^2\cdot\tfrac14 e^{-K}",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"Take $h = n^{-1/(2\beta+d)}$: $K$ stays bounded, $\delta^2 \asymp n^{-2\beta/(2\beta+d)}$.",
                      size=th.SIZE_SMALL, color=self.color, width=6.6),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        row = VGroup(pic, steps).arrange(RIGHT, buff=0.4)
        col = VGroup(thm, row).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Is n to the minus four fifths the best anyone can do? "
            "With Gaussian noise, or for densities, the minimax risk over a Hölder class of smoothness beta on the unit cube is of order n to the minus 2 beta over 2 beta plus d. "
            "A kernel of the right order attains it. "
            "For beta equal to 2 and d equal to 1, the rate is n to the minus four fifths. "
            "The lower bound reduces estimation to testing, by Le Cam's two point method. "
            "Compare the zero function with a bump of width h and height L h to the beta. "
            "The bump stays inside the class, and the two values at x zero differ by order h to the beta. "
            "The divergence between the two data distributions is of order n h to the 2 beta plus d. "
            "Any estimator defines a test, so the worst error is at least delta squared times a quarter times e to the minus K. "
            "Choose h as n to the minus one over 2 beta plus d, and K stays bounded while delta squared has the minimax order."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)
            t.wait_until("The lower bound reduces")
            self.play(Create(ax), Create(base), FadeIn(lab0), run_time=0.8)
            t.wait_until("Compare the zero")
            self.play(Create(bump), FadeIn(lab1), run_time=1.2)
            t.wait_until("The bump stays")
            self.play(FadeIn(steps[0]), run_time=0.7)
            t.wait_until("The divergence between")
            self.play(FadeIn(steps[1]), run_time=0.7)
            t.wait_until("Any estimator defines")
            self.play(Write(steps[2]), run_time=1.4)
            t.wait_until("Choose h as")
            self.play(FadeIn(steps[3]), run_time=0.8)

    def conditions(self):
        self.slide("conditions-bite", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        cards = VGroup(
            kit.callout("warning",
                        r"The $h^2$ bias needs $f''$. For the Laplace density, the bias at 0 is "
                        r"$-h/\sqrt{2\pi} + O(h^2)$, and the pointwise rate drops to $n^{-2/3}$.",
                        self.tier, title="A kink costs a power of h", width=6.1, size=th.SIZE_LABEL + 2),
            kit.callout("warning",
                        r"On $[0,\infty)$ with $f(0) > 0$, a symmetric kernel puts half its mass below zero and "
                        r"$\mathbb{E}\hat f_h(0) \to f(0)/2$. Reflection or boundary kernels fix it.",
                        self.tier, title="Boundaries break the estimate", width=6.1, size=th.SIZE_LABEL + 2),
            kit.callout("warning",
                        r"A kernel with vanishing second moment gives $O(h^4)$ bias for four derivatives, "
                        r"but takes negative values, so $\hat f_h$ can be negative.",
                        self.tier, title="Higher-order kernels", width=6.1, size=th.SIZE_LABEL + 2),
            kit.callout("warning",
                        r"The $n^{-4/5}$ rate is the worst case over $\Sigma(2,L)$. A bandwidth tuned for "
                        r"$\beta = 2$ is suboptimal for smoother truths, and you rarely know $\beta$.",
                        self.tier, title="A class, not your function", width=6.1, size=th.SIZE_LABEL + 2),
        )
        grid = VGroup(VGroup(cards[0], cards[1]).arrange(RIGHT, buff=0.3, aligned_edge=UP),
                      VGroup(cards[2], cards[3]).arrange(RIGHT, buff=0.3, aligned_edge=UP)).arrange(DOWN, buff=0.3)
        self.place(grid)
        with self.narrate(
            "A kink costs a power of h. "
            "For the Laplace density the bias at zero is of order h, not h squared, so the pointwise rate drops to n to the minus two thirds. "
            "Boundaries break the estimate: on the half line with positive density at zero, a symmetric kernel puts half its mass below zero, so the estimate converges to half the truth. "
            "Higher order kernels cut the bias to order h to the fourth, but take negative values, so the estimate itself can be negative. "
            "And the minimax rate describes a class, not your function: a bandwidth tuned for beta equal to 2 is suboptimal when the truth is smoother, and you rarely know beta."
        ) as t:
            self.play(FadeIn(cards[0], shift=UP * 0.1), run_time=0.9)
            t.wait_until("Boundaries break")
            self.play(FadeIn(cards[1], shift=UP * 0.1), run_time=0.9)
            t.wait_until("Higher order kernels")
            self.play(FadeIn(cards[2], shift=UP * 0.1), run_time=0.9)
            t.wait_until("And the minimax rate")
            self.play(FadeIn(cards[3], shift=UP * 0.1), run_time=0.9)
