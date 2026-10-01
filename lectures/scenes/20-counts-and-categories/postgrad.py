"""Chapter 20, postgraduate tier: score, likelihood ratio, and conditioning.

Teaches from content/chapters/20-counts-and-categories/postgrad.md. The tier
has no worked example, so the slides reuse the school tier's die and stream
table, and the undergraduate deep file's pilot table, as illustrations.
Numbers (checked with scipy and numpy):

- Face five of the school die: 15 fives in 60 rolls, p0 = 1/6, E = 10.
  Score U = 15/(1/6) - 45/(5/6) = 36, information I = 60(6 + 6/5) = 432,
  U^2/I = 3.0 = Pearson X^2. G^2 = 2.68. Log-likelihood -35.08 at p0 and
  -33.74 at p-hat = 0.25, so G^2/2 = 1.34.
- G^2 against X^2, k = 4 equal cells, 600 tables each (seeds 2021, 2022):
  n = 20 gives a median gap of 0.11 and a largest gap of 4.8; n = 400 gives
  0.02 and 0.74. Rejection at the chi2_3 5% point over 2e5 tables: n = 20,
  X^2 4.11% and G^2 5.21%; n = 400, X^2 5.00% and G^2 5.05%.
- Stream table 40, 20 / 30, 35 / 20, 35: log fitted values 3.401 (Science),
  3.481 (Commerce), 3.314 (Arts) in both columns; G^2 = Poisson deviance =
  11.32 on 2 df, p = 0.0035.
- Pilot table 4, 1 / 1, 5 with margins 5, 6 and 5, 6: hypergeometric
  numerators 6, 75, 200, 150, 30, 1 over 462. Fixing only the row totals
  leaves 6 x 7 = 42 possible tables; fixing both leaves 6.
- Sparse table, k = 50, p proportional to 1/i, n = 100 (seed 2023, 2e5
  tables): expected counts 0.44 to 22.2, 92% below 5 and 56% below 1;
  mean X^2 = 49.0 (exactly k - 1 in theory), variance 129.7 (formula 129.4)
  against 98 for chi2_49; X^2 passes the chi2_49 5% point (66.34) 7.6% of
  the time, G^2 6.4%; mean G^2 = 53.3.
- Chernoff-Lehmann, normal fit to N(0, 1) samples of 500 grouped at cut
  points -1.5, -1, ..., 1.5 (k = 8, m = 2), mean and sd from the raw data,
  4000 samples (seed 2024): mean X^2 = 5.33; passes the chi2_5 5% point
  (11.07) 6.1% of the time and the chi2_7 point (14.07) 1.5%. Fitting by
  maximum likelihood on the grouped counts instead gives 5.3% (mean 5.07).
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

TABLE = [[40, 20], [30, 35], [20, 35]]
STREAMS = ["Science", "Commerce", "Arts"]


def _g2(o, e):
    o = np.asarray(o, dtype=float)
    safe = np.where(o > 0, o, 1.0)
    return 2 * np.where(o > 0, o * np.log(safe / e), 0.0).sum(axis=-1)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Counts and categories, as one theory. How do you test a claim when the data are counts in boxes?"
            )
        )
        self.three_angles()
        self.score_theorem()
        self.score_picture()
        self.lr_expansion()
        self.lr_gap()
        self.simplex()
        self.hypergeometric()
        self.reference_sets()
        self.log_linear()
        self.sparse()
        self.chernoff_lehmann()
        self.heuristics()
        self.closing_slide(
            [
                r"$X^2$ is the score test for the multinomial, term for term.",
                r"$G^2 = X^2 + O_p(n^{-1/2})$: same limit, different small tables.",
                r"Conditioning on sufficient margins gives the hypergeometric exactly.",
                r"Fixed $k$, the right estimator, and a design-matched reference set.",
            ],
            narration=(
                "Here is what to keep. Pearson's statistic is the score test for the multinomial model, exactly. "
                "The likelihood ratio statistic G² shares its limit and differs from it by a term of order one "
                "over root n, which matters in small and sparse tables. "
                "Conditioning on margins that are sufficient for the nuisance parameters gives the "
                "hypergeometric law, with no approximation. "
                "And all of it needs a fixed number of categories, the right estimator, and a reference set "
                "that matches the design. "
                "The next chapter asks what happens when you run many tests at once."
            ),
            stepping_up=(
                "The research lecture lets the number of categories grow with $n$, where the chi-square "
                "limit fails, and carries conditional reasoning into comparing classifiers."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def three_angles(self):
        self.slide("three-angles", "One model, three views", book_section="s-what-you-already-know")
        cards = VGroup(
            kit.callout("result", kit.formula(r"U^\top I^{-1} U = X^2", size=th.SIZE_MATH_SMALL), self.tier,
                        title="Score test", width=3.7),
            kit.callout("result", kit.formula(r"-2\ln\Lambda = G^2", size=th.SIZE_MATH_SMALL), self.tier,
                        title="Likelihood ratio", width=3.7),
            kit.callout("result", kit.formula(r"O_{11} \mid \text{margins} \sim \text{hypergeometric}",
                                              size=th.SIZE_MATH_SMALL - 6), self.tier, title="Conditioning", width=4.6),
        ).arrange(RIGHT, buff=0.3, aligned_edge=UP)
        known = kit.prose(r"Undergraduate result: $X^2 \xrightarrow{d} \chi^2_{k-1}$ by the multivariate central "
                          r"limit theorem, with Fisher's test and $G^2$ as separate tools.", size=th.SIZE_SMALL,
                          color=th.INK_3, width=12.4)
        col = VGroup(known, cards).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The undergraduate tier derived the chi-square limit from the multivariate central limit theorem, "
            "and treated the likelihood ratio statistic and Fisher's exact test as separate tools. "
            "This lecture shows they are one model viewed three ways. "
            "Pearson's statistic is the score test. "
            "G² is the likelihood ratio test, its asymptotic twin. "
            "And the hypergeometric law behind Fisher's test is what sufficiency forces once you condition on "
            "the margins."
        ) as t:
            self.play(FadeIn(known), run_time=0.8)
            for card, cue in zip(cards, ["Pearson's statistic is", "G² is the", "And the hypergeometric"]):
                t.wait_until(cue)
                self.play(FadeIn(card, shift=UP * 0.1), run_time=0.7)

    def score_theorem(self):
        self.slide("score-test", "Pearson's statistic is the score test",
                   book_section="s-pearson-s-statistic-as-a-score-test")
        setup = kit.prose(r"Parametrise by $p_1,\dots,p_{k-1}$, with $p_k = 1 - \sum_{i<k} p_i$. "
                          r"Test $H_0: p = p_0$.", size=th.SIZE_SMALL, width=12.4)
        d = kit.Derivation(
            [
                r"U_j &= \frac{O_j}{p_{0j}} - \frac{O_k}{p_{0k}}",
                r"I_{jj} &= n\left(\frac{1}{p_{0j}} + \frac{1}{p_{0k}}\right), \qquad I_{jl} = \frac{n}{p_{0k}}",
                r"I(p_0)^{-1} &= \tfrac1n\left(\operatorname{diag}(p_0) - p_0p_0^\top\right) = "
                r"\operatorname{Cov}(\hat p)",
                r"U^\top I(p_0)^{-1} U &= \sum_{i=1}^{k} \frac{(O_i - np_{0i})^2}{np_{0i}} = X^2",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.4,
        )
        tags = VGroup(*[kit.prose(s, size=th.SIZE_LABEL, color=self.color, width=None)
                        for s in ["score", "information", "the step that carries it", "term for term"]])
        foot = kit.prose(r"So $X^2$ inherits the score test's local optimality near $p_0$. "
                         r"Casella and Berger \S10.3 has the algebra.", size=th.SIZE_LABEL, color=th.INK_3,
                         width=12.4)
        # The footer has to be in the group before place(), or it sits below the safe area.
        col = VGroup(setup, d, foot).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        self.place(col, "top-left")
        for tag, line in zip(tags, d.lines):
            tag.move_to([th.SAFE_RIGHT - tag.width / 2, line.get_center()[1], 0])
        with self.narrate(
            "Parametrise the multinomial by its first k minus 1 cell probabilities, and test that p equals "
            "p nought. "
            "The score for cell j is O j over p nought j, minus O k over p nought k. "
            "The Fisher information has n times one over p nought j plus one over p nought k on the diagonal, "
            "and n over p nought k off it. "
            "The step that carries the proof: this matrix has a closed-form inverse, and it is exactly the "
            "sampling covariance of the observed proportions. "
            "Substitute that inverse into the score statistic, simplify, and Pearson's sum appears term for "
            "term. "
            "So X² is not merely like the score test; it is the score test, with all its local optimality."
        ) as t:
            self.play(FadeIn(setup), run_time=0.8)
            t.wait_until("The score for cell")
            self.play(d.show(0), FadeIn(tags[0]), run_time=1.0)
            t.wait_until("The Fisher information")
            self.play(d.show(1), FadeIn(tags[1]), run_time=1.0)
            t.wait_until("The step that carries")
            self.play(d.show(2), FadeIn(tags[2]), run_time=1.2)
            t.wait_until("Substitute that")
            self.play(d.show(3), FadeIn(tags[3]), run_time=1.2)
            t.wait_until("So X² is not")
            self.play(FadeIn(foot), run_time=0.7)

    def score_picture(self):
        self.slide("score-and-lr", "Slope at the null, or height to the peak",
                   book_section="s-pearson-s-statistic-as-a-score-test")
        o5, n = 15, 60
        p0, ph = 1 / 6, o5 / n

        def raw(p):
            return o5 * np.log(p) + (n - o5) * np.log(1 - p)

        def ll(p):  # shifted by a constant so the plot sits above its baseline
            return raw(p) - raw(ph) + 6.5

        ax = kit.axes([0.08, 0.44, 0.04], [0, 7.5, 1], width=7.2, height=4.2, x_numbers=[0.1, 0.2, 0.3, 0.4],
                      decimals=1, x_label="p", show_y_axis=False)
        curve = ax.plot(ll, x_range=[0.1, 0.42, 0.002], color=self.color, stroke_width=th.STROKE_CURVE)
        slope = o5 / p0 - (n - o5) / (1 - p0)
        tangent = Line(ax.c2p(p0 - 0.05, ll(p0) - 0.05 * slope), ax.c2p(p0 + 0.05, ll(p0) + 0.05 * slope),
                       color=self.colors[1], stroke_width=4)
        d0 = Dot(ax.c2p(p0, ll(p0)), radius=0.08, color=self.colors[1])
        dh = Dot(ax.c2p(ph, ll(ph)), radius=0.08, color=self.colors[2])
        drop = DashedLine(ax.c2p(p0, ll(ph)), ax.c2p(p0, ll(p0)), color=self.colors[2], stroke_width=3)
        top = DashedLine(ax.c2p(p0, ll(ph)), ax.c2p(ph, ll(ph)), color=th.INK_4, stroke_width=2)
        l0 = kit.math_label(r"p_0 = \tfrac16", size=th.SIZE_LABEL, color=self.colors[1])
        l0.next_to(d0, DR, buff=0.12)
        lh = kit.math_label(r"\hat p = 0.25", size=th.SIZE_LABEL, color=self.colors[2]).next_to(dh, UP, buff=0.15)
        lname = kit.math_label(r"\ell(p) = 15\ln p + 45\ln(1-p)", size=th.SIZE_LABEL, color=self.color)
        lname.move_to(ax.c2p(0.33, 1.0))
        plot = VGroup(ax, curve, tangent, drop, top, d0, dh, l0, lh, lname)
        side = VGroup(
            kit.prose(r"Face five of the school die: 15 fives in 60 rolls.", size=th.SIZE_SMALL, width=4.6),
            kit.formula(r"\frac{U^2}{I} = \frac{36^2}{432} = 3.0 = X^2", size=th.SIZE_MATH_SMALL,
                        color=self.colors[1]),
            kit.formula(r"2\,[\ell(\hat p) - \ell(p_0)] = 2.68 = G^2", size=th.SIZE_MATH_SMALL,
                        color=self.colors[2]),
            kit.prose(r"Both are referred to $\chi^2_1$.", size=th.SIZE_SMALL, color=th.INK_3, width=4.6),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Here are the two statistics on one curve. "
            "Take face five of the school tier's die: 15 fives in 60 rolls, against a fair-die probability of "
            "one sixth. "
            "The score test looks only at the null. "
            "It measures the slope of the log-likelihood at p nought, 36, scaled by the information, 432. "
            "Thirty-six squared over 432 is 3, which is Pearson's X². "
            "The likelihood ratio test climbs to the peak at 0.25 and measures the height gained. "
            "Twice that height is G², 2.68. "
            "Two different measurements of one disagreement, with the same chi-square limit."
        ) as t:
            self.play(Create(ax), Create(curve), FadeIn(lname), FadeIn(side[0]), run_time=1.2)
            t.wait_until("The score test looks")
            self.play(FadeIn(d0), FadeIn(l0), run_time=0.6)
            t.wait_until("It measures the slope")
            self.play(Create(tangent), run_time=0.8)
            t.wait_until("Thirty-six squared")
            self.play(Write(side[1]), run_time=1.0)
            t.wait_until("The likelihood ratio test")
            self.play(FadeIn(dh), FadeIn(lh), Create(top), Create(drop), run_time=1.0)
            t.wait_until("Twice that height")
            self.play(Write(side[2]), run_time=1.0)
            t.wait_until("Two different")
            self.play(FadeIn(side[3]), run_time=0.6)

    def lr_expansion(self):
        self.slide("lr-expansion", "Why G² and X² agree to first order",
                   book_section="s-the-likelihood-ratio-statistic-and-its-finite-sample-gap-from-x")
        g = kit.formula(r"G^2 = 2\sum_{i=1}^{k} O_i \ln\frac{O_i}{E_i}", size=th.SIZE_MATH)
        d = kit.Derivation(
            [
                r"O_i &= E_i(1 + \delta_i), \qquad \delta_i = \frac{O_i - E_i}{E_i} \xrightarrow{p} 0",
                r"2E_i(1+\delta_i)\ln(1+\delta_i) &= 2E_i\delta_i + E_i\delta_i^2 + O(\delta_i^3)",
                r"\textstyle\sum_i 2E_i\delta_i &= 2\sum_i (O_i - E_i) = 0",
                r"G^2 &= \sum_i \frac{(O_i - E_i)^2}{E_i} + O_p(n^{-1/2}) = X^2 + O_p(n^{-1/2})",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.38,
        )
        col = VGroup(g, d).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The likelihood ratio statistic for the same hypothesis is G², twice the sum of O i log O i over E i. "
            "Write each count as its expected value times one plus a relative error δ i, which goes to zero in "
            "probability. "
            "Expand each term to second order in δ i. "
            "The first-order terms add up to twice the sum of O minus E, which is zero, because observed and "
            "expected counts share the total n. "
            "What is left is Pearson's sum, plus a remainder of order one over root n. "
            "So G² and X² share their chi-square limit, with k minus 1 minus m degrees of freedom."
        ) as t:
            self.play(Write(g), run_time=1.2)
            t.wait_until("Write each count")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Expand each term")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The first-order terms")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("What is left")
            self.play(d.show(3), run_time=1.2)

    def lr_gap(self):
        self.slide("lr-gap", "The gap that does not vanish in small tables",
                   book_section="s-the-likelihood-ratio-statistic-and-its-finite-sample-gap-from-x")
        panels = VGroup()
        stats_rows = []
        for nn, seed in [(20, 2021), (400, 2022)]:
            r = kit.rng(seed)
            p = np.full(4, 0.25)
            o = r.multinomial(nn, p, size=600)
            e = nn * p
            x2 = ((o - e) ** 2 / e).sum(axis=1)
            g2 = _g2(o, e)
            ax = kit.axes([0, 16, 4], [0, 16, 4], width=3.7, height=3.7, x_numbers=[0, 4, 8, 12, 16],
                          y_numbers=[0, 4, 8, 12, 16], x_label="X^2", y_label="G^2")
            keep = (x2 < 16) & (g2 < 16)
            cloud = kit.scatter(ax, x2[keep], g2[keep], color=self.color, radius=0.035, opacity=0.5)
            diag = DashedLine(ax.c2p(0, 0), ax.c2p(16, 16), color=th.INK_4, stroke_width=2)
            name = kit.math_label(rf"n = {nn}", size=th.SIZE_BODY - 4, color=th.INK_2)
            name.next_to(ax, UP, buff=0.3)
            panels.add(VGroup(name, ax, diag, cloud))
            big = kit.rng(seed + 100).multinomial(nn, p, size=200000)
            cut = stats.chi2.isf(0.05, 3)
            stats_rows.append((float(np.median(np.abs(g2 - x2))), float((((big - e) ** 2 / e).sum(axis=1) > cut).mean()),
                               float((_g2(big, e) > cut).mean())))
        panels.arrange(RIGHT, buff=0.7)
        (m20, x20, g20), (m400, x400, g400) = stats_rows
        tab = kit.table(
            [[r"median $|G^2 - X^2|$", f"${m20:.2f}$", f"${m400:.2f}$"],
             [r"$X^2$ rejects", rf"${100 * x20:.2f}\%$", rf"${100 * x400:.2f}\%$"],
             [r"$G^2$ rejects", rf"${100 * g20:.2f}\%$", rf"${100 * g400:.2f}\%$"]],
            header=["", "$n = 20$", "$n = 400$"], align=["l", "r", "r"], size=th.SIZE_SMALL, row_gap=0.22,
        )
        cap = kit.prose(r"Four equally likely cells. Rejection rates at the $\chi^2_{3}$ 5\% point, "
                        r"from 200{,}000 tables.", size=th.SIZE_LABEL, color=th.INK_3, width=4.2)
        side = VGroup(tab, cap).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(panels, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The remainder is small for large n, and not otherwise. "
            "Each dot is one table of four equally likely cells, with X² across and G² up. "
            "With 20 observations the dots scatter off the diagonal, and the two tests reject at 4.1 and 5.2 "
            "percent where both should give 5. "
            "With 400 observations the cloud sits on the diagonal, and both reject at 5 percent. "
            "In small or sparse tables the choice between them stops being a matter of taste."
        ) as t:
            t.wait_until("Each dot is one")
            self.play(FadeIn(panels[0][:3]), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in panels[0][3]], lag_ratio=0.004), run_time=1.6)
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(cap),
                      *[FadeIn(VGroup(*r_[:2])) for r_ in tab.cells[1:]], run_time=0.8)
            t.wait_until("With 400")
            self.play(FadeIn(panels[1][:3]), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in panels[1][3]], lag_ratio=0.004), run_time=1.6)
            self.play(*[FadeIn(r_[2]) for r_ in tab.cells[1:]], run_time=0.6)

    def simplex(self):
        self.slide("simplex", "An exponential family on the simplex",
                   book_section="s-the-multinomial-as-an-exponential-family-and-the-simplex")
        ef = kit.formula(r"p(O \mid \eta) \propto \exp\!\Big(\sum_{i=1}^{k-1} \eta_i O_i - nA(\eta)\Big), "
                         r"\qquad \eta_i = \ln\frac{p_i}{p_k}", size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 1.1, 0.5], [0, 1.1, 0.5], width=4.2, height=4.2, x_numbers=[0, 1], y_numbers=[0, 1])
        seg = Line(ax.c2p(1, 0), ax.c2p(0, 1), color=th.INK_4, stroke_width=3)
        arc = ParametricFunction(lambda s: ax.c2p(np.cos(s), np.sin(s)), t_range=[0, PI / 2], color=self.color,
                                 stroke_width=4)
        p0, ph = 1 / 6, 0.25
        a = Dot(ax.c2p(1 - p0, p0), radius=0.07, color=th.INK_3)
        b = Dot(ax.c2p(1 - ph, ph), radius=0.07, color=th.INK_3)
        a2 = Dot(ax.c2p(np.sqrt(1 - p0), np.sqrt(p0)), radius=0.08, color=self.colors[1])
        b2 = Dot(ax.c2p(np.sqrt(1 - ph), np.sqrt(ph)), radius=0.08, color=self.colors[2])
        chord = Line(a2.get_center(), b2.get_center(), color=self.colors[3], stroke_width=5)
        maps = VGroup(*[Arrow(s.get_center(), e.get_center(), buff=0.08, color=th.INK_4, stroke_width=2,
                              max_tip_length_to_length_ratio=0.25) for s, e in [(a, a2), (b, b2)]])
        l_seg = kit.prose("simplex", size=th.SIZE_LABEL, color=th.INK_3, width=None).move_to(ax.c2p(0.3, 0.5))
        l_arc = kit.math_label(r"(\sqrt{p_1}, \sqrt{p_2})", size=th.SIZE_LABEL, color=self.color)
        l_arc.move_to(ax.c2p(0.62, 1.02))
        plot = VGroup(ax, seg, arc, a, b, maps, a2, b2, chord, l_seg, l_arc)
        side = VGroup(
            kit.prose(r"Full rank, $k-1$ parameters, sufficient statistic $(O_1,\dots,O_{k-1})$.",
                      size=th.SIZE_SMALL, width=6.2),
            kit.formula(r"X^2 \approx 4n\,\big\lVert \sqrt{\hat p} - \sqrt{p_0} \big\rVert^2",
                        size=th.SIZE_MATH_SMALL, color=self.colors[3]),
            kit.prose(r"to leading order, on the sphere the square-root map lands on.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=6.2),
            kit.prose(r"The deviance of a Poisson log-linear model equals $G^2$ exactly.", size=th.SIZE_SMALL,
                      width=6.2),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        col = VGroup(ef, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Write the multinomial in log-odds against the last category. "
            "It is a full-rank exponential family with k minus 1 natural parameters, and the counts are its "
            "sufficient statistic. "
            "Its parameter space is the open simplex. "
            "The square-root map carries the simplex onto a patch of the unit sphere: here, with two cells, a "
            "segment onto a quarter circle. "
            "To leading order, X² is 4 n times the squared distance between the observed and hypothesised "
            "points on that sphere. "
            "The same structure is why a Poisson log-linear model reproduces the test: its deviance is G²."
        ) as t:
            self.play(Write(ef), run_time=1.4)
            t.wait_until("It is a full-rank")
            self.play(FadeIn(side[0]), run_time=0.7)
            t.wait_until("Its parameter space")
            self.play(Create(ax), Create(seg), FadeIn(l_seg), FadeIn(a), FadeIn(b), run_time=1.0)
            t.wait_until("The square-root map")
            self.play(Create(arc), FadeIn(l_arc), GrowArrow(maps[0]), GrowArrow(maps[1]), FadeIn(a2), FadeIn(b2),
                      run_time=1.4)
            t.wait_until("To leading order")
            self.play(Create(chord), Write(side[1]), FadeIn(side[2]), run_time=1.2)
            t.wait_until("The same structure")
            self.play(FadeIn(side[3]), run_time=0.7)

    def hypergeometric(self):
        self.slide("hypergeometric", "Conditioning on the margins removes the nuisance",
                   book_section="s-conditional-inference-and-the-hypergeometric-distribution")
        f = kit.formula(r"P(O_{11} = a \mid \text{margins}) = \frac{\binom{R_1}{a}\binom{R_2}{C_1 - a}}{\binom{n}{C_1}}",
                        size=th.SIZE_MATH_SMALL)
        why = kit.bullets(
            [
                r"Under independence the margins are jointly sufficient for the marginal probabilities.",
                r"Those are nuisance parameters for the question of association.",
                r"Conditioning on a sufficient statistic removes them exactly: no approximation.",
            ],
            size=th.SIZE_SMALL, width=6.0, buff=0.28,
        )
        left = VGroup(f, why).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        nums = [6, 75, 200, 150, 30, 1]
        ax = kit.axes([-0.6, 5.6, 1], [0, 0.48, 0.1], width=5.0, height=3.0, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4, 5])
        bars = VGroup(*[kit.bars(ax, [a - 0.32, a + 0.32], [v / 462], color=th.BAD if a >= 4 else self.color,
                                 fill_opacity=0.45 if a >= 4 else 0.25) for a, v in enumerate(nums)])
        cap = kit.prose(r"Illustration: $R = (5, 6)$, $C_1 = 5$, observed $a = 4$. Fisher's test sums the "
                        r"red bars.", size=th.SIZE_LABEL, color=th.INK_3, width=5.0)
        right = VGroup(VGroup(ax, bars), cap).arrange(DOWN, buff=0.3)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Now the exact test. "
            "Fix both margins of a two by two table, and one free count is left, the top-left cell. "
            "Under independence its conditional law is hypergeometric. "
            "Here is why no approximation enters. "
            "Under independence the margins are jointly sufficient for the marginal probabilities, which are "
            "nuisance parameters for the question of association. "
            "Conditioning on a sufficient statistic removes them exactly. "
            "For the pilot table with row totals 5 and 6, the six possible tables have these probabilities, "
            "and Fisher's test adds those at least as extreme as the one observed."
        ) as t:
            t.wait_until("Fix both margins")
            self.play(Write(f), run_time=1.4)
            t.wait_until("Under independence the margins")
            self.play(FadeIn(why[0], shift=RIGHT * 0.15), run_time=0.6)
            self.play(FadeIn(why[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Conditioning on a sufficient")
            self.play(FadeIn(why[2], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("For the pilot table")
            self.play(Create(ax), run_time=0.5)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.15), FadeIn(cap),
                      run_time=1.4)

    def reference_sets(self):
        self.slide("reference-sets", "Which tables count as possible is a choice",
                   book_section="s-conditional-inference-and-the-hypergeometric-distribution")
        sx, sy = 0.72, 0.62

        def at(a, b):
            return np.array([a * sx, b * sy, 0])

        grid = VGroup()
        diag = VGroup()
        for a in range(6):
            for b in range(7):
                on = a + b == 5
                d = Dot(at(a, b), radius=0.1 if on else 0.075, color=self.color if on else th.INK_4, stroke_width=0)
                (diag if on else grid).add(d)
        obs = Circle(radius=0.18, color=th.BAD, stroke_width=4).move_to(at(4, 1))
        xs = VGroup(*[kit.math_label(str(a), size=th.SIZE_LABEL - 2).move_to(at(a, -0.8)) for a in range(6)])
        ys = VGroup(*[kit.math_label(str(b), size=th.SIZE_LABEL - 2).move_to(at(-0.8, b)) for b in range(7)])
        xt = kit.math_label(r"a\ \text{(treatment recoveries)}", size=th.SIZE_LABEL).move_to(at(2.5, -1.6))
        yt = kit.math_label(r"b\ \text{(placebo)}", size=th.SIZE_LABEL).next_to(ys, UP, buff=0.3)
        ax = VGroup(xs, ys, xt, yt)
        plot = VGroup(ax, grid, diag, obs)
        side = VGroup(
            kit.prose(r"Rows fixed at 5 and 6: recoveries $a$ and $b$ range over $6 \times 7 = 42$ tables.",
                      size=th.SIZE_SMALL, width=6.0),
            kit.prose(r"Both margins fixed: only the 6 tables with $a + b = 5$.", size=th.SIZE_SMALL,
                      color=self.color, width=6.0),
            kit.prose(r"Fisher conditioned on both margins. Barnard and others argued that an unconditional "
                      r"test can be more powerful when only one margin was fixed by design.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=6.0),
            kit.prose(r"The design, not a theorem, picks the reference set.", size=th.SIZE_SMALL, color=th.INK_2,
                      width=6.0),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Conditioning on both margins is not the only defensible choice. "
            "If the design fixed only the row totals, 5 treated and 6 untreated, then any of 42 tables could "
            "have occurred. "
            "Fixing the column total as well keeps only the 6 tables on this line. "
            "Fisher argued for conditioning on both margins. "
            "Critics going back to Barnard argued that an unconditional test, using the larger set, can be more "
            "powerful, because it keeps information the conditioning throws away. "
            "Both positions stand for different designs. "
            "The choice is a modelling decision, not a computation."
        ) as t:
            self.play(FadeIn(ax), FadeIn(obs), run_time=0.8)
            t.wait_until("If the design fixed")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in [*grid, *diag]], lag_ratio=0.02),
                      FadeIn(side[0]), run_time=1.6)
            t.wait_until("Fixing the column")
            self.play(grid.animate.set_opacity(0.35), Indicate(diag, color=self.color, scale_factor=1.15),
                      FadeIn(side[1]), run_time=1.2)
            t.wait_until("Fisher argued")
            self.play(FadeIn(side[2]), run_time=0.8)
            t.wait_until("Both positions")
            self.play(FadeIn(side[3]), run_time=0.7)

    def log_linear(self):
        self.slide("log-linear", "Log-linear models hold every test in this chapter",
                   book_section="s-log-linear-models")
        f = kit.formula(r"\ln\mathbb{E}[O_{ij}]", r"=", r"u", r"+", r"u_i", r"+", r"u_j", r"+", r"u_{ij}",
                        size=th.SIZE_MATH)
        f[4].set_color(self.color)
        f[6].set_color(self.colors[1])
        f[8].set_color(self.colors[3])
        t_ = np.array(TABLE, dtype=float)
        e = np.outer(t_.sum(1), t_.sum(0)) / t_.sum()
        rows = [[s, f"${np.log(e[i, 0]):.3f}$", f"${np.log(e[i, 1]):.3f}$"] for i, s in enumerate(STREAMS)]
        tab = kit.table(rows, header=["", "Boys", "Girls"], align=["l", "r", "r"], size=th.SIZE_SMALL)
        tab_name = kit.prose(r"$\ln \hat E_{ij}$ under $u_{ij} = 0$", size=th.SIZE_LABEL, color=th.INK_3,
                             width=None)
        g2 = float(2 * (t_ * np.log(t_ / e)).sum())
        left = VGroup(tab_name, tab).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        side = VGroup(
            kit.prose(r"Set $u_{ij} = 0$: the independence model, with $\hat E_{ij} = R_iC_j/n$.", size=th.SIZE_SMALL,
                      width=5.8),
            kit.prose(r"Each row's log fit is a row effect plus a column effect; here the columns tie.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=5.8),
            kit.formula(rf"\text{{deviance}} = G^2 = {g2:.2f} \text{{ on }} 2\ df", size=th.SIZE_MATH_SMALL,
                        color=self.color),
            kit.prose(r"A third variable adds three-way terms to the same linear predictor.", size=th.SIZE_SMALL,
                      width=5.8),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(left, side).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        col = VGroup(f, row).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Treat each cell count as Poisson, and model its log mean as an overall level, a row effect, a "
            "column effect, and an interaction. "
            "Set the interaction to zero, and you have the independence model. "
            "Its fitted values are the row total times the column total over n, so on the log scale each cell "
            "is a row effect plus a column effect. "
            "For the stream table the two columns tie, because 90 boys and 90 girls were surveyed. "
            "The residual deviance of that fit is G², 11.32 on 2 degrees of freedom. "
            "A third categorical variable adds higher-order terms to the same predictor, and the two-way test "
            "becomes a hierarchy of models."
        ) as t:
            self.play(Write(f), run_time=1.6)
            t.wait_until("Set the interaction")
            self.play(f[8].animate.set_opacity(0.25), f[7].animate.set_opacity(0.25), FadeIn(side[0]), run_time=0.8)
            t.wait_until("Its fitted values")
            self.play(FadeIn(tab_name), FadeIn(tab), run_time=0.9)
            t.wait_until("For the stream table")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("The residual deviance")
            self.play(Write(side[2]), run_time=1.0)
            t.wait_until("A third categorical")
            self.play(FadeIn(side[3]), run_time=0.7)

    def sparse(self):
        self.slide("sparse", "Growing k breaks the fixed-k limit", book_section="s-where-the-conditions-bite")
        k, nn = 50, 100
        w = 1 / np.arange(1, k + 1)
        p = w / w.sum()
        e = nn * p
        r = kit.rng(2023)
        o = r.multinomial(nn, p, size=200000)
        x2 = ((o - e) ** 2 / e).sum(axis=1)
        g2 = _g2(o, e)
        cut = stats.chi2.isf(0.05, k - 1)
        rx, rg = float((x2 > cut).mean()), float((g2 > cut).mean())
        edges = np.arange(20, 120.01, 2.5)
        panels = VGroup()
        for vals, name, col in [(x2, "X^2", self.color), (g2, "G^2", self.colors[1])]:
            ax = kit.axes([20, 120, 10], [0, 0.045, 0.01], width=5.2, height=2.8, show_y_axis=False,
                          x_numbers=[20, 49, 80, 110])
            counts, _ = np.histogram(vals, bins=edges)
            hist = kit.bars(ax, edges, counts / (len(vals) * 2.5), color=col, fill_opacity=0.3)
            chi = kit.density(ax, lambda v: stats.chi2.pdf(v, k - 1), x_range=[20, 120], color=th.INK, fill_opacity=0)
            lab = kit.math_label(name, size=th.SIZE_BODY - 4, color=col).move_to(ax.c2p(100, 0.035))
            panels.add(VGroup(ax, hist, chi, lab))
        panels.arrange(RIGHT, buff=0.8, aligned_edge=DOWN)
        key = kit.legend([(r"\chi^2_{49}", th.INK)])
        key.next_to(panels, UP, buff=0.25).align_to(panels, RIGHT)
        facts = kit.table(
            [[r"mean", f"${x2.mean():.1f}$", f"${g2.mean():.1f}$", "$49$"],
             [r"variance", f"${x2.var():.0f}$", f"${g2.var():.0f}$", "$98$"],
             [r"rejects at nominal 5\%", rf"${100 * rx:.1f}\%$", rf"${100 * rg:.1f}\%$", r"$5\%$"]],
            header=["", "$X^2$", "$G^2$", r"$\chi^2_{49}$"], align=["l", "r", "r", "r"], size=th.SIZE_LABEL,
            row_gap=0.16,
        )
        cap = kit.prose(r"$k = 50$ cells, $p_i \propto 1/i$, $n = 100$: 92\% of expected counts below 5.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=6.0)
        low = VGroup(cap, facts).arrange(RIGHT, buff=0.8)
        col = VGroup(VGroup(key, panels), low).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Every limit so far held k fixed while n grew. "
            "Let the number of categories grow with n instead, so expected counts stay small. "
            "Here are 50 cells with probabilities falling like one over i, and only 100 observations. "
            "Pearson's statistic keeps its centre at 49, but its spread is wider than chi-square allows. "
            "G² moves its centre to about 53. "
            "Both reject a true null too often. "
            "This sparse regime is a different asymptotic problem, not a slower version of the same one."
        ) as t:
            t.wait_until("Here are 50")
            self.play(FadeIn(cap), Create(panels[0][0]), Create(panels[1][0]), Create(panels[0][2].curve),
                      Create(panels[1][2].curve), FadeIn(key), run_time=1.0)
            t.wait_until("Pearson's statistic keeps")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in panels[0][1]], lag_ratio=0.02),
                      FadeIn(panels[0][3]), run_time=1.4)
            t.wait_until("G² moves")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in panels[1][1]], lag_ratio=0.02),
                      FadeIn(panels[1][3]), run_time=1.4)
            t.wait_until("Both reject")
            self.play(FadeIn(facts), run_time=0.8)

    def chernoff_lehmann(self):
        self.slide("chernoff-lehmann", "The right estimator, or a different limit",
                   book_section="s-where-the-conditions-bite")
        cuts = np.array([-np.inf, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, np.inf])
        n, reps = 500, 4000
        r = kit.rng(2024)
        vals = []
        for _ in range(reps):
            x = r.normal(0, 1, n)
            o = np.histogram(x, cuts)[0]
            e = n * np.diff(stats.norm.cdf(cuts, x.mean(), x.std()))
            vals.append(float(((o - e) ** 2 / e).sum()))
        vals = np.array(vals)
        ax = kit.axes([0, 24, 4], [0, 0.17, 0.05], width=6.6, height=3.4, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16, 20, 24])
        edges = np.arange(0, 24.01, 1.0)
        counts, _ = np.histogram(vals, bins=edges)
        hist = kit.bars(ax, edges, counts / (len(vals) * 1.0), color=th.INK_4, fill_opacity=0.3)
        c5 = kit.density(ax, lambda v: stats.chi2.pdf(v, 5), x_range=[0.01, 24], color=self.color, fill_opacity=0)
        c7 = kit.density(ax, lambda v: stats.chi2.pdf(v, 7), x_range=[0.01, 24], color=self.colors[1],
                         fill_opacity=0)
        key = kit.legend([(r"\chi^2_{k-1-m} = \chi^2_5", self.color), (r"\chi^2_{k-1} = \chi^2_7", self.colors[1])])
        key.move_to(ax.c2p(18, 0.13))
        plot = VGroup(ax, hist, c5, c7, key)
        side = VGroup(
            kit.prose(r"Normal fit, $k = 8$ cells, $m = 2$. Mean and standard deviation from the raw, ungrouped "
                      r"data.", size=th.SIZE_SMALL, width=5.0),
            kit.formula(r"\chi^2_{k-1-m} + \sum_{j=1}^{m} \lambda_j Z_j^2, \quad \lambda_j \in [0, 1)",
                        size=th.SIZE_MATH_SMALL - 2, color=th.INK),
            kit.prose(rf"Mean ${vals.mean():.2f}$. Rejects ${100 * (vals > stats.chi2.isf(0.05, 5)).mean():.1f}\%$ "
                      rf"at the $\chi^2_5$ point and ${100 * (vals > stats.chi2.isf(0.05, 7)).mean():.1f}\%$ at the "
                      r"$\chi^2_7$ point.", size=th.SIZE_SMALL, color=th.BAD, width=5.0),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The rule k minus 1 minus m needs the right estimator. "
            "It holds when the parameters are fitted by maximum likelihood on the grouped counts, or by minimum "
            "chi-square. "
            "The common shortcut fits them to the raw data before grouping. "
            "Here a normal is fitted that way, to 4000 samples of 500, grouped into 8 cells. "
            "Chernoff and Lehmann showed that the limit then lies between chi-square with k minus 1 minus m and "
            "chi-square with k minus 1 degrees of freedom. "
            "Using the smaller one rejects 6.1 percent of true nulls, and the larger one 1.5 percent."
        ) as t:
            t.wait_until("Here a normal")
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.4)
            t.wait_until("Chernoff and Lehmann")
            self.play(Create(c5.curve), Create(c7.curve), FadeIn(key), Write(side[1]), run_time=1.4)
            t.wait_until("Using the smaller")
            self.play(FadeIn(side[2]), run_time=0.8)

    def heuristics(self):
        self.slide("rules-of-thumb", "Rules of thumb are not theorems", book_section="s-where-the-conditions-bite")
        a = kit.callout(
            "warning",
            r"No more than 20\% of cells below 5 and none below 1 is a heuristic. It is not derived from the "
            r"limit's actual error, and can be too lax for skewed tables and too strict for near-uniform ones.",
            self.tier, title="Cochran's rule", width=12.4, size=th.SIZE_SMALL,
        )
        b = kit.callout(
            "note",
            r"Mehta and Patel's network algorithm extends Fisher's exact computation to general $r \times c$ "
            r"tables, an exact fallback wherever the heuristic is in doubt.",
            self.tier, title="An exact fallback", width=12.4, size=th.SIZE_SMALL,
        )
        c = kit.callout(
            "warning",
            r"Fisher's test is exact relative to its reference set. A different, equally defensible set gives "
            r"a different exact test with different power.",
            self.tier, title="Exact is relative", width=12.4, size=th.SIZE_SMALL,
        )
        col = VGroup(a, b, c).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Two last cautions. "
            "Cochran's rule, no more than a fifth of cells below 5 and none below 1, is a heuristic. "
            "It is not derived from the limit's actual error, and it can be too lax for skewed tables and too "
            "strict for nearly uniform ones. "
            "Where it is in doubt, Mehta and Patel's network algorithm computes the exact test for any r by c "
            "table. "
            "And exact always means exact relative to a reference set, which the design must justify."
        ) as t:
            t.wait_until("Cochran's rule")
            self.play(FadeIn(a, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Where it is in doubt")
            self.play(FadeIn(b, shift=UP * 0.1), run_time=0.8)
            t.wait_until("And exact always")
            self.play(FadeIn(c, shift=UP * 0.1), run_time=0.8)
