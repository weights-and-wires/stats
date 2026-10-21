"""Chapter 24a, undergraduate tier: distribution-free tests and what ranking costs.

Teaches from content/chapters/24a-distribution-free-tests/undergrad.md.
Numbers (checked with scipy and by enumeration): clinic drops 8, 5, -2, 11, 6,
-4, 9, 3, 14, 7. Sign test: P(S >= 8) = 56/1024 = 0.0547, two-sided 0.109.
Signed-rank: negatives hold ranks 1 and 3, W- = 4, W+ = 51; E[W+] = 27.5,
Var = 96.25 (sd 9.81); seven subsets of {1..10} sum to at most 4, so
P(W- <= 4) = 7/1024 and the exact two-sided p = 14/1024 = 0.0137; normal
approximation z = (50.5 - 27.5)/9.81 = 2.34, p = 0.019; one-sample t_9 = 3.25,
p = 0.0099. Mann-Whitney with n1 = n2 = 5: E[U] = 12.5, Var = 22.92.
Kruskal-Wallis, three groups of three with ranks 1-3, 4-6, 7-9: R = 6, 15, 24,
H = 7.2 on 2 df (p = 0.027). Runs, n1 = n2 = 5: E[R] = 6, Var[R] = 20/9 = 2.22;
2 of 252 arrangements have 2 runs, 8 have 3. KS: n = 20 draws from Exp(1)
(seed 2406) against N(1, 1) give D_n = 0.370 > 1.36/sqrt(20) = 0.304.
Rank correlation, ranks (1..8) against (2,1,4,3,6,5,8,7): sum d^2 = 8,
r_s = 0.905, C = 24, D = 4, tau = 0.714. ARE values: 2/pi = 0.637,
3/pi = 0.955, 9/pi^2 = 0.912, 0.864 floor; sign test needs 1/0.637 = 1.57
times the data of the t test (57% more).
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Distribution-free tests. Which tests still work when you can't say what shape your data have?"
            )
        )
        self.sign_test()
        self.signed_rank()
        self.exact_null()
        self.clinic_comparison()
        self.two_samples()
        self.groups_blocks()
        self.runs_test()
        self.ks_test()
        self.rank_correlation()
        self.ranking_cost()
        self.assumptions()
        self.closing_slide(
            [
                r"Signs, ranks, runs, and a step function give null distributions that name no parameter.",
                r"The sign test needs no symmetry; the signed-rank test does.",
                r"Ranking costs under 5\% on normal data, and can win on heavy tails.",
                r"Kolmogorov-Smirnov needs $F_0$ fully specified.",
            ],
            narration=(
                "Here is what to keep. Counting signs, ranks, runs, or the gap between a step function and a curve "
                "gives a null distribution that names no unknown parameter. "
                "The sign test needs no symmetry, and the signed-rank test does. "
                "Against normal data the Wilcoxon tests lose under 5 percent, and on heavy tails they can win. "
                "And Kolmogorov-Smirnov needs a fully specified curve."
            ),
            stepping_up=(
                "The postgraduate chapters explain why the efficiency numbers hold: Pitman's local alternatives, "
                "the Hodges-Lehmann floor, and the Brownian bridge behind the Kolmogorov-Smirnov limit."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    DROPS = [8, 5, -2, 11, 6, -4, 9, 3, 14, 7]

    def sign_test(self):
        self.slide("sign-test", "The sign test: count the positives", book_section="s-the-sign-test")
        ax = kit.axes([-6, 16, 2], [0, 1, 1], width=5.8, height=0.5, show_y_axis=False,
                      x_numbers=[-4, 0, 4, 8, 12])
        dots = VGroup()
        for i, v in enumerate(self.DROPS):
            col = self.color if v > 0 else th.BAD
            dots.add(Dot(ax.c2p(v, 0.0), radius=0.1, color=col, stroke_width=0))
        dots.shift(UP * 0.2)
        zero = kit.vline(ax, 0, 0.9, color=th.INK_3)
        cap = kit.prose(r"Ten drops in blood pressure, mmHg", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        left = VGroup(cap, VGroup(ax, dots, zero)).arrange(DOWN, buff=0.4)
        pmf = [stats.binom.pmf(k, 10, 0.5) for k in range(11)]
        bx = kit.axes([-0.5, 10.5, 1], [0, 0.26, 0.1], width=5.6, height=2.8, show_y_axis=False,
                      x_numbers=list(range(0, 11, 2)))
        low = kit.bars(bx, np.arange(-0.5, 7.6, 1.0), pmf[:8], color=th.INK_4, fill_opacity=0.3)
        high = kit.bars(bx, np.arange(7.5, 10.6, 1.0), pmf[8:], color=self.color, fill_opacity=0.6)
        bcap = kit.prose(r"$S \sim \operatorname{Binomial}(10, 1/2)$ under $H_0$", size=th.SIZE_LABEL,
                         color=th.INK_3, width=None)
        right = VGroup(bcap, VGroup(bx, low, high)).arrange(DOWN, buff=0.35)
        row = VGroup(left, right).arrange(RIGHT, buff=0.8)
        p = kit.formula(r"P(S \ge 8) = \frac{45 + 10 + 1}{1024} = 0.0547, \quad \text{two-sided } p = 0.109",
                        size=th.SIZE_MATH_SMALL)
        col = VGroup(row, p).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "A clinic records the drop in blood pressure for ten patients. "
            "Eight of the ten drops are positive. "
            "The sign test counts them. "
            "Under the null hypothesis the median is zero, so each drop is positive with probability one half, "
            "and the count is binomial. "
            "That holds for every continuous shape, so no normal curve is needed. "
            "Any drop exactly equal to the median is set aside first. "
            "The upper tail from 8 upward is 56 over 1024, which is 0.0547. "
            "Doubled, the two-sided p-value is 0.109, and the test does not reject at 5 percent."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.1), FadeIn(zero),
                      FadeIn(cap), run_time=1.6)
            t.wait_until("The sign test counts")
            self.play(*[d.animate.scale(1.3) for d in dots if d.get_color() == self.color], run_time=0.8)
            t.wait_until("Under the null")
            self.play(Create(bx), FadeIn(low), FadeIn(bcap), run_time=1.2)
            t.wait_until("The upper tail")
            self.play(FadeIn(high), run_time=0.8)
            self.play(FadeIn(p, shift=UP * 0.1), run_time=1.0)

    def signed_rank(self):
        self.slide("signed-rank", "The signed-rank test adds the order of the sizes",
                   book_section="s-the-wilcoxon-signed-rank-test")
        vals = sorted(self.DROPS, key=abs)
        row = VGroup()
        for i, v in enumerate(vals):
            col = self.color if v > 0 else th.BAD
            cell = kit.formula(str(v), size=th.SIZE_MATH_SMALL, color=col)
            rk = kit.label(str(i + 1), size=th.SIZE_LABEL, color=th.INK_3)
            rk.next_to(cell, DOWN, buff=0.2)
            row.add(VGroup(cell, rk))
        row.arrange(RIGHT, buff=0.45)
        head1 = kit.label("Drops, sorted by absolute value", size=th.SIZE_LABEL, color=th.INK_3)
        head2 = kit.label("Ranks of the absolute values", size=th.SIZE_LABEL, color=th.INK_3)
        head1.next_to(row, UP, buff=0.3)
        head2.next_to(row, DOWN, buff=0.25)
        w = kit.formula(r"W^- = 1 + 3 = 4, \qquad W^+ = 55 - 4 = 51", size=th.SIZE_MATH_SMALL)
        ev = kit.formula(
            r"\mathbb{E}[W^+] = \frac{n(n+1)}{4} = 27.5, \qquad "
            r"\operatorname{Var}(W^+) = \frac{n(n+1)(2n+1)}{24} = 96.25",
            size=th.SIZE_MATH_SMALL,
        )
        top = VGroup(head1, row, head2)
        col = VGroup(top, w, ev).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The signed-rank test also uses the sizes. "
            "Sort the drops by absolute value and rank them from 1 to 10. "
            "The two negative drops are small, so they hold ranks 1 and 3. "
            "Their ranks add to 4, and the positive ranks add to 51. "
            "Under the null hypothesis the differences are symmetric about zero, "
            "so each rank carries a plus or minus sign with probability one half, independently. "
            "That gives a mean of 27.5 and a variance of 96.25 for the positive rank sum."
        ) as t:
            self.play(FadeIn(head1), FadeIn(row), run_time=1.2)
            t.wait_until("The two negative")
            self.play(FadeIn(head2), run_time=0.6)
            self.play(*[Circumscribe(row[i][0], color=th.BAD, buff=0.1) for i in (0, 2)], run_time=1.2)
            t.wait_until("Their ranks add")
            self.play(Write(w), run_time=1.2)
            t.wait_until("Under the null")
            self.play(Write(ev), run_time=1.6)

    def exact_null(self):
        self.slide("exact-null", "The exact null distribution, by counting",
                   book_section="s-the-wilcoxon-signed-rank-test")
        subsets = [r"\varnothing", r"\{1\}", r"\{2\}", r"\{3\}", r"\{1,2\}", r"\{4\}", r"\{1,3\}"]
        chips = VGroup(*[kit.formula(s, size=th.SIZE_MATH_SMALL, color=self.color) for s in subsets])
        chips.arrange(RIGHT, buff=0.45)
        cap = kit.prose(r"The seven subsets of $\{1,\dots,10\}$ with sum at most 4:", size=th.SIZE_SMALL,
                        color=th.INK_2, width=None)
        counts = VGroup(cap, chips).arrange(DOWN, buff=0.35)
        d = kit.Derivation(
            [
                r"P(W^- \le 4) &= \frac{7}{1024}",
                r"\text{two-sided } p &= \frac{14}{1024} = 0.0137",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        norm = kit.formula(r"z = \frac{50.5 - 27.5}{9.81} = 2.34, \quad p = 0.019", size=th.SIZE_MATH_SMALL,
                           color=th.INK_3)
        nc = kit.prose(r"Normal approximation, with a continuity correction:", size=th.SIZE_LABEL,
                       color=th.INK_3, width=None)
        lower = VGroup(d, VGroup(nc, norm).arrange(DOWN, buff=0.2, aligned_edge=LEFT)).arrange(
            RIGHT, buff=0.9)
        col = VGroup(counts, lower).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The exact distribution comes from counting. "
            "Each of the 1024 sign patterns is equally likely. "
            "Only seven subsets of the ranks add to 4 or less. "
            "So the probability is 7 over 1024. "
            "Doubled, the exact two-sided p-value is 14 over 1024, which is 0.0137. "
            "For larger samples, standardise with the mean and variance. "
            "Here that gives z equals 2.34, and p equals 0.019, close to the exact answer."
        ) as t:
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("Only seven")
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in chips], lag_ratio=0.2), run_time=1.8)
            t.wait_until("So the probability")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Doubled")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("For larger samples")
            self.play(FadeIn(nc), Write(norm), run_time=1.4)

    def clinic_comparison(self):
        self.slide("clinic-comparison", "Same data, three tests", book_section="s-a-worked-example")
        tab = kit.table(
            [
                ["Sign test", "uses signs only", "0.109"],
                ["Signed-rank test", "uses signs and ranks", "0.0137"],
                ["One-sample $t$ test, $t_9 = 3.25$", "uses the values, assumes normality", "0.0099"],
            ],
            header=["Test", "What it uses", "Two-sided p"],
            align=["l", "l", "r"],
            highlight_rows=[1],
        )
        note = kit.prose(
            r"The signed-rank test lands close to the $t$ test. The sign test loses the evidence in the "
            r"small size of the two negative drops.",
            size=th.SIZE_SMALL, color=th.INK_2, width=9.5,
        )
        col = VGroup(tab, note).arrange(DOWN, buff=0.7)
        self.place(col)
        rows = tab.cells
        with self.narrate(
            "Put the three answers side by side. "
            "The sign test gives 0.109. "
            "The signed-rank test gives 0.0137. "
            "The t test, which needs a normal curve, gives 0.0099. "
            "The signed-rank test lands close to the t test without assuming normality. "
            "The sign test loses the evidence carried by the small size of the two negative drops."
        ) as t:
            self.play(FadeIn(VGroup(*rows[0])), Create(tab.rules), run_time=0.8)
            t.wait_until("The sign test gives")
            self.play(FadeIn(VGroup(*rows[1])), run_time=0.8)
            t.wait_until("The signed-rank test gives")
            self.play(FadeIn(VGroup(*rows[2])), FadeIn(tab.bands), run_time=0.8)
            t.wait_until("The t test, which")
            self.play(FadeIn(VGroup(*rows[3])), run_time=0.8)
            t.wait_until("The signed-rank test lands")
            self.play(FadeIn(note), run_time=1.0)

    def two_samples(self):
        self.slide("two-samples", "Two samples: the Mann-Whitney statistic",
                   book_section="s-two-samples-and-the-median-test")
        d = kit.Derivation(
            [
                r"U &= \#\{X_i > Y_j\} = W - \tfrac{n_1(n_1+1)}{2}",
                r"\mathbb{E}[U] &= \frac{n_1 n_2}{2}",
                r"\operatorname{Var}(U) &= \frac{n_1 n_2 (n_1 + n_2 + 1)}{12}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        med = kit.callout(
            "note",
            r"The median test counts how many of each sample lie above the pooled median, then tests the "
            r"$2 \times 2$ table with Fisher's exact test. It is the two-sample sign test.",
            self.tier, title="The median test", width=9.5, size=th.SIZE_SMALL,
        )
        col = VGroup(d, med).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "For two independent samples, the Mann-Whitney statistic U counts the pairs where an x beats a y. "
            "It is the rank-sum statistic W, shifted by n₁ times n₁ plus 1, over 2. "
            "Under one common continuous distribution, every ordering of the pooled sample is equally likely. "
            "So U has mean n₁ n₂ over 2. "
            "Its variance is n₁ n₂ times n₁ plus n₂ plus 1, over 12. "
            "A cruder alternative is the median test. "
            "It counts how many of each sample sit above the pooled median, and runs Fisher's exact test on the table."
        ) as t:
            self.play(d.show(0), run_time=1.4)
            t.wait_until("Under one common")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Its variance")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("A cruder alternative")
            self.play(FadeIn(med, shift=UP * 0.1), run_time=1.0)

    def groups_blocks(self):
        self.slide("groups-and-blocks", "Several groups and blocks", book_section="s-several-groups-and-blocks")
        kw = kit.formula(r"H = \frac{12}{n(n+1)} \sum_{j=1}^{k} \frac{R_j^2}{n_j} - 3(n+1)",
                         size=th.SIZE_MATH_SMALL)
        kw_tag = kit.callout("result", r"Kruskal-Wallis: $H \approx \chi^2_{k-1}$ under $H_0$.", self.tier,
                             title="Groups", width=5.9, size=th.SIZE_SMALL)
        fr = kit.formula(r"\chi^2_r = \frac{12}{bk(k+1)} \sum_{j=1}^{k} R_j^2 - 3b(k+1)",
                         size=th.SIZE_MATH_SMALL)
        fr_tag = kit.callout("result", r"Friedman: ranks within each of $b$ blocks; $\chi^2_r \approx \chi^2_{k-1}$.",
                             self.tier, title="Blocks", width=5.9, size=th.SIZE_SMALL)
        a = VGroup(kw, kw_tag).arrange(DOWN, buff=0.35)
        b = VGroup(fr, fr_tag).arrange(DOWN, buff=0.35)
        ex = kit.prose(r"Three groups of three, ranks $1$ to $3$, $4$ to $6$, $7$ to $9$: "
                       r"$R = 6, 15, 24$, so $H = 7.2$.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(VGroup(a, b).arrange(RIGHT, buff=0.7, aligned_edge=UP), ex).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Kruskal-Wallis is the rank version of one-way analysis of variance. "
            "Rank all n observations together, and add up the ranks R j in each group. "
            "Then H measures how far those rank sums spread apart. "
            "Under the null it is approximately chi-square with k minus 1 degrees of freedom. "
            "As a check, take three groups of three that do not overlap at all. "
            "Their rank sums are 6, 15, and 24, which gives H equal to 7.2. "
            "The Friedman test does the same for blocks. "
            "Rank the k treatments within each block, so the block effect drops out."
        ) as t:
            self.play(Write(kw), run_time=1.4)
            t.wait_until("Under the null")
            self.play(FadeIn(kw_tag), run_time=0.8)
            t.wait_until("As a check")
            self.play(FadeIn(ex), run_time=1.0)
            t.wait_until("The Friedman test")
            self.play(Write(fr), run_time=1.4)
            t.wait_until("Rank the k treatments")
            self.play(FadeIn(fr_tag), run_time=0.8)

    def runs_test(self):
        self.slide("runs-test", "The runs test: is the sequence random?", book_section="s-the-runs-test-for-randomness")
        seq = "AABBBA"
        cells = VGroup()
        for ch in seq:
            col = self.color if ch == "A" else self.colors[1]
            sq = Square(side_length=0.8, color=col, fill_color=col, fill_opacity=0.25, stroke_width=3)
            t = kit.label(ch, size=th.SIZE_BODY, color=th.INK)
            t.move_to(sq)
            cells.add(VGroup(sq, t))
        cells.arrange(RIGHT, buff=0.12)
        spans = [(0, 1), (2, 4), (5, 5)]
        braces = VGroup()
        for k, (a, b) in enumerate(spans):
            line = Line(cells[a].get_corner(DL) + DOWN * 0.2, cells[b].get_corner(DR) + DOWN * 0.2,
                        color=th.INK_3, stroke_width=4)
            tag = kit.label(f"run {k + 1}", size=th.SIZE_LABEL, color=th.INK_3).next_to(line, DOWN, buff=0.12)
            braces.add(VGroup(line, tag))
        seqgroup = VGroup(cells, braces)
        f = kit.formula(
            r"\mathbb{E}[R] = \frac{2 n_1 n_2}{n} + 1, \qquad "
            r"\operatorname{Var}(R) = \frac{2 n_1 n_2 (2 n_1 n_2 - n)}{n^2 (n-1)}",
            size=th.SIZE_MATH_SMALL,
        )
        ex = kit.prose(
            r"With $n_1 = n_2 = 5$: $\mathbb{E}[R] = 6$. Of $\binom{10}{5} = 252$ arrangements, 2 have two runs "
            r"and 8 have three.", size=th.SIZE_SMALL, color=th.INK_2, width=10.5,
        )
        col = VGroup(seqgroup, f, ex).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "A run is a maximal stretch of identical symbols. "
            "This sequence has three runs. "
            "Too few runs suggests clustering, and too many suggests alternation. "
            "Under the null hypothesis every arrangement is equally likely. "
            "The number of runs then has this mean and variance, where n is n₁ plus n₂. "
            "With five symbols of each kind, the mean is 6. "
            "Counting arrangements, only 2 of the 252 have two runs, and 8 have three. "
            "A very clustered sequence is therefore rare under randomness."
        ) as t:
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in cells], lag_ratio=0.15), run_time=1.2)
            t.wait_until("This sequence has")
            for b in braces:
                self.play(Create(b[0]), FadeIn(b[1]), run_time=0.5)
            t.wait_until("Under the null")
            self.play(Write(f), run_time=1.6)
            t.wait_until("With five symbols")
            self.play(FadeIn(ex), run_time=1.0)

    def ks_test(self):
        self.slide("ks-test", "Kolmogorov-Smirnov: the largest gap", book_section="s-the-kolmogorov-smirnov-tests")
        n = 20
        x = np.sort(kit.rng(2406).exponential(1.0, n))
        f0 = stats.norm(1, 1).cdf
        up = np.arange(1, n + 1) / n - f0(x)
        down = f0(x) - np.arange(0, n) / n
        gaps = np.maximum(up, down)
        k = int(np.argmax(gaps))
        dn = float(gaps[k])
        ax = kit.axes([-1.5, 4, 1], [0, 1, 0.5], width=6.6, height=3.4, y_numbers=[0, 0.5, 1], decimals=1,
                      x_numbers=[-1, 0, 1, 2, 3, 4])
        ax.y_axis.set_opacity(1)
        curve = ax.plot(lambda v: f0(v), x_range=[-1.5, 4, 0.02], color=self.colors[1], stroke_width=th.STROKE_CURVE)
        xs = np.concatenate([[-1.5], x, [4]])
        pts = [ax.c2p(xs[0], 0)]
        for i in range(n + 1):
            pts.append(ax.c2p(xs[i + 1], i / n))
            if i < n:
                pts.append(ax.c2p(xs[i + 1], (i + 1) / n))
        steps = VMobject(color=self.color, stroke_width=th.STROKE_CURVE)
        steps.set_points_as_corners(pts)
        # The gap marker sits at the data point where the larger gap occurs.
        if up[k] >= down[k]:
            ya, yb = (k + 1) / n, f0(x[k])
        else:
            ya, yb = k / n, f0(x[k])
        gap = Line(ax.c2p(x[k], ya), ax.c2p(x[k], yb), color=th.BAD, stroke_width=6)
        gtag = kit.math_label(r"D_n", size=th.SIZE_LABEL, color=th.BAD).next_to(gap, UP, buff=0.06).shift(LEFT * 0.3)
        leg = kit.legend([(r"$\hat F_n$", self.color), (r"$F_0$", self.colors[1])])
        plot = VGroup(ax, curve, steps, gap, gtag)
        d = kit.formula(r"D_n = \sup_x \bigl|\hat F_n(x) - F_0(x)\bigr|", size=th.SIZE_MATH_SMALL)
        crit = kit.callout(
            "result",
            kit.formula(rf"D_n = {dn:.2f} > \frac{{1.36}}{{\sqrt{{20}}}} = {1.36 / np.sqrt(n):.2f}",
                        size=th.SIZE_MATH_SMALL),
            self.tier, title="Reject at 5%", width=5.4,
        )
        right = VGroup(d, leg, crit).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "To test whether a sample comes from a fully specified continuous distribution, "
            "compare two curves. "
            "The steps are the empirical distribution function of 20 observations. "
            "The smooth curve is the distribution being tested. "
            "D n is the largest vertical gap between them. "
            "Under the null hypothesis, D n has the same distribution for every continuous F zero. "
            "For large samples, reject at 5 percent when D n exceeds 1.36 over root n. "
            "Here the gap is 0.37, above the cut-off of 0.30. "
            "The two-sample version compares two step functions in the same way. "
            "Either test detects any difference in distribution, not only a shift."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            self.play(Create(steps), FadeIn(leg), run_time=2.0)
            t.wait_until("The smooth curve")
            self.play(Create(curve), run_time=1.2)
            t.wait_until("D n is the largest")
            self.play(Create(gap), FadeIn(gtag), Write(d), run_time=1.2)
            t.wait_until("For large samples")
            self.play(FadeIn(crit, shift=UP * 0.1), run_time=1.0)

    def rank_correlation(self):
        self.slide("rank-correlation", "Rank correlation: Spearman and Kendall",
                   book_section="s-rank-correlation")
        rx = np.arange(1, 9)
        ry = np.array([2, 1, 4, 3, 6, 5, 8, 7])
        ax = kit.axes([0, 9, 1], [0, 9, 1], width=3.9, height=3.9, x_numbers=[2, 4, 6, 8], y_numbers=[2, 4, 6, 8],
                      x_label=r"\text{rank of } x", y_label=r"\text{rank of } y")
        pts = kit.scatter(ax, rx, ry, color=self.color, radius=0.09, opacity=0.95)
        plot = VGroup(ax, pts)
        sp = kit.formula(r"r_s = 1 - \frac{6\sum d_i^2}{n(n^2-1)} = 0.905", size=th.SIZE_MATH_SMALL)
        ke = kit.formula(r"\tau = \frac{C - D}{\binom{n}{2}} = \frac{24 - 4}{28} = 0.714", size=th.SIZE_MATH_SMALL)
        ties = kit.callout(
            "warning",
            r"With ties, use average ranks and $\tau_b = (C-D)/\sqrt{(n_0 - T_x)(n_0 - T_y)}$.",
            self.tier, title="Ties", width=7.0, size=th.SIZE_SMALL,
        )
        right = VGroup(sp, ke, ties).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Spearman's rho is the Pearson correlation of the ranks. "
            "Here eight units have ranks that are nearly in step, with four neighbouring pairs swapped. "
            "Every rank differs by 1, so the sum of d squared is 8, and r s is 0.905. "
            "Kendall's tau counts concordant pairs C and discordant pairs D. "
            "Out of 28 pairs, 24 agree and 4 do not, so tau is 0.714. "
            "Under independence the variance of r s is 1 over n minus 1, so r s times root n minus 1 is "
            "approximately standard normal. "
            "Ties need care. "
            "Give tied values their average rank, and use tau b for Kendall."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.15), run_time=1.6)
            t.wait_until("Every rank differs")
            self.play(Write(sp), run_time=1.4)
            t.wait_until("Kendall's tau counts")
            self.play(Write(ke), run_time=1.4)
            t.wait_until("Ties need care")
            self.play(FadeIn(ties, shift=UP * 0.1), run_time=1.0)

    def ranking_cost(self):
        self.slide("ranking-cost", "What ranking costs", book_section="s-what-ranking-costs")
        tab = kit.table(
            [
                ["Sign test against $t$", r"$2/\pi \approx 0.637$", "1/3 uniform, 2 Laplace"],
                ["Signed-rank, rank-sum against $t$", r"$3/\pi \approx 0.955$", "at least 0.864, no ceiling"],
                ["Kruskal-Wallis against $F$", r"$3/\pi \approx 0.955$", "at least 0.864"],
                ["Spearman, Kendall against Pearson", r"$9/\pi^2 \approx 0.912$", "can exceed 1 on heavy tails"],
            ],
            header=["Comparison", "Under normality", "Over other shapes"],
            align=["l", "l", "l"],
            size=th.SIZE_LABEL + 2,
        )
        note = kit.prose(
            r"Asymptotic relative efficiency is the limit of $n_B/n_A$ at equal power. Below 1, $A$ needs more data.",
            size=th.SIZE_SMALL, color=th.INK_2, width=10.5,
        )
        col = VGroup(note, tab).arrange(DOWN, buff=0.6)
        self.place(col)
        rows = tab.cells
        with self.narrate(
            "What does ranking cost? "
            "The asymptotic relative efficiency compares the sample sizes two tests need for the same power. "
            "A value below 1 means the first test needs more data. "
            "On normal data the sign test has efficiency 0.637, so it needs about 57 percent more observations. "
            "The Wilcoxon tests have 0.955, so they lose under 5 percent. "
            "Over other shapes they never fall below 0.864, and they can win heavily on heavy tails. "
            "Rank correlation against Pearson has 0.912 under normality, and can exceed 1 for heavy tails."
        ) as t:
            self.play(FadeIn(note), run_time=0.8)
            self.play(FadeIn(VGroup(*rows[0])), Create(tab.rules), run_time=0.8)
            t.wait_until("On normal data the sign")
            self.play(FadeIn(VGroup(*rows[1])), run_time=0.8)
            t.wait_until("The Wilcoxon tests")
            self.play(FadeIn(VGroup(*rows[2])), FadeIn(VGroup(*rows[3])), run_time=0.8)
            t.wait_until("Rank correlation against")
            self.play(FadeIn(VGroup(*rows[4])), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "Assumptions and when they fail", book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets(
            [
                r"\textbf{Continuity.} Ties make exact tables approximate; use average ranks and a tie correction.",
                r"\textbf{Symmetry.} The signed-rank test needs it. The sign test does not.",
                r"\textbf{Identical shapes.} Rank-sum and Kruskal-Wallis test medians only for a pure shift.",
                r"\textbf{A specified $F_0$.} Estimating parameters first makes the Kolmogorov-Smirnov table conservative.",
                r"\textbf{Independence.} Every test here assumes it; the runs test checks it.",
            ],
            size=th.SIZE_SMALL, width=11.2, buff=0.3,
        )
        self.place(rows)
        with self.narrate(
            "Each test carries conditions. "
            "Exact tables assume no ties. With ties, use average ranks and a corrected variance. "
            "The signed-rank test needs symmetry, so skewed differences can make it reject with median zero. "
            "The sign test needs none. "
            "Rank-sum and Kruskal-Wallis test medians only if the groups differ by a shift. "
            "Kolmogorov-Smirnov needs the curve fully specified in advance. "
            "Fitting its parameters to the same data makes the standard table conservative, "
            "so use the Lilliefors correction for normality. "
            "And every test here assumes independent observations."
        ) as t:
            cues = ["Each test carries", "The signed-rank test needs", "Rank-sum and", "Kolmogorov-Smirnov needs",
                    "And every test"]
            for row, cue in zip(rows, cues):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.8)
