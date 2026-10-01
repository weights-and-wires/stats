"""Chapter 22, school tier: one-way analysis of variance, and multiple regression.

Teaches from content/chapters/22-the-linear-model/school.md. Numbers
(checked with numpy/scipy): heights A = 10, 12, 11, 13; B = 14, 16, 15, 15;
C = 9, 11, 10, 8 cm. Group means 11.5, 15, 9.5; grand mean 144/12 = 12.
SSB = 4(0.25) + 4(9) + 4(6.25) = 1 + 36 + 25 = 62. Deviations in A are
-1.5, 0.5, -0.5, 1.5 (squares 2.25, 0.25, 0.25, 2.25, sum 5); in B -1, 1,
0, 0 (sum 2); in C -0.5, 1.5, 0.5, -1.5 (sum 5); SSW = 12; SST = 74.
df 2 and 9; MS 31.00 and 1.33; F = 31/1.333 = 23.25. The 5% critical value
of F(2, 9) is 4.2565, so about 4.26. Pairwise tests: 3 for 3 groups, 45 for
10 groups (10 choose 2). Coefficient reading from the chapter: 0.5 per year
times 10 years = 5 points.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

GROUPS = {
    "A": [10, 12, 11, 13],
    "B": [14, 16, 15, 15],
    "C": [9, 11, 10, 8],
}
NAMES = list(GROUPS)
MEANS = {g: float(np.mean(v)) for g, v in GROUPS.items()}
GRAND = float(np.mean([x for v in GROUPS.values() for x in v]))
SSB = sum(4 * (MEANS[g] - GRAND) ** 2 for g in NAMES)
SSW = sum(sum((x - MEANS[g]) ** 2 for x in GROUPS[g]) for g in NAMES)
F_STAT = (SSB / 2) / (SSW / 9)
F_CRIT = float(stats.f.ppf(0.95, 2, 9))
JITTER = [-0.15, -0.05, 0.05, 0.15]


def dot_plot(colors, width=6.0, height=4.4, with_means=True):
    """Heights by fertiliser: axes, dots, group names, and mean bars.

    Everything is built at the axes' current position, so the caller must
    group the returned parts with the axes before placing them.
    """
    ax = kit.axes([0.4, 3.6, 1], [6, 18, 2], width=width, height=height, y_numbers=[6, 8, 10, 12, 14, 16, 18],
                  y_label=r"\text{height (cm)}")
    ax.x_axis.ticks.set_opacity(0)
    dots, names, bars = {}, VGroup(), {}
    for i, g in enumerate(NAMES):
        x0 = i + 1
        dots[g] = VGroup(*[Dot(ax.c2p(x0 + j, v), radius=0.075, color=colors[i]) for j, v in zip(JITTER, GROUPS[g])])
        name = kit.label(f"Fertiliser {g}", size=th.SIZE_LABEL - 2, color=th.INK_3)
        name.next_to(ax.c2p(x0, 6), DOWN, buff=0.2)
        names.add(name)
        bars[g] = Line(ax.c2p(x0 - 0.3, MEANS[g]), ax.c2p(x0 + 0.3, MEANS[g]), color=colors[i], stroke_width=5)
    return ax, dots, names, bars


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "The linear model. How do you fit and test a relationship with many inputs at once?"
            )
        )
        self.gardener()
        self.weights()
        self.one_test()
        self.two_sources()
        self.conditions()
        self.formulas()
        self.worked_between()
        self.worked_within()
        self.worked_table()
        self.mistakes()
        self.closing_slide(
            [
                r"Multiple regression fits one weight per input, each read with the others held fixed.",
                r"A category enters as indicator columns of 1s and 0s.",
                r"ANOVA tests $H_0: \mu_A = \mu_B = \mu_C$ with one $F$ test.",
                r"$F$ compares between-group to within-group variation.",
            ],
            narration=(
                "Here is what to keep. A multiple regression fits one weight per input, with the others held "
                "fixed. "
                "A category enters as columns of ones and zeros. "
                "One-way ANOVA tests the group means with one F: between-group variation over within-group "
                "variation. "
                "Next: a response that is a count, or a yes or a no."
            ),
            stepping_up=(
                "The undergraduate lecture writes everything as one matrix equation and shows that ANOVA is "
                "regression on indicator columns."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def gardener(self):
        self.slide("three-fertilisers", "Three fertilisers, four plants each", book_section="s-the-idea")
        ax, dots, names, bars = dot_plot(self.colors[:3])
        mean_tags = VGroup(*[
            kit.math_label(rf"\bar x_{g} = {MEANS[g]:g}", size=th.SIZE_LABEL, color=self.colors[i])
            .next_to(dots[g], UP, buff=0.25)
            for i, g in enumerate(NAMES)
        ])
        plot = VGroup(ax, names, *dots.values(), *bars.values(), mean_tags)
        ask = kit.prose(r"Is the gap between the averages a real effect of the fertiliser, or the ordinary "
                        r"variation between any four plants?", size=th.SIZE_BODY, width=5.2)
        note = kit.prose(r"Plants given the same fertiliser still differ.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=5.2)
        side = VGroup(ask, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "A gardener wants to know whether three fertilisers make a real difference to how tall tomato "
            "plants grow. "
            "She gives each fertiliser to four plants. "
            "Even plants on the same fertiliser come out at different heights. "
            "The three groups have different averages: 11.5 centimetres, 15, and 9.5. "
            "Is that gap a real effect of the fertiliser, or the ordinary variation you would see between any "
            "four plants?"
        ) as t:
            self.play(Create(ax), FadeIn(names), run_time=1.0)
            t.wait_until("She gives each")
            for g in NAMES:
                self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots[g]], lag_ratio=0.2), run_time=0.8)
            t.wait_until("Even plants")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("The three groups")
            self.play(*[Create(bars[g]) for g in NAMES], FadeIn(mean_tags), run_time=1.2)
            t.wait_until("Is that gap")
            self.play(FadeIn(ask, shift=UP * 0.1), run_time=0.8)

    def weights(self):
        self.slide("one-weight-per-input", "One weight per input", book_section="s-the-idea")
        eq = kit.formula(r"\hat y = b_0 + b_1 x_1 + b_2 x_2 + \dots + b_p x_p")
        read = kit.prose(r"$b_k$: the change in $\hat y$ for a one-unit change in $x_k$, with every other input "
                         r"held fixed.", size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        rows = [
            ["$10$", "A", "$1$", "$0$", "$0$"],
            ["$12$", "A", "$1$", "$0$", "$0$"],
            ["$14$", "B", "$0$", "$1$", "$0$"],
            ["$16$", "B", "$0$", "$1$", "$0$"],
            ["$9$", "C", "$0$", "$0$", "$1$"],
        ]
        tab = kit.table(rows, header=["Height", "Fertiliser", "is A", "is B", "is C"], align="c",
                        size=th.SIZE_SMALL, row_gap=0.2, col_gap=0.7)
        cols = [VGroup(*[tab.cells[r][c] for r in range(len(rows) + 1)]) for c in range(5)]
        ind_band = Rectangle(width=cols[4].get_right()[0] - cols[2].get_left()[0] + 0.4,
                             height=tab.rules.height + 0.1, fill_color=th.tint(self.color, 0.12), fill_opacity=1,
                             stroke_width=0).move_to(VGroup(cols[2], cols[4]).get_center()).set_z_index(-2)
        ind_band.match_y(tab.rules)
        tab_group = VGroup(ind_band, tab)
        cap = kit.prose(r"A category becomes \textbf{indicator variables}: one column of 1s and 0s per category.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=5.0)
        lower = VGroup(tab_group, cap).arrange(RIGHT, buff=0.6)
        col = VGroup(eq, read, lower).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "A multiple regression finds one weight per input. "
            "Each weight is the change in the prediction when its input rises by one and the others stay fixed. "
            "A category, such as which fertiliser a plant received, joins in as indicator variables. "
            "There is one column per fertiliser, a 1 where it applies and a 0 elsewhere. "
            "Comparing three groups is then three weights in one regression."
        ) as t:
            self.play(Write(eq), run_time=1.4)
            t.wait_until("Each weight is")
            self.play(FadeIn(read), run_time=0.8)
            t.wait_until("A category, such")
            self.play(FadeIn(tab.rules), FadeIn(cols[0]), FadeIn(cols[1]), run_time=0.9)
            t.wait_until("There is one column")
            self.play(FadeIn(ind_band), LaggedStart(*[FadeIn(c, shift=DOWN * 0.1) for c in cols[2:]],
                                                    lag_ratio=0.35), run_time=1.5)
            t.wait_until("Comparing three groups")
            self.play(FadeIn(cap), run_time=0.8)

    def one_test(self):
        self.slide("one-test", "One test instead of many", book_section="s-the-idea")
        hyp = kit.formula(r"H_0: \mu_A = \mu_B = \mu_C", r"\qquad", r"H_1: \text{at least one mean differs}",
                          size=th.SIZE_MATH_SMALL)

        def network(k, radius):
            angles = [PI / 2 + TAU * i / k for i in range(k)]
            pts = [radius * np.array([np.cos(a), np.sin(a), 0]) for a in angles]
            nodes = VGroup(*[Dot(p, radius=0.09, color=self.color) for p in pts])
            edges = VGroup(*[Line(pts[i], pts[j], color=th.INK_4, stroke_width=1.6)
                             for i in range(k) for j in range(i + 1, k)])
            return VGroup(edges, nodes)

        three = network(3, 1.0)
        ten = network(10, 1.45)
        cap3 = kit.prose(r"3 groups: 3 pairwise tests", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        cap10 = kit.prose(r"10 groups: 45 pairwise tests", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        left = VGroup(three, cap3).arrange(DOWN, buff=0.4)
        right = VGroup(ten, cap10).arrange(DOWN, buff=0.4)
        pics = VGroup(left, right).arrange(RIGHT, buff=2.0, aligned_edge=DOWN)
        anova = kit.callout("definition", r"\textbf{One-way ANOVA} answers the question with a single test, by "
                            r"comparing two sources of variation at once.", self.tier, width=11.0,
                            size=th.SIZE_SMALL)
        col = VGroup(hyp, pics, anova).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "The hypothesis is that all three fertilisers give the same average height. "
            "A two-sample test compares one pair of groups at a time. "
            "Three groups need three separate tests. "
            "Ten groups need forty-five, and each one carries its own chance of a false alarm. "
            "One-way analysis of variance, or ANOVA, answers the question with a single test."
        ) as t:
            self.play(Write(hyp), run_time=1.4)
            t.wait_until("Three groups")
            self.play(FadeIn(three[1]), run_time=0.4)
            self.play(LaggedStart(*[Create(e) for e in three[0]], lag_ratio=0.3), FadeIn(cap3), run_time=1.0)
            t.wait_until("Ten groups")
            self.play(FadeIn(ten[1]), run_time=0.4)
            self.play(LaggedStart(*[Create(e) for e in ten[0]], lag_ratio=0.05), FadeIn(cap10), run_time=2.2)
            t.wait_until("One-way analysis")
            self.play(FadeIn(anova, shift=UP * 0.1), run_time=0.8)

    def two_sources(self):
        self.slide("two-sources", "Between the groups, and within them", book_section="s-the-idea")
        ax, dots, names, bars = dot_plot([self.colors[0]] * 3, width=6.6, height=4.4)
        grand = DashedLine(ax.c2p(0.5, GRAND), ax.c2p(3.5, GRAND), color=th.INK_3, stroke_width=2.5)
        grand_tag = kit.math_label(r"\bar x = 12", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            ax.c2p(3.5, GRAND), RIGHT, buff=0.1)
        between = VGroup(*[
            Arrow(ax.c2p(i + 1.42, GRAND), ax.c2p(i + 1.42, MEANS[g]), buff=0, color=self.color, stroke_width=5,
                  max_tip_length_to_length_ratio=0.25, max_stroke_width_to_length_ratio=20)
            for i, g in enumerate(NAMES)
        ])
        within = VGroup(*[
            Line(ax.c2p(i + 1 + j, v), ax.c2p(i + 1 + j, MEANS[g]), color=self.colors[1], stroke_width=3)
            for i, g in enumerate(NAMES) for j, v in zip(JITTER, GROUPS[g]) if v != MEANS[g]
        ])
        plot = VGroup(ax, names, *dots.values(), *bars.values(), grand, grand_tag, between, within)
        b_text = kit.prose(r"\textbf{Between groups}: how far each group mean sits from the grand mean.",
                           size=th.SIZE_SMALL, color=self.color, width=4.6)
        w_text = kit.prose(r"\textbf{Within groups}: how far each plant sits from its own group mean. This "
                           r"noise is there whatever the fertiliser does.", size=th.SIZE_SMALL,
                           color=self.colors[1], width=4.6)
        verdict = kit.prose(r"Between large next to within: evidence the fertilisers differ.", size=th.SIZE_SMALL,
                            color=th.INK, width=4.6)
        side = VGroup(b_text, w_text, verdict).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "ANOVA compares two sources of variation. "
            "First, find the grand mean of all twelve plants: 12 centimetres. "
            "Between-group variation is how far each group's mean sits from that grand mean. "
            "Within-group variation is how far each plant sits from its own group's mean. "
            "If between-group variation is large next to within-group variation, the fertilisers differ by more "
            "than plant-to-plant noise."
        ) as t:
            self.play(Create(ax), FadeIn(names), *[FadeIn(d) for d in dots.values()],
                      *[FadeIn(b) for b in bars.values()], run_time=1.0)
            t.wait_until("First, find")
            self.play(Create(grand), FadeIn(grand_tag), run_time=0.9)
            t.wait_until("Between-group variation")
            self.play(LaggedStart(*[GrowArrow(a) for a in between], lag_ratio=0.3), FadeIn(b_text), run_time=1.4)
            t.wait_until("Within-group variation")
            self.play(LaggedStart(*[Create(s) for s in within], lag_ratio=0.08), FadeIn(w_text), run_time=1.6)
            t.wait_until("If between-group")
            self.play(FadeIn(verdict), run_time=0.8)

    def conditions(self):
        self.slide("conditions", "Three conditions behind the test", book_section="s-the-idea")
        sd = float(np.sqrt(SSW / 9))
        ax = kit.axes([5, 20, 1], [0, 0.42, 0.1], width=7.4, height=3.0, show_y_axis=False,
                      x_numbers=[6, 8, 10, 12, 14, 16, 18], x_label=r"\text{height (cm)}")
        curves = VGroup(*[
            kit.density(ax, lambda x, m=MEANS[g]: stats.norm.pdf(x, m, sd), color=self.colors[i], fill_opacity=0.12)
            for i, g in enumerate(NAMES)
        ])
        tags = VGroup(*[
            kit.label(g, size=th.SIZE_LABEL, color=self.colors[i], weight=SEMIBOLD).move_to(
                ax.c2p(MEANS[g], 0.36))
            for i, g in enumerate(NAMES)
        ])
        spreads = VGroup(*[
            DoubleArrow(ax.c2p(MEANS[g] - sd, 0.06), ax.c2p(MEANS[g] + sd, 0.06), buff=0, color=self.colors[i],
                        stroke_width=2.5, tip_length=0.12)
            for i, g in enumerate(NAMES)
        ])
        plot = VGroup(ax, curves, tags, spreads)
        items = kit.bullets(
            [
                r"The plants within each group are measured \textbf{independently}.",
                r"Heights within each group are roughly \textbf{normal}.",
                r"The \textbf{spread} is roughly the same in every group, so the within-group noise is one "
                r"number, not three.",
            ],
            size=th.SIZE_SMALL,
            width=11.5,
        )
        col = VGroup(plot, items).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The test relies on three conditions. "
            "First, the plants within each group are measured independently of one another. "
            "Second, the heights within each group are roughly normal. "
            "Third, the spread of heights is roughly the same in every group. "
            "Then the within-group noise is one number, not three different ones."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("First, the plants")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Second, the heights")
            self.play(LaggedStart(*[FadeIn(c) for c in curves], lag_ratio=0.3), FadeIn(tags),
                      FadeIn(items[1], shift=RIGHT * 0.15), run_time=1.4)
            t.wait_until("Third, the spread")
            self.play(LaggedStart(*[GrowFromCenter(s) for s in spreads], lag_ratio=0.3),
                      FadeIn(items[2], shift=RIGHT * 0.15), run_time=1.4)

    def formulas(self):
        self.slide("formulas", "Two sums of squares and their ratio", book_section="s-the-formulas-you-need")
        key = VGroup(
            kit.prose(r"$k$ groups, $n_j$ observations in group $j$, $N$ in all.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=None),
            kit.formula(r"\bar x_j = \frac{1}{n_j}\sum_{i} x_{ij}, \qquad \bar x = \frac{1}{N}\sum_{j}\sum_{i} x_{ij}",
                        size=th.SIZE_MATH_SMALL - 4, color=th.INK_3),
        ).arrange(DOWN, buff=0.25)
        ssb = kit.formula(r"\text{SSB} = \sum_{j=1}^{k} n_j(\bar x_j - \bar x)^2", size=th.SIZE_MATH_SMALL,
                          color=self.color)
        ssw = kit.formula(r"\text{SSW} = \sum_{j=1}^{k}\sum_{i=1}^{n_j} (x_{ij} - \bar x_j)^2",
                          size=th.SIZE_MATH_SMALL, color=self.colors[1])
        pair = VGroup(ssb, ssw).arrange(RIGHT, buff=1.0)
        f = kit.formula(r"F", r"=", r"\frac{\text{SSB}/(k-1)}{\text{SSW}/(N-k)}")
        read = kit.prose(r"A large $F$ is evidence against $H_0$. How large is read from an $F$ table with "
                         r"$(k-1,\ N-k)$ degrees of freedom.", size=th.SIZE_SMALL, color=th.INK_2, width=11.0)
        col = VGroup(key, pair, f, read).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Write k for the number of groups, n j for the size of group j, and N for the total. "
            "Between groups, weight each mean's squared gap from the grand mean by the group size. "
            "Within groups, add each plant's squared gap from its own mean. "
            "Divide each by its degrees of freedom, k minus 1 and N minus k, and the ratio is F. "
            "A large F is evidence against the null hypothesis."
        ) as t:
            t.wait_until("Write k")
            self.play(FadeIn(key), run_time=0.8)
            t.wait_until("Between groups")
            self.play(Write(ssb), run_time=1.2)
            t.wait_until("Within groups")
            self.play(Write(ssw), run_time=1.2)
            t.wait_until("Divide each")
            self.play(Write(f), run_time=1.4)
            t.wait_until("A large F")
            self.play(FadeIn(read), run_time=0.8)

    def worked_between(self):
        self.slide("worked-between", "Worked example: the between-group sum", book_section="s-a-worked-example")
        ax, dots, names, bars = dot_plot([self.colors[0]] * 3, width=5.6, height=4.2)
        grand = DashedLine(ax.c2p(0.5, GRAND), ax.c2p(3.5, GRAND), color=th.INK_3, stroke_width=2.5)
        gaps = VGroup()
        gap_tags = VGroup()
        for i, g in enumerate(NAMES):
            gap = Line(ax.c2p(i + 1.38, GRAND), ax.c2p(i + 1.38, MEANS[g]), color=self.color, stroke_width=6)
            gaps.add(gap)
            d = MEANS[g] - GRAND
            tag = kit.math_label(f"{d:+g}", size=th.SIZE_LABEL, color=self.color).next_to(gap, RIGHT, buff=0.08)
            gap_tags.add(tag)
        plot = VGroup(ax, names, *dots.values(), *bars.values(), grand, gaps, gap_tags)
        d = kit.Derivation(
            [
                r"\bar x_A = \tfrac{46}{4} = 11.5,\ \ \bar x_B = \tfrac{60}{4} = 15,\ \ \bar x_C = \tfrac{38}{4} = 9.5",
                r"\bar x = \tfrac{144}{12} = 12",
                r"\text{SSB} &= 4(11.5-12)^2 + 4(15-12)^2 + 4(9.5-12)^2",
                r"&= 1 + 36 + 25 = 62",
            ],
            size=th.SIZE_MATH_SMALL - 4,
            buff=0.4,
        )
        row = VGroup(plot, d).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Now the gardener's numbers. "
            "Group A averages 11.5, B averages 15, and C averages 9.5. "
            "All twelve plants together average 12. "
            "The gaps from that line are minus 0.5, plus 3, and minus 2.5. "
            "Square each gap, multiply by 4, and add. "
            "That gives 1, plus 36, plus 25: a between-group sum of squares of 62."
        ) as t:
            self.play(Create(ax), FadeIn(names), *[FadeIn(v) for v in dots.values()], run_time=1.0)
            t.wait_until("Group A averages")
            self.play(d.show(0), *[Create(b) for b in bars.values()], run_time=1.2)
            t.wait_until("All twelve")
            self.play(d.show(1), Create(grand), run_time=1.0)
            t.wait_until("The gaps from")
            self.play(LaggedStart(*[Create(gp) for gp in gaps], lag_ratio=0.3), FadeIn(gap_tags), run_time=1.3)
            t.wait_until("Square each gap")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("That gives 1")
            self.play(d.show(3), run_time=1.0)

    def worked_within(self):
        self.slide("worked-within", "Worked example: the within-group sum", book_section="s-a-worked-example")
        ax, dots, names, bars = dot_plot([self.colors[0]] * 3, width=7.0, height=4.0)
        segs = {}
        for i, g in enumerate(NAMES):
            segs[g] = VGroup(*[
                Line(ax.c2p(i + 1 + j, v), ax.c2p(i + 1 + j, MEANS[g]), color=self.colors[1], stroke_width=3.5)
                for j, v in zip(JITTER, GROUPS[g]) if v != MEANS[g]
            ])
        sums = VGroup()
        for i, g in enumerate(NAMES):
            ss = sum((x - MEANS[g]) ** 2 for x in GROUPS[g])
            s = kit.math_label(rf"\textstyle\sum = {ss:g}", size=th.SIZE_LABEL, color=self.colors[1])
            s.move_to(ax.c2p(i + 1, 17.2))
            sums.add(s)
        plot = VGroup(ax, names, *dots.values(), *bars.values(), *segs.values(), sums)
        devs = kit.formula(r"A:\ (-1.5)^2 + 0.5^2 + (-0.5)^2 + 1.5^2 = 2.25 + 0.25 + 0.25 + 2.25 = 5",
                           size=th.SIZE_MATH_SMALL - 4)
        total = kit.formula(r"\text{SSW} = 5 + 2 + 5 = 12", size=th.SIZE_MATH_SMALL, color=self.colors[1])
        col = VGroup(plot, devs, total).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Next, the within-group sum. "
            "In group A, the plants sit 1.5 below, 0.5 above, 0.5 below, and 1.5 above the group mean of 11.5. "
            "Their squares are 2.25, 0.25, 0.25, and 2.25, which add to 5. "
            "The same arithmetic gives 2 for group B. "
            "And it gives 5 for group C. "
            "So the within-group sum of squares is 12."
        ) as t:
            self.play(Create(ax), FadeIn(names), *[FadeIn(v) for v in dots.values()],
                      *[FadeIn(b) for b in bars.values()], run_time=1.0)
            t.wait_until("In group A")
            self.play(LaggedStart(*[Create(s) for s in segs["A"]], lag_ratio=0.2), run_time=1.2)
            t.wait_until("Their squares")
            self.play(Write(devs), FadeIn(sums[0]), run_time=1.6)
            t.wait_until("The same arithmetic")
            self.play(LaggedStart(*[Create(s) for s in segs["B"]], lag_ratio=0.2), FadeIn(sums[1]), run_time=1.0)
            t.wait_until("And it gives 5")
            self.play(LaggedStart(*[Create(s) for s in segs["C"]], lag_ratio=0.2), FadeIn(sums[2]), run_time=1.0)
            t.wait_until("So the within-group")
            self.play(Write(total), run_time=1.0)

    def worked_table(self):
        self.slide("anova-table", "The ANOVA table, and the verdict", book_section="s-a-worked-example")
        rows = [
            ["Between groups", "$62$", "$2$", "$31.00$", "$23.25$"],
            ["Within groups", "$12$", "$9$", "$1.33$", ""],
            ["Total", "$74$", "$11$", "", ""],
        ]
        tab = kit.table(rows, header=["Source", "SS", "df", "MS", "$F$"], align=["l", "r", "r", "r", "r"],
                        size=th.SIZE_SMALL, row_gap=0.28)
        f = kit.formula(r"F = \frac{62/2}{12/9} = 23.25", size=th.SIZE_MATH_SMALL)
        left = VGroup(tab, f).arrange(DOWN, buff=0.55)
        ax = kit.axes([0, 25, 5], [0, 1.05, 0.25], width=5.6, height=3.0, show_y_axis=False,
                      x_numbers=[0, 5, 10, 15, 20, 25])
        dens = kit.density(ax, lambda x: stats.f.pdf(x, 2, 9), x_range=[0, 25], color=th.INK_3, fill_opacity=0.08)
        tail = kit.tail(ax, dens.curve, F_CRIT, 25, color=th.BAD, opacity=0.5)
        cut = kit.vline(ax, F_CRIT, 0.55, color=th.BAD)
        cut_tag = kit.math_label(r"4.26", size=th.SIZE_LABEL, color=th.BAD).next_to(cut, UP, buff=0.08)
        obs = Line(ax.c2p(F_STAT, 0), ax.c2p(F_STAT, 0.55), color=self.color, stroke_width=5)
        obs_tag = kit.math_label(r"F = 23.25", size=th.SIZE_LABEL, color=self.color).next_to(obs, UP, buff=0.08)
        name = kit.math_label(r"F_{2,\,9}", size=th.SIZE_LABEL, color=th.INK_3).move_to(ax.c2p(4.5, 0.85))
        plot = VGroup(ax, dens, tail, cut, cut_tag, obs, obs_tag, name)
        verdict = kit.prose(r"$23.25$ is far above $4.26$: reject $H_0$.", size=th.SIZE_SMALL, color=self.color,
                            width=None)
        right = VGroup(plot, verdict).arrange(DOWN, buff=0.4)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Put it all in an ANOVA table. "
            "Three groups and twelve plants give 2 and 9 degrees of freedom. "
            "The mean squares are 31 and 1.33. "
            "Their ratio, F, is 23.25. "
            "On the F distribution with 2 and 9 degrees of freedom, the 5 percent critical value is about 4.26. "
            "Her F sits far beyond it, so the fertilisers do not share one average height."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            self.play(*[FadeIn(tab.cells[r][c]) for r in (1, 2, 3) for c in (0, 1)], run_time=0.8)
            t.wait_until("Three groups")
            self.play(*[FadeIn(tab.cells[r][2]) for r in (1, 2, 3)], run_time=0.8)
            t.wait_until("The mean squares")
            self.play(FadeIn(tab.cells[1][3]), FadeIn(tab.cells[2][3]), run_time=0.8)
            t.wait_until("Their ratio")
            self.play(FadeIn(tab.cells[1][4]), Write(f), run_time=1.2)
            t.wait_until("On the F distribution")
            self.play(Create(ax), Create(dens.curve), FadeIn(dens.area), FadeIn(name), run_time=1.0)
            self.play(FadeIn(tail), Create(cut), FadeIn(cut_tag), run_time=0.8)
            t.wait_until("Her F sits")
            self.play(Create(obs), FadeIn(obs_tag), FadeIn(verdict), run_time=1.0)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Reading a significant $F$ as ``every group differs''. It says the means are not all equal, not "
                r"which pair differs.",
                r"Treating a non-significant $F$ as proof the groups are identical.",
                r"Judging the gap between means without the within-group spread.",
                r"Comparing regression coefficients for inputs in different units: $0.5$ per year over 10 years "
                r"moves $\hat y$ by $5$.",
                r"Forgetting that each coefficient depends on which other inputs are in the model.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "A significant F says the means are not all equal. It does not say which pair differs. "
            "A non-significant F is not proof the groups are identical. "
            "A gap between means means little without the spread inside the groups. "
            "Half a point per year, over ten years, moves the prediction by 5, because the units matter. "
            "Each coefficient is read with the other inputs held fixed, so adding a predictor can change the rest."
        ) as t:
            for i, cue in enumerate(["A significant F", "A non-significant F", "A gap between",
                                     "Half a point", "Each coefficient"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
