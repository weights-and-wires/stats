"""Chapter 22a, undergraduate tier: analysis of variance.

Teaches from content/chapters/22a-analysis-of-variance/undergrad.md.
Numbers (checked with scipy): fertiliser means 21, 26, 22, 29, grand mean
24.5; SSTr = 205, SSE = 18 + 10 + 14 + 10 = 52, SST = 257; MSTr = 68.33,
MSE = 3.25, F = 21.03 on (3, 16), F_{3,16,0.05} = 3.24, p = 8.5e-6.
Plot A1 = 18: total deviation -6.5 = within -3 + between -3.5. A against C:
S_p^2 = 4, t = -0.791, F = 0.625, p = 0.452. Contrast D - mean(A, B, C):
estimate 6, SE = sqrt(3.25 * (4/3) / 5) = 0.931, t_{16,0.025} = 2.120,
interval (4.03, 7.97). Half-widths: LSD 2.42, Tukey 3.26 (q = 4.046,
multiplier 2.861), Bonferroni m = 6 3.43 (t = 3.008), Scheffe 3.55
(multiplier 3.117). Pair gaps 5, 1, 8, 4, 3, 7. Two-way: SS_A = 48,
SS_B = 147, SS_AB = 27, SSE = 26 on 8 df, MSE = 3.25, F = 14.77, 45.23,
8.31 (p = 0.005, 0.0001, 0.020), F_{1,8,0.05} = 5.32; additive MSE =
53/9 = 5.89. Cell means 21, 25, 22, 32. Levene F = 0.18, Bartlett 0.45
against chi-square_3; Kruskal-Wallis rank sums 24, 66.5, 31.5, 88, H = 15.48
(15.58 tie-corrected) against chi-square_{3,0.05} = 7.81.
"""

import re

from manim import *
from scipy import stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

SAY = [
    ("Scheffé", "Sheffay"),
    ("Kruskal–Wallis", "Kruskal Wallis"),
    ("Bonferroni", "Bonferroney"),
    ("Tukey", "Tookey"),
    ("Levene", "Leveen"),
]

