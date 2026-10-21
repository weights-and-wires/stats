"""Chapter 27b, postgraduate tier: GEV and GPD laws, return levels, the Hill estimator, heavy tails.

Teaches from content/chapters/27b-extremes-and-heavy-tails/postgrad.md.
Checked with numpy and scipy:
- Return levels, GEV with mu = 40, sigma = 10, xi = 0.1: for T = 100, y_p =
  -log(0.99) = 0.01005, y_p^(-0.1) = 1.584, z_p = 98.4 mm; Gumbel 86.0 mm.
  For T = 1000, GEV 139.5 mm, Gumbel 109.1 mm. 1 - 0.99^50 = 0.395.
- Small Hill case: sum of log(x / 10) over 8.0 losses is 4.221, gamma-hat =
  0.528, alpha-hat = 1.90, gamma-hat / sqrt(8) = 0.187.
- Hill simulation, |t_3|, n = 2000, 2000 repetitions, seed 1 (the chapter's
  script): k = 10, 50, 100, 200, 400, 800 give bias 0.008, 0.026, 0.044,
  0.074, 0.136, 0.283; sd 0.108, 0.048, 0.036, 0.026, 0.021, 0.019; RMSE 0.108,
  0.055, 0.056, 0.078, 0.137, 0.283.
- Normal block maxima: b_365 = Phi^-1(1 - 1/365) = 2.777; skewness of the
  maximum of 365 standard normals 0.74 (40000 draws) against the Gumbel's
  1.1395; a GEV fit returns xi-hat = -0.081.
- Mean excess of |t_3|: gamma = 1/3, so the large-v slope xi/(1 - xi) = 0.5.
- Regime table: alpha = 1.5 gives n^(1 - 1/alpha) = n^(1/3) growth, so the
  error shrinks like n^(-1/3); ten times the accuracy costs 10^3 times the data.
- The mean of Pareto(alpha) with F-bar = x^(-alpha), x >= 1, is alpha/(alpha - 1):
  3 for alpha = 1.5, 1.5 for alpha = 3 (the running-mean picture, seeds 2701, 2702).
"""

import re

import numpy as np
from manim import *
from scipy import stats

import kit
from kit import theme as th
from kit.narration import spoken, split_sentences

_NAMES = [
    ("Fréchet", "Fray-shay"),
    ("Weibull", "Vy-bull"),
    ("Gnedenko", "Gner-nay-denko"),
    ("Rényi", "Ren-yee"),
    ("Pickands", "Pickands"),
    ("Fisher–Tippett–Gnedenko", "Fisher Tippett Gner-nay-denko"),
]


def _say(text: str) -> str:
    """The spoken form: the kit's rules, then proper names the voice mangles."""
    out = []
    for s in split_sentences(text):
        v = spoken(s)
        for a, b in _NAMES:
            v = v.replace(a, b)
        out.append(v)
    return " ".join(out)


def _gev_pdf(x, xi, mu=0.0, sigma=1.0):
    return stats.genextreme.pdf(x, -xi, loc=mu, scale=sigma)


