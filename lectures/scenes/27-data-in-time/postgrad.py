"""Chapter 27, postgraduate tier: stationary processes as theorems.

Teaches from content/chapters/27-data-in-time/postgrad.md. The tier has no
worked example; the scene illustrates each result with a seeded simulation
or an exact calculation (numpy and scipy):

- AR(1) spectral density f(lambda) = sigma^2 / (2 pi |1 - phi e^{i lambda}|^2),
  drawn for phi from 0.3 to 0.9 with sigma^2 = 1.
- Long-run variance of the undergraduate AR(1) (phi = 0.6, sigma_eps^2 = 4):
  gamma_0 = 6.25, gamma_k = 6.25 (0.6)^k, so sigma_LR^2 = 6.25 (1 + 2 x 1.5)
  = 25. Simulation (seed 2721): 4000 series of n = 400 give
  var(sqrt(n) Xbar) = 24.95.
- Newey-West versus plain truncation (seed 2722, one AR(1) series of
  n = 400): truncated sums 25.4 at L = 5, 1.9 at L = 40, minimum -13.0 at
  L = 179, and exactly 0 at L = n - 1; Newey-West 19.5 at L = 5, 22.2 at
  L = 10, 16.5 at L = 40, and positive throughout.
- Dickey-Fuller (seed 2723): 5000 random walks of n = 200, regression of
  the difference on the lagged level without a constant; the 5% quantile of
  the t-statistic is -1.95 against -1.645 for N(0, 1), and the normal
  cut-off rejects 9.9% of the time.
- SPRT for N(0, 1) against N(1, 1) with alpha = 0.05, beta = 0.10:
  A = 0.9 / 0.05 = 18 (log 2.89), B = 0.1 / 0.95 = 0.105 (log -2.25).
  Simulation (seed 2724, 20000 runs each): mean sample size 5.6 under H0
  and 6.5 under H1, attained error rates 0.030 and 0.056. The best
  fixed-sample test needs n = (1.645 + 1.282)^2 = 8.56, so 9.
- CUSUM (seed 2725): N(0, 1) data with the mean raised by 1 from t = 51;
  k = 0.5, h = 5; S_n first exceeds h at t = 64. The only point beyond 3
  standard deviations is at t = 71.
- Ergodic and cointegration slides are seeded illustrations; regimes at
  +2 and -2 for the non-ergodic mixture.
"""

from manim import *
from scipy import signal, stats

import kit
from kit import theme as th

SAY = [("AR(1)", "A R one"), ("MA(1)", "M A one"), ("ARFIMA", "ar-fima"), ("CUSUM", "cue-sum"),
       ("SPRT", "S P R T"), ("L²", "L two"), ("ε", "epsilon"), ("ψ", "sigh"), ("γ", "gamma"), ("ρ", "rho"),
       ("Λ", "lambda")]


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