DATA = {
    "A": [18, 21, 20, 23, 23],
    "B": [25, 28, 24, 27, 26],
    "C": [22, 19, 24, 23, 22],
    "D": [30, 27, 29, 31, 28],
}
MEANS = {k: float(np.mean(v)) for k, v in DATA.items()}


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, tail=th.NARRATION_TAIL):
        """Adds spoken forms for Scheffé, Kruskal–Wallis, Bonferroni, Tukey, and Levene."""
        if say is None:
            fixed = text
            for word, spoken_form in SAY:
                fixed = fixed.replace(word, spoken_form)
            if fixed != text:
                say = " ".join(spoken(sentence) for sentence in split_sentences(fixed))
        return super().narrate(text, say=say, tail=tail)

    def construct(self):
        self.title_slide(
            narration=(
                "Analysis of variance. Four fertilisers give four different average yields. "
                "Which of them really differ, and by how much?"
            )
        )
        self.farm_trial()
        self.one_plot()
        self.partition()
        self.partition_numbers()
        self.ratio_is_f()
        self.anova_table()
        self.expected_squares()
        self.f_is_t_squared()
        self.contrast()
        self.multiple_comparisons()
        self.two_way()
        self.worked_example()
        self.assumptions()
        self.closing_slide(
            [
                r"$\text{SST} = \text{SSTr} + \text{SSE}$, and $F = \text{MSTr}/\text{MSE}$.",
                r"A large $F$ says the means are not all equal, not which differ.",
                r"Contrasts and Tukey, Bonferroni, or Scheffé answer which.",
                r"A real interaction means a main effect averages two stories.",
            ],
            narration=(
                "The total sum of squares splits exactly into a treatment part and an error part, "
                "and their mean squares make F. "
                "A large F says the means are not all equal. It does not say which pairs differ. "
                "Contrasts give intervals for any comparison, and Tukey, Bonferroni, and Scheffé keep the "
                "family error rate honest. "
                "A second factor adds an interaction, and when it is real, a main effect averages two stories. "
                "The next chapter asks how to assign plots so that all of this holds."
            ),
            stepping_up=(
                "The postgraduate tier proves the split with Cochran's theorem, writes every design as one "
                "linear model, and handles layouts where sums of squares no longer add."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def farm_trial(self):
        self.slide("farm-trial", "Four fertilisers, twenty plots", book_section="s-the-one-way-model")
        ax = kit.axes([15, 33, 3], [0.3, 4.9, 1], width=9.2, height=3.6, show_y_axis=False,
                      x_numbers=[15, 18, 21, 24, 27, 30, 33], x_label=r"\text{yield (kg)}")
        rows = {"A": 4, "B": 3, "C": 2, "D": 1}
        cols = dict(zip("ABCD", self.colors))
        names = VGroup()
        dots = {}
        marks = {}
        for k, y in rows.items():
            nm = kit.label(k, size=th.SIZE_BODY, color=cols[k], weight=BOLD)
            nm.move_to(ax.c2p(14.0, y))
            names.add(nm)
            dots[k] = VGroup(*[Dot(ax.c2p(v, y), radius=0.1, color=cols[k], stroke_width=0) for v in DATA[k]])
            m = MEANS[k]
            marks[k] = Line(ax.c2p(m, y - 0.38), ax.c2p(m, y + 0.38), color=cols[k], stroke_width=6)
        grand = DashedLine(ax.c2p(24.5, 0.3), ax.c2p(24.5, 4.9), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        glab = kit.math_label(r"\bar y_{\cdot\cdot} = 24.5", size=th.SIZE_LABEL, color=th.INK_3)
        glab.next_to(grand, UP, buff=0.08)
        means = kit.prose(r"Group means: $21,\ 26,\ 22,\ 29$ kg.", size=th.SIZE_BODY, width=None)
        plot = VGroup(ax, names, *dots.values(), *marks.values(), grand, glab)
        col = VGroup(plot, means).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "A farm trial puts four fertilisers on twenty plots, five plots each. "
            "Each dot is the yield of one plot. "
            "The four averages are 21, 26, 22, and 29 kilograms. "
            "Some of that spread is the fertilisers, and some is soil, light, and a hundred small accidents. "
            "Analysis of variance separates the two."
        ) as t:
            self.play(Create(ax), FadeIn(names), run_time=1.0)
            t.wait_until("Each dot")
            for k in "ABCD":
                self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots[k]], lag_ratio=0.15), run_time=0.7)
            t.wait_until("The four averages")
            self.play(*[Create(marks[k]) for k in "ABCD"], FadeIn(means), run_time=1.2)
            t.wait_until("Some of that")
            self.play(Create(grand), FadeIn(glab), run_time=1.0)

    def one_plot(self):
        self.slide("one-plot", "One plot, two deviations", book_section="s-splitting-the-sum-of-squares")
        ax = kit.axes([15, 27, 3], [0, 1, 1], width=8.4, height=1.2, show_y_axis=False,
                      x_numbers=[15, 18, 21, 24, 27])
        base = ax.c2p(15, 0.55)
        y_pt, y_grp, y_grand = 18, 21, 24.5
        pt = Dot(ax.c2p(y_pt, 0.55), radius=0.13, color=self.color, stroke_width=0)
        gm = Line(ax.c2p(y_grp, 0.2), ax.c2p(y_grp, 0.9), color=self.color, stroke_width=6)
        gr = DashedLine(ax.c2p(y_grand, 0.0), ax.c2p(y_grand, 1.0), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        within = Arrow(ax.c2p(y_grp, 1.7), ax.c2p(y_pt, 1.7), buff=0, color=self.color, stroke_width=6,
                       max_tip_length_to_length_ratio=0.2)
        between = Arrow(ax.c2p(y_grand, 1.7), ax.c2p(y_grp, 1.7), buff=0, color=self.colors[1], stroke_width=6,
                        max_tip_length_to_length_ratio=0.2)
        total = Arrow(ax.c2p(y_grand, 2.7), ax.c2p(y_pt, 2.7), buff=0, color=th.INK, stroke_width=6,
                      max_tip_length_to_length_ratio=0.12)
        l_within = kit.math_label(r"y_{ij} - \bar y_{i\cdot} = -3", size=th.SIZE_LABEL, color=self.color)
        l_within.next_to(within, DOWN, buff=0.12).shift(LEFT * 0.9)
        l_between = kit.math_label(r"\bar y_{i\cdot} - \bar y_{\cdot\cdot} = -3.5", size=th.SIZE_LABEL,
                                   color=self.colors[1])
        l_between.next_to(between, DOWN, buff=0.12).shift(RIGHT * 1.0)
        l_total = kit.math_label(r"y_{ij} - \bar y_{\cdot\cdot} = -6.5", size=th.SIZE_LABEL, color=th.INK)
        l_total.next_to(total, UP, buff=0.12)
        l_pt = kit.math_label(r"A_1 = 18", size=th.SIZE_LABEL, color=self.color)
        l_pt.next_to(pt, LEFT, buff=0.2)
        l_g = kit.math_label(r"\bar y_{A\cdot} = 21", size=th.SIZE_LABEL, color=self.color)
        l_g.next_to(ax.c2p(y_grp, 0), DOWN, buff=0.55)
        l_gr = kit.math_label(r"24.5", size=th.SIZE_LABEL, color=th.INK_3)
        l_gr.next_to(ax.c2p(y_grand, 0), DOWN, buff=0.55)
        pic = VGroup(ax, pt, gm, gr, within, between, total, l_within, l_between, l_total, l_pt)
        cap = kit.prose(r"Total deviation $=$ within the group $+$ between the group and the grand mean.",
                        size=th.SIZE_BODY, width=11.5)
        col = VGroup(pic, cap).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Take one plot: the first plot of fertiliser A, which yielded 18. "
            "The grand mean is 24.5, so this plot sits 6.5 kilograms below it. That is minus 6.5. "
            "Split that gap at the mean of its own group, which is 21. "
            "From 21 down to 18 is minus 3. That is the plot's deviation within its group. "
            "From 24.5 down to 21 is minus 3.5. That is the group's deviation from the grand mean. "
            "The two pieces add up to the whole."
        ) as t:
            self.play(Create(ax), FadeIn(pt), FadeIn(l_pt), run_time=0.8)
            t.wait_until("The grand mean")
            self.play(Create(gr), GrowArrow(total), FadeIn(l_total), run_time=1.2)
            t.wait_until("Split that gap")
            self.play(Create(gm), run_time=0.8)
            t.wait_until("From 21 down")
            self.play(GrowArrow(within), FadeIn(l_within), run_time=1.0)
            t.wait_until("From 24.5 down")
            self.play(GrowArrow(between), FadeIn(l_between), run_time=1.0)
            t.wait_until("The two pieces")
            self.play(FadeIn(cap), run_time=0.8)

    def partition(self):
        self.slide("partition", "The sums of squares add exactly", book_section="s-splitting-the-sum-of-squares")
        d = kit.Derivation(
            [
                r"y_{ij} - \bar y_{\cdot\cdot} &= (y_{ij} - \bar y_{i\cdot}) + (\bar y_{i\cdot} - \bar y_{\cdot\cdot})",
                r"\text{cross term} &= 2\sum_i (\bar y_{i\cdot} - \bar y_{\cdot\cdot})\sum_j (y_{ij} - \bar y_{i\cdot}) = 0",
                r"\underbrace{\sum_{i,j}(y_{ij} - \bar y_{\cdot\cdot})^2}_{\text{SST}} &= "
                r"\underbrace{\sum_i n_i(\bar y_{i\cdot} - \bar y_{\cdot\cdot})^2}_{\text{SSTr}} + "
                r"\underbrace{\sum_{i,j}(y_{ij} - \bar y_{i\cdot})^2}_{\text{SSE}}",
            ],
            size=th.SIZE_MATH_SMALL - 4,
            buff=0.5,
        )
        why = kit.prose(r"The inner sum is zero in every group: deviations from a mean sum to zero.",
                        size=th.SIZE_SMALL, color=self.color, width=None)
        col = VGroup(d, why).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Square the split and sum over every plot. "
            "In the cross term, the group's distance from the grand mean is a constant inside each group. "
            "What multiplies it is the sum of deviations from the group's own mean, and that is zero. "
            "So every group contributes zero, for any data. "
            "What remains is the partition: the total sum of squares equals the treatment sum of squares "
            "plus the error sum of squares."
        ) as t:
            t.wait_until("Square the split")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("In the cross term")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("What multiplies")
            self.play(FadeIn(why), run_time=0.8)
            t.wait_until("What remains")
            self.play(d.show(2), run_time=1.6)

    def partition_numbers(self):
        self.slide("partition-numbers", "205 and 52 make 257", book_section="s-splitting-the-sum-of-squares")
        unit = 11.0 / 257
        total = Rectangle(width=257 * unit, height=0.9, fill_color=th.INK_4, fill_opacity=0.25,
                          stroke_color=th.INK_3, stroke_width=2)
        tr = Rectangle(width=205 * unit, height=0.9, fill_color=self.colors[1], fill_opacity=0.35,
                       stroke_color=self.colors[1], stroke_width=2)
        er = Rectangle(width=52 * unit, height=0.9, fill_color=self.color, fill_opacity=0.35,
                       stroke_color=self.color, stroke_width=2)
        tr.move_to(total.get_left() + RIGHT * tr.width / 2)
        er.move_to(total.get_right() + LEFT * er.width / 2)
        l_tot = kit.math_label(r"\text{SST} = 257", size=th.SIZE_MATH_SMALL).next_to(total, UP, buff=0.2)
        l_tr = kit.math_label(r"\text{SSTr} = 205", size=th.SIZE_MATH_SMALL, color=self.colors[1])
        l_tr.next_to(tr, DOWN, buff=0.25)
        l_er = kit.math_label(r"\text{SSE} = 52", size=th.SIZE_MATH_SMALL, color=self.color)
        l_er.next_to(er, DOWN, buff=0.25)
        bar = VGroup(total, tr, er, l_tot, l_tr, l_er)
        eq_tr = kit.formula(r"\text{SSTr} = 5\,(3.5^2 + 1.5^2 + 2.5^2 + 4.5^2) = 205",
                            size=th.SIZE_MATH_SMALL, color=self.colors[1])
        eq_er = kit.formula(r"\text{SSE} = 18 + 10 + 14 + 10 = 52", size=th.SIZE_MATH_SMALL, color=self.color)
        col = VGroup(bar, eq_tr, eq_er).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The four group means sit 3.5, 1.5, 2.5, and 4.5 from the grand mean. "
            "Squared, added, and times 5 plots each, that gives a treatment sum of squares of 205. "
            "Inside the groups, the sums of squared deviations are 18, 10, 14, and 10. "
            "They add to an error sum of squares of 52. "
            "Most of the spread is between the fertilisers."
        ) as t:
            self.play(FadeIn(total), FadeIn(l_tot), run_time=0.8)
            t.wait_until("The four group means")
            self.play(FadeIn(tr, shift=RIGHT * 0.2), FadeIn(l_tr), FadeIn(eq_tr), run_time=1.4)
            t.wait_until("Inside the groups")
            self.play(FadeIn(er, shift=LEFT * 0.2), FadeIn(l_er), FadeIn(eq_er), run_time=1.4)
            t.wait_until("Most of the spread")
            self.play(Circumscribe(tr, color=self.colors[1], buff=0.05), run_time=1.2)

    def ratio_is_f(self):
        self.slide("ratio-is-f", "Why the ratio follows F", book_section="s-the-f-test-and-its-table")
        d = kit.Derivation(
            [
                r"\text{SSE}/\sigma^2 &\sim \chi^2_{N-k}",
                r"\text{SSTr}/\sigma^2 &\sim \chi^2_{k-1} \quad \text{under } H_0",
                r"F = \frac{\text{MSTr}}{\text{MSE}} &= \frac{\text{SSTr}/(k-1)}{\text{SSE}/(N-k)} \sim F_{k-1,\,N-k}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.5,
        )
        notes = kit.bullets(
            [
                r"Assume independent normal errors with one common variance $\sigma^2$.",
                r"SSE and SSTr are independent: group means and deviations are.",
                r"Divide each by its degrees of freedom.",
            ],
            size=th.SIZE_SMALL,
            width=11.5,
            buff=0.28,
        )
        col = VGroup(notes, d).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Why does the ratio have an F distribution? "
            "Assume independent normal errors with one common variance σ². "
            "Each group's squared deviations, over σ², are chi-square with n minus 1 degrees of freedom, "
            "and the groups are independent. "
            "So SSE over σ² is chi-square with N minus k degrees of freedom. "
            "Under the null hypothesis, SSTr over σ² is chi-square with k minus 1. "
            "The two are independent, because a normal sample's mean is independent of its deviations. "
            "Divide each by its degrees of freedom, and the ratio is F with k minus 1 and N minus k."
        ) as t:
            t.wait_until("Assume independent")
            self.play(FadeIn(notes[0]), run_time=0.6)
            t.wait_until("So SSE over")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Under the null")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The two are independent")
            self.play(FadeIn(notes[1]), run_time=0.6)
            t.wait_until("Divide each")
            self.play(FadeIn(notes[2]), d.show(2), run_time=1.4)

    def anova_table(self):
        self.slide("anova-table", "The ANOVA table", book_section="s-the-f-test-and-its-table")
        rows = [
            ["Fertiliser", "3", "205", "68.33", "21.03"],
            ["Error", "16", "52", "3.25", ""],
            ["Total", "19", "257", "", ""],
        ]
        tab = kit.table(rows, header=["Source", "df", "SS", "MS", "$F$"], align=["l", "r", "r", "r", "r"],
                        size=th.SIZE_SMALL, row_gap=0.3)
        ax = kit.axes([0, 24, 4], [0, 0.8, 0.2], width=6.0, height=2.8, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16, 20, 24])
        dens = kit.density(ax, lambda x: min(stats.f.pdf(x, 3, 16), 0.8), x_range=[0.01, 24], color=self.color)
        crit = 3.24
        shade = kit.tail(ax, dens.curve, crit, 24, color=th.BAD)
        vcrit = kit.vline(ax, crit, 0.5, color=th.BAD)
        lcrit = kit.math_label(r"3.24", size=th.SIZE_LABEL, color=th.BAD).next_to(vcrit, UP, buff=0.08)
        obs = kit.vline(ax, 21.03, 0.35, color=th.INK, dashed=False)
        lobs = kit.math_label(r"F = 21.03", size=th.SIZE_LABEL, color=th.INK).next_to(obs, UP, buff=0.08)
        lobs.shift(LEFT * 0.5)
        plot = VGroup(ax, dens, shade, vcrit, lcrit, obs, lobs)
        read = kit.prose(r"5\% cut-off $F_{3,16,0.05} = 3.24$. The p-value is about $8.5 \times 10^{-6}$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=12.0)
        top = VGroup(tab, plot).arrange(RIGHT, buff=0.7)
        col = VGroup(top, read).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The results go in an ANOVA table. "
            "Fertiliser has 3 degrees of freedom and a sum of squares of 205, so a mean square of 68.33. "
            "Error has 16 degrees of freedom and 52, so a mean square of 3.25. "
            "Their ratio is F equals 21.03. "
            "Compare it with the F distribution on 3 and 16 degrees of freedom. "
            "The 5 percent cut-off is 3.24, and 21 is far beyond it. "
            "The p-value is about 8.5 in a million. The fertilisers do not all give the same mean yield."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("Error has")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(VGroup(*tab.cells[3])), run_time=1.0)
            t.wait_until("Compare it")
            self.play(Create(ax), Create(dens.curve), FadeIn(dens.area), run_time=1.2)
            t.wait_until("The 5 percent")
            self.play(FadeIn(shade), Create(vcrit), FadeIn(lcrit), run_time=1.0)
            self.play(Create(obs), FadeIn(lobs), run_time=0.8)
            t.wait_until("The p-value")
            self.play(FadeIn(read), run_time=0.8)

    def expected_squares(self):
        self.slide("expected-squares", "Why a large F is evidence", book_section="s-the-f-test-and-its-table")
        w, hh = 2.8, 1.0
        noise_a = Rectangle(width=w, height=hh, fill_color=self.color, fill_opacity=0.35,
                            stroke_color=self.color, stroke_width=2)
        noise_b = noise_a.copy()
        signal = Rectangle(width=w, height=1.8, fill_color=self.colors[1], fill_opacity=0.35,
                           stroke_color=self.colors[1], stroke_width=2)
        noise_a.move_to(LEFT * 2.2)
        noise_b.move_to(RIGHT * 2.2)
        signal.next_to(noise_b, UP, buff=0)
        noise_a.align_to(noise_b, DOWN)
        l_n = kit.math_label(r"\sigma^2", size=th.SIZE_MATH_SMALL, color=self.color).move_to(noise_a)
        l_n2 = kit.math_label(r"\sigma^2", size=th.SIZE_MATH_SMALL, color=self.color).move_to(noise_b)
        l_s = kit.math_label(r"\frac{\sum_i n_i(\mu_i - \bar\mu)^2}{k-1}", size=th.SIZE_LABEL - 4,
                             color=self.colors[1]).move_to(signal)
        t_mse = kit.math_label(r"\mathbb{E}[\text{MSE}]", size=th.SIZE_BODY).next_to(noise_a, DOWN, buff=0.25)
        t_mstr = kit.math_label(r"\mathbb{E}[\text{MSTr}]", size=th.SIZE_BODY).next_to(noise_b, DOWN, buff=0.25)
        bars_ = VGroup(noise_a, noise_b, signal, l_n, l_n2, l_s, t_mse, t_mstr)
        f = kit.formula(r"\mathbb{E}[\text{MSE}] = \sigma^2, \qquad "
                        r"\mathbb{E}[\text{MSTr}] = \sigma^2 + \frac{\sum_i n_i(\mu_i - \bar\mu)^2}{k-1}",
                        size=th.SIZE_MATH_SMALL)
        eq = kit.prose(r"Equal exactly when $H_0$ holds. Here $\bar\mu = \sum_i n_i \mu_i / N$.",
                       size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(bars_, f, eq).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Why is a large F evidence against the null? "
            "The error mean square estimates σ² whatever the means are."
            "The treatment mean square estimates σ² plus a signal term. "
            "The signal is a sum of squared gaps between the group means and their weighted average, "
            "so it is never negative. "
            "It is zero exactly when all the means are equal. "
            "So the numerator is noise plus signal, the denominator is noise, "
            "and the two agree on average only under the null hypothesis."
        ) as t:
            self.play(FadeIn(noise_a), FadeIn(l_n), FadeIn(t_mse), run_time=0.8)
            t.wait_until("The treatment mean square")
            self.play(FadeIn(noise_b), FadeIn(l_n2), FadeIn(t_mstr), run_time=0.8)
            t.wait_until("The signal is")
            self.play(FadeIn(signal, shift=DOWN * 0.2), FadeIn(l_s), run_time=1.0)
            t.wait_until("It is zero exactly")
            self.play(FadeIn(eq), run_time=0.6)
            t.wait_until("So the numerator")
            self.play(FadeIn(f), run_time=1.0)

    def f_is_t_squared(self):
        self.slide("f-is-t-squared", "With two groups, F is t squared", book_section="s-two-groups-f-is-t-squared")
        d = kit.Derivation(
            [
                r"\text{SSTr} &= \frac{n_1 n_2}{N}(\bar y_1 - \bar y_2)^2, \qquad \text{MSE} = S_p^2",
                r"F &= \frac{(\bar y_1 - \bar y_2)^2}{S_p^2\,(1/n_1 + 1/n_2)} = t^2",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.5,
        )
        ex = kit.callout(
            "example",
            kit.formula(r"S_p^2 = \tfrac{32}{8} = 4, \quad t = \frac{1}{\sqrt{4 \times 0.4}} = 0.791, "
                        r"\quad F = 0.625 = t^2", size=th.SIZE_MATH_SMALL - 4),
            self.tier,
            title="Fertilisers A and C alone",
            width=11.5,
        )
        col = VGroup(d, ex).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Take only two groups. "
            "The treatment sum of squares becomes n1 n2 over N times the squared gap between the two means, "
            "and the error mean square is the pooled variance. "
            "Divide, and F is the squared gap over its estimated variance. "
            "That is exactly t squared. "
            "A squared t statistic has the F distribution on 1 and the same degrees of freedom, "
            "so the two tests reject the same data. "
            "For fertilisers A and C, t is 0.791, and F is 0.625, which is t squared."
        ) as t:
            t.wait_until("Take only two")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Divide, and F")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("For fertilisers A and C")
            self.play(FadeIn(ex, shift=UP * 0.1), run_time=1.0)

    def contrast(self):
        self.slide("contrast", "A contrast gives an interval", book_section="s-contrasts-and-confidence-intervals")
        defn = kit.formula(r"L = \sum_i c_i \mu_i, \quad \sum_i c_i = 0, \qquad "
                           r"\hat L \pm t_{N-k,\,\alpha/2}\sqrt{\text{MSE}\sum_i c_i^2 / n_i}",
                           size=th.SIZE_MATH_SMALL - 4)
        ex = kit.formula(r"L = \mu_D - \tfrac{1}{3}(\mu_A + \mu_B + \mu_C), \qquad \hat L = 29 - 23 = 6",
                         size=th.SIZE_MATH_SMALL - 4)
        se = kit.formula(r"\operatorname{SE} = \sqrt{3.25 \times \tfrac{4}{3} / 5} = 0.931, \qquad "
                         r"6 \pm 2.120 \times 0.931",
                         size=th.SIZE_MATH_SMALL - 4)
        ax = kit.axes([0, 10, 2], [0, 1, 1], width=8.6, height=0.9, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8, 10], x_label=r"\text{kg}")
        zero = kit.vline(ax, 0, 1.0, color=th.INK_3)
        iv = Line(ax.c2p(4.03, 0.5), ax.c2p(7.97, 0.5), color=self.color, stroke_width=8)
        caps = VGroup(*[Line(ax.c2p(x, 0.25), ax.c2p(x, 0.75), color=self.color, stroke_width=6) for x in (4.03, 7.97)])
        est = Dot(ax.c2p(6, 0.5), radius=0.13, color=th.INK, stroke_width=0)
        lab = kit.math_label(r"(4.03,\ 7.97)", size=th.SIZE_BODY, color=self.color).next_to(iv, UP, buff=0.25)
        plot = VGroup(ax, zero, iv, caps, est, lab)
        col = VGroup(defn, ex, se, plot).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "A contrast is a weighted sum of the group means, with weights that add to zero. "
            "Its estimate is normal with variance σ² times the sum of c squared over n, "
            "and MSE has N minus k degrees of freedom, so the interval uses a t multiplier. "
            "Take fertiliser D against the average of the other three. "
            "The estimate is 29 minus 23, which is 6. "
            "The standard error is 0.931. "
            "With t equal to 2.120, the 95 percent interval runs from 4.03 to 7.97 kilograms."
        ) as t:
            self.play(Write(defn), run_time=1.6)
            t.wait_until("Take fertiliser D")
            self.play(FadeIn(ex), run_time=1.0)
            t.wait_until("The standard error")
            self.play(FadeIn(se), Create(ax), Create(zero), run_time=1.2)
            t.wait_until("With t equal")
            self.play(FadeIn(est), Create(iv), Create(caps), FadeIn(lab), run_time=1.4)

    def multiple_comparisons(self):
        self.slide("multiple-comparisons", "Six pairs, one honest error rate",
                   book_section="s-multiple-comparisons")
        rows = [
            [r"Unadjusted $t$ (LSD)", "2.120", "2.42"],
            ["Tukey", "2.861", "3.26"],
            [r"Bonferroni, $m = 6$", "3.008", "3.43"],
            [r"Scheff\'e", "3.117", "3.55"],
        ]
        tab = kit.table(rows, header=["Method", "Multiplier", "Half-width (kg)"], align=["l", "r", "r"],
                        size=th.SIZE_SMALL - 2, row_gap=0.26, highlight_rows=[1])
        pairs = [("D−A", 8), ("D−C", 7), ("B−A", 5), ("B−C", 4), ("D−B", 3), ("C−A", 1)]
        ax = kit.axes([0, 9, 1], [0, 6.6, 1], width=5.4, height=3.3, show_y_axis=False,
                      x_numbers=[0, 3, 6, 9])
        bar_group = VGroup()
        labels = VGroup()
        for i, (name, gap) in enumerate(pairs):
            y = 6 - i
            clear = gap > 3.26
            col_ = self.color if clear else th.INK_4
            r = Rectangle(width=abs(ax.c2p(gap, 0)[0] - ax.c2p(0, 0)[0]), height=0.36, fill_color=col_,
                          fill_opacity=0.45, stroke_color=col_, stroke_width=2)
            r.move_to([ax.c2p(0, y)[0] + r.width / 2, ax.c2p(0, y)[1], 0])
            bar_group.add(r)
            lab = kit.label(name, size=th.SIZE_LABEL - 2, color=th.INK_2)
            lab.next_to(ax.c2p(0, y), LEFT, buff=0.15)
            labels.add(lab)
        thresh = kit.vline(ax, 3.26, 6.6, color=th.BAD)
        tlab = kit.math_label(r"3.26", size=th.SIZE_LABEL, color=th.BAD).next_to(thresh, UP, buff=0.08)
        plot = VGroup(ax, bar_group, labels, thresh, tlab)
        side = VGroup(tab, plot).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        read = kit.prose(r"Four pairs separate; A against C and B against D stay unresolved.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(side, read).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Four groups make six pairs, and six ordinary 95 percent intervals together fail more than 5 percent "
            "of the time. "
            "Three procedures fix this by using a larger multiplier on the same standard error. "
            "The ordinary intervals, Fisher's LSD, are safe only after a significant F, and with four or more groups they can still exceed 5 percent. "
            "Tukey covers all pairs, and for equal group sizes, as here, its half-width is 3.26 kilograms. "
            "Bonferroni, for six planned comparisons, gives 3.43. "
            "Scheffé covers every contrast at once, and pays with 3.55. "
            "The observed gaps are 8, 7, 5, 4, 3, and 1. "
            "All three methods separate four pairs, and leave A against C, and B against D, unresolved. "
            "Use Tukey for all pairs, Bonferroni for a short planned list, and Scheffé for contrasts "
            "invented after seeing the data."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("Tukey covers")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("Bonferroni, for")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("Scheffé covers")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.6)
            t.wait_until("The observed gaps")
            self.play(Create(ax), FadeIn(labels), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(b, LEFT) for b in bar_group], lag_ratio=0.2), run_time=1.6)
            t.wait_until("All three methods")
            self.play(Create(thresh), FadeIn(tlab), FadeIn(read), run_time=1.0)

    def two_way(self):
        self.slide("two-way", "A second factor, and interaction", book_section="s-two-way-anova-and-interaction")
        model = kit.formula(r"Y_{ijk} = \mu + \alpha_i + \beta_j + (\alpha\beta)_{ij} + \varepsilon_{ijk}",
                            size=th.SIZE_MATH_SMALL - 2)
        sub = kit.prose(r"The interaction $(\alpha\beta)_{ij}$ is the part of a cell mean the main effects miss.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=5.4)
        ssab = kit.formula(
            r"\text{SS}_{AB} = n\sum_{i,j}(\bar y_{ij\cdot} - \bar y_{i\cdot\cdot} - \bar y_{\cdot j\cdot} "
            r"+ \bar y_{\cdot\cdot\cdot})^2", size=th.SIZE_MATH_SMALL - 8)
        left = VGroup(model, sub).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        ax = kit.axes([-0.4, 1.4, 1], [15, 35, 5], width=5.6, height=3.4, show_y_axis=True,
                      y_numbers=[20, 25, 30, 35], x_numbers=None)
        pts = {"F1": [21, 25], "F2": [22, 32]}
        lines = VGroup()
        tags = VGroup()
        for (name, ys), c in zip(pts.items(), self.colors[:2]):
            p = [ax.c2p(0, ys[0]), ax.c2p(1, ys[1])]
            ln = Line(p[0], p[1], color=c, stroke_width=th.STROKE_CURVE)
            dots = VGroup(*[Dot(q, radius=0.1, color=c, stroke_width=0) for q in p])
            lines.add(VGroup(ln, dots))
            tg = kit.label(name, size=th.SIZE_LABEL, color=c, weight=BOLD)
            tg.next_to(p[1], RIGHT, buff=0.15)
            tags.add(tg)
        low = kit.label("Low", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, 15), DOWN, buff=0.15)
        high = kit.label("High", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(1, 15), DOWN, buff=0.15)
        irr = kit.label("irrigation", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0.5, 15), DOWN, buff=0.15)
        gap_lo = kit.math_label(r"+1", size=th.SIZE_LABEL, color=th.INK_2).move_to(ax.c2p(-0.22, 21.5))
        gap_hi = kit.math_label(r"+7", size=th.SIZE_LABEL, color=th.INK_2).move_to(ax.c2p(1.0, 28.5)).shift(
            LEFT * 0.5)
        plot = VGroup(ax, lines, tags, low, high, irr, gap_lo, gap_hi)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.8)
        col = VGroup(row, ssab).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Add a second factor, irrigation, crossed with fertiliser, with the same number of plots in every cell. "
            "The two-way model has a main effect for each factor and an interaction term. "
            "The interaction is the part of a cell mean that the main effects miss. "
            "Its sum of squares measures distance from an additive pattern. "
            "An interaction plot draws the cell means for one factor, with one line per level of the other. "
            "Parallel lines mean no interaction. "
            "Here the lines fan out: fertiliser F2 adds 1 kilogram under low irrigation, and 7 under high."
        ) as t:
            self.play(FadeIn(model), run_time=1.0)
            t.wait_until("The interaction is")
            self.play(FadeIn(sub), run_time=0.8)
            t.wait_until("Its sum of squares")
            self.play(FadeIn(ssab), run_time=1.0)
            t.wait_until("An interaction plot")
            self.play(Create(ax), FadeIn(low), FadeIn(high), FadeIn(irr), run_time=1.0)
            self.play(Create(lines[0]), FadeIn(tags[0]), run_time=0.8)
            t.wait_until("Parallel lines")
            self.play(Create(lines[1]), FadeIn(tags[1]), run_time=0.8)
            t.wait_until("Here the lines fan")
            self.play(FadeIn(gap_lo), FadeIn(gap_hi), run_time=0.8)

    def worked_example(self):
        self.slide("worked-example", "A worked example", book_section="s-a-worked-example")
        given = kit.prose(r"Two fertilisers crossed with two irrigation levels, three plots per cell. "
                          r"Cell means: $21, 25, 22, 32$.", size=th.SIZE_SMALL, width=12.4)
        rows = [
            ["Fertiliser", "1", "48", "48", "14.77", "0.005"],
            ["Irrigation", "1", "147", "147", "45.23", "0.0001"],
            ["Interaction", "1", "27", "27", "8.31", "0.020"],
            ["Error", "8", "26", "3.25", "", ""],
        ]
        tab = kit.table(rows, header=["Source", "df", "SS", "MS", "$F$", "p-value"],
                        align=["l", "r", "r", "r", "r", "r"], size=th.SIZE_SMALL, row_gap=0.28, highlight_rows=[2])
        read = kit.prose(
            r"$F_{1,8,0.05} = 5.32$. The interaction is real, so the fertiliser main effect of $4\,\text{kg}$ "
            r"averages two stories. The additive model would fold $27$ into error: $\text{MSE} = 53/9 = 5.89$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.4,
        )
        col = VGroup(given, tab, read).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The row means give a fertiliser sum of squares of 48, and the column means give 147 for irrigation. "
            "Every interaction residual is 1.5 in size, and the interaction sum of squares is 27. "
            "The within-cell sums of squares add to 26 on 8 degrees of freedom, so MSE is 3.25. "
            "Against that, F is 14.77 for fertiliser, 45.23 for irrigation, and 8.31 for the interaction. "
            "The 5 percent cut-off on 1 and 8 degrees of freedom is 5.32, so all three are significant. "
            "Because the interaction is real, the 4 kilogram main effect of fertiliser describes neither "
            "irrigation level. "
            "And an additive model would fold the 27 into error, raising MSE to 5.89 and hiding the effects."
        ) as t:
            self.play(FadeIn(given), run_time=0.8)
            t.wait_until("The row means")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      FadeIn(VGroup(*tab.cells[2])), run_time=1.2)
            t.wait_until("Every interaction")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.8)
            t.wait_until("The within-cell")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.8)
            t.wait_until("Against that")
            self.play(Indicate(VGroup(*[tab.cells[r][4] for r in (1, 2, 3)]), color=self.color), run_time=1.2)
            t.wait_until("Because the interaction")
            self.play(FadeIn(read), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and what to check", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Independence.} Correlated plots make F reject too often. Randomise.",
                r"\textbf{Equal variances.} Fragile when group sizes differ.",
                r"\textbf{Normality.} Check residuals; take logs if spread grows with the mean.",
                r"\textbf{Ranks.} Kruskal--Wallis replaces data by ranks.",
            ],
            size=th.SIZE_SMALL - 2,
            width=6.6,
            buff=0.3,
        )
        sums = [24, 66.5, 31.5, 88]
        ax = kit.axes([0, 100, 20], [0, 4.6, 1], width=5.2, height=2.7, show_y_axis=False,
                      x_numbers=[0, 25, 50, 75, 100])
        bar_group = VGroup()
        names = VGroup()
        for i, (k, s) in enumerate(zip("ABCD", sums)):
            y = 4 - i
            c = dict(zip("ABCD", self.colors))[k]
            r = Rectangle(width=abs(ax.c2p(s, 0)[0] - ax.c2p(0, 0)[0]), height=0.4, fill_color=c, fill_opacity=0.4,
                          stroke_color=c, stroke_width=2)
            r.move_to([ax.c2p(0, y)[0] + r.width / 2, ax.c2p(0, y)[1], 0])
            bar_group.add(r)
            nm = kit.label(k, size=th.SIZE_LABEL, color=c, weight=BOLD).next_to(ax.c2p(0, y), LEFT, buff=0.15)
            names.add(nm)
        cap = kit.prose(r"Rank sums $R_{i\cdot}$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        chart = VGroup(cap, VGroup(ax, bar_group, names)).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        checks = kit.prose(
            r"Levene $F = 0.18$ on $(3, 16)$ and Bartlett $0.45$ against $\chi^2_3$: no sign of unequal spread. "
            r"Kruskal--Wallis $H = 15.58$ against $\chi^2_{3,0.05} = 7.81$.",
            size=th.SIZE_LABEL, color=th.INK_2, width=12.2,
        )
        row = VGroup(items, chart).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        col = VGroup(row, checks).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Plots must be independent, and randomisation protects that. "
            "Variances must be equal. The test is robust when group sizes are equal, and fragile when they are not. "
            "Levene's test, which works on distances from the group medians, and Bartlett's test check it. Bartlett needs normal data. For the fertilisers, Levene gives 0.18 and Bartlett 0.45, "
            "so there is no evidence of unequal spread. "
            "Residuals should be roughly normal, and logs help when spread grows with the mean. "
            "If they are not, replace the data by ranks. "
            "The Kruskal–Wallis rank sums are 24, 66.5, 31.5, and 88, giving H of about 15.6 after the correction for ties, "
            "far past the cut-off of 7.81."
        ) as t:
            t.wait_until("Plots must be")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Variances must")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Levene's test, which")
            self.play(FadeIn(checks), run_time=0.8)
            t.wait_until("Residuals should")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("If they are not")
            self.play(FadeIn(items[3], shift=RIGHT * 0.15), FadeIn(cap), Create(ax), FadeIn(names), run_time=0.8)
            t.wait_until("The Kruskal")
            self.play(LaggedStart(*[GrowFromEdge(b, LEFT) for b in bar_group], lag_ratio=0.2), run_time=1.6)
