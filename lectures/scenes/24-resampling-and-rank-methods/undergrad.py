"""Chapter 24, undergraduate tier: exchangeability, rank tests, the bootstrap.

Teaches from content/chapters/24-resampling-and-rank-methods/undergrad.md.
Numbers (checked with numpy and scipy; the helper functions below are the
ones the slides call):

- Permutation example (the screens data from deep/school.md): no screens
  7.9, 8.4, 7.2, 8.8 (mean 8.075); screens 6.5, 7.4, 6.9, 7.0 (mean 6.95);
  T_obs = 1.125. C(8, 4) = 70 relabellings; 4 have |T| >= 1.125, so
  p = 4/70 = 0.057.
- Exactness: for two groups of 4 with continuous data, the two-sided p-value
  is a multiple of 2/70 and P(p <= alpha) = floor(35 alpha)/35 <= alpha.
  4000 simulated null data sets (seed 2411) give rejection rates 0.028,
  0.087, 0.196, 0.286, 0.485, 0.687, 0.887 at alpha = 0.05, 0.1, 0.2, 0.3,
  0.5, 0.7, 0.9 (exact: 0.029, 0.086, 0.200, 0.286, 0.486, 0.686, 0.886).
- Ranks of the pooled screens data: no-screens ranks 6, 7, 4, 8, so W = 25.
  Under H0, W takes values 10 to 26 over 70 equally likely subsets, mean 18,
  variance 12. P(W >= 25) = 2/70, P(W <= 11) = 2/70, two-sided p = 4/70 =
  0.057 (scipy mannwhitneyu exact agrees).
- Outlier: replacing 8.8 by 18.8 moves the mean gap from 1.125 to 3.625 and
  the pooled t-test p-value from 0.028 to 0.237, while W stays 25.
- Signed-rank illustration: differences 1.2, -0.4, 2.1, 0.8, 1.6, -0.3;
  ranks of |D| are 4, 2, 6, 3, 5, 1; W+ = 4 + 6 + 3 + 5 = 18; under H0,
  P(W+ >= 18) = 5/64 = 0.078.
- Plug-in and bootstrap intervals: a sample of 12 from an exponential with
  mean 2 (seed 2441, `skewed_sample`), mean 1.655, largest value 4.70;
  B = 4000 resamples of the mean (seed 2442): SE_boot 0.398, percentile
  interval (0.93, 2.48), basic interval (0.83, 2.38).
- Maximum: n = 50 from Uniform(0, 1) (seed 2412); P(resample max equals the
  sample max) = 1 - (1 - 1/50)^50 = 0.636, limit 1 - e^{-1} = 0.632;
  4000 bootstrap resamples put 0.62 of n(X_(n) - X*_(n)) at exactly 0.
- Monte Carlo error: 97.5% point of the bootstrap distribution of the mean
  of the same 12 values, 20 reruns each (seeds 2450 to 2469): endpoints
  range 2.33 to 2.59 with standard deviation 0.078 at B = 200, and 2.42 to
  2.48 with standard deviation 0.014 at B = 10000.
- Worked example (tier's code, seed 0, B = 10000): SE_boot = 0.046 s
  ("roughly 0.05"), 95% percentile interval (0.39, 0.58). Exact bootstrap
  probabilities of the median: 0.058, 0.260, 0.365, 0.260, 0.058 at 0.39,
  0.42, 0.47, 0.51, 0.58.
"""

from itertools import combinations

from manim import *
from scipy import stats

import kit
from kit import theme as th

NO_SCREENS = [7.9, 8.4, 7.2, 8.8]
SCREENS = [6.5, 7.4, 6.9, 7.0]
REACTION = np.array([0.42, 0.51, 0.39, 0.58, 0.47])


def split_masks(n=8, k=4):
    out = []
    for pick in combinations(range(n), k):
        m = np.zeros(n, bool)
        m[list(pick)] = True
        out.append(m)
    return np.array(out)


def gaps(pool, masks):
    k = masks[0].sum()
    a = (masks * pool).sum(1) / k
    b = (~masks * pool).sum(1) / (len(pool) - k)
    return a - b


def null_pvalues(seed=2411, reps=4000):
    masks = split_masks()
    r = kit.rng(seed)
    data = r.normal(size=(reps, 8))
    k = 4
    w = masks / k - (~masks) / k  # each row: +1/4 on group one, -1/4 on group two
    t = np.abs(data @ w.T)  # reps x 70
    obs = t[:, 0][:, None]  # the observed assignment is the first split
    return (t >= obs - 1e-12).mean(1)


def skewed_sample():
    return kit.rng(2441).exponential(2.0, 12)


