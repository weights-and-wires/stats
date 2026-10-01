"""Chapter 12, postgraduate tier: modes of convergence, the strong law, Lindeberg-Feller, rates.

Teaches from content/chapters/12-large-samples/postgrad.md.
Numbers (checked with numpy/scipy):

- Sweeping indicators: blocks k = 1, 2, ... of k intervals of length 1/k;
  at omega = 0.37 the first 45 terms (k <= 9) hold exactly one 1 per
  block, so X_n(omega) never converges while P(X_n = 1) = 1/k -> 0.
- X_n = n with probability 1/n: P(|X_n| > eps) <= 1/n, E|X_n| = 1.
- Strong law picture: Pareto with alpha = 1.8 and minimum 1 has mean
  1.8/0.8 = 2.25 and infinite variance. Five running means (kit.rng(1221),
  20000 draws each) end at 2.27, 2.27, 2.24, 2.21, 2.20.
- Lindeberg failure: X_{n,1} = sqrt(n-1) R, the rest i.i.d.
  Uniform(-sqrt 3, sqrt 3); s_n^2 = 2(n-1). The limit (R + Z)/sqrt 2 is the
  mixture 0.5 N(1/sqrt 2, 1/2) + 0.5 N(-1/sqrt 2, 1/2): variance 1, fourth
  moment 2.5 (not 3). Its density is 0.342 at 0 and 0.336 at +-0.5, so it
  is flat-topped, not two-humped: the modes are 2 sd apart, the boundary
  case. (postgrad.md calls it "two-humped"; reported, not repeated.)
  Simulated with n = 50, 20000 sums (kit.rng(1223)).
- Second-order delta: g(x) = x^2 at theta = 0, Uniform(-sqrt 3, sqrt 3)
  (sigma^2 = 1), n = 30: n Xbar^2 has simulated mean 0.99 and
  P(> 3.841) = 0.047, against chi^2_1 (mean 1, 0.05). g''(0) sigma^2/2 = 1.
- Berry-Esseen for Exponential(1): rho = E|X - 1|^3 = 12/e - 2 = 2.4146,
  sigma = 1, C = 0.4748, so the bound is 1.146/sqrt n. Exact Kolmogorov
  distance (Gamma(n, 1/n)): 0.159 (n = 1), 0.042 (n = 10), 0.0133
  (n = 100), 0.0042 (n = 1000); sqrt(n) D_n settles near 0.133, so the
  bound is 8.6 times the exact error at n = 100 and n = 1000.
- Stable scaling: symmetric Pareto, alpha = 1.5 (kit.rng(1224), 4000 sums
  per n, drawn in chunks of 500). IQR of the sum over sqrt n: 4.43, 5.85,
  7.07, 8.77, 10.75, 12.91 for n = 10, 30, 100, 300, 1000, 3000; over
  n^(1/1.5): 3.02, 3.32, 3.28, 3.39, 3.40, 3.40.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


def kolmogorov_exp(n: int) -> float:
    g = stats.gamma(n, scale=1 / n)
    z = np.linspace(-6, 8, 40001)
    return float(np.max(np.abs(g.cdf(1 + z / np.sqrt(n)) - stats.norm.cdf(z))))


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Large samples, as theorems. "
                "Why does nearly everything become normal when the sample is big enough?"
            )
        )
        self.already()
        self.modes()
        self.sweeping()
        self.not_l1()
        self.strong_law()
        self.lindeberg()
        self.lindeberg_fails()
        self.continuous_mapping()
        self.second_order_delta()
        self.berry_esseen()
        self.stable()
        self.closing_slide(
            [
                r"a.s. $\Rightarrow$ p $\Rightarrow$ d, and $L^p \Rightarrow$ p; no converse in general.",
                r"Strong law: $\bar X_n \to \mu$ a.s. iff $\mathbb{E}|X_1| < \infty$.",
                r"Lindeberg: normal limits need every term negligible.",
                r"Berry-Esseen: error $\le C\rho/(\sigma^3\sqrt n)$.",
            ],
            narration=(
                "Here is what to keep. Almost sure convergence implies convergence in probability, which implies "
                "convergence in distribution, and L p convergence implies convergence in probability. "
                "None of the converses hold in general. "
                "The strong law needs only a finite mean, and the finite mean is also necessary. "
                "Lindeberg-Feller gives a normal limit for unlike terms, provided no single term dominates. "
                "And Berry-Esseen puts a rate of one over root n on the normal approximation, with a constant "
                "that grows with skewness. "
                "The next chapter turns from how statistics behave to which statistic to use."
            ),
            stepping_up=(
                "The research lecture asks what replaces these limits when the dimension grows, when data "
                "arrive one at a time, and when the target is a worst case over a class of functions."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def already(self):
        self.slide("conveniences", "The conveniences the proofs leaned on", book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"Weak law by Chebyshev, which needs $\sigma^2 < \infty$. Central limit theorem by MGFs, for "
            r"i.i.d.\ terms whose MGF exists near $0$. Slutsky, and the delta method with $g'(\theta) \ne 0$.",
            self.tier,
            title="Already proved",
            width=12.6,
            size=th.SIZE_SMALL,
        )
        head = kit.label("This lecture", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        plan = kit.bullets(
            [
                r"Four modes of convergence, and the counterexamples that separate them.",
                r"A strong law that needs only a finite mean.",
                r"A central limit theorem for unlike terms, and a rate for it.",
                r"The delta method when $g'(\theta) = 0$.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
            marker_color=self.color,
            buff=0.28,
        )
        col = VGroup(known, VGroup(head, plan).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The undergraduate proofs were correct, but each leaned on a convenience. "
            "Chebyshev needed a finite variance. "
            "The central limit theorem needed identical terms and a moment generating function near zero. "
            "This lecture traces the boundary of what is actually true. "
            "It separates four modes of convergence. "
            "It proves a strong law from a finite mean alone. "
            "It drops identical distributions and gives a rate. "
            "And it repairs the delta method when the derivative vanishes."
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=0.9)
            t.wait_until("This lecture traces")
            self.play(FadeIn(head), run_time=0.4)
            for i, cue in enumerate(["It separates", "It proves", "It drops", "And it repairs"]):
                t.wait_until(cue)
                self.play(FadeIn(plan[i], shift=RIGHT * 0.15), run_time=0.6)

    def modes(self):
        self.slide("modes", "Four modes of convergence", book_section="s-modes-of-convergence")

        def node(title, tex):
            if "$" in title:
                name = kit.prose(rf"\textbf{{{title}}}", size=th.SIZE_LABEL, color=self.color, width=None)
            else:
                name = kit.label(title, size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
            body = kit.formula(tex, size=th.SIZE_MATH_SMALL - 4)
            inner = VGroup(name, body).arrange(DOWN, buff=0.18)
            box = RoundedRectangle(width=inner.width + 0.5, height=inner.height + 0.4, corner_radius=0.1,
                                   fill_color=th.tint(self.color, 0.07), fill_opacity=1, stroke_width=0)
            inner.move_to(box)
            return VGroup(box, inner)

        a_s = node("Almost surely", r"P\big(\lim_n X_n = X\big) = 1")
        lp = node("In $L^p$", r"\mathbb{E}|X_n - X|^p \to 0")
        pr = node("In probability", r"P(|X_n - X| > \varepsilon) \to 0")
        di = node("In distribution", r"F_n(x) \to F(x) \text{ at continuity points}")
        left = VGroup(a_s, lp).arrange(DOWN, buff=1.0)
        grid = VGroup(left, pr, di).arrange(RIGHT, buff=1.1)
        pr.move_to([pr.get_center()[0], left.get_center()[1], 0])
        di.move_to([di.get_center()[0], left.get_center()[1], 0])
        ar1 = Arrow(a_s.get_right(), pr.get_left() + UP * 0.2, buff=0.12, color=th.INK_3, stroke_width=4)
        ar2 = Arrow(lp.get_right(), pr.get_left() + DOWN * 0.2, buff=0.12, color=th.INK_3, stroke_width=4)
        ar3 = Arrow(pr.get_right(), di.get_left(), buff=0.12, color=th.INK_3, stroke_width=4)
        markov = kit.prose("Markov", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        markov.move_to(ar2.get_center() + np.array([0.6, -0.32, 0]))
        back = CurvedArrow(di.get_bottom() + LEFT * 0.4, pr.get_bottom() + RIGHT * 0.4, angle=-PI / 3,
                           color=self.colors[1], stroke_width=3)
        back_lab = kit.prose("only to a constant", size=th.SIZE_LABEL, color=self.colors[1], width=None)
        back_lab.next_to(back, DOWN, buff=0.1)
        foot = kit.prose(r"No other converse holds in general.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        diagram = VGroup(grid, ar1, ar2, ar3, markov, back, back_lab)
        col = VGroup(diagram, foot).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Four notions of convergence are in circulation. "
            "Almost surely: the ordinary sequence of numbers converges for all outcomes outside a null set. "
            "In L p: the expected p-th power of the gap goes to zero. "
            "In probability, as at the undergraduate tier. "
            "And in distribution, which only looks at the distribution functions. "
            "Almost sure convergence implies convergence in probability. "
            "So does L p convergence, by Markov's inequality applied to the p-th power of the gap. "
            "Convergence in probability implies convergence in distribution. "
            "One converse is worth naming: convergence in distribution to a constant promotes to convergence in "
            "probability. "
            "No other reverse arrow holds in general."
        ) as t:
            t.wait_until("Almost surely:")
            self.play(FadeIn(a_s), run_time=0.6)
            t.wait_until("In L p:")
            self.play(FadeIn(lp), run_time=0.6)
            t.wait_until("In probability, as")
            self.play(FadeIn(pr), run_time=0.6)
            t.wait_until("And in distribution")
            self.play(FadeIn(di), run_time=0.6)
            t.wait_until("Almost sure convergence implies")
            self.play(GrowArrow(ar1), run_time=0.7)
            t.wait_until("So does L p")
            self.play(GrowArrow(ar2), FadeIn(markov), run_time=0.7)
            t.wait_until("Convergence in probability implies")
            self.play(GrowArrow(ar3), run_time=0.7)
            t.wait_until("One converse")
            self.play(Create(back), FadeIn(back_lab), run_time=0.9)
            t.wait_until("No other reverse")
            self.play(FadeIn(foot), run_time=0.6)

    def sweeping(self):
        self.slide("sweeping", "In probability, but nowhere almost surely", book_section="s-modes-of-convergence")
        omega = 0.37
        intervals = [(j / k, (j + 1) / k) for k in range(1, 10) for j in range(k)]
        hits = [1 if lo <= omega <= hi else 0 for lo, hi in intervals]
        line = NumberLine(x_range=[0, 1, 0.1], length=8.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_ticks=False)
        ends = VGroup(kit.math_label("0", size=th.SIZE_LABEL - 2).next_to(line.n2p(0), DOWN, 0.15),
                      kit.math_label("1", size=th.SIZE_LABEL - 2).next_to(line.n2p(1), DOWN, 0.15))
        w_dot = Dot(line.n2p(omega), radius=0.08, color=self.colors[1])
        w_lab = kit.math_label(r"\omega", size=th.SIZE_LABEL, color=self.colors[1]).next_to(w_dot, DOWN, 0.15)
        a_lab = kit.math_label(r"A_n", size=th.SIZE_LABEL, color=self.color)
        ax = kit.axes([0, 46, 5], [0, 1.2, 1], width=8.0, height=1.9, x_numbers=[1, 10, 20, 30, 40],
                      y_numbers=[0, 1], x_label=r"n")
        y_lab = kit.math_label(r"X_n(\omega)", size=th.SIZE_LABEL, color=th.INK_3)
        top = VGroup(line, ends, w_dot, w_lab)
        plot = VGroup(ax)
        left = VGroup(top, plot).arrange(DOWN, buff=1.0)
        y_lab.next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        side = kit.bullets(
            [
                r"$X_n = \mathbf{1}_{A_n}$; the intervals shrink and sweep $[0,1]$ again and again.",
                r"$P(X_n = 1) = |A_n| \to 0$, so $X_n \xrightarrow{p} 0$.",
                r"Every $\omega$ is hit once per sweep, so $X_n(\omega)$ converges for no $\omega$.",
            ],
            size=th.SIZE_SMALL,
            width=4.4,
            buff=0.32,
        )
        row = VGroup(VGroup(left, y_lab), side).arrange(RIGHT, buff=0.6)
        self.place(row)

        def bar(lo, hi):
            return Line(line.n2p(lo), line.n2p(hi), color=self.color, stroke_width=10).shift(UP * 0.28)

        with self.narrate(
            "Here is the counterexample that separates probability from almost sure convergence. "
            "On the unit interval, let X n be the indicator of an interval A n. "
            "The intervals sweep across the line, then sweep again in halves, then thirds, and so on. "
            "Their lengths shrink to zero, so the chance that X n is one goes to zero: convergence in "
            "probability. "
            "Now fix one outcome, omega, and follow the sequence. "
            "Every sweep covers omega exactly once, so the sequence keeps returning to one, forever. "
            "It converges at no point at all."
        ) as t:
            t.wait_until("On the unit interval")
            self.play(Create(line), FadeIn(ends), FadeIn(side[0]), run_time=0.8)
            cur = bar(*intervals[0])
            a_lab.next_to(cur, UP, buff=0.1)
            self.play(Create(cur), FadeIn(a_lab), run_time=0.4)
            t.wait_until("The intervals sweep")
            for lo, hi in intervals[1:10]:
                nb = bar(lo, hi)
                self.play(Transform(cur, nb), a_lab.animate.next_to(nb, UP, buff=0.1), run_time=0.3)
            t.wait_until("Their lengths shrink")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Now fix one")
            self.play(FadeIn(w_dot), FadeIn(w_lab), Create(ax), FadeIn(y_lab), run_time=0.8)
            t.wait_until("Every sweep covers")
            dots = VGroup(*[Dot(ax.c2p(i + 1, h), radius=0.06, color=self.colors[1] if h else th.INK_4)
                            for i, h in enumerate(hits)])
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.06), run_time=2.6)
            t.wait_until("It converges at no")
            self.play(FadeIn(side[2]), run_time=0.6)

    def not_l1(self):
        self.slide("not-l1", "In probability, but not in mean", book_section="s-modes-of-convergence")
        defn = kit.formula(r"X_n = \begin{cases} n & \text{with probability } 1/n \\ 0 & \text{otherwise} "
                           r"\end{cases}", size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 21, 5], [0, 1.15, 0.5], width=6.6, height=3.0, x_numbers=[1, 5, 10, 15, 20],
                      y_numbers=[0, 1], x_label=r"n")
        ns = np.arange(1, 21)
        prob = VGroup(*[Dot(ax.c2p(m, 1 / m), radius=0.07, color=self.color) for m in ns])
        mean = VGroup(*[Dot(ax.c2p(m, 1.0), radius=0.07, color=self.colors[1]) for m in ns])
        key = kit.legend([(r"P(|X_n| > \varepsilon) \le 1/n", self.color), (r"\mathbb{E}|X_n| = 1", self.colors[1])])
        key.move_to(ax.c2p(14, 0.6))
        plot = VGroup(ax, prob, mean, key)
        side = VGroup(
            kit.prose(r"$X_n \xrightarrow{p} 0$, yet $\mathbb{E}|X_n| = n \cdot \tfrac1n = 1$ for every $n$.",
                      size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"A rare, growing value keeps the mean fixed: no $L^1$ convergence.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=4.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(VGroup(defn, plot).arrange(DOWN, buff=0.4), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A second counterexample separates probability from convergence in mean. "
            "Let X n equal n with probability one over n, and zero otherwise. "
            "The chance of being away from zero is one over n, which goes to zero. "
            "But the expected absolute value is n times one over n, which is one, for every n. "
            "A rare value that grows as fast as it gets rarer keeps the mean pinned at one."
        ) as t:
            t.wait_until("Let X n equal")
            self.play(Write(defn), run_time=1.2)
            self.play(Create(ax), run_time=0.6)
            t.wait_until("The chance of being")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in prob], lag_ratio=0.05), run_time=1.4)
            t.wait_until("But the expected")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in mean], lag_ratio=0.05), FadeIn(key),
                      FadeIn(side[0]), run_time=1.4)
            t.wait_until("A rare value")
            self.play(FadeIn(side[1]), run_time=0.6)

    def strong_law(self):
        self.slide("strong-law", "Kolmogorov's strong law", book_section="s-kolmogorov-s-strong-law-of-large-numbers")
        thm = kit.callout(
            "theorem",
            r"For i.i.d.\ $X_1, X_2, \dots$: $\bar X_n \to \mu$ almost surely, for some finite $\mu$, if and only "
            r"if $\mathbb{E}|X_1| < \infty$. Then $\mu = \mathbb{E}[X_1]$.",
            self.tier,
            width=12.6,
            size=th.SIZE_SMALL,
        )
        n_max = 20000
        ax = kit.axes([0, n_max, 2500], [1.5, 3.5, 0.5], width=7.0, height=3.0,
                      x_numbers=[0, 5000, 10000, 15000, 20000], y_numbers=[2, 3], x_label=r"n")
        r = kit.rng(1221)
        a = 1.8
        mu = a / (a - 1)
        paths = VGroup()
        idx = np.unique(np.concatenate([np.arange(1, 200), np.linspace(200, n_max, 400).astype(int)]))
        for i in range(5):
            x = r.pareto(a, n_max) + 1
            rm = np.cumsum(x) / np.arange(1, n_max + 1)
            pts = [ax.c2p(m, float(np.clip(rm[m - 1], 1.5, 3.5))) for m in idx]
            paths.add(VMobject(color=[self.color, self.colors[1], self.colors[2], self.colors[3], th.INK_3][i],
                               stroke_width=2.5).set_points_as_corners(pts))
        mu_line = DashedLine(ax.c2p(0, mu), ax.c2p(n_max, mu), color=th.INK_4, stroke_width=2)
        cap = kit.prose(r"Pareto, $\alpha = 1.8$: mean $2.25$, infinite variance.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None)
        cap.next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        plot = VGroup(ax, mu_line, paths, cap)
        proof = kit.bullets(
            [
                r"Truncate $X_i$ at a growing level.",
                r"Kolmogorov's maximal inequality controls the partial sums.",
                r"Kronecker's lemma turns a convergent series into $\bar X_n \to \mu$.",
            ],
            size=th.SIZE_SMALL,
            width=4.8,
            buff=0.3,
        )
        row = VGroup(plot, proof).arrange(RIGHT, buff=0.6)
        col = VGroup(thm, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Kolmogorov's strong law is both stronger and cheaper than the weak law. "
            "For i.i.d. variables, the sample mean converges almost surely if and only if the first absolute "
            "moment is finite, and then the limit is the mean. "
            "No variance is needed. "
            "Here are five running means from a Pareto population with a finite mean of 2.25 and infinite "
            "variance. "
            "Each path wanders, then settles onto the mean. "
            "The proof avoids Chebyshev. "
            "It truncates each variable at a growing level, controls the partial sums with Kolmogorov's "
            "maximal inequality, and passes to the averages with Kronecker's lemma."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Here are five")
            self.play(Create(ax), FadeIn(cap), Create(mu_line), run_time=0.8)
            t.wait_until("Each path wanders")
            self.play(LaggedStart(*[Create(p) for p in paths], lag_ratio=0.15), run_time=3.0, rate_func=linear)
            t.wait_until("It truncates")
            self.play(LaggedStart(*[FadeIn(p, shift=RIGHT * 0.15) for p in proof], lag_ratio=0.5), run_time=2.0)

    def lindeberg(self):
        self.slide("lindeberg", "The Lindeberg-Feller theorem", book_section="s-the-lindeberg-feller-central-limit-theorem")
        setup = kit.prose(r"For each $n$: independent $X_{n,1},\dots,X_{n,n}$, not necessarily identical, with "
                          r"mean $0$ and variances $\sigma_{n,i}^2$; $s_n^2 = \sum_i \sigma_{n,i}^2$.",
                          size=th.SIZE_SMALL, width=12.4)
        cond = kit.callout(
            "assumption",
            kit.formula(r"\frac{1}{s_n^2}\sum_{i=1}^{n} \mathbb{E}\Bigl[X_{n,i}^2\,\mathbf{1}\{|X_{n,i}| > "
                        r"\varepsilon s_n\}\Bigr] \to 0 \quad \text{for every } \varepsilon > 0",
                        size=th.SIZE_MATH_SMALL),
            self.tier,
            title="Lindeberg condition",
            width=12.4,
        )
        concl = kit.callout(
            "theorem",
            kit.formula(r"\frac{1}{s_n}\sum_{i=1}^{n} X_{n,i} \xrightarrow{d} N(0,1)", size=th.SIZE_MATH_SMALL),
            self.tier,
            title="Then",
            width=12.4,
        )
        note = kit.prose(r"i.i.d.\ case: $X_{n,i} = (X_i - \mu)/\sigma$; finite variance gives the condition by "
                         r"dominated convergence. The proof uses characteristic functions, which always exist.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        col = VGroup(setup, cond, concl, note).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The Lindeberg-Feller theorem drops identical distributions. "
            "For each n, take n independent terms with mean zero, possibly all different, and let s n squared "
            "be their total variance. "
            "The Lindeberg condition asks that the variance each term carries on the event where it is large, "
            "compared with s n, makes up a vanishing share of the total. "
            "Under that condition, the standardised sum is asymptotically standard normal. "
            "The i.i.d. theorem is the special case where every term is a standardised observation, and there "
            "the condition follows from a finite variance alone. "
            "No moment generating function is needed, because the proof uses characteristic functions."
        ) as t:
            t.wait_until("For each n")
            self.play(FadeIn(setup), run_time=0.8)
            t.wait_until("The Lindeberg condition")
            self.play(FadeIn(cond, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Under that condition")
            self.play(FadeIn(concl, shift=UP * 0.1), run_time=0.9)
            t.wait_until("The i.i.d. theorem")
            self.play(FadeIn(note), run_time=0.8)

    def lindeberg_fails(self):
        self.slide("dominant-term", "When one term dominates", book_section="s-where-the-conditions-bite")
        n = 50
        r = kit.rng(1223)
        R = r.choice([-1, 1], 20000)
        rest = r.uniform(-np.sqrt(3), np.sqrt(3), (20000, n - 1)).sum(axis=1)
        s = (np.sqrt(n - 1) * R + rest) / np.sqrt(2 * (n - 1))
        edges = np.arange(-3.5, 3.51, 0.25)
        counts, _ = np.histogram(s, bins=edges)
        ax = kit.axes([-3.5, 3.5, 1], [0, 0.5, 0.1], width=7.4, height=3.4, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3])
        hist = kit.bars(ax, edges, counts / (len(s) * 0.25), color=self.colors[1], fill_opacity=0.3)
        mix = lambda x: 0.5 * stats.norm.pdf(x, 1 / np.sqrt(2), 1 / np.sqrt(2)) + \
            0.5 * stats.norm.pdf(x, -1 / np.sqrt(2), 1 / np.sqrt(2))
        limit = kit.density(ax, mix, color=self.color, fill_opacity=0)
        normal = kit.density(ax, stats.norm.pdf, color=th.INK_4, fill_opacity=0)
        key = kit.legend([(r"(R + Z)/\sqrt2", self.color), (r"N(0,1)", th.INK_4)])
        key.move_to(ax.c2p(2.6, 0.43))
        plot = VGroup(ax, hist, normal, limit, key)
        side = VGroup(
            kit.formula(r"X_{n,1} = \sqrt{n-1}\,R,\quad R = \pm 1", size=th.SIZE_MATH_SMALL - 4),
            kit.prose(r"$X_{n,2},\dots,X_{n,n}$ i.i.d., mean $0$, variance $1$. So $s_n^2 = 2(n-1)$, and one term "
                      r"holds half of it.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"Limit: a flat-topped mixture of two normals, fourth moment $2.5$, not $3$.",
                      size=th.SIZE_SMALL, color=th.BAD, width=4.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        cap = kit.prose(r"$n = 50$, the rest Uniform$(-\sqrt3, \sqrt3)$; 20{,}000 sums.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None)
        cap.next_to(ax, DOWN, buff=0.55).align_to(ax, LEFT)
        row = VGroup(VGroup(plot, cap), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The condition fails exactly when one term can dominate. "
            "Let the first term be root n minus 1 times a fair plus or minus one, and the other n minus 1 terms "
            "i.i.d. with variance one. "
            "Then the first term carries half of the total variance, for every n. "
            "Its shape never washes out. "
            "The standardised sum converges to R plus Z, over root 2: a mixture of two normals with a flat top, "
            "not the normal curve. "
            "Had the dominant term itself been normal, the limit would still be normal. "
            "Lindeberg is sufficient, and only necessary once every term is negligible."
        ) as t:
            t.wait_until("Let the first term")
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("Then the first term")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("Its shape never")
            self.play(Create(ax), Create(normal.curve), FadeIn(cap), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.6)
            t.wait_until("The standardised sum")
            self.play(Create(limit.curve), FadeIn(key), FadeIn(side[2]), run_time=1.2)

    def continuous_mapping(self):
        self.slide("continuous-mapping", "Continuous mapping", book_section="s-continuous-mapping-and-a-gap-it-closes")
        thm = kit.callout(
            "theorem",
            r"If $X_n \xrightarrow{d} X$ and $g$ is continuous on a set of probability $1$ under the law of $X$, "
            r"then $g(X_n) \xrightarrow{d} g(X)$. The same holds for $\xrightarrow{p}$, with $g$ continuous "
            r"everywhere.",
            self.tier,
            width=12.4,
            size=th.SIZE_SMALL,
        )
        d = kit.Derivation(
            [
                r"\tfrac1n \textstyle\sum_i X_i^2 &\xrightarrow{p} \sigma^2 + \mu^2, \qquad \bar X_n^2 \xrightarrow{p} \mu^2",
                r"S_n^2 &\xrightarrow{p} \sigma^2",
                r"S_n = \sqrt{S_n^2} &\xrightarrow{p} \sigma",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        notes = ["weak law, twice", r"combine; $n/(n-1) \to 1$", r"$g(x) = \sqrt x$ on $(0, \infty)$"]
        tags = VGroup(*[kit.prose(s, size=th.SIZE_LABEL, color=self.color, width=None) for s in notes])
        col = VGroup(thm, d).arrange(DOWN, buff=0.55)
        self.place(col)
        d.shift(LEFT * 1.2)
        for tag, line in zip(tags, d.lines):
            tag.move_to([th.SAFE_RIGHT - tag.width / 2, line.get_center()[1], 0])
        with self.narrate(
            "One more tool closes a gap the undergraduate argument left open. "
            "The continuous mapping theorem says a continuous function preserves convergence in distribution, "
            "and, if it is continuous everywhere, convergence in probability. "
            "Here is the gap. Slutsky's step needed S n to converge to σ. "
            "The weak law, applied twice, sends the mean of the squares and the square of the mean to their "
            "limits. "
            "Combining them gives S n squared converging to σ². "
            "And the square root is continuous on the positive half-line, so S n converges to σ."
        ) as t:
            t.wait_until("The continuous mapping")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.9)
            t.wait_until("The weak law, applied")
            self.play(d.show(0), FadeIn(tags[0]), run_time=1.0)
            t.wait_until("Combining them")
            self.play(d.show(1), FadeIn(tags[1]), run_time=0.9)
            t.wait_until("And the square root")
            self.play(d.show(2), FadeIn(tags[2]), run_time=0.9)

    def second_order_delta(self):
        self.slide("second-order-delta", "The delta method when g′(θ) = 0",
                   book_section="s-the-delta-method-when-the-derivative-vanishes")
        d = kit.Derivation(
            [
                r"g(\hat\theta_n) - g(\theta) &\approx \tfrac12 g''(\theta)(\hat\theta_n - \theta)^2",
                r"n(\hat\theta_n - \theta)^2 &\xrightarrow{d} \sigma^2\chi^2_1",
                r"n\bigl(g(\hat\theta_n) - g(\theta)\bigr) &\xrightarrow{d} \tfrac{g''(\theta)\sigma^2}{2}\,\chi^2_1",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.42,
        )
        n = 30
        r = kit.rng(1222)
        u = r.uniform(-np.sqrt(3), np.sqrt(3), (20000, n))
        q = n * u.mean(axis=1) ** 2
        edges = np.arange(0, 6.01, 0.25)
        counts, _ = np.histogram(q, bins=edges)
        ax = kit.axes([0, 6, 1], [0, 1.6, 0.5], width=5.2, height=2.8, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4, 5, 6])
        hist = kit.bars(ax, edges, counts / (len(q) * 0.25), color=self.colors[1], fill_opacity=0.3)
        chi = kit.density(ax, lambda x: min(stats.chi2.pdf(x, 1), 1.6), x_range=[0.01, 6], color=self.color,
                          fill_opacity=0)
        cap = kit.prose(r"$n\bar X^2$ against $\chi^2_1$: $g(x) = x^2$ at $\theta = 0$, "
                        r"Uniform$(-\sqrt3, \sqrt3)$ data, $n = 30$.", size=th.SIZE_LABEL, color=th.INK_3, width=5.6)
        right = VGroup(VGroup(ax, hist, chi), cap).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        warn = kit.prose(r"Normaliser $n$, not $\sqrt n$; error $O_p(n^{-1})$; a skewed limit. The first-order "
                         r"formula would report a standard error of $0$.", size=th.SIZE_SMALL, color=th.BAD, width=6.4)
        left = VGroup(d, warn).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "If g prime of θ is zero, the first-order delta method reports a limiting variance of zero, which is "
            "wrong. "
            "Expand to second order instead: the change in g is a half g double prime times the squared error. "
            "Squaring the central limit statement, by continuous mapping, sends n times the squared error to "
            "σ² times a chi-square with one degree of freedom. "
            "So n times the change in g converges to a scaled chi-square. "
            "Here is g of x equal to x squared at zero, for uniform data. "
            "n x̄ squared matches the chi-square curve. "
            "The normaliser is n, not root n, and the limit is skewed. "
            "Reporting a standard error of zero would claim a precision nobody has."
        ) as t:
            t.wait_until("Expand to second")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Squaring the central")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So n times")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Here is g of x")
            self.play(Create(ax), FadeIn(cap), run_time=0.7)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.4)
            t.wait_until("n x̄ squared matches")
            self.play(Create(chi.curve), run_time=1.0)
            t.wait_until("The normaliser is n")
            self.play(FadeIn(warn), run_time=0.7)

    def berry_esseen(self):
        self.slide("berry-esseen", "Berry-Esseen: a rate", book_section="s-berry-esseen-a-rate-for-the-central-limit-theorem")
        f = kit.formula(r"\sup_x \left| P\!\left(\frac{\sqrt n(\bar X_n - \mu)}{\sigma} \le x\right) - \Phi(x) \right|"
                        r" \le \frac{C\rho}{\sigma^3\sqrt n}", size=th.SIZE_MATH_SMALL)
        sub = kit.prose(r"$\rho = \mathbb{E}|X_1 - \mu|^3 < \infty$; $C \approx 0.4748$ (Shevtsova).",
                        size=th.SIZE_SMALL, color=th.INK_3, width=None)
        # Log-log axes, shifted by 3 decades so the baseline sits at 0.001.
        ax = kit.axes([0, 3, 1], [0, 3.5, 1], width=6.6, height=3.4)
        for v, txt in [(0, "1"), (1, "10"), (2, "100"), (3, "1000")]:
            ax.add(kit.math_label(txt, size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, 0.15))
        for v, txt in [(0, "0.001"), (1, "0.01"), (2, "0.1"), (3, "1")]:
            ax.add(kit.math_label(txt, size=th.SIZE_LABEL - 2).next_to(ax.c2p(0, v), LEFT, 0.12))
        ax.add(kit.math_label("n", size=th.SIZE_LABEL).next_to(ax.c2p(3, 0), DOWN, 0.55))
        rho = 12 / np.e - 2
        ns = np.unique(np.round(np.logspace(0, 3, 50)).astype(int))
        exact = VMobject(color=self.color, stroke_width=th.STROKE_CURVE).set_points_smoothly(
            [ax.c2p(np.log10(m), np.log10(kolmogorov_exp(int(m))) + 3) for m in ns])
        bound = DashedLine(ax.c2p(0, np.log10(0.4748 * rho) + 3), ax.c2p(3, np.log10(0.4748 * rho) + 1.5),
                           color=self.colors[1], stroke_width=3)
        key = kit.legend([(r"\text{bound } 1.146/\sqrt n", self.colors[1]), (r"\text{exact, Exponential}(1)",
                                                                             self.color)])
        plot = VGroup(ax, exact, bound)
        side = VGroup(
            key,
            kit.table([["$1$", "$0.159$", "$1.146$"], ["$10$", "$0.042$", "$0.363$"], ["$100$", "$0.013$", "$0.115$"]],
                      header=["$n$", "exact", "bound"], align=["r", "r", "r"], size=th.SIZE_SMALL),
            kit.prose(r"Both fall like $n^{-1/2}$; the constant grows with the skewness $\rho/\sigma^3$.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        col = VGroup(VGroup(f, sub).arrange(DOWN, buff=0.2), row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "The central limit theorem says nothing about any particular n. "
            "Berry-Esseen does. "
            "If the third absolute central moment, rho, is finite, the largest gap between the standardised mean's "
            "distribution function and Φ is at most a universal constant, times rho over σ cubed, over root n. "
            "The best known constant is close to 0.4748. "
            "For an exponential population, rho is 12 over e, minus 2, so the bound is about 1.15 over root n. "
            "On log scales, the exact error and the bound run parallel, both falling like one over root n. "
            "The bound is conservative, by a factor of almost nine here. "
            "The constant grows with the standardised third moment, a measure of skewness. "
            "This is the precise content of the rule that skewed populations need larger samples."
        ) as t:
            self.play(Write(f), run_time=1.6)
            t.wait_until("The best known")
            self.play(FadeIn(sub), run_time=0.6)
            t.wait_until("For an exponential")
            self.play(Create(ax), run_time=0.8)
            self.play(Create(bound), FadeIn(side[0]), run_time=0.9)
            t.wait_until("On log scales")
            self.play(Create(exact), run_time=1.6)
            t.wait_until("The bound is conservative")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("The constant grows")
            self.play(FadeIn(side[2]), run_time=0.7)

    def stable(self):
        self.slide("stable", "Infinite variance: a stable limit", book_section="s-where-the-conditions-bite")
        r = kit.rng(1224)
        a = 1.5
        ns = [10, 30, 100, 300, 1000, 3000]
        iq_root, iq_stable = [], []
        for m in ns:
            # 4000 sums in chunks of 500, to keep memory small.
            s = np.concatenate([((r.pareto(a, (500, m)) + 1) * r.choice([-1, 1], (500, m))).sum(axis=1)
                                for _ in range(8)])
            iq_root.append(float(np.subtract(*np.percentile(s / np.sqrt(m), [75, 25]))))
            iq_stable.append(float(np.subtract(*np.percentile(s / m ** (1 / a), [75, 25]))))
        ax = kit.axes([1, 3.5, 0.5], [0, 16, 4], width=6.6, height=3.4, y_numbers=[0, 4, 8, 12, 16])
        for v, txt in [(1, "10"), (2, "100"), (3, "1000")]:
            ax.add(kit.math_label(txt, size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, 0.15))
        ax.add(kit.math_label("n", size=th.SIZE_LABEL).next_to(ax.c2p(3.5, 0), DOWN, 0.55))
        y_t = kit.prose("spread of the scaled sum (IQR)", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        y_t.next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        pts1 = [ax.c2p(np.log10(m), v) for m, v in zip(ns, iq_root)]
        pts2 = [ax.c2p(np.log10(m), v) for m, v in zip(ns, iq_stable)]
        l1 = VMobject(color=self.colors[1], stroke_width=3).set_points_as_corners(pts1)
        l2 = VMobject(color=self.color, stroke_width=3).set_points_as_corners(pts2)
        d1 = VGroup(*[Dot(p, radius=0.07, color=self.colors[1]) for p in pts1])
        d2 = VGroup(*[Dot(p, radius=0.07, color=self.color) for p in pts2])
        key = kit.legend([(r"\text{divided by } \sqrt n", self.colors[1]), (r"\text{divided by } n^{1/\alpha}",
                                                                            self.color)])
        key.move_to(ax.c2p(1.75, 13.5))
        plot = VGroup(ax, y_t, l1, l2, d1, d2, key)
        side = VGroup(
            kit.prose(r"Symmetric Pareto tails, $\alpha = 1.5$: $\sigma^2 = \infty$.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"Scaling by $\sqrt n$ never settles. The right scale is $n^{1/\alpha}$, and the limit is "
                      r"$\alpha$-stable; the normal is the case $\alpha = 2$.", size=th.SIZE_SMALL, color=th.INK_2,
                      width=4.6),
            kit.prose(r"Cauchy, $\alpha = 1$: averaging buys nothing at all.", size=th.SIZE_SMALL, color=th.BAD,
                      width=4.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "When the variance is infinite, the normal limit disappears altogether. "
            "Suppose the tails decay like a power, with index α between 0 and 2. "
            "Here α is 1.5. "
            "Divide the sum by root n, and its spread keeps growing as n grows. "
            "Divide by n to the one over α instead, and the spread settles. "
            "The limit is an α-stable distribution, and the normal is the special case α equal to 2. "
            "The Cauchy distribution, with α equal to 1, is the extreme case, where the average is no better "
            "than one observation."
        ) as t:
            t.wait_until("Here α is")
            self.play(FadeIn(side[0]), Create(ax), FadeIn(y_t), run_time=0.9)
            t.wait_until("Divide the sum by root n")
            self.play(Create(l1), LaggedStart(*[FadeIn(d, scale=0.5) for d in d1], lag_ratio=0.15), run_time=1.4)
            t.wait_until("Divide by n to")
            self.play(Create(l2), LaggedStart(*[FadeIn(d, scale=0.5) for d in d2], lag_ratio=0.15), FadeIn(key),
                      run_time=1.4)
            t.wait_until("The limit is")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("The Cauchy distribution")
            self.play(FadeIn(side[2]), run_time=0.6)
