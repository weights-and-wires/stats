"""Chapter 24, postgraduate tier: why resampling and rank methods work.

Teaches from content/chapters/24-resampling-and-rank-methods/postgrad.md.
Numbers (checked with numpy and scipy):

- Glivenko-Cantelli illustration: one N(0, 1) stream (seed 2471); the
  Kolmogorov distance sup |F_n - Phi| is 0.160 at n = 10, 0.088 at
  n = 100, and 0.022 at n = 1000.
- Bootstrap consistency illustration: Exp(1) median, n = 100. True
  sampling distribution of sqrt(n)(median - ln 2) from 4000 fresh samples,
  and the bootstrap distribution of sqrt(n)(median* - median) from one
  sample and 4000 resamples (seed 2472): standard deviations 1.006 and
  1.013; the limit is N(0, 1/(4 f(ln 2)^2)) = N(0, 1).
- Maximum: n = 50 from Uniform(0, 1) (seed 2412); the resample maximum
  equals the sample maximum in 0.62 of 4000 resamples;
  1 - (1 - 1/50)^50 = 0.636 and 1 - 1/e = 0.632.
- Edgeworth: mean of n = 10 Exp(1) draws (skewness 2), Z_n =
  sqrt(n)(Xbar - 1); exact P(Z_n <= z) from the Gamma(10, 1) distribution
  function. max |exact - Phi| over z in [-3, 3] is 0.042; with the
  one-term correction -(1/(3 sqrt(n)))(z^2 - 1) phi(z) it falls to 0.008.
- One-sided coverage of a nominal 95% upper bound for the mean of Exp(1)
  (10000 data sets per n, B = 999, seed 2421): percentile 0.845, 0.886,
  0.913, 0.925 and bootstrap-t 0.920, 0.932, 0.944, 0.945 at n = 10, 20,
  40, 80. Errors 0.105, 0.064, 0.037, 0.025 (about halving per fourfold n)
  against 0.030, 0.018, 0.006, 0.005 (Monte Carlo s.e. about 0.002).
- Randomisation: the six fertiliser values, C(6, 3) = 20 assignments, each
  with probability 1/20; p = 2/20 = 0.10.
- Wilcoxon versus t, ARE = 12 sigma^2 (int f^2)^2: normal 3/pi = 0.955,
  uniform 1, parabolic 108/125 = 0.864, t with 3 degrees of freedom 1.900
  (numerical integration). Matching n = 100 for the t test: the rank test
  needs 100/0.955 = 105 under normality and 100/1.900 = 53 under t_3.
- Behrens-Fisher: equal means, n1 = 8 with sigma 3 and n2 = 32 with sigma 1,
  permutation test on the mean difference at 5% (B = 999, 4000 data sets,
  seed 2431): rejection rate 0.261. With the variances swapped: 0.001.
"""

from itertools import combinations

from manim import *
from scipy import integrate, stats

import kit
from kit import theme as th


def left_axis(ax, ticks, fmt="{:g}"):
    """Draws the y-axis at the left edge, for axes whose x-range straddles zero."""
    ax.y_axis.set_opacity(0)
    x0 = ax.x_range[0]
    line = Line(ax.c2p(x0, ax.y_range[0]), ax.c2p(x0, ax.y_range[1]), color=th.INK_3, stroke_width=th.STROKE_AXIS)
    labels = VGroup(*[kit.math_label(fmt.format(v), size=th.SIZE_LABEL - 2, color=th.INK_3)
                      .next_to(ax.c2p(x0, v), LEFT, buff=0.14) for v in ticks])
    ax.add(line, labels)
    return ax


def kolmogorov(x):
    s = np.sort(x)
    n = len(s)
    f = stats.norm.cdf(s)
    i = np.arange(1, n + 1)
    return max(np.max(i / n - f), np.max(f - (i - 1) / n))


def median_draws():
    n, m = 100, np.log(2)
    r = kit.rng(2472)
    true = np.sqrt(n) * (np.median(r.exponential(1, (4000, n)), axis=1) - m)
    x = r.exponential(1, n)
    boot = np.sqrt(n) * (np.median(x[r.integers(0, n, (4000, n))], axis=1) - np.median(x))
    return true, boot


def are_wilcoxon(pdf, var):
    i = integrate.quad(lambda v: pdf(v) ** 2, -np.inf, np.inf)[0]
    return 12 * var * i ** 2