def boot_means(x, seed, b):
    r = kit.rng(seed)
    return x[r.integers(0, len(x), (b, len(x)))].mean(1)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Resampling and rank methods, stated precisely. "
                "What can you still conclude if you refuse to assume a distribution?"
            )
        )
        self.relabellings()
        self.exact()
        self.ranks()
        self.rank_null()
        self.outlier()
        self.signed_rank()
        self.plug_in()
        self.intervals()
        self.maximum()
        self.how_many()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"Exchangeability under the sharp null makes the permutation p-value exact.",
                r"Rank tests have a null distribution free of $F$; one outlier moves at most one rank.",
                r"The bootstrap plugs in $\hat F_n$: SE, percentile, and basic intervals.",
                r"It fails for the maximum; $B$ buys precision, not data.",
            ],
            narration=(
                "Here is what to keep. "
                "Under the sharp null the labels are exchangeable, and that makes the permutation p-value exact "
                "at every sample size. "
                "Rank tests have a null distribution that depends only on the group sizes, and a single outlier "
                "moves them by at most one rank. "
                "The bootstrap plugs the empirical distribution in for the unknown one, and gives a standard error "
                "and two kinds of interval. "
                "It fails for the maximum, and more resamples buy precision, never data. "
                "The next chapter asks how to choose among models without fooling yourself."
            ),
            stepping_up=(
                "The postgraduate lecture proves the bootstrap's consistency through the functional delta method, "
                "explains second-order accurate intervals, and puts a number on what a rank test can cost."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def relabellings(self):
        self.slide("relabellings", "Every relabelling is equally likely",
                   book_section="s-the-permutation-test-stated-in-general")
        pool = np.array(NO_SCREENS + SCREENS)
        masks = split_masks()
        t_all = gaps(pool, masks)
        t_obs = t_all[0]
        given = kit.prose(r"Hours of sleep. No screens: $7.9, 8.4, 7.2, 8.8$. Screens: $6.5, 7.4, 6.9, 7.0$. "
                          r"$T_{\text{obs}} = 8.075 - 6.95 = 1.125$.", size=th.SIZE_SMALL, width=12.4)
        ax = kit.axes([-1.4, 1.4, 0.2], [0, 1, 1], width=6.2, height=2.6, show_y_axis=False,
                      x_numbers=[-1.2, -0.6, 0, 0.6, 1.2], decimals=1)
        edges = np.arange(-1.3, 1.31, 0.1)
        counts, _ = np.histogram(t_all, bins=edges)
        hmax = counts.max()
        bars = VGroup()
        for lo, hi, c in zip(edges[:-1], edges[1:], counts):
            mid = (lo + hi) / 2
            col = th.BAD if abs(mid) >= t_obs - 0.05 else self.color
            h = max(c / hmax * 0.9, 0.001)
            rect = Rectangle(width=ax.x_axis.get_unit_size() * 0.09, height=h * ax.y_axis.get_unit_size(),
                             fill_color=col, fill_opacity=0.4 if c else 0, stroke_color=col,
                             stroke_width=2 if c else 0)
            rect.move_to(ax.c2p(mid, 0), aligned_edge=DOWN)
            bars.add(rect)
        xl = kit.math_label(r"T \text{ over all } \tbinom{8}{4} = 70 \text{ relabellings}", size=th.SIZE_LABEL)
        xl.next_to(ax, DOWN, buff=0.15)
        plot = VGroup(ax, bars, xl)
        f = kit.formula(r"p = \frac{1}{\binom{n}{n_1}} \sum_{\text{relabellings}} "
                        r"\mathbf{1}\{|T_{\text{relabel}}| \ge |T_{\text{obs}}|\}", size=th.SIZE_MATH_SMALL)
        val = kit.formula(r"= \frac{4}{70} \approx 0.057", size=th.SIZE_MATH_SMALL, color=self.color)
        side = VGroup(f, val).arrange(DOWN, buff=0.3, aligned_edge=RIGHT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        col = VGroup(given, row).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Eight volunteers are randomly assigned, four to no screens before bed and four to screens as usual. "
            "The no-screens group sleeps 1.125 hours more on average. "
            "The sharp null hypothesis says the label makes no difference to anyone's sleep. "
            "Then the data are exchangeable: relabelling which four belong to which group leaves the joint "
            "distribution unchanged, so all 70 ways of choosing four of the eight values were equally likely. "
            "Compute T for each of them. "
            "The p-value is the fraction at least as extreme as the observed gap. "
            "Four of the 70 are, so p is about 0.057."
        ) as t:
            self.play(FadeIn(given), run_time=0.8)
            t.wait_until("Then the data are exchangeable")
            self.play(Create(ax), FadeIn(xl), run_time=0.8)
            t.wait_until("Compute T")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.04), run_time=1.6)
            t.wait_until("The p-value is the fraction")
            self.play(Write(f), run_time=1.4)
            t.wait_until("Four of the 70")
            self.play(FadeIn(val, shift=LEFT * 0.1), run_time=0.7)

    def exact(self):
        self.slide("exact", "Exact at every sample size", book_section="s-the-permutation-test-stated-in-general")
        p = null_pvalues()
        claim = kit.formula(r"P_{H_0}(p \le \alpha) \le \alpha \quad \text{for every finite } n",
                            size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 1, 0.1], [0, 1, 0.1], width=4.6, height=4.0, x_numbers=[0, 0.5, 1],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"\alpha", y_label=r"P_{H_0}(p \le \alpha)")
        diag = DashedLine(ax.c2p(0, 0), ax.c2p(1, 1), color=th.INK_4, stroke_width=2)
        # Exact null law of the two-sided p-value: the observed |T| is equally likely to rank anywhere among
        # the 35 mirror pairs, so P(p <= alpha) = floor(35 alpha) / 35.
        pts = [ax.c2p(0, 0)]
        for k in range(1, 36):
            pts += [ax.c2p(k / 35, (k - 1) / 35), ax.c2p(k / 35, k / 35)]
        stair = VMobject(color=self.color, stroke_width=th.STROKE_CURVE).set_points_as_corners(pts)
        alphas = [0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9]
        sims = VGroup(*[Dot(ax.c2p(a, (p <= a + 1e-12).mean()), radius=0.07, color=th.BAD) for a in alphas])
        rate = (p <= 0.05 + 1e-12).mean()
        mark05 = sims
        plot = VGroup(ax, diag, stair, mark05)
        notes = VGroup(
            kit.prose(r"Staircase: the exact $P_{H_0}(p \le \alpha)$ for two groups of 4, from counting alone.",
                      size=th.SIZE_SMALL, color=self.color, width=5.8),
            kit.prose(rf"Dots: 4000 null data sets simulated. At $\alpha = 0.05$ the test rejects {rate:.3f} of the "
                      rf"time, under $\alpha$.", size=th.SIZE_SMALL, color=th.BAD, width=5.8),
            kit.prose(r"Too many relabellings to list? Sample them at random: the randomisation distribution in "
                      r"practice.", size=th.SIZE_SMALL, color=th.INK_3, width=5.8),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, notes).arrange(RIGHT, buff=0.7)
        col = VGroup(claim, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "This p-value is exact. "
            "For any finite sample size, the chance under the null that p falls at or below α is at most α, "
            "with no large-sample approximation anywhere. "
            "For two groups of four, counting alone gives the chance that p falls at or below each α. "
            "It is a staircase, because p can only be a multiple of 2 over 70, and it never rises above the "
            "diagonal. "
            "As a check, simulate four thousand data sets where the null is true. "
            "Their rejection rates land on the staircase. "
            "At 5 percent the test rejects about 3 percent of the time. "
            "When the relabellings are too many to list, you sample them at random instead."
        ) as t:
            self.play(Write(claim), run_time=1.2)
            t.wait_until("For two groups")
            self.play(Create(ax), Create(diag), run_time=0.8)
            self.play(Create(stair), FadeIn(notes[0]), run_time=2.0)
            t.wait_until("As a check")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in mark05], lag_ratio=0.15), run_time=1.2)
            t.wait_until("At 5 percent")
            self.play(FadeIn(notes[1]), Indicate(mark05[0], color=th.BAD), run_time=0.8)
            t.wait_until("When the relabellings")
            self.play(FadeIn(notes[2]), run_time=0.7)

    def ranks(self):
        self.slide("ranks", "Replace each value by its rank", book_section="s-rank-tests")
        pool = NO_SCREENS + SCREENS
        ranks = stats.rankdata(pool).astype(int)
        line = NumberLine(x_range=[6.2, 9.0, 0.2], length=11.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False, tick_size=0.05)
        nums = VGroup(*[kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, 0.16)
                        for v in (6.4, 7.0, 7.6, 8.2, 8.8)])
        axis_name = kit.label("Hours of sleep", size=th.SIZE_LABEL, color=th.INK_3).next_to(nums, DOWN, buff=0.15)
        dots, rank_tags = VGroup(), VGroup()
        for i, (v, rk) in enumerate(zip(pool, ranks)):
            col = self.color if i < 4 else self.colors[1]
            d = Dot(line.n2p(v) + UP * 0.35, radius=0.13, color=col)
            dots.add(d)
            tag = kit.label(str(rk), size=th.SIZE_BODY, color=col, weight=SEMIBOLD).next_to(d, UP, buff=0.18)
            rank_tags.add(tag)
        key = kit.legend([(r"\text{No screens}", self.color), (r"\text{Screens}", self.colors[1])])
        picture = VGroup(line, nums, axis_name, dots, rank_tags)
        key.next_to(picture, UP, buff=0.4).align_to(picture, LEFT)
        w = kit.formula(r"W", r"= 6 + 7 + 4 + 8", r"= 25", size=th.SIZE_MATH, color=th.INK)
        w[2].set_color(self.color)
        w_note = kit.prose(r"$W$: the sum of the no-screens ranks in the pooled sample.", size=th.SIZE_SMALL,
                           color=th.INK_3, width=None)
        col = VGroup(key, picture, VGroup(w, w_note).arrange(DOWN, buff=0.25)).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Ranking the data first removes the scale altogether. "
            "This is the Wilcoxon rank-sum test, also called the Mann-Whitney test. "
            "Pool all eight values, and replace each one by its rank in the pooled set, from 1 for the smallest "
            "to 8 for the largest. "
            "Then add up the ranks in one group. "
            "The no-screens volunteers hold ranks 6, 7, 4, and 8, so W is 25."
        ) as t:
            self.play(Create(line), FadeIn(nums), FadeIn(axis_name), FadeIn(key), run_time=0.9)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.08), run_time=1.0)
            t.wait_until("Pool all eight")
            order = np.argsort(pool)
            self.play(LaggedStart(*[FadeIn(rank_tags[i], shift=UP * 0.1) for i in order], lag_ratio=0.15),
                      run_time=2.2)
            t.wait_until("Then add up")
            self.play(*[Indicate(rank_tags[i], color=self.color) for i in range(4)], run_time=0.9)
            t.wait_until("The no-screens volunteers")
            self.play(Write(w), FadeIn(w_note), run_time=1.4)

    def rank_null(self):
        self.slide("rank-null", "A null distribution free of F", book_section="s-rank-tests")
        sums = np.array([sum(c) for c in combinations(range(1, 9), 4)])
        vals = np.arange(10, 27)
        counts = np.array([(sums == v).sum() for v in vals])
        ax = kit.axes([9, 27, 1], [0, 9, 2], width=8.0, height=3.4, x_numbers=[10, 14, 18, 22, 26],
                      y_numbers=[0, 2, 4, 6, 8])
        bars = VGroup()
        for v, c in zip(vals, counts):
            col = th.BAD if (v >= 25 or v <= 11) else self.color
            rect = Rectangle(width=ax.x_axis.get_unit_size() * 0.75, height=c * ax.y_axis.get_unit_size(),
                             fill_color=col, fill_opacity=0.4, stroke_color=col, stroke_width=2)
            rect.move_to(ax.c2p(v, 0), aligned_edge=DOWN)
            bars.add(rect)
        xl = kit.math_label(r"W", size=th.SIZE_LABEL).next_to(ax, DOWN, buff=0.1).align_to(ax, RIGHT)
        yl = kit.label("subsets of ranks (of 70)", size=th.SIZE_LABEL, color=th.INK_3)
        yl.next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        obs = kit.math_label(r"W = 25", size=th.SIZE_LABEL, color=th.BAD).move_to(ax.c2p(25.5, 3.3))
        plot = VGroup(ax, bars, xl, yl, obs)
        side = VGroup(
            kit.prose(r"Under $H_0$ every 4 of the ranks $1,\dots,8$ is equally likely, whatever $F$ is.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.6),
            kit.formula(r"p = \tfrac{2 + 2}{70} \approx 0.057", size=th.SIZE_MATH_SMALL, color=th.BAD),
            kit.prose(r"It tests $P(X > Y) = \tfrac12$: one population tending to produce larger values, a weaker "
                      r"target than equal means.", size=th.SIZE_SMALL, color=th.INK_3, width=4.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Under the null that both samples come from the same continuous distribution, every set of four "
            "ranks out of eight is equally likely. "
            "So W has a distribution that depends only on the two group sizes, not on F. "
            "Here it is, from 10 to 26 and centred on 18. "
            "W equal to 25 or more happens in 2 of the 70 subsets, and so does 11 or less. "
            "The two-sided p-value is 4 over 70 again. "
            "The test detects a location shift: it asks whether one population tends to produce larger values "
            "than the other."
        ) as t:
            t.wait_until("So W has")
            self.play(Create(ax), FadeIn(yl), FadeIn(xl), FadeIn(side[0]), run_time=1.0)
            t.wait_until("Here it is")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.05), run_time=1.6)
            t.wait_until("W equal to 25")
            self.play(FadeIn(obs), Indicate(VGroup(bars[0], bars[1], bars[15], bars[16]), color=th.BAD),
                      run_time=1.0)
            t.wait_until("The two-sided")
            self.play(Write(side[1]), run_time=0.9)
            t.wait_until("The test detects")
            self.play(FadeIn(side[2]), run_time=0.8)

    def outlier(self):
        self.slide("outlier", "One outlier moves one rank at most", book_section="s-rank-tests")
        a, b = np.array(NO_SCREENS), np.array(SCREENS)
        a2 = a.copy()
        a2[3] = 18.8
        t1, t2 = stats.ttest_ind(a, b), stats.ttest_ind(a2, b)
        w1 = stats.rankdata(np.r_[a, b])[:4].sum()
        w2 = stats.rankdata(np.r_[a2, b])[:4].sum()
        rows = [
            [r"$8.8$ (as measured)", f"${a.mean() - b.mean():.3f}$", f"${t1.pvalue:.3f}$", f"${int(w1)}$",
             r"$0.057$"],
            [r"$18.8$ (one typo)", f"${a2.mean() - b.mean():.3f}$", f"${t2.pvalue:.3f}$", f"${int(w2)}$",
             r"$0.057$"],
        ]
        tab = kit.table(rows, header=["Largest no-screens value", "Mean gap", "$t$-test $p$", "$W$", "rank-sum $p$"],
                        align=["l", "r", "r", "r", "r"], size=th.SIZE_SMALL, row_gap=0.34)
        line = NumberLine(x_range=[6, 19, 1], length=11.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False, tick_size=0.05)
        nums = VGroup(*[kit.math_label(str(v), size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, 0.16)
                        for v in (6, 8, 10, 12, 14, 16, 18)])
        lift = {6.5: 0.25, 6.9: 0.25, 7.0: 0.5, 7.4: 0.25}
        base = VGroup(*[Dot(line.n2p(v) + UP * lift[v], radius=0.09, color=self.colors[1]) for v in SCREENS])
        top3 = VGroup(*[Dot(line.n2p(v) + UP * 0.8, radius=0.09, color=self.color) for v in NO_SCREENS[:3]])
        mover = Dot(line.n2p(8.8) + UP * 0.8, radius=0.11, color=self.color)
        tag = kit.label("rank 8", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        tag.next_to(mover, UP, buff=0.15)
        tag.add_updater(lambda m: m.next_to(mover, UP, buff=0.15))
        picture = VGroup(line, nums, base, top3, mover, tag)
        note = kit.prose(r"The $t$-test reads magnitudes, so one wild value inflates the spread and wipes out the "
                         r"result. The rank test reads only the order, which did not change.", size=th.SIZE_SMALL,
                         color=th.INK_2, width=12.2)
        col = VGroup(picture, tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        tag.update()
        with self.narrate(
            "Ranking throws away the gaps between values and keeps only their order. "
            "For data close to normal, that costs a little sensitivity against the t-test. "
            "For data with outliers it can help a great deal. "
            "Suppose the largest no-screens value were mistyped as 18.8 instead of 8.8. "
            "The mean gap triples, yet the t-test's p-value rises from about 0.03 to about 0.24, "
            "because the outlier inflates the estimated spread. "
            "The rank-sum statistic does not move at all: 8.8 already held the top rank. "
            "A single extreme value cannot move a rank test's statistic by more than one rank."
        ) as t:
            self.play(Create(line), FadeIn(nums), FadeIn(base), FadeIn(top3), FadeIn(mover), FadeIn(tag),
                      run_time=1.0)
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      run_time=0.8)
            t.wait_until("Suppose the largest")
            self.play(mover.animate.move_to(line.n2p(18.8) + UP * 0.8), run_time=1.6)
            t.wait_until("The mean gap triples")
            self.play(FadeIn(VGroup(*tab.cells[2][:3])), run_time=0.8)
            t.wait_until("The rank-sum statistic")
            self.play(FadeIn(VGroup(*tab.cells[2][3:])), run_time=0.8)
            t.wait_until("A single extreme")
            self.play(FadeIn(note), run_time=0.8)

    def signed_rank(self):
        self.slide("signed-rank", "Paired data: the signed-rank test", book_section="s-rank-tests")
        d = np.array([1.2, -0.4, 2.1, 0.8, 1.6, -0.3])
        rk = stats.rankdata(np.abs(d)).astype(int)
        wplus = int(rk[d > 0].sum())
        sums = np.array([sum(c) for k in range(7) for c in combinations(range(1, 7), k)])
        p_one = (sums >= wplus).mean()
        steps = kit.bullets(
            [
                r"Take differences $D_i = X_i - \theta_0$ (or after minus before), and drop any zeros.",
                r"Rank the sizes $|D_i|$.",
                r"Add the ranks of the positive differences: $W^+$.",
            ],
            size=th.SIZE_SMALL,
            width=5.6,
            buff=0.3,
        )
        line = NumberLine(x_range=[-1, 2.5, 0.5], length=6.2, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False, tick_size=0.05)
        nums = VGroup(*[kit.math_label(f"{v:g}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, 0.16)
                        for v in (-1, 0, 1, 2)])
        zero = DashedLine(line.n2p(0) + DOWN * 0.05, line.n2p(0) + UP * 1.6, color=th.INK_4, stroke_width=2)
        dots, tags = VGroup(), VGroup()
        for v, r_ in zip(d, rk):
            col = self.color if v > 0 else th.BAD
            dt = Dot(line.n2p(v) + UP * (0.3 if v != -0.3 else 0.95), radius=0.11, color=col)
            dots.add(dt)
            tags.add(kit.label(str(r_), size=th.SIZE_SMALL, color=col, weight=SEMIBOLD).next_to(dt, UP, buff=0.15))
        name = kit.label("Six paired differences", size=th.SIZE_LABEL, color=th.INK_3)
        picture = VGroup(line, nums, zero, dots, tags)
        name.next_to(picture, UP, buff=0.3).align_to(picture, LEFT)
        res = kit.formula(rf"W^+ = 4 + 6 + 3 + 5 = {wplus}", size=th.SIZE_MATH_SMALL, color=self.color)
        res2 = kit.prose(rf"$P_{{H_0}}(W^+ \ge {wplus}) = 5/64 \approx {p_one:.3f}$", size=th.SIZE_SMALL,
                         color=th.INK_2, width=None)
        right = VGroup(name, picture, res, res2).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        foot = kit.prose(r"$H_0$: the distribution of $D_i$ is symmetric about zero. The null distribution of $W^+$ is "
                         r"again free of $F$.", size=th.SIZE_SMALL, color=th.INK_3, width=12.2)
        row = VGroup(steps, right).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        col = VGroup(row, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "For paired data, or one sample tested against a hypothesised centre, use the Wilcoxon signed-rank "
            "test. "
            "Take the differences, and drop any that are exactly zero. "
            "Rank their sizes, ignoring sign. "
            "Then add up the ranks that belong to positive differences. "
            "In these six differences, the positive ones hold ranks 4, 6, 3, and 5, so W plus is 18. "
            "The test asks whether the differences are symmetric about zero, and again its null distribution "
            "is free of F."
        ) as t:
            t.wait_until("Take the differences")
            self.play(FadeIn(steps[0], shift=RIGHT * 0.15), FadeIn(name), Create(line), FadeIn(nums),
                      Create(zero), FadeIn(dots), run_time=1.0)
            t.wait_until("Rank their sizes")
            self.play(FadeIn(steps[1], shift=RIGHT * 0.15),
                      LaggedStart(*[FadeIn(tags[i]) for i in np.argsort(np.abs(d))], lag_ratio=0.15), run_time=1.4)
            t.wait_until("Then add up")
            self.play(FadeIn(steps[2], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("In these six")
            self.play(Write(res), FadeIn(res2), run_time=1.2)
            t.wait_until("The test asks")
            self.play(FadeIn(foot), run_time=0.8)

    def plug_in(self):
        self.slide("plug-in", "The plug-in principle", book_section="s-the-nonparametric-bootstrap")
        x = np.sort(skewed_sample())
        ax = kit.axes([0, 6, 1], [0, 1, 0.25], width=7.0, height=3.6, x_numbers=[0, 2, 4, 6],
                      y_numbers=[0, 0.5, 1], decimals=1)
        true = ax.plot(lambda v: stats.expon.cdf(v, scale=2.0), x_range=[0, 6, 0.02], color=th.INK_4,
                       stroke_width=th.STROKE_CURVE)
        steps = VGroup()
        prev = 0.0
        xs = list(x) + [6.0]
        start = 0.0
        for i, v in enumerate(xs):
            steps.add(Line(ax.c2p(start, prev), ax.c2p(v, prev), color=self.color, stroke_width=th.STROKE_CURVE))
            if i < len(x):
                steps.add(Line(ax.c2p(v, prev), ax.c2p(v, (i + 1) / len(x)), color=self.color, stroke_width=1.5))
                prev = (i + 1) / len(x)
                start = v
        rug = VGroup(*[Line(ax.c2p(v, 0), ax.c2p(v, 0.05), color=self.color, stroke_width=3) for v in x])
        key = kit.legend([(r"F", th.INK_4), (r"\hat F_n", self.color)])
        key.move_to(ax.c2p(5.0, 0.35))
        plot = VGroup(ax, true, steps, rug, key)
        right = VGroup(
            kit.formula(r"\theta = T(F)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\hat\theta = T(\hat F_n)", size=th.SIZE_MATH_SMALL, color=self.color),
            kit.prose(r"$\hat F_n$ puts mass $1/n$ on each observed value, so sampling from it means drawing $n$ "
                      r"values from the data \textbf{with replacement}.", size=th.SIZE_SMALL, color=th.INK_2,
                      width=4.8),
            kit.formula(r"X_1^*,\dots,X_n^* \ \to\ \hat\theta^* = T(\hat F_n^*)", size=th.SIZE_MATH_SMALL - 2),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The plug-in principle underlies every bootstrap calculation. "
            "A parameter is some functional of the population distribution: θ equals T of F. "
            "The mean, the median, and a correlation are all of this form. "
            "F is unknown, so substitute the empirical distribution function, which you can compute exactly. "
            "Here it is for twelve observations, a staircase climbing by one twelfth at each data point, next to "
            "the true F it estimates. "
            "Sampling from F hat means drawing n values from the data with replacement. "
            "Recompute the statistic on each such resample, and you have a whole distribution built from nothing "
            "but the original sample."
        ) as t:
            self.play(Create(ax), Create(true), FadeIn(key[0]), run_time=1.0)
            t.wait_until("A parameter is")
            self.play(Write(right[0]), run_time=0.8)
            t.wait_until("F is unknown")
            self.play(Write(right[1]), run_time=0.8)
            t.wait_until("Here it is")
            self.play(FadeIn(rug), run_time=0.5)
            self.play(Create(steps), FadeIn(key[1]), run_time=2.0)
            t.wait_until("Sampling from F hat")
            self.play(FadeIn(right[2]), run_time=0.8)
            t.wait_until("Recompute the statistic")
            self.play(FadeIn(right[3]), run_time=0.8)

    def intervals(self):
        self.slide("intervals", "Three outputs from one bootstrap", book_section="s-the-nonparametric-bootstrap")
        x = skewed_sample()
        theta = x.mean()
        bm = boot_means(x, 2442, 4000)
        se = bm.std(ddof=1)
        lo, hi = np.quantile(bm, [0.025, 0.975])
        ax = kit.axes([0.3, 3.3, 0.5], [0, 1.2, 0.25], width=6.4, height=3.4, show_y_axis=False,
                      x_numbers=[0.5, 1, 1.5, 2, 2.5, 3], decimals=1)
        edges = np.arange(0.3, 3.31, 0.1)
        counts, _ = np.histogram(bm, bins=edges)
        hist = kit.bars(ax, edges, counts / (len(bm) * 0.1), color=self.color, fill_opacity=0.3)
        xl = kit.math_label(r"\hat\theta^* \text{, the resampled mean}", size=th.SIZE_LABEL)
        xl.next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        centre = kit.vline(ax, theta, 1.1, color=th.INK)
        c_tag = kit.math_label(rf"\hat\theta = {theta:.2f}", size=th.SIZE_LABEL, color=th.INK)
        c_tag.next_to(centre, UP, buff=0.08)

        def bracket(a, b, y, color):
            return VGroup(Line(ax.c2p(a, y), ax.c2p(b, y), color=color, stroke_width=5),
                          Line(ax.c2p(a, y - 0.05), ax.c2p(a, y + 0.05), color=color, stroke_width=5),
                          Line(ax.c2p(b, y - 0.05), ax.c2p(b, y + 0.05), color=color, stroke_width=5))

        perc = bracket(lo, hi, -0.3, self.color)
        basic = bracket(2 * theta - hi, 2 * theta - lo, -0.48, self.colors[1])
        q_lo = kit.vline(ax, lo, 0.7, color=self.color)
        q_hi = kit.vline(ax, hi, 0.7, color=self.color)
        plot = VGroup(ax, hist, xl, centre, c_tag, q_lo, q_hi)
        rows = VGroup(
            VGroup(kit.label("Standard error", size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD),
                   kit.prose(rf"s.d.\ of the $\hat\theta^*_b$: ${se:.2f}$", size=th.SIZE_SMALL, color=th.INK_2,
                             width=None)).arrange(DOWN, buff=0.12, aligned_edge=LEFT),
            VGroup(kit.label("Percentile interval", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD),
                   kit.prose(rf"$(\hat\theta^*_{{(\alpha/2)}},\ \hat\theta^*_{{(1-\alpha/2)}}) = ({lo:.2f}, {hi:.2f})$",
                             size=th.SIZE_SMALL, color=self.color, width=None)).arrange(DOWN, buff=0.12,
                                                                                         aligned_edge=LEFT),
            VGroup(kit.label("Basic interval", size=th.SIZE_LABEL, color=self.colors[1], weight=SEMIBOLD),
                   kit.prose(rf"$(2\hat\theta - \hat\theta^*_{{(1-\alpha/2)}},\ 2\hat\theta - "
                             rf"\hat\theta^*_{{(\alpha/2)}})$", size=th.SIZE_SMALL, color=self.colors[1], width=None),
                   kit.prose(rf"$= ({2 * theta - hi:.2f}, {2 * theta - lo:.2f})$", size=th.SIZE_SMALL,
                             color=self.colors[1], width=None)).arrange(DOWN, buff=0.12, aligned_edge=LEFT),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        note = kit.prose(r"The reflection corrects for a bootstrap distribution skewed relative to that of "
                         r"$\hat\theta - \theta$.", size=th.SIZE_SMALL, color=th.INK_3, width=5.6)
        group = VGroup(plot, perc, basic)
        right = VGroup(rows, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        col = VGroup(group, right).arrange(RIGHT, buff=0.6)
        self.place(col)
        with self.narrate(
            "Take the twelve skewed observations, whose mean is 1.65, and draw four thousand resamples. "
            "The resampled means form this histogram. "
            "Three quantities come out of it. "
            "The bootstrap standard error is the standard deviation of the replicates, about 0.4. "
            "The percentile interval takes the 2.5 and 97.5 percent points of the replicates directly. "
            "The basic interval reflects those points through θ hat, so it leans the other way. "
            "That reflection corrects for a bootstrap distribution that is skewed relative to the true sampling "
            "distribution of θ hat minus θ."
        ) as t:
            self.play(Create(ax), FadeIn(xl), run_time=0.8)
            t.wait_until("The resampled means")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.02), Create(centre),
                      FadeIn(c_tag), run_time=1.6)
            t.wait_until("The bootstrap standard error")
            self.play(FadeIn(rows[0]), run_time=0.7)
            t.wait_until("The percentile interval")
            self.play(Create(q_lo), Create(q_hi), FadeIn(perc), FadeIn(rows[1]), run_time=1.0)
            t.wait_until("The basic interval")
            self.play(TransformFromCopy(perc, basic), FadeIn(rows[2]), run_time=1.2)
            t.wait_until("That reflection")
            self.play(FadeIn(note), run_time=0.7)

    def maximum(self):
        self.slide("maximum", "Where the bootstrap fails: the maximum", book_section="s-where-the-bootstrap-fails")
        n = 50
        r = kit.rng(2412)
        x = r.uniform(0, 1, n)
        mx = x.max()
        bmax = x[r.integers(0, n, (4000, n))].max(1)
        z = n * (mx - bmax)
        atom = np.mean(z == 0)
        ax = kit.axes([0, 5, 1], [0, 1, 0.25], width=7.4, height=3.6, x_numbers=[0, 1, 2, 3, 4, 5],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label="z")
        # Distribution functions, since the bootstrap law is discrete and the limit is continuous.
        zs = np.sort(z)
        pts = [ax.c2p(0, 0), ax.c2p(0, atom)]
        level = atom
        for v in np.unique(zs[zs > 0]):
            if v > 5:
                break
            pts += [ax.c2p(v, level)]
            level = np.mean(zs <= v)
            pts += [ax.c2p(v, level)]
        pts += [ax.c2p(5, level)]
        hist = VMobject(color=self.colors[1], stroke_width=th.STROKE_CURVE).set_points_as_corners(pts)
        spike = Line(ax.c2p(0, 0), ax.c2p(0, atom), color=th.BAD, stroke_width=8)
        s_tag = kit.math_label(rf"\text{{jump of }} {atom:.2f} \text{{ at }} 0", size=th.SIZE_LABEL, color=th.BAD)
        s_tag.move_to(ax.c2p(3.3, 0.42))
        s_arrow = Arrow(s_tag.get_left(), ax.c2p(0.04, atom), buff=0.12, color=th.BAD, stroke_width=2.5,
                        max_tip_length_to_length_ratio=0.06)
        s_tag = VGroup(s_tag, s_arrow)
        exp = VGroup()
        exp.curve = ax.plot(lambda v: 1 - np.exp(-v), x_range=[0, 5, 0.02], color=self.color,
                            stroke_width=th.STROKE_CURVE)
        exp.add(exp.curve)
        key = kit.legend([(r"\text{bootstrap: } P^*(n(X_{(n)} - X^*_{(n)}) \le z)", self.colors[1]),
                          (r"\text{true limit: } 1 - e^{-z}", self.color)])
        key.next_to(ax.c2p(5, 0.05), UL, buff=0.1)
        plot = VGroup(ax, hist, spike, exp, s_tag, key)
        side = VGroup(
            kit.prose(r"$X_i$ i.i.d.\ Uniform$(0,\theta)$, $\hat\theta = X_{(n)}$; here $\theta = 1$, $n = 50$.",
                      size=th.SIZE_SMALL, width=4.6),
            kit.formula(r"P(X^*_{(n)} = X_{(n)}) = 1 - \left(1 - \tfrac1n\right)^n", size=th.SIZE_MATH_SMALL - 2),
            kit.formula(r"\to 1 - e^{-1} \approx 0.632", size=th.SIZE_MATH_SMALL - 2, color=th.BAD),
            kit.prose(r"Not sampling noise: no number of resamples removes the atom.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=4.6),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The plug-in principle works when the statistic responds smoothly to small changes in the data. "
            "The maximum does not. "
            "Sample 50 values from a uniform distribution on zero to θ, and estimate θ by the sample maximum. "
            "A resample misses the largest value with probability one minus 1 over n, to the power n. "
            "So with probability tending to one minus 1 over e, about 0.632, the resample maximum equals the "
            "original exactly. "
            "That puts an atom at zero in the bootstrap distribution: its distribution function jumps straight to "
            "about 0.62. "
            "The true sampling distribution is a smooth exponential, with no atom. "
            "The bootstrap is wrong in the limit, not merely noisy."
        ) as t:
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("A resample misses")
            self.play(Write(side[1]), run_time=1.2)
            t.wait_until("So with probability")
            self.play(Write(side[2]), run_time=1.0)
            t.wait_until("That puts an atom")
            self.play(Create(ax), run_time=0.6)
            self.play(Create(spike), FadeIn(s_tag), run_time=0.8)
            self.play(Create(hist), FadeIn(key[0]), run_time=1.2)
            t.wait_until("The true sampling")
            self.play(Create(exp.curve), FadeIn(key[1]), run_time=1.0)
            t.wait_until("The bootstrap is wrong")
            self.play(FadeIn(side[3]), run_time=0.7)

    def how_many(self):
        self.slide("how-many", "More resamples buy precision, not data", book_section="s-how-many-resamples")
        x = skewed_sample()
        ends = {}
        for b in (200, 10000):
            ends[b] = np.array([np.quantile(boot_means(x, 2450 + k, b), 0.975) for k in range(20)])
        ax = kit.axes([2.3, 2.7, 0.05], [0, 2, 1], width=9.0, height=2.0, show_y_axis=False,
                      x_numbers=[2.3, 2.4, 2.5, 2.6, 2.7], decimals=1)
        rows = VGroup()
        names = VGroup()
        for j, (b, y) in enumerate([(200, 1.45), (10000, 0.5)]):
            col = self.colors[1] if j == 0 else self.color
            rows.add(VGroup(*[Dot(ax.c2p(v, y), radius=0.08, color=col, fill_opacity=0.75) for v in ends[b]]))
            names.add(kit.math_label(rf"B = {b:,}".replace(",", "{,}"), size=th.SIZE_LABEL, color=col)
                      .next_to(ax.c2p(2.3, y), LEFT, buff=0.3))
        xl = kit.prose(r"Upper 97.5\% point of the bootstrap distribution, 20 reruns each", size=th.SIZE_LABEL,
                       color=th.INK_3, width=None).next_to(ax, DOWN, buff=0.15)
        plot = VGroup(ax, rows, names, xl)
        sd = {b: ends[b].std(ddof=1) for b in ends}
        f = kit.formula(r"\text{Monte Carlo error} \propto \frac{1}{\sqrt B}", size=th.SIZE_MATH_SMALL)
        facts = kit.prose(rf"Spread of the endpoint: ${sd[200]:.3f}$ at $B = 200$, ${sd[10000]:.3f}$ at "
                          rf"$B = 10{{,}}000$. The interval itself does not narrow: only $n$ can do that.",
                          size=th.SIZE_SMALL, color=th.INK_2, width=11.0)
        col = VGroup(plot, f, facts).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "B, the number of resamples, is a computational choice, not a statistical one. "
            "Rerun the same bootstrap twenty times with 200 resamples, and the upper end of the percentile "
            "interval wanders. "
            "With ten thousand resamples the reruns agree closely. "
            "The Monte Carlo error shrinks like one over root B, the same square-root law as any other average. "
            "A few hundred resamples show the shape; a stable interval needs several thousand. "
            "Raising B costs computer time and nothing else. "
            "It does not narrow the interval the way more data would."
        ) as t:
            self.play(Create(ax), FadeIn(xl), run_time=0.8)
            t.wait_until("Rerun the same")
            self.play(FadeIn(names[0]), LaggedStart(*[FadeIn(d, scale=0.5) for d in rows[0]], lag_ratio=0.08),
                      run_time=1.8)
            t.wait_until("With ten thousand")
            self.play(FadeIn(names[1]), LaggedStart(*[FadeIn(d, scale=0.5) for d in rows[1]], lag_ratio=0.08),
                      run_time=1.8)
            t.wait_until("The Monte Carlo error")
            self.play(Write(f), run_time=1.0)
            t.wait_until("Raising B")
            self.play(FadeIn(facts), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Exchangeability under the sharp null.} Equal means with unequal variances is not "
                r"enough: the Behrens-Fisher problem.",
                r"\textbf{Independent observations, for the bootstrap.} Time series and clusters need a block "
                r"bootstrap.",
                r"\textbf{A smooth statistic, for the bootstrap.} Check extremes and kinks first.",
                r"\textbf{A continuous $F$, for rank tests.} Ties need a correction to the variance.",
                r"\textbf{Enough resamples} to estimate the tail you care about.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Each method rests on an assumption. "
            "A permutation test needs exchangeability under the sharp null, not only equal means. "
            "Two groups with equal means but different variances break it, and the true error rate can exceed "
            "the nominal one. "
            "The bootstrap assumes independent observations. "
            "Resampling single points from a time series destroys its dependence, and a block bootstrap is the "
            "repair. "
            "The bootstrap also needs a smooth statistic, as the maximum showed. "
            "Rank tests assume a continuous distribution, so ties need a correction. "
            "And every method needs enough resamples to estimate the tail you care about."
        ) as t:
            for i, cue in enumerate(["A permutation test needs", "The bootstrap assumes", "The bootstrap also",
                                     "Rank tests assume", "And every method"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "A worked example: five reaction times", book_section="s-a-worked-example")
        rng = np.random.default_rng(0)  # the tier's own code, seed 0
        bm = np.empty(10000)
        for b in range(10000):
            bm[b] = np.median(rng.choice(REACTION, size=5, replace=True))
        se = bm.std(ddof=1)
        lo, hi = np.percentile(bm, [2.5, 97.5])
        vals = np.sort(REACTION)
        shares = [np.mean(np.isclose(bm, v)) for v in vals]
        ax = kit.axes([0.36, 0.61, 0.01], [0, 0.4, 0.1], width=6.6, height=3.8, y_numbers=[0, 0.1, 0.2, 0.3, 0.4],
                      decimals=1)
        ticks = VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, 0.16)
                         for v in vals])
        bars = VGroup()
        for v, s in zip(vals, shares):
            col = th.BAD if v in (vals[0], vals[-1]) else self.color
            rect = Rectangle(width=ax.x_axis.get_unit_size() * 0.018, height=s * ax.y_axis.get_unit_size(),
                             fill_color=col, fill_opacity=0.4, stroke_color=col, stroke_width=2)
            rect.move_to(ax.c2p(v, 0), aligned_edge=DOWN)
            bars.add(rect)
        tags = VGroup(*[kit.math_label(f"{shares[i]:.3f}", size=th.SIZE_LABEL - 2, color=th.BAD)
                        .next_to(bars[i], UP, buff=0.1) for i in (0, 4)])
        xl = kit.label("Resampled median (s)", size=th.SIZE_LABEL, color=th.INK_3).next_to(ticks, DOWN, buff=0.15)
        plot = VGroup(ax, ticks, bars, tags, xl)
        side = VGroup(
            kit.prose(r"Data: $0.42, 0.51, 0.39, 0.58, 0.47$ s. $B = 10{,}000$.", size=th.SIZE_SMALL, width=5.0),
            kit.formula(rf"\operatorname{{SE}}_{{\text{{boot}}}} \approx {se:.3f}", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"95\%\ \text{{percentile: }} ({lo:.2f},\ {hi:.2f})", size=th.SIZE_MATH_SMALL,
                        color=self.color),
            kit.prose(r"Each extreme is the median about 6\% of the time, more than 2.5\%, so the interval runs end "
                      r"to end.", size=th.SIZE_SMALL, color=th.INK_2, width=5.0),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Here is the worked example. "
            "Five reaction times, and you want a standard error and an interval for their median. "
            "Draw ten thousand resamples and take the median of each. "
            "The bootstrap standard error comes out at roughly 0.05 seconds. "
            "The 95 percent percentile interval runs from 0.39 to 0.58, the smallest and largest observations. "
            "That is because a median of five resampled values can only be one of the five data points, "
            "and each extreme one turns up as the median about 6 percent of the time. "
            "With only five measurements, that width is an honest picture of how little the data pin down the "
            "median."
        ) as t:
            self.play(FadeIn(side[0]), Create(ax), FadeIn(ticks), FadeIn(xl), run_time=1.0)
            t.wait_until("Draw ten thousand")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.15), run_time=1.4)
            t.wait_until("The bootstrap standard error")
            self.play(Write(side[1]), run_time=0.9)
            t.wait_until("The 95 percent")
            self.play(Write(side[2]), run_time=1.0)
            t.wait_until("That is because")
            self.play(FadeIn(tags), FadeIn(side[3]), run_time=0.9)
