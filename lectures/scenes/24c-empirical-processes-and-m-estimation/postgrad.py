"""Chapter 24c, postgraduate tier: uniform laws, Donsker, M-estimators, the sandwich.

Teaches from content/chapters/24c-empirical-processes-and-m-estimation/postgrad.md.
Checked with scipy and numpy:
- DKW band: n >= ln(40)/0.005 = 737.78, so 738 observations, for epsilon =
  alpha = 0.05.
- Kolmogorov-Smirnov limit: upper 5% point 1.3581, upper 1% point 1.6276.
- Median at N(0,1): 1/(4 f(0)^2) = pi/2 = 1.5708.
- Huber, k = 1.345 at N(0,1): B = E psi_k^2 = 0.7102, |A| = P(|X| <= k) =
  0.8214, variance B/A^2 = 1.0526, efficiency 1/1.0526 = 0.9500.
- Exponential model, Gamma(1/2, 1) data: mu = sigma^2 = 0.5, lambda* = 2,
  model variance 1/mu^2 = 4, sandwich sigma^2/mu^4 = 8, ratio sqrt(2); model
  interval coverage 2 Phi(1.96/sqrt 2) - 1 = 0.8342. Simulation, n = 400,
  4000 replications, seed 2401: model interval 0.831, sandwich interval 0.946.
- Sample maximum bootstrap: 1 - (1 - 1/n)^n = 0.6326 at n = 400, limit
  1 - e^{-1} = 0.6321.
- Brownian bridge covariance min(s,t) - st; the paths shown are
  sqrt(n)(F_n(t) - t) for n = 200 uniform samples (seeds 2411 to 2413).
"""

import numpy as np
from manim import *
from scipy import stats
from kit.narration import split_sentences, spoken

import kit
from kit import theme as th


def step_path(ax, xs_sorted, y_of_step, x0, x1, color, stroke=th.STROKE_CURVE):
    """An empirical-distribution-style step function as one polyline.

    `xs_sorted` are the jump locations, `y_of_step[k]` is the height after the
    k-th jump (`y_of_step[0]` is the height before the first jump).
    """
    pts = [ax.c2p(x0, y_of_step[0])]
    for k, x in enumerate(xs_sorted):
        pts.append(ax.c2p(x, y_of_step[k]))
        pts.append(ax.c2p(x, y_of_step[k + 1]))
    pts.append(ax.c2p(x1, y_of_step[-1]))
    path = VMobject(color=color, stroke_width=stroke)
    path.set_points_as_corners(pts)
    return path


EXTRA_SAY = [
    ("Dvoretzky–Kiefer–Wolfowitz", "Dvor-et-ski Kee-fer Wolf-oh-vitz"),
    ("Glivenko–Cantelli", "Gli-ven-ko Can-tell-ee"),
    ("Kolmogorov–Smirnov", "Kol-mo-gor-ov Smeer-nov"),
    ("Vapnik–Chervonenkis", "Vap-nick Cher-vo-nen-kis"),
    ("Kullback–Leibler", "Kull-back Ly-bler"),
    ("Hadamard", "Had-a-mar"),
    ("Hoeffding", "Her-fding"),
    ("Donsker", "Don-sker"),
    ("Huber", "Hew-ber"),
    ("Sauer", "Sour"),
    ("Talagrand", "Tal-a-grand"),
    ("Lilliefors", "Lil-ee-forz"),
    ("VC", "V C"),
]


