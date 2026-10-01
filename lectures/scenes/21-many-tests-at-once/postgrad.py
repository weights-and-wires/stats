"""Chapter 21, postgraduate tier: proving BH, empirical Bayes, and selection.

Teaches from content/chapters/21-many-tests-at-once/postgrad.md. The tier
has no worked example; the simulations below are illustrations. Numbers
(checked with numpy and scipy):

- BH at q = 0.10 on m = 100 one-sided z-tests, m0 = 80 null, 20 with mean
  3, 20000 batches each: independent (seed 2111) FDR 0.0805 (s.e. 0.0005);
  equicorrelated with rho = 0.5, which satisfies PRDS (seed 2112), FDR
  0.069 (s.e. 0.001). Bound (m0/m)q = 0.08.
- Harmonic numbers: c(100) = 5.187 (ln 100 + gamma = 5.182);
  c(1000) = 7.485 (7.485).
- Two-groups model, pi0 = 0.9, f0 = N(0, 1), f1 = N(3, 1): fdr(2) = 0.668,
  fdr(2.5) = 0.309, fdr(3) = 0.091; tail Fdr(2.5) = 0.075, which equals
  E[fdr(Z) | Z >= 2.5] because fdr(z) f(z) = pi0 f0(z).
- Storey, m = 1000 p-values, 800 uniform and 200 from z ~ N(3, 1) (seed
  2114): 391 exceed 0.5, so pi0-hat(0.5) = 391/500 = 0.782.
- Polyhedral illustration: lasso with X = I (n = p = 2) and lambda = 1 is
  soft thresholding, so {A = {1}, s = +} = {y1 > 1, |y2| <= 1}. At
  y = (1.9, 0.4) under mu = 0: naive one-sided p = P(Z > 1.9) = 0.0287;
  selective p = P(Z > 1.9 | Z > 1) = 0.0287/0.1587 = 0.181.
- Knockoff illustration, orthogonal design (X^T y and an independent
  knockoff copy are N(beta, I) and N(0, I)), W_j = |X_j^T y| - |Xk_j^T y|,
  60 features, 15 with beta = 3.5 (seed 2117), knockoff+ at q = 0.2:
  tau = 1.504, 15 selected (13 true, 2 false), 2 with W <= -tau, estimated
  FDP (1 + 2)/15 = 0.2.
- Empirical null: 10000 null z-scores with sd 1.3 (seed 2118). Expected
  count beyond |z| > 3: 27.0 under N(0, 1), 210.2 under N(0, 1.3^2).
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

Q = 0.10


def _bh_count(p, q):
    m = len(p)
    ok = np.nonzero(np.sort(p) <= np.arange(1, m + 1) / m * q)[0]
    return 0 if len(ok) == 0 else int(ok.max()) + 1


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration="Many tests at once, as theorems. What breaks when you run a thousand tests?"
        )
        self.open_questions()
        self.bh_theorem()
        self.leave_one_out()
        self.fdr_check()
        self.dependence()
        self.two_groups()
        self.tail_average()
        self.storey()
        self.polyhedral()
        self.knockoffs()
        self.empirical_null()
        self.more_bites()
        self.closing_slide(
            [
                r"BH: $\text{FDR} \le (m_0/m)q$, by a leave-one-out device; also under PRDS.",
                r"Any dependence: replace $q$ by $q/c(m)$, $c(m) \approx \ln m + \gamma$.",
                r"$\text{Fdr}(z_0) = \mathbb{E}_f[\text{fdr}(Z) \mid Z \ge z_0]$ in the two-groups model.",
                r"Selection by the data: condition on it, or build in symmetry with knockoffs.",
            ],
            narration=(
                "Here is what to keep. Benjamini-Hochberg holds the false discovery rate at m nought over m "
                "times q, by a leave-one-out argument, and the same bound survives positive regression "
                "dependence. "
                "Under arbitrary dependence, divide q by the harmonic number, about log m. "
                "In the two-groups model, the tail-area rate is the average of the local false discovery rate "
                "over the rejected tail. "
                "And when the data chose the hypothesis, either condition on the selection, or build the "
                "control into a symmetric construction. "
                "The next chapter turns from testing one difference at a time to describing a whole relationship "
                "with a model."
            ),
            stepping_up=(
                "The research lecture replaces p-values by e-values, asks whether these guarantees changed "
                "replication, and meets the winner's curse on public leaderboards."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def open_questions(self):
        self.slide("open-questions", "What the algorithm leaves unproved", book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"Benjamini-Hochberg rejects $H_{(1)},\dots,H_{(k)}$ for the largest $k$ with $p_{(k)} \le (k/m)q$, "
            r"and $\text{FDR} = \mathbb{E}[V/\max(R,1)]$.",
            self.tier, title="Already stated", width=12.4, size=th.SIZE_SMALL,
        )
        gaps = kit.bullets(
            [
                r"Why does it control the false discovery rate?",
                r"What weaker condition replaces independence, and what if none holds?",
                r"What is a false discovery rate as a posterior probability?",
                r"What if the hypothesis was chosen with the same data that tests it?",
            ],
            size=th.SIZE_BODY - 2, width=12.0, marker_color=self.color, buff=0.3,
        )
        col = VGroup(known, gaps).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The undergraduate tier gave Benjamini-Hochberg as an algorithm to trust. "
            "This lecture answers four questions it left open. "
            "Why does it control the false discovery rate? "
            "What weaker condition can replace independence, and what if none holds? "
            "What does a false discovery rate mean as a posterior probability? "
            "And what happens when the hypothesis was chosen by looking at the same data?"
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=0.8)
            for row, cue in zip(gaps, ["Why does it", "What weaker", "What does a false", "And what happens"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def bh_theorem(self):
        self.slide("bh-theorem", "The Benjamini-Hochberg theorem", book_section="s-the-benjamini-hochberg-theorem")
        body = VGroup(
            kit.prose(r"Let $p_1,\dots,p_m$ be p-values, $m_0$ of them for true nulls. Each true-null $p_i$ is "
                      r"exactly $\mathrm{Uniform}(0,1)$ and independent of the rest. Then BH at level $q$ gives",
                      size=th.SIZE_SMALL, width=11.0),
            kit.formula(r"\text{FDR} = \mathbb{E}\left[\frac{V}{\max(R,1)}\right] \le \frac{m_0}{m}\,q \le q",
                        color=self.color),
        ).arrange(DOWN, buff=0.4)
        box = kit.callout("theorem", body, self.tier, title="Theorem (Benjamini and Hochberg)", width=12.0)
        slack = kit.prose(r"The factor $m_0/m$ is slack the procedure leaves unused; Storey's estimate, later, "
                          r"spends it.", size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        col = VGroup(box, slack).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Here is the statement. "
            "Suppose each true-null p-value is exactly uniform, and independent of all the others. "
            "Then the false discovery rate of Benjamini-Hochberg at level q is at most m nought over m times q. "
            "That is at most q, and strictly less whenever some nulls are false. "
            "Keep that factor m nought over m in mind: it is slack an adaptive procedure can spend."
        ) as t:
            self.play(FadeIn(box.panel), FadeIn(box[1]), FadeIn(box.tag), run_time=0.6)
            t.wait_until("Suppose each")
            self.play(FadeIn(body[0]), run_time=0.8)
            t.wait_until("Then the false")
            self.play(Write(body[1]), run_time=1.4)
            t.wait_until("Keep that factor")
            self.play(FadeIn(slack), run_time=0.7)

    def leave_one_out(self):
        self.slide("leave-one-out", "The step that carries the proof", book_section="s-the-benjamini-hochberg-theorem")
        line = NumberLine(x_range=[0, 0.12, 0.02], length=7.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False)
        nums = VGroup(*[kit.math_label(f"{v:g}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, buff=0.18)
                        for v in (0, 0.04, 0.08, 0.12)])
        others = [0.002, 0.006, 0.011, 0.019, 0.027, 0.048, 0.07, 0.093, 0.11]
        odots = VGroup(*[Dot(line.n2p(v) + UP * 0.25, radius=0.07, color=th.INK_4) for v in others])
        thr = 0.035
        bar = DashedLine(line.n2p(thr) + DOWN * 0.1, line.n2p(thr) + UP * 1.1, color=self.color, stroke_width=3)
        bar_t = kit.math_label(r"R_i\,q/m", size=th.SIZE_LABEL, color=self.color).next_to(bar, UP, buff=0.1)
        zone = Rectangle(width=line.n2p(thr)[0] - line.n2p(0)[0], height=0.5, stroke_width=0,
                         fill_color=self.color, fill_opacity=0.15)
        zone.move_to((line.n2p(0) + line.n2p(thr)) / 2 + UP * 0.25)
        tracker = ValueTracker(0.09)
        pi = always_redraw(lambda: Dot(line.n2p(tracker.get_value()) + UP * 0.65, radius=0.1,
                                       color=th.BAD if tracker.get_value() <= thr else self.colors[1]))
        pi_t = always_redraw(lambda: kit.math_label(r"p_i", size=th.SIZE_LABEL, color=th.BAD)
                             .next_to(line.n2p(tracker.get_value()) + UP * 0.65, UP, buff=0.12))
        picture = VGroup(line, nums, zone, odots, bar, bar_t)
        d = kit.Derivation(
            [
                r"R_i &= \#\text{rejections with } p_i \text{ replaced by } 0",
                r"H_i \text{ rejected} &\iff p_i \le R_i q/m, \quad \text{and then } R = R_i",
                r"\mathbb{E}\Big[\tfrac{\mathbf 1\{p_i \le R_iq/m\}}{R_i} \,\Big|\, p_{-i}\Big] &= \frac{R_iq/m}{R_i} "
                r"= \frac{q}{m}",
                r"\text{FDR} &= \sum_{i \in \text{true}} \mathbb{E}\Big[\tfrac{\mathbf 1\{H_i \text{ rejected}\}}{R}\Big] "
                r"\le m_0\,\frac{q}{m}",
            ],
            size=th.SIZE_MATH_SMALL - 4,
            buff=0.32,
        )
        col = VGroup(picture, d).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The proof rests on a leave-one-out device. "
            "Fix one true null, and let R i be the number of rejections when its p-value is replaced by zero, "
            "the others left alone. "
            "A short combinatorial argument shows the procedure rejects this hypothesis exactly when p i is at "
            "most R i q over m, and then it makes exactly R i rejections. "
            "So the bar p i faces is built entirely from everyone else's p-values. "
            "Given those, p i is uniform, so it falls under the bar with probability R i q over m, and each "
            "rejection contributes one over R i. "
            "The expected contribution is q over m. "
            "Summing over the m nought true nulls gives the theorem. "
            "Marden, chapter 16, has the full argument."
        ) as t:
            self.play(Create(line), FadeIn(nums), run_time=0.6)
            t.wait_until("Fix one true null")
            self.play(LaggedStart(*[FadeIn(o, scale=0.5) for o in odots], lag_ratio=0.1), d.show(0), run_time=1.2)
            t.wait_until("A short combinatorial")
            self.play(Create(bar), FadeIn(bar_t), FadeIn(zone), d.show(1), run_time=1.2)
            t.wait_until("So the bar")
            self.add(pi, pi_t)
            self.play(tracker.animate.set_value(0.015), run_time=1.6)
            self.play(tracker.animate.set_value(0.06), run_time=1.2)
            t.wait_until("Given those")
            self.play(tracker.animate.set_value(0.022), run_time=1.0)
            t.wait_until("The expected contribution")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Summing over")
            self.play(d.show(3), run_time=1.0)

    def fdr_check(self):
        self.slide("fdr-check", "The bound, checked by simulation", book_section="s-the-benjamini-hochberg-theorem")
        m, m0, reps = 100, 80, 20000
        mu = np.r_[np.full(m - m0, 3.0), np.zeros(m0)]
        res = []
        for rho, seed in [(0.0, 2111), (0.5, 2112)]:
            r = kit.rng(seed)
            fdp = []
            for _ in range(reps):
                common = r.normal()
                e = np.sqrt(1 - rho) * r.normal(size=m) + np.sqrt(rho) * common
                p = stats.norm.sf(mu + e)
                k = _bh_count(p, Q)
                if k:
                    rej = p <= np.sort(p)[k - 1]
                    fdp.append(rej[m - m0:].sum() / k)
                else:
                    fdp.append(0.0)
            res.append(float(np.mean(fdp)))
        ax = kit.axes([0, 3, 1], [0, 0.11, 0.02], width=5.6, height=3.8, y_numbers=[0, 0.04, 0.08], decimals=2)
        bars = VGroup()
        for i, (v, col) in enumerate(zip(res, [self.color, self.colors[1]])):
            bars.add(kit.bars(ax, [i + 0.55, i + 1.45], [v], color=col, fill_opacity=0.45))
        bound = DashedLine(ax.c2p(0, 0.08), ax.c2p(3, 0.08), color=th.BAD, stroke_width=3)
        bt = kit.math_label(r"(m_0/m)\,q = 0.08", size=th.SIZE_LABEL, color=th.BAD).next_to(bound, UP, buff=0.08)
        bt.align_to(bound, RIGHT)
        names = VGroup(*[kit.label(s, size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(i + 1, 0), DOWN, buff=0.2)
                         for i, s in enumerate(["independent", "correlated 0.5"])])
        vals = VGroup(*[kit.math_label(f"{v:.3f}", size=th.SIZE_LABEL, color=th.INK)
                        .next_to(b, UP, buff=0.08) for v, b in zip(res, bars)])
        plot = VGroup(ax, bars, bound, bt, names, vals)
        side = VGroup(
            kit.prose(r"$m = 100$ one-sided $z$-tests, $m_0 = 80$, the other 20 with mean 3. BH at $q = 0.10$, "
                      r"20{,}000 batches each.", size=th.SIZE_SMALL, width=5.4),
            kit.prose(r"Independent: the bound is attained. Equicorrelated: still below it.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=5.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Check the bound by simulation. "
            "Take 100 one-sided z-tests, 80 of them true nulls, at q equal to 0.10. "
            "The theorem promises a false discovery rate of at most 0.08. "
            "With independent tests, twenty thousand batches give 0.0805: the bound is tight. "
            "With every pair of test statistics correlated at a half, the rate is 0.069, still below it."
        ) as t:
            self.play(FadeIn(side[0]), Create(ax), FadeIn(names), run_time=0.9)
            t.wait_until("The theorem promises")
            self.play(Create(bound), FadeIn(bt), run_time=0.7)
            t.wait_until("With independent")
            self.play(GrowFromEdge(bars[0], DOWN), FadeIn(vals[0]), run_time=0.8)
            t.wait_until("With every pair")
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(vals[1]), FadeIn(side[1]), run_time=0.8)

    def dependence(self):
        self.slide("dependence", "PRDS keeps the bound; otherwise pay log m",
                   book_section="s-the-benjamini-hochberg-theorem")
        prds = kit.callout(
            "definition",
            r"Conditioning on one true null's p-value being small cannot make another true null's p-value more "
            r"likely to be large. Multivariate normal statistics with nonnegative correlations satisfy it.",
            self.tier, title="Positive regression dependency on a subset (PRDS), loosely", width=12.4,
            size=th.SIZE_SMALL,
        )
        m = 100
        cm = float((1 / np.arange(1, m + 1)).sum())
        ax = kit.axes([0, 30, 5], [0, 0.032, 0.01], width=6.0, height=3.0, x_numbers=[0, 10, 20, 30],
                      y_numbers=[0, 0.01, 0.02, 0.03], decimals=2, x_label="k")
        bh = ax.plot(lambda k: k / m * Q, x_range=[0, 30], color=self.colors[1], stroke_width=4)
        by = ax.plot(lambda k: k / (m * cm) * Q, x_range=[0, 30], color=self.color, stroke_width=4)
        key = kit.legend([(r"kq/m\ \text{(BH)}", self.colors[1]), (r"kq/(m\,c(m))\ \text{(BY)}", self.color)])
        key.move_to(ax.c2p(9, 0.025))
        plot = VGroup(ax, bh, by, key)
        side = VGroup(
            kit.formula(r"c(m) = \sum_{i=1}^{m} \frac1i \approx \ln m + \gamma", size=th.SIZE_MATH_SMALL),
            kit.table([["$100$", f"${cm:.3f}$", f"${np.log(100) + np.euler_gamma:.3f}$"],
                       ["$1000$", f"${(1 / np.arange(1, 1001)).sum():.3f}$",
                        f"${np.log(1000) + np.euler_gamma:.3f}$"]],
                      header=["$m$", "$c(m)$", r"$\ln m + \gamma$"], align=["r", "r", "r"], size=th.SIZE_SMALL,
                      row_gap=0.2),
            kit.prose(r"FDR $\le q$ under any dependence, at a threshold about $\ln m$ times smaller.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=5.2),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        col = VGroup(prds, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Independence can be relaxed. "
            "Under positive regression dependency on a subset, loosely, a small p-value for one true null cannot "
            "make another more likely to be large. "
            "Benjamini and Yekutieli proved that plain Benjamini-Hochberg keeps its bound under this condition, "
            "and the correlated simulation satisfied it. "
            "Under arbitrary dependence the plain procedure can fail. "
            "Their correction divides q by the harmonic number c of m, about log m plus Euler's constant. "
            "For a hundred tests that is about 5.19, so the line is over five times flatter: the price of a "
            "guarantee that asks nothing about correlation."
        ) as t:
            self.play(FadeIn(prds, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Under arbitrary")
            self.play(Create(ax), Create(bh), FadeIn(key[0]), run_time=1.0)
            t.wait_until("Their correction")
            self.play(Write(side[0]), Create(by), FadeIn(key[1]), run_time=1.2)
            t.wait_until("For a hundred")
            self.play(FadeIn(side[1]), FadeIn(side[2]), run_time=0.8)

    def two_groups(self):
        self.slide("two-groups", "The two-groups model and the local fdr",
                   book_section="s-the-false-discovery-rate-as-an-empirical-bayes-quantity")
        pi0 = 0.9
        f0, f1 = stats.norm(0, 1), stats.norm(3, 1)

        def mix(z):
            return pi0 * f0.pdf(z) + (1 - pi0) * f1.pdf(z)

        def fdr(z):
            return pi0 * f0.pdf(z) / mix(z)

        f = kit.formula(r"f(z) = \pi_0 f_0(z) + (1-\pi_0) f_1(z), \qquad \text{fdr}(z) = \frac{\pi_0 f_0(z)}{f(z)}",
                        size=th.SIZE_MATH_SMALL)
        ax = kit.axes([-3.5, 6, 1], [0, 0.4, 0.1], width=6.4, height=2.6, show_y_axis=False,
                      x_numbers=[-2, 0, 2, 4, 6])
        null = kit.density(ax, lambda z: pi0 * f0.pdf(z), color=th.INK_4, fill_opacity=0.15)
        alt = kit.density(ax, lambda z: (1 - pi0) * f1.pdf(z), color=self.color, fill_opacity=0.3)
        key = kit.legend([(r"\pi_0 f_0", th.INK_4), (r"(1-\pi_0) f_1", self.color)])
        key.move_to(ax.c2p(4.6, 0.3))
        ax2 = kit.axes([-3.5, 6, 1], [0, 1.05, 0.5], width=6.4, height=2.0, x_numbers=[-2, 0, 2, 4, 6],
                       y_numbers=[0, 0.5, 1], decimals=1)
        lfdr = ax2.plot(fdr, x_range=[-3.5, 6, 0.02], color=self.colors[1], stroke_width=4)
        lab = kit.math_label(r"\text{fdr}(z)", size=th.SIZE_LABEL, color=self.colors[1]).move_to(ax2.c2p(4.8, 0.55))
        marks = VGroup()
        for z in (2, 2.5, 3):
            marks.add(Dot(ax2.c2p(z, fdr(z)), radius=0.06, color=self.colors[1]))
        plots = VGroup(VGroup(ax, null, alt, key), VGroup(ax2, lfdr, lab, marks)).arrange(DOWN, buff=0.45)
        tab = kit.table([[f"${z:g}$", f"${fdr(z):.3f}$"] for z in (2, 2.5, 3)],
                        header=["$z$", r"$\text{fdr}(z)$"], align=["r", "r"], size=th.SIZE_SMALL, row_gap=0.2)
        cap = kit.prose(r"Illustration: $\pi_0 = 0.9$, $f_0 = N(0,1)$, $f_1 = N(3,1)$.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=4.0)
        side = VGroup(tab, cap).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plots, side).arrange(RIGHT, buff=0.7)
        col = VGroup(f, row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Now read the false discovery rate as a Bayesian quantity. "
            "Model the test statistics as a mixture: a share pi nought of nulls with a known density, and the rest from "
            "an unknown alternative density. "
            "The local false discovery rate at z is the posterior probability, under this two-groups model, that "
            "an observation at z came from the null. "
            "In this illustration, nine in ten tests are null. "
            "At z equal to 2, a result is still two-thirds likely to be null; at 3, about 9 percent. "
            "Estimating the mixture from the observed z's, with an estimate of pi nought, gives an estimated local "
            "false discovery rate at every z."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("The local false")
            self.play(Create(ax2), Create(lfdr), FadeIn(lab), run_time=1.0)
            t.wait_until("In this illustration")
            self.play(Create(ax), FadeIn(null), FadeIn(alt), FadeIn(key), FadeIn(cap), run_time=1.0)
            t.wait_until("At z equal to 2")
            self.play(FadeIn(marks), FadeIn(tab), run_time=0.8)

    def tail_average(self):
        self.slide("tail-average", "BH's rate is the local fdr averaged over the tail",
                   book_section="s-the-false-discovery-rate-as-an-empirical-bayes-quantity")
        pi0, z0 = 0.9, 2.5
        f0, f1 = stats.norm(0, 1), stats.norm(3, 1)
        fdr = lambda z: pi0 * f0.pdf(z) / (pi0 * f0.pdf(z) + (1 - pi0) * f1.pdf(z))  # noqa: E731
        tail = pi0 * f0.sf(z0) / (pi0 * f0.sf(z0) + (1 - pi0) * f1.sf(z0))
        d = kit.Derivation(
            [
                r"\text{Fdr}(z_0) &= \frac{\pi_0 \bar F_0(z_0)}{\bar F(z_0)}",
                r"&= \frac{\int_{z_0}^\infty \text{fdr}(z) f(z)\,dz}{\int_{z_0}^\infty f(z)\,dz}"
                r" = \mathbb{E}_f\big[\text{fdr}(Z) \mid Z \ge z_0\big]",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        why = kit.prose(r"because $\text{fdr}(z)\,f(z) = \pi_0 f_0(z)$.", size=th.SIZE_SMALL, color=th.INK_3,
                        width=None)
        ax = kit.axes([-1, 6, 1], [0, 1.05, 0.5], width=6.6, height=2.8, x_numbers=[0, 2, 4, 6],
                      y_numbers=[0, 0.5, 1], decimals=1)
        curve = ax.plot(fdr, x_range=[-1, 6, 0.02], color=self.colors[1], stroke_width=4)
        shade = ax.get_area(curve, x_range=[z0, 6], color=self.colors[1], opacity=0.25)
        shade.set_stroke(width=0)
        level = DashedLine(ax.c2p(z0, tail), ax.c2p(6, tail), color=self.color, stroke_width=3)
        at = Dot(ax.c2p(z0, fdr(z0)), radius=0.07, color=self.colors[1])
        t1 = kit.math_label(rf"\text{{fdr}}(2.5) = {fdr(z0):.3f}", size=th.SIZE_LABEL, color=self.colors[1])
        t1.next_to(at, RIGHT, buff=0.15)
        t2 = kit.math_label(rf"\text{{Fdr}}(2.5) = {tail:.3f}", size=th.SIZE_LABEL, color=self.color)
        t2.next_to(ax.c2p(4.6, tail), UP, buff=0.12)
        plot = VGroup(ax, shade, curve, level, at, t1, t2)
        foot = kit.prose(r"BH reaches a comparable bound with a step-up rule on sorted p-values, never fitting "
                         r"$f$ (Efron, 2007).", size=th.SIZE_SMALL, color=th.INK_3, width=6.0)
        right = VGroup(VGroup(d, why).arrange(DOWN, buff=0.3, aligned_edge=LEFT), foot).arrange(DOWN, buff=0.5,
                                                                                                aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The tail-area rate that Benjamini-Hochberg controls is the null share of everything beyond a "
            "threshold. "
            "Because the local rate times f is pi nought times f nought, it equals the average of the local rate over the rejected "
            "tail, weighted by the mixture density. "
            "At a threshold of 2.5, the local rate is 0.309, but the tail average is only 0.075. "
            "A result sitting right at the threshold is far more likely to be null than the batch's rate "
            "suggests. "
            "One view integrates a posterior probability; the step-up rule reaches a comparable bound without "
            "ever fitting the mixture."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Because the local rate")
            self.play(d.show(1), FadeIn(why), run_time=1.2)
            t.wait_until("At a threshold")
            self.play(Create(ax), Create(curve), run_time=0.8)
            self.play(FadeIn(shade), FadeIn(at), FadeIn(t1), run_time=0.7)
            self.play(Create(level), FadeIn(t2), run_time=0.7)
            t.wait_until("One view integrates")
            self.play(FadeIn(foot), run_time=0.7)

    def storey(self):
        self.slide("storey", "Estimating the share of nulls",
                   book_section="s-the-false-discovery-rate-as-an-empirical-bayes-quantity")
        r = kit.rng(2114)
        p = np.r_[r.random(800), stats.norm.sf(r.normal(3, 1, 200))]
        lam = 0.5
        above = int((p > lam).sum())
        pi0 = above / (len(p) * (1 - lam))
        edges = np.arange(0, 1.0001, 0.05)
        counts, _ = np.histogram(p, bins=edges)
        ax = kit.axes([0, 1, 0.1], [0, 260, 50], width=6.6, height=3.6, x_numbers=[0, 0.5, 1], decimals=1,
                      y_numbers=[0, 100, 200], x_label="p")
        hist = kit.bars(ax, edges, counts, color=self.color, fill_opacity=0.35)
        flat = DashedLine(ax.c2p(0, 1000 * pi0 * 0.05), ax.c2p(1, 1000 * pi0 * 0.05), color=self.colors[1],
                          stroke_width=3)
        cut = DashedLine(ax.c2p(lam, 0), ax.c2p(lam, 160), color=th.INK_3, stroke_width=2)
        cut_t = kit.math_label(r"\lambda = 0.5", size=th.SIZE_LABEL, color=th.INK_3).next_to(cut, UP, buff=0.08)
        plot = VGroup(ax, hist, flat, cut, cut_t)
        side = VGroup(
            kit.formula(r"\hat\pi_0(\lambda) = \frac{\#\{i : p_i > \lambda\}}{m(1-\lambda)}", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"= \frac{{{above}}}{{1000 \times 0.5}} = {pi0:.3f}", size=th.SIZE_MATH_SMALL,
                        color=self.colors[1]),
            kit.prose(r"Adaptive BH rejects at $(k/m)(q/\hat\pi_0)$. Exact control under independence adds one to "
                      r"the count and never rejects a $p_i > \lambda$ (Storey, Taylor, and Siegmund).",
                      size=th.SIZE_SMALL, color=th.INK_3, width=5.2),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The factor m nought over m is slack, and Storey's estimate spends it. "
            "Here are a thousand p-values, 800 of them from true nulls. "
            "Null p-values are uniform, so they spread flat; real effects pile up near zero. "
            "Above λ equal to a half almost every p-value is null. "
            "Count them, rescale by one minus λ, and you estimate pi nought: here 391 over 500, about 0.78, against a "
            "true 0.8. "
            "Plugging that in rejects at least as much as plain Benjamini-Hochberg. "
            "Exact finite-sample control needs two small changes due to Storey, Taylor, and Siegmund."
        ) as t:
            t.wait_until("Here are a thousand")
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.04), run_time=1.4)
            t.wait_until("Above λ")
            self.play(Create(cut), FadeIn(cut_t), run_time=0.7)
            t.wait_until("Count them")
            self.play(Create(flat), Write(side[0]), run_time=1.0)
            self.play(Write(side[1]), run_time=0.8)
            t.wait_until("Exact finite-sample")
            self.play(FadeIn(side[2]), run_time=0.7)

    def polyhedral(self):
        self.slide("polyhedral", "Selection is a polyhedron", book_section="s-selective-inference-and-the-polyhedral-lemma")
        lam = 1.0
        y_obs = (1.9, 0.4)
        ax = kit.axes([-3, 3, 1], [-3, 3, 1], width=4.4, height=4.4, x_numbers=[-2, 0, 2], y_numbers=[-2, 0, 2],
                      x_label="y_1", y_label="y_2")
        region = Polygon(ax.c2p(lam, -lam), ax.c2p(3, -lam), ax.c2p(3, lam), ax.c2p(lam, lam), stroke_width=0,
                         fill_color=self.color, fill_opacity=0.25)
        edges = VGroup(DashedLine(ax.c2p(lam, -3), ax.c2p(lam, 3), color=th.INK_4, stroke_width=2),
                       DashedLine(ax.c2p(-3, lam), ax.c2p(3, lam), color=th.INK_4, stroke_width=2),
                       DashedLine(ax.c2p(-3, -lam), ax.c2p(3, -lam), color=th.INK_4, stroke_width=2))
        obs = Dot(ax.c2p(*y_obs), radius=0.08, color=th.BAD)
        tag = kit.math_label(r"\hat A = \{1\},\ \hat s = +", size=th.SIZE_LABEL, color=self.color)
        tag.move_to(ax.c2p(2.0, 2.2))
        left = VGroup(ax, region, edges, obs, tag)
        ax2 = kit.axes([-3, 4, 1], [0, 1.6, 0.4], width=5.4, height=2.6, show_y_axis=False,
                       x_numbers=[-2, 0, 1, 2, 4])
        dens = kit.density(ax2, stats.norm.pdf, x_range=[-3, 4], color=th.INK_4, fill_opacity=0)
        scale = 1 / stats.norm.sf(lam)
        trunc = ax2.plot(lambda z: stats.norm.pdf(z) * scale, x_range=[lam, 4, 0.01],
                         color=self.color, stroke_width=4)
        shade = ax2.get_area(trunc, x_range=[y_obs[0], 4], color=th.BAD, opacity=0.35)
        shade.set_stroke(width=0)
        mark = kit.vline(ax2, y_obs[0], 1.0, color=th.BAD)
        naive = stats.norm.sf(y_obs[0])
        sel = naive / stats.norm.sf(lam)
        right_txt = VGroup(
            kit.prose(r"Lasso, $X = I$, $\lambda = 1$: soft thresholding. Observed $y = (1.9, 0.4)$.",
                      size=th.SIZE_SMALL, width=5.6),
            kit.prose(rf"Naive: $P(Z > 1.9) = {naive:.4f}$.", size=th.SIZE_SMALL, color=th.INK_3, width=5.6),
            kit.prose(rf"Given selection: $P(Z > 1.9 \mid Z > 1) = {sel:.3f}$.", size=th.SIZE_SMALL,
                      color=self.color, width=5.6),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        right = VGroup(VGroup(ax2, dens, trunc, shade, mark), right_txt).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        f = kit.formula(r"\{\hat A(y) = A,\ \hat s(y) = s\} = \{y : \Gamma y \le b\}", size=th.SIZE_MATH_SMALL)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        col = VGroup(f, row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "A different multiplicity arises when the data chose what to test. "
            "Fix the lasso penalty. "
            "Lee, Sun, Sun, and Taylor showed that the set of responses giving a particular active set and sign "
            "pattern is a polyhedron: gamma times y at most b. "
            "Here is the simplest case: two observations and an identity design, where the lasso soft-thresholds "
            "each coordinate. "
            "Selecting only the first variable, with a positive sign, is this shaded region. "
            "Conditional on landing there, a linear contrast follows a truncated normal. "
            "With y equal to 1.9 and 0.4, the naive p-value for the first coefficient is 0.029. "
            "Given that it was selected, the exact p-value is 0.181."
        ) as t:
            t.wait_until("Lee, Sun")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Here is the simplest")
            self.play(Create(ax), Create(edges), run_time=0.8)
            t.wait_until("Selecting only")
            self.play(FadeIn(region), FadeIn(tag), FadeIn(obs), FadeIn(right_txt[0]), run_time=0.9)
            t.wait_until("Conditional on landing")
            self.play(Create(ax2), Create(dens.curve), Create(trunc), run_time=1.0)
            t.wait_until("With y equal")
            self.play(Create(mark), FadeIn(shade), FadeIn(right_txt[1]), run_time=0.8)
            t.wait_until("Given that it was")
            self.play(FadeIn(right_txt[2]), run_time=0.7)

    def knockoffs(self):
        self.slide("knockoffs", "Knockoffs: a coin flip for every null", book_section="s-knockoffs")
        p_, s_, beta, qk = 60, 15, 3.5, 0.2
        r = kit.rng(2117)
        b = np.r_[np.full(s_, beta), np.zeros(p_ - s_)]
        z = b + r.normal(size=p_)
        zt = r.normal(size=p_)
        w = np.abs(z) - np.abs(zt)
        ts = np.sort(np.abs(w[w != 0]))
        tau = next(t for t in ts if (1 + (w <= -t).sum()) / max((w >= t).sum(), 1) <= qk)
        sel = w >= tau
        order = np.argsort(-w)
        ax = kit.axes([0, p_ + 1, 10], [-4, 6, 2], width=8.0, height=4.0, y_numbers=[-4, -2, 0, 2, 4, 6],
                      show_y_axis=True)
        stems = VGroup()
        for pos, j in enumerate(order, start=1):
            col = self.color if j < s_ else th.INK_4
            stems.add(Line(ax.c2p(pos, 0), ax.c2p(pos, w[j]), color=col, stroke_width=5))
        up = DashedLine(ax.c2p(0, tau), ax.c2p(p_ + 1, tau), color=th.BAD, stroke_width=2.5)
        dn = DashedLine(ax.c2p(0, -tau), ax.c2p(p_ + 1, -tau), color=th.BAD, stroke_width=2.5)
        tt = kit.math_label(rf"\pm\tau = \pm {tau:.2f}", size=th.SIZE_LABEL, color=th.BAD)
        tt.next_to(ax.c2p(p_ + 1, tau), UL, buff=0.08)
        key = kit.legend([(r"\text{signal}", self.color), (r"\text{null}", th.INK_4)])
        key.move_to(ax.c2p(48, 4.5))
        plot = VGroup(ax, stems, up, dn, tt, key)
        side = VGroup(
            kit.formula(r"\tau = \min\Big\{t > 0 : \frac{1 + \#\{W_j \le -t\}}{\#\{W_j \ge t\}} \le q\Big\}",
                        size=th.SIZE_MATH_SMALL - 4),
            kit.prose(r"A null $W_j$ is symmetric about 0, so the negatives estimate the false positives.",
                      size=th.SIZE_SMALL, width=4.4),
            kit.prose(rf"$q = 0.2$: selects {int(sel.sum())}, {int(sel[:s_].sum())} real; "
                      rf"$(1 + {int((w <= -tau).sum())})/{int(sel.sum())} = "
                      rf"{(1 + (w <= -tau).sum()) / sel.sum():.2f}$.", size=th.SIZE_SMALL, color=self.color,
                      width=4.4),
            kit.prose(r"Illustration: orthogonal design, $W_j = |X_j^\top y| - |\tilde X_j^\top y|$.",
                      size=th.SIZE_LABEL, color=th.INK_3, width=4.4),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The knockoff filter of Barber and Candès avoids conditioning altogether. "
            "For each variable build a knockoff copy: swapping any variables with their copies leaves the joint "
            "law unchanged, and the copies carry no information about y. "
            "Each variable gets a statistic W j comparing it with its copy. "
            "For a null variable, exchangeability makes the sign of W j a fair coin, independent of the others. "
            "So the negative W's estimate how many nulls sit on the positive side. "
            "Choose the smallest threshold whose estimated false discovery proportion is at most q. "
            "Here, with q equal to 0.2, that selects 15 variables, 13 of them real. "
            "The guarantee is finite-sample; model-X knockoffs drop the linear model, given the law of X."
        ) as t:
            t.wait_until("Each variable gets")
            self.play(Create(ax), FadeIn(side[3]), run_time=0.6)
            self.play(LaggedStart(*[Create(s) for s in stems], lag_ratio=0.02), FadeIn(key), run_time=1.6)
            t.wait_until("So the negative")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Choose the smallest")
            self.play(Write(side[0]), Create(up), Create(dn), FadeIn(tt), run_time=1.2)
            t.wait_until("Here, with q")
            self.play(FadeIn(side[2]), run_time=0.7)

    def empirical_null(self):
        self.slide("empirical-null", "When the null is wider than theory", book_section="s-where-the-conditions-bite")
        r = kit.rng(2118)
        z = 1.3 * r.normal(size=10000)
        edges = np.arange(-5, 5.01, 0.25)
        counts, _ = np.histogram(z, bins=edges)
        ax = kit.axes([-5, 5, 1], [0, 0.42, 0.1], width=7.0, height=3.4, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4])
        hist = kit.bars(ax, edges, counts / (len(z) * 0.25), color=self.color, fill_opacity=0.3)
        theory = kit.density(ax, stats.norm.pdf, color=th.INK, fill_opacity=0)
        wide = kit.density(ax, lambda v: stats.norm.pdf(v, 0, 1.3), color=self.colors[1], fill_opacity=0)
        cuts = VGroup(kit.vline(ax, 3, 0.2, color=th.BAD), kit.vline(ax, -3, 0.2, color=th.BAD))
        key = kit.legend([(r"N(0,1)\ \text{theoretical}", th.INK), (r"N(0, 1.3^2)\ \text{empirical}", self.colors[1])])
        key.move_to(ax.c2p(3.0, 0.34))
        plot = VGroup(ax, hist, theory, wide, cuts, key)
        e0 = 10000 * 2 * stats.norm.sf(3)
        e1 = 10000 * 2 * stats.norm.sf(3 / 1.3)
        side = VGroup(
            kit.prose(r"10{,}000 null $z$-scores, spread inflated by unmodelled correlation.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.table([[r"under $N(0,1)$", f"${e0:.0f}$"], [r"under $N(0, 1.3^2)$", f"${e1:.0f}$"]],
                      header=[r"expected $|z| > 3$", "count"], align=["l", "r"], size=th.SIZE_SMALL, row_gap=0.2),
            kit.prose(r"Fit the theoretical $f_0$ and the gap looks like discoveries. Efron: estimate an "
                      r"empirical null from the bulk.", size=th.SIZE_SMALL, color=th.INK_3, width=4.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The conditions bite in four places. "
            "First, PRDS is an assumption, not something you can read off a list of p-values; when it fails, "
            "only the Benjamini-Yekutieli correction is guaranteed. "
            "Second, the two-groups model assumes the null density is right. "
            "Unmodelled correlation widens the observed null. "
            "These ten thousand z-scores are all null, but spread like a normal with standard deviation 1.3. "
            "Beyond plus or minus 3, theory expects about 27; this null produces about 210. "
            "Fitting the theoretical null turns that gap into spurious discoveries, which is why Efron estimates "
            "an empirical null from the bulk of the data."
        ) as t:
            t.wait_until("Unmodelled correlation")
            self.play(Create(ax), Create(theory.curve), FadeIn(key[0]), FadeIn(side[0]), run_time=0.9)
            t.wait_until("These ten thousand")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.02), run_time=1.4)
            self.play(Create(wide.curve), FadeIn(key[1]), run_time=0.8)
            t.wait_until("Beyond plus")
            self.play(Create(cuts), FadeIn(side[1]), run_time=0.8)
            t.wait_until("Fitting the theoretical")
            self.play(FadeIn(side[2]), run_time=0.7)

    def more_bites(self):
        self.slide("more-bites", "Exact only under the conditions it was built for",
                   book_section="s-where-the-conditions-bite")
        a = kit.callout(
            "warning",
            r"The polyhedral lemma needs $\lambda$ fixed in advance. Choosing it by cross-validation uses the data "
            r"twice, and the selection event is no longer a single polyhedron.",
            self.tier, title="Third: a penalty chosen by the data", width=12.4, size=th.SIZE_SMALL,
        )
        b = kit.callout(
            "warning",
            r"Knockoffs need the law of $X$, or the linear model's errors, known well enough to build valid "
            r"copies. A misspecified model breaks exchangeability, and nothing in the output says so.",
            self.tier, title="Fourth: knockoffs from the wrong model", width=12.4, size=th.SIZE_SMALL,
        )
        col = VGroup(a, b).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Third, the polyhedral lemma is exact only for a penalty fixed in advance. "
            "Almost every applied lasso picks it by cross-validation, which uses the data twice, so the selection "
            "event is no longer one polyhedron. "
            "Fourth, knockoffs need the law of the covariates, or the linear model's errors, known well enough to "
            "build valid copies. "
            "A wrong model breaks the exchangeability silently: nothing in the output signals it."
        ) as t:
            self.play(FadeIn(a, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Fourth, knockoffs")
            self.play(FadeIn(b, shift=UP * 0.1), run_time=0.8)