def ecdf_points(ax, x, lo, hi):
    s = np.sort(x)
    n = len(s)
    pts = [ax.c2p(lo, 0)]
    level = 0.0
    for i, v in enumerate(s):
        pts += [ax.c2p(v, level)]
        level = (i + 1) / n
        pts += [ax.c2p(v, level)]
    pts += [ax.c2p(hi, 1.0)]
    return pts


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Resampling and rank methods, as theorems. "
                "What can you still conclude if you refuse to assume a distribution?"
            )
        )
        self.empirical()
        self.delta_theorem()
        self.same_limit()
        self.no_derivative()
        self.edgeworth()
        self.coverage()
        self.conditional()
        self.pitman()
        self.hodges_lehmann()
        self.behrens_fisher()
        self.more_conditions()
        self.closing_slide(
            [
                r"Bootstrap: Hadamard differentiable $T$ gives the same limit twice.",
                r"Studentised and BCa intervals cancel the $n^{-1/2}$ Edgeworth term.",
                r"Randomisation tests are exact conditional on the observed multiset.",
                r"Wilcoxon against $t$: ARE at least $108/125$, unbounded above.",
            ],
            narration=(
                "Here is what to keep. "
                "If T is Hadamard differentiable at F, the bootstrap and the real sampling distribution share one "
                "Gaussian limit, and where that derivative fails, as for the maximum, the bootstrap fails. "
                "Studentised and BCa intervals cancel the first Edgeworth term in each tail, which buys an extra "
                "order of one-sided accuracy. "
                "Randomisation tests are exact because they condition on the observed values. "
                "And the Wilcoxon test can lose at most 13.6 percent of the t-test's efficiency, with no limit on "
                "what it can gain. "
                "The next chapter asks how to choose among models without fooling yourself."
            ),
            stepping_up=(
                "The research lecture follows these guarantees into conformal prediction, high-dimensional "
                "bootstraps, and the evaluation of machine learning systems."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def empirical(self):
        self.slide("empirical", "Two facts about the empirical distribution", book_section="s-what-you-already-know")
        x = kit.rng(2471).normal(size=1000)
        ax = kit.axes([-3, 3, 1], [0, 1, 0.25], width=6.6, height=3.6, x_numbers=[-3, -2, -1, 0, 1, 2, 3])
        left_axis(ax, [0, 0.5, 1])
        phi = ax.plot(stats.norm.cdf, x_range=[-3, 3, 0.02], color=th.INK_4, stroke_width=th.STROKE_CURVE)
        sizes = [10, 100, 1000]
        ds = [kolmogorov(x[:n]) for n in sizes]
        rows = [[f"${n}$", f"${d:.3f}$"] for n, d in zip(sizes, ds)]
        tab = kit.table(rows, header=["$n$", r"$\sup_x |\hat F_n(x) - F(x)|$"], align=["r", "r"])
        key = kit.legend([(r"F = \Phi", th.INK_4), (r"\hat F_n", self.color)])
        key.move_to(ax.c2p(-1.9, 0.8))
        plot = VGroup(ax, phi, key)
        facts = VGroup(
            kit.prose(r"\textbf{Glivenko-Cantelli:} $\sup_x |\hat F_n - F| \to 0$ almost surely.", size=th.SIZE_SMALL,
                      width=5.4),
            kit.prose(r"\textbf{Donsker:} $\sqrt n(\hat F_n - F)$ converges to a Gaussian process, a Brownian "
                      r"bridge composed with $F$.", size=th.SIZE_SMALL, width=5.4),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        right = VGroup(tab, facts).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        # Built after place(), so the staircases sit on the moved axes.
        stairs = [VMobject(color=self.color, stroke_width=3).set_points_as_corners(
            ecdf_points(ax, np.clip(x[:n], -3, 3), -3, 3)) for n in sizes]
        live = stairs[0].copy()
        with self.narrate(
            "The undergraduate tier used the plug-in principle, exact permutation levels, and rank tests as "
            "working tools. "
            "This lecture replaces each appeal with a theorem, and two facts about the empirical distribution "
            "carry most of it. "
            "First, Glivenko-Cantelli: the empirical distribution function converges to F uniformly, almost "
            "surely. "
            "Here the largest gap to Φ falls from 0.16 at ten observations to 0.02 at a thousand. "
            "Second, Donsker: blown up by root n, the difference converges to a Gaussian process, a Brownian "
            "bridge composed with F."
        ) as t:
            self.play(Create(ax), Create(phi), FadeIn(key), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      run_time=1.0)
            t.wait_until("First, Glivenko")
            self.play(Create(live), FadeIn(VGroup(*tab.cells[1])), FadeIn(facts[0]), run_time=1.2)
            t.wait_until("Here the largest")
            for i in (1, 2):
                self.play(Transform(live, stairs[i]), FadeIn(VGroup(*tab.cells[i + 1])), run_time=1.2)
            t.wait_until("Second, Donsker")
            self.play(FadeIn(facts[1]), run_time=0.8)

    def delta_theorem(self):
        self.slide("delta-method", "The bootstrap as a functional delta method",
                   book_section="s-the-bootstrap-as-a-functional-of-the-empirical-measure")
        body = VGroup(
            kit.prose(r"Write $\theta = T(F)$ and $\hat\theta = T(\hat F_n)$. Suppose $T$ is Hadamard differentiable "
                      r"at $F$, tangentially to a suitable subspace, with derivative $T'_F$. Then", size=th.SIZE_SMALL,
                      width=11.2),
            kit.formula(r"\sqrt n\left(T(\hat F_n) - T(F)\right) \xrightarrow{d} T'_F(\mathbb{G}_F)",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"and, conditionally on the data, in probability,", size=th.SIZE_SMALL, width=None),
            kit.formula(r"\sqrt n\left(T(\hat F_n^*) - T(\hat F_n)\right) \xrightarrow{d} T'_F(\mathbb{G}_F)",
                        size=th.SIZE_MATH_SMALL, color=self.color),
            kit.prose(r"$\mathbb{G}_F$: the Gaussian limit of $\sqrt n(\hat F_n - F)$ from Donsker's theorem.",
                      size=th.SIZE_LABEL, color=th.INK_3, width=None),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        body[1].shift(RIGHT * 0.5)
        body[3].shift(RIGHT * 0.5)
        box = kit.callout("theorem", body, self.tier, title="Theorem (functional delta method for the bootstrap)",
                          width=12.4)
        self.place(box)
        with self.narrate(
            "Write the parameter as a functional of the population, θ equals T of F, and the estimator as the "
            "same functional at the empirical distribution. "
            "Suppose T is Hadamard differentiable at F, with derivative T prime. "
            "Then root n times the estimation error converges to T prime applied to the Gaussian limit from "
            "Donsker's theorem. "
            "And, conditionally on the data, the bootstrap error, root n times T at the resample minus T at the "
            "sample, converges in probability to the same limit. "
            "The bootstrap distribution and the true sampling distribution share one limit."
        ) as t:
            self.play(FadeIn(box.panel), FadeIn(box[1]), FadeIn(box.tag), FadeIn(body[0]), run_time=1.0)
            t.wait_until("Then root n")
            self.play(Write(body[1]), FadeIn(body[4]), run_time=1.4)
            t.wait_until("And, conditionally")
            self.play(FadeIn(body[2]), Write(body[3]), run_time=1.4)

    def same_limit(self):
        self.slide("same-limit", "One map, applied twice",
                   book_section="s-the-bootstrap-as-a-functional-of-the-empirical-measure")
        names = [r"F", r"\hat F_n", r"\hat F_n^*"]
        nodes = VGroup()
        for tex in names:
            lab = kit.math_label(tex, size=th.SIZE_BODY + 4, color=th.INK)
            box = RoundedRectangle(width=1.4, height=0.9, corner_radius=0.12, fill_color=th.SUNK, fill_opacity=1,
                                   stroke_color=th.RULE_STRONG, stroke_width=1.5)
            lab.move_to(box)
            nodes.add(VGroup(box, lab))
        nodes.arrange(RIGHT, buff=3.0)
        arrows = VGroup(*[Arrow(nodes[i].get_right(), nodes[i + 1].get_left(), buff=0.12, color=th.INK_3,
                                stroke_width=3, max_tip_length_to_length_ratio=0.12) for i in range(2)])
        a_tags = VGroup(kit.label("sample", size=th.SIZE_LABEL, color=th.INK_3).next_to(arrows[0], UP, buff=0.1),
                        kit.label("resample", size=th.SIZE_LABEL, color=th.INK_3).next_to(arrows[1], UP, buff=0.1))
        under = VGroup(
            kit.math_label(r"\sqrt n(\hat F_n - F) \Rightarrow \mathbb{G}_F", size=th.SIZE_LABEL, color=self.colors[1]),
            kit.math_label(r"\sqrt n(\hat F_n^* - \hat F_n) \Rightarrow \mathbb{G}_F", size=th.SIZE_LABEL,
                           color=self.color),
        )
        for lab, arr in zip(under, arrows):
            lab.move_to([arr.get_center()[0], nodes.get_bottom()[1] - 0.3, 0])
        diagram = VGroup(nodes, arrows, a_tags, under)
        true, boot = median_draws()
        ax = kit.axes([-3.5, 3.5, 1], [0, 0.5, 0.1], width=7.0, height=2.4, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3])
        edges = np.arange(-3.5, 3.51, 0.5)
        h1 = kit.bars(ax, edges, np.histogram(true, edges)[0] / (len(true) * 0.5), color=self.colors[1],
                      fill_opacity=0.25)
        h2 = kit.bars(ax, edges, np.histogram(boot, edges)[0] / (len(boot) * 0.5), color=self.color,
                      fill_opacity=0.25)
        lim = kit.density(ax, stats.norm.pdf, color=th.INK, fill_opacity=0, stroke=2.5)
        key = kit.legend([(r"\text{true } \sqrt n(\hat m - m)", self.colors[1]),
                          (r"\text{bootstrap } \sqrt n(\hat m^* - \hat m)", self.color),
                          (r"N(0, 1)", th.INK)])
        plot = VGroup(ax, h1, h2, lim)
        low = VGroup(plot, key).arrange(RIGHT, buff=0.5)
        cap = kit.prose(r"Median of Exp$(1)$, $n = 100$: $T$ is differentiable at $F$, so both histograms settle "
                        rf"on one limit (s.d.\ {true.std():.2f} and {boot.std():.2f}).", size=th.SIZE_LABEL,
                        color=th.INK_3, width=12.0)
        col = VGroup(diagram, low, cap).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "The proof carries a single idea. "
            "The empirical distribution is built from F by sampling. "
            "The resample is built from the empirical distribution by exactly the same operation. "
            "So the same empirical process appears twice, once for the sample against the population and once "
            "for the resample against the sample, and the same derivative map turns both into the same limit. "
            "Here it is for the median of an exponential sample of 100. "
            "The true sampling distribution and one sample's bootstrap distribution settle on the same normal "
            "curve. "
            "Consistency of the bootstrap is nothing more than this diagram commuting."
        ) as t:
            self.play(FadeIn(nodes[0]), run_time=0.5)
            t.wait_until("The empirical distribution is built")
            self.play(GrowArrow(arrows[0]), FadeIn(a_tags[0]), FadeIn(nodes[1]), run_time=0.9)
            t.wait_until("The resample is built")
            self.play(GrowArrow(arrows[1]), FadeIn(a_tags[1]), FadeIn(nodes[2]), run_time=0.9)
            t.wait_until("So the same empirical")
            self.play(FadeIn(under[0]), run_time=0.6)
            self.play(FadeIn(under[1]), run_time=0.6)
            t.wait_until("Here it is")
            self.play(Create(ax), FadeIn(h1), FadeIn(key[0]), run_time=1.0)
            t.wait_until("The true sampling")
            self.play(FadeIn(h2), FadeIn(key[1]), run_time=0.8)
            self.play(Create(lim.curve), FadeIn(key[2]), FadeIn(cap), run_time=1.0)

    def no_derivative(self):
        self.slide("no-derivative", "Where the derivative fails, the bootstrap fails",
                   book_section="s-the-bootstrap-as-a-functional-of-the-empirical-measure")
        n = 50
        r = kit.rng(2412)
        x = r.uniform(0, 1, n)
        mx = x.max()
        z = np.sort(n * (mx - x[r.integers(0, n, (4000, n))].max(1)))
        atom = np.mean(z == 0)
        ax = kit.axes([0, 5, 1], [0, 1, 0.25], width=7.0, height=3.4, x_numbers=[0, 1, 2, 3, 4, 5],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label="z")
        pts = [ax.c2p(0, 0), ax.c2p(0, atom)]
        level = atom
        for v in np.unique(z[z > 0]):
            if v > 5:
                break
            pts.append(ax.c2p(v, level))
            level = np.mean(z <= v)
            pts.append(ax.c2p(v, level))
        pts.append(ax.c2p(5, level))
        boot = VMobject(color=self.colors[1], stroke_width=th.STROKE_CURVE).set_points_as_corners(pts)
        limit = ax.plot(lambda v: 1 - np.exp(-v), x_range=[0, 5, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        jump = kit.math_label(rf"\text{{jump }} {atom:.2f}", size=th.SIZE_LABEL, color=th.BAD)
        jump.move_to(ax.c2p(3.3, 0.42))
        jump = VGroup(jump, Arrow(jump.get_left(), ax.c2p(0.04, atom), buff=0.12, color=th.BAD, stroke_width=2.5,
                                  max_tip_length_to_length_ratio=0.06))
        key = kit.legend([(r"\text{bootstrap: } n(X_{(n)} - X^*_{(n)})", self.colors[1]),
                          (r"\text{true limit: } 1 - e^{-z}", self.color)])
        key.next_to(ax.c2p(5, 0.05), UL, buff=0.1)
        plot = VGroup(ax, boot, limit, jump, key)
        side = VGroup(
            kit.prose(r"$T(F) = \sup\{x : F(x) < 1\}$ has no Hadamard derivative at a distribution with bounded "
                      r"support.", size=th.SIZE_SMALL, width=4.6),
            kit.formula(r"P^*\big(X^*_{(n)} = X_{(n)}\big) = 1 - \left(1 - \tfrac1n\right)^n \to 1 - e^{-1}",
                        size=th.SIZE_MATH_SMALL - 6),
            kit.prose(r"Bickel and Freedman (1981): the bootstrap converges to the wrong limit, not slowly to the "
                      r"right one.", size=th.SIZE_SMALL, color=th.INK_3, width=4.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The argument fails exactly where the derivative fails to exist. "
            "The maximum, as a functional, has no Hadamard derivative at a distribution with bounded support. "
            "That is why it is the standard counterexample rather than an edge case. "
            "For a uniform sample of 50, the resample maximum equals the sample maximum with probability tending "
            "to one minus 1 over e. "
            "So the bootstrap distribution function jumps to about 0.62 at zero, while the true limit is a "
            "smooth exponential. "
            "Bickel and Freedman's 1981 analysis made this the canonical demonstration: the bootstrap converges, "
            "but to the wrong limit."
        ) as t:
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("For a uniform")
            self.play(Write(side[1]), Create(ax), run_time=1.2)
            t.wait_until("So the bootstrap")
            self.play(Create(boot), FadeIn(jump), FadeIn(key[0]), run_time=1.4)
            self.play(Create(limit), FadeIn(key[1]), run_time=1.0)
            t.wait_until("Bickel and Freedman")
            self.play(FadeIn(side[2]), run_time=0.8)

    def edgeworth(self):
        self.slide("edgeworth", "The Edgeworth expansion", book_section="s-second-order-accuracy")
        n = 10
        f = kit.formula(r"P(Z_n \le z) = \Phi(z) + \frac{p_1(z)}{\sqrt n}\phi(z) + \frac{p_2(z)}{n}\phi(z) "
                        r"+ O(n^{-3/2})", size=th.SIZE_MATH_SMALL)
        exact = lambda z: stats.gamma.cdf(n + z * np.sqrt(n), n) - stats.norm.cdf(z)
        one = lambda z: -(z ** 2 - 1) * stats.norm.pdf(z) / (3 * np.sqrt(n))
        grid = np.linspace(-3, 3, 601)
        e0 = np.max(np.abs(exact(grid)))
        e1 = np.max(np.abs(exact(grid) - one(grid)))
        ax = kit.axes([-3, 3, 1], [-0.05, 0.05, 0.025], width=7.0, height=3.4, x_numbers=[-3, -2, -1, 0, 1, 2, 3],
                      x_label="z")
        left_axis(ax, [-0.05, 0, 0.05], "{:.2f}")
        zero = DashedLine(ax.c2p(-3, 0), ax.c2p(3, 0), color=th.INK_4, stroke_width=1.5)
        c_exact = ax.plot(exact, x_range=[-3, 3, 0.02], color=self.colors[1], stroke_width=th.STROKE_CURVE)
        c_one = ax.plot(one, x_range=[-3, 3, 0.02], color=self.color, stroke_width=3)
        c_res = ax.plot(lambda z: exact(z) - one(z), x_range=[-3, 3, 0.02], color=th.INK_3, stroke_width=2.5)
        key = kit.legend([(r"P(Z_n \le z) - \Phi(z)", self.colors[1]),
                          (r"\tfrac{p_1(z)}{\sqrt n}\phi(z)", self.color),
                          (r"\text{what is left}", th.INK_3)])
        plot = VGroup(ax, zero, c_exact, c_one, c_res)
        side = VGroup(
            kit.prose(r"$\bar X$ of $n = 10$ Exp$(1)$ draws, $Z_n = \sqrt n(\bar X - 1)$, exact from Gamma$(10,1)$.",
                      size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"$p_1(z) = -\tfrac{\gamma}{6}(z^2 - 1)$, even, built from the skewness $\gamma = 2$.",
                      size=th.SIZE_SMALL, color=self.color, width=4.6),
            kit.prose(rf"Largest error: ${e0:.3f}$ against $\Phi$, ${e1:.3f}$ after one term.", size=th.SIZE_SMALL,
                      color=th.INK_2, width=4.6),
            key,
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        col = VGroup(f, row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "A percentile interval treats the bootstrap distribution as if it already were the sampling "
            "distribution, with no correction for its shape. "
            "An Edgeworth expansion says what that ignores. "
            "The distribution function of a standardised statistic is Φ, plus a term of order one over root n, "
            "plus a term of order one over n. "
            "The first correction is driven by skewness, and p 1 is an even polynomial. "
            "For the mean of ten exponential draws, here is the exact error of the normal approximation. "
            "The first Edgeworth term tracks it closely, and what is left is far smaller."
        ) as t:
            t.wait_until("An Edgeworth")
            self.play(Write(f), run_time=1.6)
            t.wait_until("The first correction")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("For the mean")
            self.play(Create(ax), Create(zero), FadeIn(side[0]), run_time=0.9)
            self.play(Create(c_exact), FadeIn(key[0]), run_time=1.2)
            t.wait_until("The first Edgeworth term")
            self.play(Create(c_one), FadeIn(key[1]), run_time=1.0)
            self.play(Create(c_res), FadeIn(key[2]), FadeIn(side[2]), run_time=1.0)

    def coverage(self):
        self.slide("coverage", "First-order against second-order accuracy", book_section="s-second-order-accuracy")
        ns = [10, 20, 40, 80]
        perc = [0.8454, 0.8864, 0.9128, 0.9246]
        boot_t = [0.9202, 0.9324, 0.9440, 0.9453]
        ax = kit.axes([0, 3.3, 1], [0.82, 0.97, 0.05], width=6.4, height=3.6, y_numbers=[0.85, 0.9, 0.95],
                      decimals=2)
        xs = [0.3, 1.3, 2.3, 3.3]
        ticks = VGroup(*[kit.math_label(str(n), size=th.SIZE_LABEL - 2).next_to(ax.c2p(x, 0.82), DOWN, 0.16)
                         for n, x in zip(ns, xs)])
        xl = kit.math_label(r"n \text{ (log scale)}", size=th.SIZE_LABEL).next_to(ticks, DOWN, buff=0.12)
        nominal = DashedLine(ax.c2p(0, 0.95), ax.c2p(3.3, 0.95), color=th.INK_3, stroke_width=2)
        n_tag = kit.label("nominal 0.95", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, 0.95), UR, buff=0.08)

        def line(vals, color):
            dots = VGroup(*[Dot(ax.c2p(x, v), radius=0.08, color=color) for x, v in zip(xs, vals)])
            path = VMobject(color=color, stroke_width=3).set_points_as_corners([ax.c2p(x, v) for x, v in zip(xs, vals)])
            return VGroup(path, dots)

        lp = line(perc, self.colors[1])
        lt = line(boot_t, self.color)
        key = kit.legend([(r"\text{percentile}", self.colors[1]), (r"\text{bootstrap-}t", self.color)])
        key.move_to(ax.c2p(2.3, 0.86))
        plot = VGroup(ax, ticks, xl, nominal, n_tag, lp, lt, key)
        side = VGroup(
            kit.prose(r"One-sided 95\% upper bound for the mean of Exp$(1)$; 10{,}000 data sets per $n$.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=5.0),
            kit.formula(r"\text{percentile: } 1 - \alpha + O(n^{-1/2})", size=th.SIZE_MATH_SMALL - 4,
                        color=self.colors[1]),
            kit.formula(r"\text{studentised, BCa: } 1 - \alpha + O(n^{-1})", size=th.SIZE_MATH_SMALL - 4,
                        color=self.color),
            kit.prose(r"Two-sided equal-tailed intervals: the even $p_1$ cancels between the tails, so all three are "
                      r"$O(n^{-1})$.", size=th.SIZE_SMALL, color=th.INK_2, width=5.0),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "A one-sided percentile bound inherits the order root n term uncorrected, so its coverage error is of "
            "order one over root n. "
            "That is first-order accuracy. "
            "Studentise the statistic before resampling, or apply the BCa adjustments, and the p 1 term cancels "
            "in each tail, leaving an error of order one over n: second-order accuracy. "
            "Here is a simulation for the mean of an exponential population. "
            "The percentile bound falls well short of 95 percent, and its shortfall roughly halves each time n "
            "grows fourfold. "
            "The bootstrap-t bound starts closer and closes in faster. "
            "In a two-sided equal-tailed interval the leading errors cancel between the tails for all three "
            "methods, because p 1 is even."
        ) as t:
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("Studentise the statistic")
            self.play(FadeIn(side[2]), run_time=0.7)
            t.wait_until("Here is a simulation")
            self.play(Create(ax), FadeIn(ticks), FadeIn(xl), Create(nominal), FadeIn(n_tag), FadeIn(side[0]),
                      run_time=1.0)
            t.wait_until("The percentile bound")
            self.play(Create(lp), FadeIn(key[0]), run_time=1.4)
            t.wait_until("The bootstrap-t")
            self.play(Create(lt), FadeIn(key[1]), run_time=1.4)
            t.wait_until("In a two-sided")
            self.play(FadeIn(side[3]), run_time=0.8)

    def conditional(self):
        self.slide("conditional", "Randomisation tests are exact conditional tests",
                   book_section="s-randomisation-tests-as-exact-conditional-tests")
        vals = [1, 2, 3, 10, 11, 12]
        picks = list(combinations(range(6), 3))
        obs = picks.index((3, 4, 5))
        mirror = picks.index((0, 1, 2))
        cells = VGroup()
        for k, pick in enumerate(picks):
            row = VGroup(*[Dot(radius=0.08, color=self.color if i in pick else th.RULE_STRONG) for i in range(6)])
            row.arrange(RIGHT, buff=0.1)
            frame = RoundedRectangle(width=row.width + 0.3, height=0.42, corner_radius=0.08, stroke_width=2,
                                     stroke_color=th.BAD if k in (obs, mirror) else th.RULE, fill_opacity=0)
            frame.move_to(row)
            cells.add(VGroup(frame, row))
        cells.arrange_in_grid(rows=5, cols=4, buff=(0.25, 0.22))
        head = kit.prose(r"Fix the multiset $\{1, 2, 3, 10, 11, 12\}$. Each of the $\binom{6}{3} = 20$ assignments "
                         r"has probability $1/20$.", size=th.SIZE_LABEL, color=th.INK_3, width=5.6)
        left = VGroup(head, cells).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        thm = kit.callout(
            "theorem",
            r"Under the sharp null of no unit-level effect, the responses are exchangeable under the group $G$ of "
            r"relabellings. Conditional on the unordered multiset of observed values, sufficient for this null, "
            r"every assignment in $G$ is equally likely, so",
            self.tier,
            width=6.2,
            size=th.SIZE_SMALL,
        )
        f = kit.formula(r"P_{H_0}(p \le \alpha) \le \alpha \ \text{ for every } n", size=th.SIZE_MATH_SMALL,
                        color=self.color)
        right = VGroup(thm, f).arrange(DOWN, buff=0.35)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The permutation test's exactness is a theorem about conditioning. "
            "Under the sharp null that treatment has no effect on any unit, the responses are exchangeable under "
            "the group of relabellings. "
            "Condition on the unordered multiset of observed values, which is sufficient for that null model. "
            "Then nothing distinguishes one assignment of those values to groups from another. "
            "For the six fertiliser values there are 20 assignments, each with probability one in twenty. "
            "A uniform distribution on a finite set gives exact tail probabilities by counting alone, so the "
            "p-value has exact level for every n."
        ) as t:
            t.wait_until("Under the sharp null")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)
            t.wait_until("For the six")
            self.play(FadeIn(head), LaggedStart(*[FadeIn(c, scale=0.8) for c in cells], lag_ratio=0.05),
                      run_time=1.8)
            t.wait_until("A uniform distribution")
            self.play(Write(f), Indicate(VGroup(cells[obs], cells[mirror]), color=th.BAD), run_time=1.2)

    def pitman(self):
        self.slide("pitman", "Pitman efficiency, in sample sizes", book_section="s-efficiency-of-rank-tests")
        defn = kit.callout(
            "definition",
            r"The ARE of test 2 relative to test 1 is $\lim_{n\to\infty} n_1/n_2$, where $n_1$ and $n_2$ are the "
            r"sample sizes each needs for the same power against the same local alternatives shrinking at rate "
            r"$n^{-1/2}$.",
            self.tier,
            title="Pitman asymptotic relative efficiency",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        normal_are = 3 / np.pi
        t3_are = are_wilcoxon(lambda v: stats.t.pdf(v, 3), 3.0)
        groups = [("Normal data", normal_are), (r"$t_3$ data", t3_are)]
        ax = kit.axes([0, 4.4, 1], [0, 120, 20], width=6.4, height=3.0, y_numbers=[0, 50, 100])
        bars, tags, labs = VGroup(), VGroup(), VGroup()
        for g, (name, a) in enumerate(groups):
            for j, (n, col) in enumerate([(100, th.INK_4), (100 / a, self.color)]):
                x = 0.6 + 2.2 * g + 1.0 * j
                rect = Rectangle(width=ax.x_axis.get_unit_size() * 0.8, height=n * ax.y_axis.get_unit_size(),
                                 fill_color=col, fill_opacity=0.35, stroke_color=col, stroke_width=2)
                rect.move_to(ax.c2p(x, 0), aligned_edge=DOWN)
                bars.add(rect)
                tags.add(kit.math_label(f"{n:.0f}", size=th.SIZE_LABEL, color=col).next_to(rect, UP, buff=0.08))
            labs.add(kit.prose(name, size=th.SIZE_LABEL, color=th.INK_3, width=None)
                     .next_to(ax.c2p(1.1 + 2.2 * g, 0), DOWN, buff=0.2))
        key = kit.legend([(r"t\text{ test}", th.INK_4), (r"\text{Wilcoxon}", self.color)])
        plot = VGroup(ax, bars, tags, labs)
        side = VGroup(
            kit.prose(r"Sample size each test needs to match the $t$ test at $n = 100$: $100/\mathrm{ARE}$.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.8),
            kit.prose(rf"Normal: ARE $= 3/\pi \approx {normal_are:.3f}$. Under $t_3$: ARE $\approx {t3_are:.2f}$.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.8),
            key,
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        col = VGroup(defn, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "To compare two tests, ask how many observations each needs for the same power against the same "
            "sequence of local alternatives. "
            "The limit of the ratio of those sample sizes is the Pitman asymptotic relative efficiency. "
            "Under a normal population, the Wilcoxon rank-sum test has efficiency 3 over π relative to the "
            "t-test, about 0.955. "
            "Where the t-test needs 100 observations, the rank test needs about 105. "
            "That is the case built for the t-test, and the rank test costs under 5 percent. "
            "With heavy tails the picture reverses: for t with 3 degrees of freedom, the efficiency is about 1.9, "
            "and the rank test needs only about 53."
        ) as t:
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Under a normal")
            self.play(Create(ax), FadeIn(side[0]), FadeIn(key), run_time=0.8)
            t.wait_until("Where the t-test needs")
            self.play(GrowFromEdge(bars[0], DOWN), GrowFromEdge(bars[1], DOWN), FadeIn(tags[0]), FadeIn(tags[1]),
                      FadeIn(labs[0]), run_time=1.0)
            t.wait_until("With heavy tails")
            self.play(GrowFromEdge(bars[2], DOWN), GrowFromEdge(bars[3], DOWN), FadeIn(tags[2]), FadeIn(tags[3]),
                      FadeIn(labs[1]), FadeIn(side[1]), run_time=1.0)

    def hodges_lehmann(self):
        self.slide("hodges-lehmann", "Hodges-Lehmann: never below 0.864", book_section="s-efficiency-of-rank-tests")
        line = NumberLine(x_range=[0.8, 2.1, 0.1], length=11.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False, tick_size=0.05)
        nums = VGroup(*[kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, 0.16)
                        for v in (0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0)])
        t3 = are_wilcoxon(lambda v: stats.t.pdf(v, 3), 3.0)
        marks = [
            (108 / 125, r"\text{parabolic } \tfrac{108}{125}", th.BAD, 1.9),
            (3 / np.pi, r"\text{normal } \tfrac{3}{\pi}", self.color, 1.2),
            (1.0, r"\text{uniform } 1", self.colors[1], 0.55),
            (t3, rf"t_3\ \ {t3:.2f}", self.colors[2], 0.9),
        ]
        pins, tags = VGroup(), VGroup()
        for v, tex, col, h in marks:
            pins.add(VGroup(Line(line.n2p(v), line.n2p(v) + UP * h, color=col, stroke_width=3),
                            Dot(line.n2p(v), radius=0.08, color=col)))
            tags.add(kit.math_label(tex, size=th.SIZE_LABEL, color=col).next_to(line.n2p(v) + UP * h, RIGHT, buff=0.1))
        arrow = Arrow(line.n2p(1.45) + UP * 1.6, line.n2p(2.05) + UP * 1.6, buff=0, color=th.INK_3, stroke_width=3)
        a_tag = kit.label("heavier tails: unbounded", size=th.SIZE_LABEL, color=th.INK_3).next_to(arrow, UP, buff=0.1)
        floor = Rectangle(width=line.n2p(108 / 125)[0] - line.n2p(0.8)[0], height=2.2, fill_color=th.BAD,
                          fill_opacity=0.08, stroke_width=0)
        floor.move_to(line.n2p(0.8), aligned_edge=DL)
        picture = VGroup(floor, line, nums, pins, tags, arrow, a_tag)
        thm = kit.prose(r"Over every continuous distribution with a density, $\mathrm{ARE}(\text{Wilcoxon}, t) \ge "
                        r"108/125 = 0.864$, attained at $f(x) \propto 1 - x^2$ on $[-1, 1]$.", size=th.SIZE_SMALL,
                        color=th.INK_2, width=12.0)
        concl = kit.prose(r"A rank test loses at most 13.6\% of the $t$ test's efficiency, and has no upper limit on "
                          r"what it can gain.", size=th.SIZE_SMALL, color=self.color, width=12.0)
        col = VGroup(thm, picture, concl).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The Hodges-Lehmann theorem extends this across every continuous distribution with a density. "
            "The efficiency of Wilcoxon relative to t is never below 108 over 125, which is 0.864. "
            "The worst case is a parabolic density, one minus x squared on minus 1 to 1, not the uniform. "
            "At the uniform the efficiency is exactly 1, and at the normal it is 0.955. "
            "As the tails grow heavier it climbs without bound: 1.9 already for t with 3 degrees of freedom. "
            "A rank test can lose at most 13.6 percent of the t-test's efficiency, and has no limit on what it "
            "can gain."
        ) as t:
            self.play(FadeIn(thm), Create(line), FadeIn(nums), run_time=1.0)
            t.wait_until("The worst case")
            self.play(FadeIn(floor), GrowFromEdge(pins[0], DOWN), FadeIn(tags[0]), run_time=0.9)
            t.wait_until("At the uniform")
            self.play(GrowFromEdge(pins[2], DOWN), FadeIn(tags[2]), GrowFromEdge(pins[1], DOWN), FadeIn(tags[1]),
                      run_time=1.0)
            t.wait_until("As the tails")
            self.play(GrowFromEdge(pins[3], DOWN), FadeIn(tags[3]), GrowArrow(arrow), FadeIn(a_tag), run_time=1.0)
            t.wait_until("A rank test can lose")
            self.play(FadeIn(concl), run_time=0.8)

    def behrens_fisher(self):
        self.slide("behrens-fisher", "Equal means are not exchangeability", book_section="s-where-the-conditions-bite")
        cases = [("small group noisy", 0.26125), ("large group noisy", 0.00075)]
        ax = kit.axes([0, 2.4, 1], [0, 0.3, 0.05], width=5.2, height=3.6, y_numbers=[0, 0.05, 0.1, 0.2, 0.3],
                      decimals=2)
        bars, tags, labs = VGroup(), VGroup(), VGroup()
        for i, (name, rate) in enumerate(cases):
            x = 0.6 + 1.2 * i
            col = th.BAD if rate > 0.05 else self.colors[1]
            rect = Rectangle(width=ax.x_axis.get_unit_size() * 0.7, height=max(rate * ax.y_axis.get_unit_size(), 0.03),
                             fill_color=col, fill_opacity=0.4, stroke_color=col, stroke_width=2)
            rect.move_to(ax.c2p(x, 0), aligned_edge=DOWN)
            bars.add(rect)
            tags.add(kit.math_label(f"{rate:.3f}", size=th.SIZE_LABEL, color=col).next_to(rect, UP, buff=0.08))
            labs.add(kit.prose(name.replace(" noisy", r"\\ noisy"), size=th.SIZE_LABEL - 2, color=th.INK_3,
                               width=1.8, align="center").next_to(ax.c2p(x, 0), DOWN, buff=0.2))
        cut = DashedLine(ax.c2p(0, 0.05), ax.c2p(2.4, 0.05), color=th.INK_3, stroke_width=2)
        c_tag = kit.label("nominal 0.05", size=th.SIZE_LABEL, color=th.INK_3)
        c_tag.next_to(ax.c2p(2.4, 0.05), RIGHT, buff=0.12)
        yl = kit.label("rejection rate under equal means", size=th.SIZE_LABEL, color=th.INK_3)
        plot = VGroup(ax, bars, tags, labs, cut, c_tag)
        yl.next_to(plot, UP, buff=0.2).align_to(plot, LEFT)
        side = VGroup(
            kit.prose(r"Both groups have mean 0. $n_1 = 8$, $n_2 = 32$; standard deviations 3 and 1, then swapped.",
                      size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"Permutation test on $\bar X_1 - \bar X_2$ at 5\%, 4000 data sets each.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=5.2),
            kit.prose(r"Unequal variances break exchangeability, so the exact-level theorem no longer applies: the "
                      r"Behrens-Fisher difficulty, arriving by a different road.", size=th.SIZE_SMALL, color=th.INK_2,
                      width=5.2),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(VGroup(yl, plot), side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "A permutation test's exactness is a statement about the sharp null, not about the null of equal means. "
            "Take two populations with the same mean but different variances. "
            "That violates exchangeability, even though the means agree. "
            "With a small noisy group and a large quiet one, a permutation test on the mean difference rejects "
            "about 26 percent of the time at a nominal 5 percent. "
            "Swap the variances and it almost never rejects. "
            "This is the same Behrens-Fisher difficulty that complicates the two-sample t-test, arising here for "
            "a different reason."
        ) as t:
            t.wait_until("Take two populations")
            self.play(FadeIn(side[0]), FadeIn(yl), Create(ax), Create(cut), FadeIn(c_tag), run_time=1.0)
            t.wait_until("With a small noisy")
            self.play(FadeIn(side[1]), GrowFromEdge(bars[0], DOWN), FadeIn(tags[0]), FadeIn(labs[0]), run_time=1.0)
            t.wait_until("Swap the variances")
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(tags[1]), FadeIn(labs[1]), run_time=0.9)
            t.wait_until("This is the same")
            self.play(FadeIn(side[2]), run_time=0.8)

    def more_conditions(self):
        self.slide("more-conditions", "Kinks and dependence", book_section="s-where-the-conditions-bite")
        a = kit.callout(
            "warning",
            r"Beyond the maximum, any functional with a kink at $F$, such as a quantile at a point where the density "
            r"is zero, breaks the Hadamard differentiability the theorem needs. Non-smoothness is not rare.",
            self.tier,
            title="The bootstrap needs a smooth functional",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        b = kit.callout(
            "warning",
            r"Resampling single points from a time series destroys the autocorrelation that sets the true sampling "
            r"variance, and typically understates it. The block bootstrap resamples contiguous blocks instead, at "
            r"the cost of a block length that itself trades bias against variance.",
            self.tier,
            title="Independence in the resample assumes independence in the sample",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        col = VGroup(a, b).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Two more conditions bite. "
            "First, the bootstrap's consistency needs a smooth functional, and non-smoothness is not rare. "
            "A quantile at a point where the density is zero has a kink, and the theorem no longer applies. "
            "Second, independent resampling assumes an independent sample. "
            "Resampling single points from a time series destroys the autocorrelation that determines the true "
            "variance, and usually understates it. "
            "The block bootstrap resamples contiguous blocks instead, at the price of choosing a block length, "
            "which trades bias against variance."
        ) as t:
            t.wait_until("First, the bootstrap")
            self.play(FadeIn(a, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Second, independent")
            self.play(FadeIn(b, shift=UP * 0.1), run_time=0.9)