def stems(ax, values, col, width=0.32, start=0, opacity=0.6):
    group = VGroup()
    for k, v in enumerate(values, start=start):
        p0, p1 = ax.c2p(k - width / 2, 0), ax.c2p(k + width / 2, v)
        rect = Rectangle(width=abs(p1[0] - p0[0]), height=max(abs(p1[1] - p0[1]), 1e-3), fill_color=col,
                         fill_opacity=opacity, stroke_width=0)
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
            narration="Data in time, as theorems. What changes when the observations arrive in order?"
        )
        self.hilbert()
        self.herglotz()
        self.wold()
        self.ergodic()
        self.long_run()
        self.newey_west()
        self.unit_root()
        self.cointegration()
        self.sprt()
        self.sprt_efficiency()
        self.cusum()
        self.where_bite()
        self.closing_slide(
            [
                r"Stationary processes live in $L^2$; prediction is projection.",
                r"Wold: every purely non-deterministic process is $\sum_j \psi_j \varepsilon_{t-j}$.",
                r"Ergodicity gives the LLN; mixing gives a CLT with $\sigma_{LR}^2$.",
                r"Unit roots need Dickey-Fuller limits; SPRT and CUSUM test as data arrive.",
            ],
            narration=(
                "Here is what to keep. A weakly stationary process is a curve in L², and prediction is "
                "projection. "
                "Wold's theorem writes every purely non-deterministic stationary process as a linear filter of "
                "white-noise prediction errors. "
                "Ergodicity replaces independence in the law of large numbers, and mixing gives a central limit "
                "theorem whose variance is the long-run variance. "
                "At a unit root the limits become functionals of Brownian motion. "
                "And the SPRT and CUSUM test while the data keep arriving. "
                "The next chapter asks where all of these ideas went once machines took over the estimating."
            ),
            stepping_up=(
                "The research tier drops the fixed alternative: anytime-valid tests whose error guarantee holds "
                "however often you look, and predictions trusted under drift."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def hilbert(self):
        self.slide("hilbert", "Stationary processes in L²", book_section="s-stationary-processes-in-l-2-the-"
                   "spectral-representation-and-the-wold-decomposition")
        o = np.array([-4.6, -1.9, 0])
        u = np.array([3.6, 0.0, 0])
        v = np.array([1.5, 1.1, 0])
        plane = Polygon(o, o + u, o + u + v, o + v, fill_color=self.colors[2], fill_opacity=0.12,
                        stroke_color=self.colors[2], stroke_width=2)
        plane_tag = kit.prose(r"closed span of $\{X_s : s < t\}$", size=th.SIZE_LABEL, color=self.colors[2],
                              width=None)
        plane_tag.next_to(o + u, DOWN, buff=0.15).align_to(o + u, RIGHT)
        proj = o + 0.62 * u + 0.55 * v
        tip = proj + np.array([0, 2.6, 0])
        xvec = Arrow(o, tip, buff=0, color=th.INK, stroke_width=5, max_tip_length_to_length_ratio=0.07)
        pvec = Arrow(o, proj, buff=0, color=self.color, stroke_width=5, max_tip_length_to_length_ratio=0.12)
        evec = Arrow(proj, tip, buff=0, color=self.colors[1], stroke_width=5, max_tip_length_to_length_ratio=0.12)
        corner = RightAngle(Line(proj, proj + np.array([-1, -0.25, 0])), Line(proj, tip), length=0.22,
                            color=th.INK_3, quadrant=(1, 1))
        l_x = kit.math_label(r"X_t", size=th.SIZE_BODY, color=th.INK).next_to(tip, UP, buff=0.1)
        l_p = kit.math_label(r"\hat X_t", size=th.SIZE_SMALL, color=self.color).next_to(o + 0.35 * (proj - o), UP,
                                                                                       buff=0.15)
        l_e = kit.math_label(r"\varepsilon_t = X_t - \hat X_t", size=th.SIZE_SMALL, color=self.colors[1])
        l_e.next_to(proj + np.array([0, 1.3, 0]), RIGHT, buff=0.15)
        pic = VGroup(plane, plane_tag, xvec, pvec, evec, corner, l_x, l_p, l_e)
        f1 = kit.formula(r"\langle X, Y \rangle = \mathbb{E}[XY]", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\gamma_k = \langle X_t - \mu,\ X_{t+k} - \mu \rangle", size=th.SIZE_MATH_SMALL,
                         color=self.color)
        n1 = kit.prose(r"Weakly stationary: a curve in $L^2(\Omega, \mathcal F, P)$ whose inner products depend only "
                       r"on the lag.", size=th.SIZE_SMALL, width=5.2)
        n2 = kit.prose(r"The best linear predictor is a projection, and its error is orthogonal to the past.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=5.2)
        right = VGroup(f1, f2, n1, n2).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(pic, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Work in the Hilbert space of random variables with finite second moment, with inner product the "
            "expectation of the product. "
            "A weakly stationary process is a curve in this space whose autocovariance, an inner product, "
            "depends only on the lag. "
            "The geometry is what makes prediction a calculation. "
            "Project the value at time t onto the closed linear span of its own past. "
            "The projection is the best linear predictor, and what is left over, the one-step prediction error, "
            "is orthogonal to everything in the past."
        ) as t:
            self.play(Write(f1), run_time=1.0)
            t.wait_until("A weakly stationary")
            self.play(Write(f2), FadeIn(n1), run_time=1.2)
            t.wait_until("Project the value")
            self.play(Create(plane), FadeIn(plane_tag), GrowArrow(xvec), FadeIn(l_x), run_time=1.4)
            t.wait_until("The projection is")
            self.play(GrowArrow(pvec), FadeIn(l_p), run_time=0.8)
            self.play(GrowArrow(evec), Create(corner), FadeIn(l_e), FadeIn(n2), run_time=1.0)

    def herglotz(self):
        self.slide("herglotz", "Covariances as frequencies", book_section="s-stationary-processes-in-l-2-the-"
                   "spectral-representation-and-the-wold-decomposition")
        f1 = kit.formula(r"\gamma_k = \int_{-\pi}^{\pi} e^{ik\lambda}\, dF(\lambda)", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\gamma_0 = \int_{-\pi}^{\pi} f(\lambda)\, d\lambda", size=th.SIZE_MATH_SMALL)
        f3 = kit.formula(r"f(\lambda) = \frac{\sigma_\varepsilon^2}{2\pi\,|1 - \phi e^{i\lambda}|^2}",
                         size=th.SIZE_MATH_SMALL, color=self.color)
        n1 = kit.prose(r"\textbf{Herglotz}: $F$ unique, non-decreasing, bounded on $[-\pi, \pi]$.",
                       size=th.SIZE_SMALL, width=5.0)
        left = VGroup(n1, f1, f2, f3).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        ax = kit.axes([-np.pi, np.pi, np.pi / 2], [0, 1.7, 0.5], width=6.0, height=3.2, show_y_axis=False)
        ticks = VGroup(*[kit.math_label(s, size=th.SIZE_LABEL).next_to(ax.c2p(v, 0), DOWN, buff=0.12)
                         for v, s in [(-np.pi, r"-\pi"), (0, "0"), (np.pi, r"\pi")]])
        phi = ValueTracker(0.3)

        def dens():
            p = phi.get_value()
            return kit.density(ax, lambda l: min(1 / (2 * np.pi * abs(1 - p * np.exp(1j * l)) ** 2), 1.65),
                               color=self.color, fill_opacity=0.15)

        live = always_redraw(dens)
        tag = always_redraw(lambda: kit.math_label(rf"\phi = {phi.get_value():.1f}", size=th.SIZE_BODY,
                                                   color=self.color).move_to(ax.c2p(2.0, 1.35)))
        plot = VGroup(ax, ticks)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.55)
        cap = kit.prose(r"A persistent AR(1) puts its variance near frequency 0: it looks like a slow trend.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=12.2)
        col = VGroup(row, cap).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Herglotz's theorem says every autocovariance function of a weakly stationary process is an integral "
            "of complex exponentials against a unique, non-decreasing, bounded function F: the spectral "
            "distribution. "
            "When F has a density, the spectral density splits the variance across frequencies. "
            "For the AR(1), the density has this closed form. "
            "As φ grows towards 1, the density piles up near frequency zero. "
            "That is the frequency-domain statement that a persistent AR(1) looks like a slow trend."
        ) as t:
            self.play(FadeIn(n1), Write(f1), run_time=1.2)
            t.wait_until("When F has")
            self.play(Write(f2), run_time=1.0)
            t.wait_until("For the AR(1)")
            self.play(Write(f3), Create(ax), FadeIn(ticks), run_time=1.2)
            self.add(live, tag)
            self.play(FadeIn(live), FadeIn(tag), run_time=0.6)
            t.wait_until("As φ grows")
            self.play(phi.animate.set_value(0.9), run_time=3.0)
            t.wait_until("That is the frequency")
            self.play(FadeIn(cap), run_time=0.8)

    def wold(self):
        self.slide("wold", "Wold's decomposition", book_section="s-stationary-processes-in-l-2-the-spectral-"
                   "representation-and-the-wold-decomposition")
        f = kit.formula(r"X_t = \sum_{j=0}^{\infty}\psi_j \varepsilon_{t-j} + V_t, \qquad "
                        r"\sum_{j=0}^{\infty}\psi_j^2 < \infty")
        items = kit.bullets(
            [r"$\varepsilon_t$: white noise, the one-step prediction errors from the best linear predictor.",
             r"$V_t$: deterministic, perfectly predictable from the past. Purely non-deterministic means "
             r"$V_t \equiv 0$.",
             r"Proof: project $X_t$ onto the span of its past, call the residual $\varepsilon_t$, iterate."],
            size=th.SIZE_SMALL, width=6.0, buff=0.3,
        )
        kmax = 9
        ax1 = kit.axes([-0.6, kmax + 0.6, 1], [0, 1.05, 0.5], width=4.6, height=1.6, x_numbers=[0, 3, 6, 9],
                       x_label="j")
        ax2 = kit.axes([-0.6, kmax + 0.6, 1], [0, 1.05, 0.5], width=4.6, height=1.6, x_numbers=[0, 3, 6, 9],
                       x_label="j")
        w_ar = stems(ax1, [0.7 ** j for j in range(kmax + 1)], self.color)
        w_ma = stems(ax2, [1.0, 0.6] + [0.0] * (kmax - 1), self.colors[1])
        t1 = kit.math_label(r"\text{AR(1)}: \psi_j = \phi^j", size=th.SIZE_LABEL, color=self.color)
        t2 = kit.math_label(r"\text{MA(1)}: \psi_0 = 1,\ \psi_1 = \theta", size=th.SIZE_LABEL, color=self.colors[1])
        g1 = VGroup(t1, VGroup(ax1, w_ar)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        g2 = VGroup(t2, VGroup(ax2, w_ma)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        weights = VGroup(g1, g2).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        lower = VGroup(items, weights).arrange(RIGHT, buff=0.6)
        col = VGroup(f, lower).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Wold's theorem says that every weakly stationary process with a positive one-step prediction error "
            "variance is a square-summable linear filter of white noise, plus a deterministic part. "
            "The shocks ε are not arbitrary: they are the one-step prediction errors from the best linear "
            "predictor. "
            "V is perfectly predictable from the process's own past, and the process is purely non-deterministic "
            "exactly when V is zero. "
            "The proof projects onto the past, calls the residual a shock, and iterates. "
            "So an AR(1), with weights φ to the j, and an MA(1), with two weights, are truncations of one "
            "representation, not arbitrary modelling choices."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("The shocks ε")
            self.play(FadeIn(items[0], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("V is perfectly")
            self.play(FadeIn(items[1], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("The proof projects")
            self.play(FadeIn(items[2], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("So an AR(1)")
            self.play(FadeIn(t1), Create(ax1), LaggedStart(*[GrowFromEdge(b, DOWN) for b in w_ar], lag_ratio=0.1),
                      run_time=1.3)
            self.play(FadeIn(t2), Create(ax2), LaggedStart(*[GrowFromEdge(b, DOWN) for b in w_ma], lag_ratio=0.1),
                      run_time=1.0)

    def ergodic(self):
        self.slide("ergodic", "Ergodicity replaces independence",
                   book_section="s-ergodic-theorems-replacing-the-law-of-large-numbers")
        n = 600
        r = kit.rng(2726)
        t_ = np.arange(1, n + 1)
        ax1 = kit.axes([0, n, 100], [-3.5, 3.5, 1], width=5.2, height=3.0, x_numbers=[0, 300, 600],
                       y_numbers=[-2, 0, 2])
        ax2 = kit.axes([0, n, 100], [-3.5, 3.5, 1], width=5.2, height=3.0, x_numbers=[0, 300, 600],
                       y_numbers=[-2, 0, 2])
        paths1, paths2 = VGroup(), VGroup()
        for i in range(5):
            x = ar1(r, n, 0.6, sd=1.0)
            paths1.add(polyline(ax1, t_, np.clip(np.cumsum(x) / t_, -3.4, 3.4), self.color, width=2.2))
            regime = 2.0 if r.random() < 0.5 else -2.0
            y = regime + ar1(r, n, 0.6, sd=1.0)
            paths2.add(polyline(ax2, t_, np.clip(np.cumsum(y) / t_, -3.4, 3.4), self.colors[1], width=2.2))
        t1 = kit.label("Ergodic AR(1): every path to μ = 0", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        t2 = kit.label("Regime drawn once, ±2: not ergodic", size=th.SIZE_LABEL, color=self.colors[1],
                       weight=SEMIBOLD)
        cap = kit.math_label(r"\text{running mean } \bar X_n", size=th.SIZE_LABEL, color=th.INK_3)
        g1 = VGroup(t1, VGroup(ax1, paths1)).arrange(DOWN, buff=0.2)
        g2 = VGroup(t2, VGroup(ax2, paths2)).arrange(DOWN, buff=0.2)
        plots = VGroup(g1, g2).arrange(RIGHT, buff=0.7)
        f = kit.formula(r"\bar X_n \xrightarrow{a.s.} \mathbb{E}[X_0]", size=th.SIZE_MATH_SMALL, color=self.color)
        txt = kit.prose(r"\textbf{Birkhoff}: for a stationary ergodic process with $\mathbb{E}|X_t| < \infty$. "
                        r"Ergodic: every shift-invariant event has probability 0 or 1.", size=th.SIZE_SMALL,
                        width=8.0)
        top = VGroup(f, txt).arrange(RIGHT, buff=0.6)
        col = VGroup(top, plots, cap).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Independence is what gave the ordinary law of large numbers. "
            "A dependent process needs a different argument, because one realisation might never explore all "
            "the behaviour the process is capable of. "
            "A stationary process is ergodic when every event invariant under the time shift has probability "
            "zero or one. "
            "Birkhoff's theorem then says the time average converges almost surely to the mean. "
            "Here are five running means from an ergodic AR(1): every one settles on zero. "
            "Now let a regime, plus 2 or minus 2, be drawn once and never revisited. "
            "The process is still stationary, but each running mean converges to its own regime: a random limit, "
            "not a constant."
        ) as t:
            t.wait_until("A stationary process is ergodic")
            self.play(FadeIn(txt), run_time=0.8)
            t.wait_until("Birkhoff's theorem")
            self.play(Write(f), run_time=1.0)
            t.wait_until("Here are five")
            self.play(FadeIn(t1), Create(ax1), FadeIn(cap), LaggedStart(*[Create(p) for p in paths1], lag_ratio=0.2),
                      run_time=2.2)
            t.wait_until("Now let a regime")
            self.play(FadeIn(t2), Create(ax2), LaggedStart(*[Create(p) for p in paths2], lag_ratio=0.2),
                      run_time=2.2)

    def long_run(self):
        self.slide("long-run", "Mixing, a CLT, and the long-run variance",
                   book_section="s-mixing-the-central-limit-theorem-and-the-long-run-variance")
        r = kit.rng(2721)
        n = 400
        z = np.array([np.sqrt(n) * ar1(r, n, 0.6).mean() for _ in range(4000)])
        f = kit.formula(r"\sqrt{n}(\bar X_n - \mu) \xrightarrow{d} N(0, \sigma_{LR}^2), \qquad "
                        r"\sigma_{LR}^2 = \gamma_0 + 2\sum_{k=1}^{\infty}\gamma_k", size=th.SIZE_MATH_SMALL)
        mix = kit.prose(r"Needs $\alpha$-mixing coefficients $\alpha(k) \to 0$, summable, and a moment condition: "
                        r"dependence must decay, not merely average out.", size=th.SIZE_SMALL, width=5.2)
        calc = kit.formula(r"\sigma_{LR}^2 = 6.25\,(1 + 2 \times 1.5) = 25", size=th.SIZE_MATH_SMALL,
                           color=self.color)
        calc_note = kit.prose(r"For the undergraduate AR(1): $\phi = 0.6$, $\gamma_0 = 6.25$.", size=th.SIZE_LABEL,
                              color=th.INK_3, width=5.2)
        left = VGroup(mix, calc_note, calc).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        ax = kit.axes([-18, 18, 6], [0, 0.17, 0.05], width=6.0, height=3.2, show_y_axis=False,
                      x_numbers=[-18, -12, -6, 0, 6, 12, 18])
        edges = np.arange(-18, 18.01, 1.5)
        counts, _ = np.histogram(z, bins=edges)
        hist = kit.bars(ax, edges, counts / (len(z) * 1.5), color=self.color, fill_opacity=0.3)
        wrong = kit.density(ax, lambda v: stats.norm.pdf(v, 0, 2.5), color=th.BAD, fill_opacity=0)
        right_ = kit.density(ax, lambda v: stats.norm.pdf(v, 0, 5.0), color=self.color, fill_opacity=0)
        key = kit.legend([(r"N(0, \gamma_0) = N(0, 6.25)", th.BAD), (r"N(0, \sigma_{LR}^2) = N(0, 25)", self.color)])
        key.next_to(ax, UP, buff=0.05).align_to(ax, RIGHT)
        sim = kit.prose(rf"4000 series, $n = 400$: variance of $\sqrt{{n}}\,\bar X_n$ is {z.var():.1f}.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        sim.next_to(ax, DOWN, buff=0.5).align_to(ax, LEFT)
        plot = VGroup(ax, hist, wrong, right_, key, sim)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.6)
        col = VGroup(f, row).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Ergodicity is enough for a law of large numbers, but a central limit theorem needs the dependence "
            "to decay. "
            "Under summable alpha-mixing coefficients and a moment condition, root n times the error of the mean "
            "is asymptotically normal. "
            "Its variance is the long-run variance: γ 0 plus twice the sum of every autocovariance. "
            "It is the quantity the undergraduate inflation factor was approximating. "
            "For that tier's AR(1), it is 6.25 times 4, which is 25, four times the marginal variance. "
            "Four thousand simulated series agree: the scaled means spread like a normal with variance 25, not "
            "6.25."
        ) as t:
            self.play(FadeIn(mix), run_time=0.8)
            t.wait_until("Under summable")
            self.play(Write(f), run_time=1.6)
            t.wait_until("For that tier")
            self.play(FadeIn(calc_note), Write(calc), run_time=1.0)
            t.wait_until("Four thousand")
            self.play(Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.6)
            self.play(Create(wrong.curve), Create(right_.curve), FadeIn(key), FadeIn(sim), run_time=1.2)

    def newey_west(self):
        self.slide("newey-west", "Estimating the long-run variance",
                   book_section="s-mixing-the-central-limit-theorem-and-the-long-run-variance")
        r = kit.rng(2722)
        n = 400
        x = ar1(r, n, 0.6)
        xc = x - x.mean()
        g = np.array([np.sum(xc[: n - k] * xc[k:]) / n for k in range(n)])
        Ls = np.arange(1, 251)
        trunc = np.array([g[0] + 2 * g[1:L + 1].sum() for L in Ls])
        nw = np.array([g[0] + 2 * np.sum((1 - np.arange(1, L + 1) / (L + 1)) * g[1:L + 1]) for L in Ls])
        f = kit.formula(r"\hat\sigma_{LR}^2 = \hat\gamma_0 + 2\sum_{k=1}^{L}\left(1 - \frac{k}{L+1}\right)"
                        r"\hat\gamma_k", size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 250, 50], [-20, 35, 10], width=7.0, height=3.8, x_numbers=[0, 50, 100, 150, 200, 250],
                      y_numbers=[-20, -10, 0, 10, 20, 30], x_label="L")
        zero = DashedLine(ax.c2p(0, 0), ax.c2p(250, 0), color=th.INK_4, stroke_width=2)
        target = DashedLine(ax.c2p(0, 25), ax.c2p(250, 25), color=th.INK_4, stroke_width=2)
        target_tag = kit.math_label(r"\sigma_{LR}^2 = 25", size=th.SIZE_LABEL, color=th.INK_3)
        target_tag.next_to(ax.c2p(250, 25), UP, buff=0.08).align_to(ax.c2p(250, 0), RIGHT)
        l_tr = polyline(ax, Ls, trunc, th.BAD, width=2.5)
        l_nw = polyline(ax, Ls, nw, self.color, width=3.5)
        key = kit.legend([(r"\text{plain truncation}", th.BAD), (r"\text{Newey-West}", self.color)])
        key.move_to(ax.c2p(185, -12))
        plot = VGroup(ax, zero, target, target_tag, l_tr, l_nw, key)
        n1 = kit.prose(rf"One series, $n = 400$. Truncation reaches {trunc.min():.0f} at $L = "
                       rf"{Ls[np.argmin(trunc)]}$: a negative variance.", size=th.SIZE_SMALL, color=th.BAD,
                       width=4.6)
        n2 = kit.prose(r"Bartlett weights keep the estimate non-negative. Consistent when $L \to \infty$ with "
                       r"$L/n \to 0$.", size=th.SIZE_SMALL, color=self.color, width=4.6)
        n3 = kit.prose(r"Small $L$ leaves autocorrelation out; large $L$ adds noise.", size=th.SIZE_SMALL,
                       color=th.INK_3, width=4.6)
        right = VGroup(n1, n2, n3).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        col = VGroup(f, row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Estimating the long-run variance is not a matter of plugging in sample autocovariances up to some "
            "cutoff. "
            "Here is one simulated series, with the plain truncated sum computed at every cutoff L. "
            "Including too many noisy high-lag terms sends it wandering, and here it even goes negative: a "
            "negative estimate of a variance. "
            "The Newey-West estimator downweights higher lags smoothly, with the Bartlett kernel, and is "
            "guaranteed non-negative. "
            "Its bandwidth must grow with n, but more slowly than n. "
            "There is no universally safe value: too small leaves autocorrelation out, and too large adds noise."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("Here is one")
            self.play(Create(ax), Create(zero), Create(target), FadeIn(target_tag), run_time=1.0)
            self.play(Create(l_tr), FadeIn(key[0]), run_time=1.8)
            t.wait_until("Including too many")
            self.play(FadeIn(n1), run_time=0.7)
            t.wait_until("The Newey-West")
            self.play(Create(l_nw), FadeIn(key[1]), FadeIn(n2), run_time=1.6)
            t.wait_until("There is no")
            self.play(FadeIn(n3), run_time=0.7)

    def unit_root(self):
        self.slide("unit-root", "At φ = 1, the limit changes",
                   book_section="s-unit-roots-cointegration-and-non-standard-limits")
        r = kit.rng(2723)
        n = 200
        ts = []
        for _ in range(5000):
            y = np.cumsum(r.normal(size=n + 1))
            dy, yl = np.diff(y), y[:-1]
            rho = (yl @ dy) / (yl @ yl)
            res = dy - rho * yl
            se = np.sqrt((res @ res) / (n - 1) / (yl @ yl))
            ts.append(rho / se)
        ts = np.array(ts)
        q05 = np.quantile(ts, 0.05)
        rej = np.mean(ts < -1.645)
        ax = kit.axes([-4.5, 3.5, 1], [0, 0.6, 0.1], width=7.6, height=3.6, show_y_axis=False,
                      x_numbers=[-4, -3, -2, -1, 0, 1, 2, 3])
        edges = np.arange(-4.5, 3.51, 0.25)
        counts, _ = np.histogram(ts, bins=edges)
        hist = kit.bars(ax, edges, counts / (len(ts) * 0.25), color=self.color, fill_opacity=0.3)
        norm = kit.density(ax, stats.norm.pdf, color=th.INK_3, fill_opacity=0)
        q_line = kit.vline(ax, q05, 0.5, color=self.color)
        z_line = kit.vline(ax, -1.645, 0.5, color=th.INK_3)
        q_tag = kit.math_label(rf"{q05:.2f}", size=th.SIZE_LABEL, color=self.color).next_to(
            ax.c2p(q05, 0.5), UP + LEFT, buff=0.06)
        z_tag = kit.math_label(r"-1.645", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            ax.c2p(-1.645, 0.5), UP + RIGHT, buff=0.06)
        key = kit.legend([(r"t\text{-statistic under } \phi = 1", self.color), (r"N(0,1)", th.INK_3)])
        key.move_to(ax.c2p(2.2, 0.5))
        plot = VGroup(ax, hist, norm, q_line, z_line, q_tag, z_tag, key)
        f = kit.formula(r"\Delta X_t = (\phi - 1) X_{t-1} + \varepsilon_t", size=th.SIZE_MATH_SMALL)
        n1 = kit.prose(r"Under $\phi = 1$ the statistic converges to a functional of a \textbf{Wiener process}: "
                       r"Dickey and Fuller.", size=th.SIZE_SMALL, width=4.6)
        n2 = kit.prose(rf"5000 random walks, $n = 200$: the 5\% point is {q05:.2f}. The normal cut-off rejects "
                       rf"{100 * rej:.0f}\% of the time.", size=th.SIZE_SMALL, color=self.color, width=4.6)
        right = VGroup(f, n1, n2).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Testing whether φ equals exactly 1 cannot use the ordinary t-distribution. "
            "At φ equal to 1 the process is a random walk, its variance grows with time, and the central limit "
            "theorem does not apply. "
            "Dickey and Fuller showed that the least-squares estimator and its t-statistic converge instead to "
            "functionals of a Wiener process. "
            "Simulate five thousand random walks and compute the statistic for each. "
            f"The distribution sits to the left of the normal, and its 5 percent point is about {q05:.2f}, "
            "not minus 1.645. "
            f"Using the normal table would reject a true unit root about {100 * rej:.0f} percent of the time."
        ) as t:
            self.play(Write(f), run_time=1.0)
            t.wait_until("Dickey and Fuller")
            self.play(FadeIn(n1), run_time=0.8)
            t.wait_until("Simulate five")
            self.play(Create(ax), Create(norm.curve), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.02), FadeIn(key), run_time=1.8)
            t.wait_until("The distribution sits")
            self.play(Create(q_line), Create(z_line), FadeIn(q_tag), FadeIn(z_tag), run_time=0.9)
            t.wait_until("Using the normal")
            self.play(FadeIn(n2), run_time=0.8)

    def cointegration(self):
        self.slide("cointegration", "Cointegration", book_section="s-unit-roots-cointegration-and-non-standard-limits")
        r = kit.rng(2727)
        n = 200
        w = np.cumsum(r.normal(size=n))
        beta = 1.5
        y = w + r.normal(0, 0.8, n)
        x = beta * w + 3 + ar1(r, n, 0.5, sd=0.8)
        comb = x - beta * y
        t_ = np.arange(n)
        lo, hi = min(x.min(), y.min()) - 1, max(x.max(), y.max()) + 1
        ax1 = kit.axes([0, n, 50], [lo, hi, 5], width=5.6, height=3.2, show_y_axis=False)
        lx = polyline(ax1, t_, x, self.color, width=2.2)
        ly = polyline(ax1, t_, y, self.colors[1], width=2.2)
        key = kit.legend([("X_t", self.color), ("Y_t", self.colors[1])]).next_to(ax1, UP, buff=0.05).align_to(ax1,
                                                                                                           LEFT)
        ax2 = kit.axes([0, n, 50], [comb.min() - 2, comb.max() + 2, 2], width=5.6, height=3.2, show_y_axis=False)
        lc = polyline(ax2, t_, comb, self.colors[2], width=2.2)
        key2 = kit.math_label(r"X_t - \beta Y_t", size=th.SIZE_LABEL, color=self.colors[2])
        key2.next_to(ax2, UP, buff=0.05).align_to(ax2, LEFT)
        g1 = VGroup(key, VGroup(ax1, lx, ly))
        g2 = VGroup(key2, VGroup(ax2, lc))
        row = VGroup(g1, g2).arrange(RIGHT, buff=0.8)
        txt = kit.prose(r"Each has a unit root, but $X_t - \beta Y_t$ is stationary. Engle-Granger: test whether the "
                        r"residuals of regressing $X_t$ on $Y_t$ are stationary.", size=th.SIZE_SMALL, color=th.INK_2,
                        width=12.0)
        ans = kit.prose(r"The formal answer to spurious regression: between cointegrated series, the regression "
                        r"estimates a stable long-run relationship.", size=th.SIZE_SMALL, color=self.color, width=12.0)
        col = VGroup(row, txt, ans).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Two individually non-stationary series can still move together in the long run. "
            "These two each have a unit root: they wander without settling. "
            "But they share one stochastic trend, so a linear combination, X minus β Y, is stationary. "
            "That is cointegration. "
            "The Engle-Granger framework tests for it by checking whether the residuals of a regression of one "
            "series on the other are stationary. "
            "It is the formal answer to the spurious regression warning: between cointegrated series, the "
            "regression estimates a genuine, stable long-run relationship."
        ) as t:
            t.wait_until("These two each")
            self.play(Create(ax1), Create(lx), Create(ly), FadeIn(key), run_time=1.6)
            t.wait_until("But they share")
            self.play(Create(ax2), Create(lc), FadeIn(key2), run_time=1.4)
            t.wait_until("The Engle-Granger")
            self.play(FadeIn(txt), run_time=0.8)
            t.wait_until("It is the formal")
            self.play(FadeIn(ans), run_time=0.8)

    def sprt(self):
        self.slide("sprt", "The sequential probability ratio test",
                   book_section="s-sequential-analysis-the-sequential-probability-ratio-test-and-cusum")
        alpha, beta = 0.05, 0.10
        la, lb = np.log((1 - beta) / alpha), np.log(beta / (1 - alpha))
        r = kit.rng(2728)
        nmax = 16
        ax = kit.axes([0, nmax, 2], [-4, 4.5, 1], width=7.2, height=4.2, x_numbers=[0, 4, 8, 12, 16],
                      y_numbers=[-4, -2, 0, 2, 4], x_label="n", y_label=r"\log\Lambda_n")
        up = DashedLine(ax.c2p(0, la), ax.c2p(nmax, la), color=th.BAD, stroke_width=3)
        dn = DashedLine(ax.c2p(0, lb), ax.c2p(nmax, lb), color=th.GOOD, stroke_width=3)
        up_t = kit.label("reject H0", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(nmax, la), UP, buff=0.08)
        up_t.align_to(ax.c2p(nmax, 0), RIGHT)
        dn_t = kit.label("accept H0", size=th.SIZE_LABEL, color=th.GOOD).next_to(ax.c2p(nmax, lb), DOWN, buff=0.08)
        dn_t.align_to(ax.c2p(nmax, 0), RIGHT)
        paths = VGroup()
        ends = VGroup()
        for mu, col in [(0, self.colors[2]), (0, self.colors[2]), (1, self.color), (1, self.color), (1, self.color)]:
            s, pts = 0.0, [(0, 0.0)]
            while lb < s < la and len(pts) <= nmax:
                s += r.normal(mu, 1) - 0.5
                pts.append((len(pts), s))
            pts = [(k, float(np.clip(v, -3.95, 4.45))) for k, v in pts]
            paths.add(polyline(ax, [p[0] for p in pts], [p[1] for p in pts], col, width=2.5))
            ends.add(Dot(ax.c2p(*pts[-1]), radius=0.07, color=col))
        f = kit.formula(r"\Lambda_n = \prod_{i=1}^{n}\frac{f(x_i \mid \theta_1)}{f(x_i \mid \theta_0)}",
                        size=th.SIZE_MATH_SMALL)
        ab = kit.formula(r"A \approx \frac{1-\beta}{\alpha} = 18, \quad B \approx \frac{\beta}{1-\alpha} = 0.105",
                         size=th.SIZE_MATH_SMALL, color=self.color)
        setup = kit.prose(r"$H_0: N(0,1)$ against $H_1: N(1,1)$, $\alpha = 0.05$, $\beta = 0.10$. Each step adds "
                          r"$x_i - \tfrac12$ to $\log \Lambda_n$.", size=th.SIZE_SMALL, width=4.8)
        rule = kit.prose(r"Continue while $B < \Lambda_n < A$.", size=th.SIZE_SMALL, color=th.INK_2, width=4.8)
        right = VGroup(f, rule, ab, setup).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        plot = VGroup(ax, up, dn, up_t, dn_t, paths, ends)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Every test so far fixed its sample size in advance. "
            "Wald's sequential probability ratio test does not. "
            "After each observation, compute the likelihood ratio of the simple alternative to the simple null. "
            "Keep sampling while it stays between B and A. "
            "Stop and reject when it reaches A, about one minus β over α, or accept when it falls to B, about β "
            "over one minus α. "
            "For a normal mean of 0 against 1, with α of 5 percent and β of 10 percent, the log ratio is a random "
            "walk between two lines. "
            "Paths drawn under the null mostly fall out of the bottom, and paths under the alternative out of the "
            "top."
        ) as t:
            t.wait_until("After each")
            self.play(Write(f), run_time=1.0)
            t.wait_until("Keep sampling")
            self.play(FadeIn(rule), run_time=0.6)
            t.wait_until("Stop and reject")
            self.play(Write(ab), Create(ax), Create(up), Create(dn), FadeIn(up_t), FadeIn(dn_t), run_time=1.4)
            t.wait_until("For a normal")
            self.play(FadeIn(setup), run_time=0.7)
            t.wait_until("Paths drawn")
            self.play(LaggedStart(*[Succession(Create(p), FadeIn(e)) for p, e in zip(paths, ends)], lag_ratio=0.3),
                      run_time=3.0)

    def sprt_efficiency(self):
        self.slide("sprt-efficiency", "Fewest observations, on average",
                   book_section="s-sequential-analysis-the-sequential-probability-ratio-test-and-cusum")
        alpha, beta = 0.05, 0.10
        la, lb = np.log((1 - beta) / alpha), np.log(beta / (1 - alpha))
        r = kit.rng(2724)

        def run(mu):
            s, k = 0.0, 0
            while True:
                k += 1
                s += r.normal(mu, 1) - 0.5
                if s >= la:
                    return k, 1
                if s <= lb:
                    return k, 0

        h0 = [run(0) for _ in range(20000)]
        h1 = [run(1) for _ in range(20000)]
        n0 = np.array([k for k, _ in h0])
        n1 = np.array([k for k, _ in h1])
        a_hat = np.mean([d for _, d in h0])
        b_hat = 1 - np.mean([d for _, d in h1])
        fixed = (stats.norm.ppf(1 - alpha) + stats.norm.ppf(1 - beta)) ** 2
        ax = kit.axes([0.5, 20.5, 1], [0, 0.22, 0.05], width=7.4, height=3.6, x_numbers=[1, 5, 10, 15, 20],
                      show_y_axis=False, x_label="N")
        edges = np.arange(0.5, 20.51, 1)
        c0, _ = np.histogram(n0, bins=edges)
        c1, _ = np.histogram(n1, bins=edges)
        b0 = kit.bars(ax, edges, c0 / len(n0), color=self.colors[2], fill_opacity=0.3)
        b1 = kit.bars(ax, edges, c1 / len(n1), color=self.color, fill_opacity=0.3)
        fx = kit.vline(ax, 9, 0.21, color=th.BAD)
        fx_t = kit.label("fixed n = 9", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(9, 0.21), RIGHT, buff=0.1)
        key = kit.legend([(r"\text{under } H_0", self.colors[2]), (r"\text{under } H_1", self.color)])
        key.move_to(ax.c2p(16, 0.15))
        plot = VGroup(ax, b0, b1, fx, fx_t, key)
        thm = kit.callout(
            "theorem",
            r"Among every test, sequential or fixed-sample, with error rates no worse than $\alpha$ and $\beta$, "
            r"the SPRT minimises the expected sample size under both $H_0$ and $H_1$.",
            self.tier, title="Wald-Wolfowitz", width=5.4, size=th.SIZE_SMALL,
        )
        res = kit.prose(rf"Simulated: mean $N$ is {n0.mean():.1f} under $H_0$ and {n1.mean():.1f} under $H_1$, "
                        rf"with error rates {a_hat:.3f} and {b_hat:.3f}. A fixed test needs "
                        rf"$({stats.norm.ppf(0.95):.3f} + {stats.norm.ppf(0.9):.3f})^2 = {fixed:.2f}$, so 9.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=5.4)
        right = VGroup(thm, res).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The Wald-Wolfowitz theorem says why this matters. "
            "Among every test, sequential or fixed-sample, that achieves error rates no worse than α and β, the "
            "SPRT minimises the expected sample size, under the null and the alternative at once. "
            "Run the test twenty thousand times under each hypothesis and record when it stops. "
            f"On average it needs about {n0.mean():.0f} observations under the null and about {n1.mean():.0f} "
            "under the alternative. "
            "The best fixed-sample test with the same error rates needs 9. "
            "The proof combines a likelihood-ratio identity with Wald's identity for a randomly stopped sum."
        ) as t:
            t.wait_until("Among every test")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Run the test")
            self.play(Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in b0], lag_ratio=0.03),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in b1], lag_ratio=0.03), FadeIn(key), run_time=1.8)
            t.wait_until("The best fixed")
            self.play(Create(fx), FadeIn(fx_t), FadeIn(res), run_time=0.9)

    def cusum(self):
        self.slide("cusum", "CUSUM accumulates small shifts",
                   book_section="s-sequential-analysis-the-sequential-probability-ratio-test-and-cusum")
        r = kit.rng(2725)
        n = 90
        x = r.normal(0, 1, n)
        x[50:] += 1.0
        k, h = 0.5, 5.0
        s, S, sig = 0.0, [], None
        for i, v in enumerate(x, start=1):
            s = max(0.0, s + v - k)
            S.append(s)
            if sig is None and s > h:
                sig = i
        S = np.array(S)
        t_ = np.arange(1, n + 1)
        beyond = [i for i, v in enumerate(x, start=1) if abs(v) > 3]
        ax1 = kit.axes([0, n + 1, 10], [-3.6, 4.2, 1], width=6.0, height=2.0, y_numbers=[-3, 0, 3])
        pts = VGroup(*[Dot(ax1.c2p(i, v), radius=0.035, color=th.INK_3) for i, v in zip(t_, x)])
        lim = VGroup(DashedLine(ax1.c2p(0, 3), ax1.c2p(n + 1, 3), color=th.BAD, stroke_width=2),
                     DashedLine(ax1.c2p(0, -3), ax1.c2p(n + 1, -3), color=th.BAD, stroke_width=2))
        shift = kit.vline(ax1, 50.5, 4.0, color=th.WARN)
        shift_t = kit.label("mean rises by 1", size=th.SIZE_LABEL, color=th.WARN).next_to(ax1.c2p(50.5, 4.0), RIGHT,
                                                                                         buff=0.1)
        t1 = kit.label("Data, with three-sigma limits", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD)
        ax2 = kit.axes([0, n + 1, 10], [0, 22, 5], width=6.0, height=2.0, x_numbers=[0, 30, 60, 90],
                       y_numbers=[0, 5, 20])
        line = polyline(ax2, t_, S, self.color, width=3)
        hline = DashedLine(ax2.c2p(0, h), ax2.c2p(n + 1, h), color=th.BAD, stroke_width=2)
        h_t = kit.math_label("h = 5", size=th.SIZE_LABEL, color=th.BAD).next_to(ax2.c2p(0, h), UP, buff=0.06)
        h_t.align_to(ax2.c2p(2, 0), LEFT)
        sig_dot = Dot(ax2.c2p(sig, S[sig - 1]), radius=0.09, color=th.BAD)
        t2 = kit.math_label(r"S_n", size=th.SIZE_LABEL, color=self.color)
        g1 = VGroup(t1, VGroup(ax1, pts, lim, shift, shift_t)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        g2 = VGroup(t2, VGroup(ax2, line, hline, h_t, sig_dot)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        plots = VGroup(g1, g2).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        f = kit.formula(r"S_n = \max(0,\ S_{n-1} + (X_n - \mu_0) - k)", size=th.SIZE_MATH_SMALL)
        n1 = kit.prose(r"$k$ near half the shift worth detecting; signal when $S_n > h$, with $h$ set by the "
                       r"\textbf{average run length} between false alarms.", size=th.SIZE_SMALL, width=4.8)
        n2 = kit.prose(rf"Here $k = 0.5$, $h = 5$: the shift starts at $t = 51$ and $S_n$ signals at $t = {sig}$. "
                       rf"The first point beyond three sigma is at $t = {beyond[0]}$.", size=th.SIZE_SMALL,
                       color=self.color, width=4.8)
        right = VGroup(f, n1, n2).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plots, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "CUSUM adapts the same idea to detecting a shift in a process mean. "
            "The upper CUSUM statistic adds each observation's excess over the target, less a reference value k, "
            "and never drops below zero. "
            "Set k near half the shift worth detecting, and signal when the sum passes a threshold h, chosen to "
            "give a target average run length between false alarms. "
            "Here the mean rises by one standard deviation at time 51. "
            "A three-sigma chart is slow to notice a small, persistent shift. "
            f"CUSUM accumulates the small deviations and signals at time {sig}. "
            "The control chart of the school tier was an approximation to this formal object."
        ) as t:
            self.play(Write(f), run_time=1.0)
            t.wait_until("Set k near")
            self.play(FadeIn(n1), run_time=0.8)
            t.wait_until("Here the mean")
            self.play(FadeIn(t1), Create(ax1), FadeIn(pts), Create(lim), Create(shift), FadeIn(shift_t), run_time=1.4)
            t.wait_until("CUSUM accumulates")
            self.play(FadeIn(t2), Create(ax2), Create(hline), FadeIn(h_t), Create(line), run_time=1.6)
            self.play(FadeIn(sig_dot, scale=0.5), FadeIn(n2), run_time=0.8)

    def where_bite(self):
        self.slide("where-bite", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Stationary is not ergodic.} A regime drawn once gives a random limit.",
                r"\textbf{Long memory.} ARFIMA autocorrelations decay too slowly: $\sigma_{LR}^2 = \infty$, and "
                r"$\sqrt n$ is the wrong rate.",
                r"\textbf{Bandwidth.} Only $L \to \infty$, $L/n \to 0$ is guaranteed, never a specific $L$.",
                r"\textbf{Near a unit root.} $\phi = 0.98$ and a random walk are hard to tell apart; local-to-unity "
                r"$\phi_n = 1 - c/n$.",
                r"\textbf{Composite hypotheses.} Wald-Wolfowitz optimality is for simple against simple only.",
            ],
            size=th.SIZE_SMALL, width=12.2, buff=0.34,
        )
        self.place(items, "top-left")
        items.shift(DOWN * 0.15)
        with self.narrate(
            "Each result has a condition that bites. "
            "Stationarity does not imply ergodicity: a regime drawn once leaves the mean converging to a random "
            "limit. "
            "Long-memory processes, such as ARFIMA models, have autocorrelations that decay too slowly for the "
            "long-run variance to be finite, so root n is the wrong rate. "
            "The Newey-West bandwidth comes with a rate condition, never a specific safe value. "
            "Unit-root tests have low power near the boundary: φ of 0.98 and a true random walk are hard to tell "
            "apart in a finite sample. "
            "And Wald-Wolfowitz optimality holds for a simple null against a simple alternative only."
        ) as t:
            for i, cue in enumerate(["Stationarity does not", "Long-memory", "The Newey-West bandwidth",
                                     "Unit-root tests", "And Wald-Wolfowitz"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