def voiced(text: str) -> str:
    out = []
    for sentence in split_sentences(text):
        for a, b in EXTRA_SAY:
            sentence = sentence.replace(a, b)
        v = spoken(sentence)
        out.append(v[:1].upper() + v[1:])
    return " ".join(out)


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in EXTRA_SAY):
            say = voiced(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Empirical processes and M-estimation. "
                "When does a sample average settle down for every function in a class at once, "
                "and what does that buy an estimator found by optimising?"
            )
        )
        self.the_gap()
        self.grid_argument()
        self.dkw()
        self.donsker()
        self.classes()
        self.argmax()
        self.sandwich()
        self.median_huber()
        self.misspecified()
        self.delta_method()
        self.bites()
        self.closing_slide(
            [
                r"A class that is small enough obeys a uniform law.",
                r"Donsker: $\sqrt n(\hat F_n - F)$ has a Brownian bridge limit.",
                r"M-estimators: $\sqrt n(\hat\theta_n - \theta_0) \to N(0, A^{-1}BA^{-\top})$.",
                r"The sandwich stays honest when the model is wrong.",
            ],
            narration=(
                "Here is what to keep. "
                "A class of functions that is small, measured by shattering or by brackets, obeys a uniform law. "
                "Donsker's theorem gives the empirical distribution function a Brownian bridge limit. "
                "Together they make an M-estimator consistent and asymptotically normal, with the sandwich variance. "
                "That variance stays honest when the model is wrong. "
                "The next chapter asks what to do when you choose the model and the criterion from the same data."
            ),
            stepping_up=(
                "The research lecture goes past a fixed class and the root n rate: chaining, Talagrand's "
                "inequality, local complexities, and the efficient influence function."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def the_gap(self):
        self.slide("the-gap", "One average is not every average", book_section="s-what-you-already-know")
        ax = kit.axes([-2.5, 2.5, 1], [0, 1.05, 0.5], width=6.4, height=3.4, x_numbers=[-2, 0, 2],
                      y_numbers=[0, 1], decimals=0)
        r = kit.rng(2400)
        x = np.sort(r.normal(0, 1, 40))
        Fn = step_path(ax, x, np.arange(41) / 40, -2.5, 2.5, self.color)
        F = ax.plot(stats.norm.cdf, x_range=[-2.5, 2.5, 0.02], color=th.INK_3, stroke_width=th.STROKE_CURVE)
        dot_x = 0.4
        pin = Dot(ax.c2p(dot_x, stats.norm.cdf(dot_x)), color=self.colors[1], radius=0.09)
        worst_x = x[np.argmax(np.abs(np.arange(1, 41) / 40 - stats.norm.cdf(x)))]
        worst = Dot(ax.c2p(worst_x, stats.norm.cdf(worst_x)), color=th.BAD, radius=0.09)
        plot = VGroup(ax, F, Fn, pin, worst)
        bul = kit.bullets(
            [
                r"At one fixed $x$: $\hat F_n(x) \to F(x)$ by the law of large numbers.",
                r"An estimator is the \textit{winner} over all candidates, chosen after the data arrive.",
                r"So the averages must settle at every candidate at once.",
            ],
            size=th.SIZE_SMALL,
            width=5.6,
            marker_color=self.color,
        )
        row = VGroup(plot, bul).arrange(RIGHT, buff=0.55)
        self.place(row)
        with self.narrate(
            "Suppose you fit a model by maximising a criterion. "
            "At a fixed candidate parameter, the criterion is a sample average, and the law of large numbers "
            "settles it near its expectation. "
            "But the estimate is the candidate that wins, and the winner depends on the sample. "
            "The same gap sits under the empirical distribution function. "
            "At one fixed point the fraction below converges. "
            "A statistic like Kolmogorov–Smirnov looks at the worst point, chosen after the data arrive. "
            "So you need every average to settle at the same time. "
            "This lecture proves when that happens."
        ) as t:
            self.play(Create(ax), Create(F), run_time=1.0)
            self.play(Create(Fn), run_time=1.6)
            t.wait_until("But the estimate")
            self.play(FadeIn(bul[0], shift=RIGHT * 0.15), FadeIn(pin), run_time=0.7)
            self.play(FadeIn(bul[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("A statistic like")
            self.play(FadeIn(worst, scale=2.0), run_time=0.6)
            t.wait_until("So you need")
            self.play(FadeIn(bul[2], shift=RIGHT * 0.15), run_time=0.7)

    def grid_argument(self):
        self.slide("grid-argument", "Glivenko–Cantelli from a finite grid",
                   book_section="s-glivenko-cantelli-and-the-dkw-inequality")
        k = 8
        ax = kit.axes([-3, 3, 1], [0, 1.05, 0.5], width=7.0, height=3.4, x_numbers=[-2, 0, 2])
        r = kit.rng(2402)
        x = np.sort(r.normal(0, 1, 60))
        Fn = step_path(ax, x, np.arange(61) / 60, -3, 3, self.color)
        F = ax.plot(stats.norm.cdf, x_range=[-3, 3, 0.02], color=th.INK_3, stroke_width=th.STROKE_CURVE)
        qs = stats.norm.ppf(np.arange(1, k) / k)
        grid = VGroup(*[kit.vline(ax, q, stats.norm.cdf(q), color=self.colors[1]) for q in qs])
        dots = VGroup(*[Dot(ax.c2p(q, stats.norm.cdf(q)), color=self.colors[1], radius=0.07) for q in qs])
        plot = VGroup(ax, F, Fn, grid, dots)
        eq = kit.formula(
            r"\hat F_n(t_{j-1}) - F(t_j-) \;\le\; \hat F_n(x) - F(x) \;\le\; \hat F_n(t_j-) - F(t_{j-1})",
            size=th.SIZE_MATH_SMALL - 4,
        )
        cap = kit.prose(
            r"Grid with $F(t_j-) - F(t_{j-1}) \le \varepsilon$: about $1/\varepsilon$ points. "
            r"The supremum is within $\varepsilon$ of a maximum over finitely many points, "
            r"where the strong law applies.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.0,
        )
        col = VGroup(plot, eq, cap).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Here is the proof for any distribution function F. "
            "Pick a grid of points so that F rises by at most epsilon between neighbours. "
            "That takes about one over epsilon points. "
            "Both curves are nondecreasing, so between two grid points the gap is squeezed by the gaps at the "
            "grid points themselves. "
            "The supremum is within epsilon of a maximum over finitely many fixed points. "
            "The strong law makes that maximum vanish, and epsilon is arbitrary. "
            "Each pair of neighbouring indicators is a bracket, and brackets are what generalise."
        ) as t:
            self.play(Create(ax), Create(F), Create(Fn), run_time=1.2)
            t.wait_until("Pick a grid")
            self.play(LaggedStart(*[Create(g) for g in grid], FadeIn(dots), lag_ratio=0.15), run_time=1.6)
            t.wait_until("Both curves are")
            self.play(Write(eq), run_time=1.6)
            t.wait_until("The supremum is within")
            self.play(FadeIn(cap), run_time=0.8)

    def dkw(self):
        self.slide("dkw-band", "The DKW inequality: a uniform band at no cost",
                   book_section="s-glivenko-cantelli-and-the-dkw-inequality")
        thm = kit.callout(
            "theorem",
            kit.formula(
                r"P\Big(\sup_x|\hat F_n(x) - F(x)| > \varepsilon\Big) \le 2e^{-2n\varepsilon^2}",
                size=th.SIZE_MATH_SMALL,
            ),
            self.tier,
            title="Dvoretzky–Kiefer–Wolfowitz–Massart",
            width=11.6,
        )
        ax = kit.axes([-3, 3, 1], [0, 1.05, 0.5], width=5.4, height=2.9, x_numbers=[-2, 0, 2])
        r = kit.rng(2403)
        n = 100
        x = np.sort(r.normal(0, 1, n))
        eps = np.sqrt(np.log(2 / 0.05) / (2 * n))
        Fn = step_path(ax, x, np.arange(n + 1) / n, -3, 3, self.color)
        upper = step_path(ax, x, np.minimum(np.arange(n + 1) / n + eps, 1), -3, 3, th.INK_4, stroke=2)
        lower = step_path(ax, x, np.maximum(np.arange(n + 1) / n - eps, 0), -3, 3, th.INK_4, stroke=2)
        F = ax.plot(stats.norm.cdf, x_range=[-3, 3, 0.02], color=th.INK_3, stroke_width=2)
        plot = VGroup(ax, F, upper, lower, Fn)
        ex = VGroup(
            kit.prose(r"Band: $\hat F_n \pm \sqrt{\ln(2/\alpha)/(2n)}$", size=th.SIZE_SMALL, width=None),
            kit.prose(r"$\varepsilon = \alpha = 0.05$ needs $n \ge \ln 40/0.005 = 737.8$.", size=th.SIZE_SMALL,
                      width=None),
            kit.prose(r"So \textbf{738} observations, for any $F$.", size=th.SIZE_SMALL, color=self.color,
                      width=None),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(plot, ex).arrange(RIGHT, buff=0.5)
        col = VGroup(thm, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "For every sample size and every F, the chance that the supremum exceeds epsilon is at most "
            "two e to the minus two n epsilon squared. "
            "This is Hoeffding's bound for one point, holding uniformly at no cost. "
            "It gives a confidence band for the whole curve. "
            "With n equal to 100 here, the band is the sample curve plus or minus 0.136. "
            "To get epsilon and alpha both equal to 0.05, you need 738 observations, whatever F is."
        ) as t:
            self.play(FadeIn(thm), run_time=1.0)
            t.wait_until("This is Hoeffding")
            self.play(Create(ax), Create(F), Create(Fn), run_time=1.0)
            t.wait_until("It gives a confidence")
            self.play(Create(upper), Create(lower), run_time=1.4)
            self.play(FadeIn(ex[0]), run_time=0.6)
            t.wait_until("To get epsilon")
            self.play(FadeIn(ex[1]), run_time=0.7)
            self.play(FadeIn(ex[2]), run_time=0.7)

    def donsker(self):
        self.slide("donsker", "Donsker: the fluctuations are a Brownian bridge",
                   book_section="s-donsker-s-theorem-and-the-kolmogorov-smirnov-limit")
        n = 200
        grid = np.linspace(0, 1, 401)
        ax = kit.axes([0, 1, 0.5], [-1.6, 1.6, 1], width=6.4, height=3.4, x_numbers=[0, 1])
        paths = VGroup()
        cols = [self.color, self.colors[1], self.colors[2]]
        for i, seed in enumerate((2411, 2412, 2413)):
            u = np.sort(kit.rng(seed).uniform(size=n))
            vals = np.sqrt(n) * (np.searchsorted(u, grid, side="right") / n - grid)
            pts = [ax.c2p(g, v) for g, v in zip(grid, vals)]
            p = VMobject(color=cols[i], stroke_width=th.STROKE_CURVE)
            p.set_points_as_corners(pts)
            paths.add(p)
        plot = VGroup(ax, paths)
        thm = kit.callout(
            "theorem",
            kit.prose(
                r"$\sqrt n(\hat F_n - F) \rightsquigarrow \mathbb B\circ F$ in $\ell^\infty(\mathbb R)$, where "
                r"$\operatorname{Cov}(\mathbb B(s),\mathbb B(t)) = \min(s,t) - st$.",
                size=th.SIZE_SMALL, width=5.4),
            self.tier,
            title="Donsker",
            width=6.0,
            size=th.SIZE_SMALL,
        )
        ks = kit.prose(
            r"Continuous mapping, for \textbf{continuous} $F$: $\sqrt n\sup_x|\hat F_n - F| \to \sup_t|\mathbb B(t)|$, "
            r"free of $F$. Upper 5\% point $1.358$, 1\% point $1.628$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=6.0,
        )
        right = VGroup(thm, ks).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "DKW says the deviation is of order one over root n. "
            "Donsker's theorem gives its shape. "
            "These three curves are root n times the gap between the sample curve and the truth, for three "
            "samples of 200. "
            "They wander like draws from one random function, a Brownian bridge, pinned at zero at both ends. "
            "Its covariance is the smaller of s and t, minus s times t. "
            "The finite-dimensional limits are the central limit theorem. "
            "The work is tightness, and brackets supply it. "
            "For a continuous F, the supremum of the bridge is the Kolmogorov–Smirnov limit. "
            "Its 5 percent point is 1.358, and it is the same for every continuous F, "
            "because F of X is uniform. "
            "With jumps in F, the limit is smaller, and the table is no longer exact."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("These three curves")
            for p in paths:
                self.play(Create(p), run_time=1.0)
            t.wait_until("Its covariance")
            self.play(FadeIn(thm), run_time=0.8)
            t.wait_until("For a continuous F")
            self.play(FadeIn(ks), run_time=0.8)

    def classes(self):
        self.slide("two-measures-of-size", "Two measures of the size of a class",
                   book_section="s-uniform-laws-over-classes-of-functions")
        # Left: VC shattering of three points by intervals fails, half-lines shatter one.
        pts_x = [-1.2, 0.0, 1.2]
        line = Line(LEFT * 2.2, RIGHT * 2.2, color=th.INK_3, stroke_width=th.STROKE_AXIS)
        dots = VGroup(*[Dot([x, 0, 0], color=self.color, radius=0.1) for x in pts_x])
        band = RoundedRectangle(corner_radius=0.2, width=1.7, height=0.55, color=self.colors[1],
                                fill_opacity=0.2, stroke_width=3).move_to([-0.6, 0, 0])
        vc_pic = VGroup(line, band, dots)
        vc_cap = kit.prose(r"\textbf{VC dimension}: the most points the class shatters. Half-lines 1, "
                           r"intervals 2, half-planes 3. Sauer: at most $(n+1)^V$ subsets, not $2^n$.",
                           size=th.SIZE_SMALL, width=5.6)
        vc_cap2 = kit.prose(r"Symmetrisation: $\mathbb E\sup_C|\mathbb P_n(C) - P(C)|$ is of order "
                            r"$\sqrt{V\log n/n}$.", size=th.SIZE_SMALL, color=th.INK_2, width=5.6)
        left = VGroup(vc_pic, vc_cap, vc_cap2).arrange(DOWN, buff=0.35)
        # Right: brackets.
        ax = kit.axes([0, 4, 1], [0, 3, 1], width=4.2, height=2.2, show_y_axis=False)
        cs = [(0.5, 1.2), (1.7, 2.0), (2.9, 1.0)]
        bracket_curves = VGroup()
        for c, h in cs:
            lo = ax.plot(lambda x, c=c, h=h: h * np.exp(-((x - c) ** 2)) - 0.25, x_range=[c - 0.9, c + 0.9],
                         color=th.INK_4, stroke_width=2)
            hi = ax.plot(lambda x, c=c, h=h: h * np.exp(-((x - c) ** 2)) + 0.25, x_range=[c - 0.9, c + 0.9],
                         color=th.INK_4, stroke_width=2)
            mid = ax.plot(lambda x, c=c, h=h: h * np.exp(-((x - c) ** 2)), x_range=[c - 0.9, c + 0.9],
                          color=self.colors[1], stroke_width=th.STROKE_CURVE)
            bracket_curves.add(lo, hi, mid)
        br_pic = VGroup(ax, bracket_curves)
        br_cap = kit.prose(r"\textbf{Bracketing}: $N_{[\,]}(\varepsilon)$ pairs $[l,u]$ with "
                           r"$\lVert u - l\rVert \le \varepsilon$. Finite for every $\varepsilon$ in $L_1$: "
                           r"Glivenko–Cantelli. $\int_0^1\!\sqrt{\log N_{[\,]}}\,d\varepsilon < \infty$ in $L_2$: Donsker.",
                           size=th.SIZE_SMALL, width=5.8)
        br_cap2 = kit.prose(r"Lipschitz in $\theta \in \mathbb R^d$ with $P\dot m^2 < \infty$: about "
                            r"$\varepsilon^{-d}$ brackets, so Donsker.", size=th.SIZE_SMALL, color=th.INK_2,
                            width=5.8)
        right = VGroup(br_pic, br_cap, br_cap2).arrange(DOWN, buff=0.3)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Replace half-lines by a class of functions. "
            "Two measures of size decide whether a uniform law holds. "
            "The first counts what the class can separate. "
            "A class shatters a set of points if it picks out every subset of them. "
            "The VC dimension is the largest set it shatters. "
            "Sauer's lemma says the number of subsets picked out grows like a polynomial, not like two to the n. "
            "Symmetrisation then bounds the supremum, and a VC class is Glivenko–Cantelli. "
            "The second measure counts brackets that cover the class. "
            "If you need finitely many for every epsilon, the class is Glivenko–Cantelli. "
            "If the square root of the log count is integrable, it is Donsker. "
            "A smooth parametric class in d dimensions needs about epsilon to the minus d brackets, so it is Donsker."
        ) as t:
            self.play(Create(line), FadeIn(dots), run_time=0.9)
            t.wait_until("A class shatters")
            self.play(FadeIn(band), run_time=0.7)
            t.wait_until("The VC dimension")
            self.play(FadeIn(vc_cap), run_time=0.7)
            t.wait_until("Symmetrisation then")
            self.play(FadeIn(vc_cap2), run_time=0.7)
            t.wait_until("The second measure")
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[Create(c) for c in bracket_curves], lag_ratio=0.2), run_time=2.0)
            t.wait_until("If you need finitely")
            self.play(FadeIn(br_cap), run_time=0.8)
            t.wait_until("A smooth parametric")
            self.play(FadeIn(br_cap2), run_time=0.8)

    def argmax(self):
        self.slide("argmax", "Argmax consistency", book_section="s-m-estimators-and-the-argmax-theorem")
        ax = kit.axes([-3, 3, 1], [-3.6, 0.4, 1], width=5.4, height=3.0, x_numbers=[-2, 0, 2], show_y_axis=False)
        M = ax.plot(lambda x: -x * x / 3, x_range=[-3, 3, 0.02], color=th.INK_3, stroke_width=th.STROKE_CURVE)
        r = kit.rng(2404)
        xs = np.linspace(-3, 3, 241)
        wig = np.convolve(r.normal(0, 1, 241 + 20), np.ones(21) / 21, mode="valid")[:241]
        Mn_vals = -xs * xs / 3 + 0.25 * wig / np.abs(wig).max() * 1.4
        Mn = VMobject(color=self.color, stroke_width=th.STROKE_CURVE)
        Mn.set_points_as_corners([ax.c2p(x, v) for x, v in zip(xs, Mn_vals)])
        th_hat = xs[np.argmax(Mn_vals)]
        v0 = kit.vline(ax, 0, 0.0, color=th.INK_4)
        vh = kit.vline(ax, th_hat, Mn_vals.max(), color=self.color)
        lab0 = kit.math_label(r"\theta_0", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, -3.6), DOWN,
                                                                                           buff=0.5)
        labh = kit.math_label(r"\hat\theta_n", size=th.SIZE_LABEL, color=self.color).next_to(
            ax.c2p(th_hat, -3.6), DOWN, buff=0.5)
        if abs(labh.get_x() - lab0.get_x()) < 0.5:
            labh.shift(RIGHT * 0.5)
        plot = VGroup(ax, M, Mn, v0, vh, lab0, labh)
        cond = kit.callout(
            "theorem",
            kit.prose(
                r"$\sup_\theta|M_n - M| \to_p 0$; the maximum is \textbf{well separated}: "
                r"$\sup_{d(\theta,\theta_0)\ge\varepsilon}M(\theta) < M(\theta_0)$; "
                r"$M_n(\hat\theta_n) \ge M_n(\theta_0) - o_p(1)$. Then $\hat\theta_n \to_p \theta_0$.",
                size=th.SIZE_SMALL, width=5.8),
            self.tier,
            title="Argmax consistency",
            width=6.4,
            size=th.SIZE_SMALL,
        )
        chain = kit.formula(
            r"0 \le M(\theta_0) - M(\hat\theta_n) \le M_n(\theta_0) - M_n(\hat\theta_n) + 2\sup_\theta|M_n - M| "
            r"\le o_p(1)",
            size=th.SIZE_MATH_SMALL - 8,
        )
        top = VGroup(plot, cond).arrange(RIGHT, buff=0.5)
        col = VGroup(top, chain).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "An M-estimator maximises a sample criterion, M n. Its target maximises the population criterion, M. "
            "If M n converges to M uniformly, and the maximum of M is well separated, the estimator converges to "
            "the target. "
            "Separated means that outside any neighbourhood of theta zero, M stays strictly below its peak. "
            "The proof is one chain of inequalities. "
            "The estimator is nearly as good as the target on the sample criterion. "
            "Uniform convergence moves that to the population criterion, at a cost of two times the supremum. "
            "So M at theta hat tends to its maximum, and separation then forces theta hat into any "
            "fixed neighbourhood. "
            "The uniform convergence comes from the previous section: a Glivenko–Cantelli class."
        ) as t:
            self.play(Create(ax), Create(M), run_time=1.0)
            t.wait_until("If M n converges")
            self.play(Create(Mn), run_time=1.4)
            self.play(Create(v0), FadeIn(lab0), Create(vh), FadeIn(labh), run_time=1.0)
            self.play(FadeIn(cond), run_time=0.8)
            t.wait_until("The proof is one chain")
            self.play(Write(chain), run_time=2.4)

    def sandwich(self):
        self.slide("sandwich", "The sandwich variance, derived",
                   book_section="s-asymptotic-normality-and-the-sandwich")
        setup = kit.prose(
            r"$\hat\theta_n \to_p \theta_0$, $\mathbb P_n\psi_{\hat\theta_n} = o_p(n^{-1/2})$, $P\psi_{\theta_0} = 0$, "
            r"$A = \frac{d}{d\theta}P\psi_\theta\big|_{\theta_0}$ nonsingular, $\{\psi_\theta\}$ Donsker near $\theta_0$, "
            r"$P\lVert\psi_\theta - \psi_{\theta_0}\rVert^2 \to 0$ as $\theta \to \theta_0$.",
            size=th.SIZE_SMALL, width=12.4, color=th.INK_2)
        d = kit.Derivation(
            [
                r"0 \approx \sqrt n\,\mathbb P_n\psi_{\hat\theta_n} &= \mathbb G_n\psi_{\theta_0} "
                r"+ \sqrt n\big(P\psi_{\hat\theta_n} - P\psi_{\theta_0}\big) + o_p(1)",
                r"&= \mathbb G_n\psi_{\theta_0} + A\sqrt n(\hat\theta_n - \theta_0) + o_p(1)",
                r"\sqrt n(\hat\theta_n - \theta_0) &= -A^{-1}\mathbb G_n\psi_{\theta_0} + o_p(1) "
                r"\;\xrightarrow{d}\; N\big(0,\ A^{-1}BA^{-\top}\big)",
            ],
            size=th.SIZE_MATH_SMALL - 4,
            buff=0.4,
        )
        where = kit.prose(
            r"$B = P\psi_{\theta_0}\psi_{\theta_0}^\top$. Equicontinuity of a Donsker class: "
            r"$\mathbb G_n(\psi_{\hat\theta_n} - \psi_{\theta_0}) \to_p 0$. Only $\theta \mapsto P\psi_\theta$ "
            r"needs a derivative.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.4)
        col = VGroup(setup, d, where).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Next, the variance. "
            "Suppose theta hat is consistent, the class of psi functions near theta zero is Donsker, "
            "and psi at theta converges to psi at theta zero in mean square. "
            "Let theta hat solve the sample estimating equation, up to a small error, with a population root at "
            "theta zero, where the population map has a nonsingular derivative A. "
            "Multiply by root n and split the sample average into a centred part and a mean part. "
            "The centred part, at the estimator, equals the centred part at the target. "
            "That is the step a Donsker class buys, by asymptotic equicontinuity. "
            "The mean part is the population map, and to first order it is A times root n times theta hat minus "
            "theta zero. "
            "Solve for the estimator. "
            "It is minus A inverse times a normalised sample average, which the central limit theorem makes "
            "normal. "
            "The variance is A inverse, B, A inverse transposed: B measures how noisy the equation is at the "
            "target, and A measures how fast it moves."
        ) as t:
            self.play(FadeIn(setup), run_time=0.8)
            t.wait_until("Multiply by root n")
            self.play(d.show(0), run_time=1.8)
            t.wait_until("The mean part")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("Solve for the estimator")
            self.play(d.show(2), run_time=1.8)
            t.wait_until("The variance is")
            self.play(FadeIn(where), run_time=0.8)

    def median_huber(self):
        self.slide("median-and-huber", "Two estimators, two sandwiches",
                   book_section="s-asymptotic-normality-and-the-sandwich")
        rows = [
            [r"Estimator", r"$\psi_\theta(x)$", r"$A$", r"$B$", r"$A^{-2}B$ at $N(0,1)$"],
            [r"Median", r"$\operatorname{sign}(x - \theta)$", r"$-2f(\theta_0)$", r"$1$", r"$\pi/2 = 1.571$"],
            [r"Huber, $k = 1.345$", r"$\psi_k(x - \theta)$", r"$-P(|X - \theta_0| \le k)$", r"$\mathbb E\psi_k^2$",
             r"$0.7102/0.8214^2 = 1.053$"],
        ]
        tab = kit.table(rows[1:], header=rows[0], align=["l", "l", "l", "l", "l"])
        cap = kit.prose(
            r"The median's $\psi$ jumps, but $P\psi_\theta = 1 - 2F(\theta)$ is differentiable when $f(\theta_0) > 0$, "
            r"so the theorem applies. Huber, for symmetric $F$, against the mean: $1/1.053 = 95\%$ efficiency.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.2)
        col = VGroup(tab, cap).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Two checks. "
            "The median has a psi function that jumps. "
            "But the population map, one minus two F of theta, has a derivative, minus two f, "
            "provided the density at the median is positive. "
            "That is all the theorem asks. "
            "With B equal to 1, the variance is one over four f squared, which is 1.571 at the standard normal. "
            "For Huber's estimator, with a symmetric F, A is minus the probability of lying within k, 0.8214, "
            "and B equal to the mean squared psi, 0.7102. "
            "The variance is 1.053. "
            "Against the mean's variance of 1, that is the familiar 95 percent efficiency."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("The median has")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("For Huber's estimator")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=1.0)
            t.wait_until("Against the mean's")
            self.play(FadeIn(cap), run_time=0.8)

    def misspecified(self):
        self.slide("misspecified", "When the model is wrong",
                   book_section="s-misspecified-maximum-likelihood")
        # Simulation of intervals.
        r = kit.rng(2405)
        n = 400
        x = r.gamma(0.5, 1, (30, n))
        m = x.mean(1)
        lam = 1 / m
        se_m = lam / np.sqrt(n)
        se_s = np.sqrt(x.var(1) / m ** 4 / n)
        ax = kit.axes([1.2, 2.8, 0.4], [0, 31, 10], width=4.6, height=3.4, x_numbers=[1.5, 2, 2.5], decimals=1)
        tgt = kit.vline(ax, 2.0, 31, color=th.INK_2, dashed=False)
        tlab = kit.math_label(r"\lambda^\star = 2", size=th.SIZE_LABEL, color=th.INK_2).next_to(
            ax.c2p(2.0, 31), UP, buff=0.12)
        bars_m = VGroup()
        bars_s = VGroup()
        for i in range(30):
            y = i + 0.5
            lo, hi = lam[i] - 1.96 * se_m[i], lam[i] + 1.96 * se_m[i]
            c = th.INK_4 if lo <= 2 <= hi else th.BAD
            bars_m.add(Line(ax.c2p(lo, y), ax.c2p(hi, y), color=c, stroke_width=3))
        # Two plots side by side: model-based and sandwich intervals.
        ax2 = kit.axes([1.2, 2.8, 0.4], [0, 31, 10], width=4.6, height=3.4, x_numbers=[1.5, 2, 2.5], decimals=1)
        tgt2 = kit.vline(ax2, 2.0, 31, color=th.INK_2, dashed=False)
        # Rebuild the sandwich bars in ax2 coordinates.
        bars_s = VGroup()
        for i in range(30):
            y = i + 0.5
            lo, hi = lam[i] - 1.96 * se_s[i], lam[i] + 1.96 * se_s[i]
            c2 = self.color if lo <= 2 <= hi else th.BAD
            bars_s.add(Line(ax2.c2p(lo, y), ax2.c2p(hi, y), color=c2, stroke_width=3))
        t1 = kit.label("Model-based", size=th.SIZE_LABEL, color=th.INK_2)
        t2 = kit.label("Sandwich", size=th.SIZE_LABEL, color=self.color)
        pl1 = VGroup(VGroup(ax, tgt, bars_m), t1).arrange(DOWN, buff=0.25)
        pl2 = VGroup(VGroup(ax2, tgt2, bars_s), t2).arrange(DOWN, buff=0.25)
        plots = VGroup(pl1, pl2).arrange(RIGHT, buff=0.5)
        facts = VGroup(
            kit.prose(r"Gamma($\tfrac12$, 1) data, exponential model: $\hat\lambda = 1/\bar X \to 2$.",
                      size=th.SIZE_SMALL, width=5.4),
            kit.formula(r"\frac{1}{\mu^2} = 4 \quad\text{versus}\quad \frac{\sigma^2}{\mu^4} = 8",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"Theory: model $0.834$, sandwich $0.95$. One simulation (4000 runs, $n = 400$): "
                r"$0.83$ and $0.95$.", size=th.SIZE_SMALL,
                      color=self.color, width=5.4),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plots, facts).arrange(RIGHT, buff=0.5)
        top_cap = VGroup(row)
        self.place(top_cap)
        with self.narrate(
            "Take the log density as the criterion, and let the data come from outside the model. "
            "The estimator converges to the Kullback–Leibler projection of the truth onto the model. "
            "The sandwich theorem still applies, with A the mean second derivative and B the mean squared score. "
            "Under a correct model, A equals minus B, and the sandwich collapses to the inverse information. "
            "Otherwise it does not. "
            "Fit an exponential model to Gamma data with shape one half and rate 1. "
            "The estimator is one over x bar, and it converges to 2. "
            "The model claims variance 4, but the sandwich gives 8. "
            "Thirty simulated intervals show the damage, with the misses in red. "
            "Theory says the model interval covers 83 percent of the time, and the sandwich interval 95. "
            "In one simulation of 4000 samples of 400, this lecture's own run, the model interval covered "
            "about 83 percent and the sandwich interval about 95."
        ) as t:
            self.play(Create(ax), Create(ax2), Create(tgt), Create(tgt2), run_time=1.0)
            t.wait_until("Fit an exponential")
            self.play(FadeIn(facts[0]), run_time=0.7)
            t.wait_until("The model claims")
            self.play(Write(facts[1]), run_time=1.2)
            t.wait_until("Thirty simulated")
            self.play(FadeIn(t1), FadeIn(t2), LaggedStart(*[Create(b) for b in bars_m], lag_ratio=0.03),
                      LaggedStart(*[Create(b) for b in bars_s], lag_ratio=0.03), run_time=2.2)
            t.wait_until("Theory says")
            self.play(FadeIn(facts[2]), run_time=0.8)

    def delta_method(self):
        self.slide("delta-method", "The functional delta method",
                   book_section="s-the-functional-delta-method-and-influence-functions")
        thm = kit.callout(
            "theorem",
            kit.formula(
                r"\sqrt n\big(T(\hat F_n) - T(F)\big) \xrightarrow{d} T'_F(\mathbb B\circ F)",
                size=th.SIZE_MATH_SMALL),
            self.tier,
            title="Functional delta method",
            width=10.4,
        )
        cond = kit.prose(r"$T$ Hadamard differentiable at $F$, tangentially to a set containing the paths of "
                         r"$\mathbb B\circ F$. For the quantile, $f(\xi_p) > 0$.", size=th.SIZE_SMALL, color=th.INK_2, width=11.6)
        d = kit.Derivation(
            [
                r"T'_F(h) = \int \mathrm{IF}\,dh \;\Rightarrow\; T(\hat F_n) - T(F) = \frac1n\sum_{i=1}^n "
                r"\mathrm{IF}(X_i) + o_p(n^{-1/2})",
                r"\text{asymptotic variance } \mathbb E\,\mathrm{IF}(X)^2, \qquad \mathrm{IF} = -A^{-1}\psi_{\theta_0} "
                r"\text{ for a Z-estimator}",
                r"p\text{th quantile: } T'_F(h) = -\frac{h(\xi_p)}{f(\xi_p)}, \quad \operatorname{Var}\mathbb B(p) = "
                r"p(1-p) \;\Rightarrow\; \frac{p(1-p)}{f(\xi_p)^2}",
            ],
            size=th.SIZE_MATH_SMALL - 8,
            buff=0.4,
        )
        col = VGroup(thm, cond, d).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Many estimators are a functional of the empirical distribution function. "
            "If the functional is Hadamard differentiable at F, tangentially to a set that contains the bridge paths, Donsker's theorem plus a chain rule gives its limit. "
            "The random direction, root n times the gap, stands in for a fixed direction, and the limit is the "
            "derivative applied to the bridge. "
            "When the derivative is an integral against the influence function, the estimator is asymptotically "
            "linear. "
            "Its variance is the mean squared influence function. "
            "For a Z-estimator, the influence function is minus A inverse psi, which reproduces the sandwich. "
            "For a quantile with positive density there, the derivative is minus h at the quantile over f, "
            "and the bridge variance p times one minus p gives the familiar formula. "
            "Applied conditionally on the data, the same derivative proves the bootstrap consistent."
        ) as t:
            self.play(FadeIn(thm), run_time=1.0)
            t.wait_until("The random direction")
            self.play(FadeIn(cond), run_time=0.8)
            t.wait_until("When the derivative")
            self.play(d.show(0), run_time=1.6)
            t.wait_until("Its variance is")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("For a quantile")
            self.play(d.show(2), run_time=1.6)

    def bites(self):
        self.slide("where-it-bites", "Where the conditions bite",
                   book_section="s-where-the-conditions-bite")
        ax = kit.axes([0, 8, 2], [-0.1, 0.5, 0.1], width=3.6, height=2.4, x_numbers=[0, 4, 8], show_y_axis=False)
        base = ax.plot(lambda x: -x * x * np.exp(-x * x) if x < 5 else 0.0, x_range=[0, 8, 0.01], color=th.INK_3,
                       stroke_width=th.STROKE_CURVE)
        tent_x = 6
        tent_h = 0.4
        tent = VMobject(color=self.color, stroke_width=th.STROKE_CURVE)
        tent.set_points_as_corners([ax.c2p(tent_x - 1, 0), ax.c2p(tent_x, tent_h), ax.c2p(tent_x + 1, 0)])
        tl = kit.math_label(r"\text{tent of height } 1/n", size=th.SIZE_LABEL, color=self.color).next_to(
            tent, UP, buff=0.12)
        plot = VGroup(ax, base, tent, tl)
        items = kit.bullets(
            [
                r"\textbf{Too rich}: finite subsets of $\mathbb R$ and continuous $P$ give $\mathbb P_n(C) = 1$, "
                r"$P(C) = 0$, so the supremum is 1 for every $n$.",
                r"\textbf{No separation}: a tent of height $1/n$ gives $\sup|M_n - M| = 1/n$, but every maximiser "
                r"lies in $[n-1, n+1]$.",
                r"\textbf{Estimated parameters}: the Lilliefors 95\% point is about $0.9$, not $1.358$.",
                r"\textbf{Not differentiable}: the sample maximum is not Hadamard differentiable, and the "
                r"bootstrap repeats it with probability $1 - e^{-1} = 0.632$.",
            ],
            size=th.SIZE_SMALL,
            width=8.4,
            buff=0.24,
            marker_color=self.color,
        )
        row = VGroup(plot, items).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Each condition earns its place. "
            "A class can be too rich. "
            "Let it be all finite subsets of the line, with a continuous P. "
            "The sample itself is in the class, so the sample average is 1 and the probability is 0, at every n. "
            "Uniform convergence needs separation too. "
            "Add a tent of height one over n far out on the axis. "
            "The criterion converges uniformly, yet every maximiser sits under the tent. "
            "Estimated parameters change the limit. "
            "Testing normality with fitted parameters pulls the 95 percent point down to about 0.9, so using "
            "1.358 rejects a true null far less than 5 percent of the time. "
            "And a functional that is not differentiable fails outright. "
            "The sample maximum is not Hadamard differentiable and has a non-Gaussian limit. "
            "The bootstrap resample repeats the sample's maximum with probability 0.632, so the bootstrap fails."
        ) as t:
            self.play(Create(ax), Create(base), run_time=1.0)
            t.wait_until("A class can be too rich")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Uniform convergence needs")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Add a tent")
            self.play(Create(tent), FadeIn(tl), run_time=1.2)
            t.wait_until("Estimated parameters")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("And a functional")
            self.play(FadeIn(items[3], shift=RIGHT * 0.15), run_time=0.8)