def _zp(p, mu, sigma, xi):
    y = -np.log(1 - p)
    if xi == 0:
        return mu - sigma * np.log(y)
    return mu - (sigma / xi) * (1 - y ** (-xi))


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Extremes and heavy tails. "
                "How do you estimate the size of a flood bigger than any you have ever recorded?"
            )
        )
        self.maximum()
        self.gev()
        self.types_proof()
        self.domains()
        self.block_maxima()
        self.return_levels()
        self.gpd()
        self.threshold()
        self.hill()
        self.hill_example()
        self.hill_tradeoff()
        self.heavy_mean()
        self.where_it_bites()
        self.closing_slide(
            [
                r"Maxima: normalise, and only the GEV family can appear.",
                r"Excesses over a high threshold are generalised Pareto, with the same $\xi$.",
                r"A small shape moves long return levels by tens of units.",
                r"A tail index below 2 breaks the $\sqrt{n}$ rule for averages.",
            ],
            narration=(
                "Here is what to keep. "
                "Normalised maxima can only converge to the generalised extreme value family, and one number, xi, "
                "says how heavy the tail is. "
                "Excesses over a high threshold follow the generalised Pareto law, with the same xi. "
                "A shape barely distinguishable from zero moves long return levels by tens of units. "
                "And a tail index below 2 takes away the root n rule that every earlier chapter relied on."
            ),
            stepping_up=(
                "The chapter has no research lecture. The subject continues with point-process views of "
                "exceedances, multivariate extremes, and max-stable processes."
            ),
            book_section="s-stepping-up",
        )

    def narrate_say(self, text: str):
        return self.narrate(text, say=_say(text))

    # --------------------------------------------------------------------

    def maximum(self):
        self.slide("the-maximum", "The maximum needs a normalisation",
                   book_section="s-the-distribution-of-the-maximum")
        f1 = kit.formula(r"P(M_n \le x) = F(x)^n", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"n\,\bar F(a_n x + b_n) \to -\log G(x)", size=th.SIZE_MATH_SMALL, color=self.color)
        top = VGroup(f1, f2).arrange(RIGHT, buff=1.2)

        ax1 = kit.axes([0, 10, 2], [0, 1.05, 0.5], width=5.6, height=2.5, show_y_axis=False,
                       x_numbers=[0, 2, 4, 6, 8, 10])
        cols = [th.INK_4, self.colors[2], self.colors[1], self.color]
        curves = [
            ax1.plot(lambda x, n=n: float((1 - np.exp(-max(x, 0))) ** n), x_range=[0, 10, 0.025],
                     color=c, stroke_width=th.STROKE_CURVE)
            for n, c in zip([1, 10, 100, 1000], cols)
        ]
        t1 = kit.label("Raw maximum, n = 1, 10, 100, 1000", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(VGroup(ax1, *curves), t1).arrange(DOWN, buff=0.2)

        ax2 = kit.axes([-3, 6, 1], [0, 0.42, 0.1], width=5.6, height=2.5, show_y_axis=False,
                       x_numbers=[-2, 0, 2, 4, 6])
        gum = kit.density(ax2, lambda x: np.exp(-x) * np.exp(-np.exp(-x)), color=th.INK_4, fill_opacity=0)
        logn = ValueTracker(0.0)

        def g_n():
            n = float(np.exp(logn.get_value()))
            lo = max(-np.log(n) + 1e-6, -3)
            return kit.density(ax2, lambda x: np.exp(-x) * (1 - np.exp(-x) / n) ** (n - 1),
                               x_range=[lo, 6], color=self.color, fill_opacity=0.12)

        live = always_redraw(g_n)
        t2 = kit.prose(r"$M_n - \log n$ settles on the Gumbel curve", size=th.SIZE_LABEL, color=th.INK_3,
                       width=None)
        right = VGroup(VGroup(ax2, gum), t2).arrange(DOWN, buff=0.2)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        ex = kit.prose(r"Pareto $\bar F = x^{-\alpha}$: $b_n = 0$, $a_n = n^{1/\alpha}$. "
                       r"Uniform on $(0,1)$: $b_n = 1$, $a_n = 1/n$.", size=th.SIZE_SMALL, color=th.INK_3,
                       width=None)
        col = VGroup(top, row, ex).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate_say(
            "For independent observations with distribution function F, the maximum is at most x exactly when "
            "every observation is. "
            "So its distribution function is F of x to the power n. "
            "For the exponential, the curves march to the right and never settle. "
            "The raw maximum has a degenerate limit. "
            "So ask, as for the sample mean, whether constants a n and b n exist that give a non-degenerate "
            "limit G. "
            "Subtract log n from the exponential maximum, and it settles on the Gumbel curve. "
            "Equivalently, n times the tail probability at a n x plus b n must converge to minus log G of x. "
        ) as t:
            self.play(Write(f1), run_time=1.0)
            t.wait_until("For the exponential")
            self.play(Create(ax1), run_time=0.6)
            for c in curves:
                self.play(Create(c), run_time=0.8)
            self.play(FadeIn(t1), run_time=0.4)
            t.wait_until("So ask")
            self.play(Create(ax2), Create(gum.curve), run_time=0.8)
            t.wait_until("Subtract log n")
            self.add(live)
            self.play(FadeIn(t2), logn.animate.set_value(float(np.log(100))), run_time=3.0)
            t.wait_until("Equivalently")
            self.play(Write(f2), FadeIn(ex), run_time=1.4)

    def gev(self):
        self.slide("gev", "The Fisher–Tippett–Gnedenko theorem",
                   book_section="s-the-fisher-tippett-gnedenko-theorem")
        eq = kit.formula(
            r"G(z) = \exp\left\{-\left[1 + \xi\,\frac{z - \mu}{\sigma}\right]_+^{-1/\xi}\right\}",
            size=th.SIZE_MATH_SMALL - 6,
        )
        body = VGroup(
            kit.prose(r"If $(M_n - b_n)/a_n \xrightarrow{d} G$, non-degenerate, then $G$ is GEV:", size=th.SIZE_SMALL, width=11.2),
            eq,
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        box = kit.callout("theorem", body, self.tier, width=12.4)
        box.scale(0.9)

        ax = kit.axes([-3, 6, 1], [0, 0.55, 0.1], width=7.4, height=2.5, show_y_axis=False,
                      x_numbers=[-2, 0, 2, 4, 6])
        spec = [(0.5, self.colors[1]), (0.0, self.color), (-0.5, self.colors[2])]
        dens = [None, kit.density(ax, lambda x: _gev_pdf(x, 0.0), fill_opacity=0.0, color=spec[1][1]), None]
        # The xi = -0.5 density has endpoint at mu - sigma/xi = 2; xi = 0.5 starts at -2.
        dens[0] = kit.density(ax, lambda x: _gev_pdf(x, 0.5), x_range=[-1.99, 6], color=spec[0][1], fill_opacity=0.0)
        dens[2] = kit.density(ax, lambda x: _gev_pdf(x, -0.5), x_range=[-3, 1.999], color=spec[2][1], fill_opacity=0.0)
        key = kit.legend([
            (r"\xi = 0.5\ \text{Fr\'echet: power tail}", spec[0][1]),
            (r"\xi = 0\ \text{Gumbel: light tail}", spec[1][1]),
            (r"\xi = -0.5\ \text{reversed Weibull: endpoint } 2", spec[2][1]),
        ])
        low = VGroup(VGroup(ax, *dens), key).arrange(RIGHT, buff=0.5)
        col = VGroup(box, low).arrange(DOWN, buff=0.25)
        self.place(col)
        with self.narrate_say(
            "Here is the theorem that makes extrapolation possible. "
            "If the normalised maximum has a non-degenerate limit G, then G is a generalised extreme value "
            "distribution. "
            "It has a location μ, a scale σ, and one shape parameter, xi. "
            "When xi is positive, the tail is a power law, and the type is Fréchet. "
            "When xi is zero, read the formula as a limit, and the type is Gumbel, with a light tail. "
            "When xi is negative, there is a finite endpoint, and the type is reversed Weibull. "
        ) as t:
            self.play(FadeIn(box, shift=UP * 0.1), run_time=1.2)
            t.wait_until("It has a location")
            self.play(Create(ax), run_time=0.6)
            t.wait_until("When xi is positive")
            self.play(Create(dens[0].curve), FadeIn(key[0]), run_time=1.0)
            t.wait_until("When xi is zero")
            self.play(Create(dens[1].curve), FadeIn(key[1]), run_time=1.0)
            t.wait_until("When xi is negative")
            self.play(Create(dens[2].curve), FadeIn(key[2]), run_time=1.0)

    def types_proof(self):
        self.slide("types-proof", "Why only this family: max-stability",
                   book_section="s-the-fisher-tippett-gnedenko-theorem")
        top = kit.prose(
            r"\textbf{Convergence to types.} If two normalisations of one sequence converge to non-degenerate "
            r"$G$ and $G^*$, then $G^*(x) = G(Ax + B)$ for some $A > 0$ and $B$.",
            size=th.SIZE_SMALL, width=12.4,
        )
        d = kit.Derivation(
            [
                r"P(M_{nk} \le x) &= \left(F(x)^n\right)^k",
                r"\text{normalised by } (a_n, b_n):\ &\to G^k",
                r"\text{normalised by } (a_{nk}, b_{nk}):\ &\to G",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        end = kit.formula(r"G^k(A_k x + B_k) = G(x) \quad \text{for every } k", size=th.SIZE_MATH_SMALL,
                          color=self.color)
        tag = kit.prose(r"max-stable: solving this equation gives exactly the GEV family", size=th.SIZE_SMALL,
                        color=th.INK_2, width=None)
        col = VGroup(top, d, end, tag).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate_say(
            "The proof rests on convergence to types. "
            "If one sequence converges under two normalisations to non-degenerate limits, the limits differ "
            "only by a change of location and scale. "
            "Take n k observations. "
            "Their maximum has distribution function F to the n, all to the k. "
            "So under the normalisation for n, it converges to G to the k. "
            "Under the normalisation for n k, it converges to G itself. "
            "By convergence to types, G to the k at A k x plus B k equals G of x, for every k. "
            "A distribution with this property is max-stable, and solving the functional equation gives exactly "
            "the GEV family."
        ) as t:
            self.play(FadeIn(top), run_time=0.8)
            t.wait_until("Take n k")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("So under the normalisation for n,")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Under the normalisation for n k")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("By convergence to types, G")
            self.play(Write(end), run_time=1.4)
            t.wait_until("A distribution with")
            self.play(FadeIn(tag), run_time=0.8)

    def domains(self):
        self.slide("domains", "Domains of attraction", book_section="s-domains-of-attraction")
        tab = kit.table(
            [
                [r"$\xi > 0$", r"$x_F = \infty$, $\bar F$ regularly varying, index $-1/\xi$",
                 r"Pareto, $t_\nu$, Cauchy"],
                [r"$\xi < 0$", r"$x_F < \infty$, $\bar F(x_F - 1/x)$ regularly varying, index $1/\xi$",
                 r"uniform, beta"],
                [r"$\xi = 0$", r"$\bar F(t + x f(t))/\bar F(t) \to e^{-x}$ as $t \to x_F$",
                 r"normal, exponential, gamma"],
            ],
            header=["Shape", "Gnedenko's condition on $F$", "Examples"],
            size=th.SIZE_SMALL - 2,
            col_gap=0.5,
            row_gap=0.4,
        )
        note = kit.prose(r"Not every $F$ has a limit: a discrete law needs $P(X = x)/P(X \ge x) \to 0$, "
                         r"which the Poisson and geometric fail.", size=th.SIZE_SMALL, color=th.INK_3, width=12.2)
        col = VGroup(tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate_say(
            "A distribution F lies in the domain of attraction of a GEV when its normalised maxima converge "
            "to it. "
                        "For positive xi, the upper endpoint is infinite and the tail is regularly varying with index "
            "minus 1 over xi. The Pareto, the Student t, and the Cauchy live here. "
            "For negative xi, the endpoint is finite, and the uniform and the beta live here. "
            "For xi equal to zero, a ratio of tail probabilities must converge to e to the minus x. "
            "The normal, exponential, and gamma all satisfy it. "
            "Not every distribution has a limit: the Poisson and geometric, for instance, do not."
        ) as t:
            self.play(FadeIn(VGroup(*tab.cells[0])), *[FadeIn(r) for r in tab.rules], run_time=0.8)
            t.wait_until("For positive xi")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("For negative xi")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=1.0)
            t.wait_until("For xi equal to zero")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=1.0)
            t.wait_until("Not every distribution")
            self.play(FadeIn(note), run_time=0.8)

    def block_maxima(self):
        self.slide("block-maxima", "Block maxima and maximum likelihood",
                   book_section="s-block-maxima-and-maximum-likelihood")
        top = kit.prose(r"Fit the GEV to $m$ block maxima $z_1,\dots,z_m$, with $t_i = 1 + \xi(z_i - \mu)/\sigma$:",
                        size=th.SIZE_SMALL, width=12.4)
        ll = kit.formula(
            r"\ell(\mu,\sigma,\xi) = -m\log\sigma - \left(1 + \tfrac{1}{\xi}\right)\sum_{i=1}^m \log t_i"
            r" - \sum_{i=1}^m t_i^{-1/\xi}",
            size=th.SIZE_MATH_SMALL - 4,
        )
        cond = kit.prose(r"valid when every $t_i > 0$: the support depends on the parameters.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=None)
        line = NumberLine(x_range=[-1.5, 1.0, 0.5], length=9.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_ticks=False)

        def seg(a, b, color):
            return Line(line.n2p(a), line.n2p(b), color=color, stroke_width=14).set_opacity(0.9)

        s1 = seg(-1.5, -1.0, th.BAD)
        s2 = seg(-1.0, -0.5, th.WARN)
        s3 = seg(-0.5, 1.0, th.GOOD)
        ticks = VGroup(*[kit.math_label(tex, size=th.SIZE_LABEL).next_to(line.n2p(v), DOWN, buff=0.45)
                         for tex, v in [(r"-1", -1.0), (r"-\tfrac12", -0.5), (r"0", 0.0)]])
        ticks.add(kit.math_label(r"\xi", size=th.SIZE_LABEL).next_to(line.n2p(1.0), DOWN, buff=0.45))
        r1 = kit.prose(r"$\xi < -1$: likelihood unbounded", size=th.SIZE_LABEL, color=th.BAD, width=None)
        r2 = kit.prose(r"$-1 < \xi < -\tfrac12$: non-standard rate", size=th.SIZE_LABEL, color=th.WARN, width=None)
        r3 = kit.prose(r"$\xi > -\tfrac12$: asymptotically normal and efficient", size=th.SIZE_LABEL, color=th.GOOD,
                       width=None)
        r1.next_to(line.n2p(-1.25), UP, buff=1.5).align_to(line, LEFT)
        r2.next_to(line.n2p(-0.75), UP, buff=0.95).align_to(line, LEFT).shift(RIGHT * 1.2)
        r3.next_to(line.n2p(0.3), UP, buff=0.4).align_to(line, RIGHT)
        scale = VGroup(line, s1, s2, s3, ticks, r1, r2, r3)
        trade = kit.prose(r"Longer blocks make the GEV more accurate but leave fewer maxima.",
                          size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(top, ll, cond, scale, trade).arrange(DOWN, buff=0.38)
        self.place(col)
        with self.narrate_say(
            "To use the theorem, split the data into blocks, usually years, and fit the GEV to the block "
            "maxima by maximum likelihood. "
            "This is the log-likelihood, valid when every t i is positive. "
            "Because the support depends on the parameters, the usual regularity conditions fail, and Smith "
            "showed in 1985 what survives. "
            "For xi above minus one half, the estimator is asymptotically normal and efficient. "
            "For xi between minus 1 and minus one half, it converges at a non-standard rate. "
            "For xi below minus 1, the likelihood is unbounded. "
            "Long blocks make the GEV accurate but leave few maxima. "
        ) as t:
            self.play(FadeIn(top), run_time=0.8)
            t.wait_until("This is the log-likelihood")
            self.play(Write(ll), FadeIn(cond), run_time=1.6)
            t.wait_until("Because the support")
            self.play(Create(line), FadeIn(ticks), run_time=0.8)
            t.wait_until("For xi above")
            self.play(Create(s3), FadeIn(r3), run_time=0.9)
            t.wait_until("For xi between")
            self.play(Create(s2), FadeIn(r2), run_time=0.9)
            t.wait_until("For xi below minus 1, the")
            self.play(Create(s1), FadeIn(r1), run_time=0.9)
            t.wait_until("Long blocks")
            self.play(FadeIn(trade), run_time=0.8)

    def return_levels(self):
        self.slide("return-levels", "Return levels: a small shape, a large difference",
                   book_section="s-return-levels-and-return-periods")
        f = kit.formula(
            r"z_p = \mu - \frac{\sigma}{\xi}\left(1 - y_p^{-\xi}\right), \quad y_p = -\log(1 - p), \quad "
            r"T = 1/p",
            size=th.SIZE_MATH_SMALL - 2,
        )
        ax = kit.axes([0.3, 3.1, 1], [40, 150, 20], width=5.6, height=3.0, y_numbers=[40, 80, 120])
        xt = VGroup(*[kit.math_label(s, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(v, 40), DOWN, buff=0.16)
                      for s, v in [("10", 1), ("100", 2), ("1000", 3)]])
        xl = kit.math_label(r"T\ (\text{years})", size=th.SIZE_LABEL).next_to(ax.c2p(3.1, 40), DOWN, buff=0.5)
        xl.align_to(ax.c2p(3.1, 40), RIGHT)
        ps = np.linspace(0.3, 3.0, 120)
        gev = ax.plot(lambda v: float(_zp(10.0 ** -v, 40, 10, 0.1)), x_range=[0.3, 3.0, 0.02], color=self.color,
                      stroke_width=th.STROKE_CURVE)
        gum = ax.plot(lambda v: float(_zp(10.0 ** -v, 40, 10, 0.0)), x_range=[0.3, 3.0, 0.02], color=th.INK_4,
                      stroke_width=th.STROKE_CURVE)
        dots = VGroup(*[Dot(ax.c2p(v, z), radius=0.08, color=c)
                        for v, z, c in [(2, 98.4, self.color), (2, 86.0, th.INK_4),
                                        (3, 139.5, self.color), (3, 109.1, th.INK_4)]])
        vals = VGroup(
            kit.label("98.4", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(2, 98.4), UP, buff=0.12),
            kit.label("86.0", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(2, 86.0), DOWN, buff=0.12),
            kit.label("139.5", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(3, 139.5), LEFT, buff=0.12),
            kit.label("109.1", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(3, 109.1), DOWN, buff=0.12).shift(LEFT * 0.25),
        )
        key = kit.legend([(r"\text{GEV},\ \xi = 0.1", self.color), (r"\text{Gumbel},\ \xi = 0", th.INK_4)])
        key.next_to(ax.c2p(0.4, 148), RIGHT, buff=0.1)
        plot = VGroup(ax, xt, xl, gev, gum, dots, vals, key)
        side = VGroup(
            kit.prose(r"Rainfall: $\hat\mu = 40$, $\hat\sigma = 10$, $\hat\xi = 0.1$ ($z_p$ in mm).",
                      size=th.SIZE_SMALL, width=5.0),
            kit.prose(r"$T = 100$: $y_p = 0.01005$, $y_p^{-0.1} = 1.584$, so $\hat z_p = 98.4$ mm.",
                      size=th.SIZE_SMALL, width=5.0, color=self.color),
            kit.prose(r"Gumbel: $40 + 10 \times 4.600 = 86.0$ mm.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(r"In 50 years, an exceedance has probability $1 - 0.99^{50} \approx 0.395$.",
                      size=th.SIZE_SMALL, width=5.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        col = VGroup(f, row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate_say(
            "The return level z p is the value that a block maximum exceeds with probability p. "
            "Take a GEV fitted to annual maximum daily rainfall, with μ equal to 40 millimetres, σ equal to 10, "
            "and xi equal to 0.1. "
            "For a 100-year level, the formula gives 98.4 millimetres. "
            "A Gumbel model with the same μ and σ gives 86.0. "
            "At 1000 years, the two give 139.5 and 109.1. "
            "A shape barely distinguishable from zero moves long return levels by tens of millimetres. "
            "And over 50 years, a 100-year level is exceeded with probability 0.395."
        ) as t:
            self.play(Write(f), run_time=1.6)
            t.wait_until("Take a GEV")
            self.play(Create(ax), FadeIn(xt), FadeIn(xl), FadeIn(side[0]), run_time=0.9)
            t.wait_until("For a 100-year")
            self.play(Create(gev), FadeIn(key[0]), run_time=1.2)
            self.play(FadeIn(dots[0]), FadeIn(vals[0]), FadeIn(side[1]), run_time=0.6)
            t.wait_until("A Gumbel model")
            self.play(Create(gum), FadeIn(key[1]), run_time=1.0)
            self.play(FadeIn(dots[1]), FadeIn(vals[1]), FadeIn(side[2]), run_time=0.6)
            t.wait_until("At 1000 years")
            self.play(FadeIn(dots[2]), FadeIn(vals[2]), FadeIn(dots[3]), FadeIn(vals[3]), run_time=0.8)
            t.wait_until("A shape barely")
            self.pause(0.4)
            t.wait_until("And over 50")
            self.play(FadeIn(side[3]), run_time=0.8)

    def gpd(self):
        self.slide("gpd", "Peaks over threshold: the generalised Pareto law",
                   book_section="s-peaks-over-threshold-and-the-generalised-pareto-distribution")
        thm = kit.callout(
            "theorem",
            kit.formula(
                r"\sup_y \left| P(X - u \le y \mid X > u) - H_{\xi,\sigma(u)}(y) \right| \to 0, \quad "
                r"H_{\xi,\sigma}(y) = 1 - \left(1 + \tfrac{\xi y}{\sigma}\right)_+^{-1/\xi}",
                size=th.SIZE_MATH_SMALL - 6,
            ),
            self.tier,
            title="Pickands–Balkema–de Haan, as $u \\to x_F$",
            width=12.6,
        )
        ax = kit.axes([0, 10, 2], [0, 0.55, 0.1], width=6.6, height=2.3, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8, 10])
        xi, s0, v = 0.25, 1.0, 2.0
        h0 = kit.density(ax, lambda x: stats.genpareto.pdf(x, xi, scale=s0), x_range=[0, 10], color=self.color,
                         fill_opacity=0.12)
        sv = s0 + xi * v
        h1 = kit.density(ax, lambda x: stats.genpareto.pdf(x - v, xi, scale=sv) * (sv > 0), x_range=[v, 10],
                         color=self.colors[1], fill_opacity=0.12)
        cut = kit.vline(ax, v, 0.5, color=th.INK_3)
        l0 = kit.math_label(r"\text{over } u:\ \sigma_u", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(4.4, 0.5))
        l1 = kit.math_label(r"\text{over } v:\ \sigma_u + \xi(v - u)", size=th.SIZE_LABEL,
                            color=self.colors[1]).move_to(ax.c2p(6.6, 0.3))
        plot = VGroup(ax, h0, h1, cut, l0, l1)
        side = VGroup(
            kit.prose(r"Threshold stable: the same $\xi$, a larger scale.", size=th.SIZE_SMALL, width=5.0),
            kit.formula(r"x_m = u + \frac{\sigma_u}{\xi}\left[(m\,\zeta_u)^{\xi} - 1\right]",
                        size=th.SIZE_MATH_SMALL - 4, color=self.color),
            kit.prose(r"$\zeta_u = P(X > u)$, estimated by the proportion above $u$.", size=th.SIZE_LABEL,
                      color=th.INK_3, width=5.0),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        col = VGroup(thm, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate_say(
            "Peaks over threshold keeps every observation above a high threshold u, and models the excess. "
            "The Pickands–Balkema–de Haan theorem says that F is in the domain of attraction of the GEV with "
            "shape xi if and only if the excess over u converges to a generalised Pareto law. "
                        "The generalised Pareto is threshold stable. "
            "Excesses over a higher threshold v keep the same xi, with scale σ u plus xi times v minus u. "
            "Estimate the exceedance probability by the proportion above u, and the level exceeded once in m "
            "observations is x m."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.2)
            t.wait_until("The generalised Pareto is threshold stable")
            self.play(Create(ax), Create(h0.curve), FadeIn(h0.area), FadeIn(l0), run_time=1.2)
            t.wait_until("Excesses over a higher")
            self.play(Create(cut), run_time=0.5)
            self.play(Create(h1.curve), FadeIn(h1.area), FadeIn(l1), FadeIn(side[0]), run_time=1.2)
            t.wait_until("Estimate the exceedance")
            self.play(Write(side[1]), FadeIn(side[2]), run_time=1.4)

    def threshold(self):
        self.slide("threshold", "Choosing the threshold",
                   book_section="s-choosing-the-threshold")
        f = kit.formula(
            r"e(v) = \mathbb{E}[X - v \mid X > v] = \frac{\sigma_u + \xi(v - u)}{1 - \xi}, \quad v > u,\ \xi < 1",
            size=th.SIZE_MATH_SMALL - 4,
        )
        r = kit.rng(2701)
        x = np.abs(r.standard_t(3, size=4000))
        vs = np.linspace(0.2, 6.0, 40)
        me = np.array([(x[x > v] - v).mean() for v in vs])
        ax = kit.axes([0, 6, 1], [0, 3.2, 1], width=6.4, height=3.0, x_numbers=[0, 2, 4, 6], y_numbers=[0, 1, 2, 3],
                      x_label=r"v", y_label=r"\hat e(v)")
        dots = kit.scatter(ax, vs, me, color=self.color, radius=0.06, opacity=0.85)
        ref = DashedLine(ax.c2p(3, 1.5), ax.c2p(6, 3.0), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        tag = kit.math_label(r"\text{slope } \xi/(1-\xi) = \tfrac12", size=th.SIZE_LABEL, color=th.INK_3).move_to(
            ax.c2p(2.3, 2.6))
        plot = VGroup(ax, dots, ref, tag)
        side = VGroup(
            kit.prose(r"Simulated illustration: sample mean excess against $v$.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(r"Take the lowest $u$ above which the plot is linear within its band.", size=th.SIZE_SMALL,
                      width=5.0, color=self.color),
            kit.prose(r"Too low biases the fit. Too high inflates its variance.", size=th.SIZE_SMALL, width=5.0,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        col = VGroup(f, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate_say(
            "Threshold stability gives the diagnostics. "
            "For xi below 1, the mean excess over v is linear in v, with slope xi over 1 minus xi. "
                        "Here is a simulated illustration, for the absolute value of a t variable with 3 degrees of freedom: xi is one third, so the slope is one half. "
            "The curve bends at low thresholds, then straightens. "
            "You choose the lowest u above which it is linear within its confidence band. "
            "A threshold that is too low biases the fit, and one that is too high inflates its variance."
        ) as t:
            self.play(Write(f), run_time=1.6)
            t.wait_until("Here is a simulated")
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            self.play(FadeIn(dots, lag_ratio=0.04), run_time=2.0)
            t.wait_until("The curve bends")
            self.play(Create(ref), FadeIn(tag), run_time=1.0)
            t.wait_until("You choose")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("A threshold that is too")
            self.play(FadeIn(side[2]), run_time=0.8)

    def hill(self):
        self.slide("hill", "Regular variation and the Hill estimator",
                   book_section="s-the-hill-estimator")
        rv = kit.callout(
            "definition",
            r"$\bar F(x) = x^{-\alpha} L(x)$ with $L$ slowly varying: $L(tx)/L(t) \to 1$. Then $\xi = 1/\alpha$, and "
            r"$\mathbb{E}[X^r] < \infty$ for $r < \alpha$, $=\infty$ for $r > \alpha$.",
            self.tier,
            title="Regularly varying with index $-\\alpha$",
            width=12.6,
            size=th.SIZE_SMALL,
        )
        h = kit.formula(
            r"\hat\gamma_k = \frac{1}{k}\sum_{i=1}^{k} \log X_{(n-i+1)} - \log X_{(n-k)}",
            size=th.SIZE_MATH_SMALL,
        )
        gam = kit.prose(r"with $\gamma = 1/\alpha$. For an exact Pareto tail it is the maximum likelihood estimator "
                        r"given the threshold $X_{(n-k)}$.", size=th.SIZE_SMALL, color=th.INK_2, width=12.4)
        thm = kit.prose(r"\textbf{Mason, 1982:} if $k \to \infty$ and $k/n \to 0$, then $\hat\gamma_k "
                        r"\xrightarrow{p} \gamma$.", size=th.SIZE_SMALL, color=self.color, width=12.4)
        col = VGroup(rv, h, gam, thm).arrange(DOWN, buff=0.38)
        self.place(col)
        with self.narrate_say(
            "Next, heavy tails. "
            "A tail is regularly varying with index minus α when it is a power times a slowly varying factor. "
            "Then xi is 1 over α, and moments below order α are finite, while moments above it are infinite. "
            "The Hill estimator of gamma, which is 1 over α, uses the k largest order statistics. "
            "It is the average log of those values, minus the log of the next one down. "
                        "Mason proved in 1982 that it is consistent, provided k grows to infinity but more slowly than n."
        ) as t:
            self.play(FadeIn(rv, shift=UP * 0.1), run_time=1.2)
            t.wait_until("The Hill estimator")
            self.play(Write(h), run_time=1.8)
            t.wait_until("Mason proved")
            self.play(FadeIn(gam), FadeIn(thm), run_time=0.8)

    def hill_example(self):
        self.slide("hill-example", "A small case: eight losses above ten",
                   book_section="s-the-hill-estimator")
        xs = [10.6, 11.4, 12.3, 13.9, 15.8, 19.2, 26.5, 41.0]
        logs = [float(np.log(v / 10)) for v in xs]
        ax = kit.axes([0, 9, 1], [0, 1.45, 0.5], width=6.0, height=3.0, show_y_axis=False)
        bars = VGroup()
        labs = VGroup()
        for i, (v, lg) in enumerate(zip(xs, logs)):
            x0 = i + 0.55
            rect = Rectangle(width=ax.x_axis.get_unit_size() * 0.7, height=ax.y_axis.get_unit_size() * lg,
                             fill_color=self.color, fill_opacity=0.55, stroke_width=0)
            rect.move_to(ax.c2p(x0, 0), aligned_edge=DOWN)
            bars.add(rect)
            labs.add(kit.label(f"{v:g}", size=th.SIZE_LABEL - 4, color=th.INK_3).next_to(ax.c2p(x0, 0), DOWN,
                                                                                         buff=0.12))
        cap = kit.prose(r"bars: $\log(X_{(n-i+1)}/10)$, for losses $10.6, \dots, 41.0$", size=th.SIZE_LABEL,
                        color=th.INK_3, width=6.2)
        left = VGroup(VGroup(ax, bars, labs), cap).arrange(DOWN, buff=0.3)
        steps = VGroup(
            kit.prose(r"The 9th largest loss is $10$.", size=th.SIZE_SMALL, width=5.6),
            kit.prose(r"The logs sum to $4.221$, so $\hat\gamma_8 = 0.528$.", size=th.SIZE_SMALL, width=5.6,
                      color=self.color),
            kit.prose(r"$\hat\alpha = 1.90$, with standard error $\hat\gamma/\sqrt 8 = 0.187$.",
                      size=th.SIZE_SMALL, width=5.6),
            kit.prose(r"Any $\alpha$ from about 1 to 6 is plausible.", size=th.SIZE_SMALL, width=5.6,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        row = VGroup(left, steps).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate_say(
            "Take a small case. "
            "The 9th largest daily loss is 10, and the 8 largest are 10.6, 11.4, 12.3, 13.9, 15.8, 19.2, 26.5, "
            "and 41. "
            "The logs of their ratios to 10 sum to 4.221. "
            "So the Hill estimate of gamma is 0.528, and the estimate of α is 1.90. "
            "The standard error is 0.187. "
            "With only 8 points, any α from about 1 to 6 remains plausible. "
        ) as t:
            self.play(Create(ax), FadeIn(steps[0]), run_time=0.8)
            t.wait_until("The 9th largest daily loss")
            self.play(FadeIn(labs), run_time=0.6)
            t.wait_until("The logs of their")
            self.play(FadeIn(bars, lag_ratio=0.15), FadeIn(cap), run_time=1.8)
            t.wait_until("So the Hill")
            self.play(FadeIn(steps[1]), run_time=0.8)
            self.play(FadeIn(steps[2]), run_time=0.8)
            t.wait_until("With only 8 points")
            self.play(FadeIn(steps[3]), run_time=0.8)

    def hill_tradeoff(self):
        self.slide("hill-tradeoff", "Choosing k: bias against variance",
                   book_section="s-the-hill-estimator")
        ks = np.array([10, 50, 100, 200, 400, 800])
        bias = np.array([0.008, 0.026, 0.044, 0.074, 0.136, 0.283])
        sd = np.array([0.108, 0.048, 0.036, 0.026, 0.021, 0.019])
        rmse = np.sqrt(bias**2 + sd**2)
        ax = kit.axes([0.9, 3.0, 1], [0, 0.32, 0.1], width=6.6, height=3.3, y_numbers=[0, 0.1, 0.2, 0.3],
                      decimals=1)
        ax.number_labels.set_opacity(1)
        xt = VGroup(*[kit.math_label(s, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(v, 0), DOWN, buff=0.16)
                      for s, v in [("10", 1), ("100", 2), ("1000", 3)]])
        xl = kit.math_label(r"k", size=th.SIZE_LABEL).next_to(ax.c2p(3.0, 0), DOWN, buff=0.5)
        xl.align_to(ax.c2p(3.0, 0), RIGHT)

        def curve(vals, color):
            pts = [ax.c2p(float(np.log10(k)), float(v)) for k, v in zip(ks, vals)]
            line_ = VMobject(color=color, stroke_width=th.STROKE_CURVE).set_points_smoothly(pts)
            dots_ = VGroup(*[Dot(p, radius=0.07, color=color) for p in pts])
            return VGroup(line_, dots_)

        cb, cs, cr = curve(bias, self.colors[1]), curve(sd, self.colors[2]), curve(rmse, self.color)
        key = kit.legend([(r"\text{bias}", self.colors[1]), (r"\text{sd}", self.colors[2]),
                          (r"\text{RMSE}", self.color)])
        key.next_to(ax.c2p(1.0, 0.31), RIGHT, buff=0.1)
        mark = Rectangle(width=ax.x_axis.get_unit_size() * 0.3, height=ax.y_axis.get_unit_size() * 0.32,
                         fill_color=th.MARK, fill_opacity=0.4, stroke_width=0)
        mark.move_to(ax.c2p(1.85, 0), aligned_edge=DOWN)
        plot = VGroup(mark, ax, xt, xl, cb, cs, cr, key)
        side = VGroup(
            kit.prose(r"Simulation: $|X|$ with $X \sim t_3$, $\gamma = 1/3$, $n = 2000$.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(r"$k = 10$ to $800$: bias $0.008$ to $0.283$.", size=th.SIZE_SMALL, width=5.0,
                      color=self.colors[1]),
            kit.prose(r"Standard deviation $0.108$ to $0.019$.", size=th.SIZE_SMALL, width=5.0, color=self.colors[2]),
            kit.prose(r"Smallest RMSE, about $0.055$, near $k = 50$ to $100$.", size=th.SIZE_SMALL, width=5.0,
                      color=self.color),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate_say(
            "The choice of k is a bias-variance trade-off. "
            "The standard deviation is about gamma over root k, so a larger k lowers the variance. "
            "But a larger k reaches into the body, where the slowly varying factor is far from constant, so the "
            "bias grows. "
            "Here is a simulation with the absolute value of a t variable with 3 degrees of freedom, where "
            "gamma is one third. "
            "From k equal to 10 to 800, the bias rises from 0.008 to 0.283. "
            "The standard deviation falls from 0.108 to 0.019. "
            "The root mean squared error is smallest, about 0.055, near k equal to 50 to 100. "
        ) as t:
            self.play(Create(ax), FadeIn(xt), FadeIn(xl), FadeIn(side[0]), run_time=0.9)
            t.wait_until("Here is a simulation")
            self.pause(0.2)
            t.wait_until("From k equal to 10")
            self.play(Create(cb), FadeIn(key[0]), FadeIn(side[1]), run_time=1.4)
            t.wait_until("The standard deviation falls")
            self.play(Create(cs), FadeIn(key[1]), FadeIn(side[2]), run_time=1.4)
            t.wait_until("The root mean")
            self.play(Create(cr), FadeIn(key[2]), FadeIn(mark), FadeIn(side[3]), run_time=1.6)

    def heavy_mean(self):
        self.slide("heavy-mean", "Heavy tails and the sample mean",
                   book_section="s-heavy-tails-and-the-sample-mean")
        tab = kit.table(
            [
                [r"$\alpha > 2$", r"finite variance, $\sqrt n$ rate"],
                [r"$1 < \alpha < 2$", r"non-normal stable limit, scale $n^{1-1/\alpha}$"],
                [r"$\alpha < 1$", r"infinite mean: $\bar X \to \infty$ for $X \ge 0$"],
            ],
            header=["Tail index", "Sample mean"],
            size=th.SIZE_SMALL - 2,
            col_gap=0.4,
            row_gap=0.3,
        )
        pts = np.unique(np.round(np.logspace(1, 4.3, 300)).astype(int))
        ax = kit.axes([1, 4.3, 1], [0.5, 1.8, 0.5], width=6.0, height=3.6, y_numbers=[0.5, 1, 1.5],
                      decimals=1)
        ax.number_labels.set_opacity(1)
        xt = VGroup(*[kit.math_label(s, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(v, 0.5), DOWN,
                                                                                       buff=0.16)
                      for s, v in [("10", 1), ("100", 2), ("1000", 3), ("10000", 4)]])
        xl = kit.math_label(r"n", size=th.SIZE_LABEL).next_to(ax.c2p(4.3, 0.5), DOWN, buff=0.5)
        xl.align_to(ax.c2p(4.3, 0.5), RIGHT)
        one = DashedLine(ax.c2p(1, 1), ax.c2p(4.3, 1), color=th.INK_4, stroke_width=th.STROKE_AXIS)

        def path(alpha, seed, color):
            r_ = kit.rng(seed)
            x_ = r_.pareto(alpha, size=20000) + 1.0
            mu = alpha / (alpha - 1)
            run = np.cumsum(x_) / np.arange(1, len(x_) + 1) / mu
            p_ = [ax.c2p(float(np.log10(n)), float(np.clip(run[n - 1], 0.5, 1.8))) for n in pts]
            return VMobject(color=color, stroke_width=3.5).set_points_as_corners(p_)

        p3 = path(3.0, 2702, self.colors[1])
        p15 = path(1.5, 2701, self.color)
        key = kit.legend([(r"\alpha = 3", self.colors[1]), (r"\alpha = 1.5", self.color)])
        key.next_to(ax.c2p(1.1, 1.78), RIGHT, buff=0.1)
        cap = kit.prose(r"Simulated illustration: $\bar X_n / \mu$, one path each", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        plot = VGroup(VGroup(ax, xt, xl, one, p3, p15, key), cap).arrange(DOWN, buff=0.2)
        note = kit.prose(r"For $\alpha = 1.5$ the error shrinks like $n^{-1/3}$: ten times the accuracy costs "
                         r"a thousand times the data.", size=th.SIZE_SMALL, color=self.color, width=6.0)
        left = VGroup(tab, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        col = VGroup(left, plot).arrange(RIGHT, buff=0.5)
        self.place(col)
        with self.narrate_say(
            "The tail index decides how the sample mean behaves. "
            "Above 2, the variance is finite and the usual root n central limit theorem holds. "
            "Between 1 and 2, the mean exists but the variance does not. "
            "Then n to the 1 minus 1 over α times the error, divided by a slowly varying factor, converges to a "
            "non-normal stable law. "
            "Below 1, the mean is infinite, and for positive data the sample mean diverges. "
            "In these simulated paths, one for each case, α equal to 3 settles, but α equal to 1.5 keeps jumping, because a few giant values "
            "dominate the sum. "
            "For α equal to 1.5, the error shrinks like n to the minus one third, so ten times the accuracy "
            "costs a thousand times the data."
        ) as t:
            self.play(FadeIn(VGroup(*tab.cells[0])), *[FadeIn(r) for r in tab.rules], run_time=0.6)
            t.wait_until("Above 2")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("Between 1 and 2")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("Below 1")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.8)
            t.wait_until("In these simulated")
            self.play(Create(ax), FadeIn(xt), FadeIn(xl), Create(one), run_time=0.8)
            self.play(Create(p3), FadeIn(key[0]), run_time=2.0)
            self.play(Create(p15), FadeIn(key[1]), FadeIn(cap), run_time=2.4)
            t.wait_until("For α equal to 1.5, the error")
            self.play(FadeIn(note), run_time=0.8)

    def where_it_bites(self):
        self.slide("where-it-bites", "Where the conditions bite",
                   book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Slow convergence.} Normal maxima approach the Gumbel law at rate $1/\log n$: "
                r"for $n = 365$, skewness $0.74$ against $1.14$, and $\hat\xi \approx -0.08$.",
                r"\textbf{Dependence.} For a stationary mixing series, $P(M_n \le u_n) \approx F(u_n)^{n\theta}$ with "
                r"extremal index $\theta \in (0,1]$: decluster before a GPD fit.",
                r"\textbf{Slowly varying factor.} $\bar F(x) = e/(x \log x)$ has $\alpha = 1$, yet the Hill plot "
                r"never settles.",
                r"\textbf{Infinite variance, normal limit.} If $X$ is symmetric with $P(|X| > x) = x^{-2}$ for $x \ge 1$, then "
                r"$S_n/\sqrt{n \log n} \xrightarrow{d} N(0,1)$.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.34,
            marker_color=self.color,
        )
        self.place(items, "top")
        with self.narrate_say(
            "The theorems have conditions, and they bite. "
            "Convergence to the Gumbel law can be slow: for normal data the error decays like 1 over log n. "
            "Annual maxima of 365 daily values have skewness 0.74 against 1.14, and a GEV fit returns a shape "
            "near minus 0.08. "
            "The theorems assume independence and stationarity. "
            "For a stationary dependent series, block maxima still follow a GEV, but with the extremal index θ, "
            "and clustered exceedances need declustering before a generalised Pareto fit. "
            "A slowly varying factor far from constant ruins the Hill plot. "
            "And infinite variance does not always destroy normality: for a symmetric tail with α equal to 2, the "
            "normal limit survives at a larger scale."
        ) as t:
            t.wait_until("Convergence to the Gumbel")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("The theorems assume")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("A slowly varying")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("And infinite variance")
            self.play(FadeIn(items[3], shift=RIGHT * 0.15), run_time=0.7)
