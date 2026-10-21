"""Chapter 22b, undergraduate tier: Fisher's principles, the classical designs, and 2^k factorials.

Teaches from content/chapters/22b-design-of-experiments/undergrad.md.
Numbers (checked with numpy and scipy): fertiliser data G = 276, CF = 6348,
SSTr = 90, SSB = 72, SSE = 4, SST = 166, MSE = 0.667, F = 45.0 (p = 0.00017,
F_{3,6,0.05} = 4.757), F for fields = 54.0. As a CRD: SSE = 76 on 8 df,
MSE = 9.5, F = 3.158, p = 0.0859. Efficiency
(2 * 36 + 3 * 3 * 0.667)/(11 * 0.667) = 10.64. Missing plot (C in field 2):
x = (3 * 57 + 4 * 58 - 253)/6 = 25, bias (57 - 75)^2/12 = 27, corrected
SSTr 107 - 27 = 80. Latin square error df (t-1)(t-2) = 2 at t = 3, 6 at t = 4.
2^3 example: Yates columns (1) 94 96 114 118 18 20 30 30, (2) 190 232 38 60 2 4
2 0, (3) 422 98 6 2 42 22 2 -2; estimates contrast/8 = 12.25, 0.75, 0.25,
5.25, 2.75, 0.25, -0.25 for A, B, AB, C, AC, BC, ABC; SS = contrast^2/16 =
600.25, 2.25, 0.25, 110.25, 30.25, 0.25, 0.25; MSE = 14/8 = 1.75;
F_{1,8,0.05} = 5.318; F_A = 343, F_C = 63, F_AC = 17.29, F_B = 1.29 (not significant). Temperature effect
(raising A) with C low = 9.5, with C high = 15.0; mean yields by cell
(A low/high, C low) = 19, 28.5 and (C high) = 21.5, 36.5; (15 - 9.5)/2 = 2.75.
In the 2^3 split by ABC, the runs a, b, c, abc have an odd number of high
letters, so sign + in the ABC contrast.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Design of experiments. "
                "If you get to choose which plots, patients, or users receive which treatment, how should you choose?"
            )
        )
        self.principles()
        self.layouts()
        self.rbd_model()
        self.rbd_anova()
        self.blocking_payoff()
        self.latin_square()
        self.latin_efficiency()
        self.missing_plot()
        self.factorial_square()
        self.yates()
        self.confounding()
        self.worked_example()
        self.assumptions()
        self.closing_slide(
            [
                r"Replicate, randomise, and block.",
                r"Blocking moved $F$ from 3.16 to 45 on the same twelve plots.",
                r"A $2^k$ factorial measures every effect and interaction at once.",
                r"A confounded effect is lost to blocks.",
            ],
            stepping_up="The postgraduate tier writes every design as a linear model.",
            book_section="s-stepping-up",
            narration=(
                "Here is what to keep. "
                "Replicate, randomise, and block. "
                "Blocking took the same twelve plots from an F of 3.16 to an F of 45. "
                "A two-level factorial measures every main effect and interaction from one set of runs. "
                "An effect that you confound with blocks is lost, so confound only a high-order interaction. "
                "The postgraduate tier writes every design as a linear model, and reads its properties from one matrix."
            ),
        )

    # --------------------------------------------------------------------

    def principles(self):
        self.slide("three-principles", "Fisher's three principles", book_section="s-fisher-s-three-principles")
        items = [
            ("Replication", r"Apply each treatment to $r$ units. This estimates $\sigma^2$, and a treatment mean has "
                            r"variance $\sigma^2/r$."),
            ("Randomisation", r"Assign treatments by a chance device. The $F$ test stays valid, even against "
                              r"influences nobody measured."),
            ("Local control", r"Group alike units into blocks and compare within blocks. Between-block variation "
                              r"leaves the error."),
        ]
        cards = VGroup()
        for name, body in items:
            tag = kit.heading(name, size=th.SIZE_HEADING - 4)
            tag.set_color(self.color)
            slot = Rectangle(width=3.7, height=0.1, stroke_width=0, fill_opacity=0)
            tag.align_to(slot, LEFT)
            txt = kit.prose(body, size=th.SIZE_SMALL, width=7.2)
            cards.add(VGroup(VGroup(slot, tag), txt).arrange(RIGHT, aligned_edge=UP, buff=0.3))
        cards.arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        valid = kit.prose(r"Replication and randomisation make the analysis \textbf{valid}. "
                          r"Local control makes it \textbf{efficient}.", size=th.SIZE_BODY, width=None)
        col = VGroup(cards, valid).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Four fertilisers, three fields, one season. "
            "Every design in this chapter combines three principles that Fisher set out at Rothamsted. "
            "Replication applies each treatment to several units. "
            "That lets you estimate the error variance, and it shrinks the variance of a treatment mean to σ² over r. "
            "Randomisation assigns treatments by a chance device. "
            "Then the errors are independent of the treatments, and the F test holds even against influences nobody measured. "
            "Local control groups alike units into blocks, and compares treatments within each block. "
            "Replication and randomisation make the analysis valid. "
            "Local control makes it efficient."
        ) as t:
            t.wait_until("Replication applies")
            self.play(FadeIn(cards[0], shift=UP * 0.1), run_time=0.8)
            t.wait_until("Randomisation assigns")
            self.play(FadeIn(cards[1], shift=UP * 0.1), run_time=0.8)
            t.wait_until("Local control groups")
            self.play(FadeIn(cards[2], shift=UP * 0.1), run_time=0.8)
            t.wait_until("Replication and randomisation make")
            self.play(FadeIn(valid), run_time=0.8)

    def layouts(self):
        self.slide("layouts", "Two ways to lay out twelve plots", book_section="s-the-completely-randomised-design")
        letters = "ABCD"
        gen = kit.rng(2201)
        # A completely randomised layout: three of each treatment, shuffled over all twelve plots.
        crd = list(np.repeat(np.arange(4), 3))
        gen.shuffle(crd)
        crd = np.array(crd).reshape(3, 4)
        # Make sure the chance draw shows the problem: some field holds a treatment twice.
        rbd = np.array([gen.permutation(4) for _ in range(3)])

        def field(layout, shown):
            rows = VGroup()
            for r in range(3):
                row = VGroup()
                for c in range(4):
                    k = layout[r, c]
                    sq = Square(side_length=0.78, fill_color=th.tint(self.colors[k], 0.3), fill_opacity=1,
                                stroke_color=self.colors[k], stroke_width=2.5)
                    lab = kit.label(letters[k], size=th.SIZE_SMALL, color=th.INK, weight=SEMIBOLD)
                    lab.move_to(sq)
                    row.add(VGroup(sq, lab))
                row.arrange(RIGHT, buff=0.1)
                rows.add(row)
            rows.arrange(DOWN, buff=0.1)
            names = VGroup(*[kit.label(f"Field {i + 1}", size=th.SIZE_LABEL, color=th.INK_3) for i in range(3)])
            for nm, row in zip(names, rows):
                nm.next_to(row, LEFT, buff=0.25)
            return VGroup(names, rows)

        left, right = field(crd, True), field(rbd, True)
        lt = kit.label("Completely randomised", size=th.SIZE_SMALL, color=th.INK_2, weight=SEMIBOLD)
        rt = kit.label("Randomised blocks", size=th.SIZE_SMALL, color=self.color, weight=SEMIBOLD)
        lcap = kit.label("Fields can differ in treatment mix", size=th.SIZE_LABEL, color=th.INK_3)
        rcap = kit.label("Each field holds A to D once", size=th.SIZE_LABEL, color=th.INK_3)
        a = VGroup(lt, left, lcap).arrange(DOWN, buff=0.3)
        b = VGroup(rt, right, rcap).arrange(DOWN, buff=0.3)
        both = VGroup(a, b).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        self.place(both)
        with self.narrate(
            "A completely randomised design assigns treatments to all twelve plots by chance alone. "
            "Use it when the units are alike, such as pots in a greenhouse. "
            "On a real farm, one field can end up with most of the best treatments. "
            "A randomised block design treats each field as a block. "
            "Every fertiliser appears once in every field, and chance only orders them within the field. "
            "So differences between fields cannot be mistaken for differences between fertilisers."
        ) as t:
            self.play(FadeIn(lt), FadeIn(left[0]), run_time=0.6)
            rows = left[1]
            self.play(LaggedStart(*[FadeIn(sq, scale=0.8) for row in rows for sq in row], lag_ratio=0.06), run_time=1.6)
            t.wait_until("On a real farm")
            self.play(FadeIn(lcap), run_time=0.7)
            t.wait_until("A randomised block design")
            self.play(FadeIn(rt), FadeIn(right[0]), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(sq, scale=0.8) for row in right[1] for sq in row], lag_ratio=0.06),
                      run_time=1.6)
            t.wait_until("So differences")
            self.play(FadeIn(rcap), run_time=0.7)

    def rbd_model(self):
        self.slide("rbd-model", "The randomised block model", book_section="s-the-randomised-block-design")
        model = kit.formula(r"y_{ij} = \mu + \tau_i + \beta_j + \varepsilon_{ij}", size=th.SIZE_MATH)
        rng_ = kit.prose(r"$i = 1,\dots,t$ treatments in $j = 1,\dots,r$ blocks. "
                         r"Block and treatment effects add.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        ss = kit.Derivation(
            [
                r"\text{SSTr} &= \frac{\sum_i T_i^2}{r} - \text{CF}",
                r"\text{SSB} &= \frac{\sum_j B_j^2}{t} - \text{CF}, \qquad \text{CF} = \frac{G^2}{rt}",
                r"\text{SSE} &= \text{SST} - \text{SSTr} - \text{SSB}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        test = kit.callout("result", r"$F = \text{MSTr}/\text{MSE}$ on $(t-1,\ (r-1)(t-1))$ degrees of freedom.", self.tier, title="Test", width=6.2, size=th.SIZE_SMALL)
        col = VGroup(VGroup(model, rng_).arrange(DOWN, buff=0.2), VGroup(ss, test).arrange(RIGHT, buff=0.7)
                     ).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Blocking adds a block effect to the one-way model. "
            "Each yield is a grand mean, plus a treatment effect, plus a block effect, plus error. "
            "The effects add, so a fertiliser has the same advantage in every field. "
            "Write T i for treatment totals, B j for block totals, and G for the grand total. "
            "The treatment and block sums of squares come from those totals, less the correction factor G² over r t. "
            "Whatever is left is the error. "
            "It has r minus 1 times t minus 1 degrees of freedom, and you test treatments with the ratio of mean squares."
        ) as t:
            self.play(Write(model), FadeIn(rng_), run_time=1.4)
            t.wait_until("Write T i")
            self.play(ss.show(0), run_time=0.9)
            t.wait_until("The treatment and block")
            self.play(ss.show(1), run_time=0.9)
            t.wait_until("Whatever is left")
            self.play(ss.show(2), run_time=0.9)
            t.wait_until("It has r minus 1")
            self.play(FadeIn(test), run_time=0.9)

    def rbd_anova(self):
        self.slide("rbd-anova", "Four fertilisers in three fields", book_section="s-the-randomised-block-design")
        data = kit.table(
            [["1", "20", "24", "27", "21", "92"], ["2", "17", "22", "23", "18", "80"],
             ["3", "23", "26", "31", "24", "104"], ["$T_i$", "60", "72", "81", "63", "276"]],
            header=["Field", "A", "B", "C", "D", "$B_j$"], size=th.SIZE_SMALL, align="c", col_gap=0.5)
        anova = kit.table(
            [["Fertilisers", "90", "3", "30", "45.0"], ["Fields", "72", "2", "36", "54.0"],
             ["Error", "4", "6", "0.667", ""], ["Total", "166", "11", "", ""]],
            header=["Source", "SS", "df", "MS", "$F$"], size=th.SIZE_SMALL, align=["l", "c", "c", "c", "c"],
            col_gap=0.5)
        note = kit.prose(r"$F_{3,6,0.05} = 4.76$, so the fertilisers differ ($p = 0.0002$).", size=th.SIZE_BODY,
                         width=None)
        dtag = kit.label("Yield, kg per plot", size=th.SIZE_LABEL, color=th.INK_3)
        atag = kit.label("Analysis of variance", size=th.SIZE_LABEL, color=th.INK_3)
        top = VGroup(VGroup(dtag, data).arrange(DOWN, buff=0.25), VGroup(atag, anova).arrange(DOWN, buff=0.25)
                     ).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        col = VGroup(top, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Here are yields in kilograms for four fertilisers in three fields. "
            "The grand total is 276, so the correction factor is 6348. "
            "The fertiliser sum of squares is 90, and the field sum of squares is 72. "
            "That leaves 4 for error, on 6 degrees of freedom, so the mean square for error is 0.667. "
            "The F ratio for fertilisers is 45. "
            "The 5 percent critical value is 4.76, so the fertilisers differ."
        ) as t:
            self.play(FadeIn(dtag), FadeIn(data), run_time=1.0)
            t.wait_until("The grand total")
            self.play(Indicate(data.cells[4][5], color=self.color, scale_factor=1.15), run_time=0.8)
            t.wait_until("The fertiliser sum")
            self.play(FadeIn(atag), FadeIn(anova.rules), FadeIn(VGroup(*anova.cells[0])),
                      FadeIn(VGroup(*[c for r in anova.cells[1:3] for c in r[:4]])), run_time=1.0)
            t.wait_until("That leaves 4")
            self.play(FadeIn(VGroup(*[c for r in anova.cells[3:5] for c in r[:4]])), run_time=1.0)
            t.wait_until("The F ratio")
            self.play(FadeIn(VGroup(anova.cells[1][4], anova.cells[2][4], anova.cells[3][4])), run_time=0.8)
            t.wait_until("The 5 percent")
            self.play(FadeIn(note), run_time=0.8)

    def blocking_payoff(self):
        self.slide("blocking-payoff", "What blocking removed", book_section="s-efficiency-of-a-design")
        # Stacked bars of the total sum of squares (166), CRD versus RBD.
        scale = 3.9 / 166
        w = 1.5

        def bar(parts):
            g = VGroup()
            y = 0.0
            for val, col, name in parts:
                r = Rectangle(width=w, height=val * scale, fill_color=col, fill_opacity=0.55, stroke_color=col,
                              stroke_width=2)
                r.move_to([0, y + val * scale / 2, 0])
                g.add(r)
                y += val * scale
            return g

        crd_bar = bar([(90, self.colors[0], "t"), (76, th.BAD, "e")])
        rbd_bar = bar([(90, self.colors[0], "t"), (72, self.colors[1], "b"), (4, th.BAD, "e")])
        bars = VGroup(crd_bar, rbd_bar).arrange(RIGHT, buff=1.2, aligned_edge=DOWN)
        t1 = kit.label("Fertilisers 90", size=th.SIZE_LABEL, color=self.colors[0])
        t2 = kit.label("Fields 72", size=th.SIZE_LABEL, color=self.colors[1])
        t3 = kit.label("Error 76", size=th.SIZE_LABEL, color=th.BAD)
        t4 = kit.label("Error 4", size=th.SIZE_LABEL, color=th.BAD)
        t1.next_to(crd_bar[0], LEFT, buff=0.15)
        t3.next_to(crd_bar[1], LEFT, buff=0.15)
        t1b = kit.label("Fertilisers 90", size=th.SIZE_LABEL, color=self.colors[0]).next_to(rbd_bar[0], RIGHT, buff=0.15)
        t2.next_to(rbd_bar[1], RIGHT, buff=0.15)
        t4.next_to(rbd_bar[2], RIGHT, buff=0.15)
        names = VGroup(kit.label("CRD", size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD).next_to(crd_bar, DOWN),
                       kit.label("RBD", size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD).next_to(rbd_bar, DOWN))
        chart = VGroup(bars, t1, t3, t1b, t2, t4, names)
        res = VGroup(
            kit.prose(r"CRD: $\text{MSE} = 76/8 = 9.5$, $F = 3.16$, $p = 0.086$.", size=th.SIZE_SMALL, width=None),
            kit.prose(r"RBD: $\text{MSE} = 0.667$, $F = 45$, $p = 0.0002$.", size=th.SIZE_SMALL, width=None),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        eff = kit.formula(r"E_{\text{RBD:CRD}} = \frac{(r-1)\,\text{MSB} + r(t-1)\,\text{MSE}}{(rt-1)\,\text{MSE}} = 10.6",
                          size=th.SIZE_MATH_SMALL)
        right = VGroup(res, eff).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(chart, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Analyse the same twelve numbers as a completely randomised design, and the field variation joins the error. "
            "Error is then 76, on 8 degrees of freedom. "
            "Its mean square is 9.5, the F ratio is only 3.16, and the p-value is 0.086. "
            "With blocks, the 72 belonging to fields is taken out, and error falls to 4. "
            "The F ratio is 45. "
            "Blocking removed the soil from the comparison. "
            "The efficiency of the block design is 10.6, so the completely randomised design would need about ten times the plots."
        ) as t:
            self.play(FadeIn(crd_bar), FadeIn(t1), FadeIn(t3), FadeIn(names[0]), run_time=1.0)
            t.wait_until("Its mean square")
            self.play(FadeIn(res[0]), run_time=0.8)
            t.wait_until("With blocks")
            self.play(FadeIn(rbd_bar), FadeIn(t1b), FadeIn(t2), FadeIn(t4), FadeIn(names[1]), run_time=1.2)
            t.wait_until("The F ratio is 45")
            self.play(FadeIn(res[1]), run_time=0.8)
            t.wait_until("The efficiency")
            self.play(FadeIn(eff), run_time=1.0)

    def latin_square(self):
        self.slide("latin-square", "Controlling two directions", book_section="s-the-latin-square-design")
        t = 4
        square = [[(i + j) % t for j in range(t)] for i in range(t)]
        letters = "ABCD"
        cells = VGroup()
        for i in range(t):
            for j in range(t):
                k = square[i][j]
                sq = Square(side_length=0.95, fill_color=th.tint(self.colors[k], 0.3), fill_opacity=1,
                            stroke_color=self.colors[k], stroke_width=2.5)
                lab = kit.label(letters[k], size=th.SIZE_BODY, color=th.INK, weight=SEMIBOLD).move_to(sq)
                cells.add(VGroup(sq, lab))
        cells.arrange_in_grid(t, t, buff=0.08)
        rows_lab = kit.label("Rows: slope", size=th.SIZE_LABEL).next_to(cells, LEFT, buff=0.3)
        cols_lab = kit.label("Columns: moisture", size=th.SIZE_LABEL).next_to(cells, UP, buff=0.25)
        grid = VGroup(cells, rows_lab, cols_lab)
        model = kit.formula(r"y_{ijk} = \mu + \rho_i + \gamma_j + \tau_k + \varepsilon_{ijk}", size=th.SIZE_MATH_SMALL)
        dfs = kit.callout("result", r"Rows, columns, and treatments take $t-1$ each. Error keeps $(t-1)(t-2)$: "
                                    r"6 for a $4 \times 4$ square, but only 2 for a $3 \times 3$.", self.tier,
                          title="Degrees of freedom", width=6.4, size=th.SIZE_SMALL)
        addv = kit.prose(r"Row, column, and treatment effects add.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        right = VGroup(VGroup(model, addv).arrange(DOWN, buff=0.2), dfs).arrange(DOWN, buff=0.5)
        row = VGroup(grid, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        hi_row = SurroundingRectangle(VGroup(*cells[0:4]), color=th.INK_2, buff=0.05, stroke_width=3)
        hi_col = SurroundingRectangle(VGroup(*[cells[i * 4] for i in range(4)]), color=th.INK_2, buff=0.05,
                                      stroke_width=3)
        with self.narrate(
            "When units vary in two directions, such as slope and moisture, a Latin square controls both. "
            "Lay out t squared plots in t rows and t columns. "
            "Each treatment appears once in every row, and once in every column. "
            "The model adds a row effect and a column effect, and all three kinds of effect must add. "
            "Rows, columns, and treatments each take t minus 1 degrees of freedom. "
            "Error keeps t minus 1 times t minus 2. "
            "That is 6 for a four by four square, but only 2 for a three by three."
        ) as t_:
            self.play(FadeIn(rows_lab), FadeIn(cols_lab),
                      LaggedStart(*[FadeIn(c, scale=0.85) for c in cells], lag_ratio=0.04), run_time=1.6)
            t_.wait_until("Each treatment appears")
            self.play(Create(hi_row), run_time=0.8)
            self.play(ReplacementTransform(hi_row, hi_col), run_time=0.9)
            t_.wait_until("The model adds")
            self.play(Write(model), FadeIn(addv), run_time=1.2)
            t_.wait_until("Rows, columns, and treatments")
            self.play(FadeIn(dfs), run_time=0.9)

    def latin_efficiency(self):
        self.slide("latin-efficiency", "What a Latin square gains", book_section="s-efficiency-of-a-design")
        intro = kit.prose(r"$\text{MSR}$, $\text{MSC}$, and $\text{MSE}$ are the row, column, and error mean squares.",
                          size=th.SIZE_SMALL, color=th.INK_3, width=None)
        f1 = kit.formula(r"E_{\text{LSD:RBD}} = \frac{\text{MSC} + (t-1)\,\text{MSE}}{t\,\text{MSE}}",
                         size=th.SIZE_MATH_SMALL)
        c1 = kit.prose(r"Rows are the blocks of an RBD; columns join the error.", size=th.SIZE_SMALL, color=th.INK_2,
                       width=None)
        f2 = kit.formula(r"E_{\text{LSD:CRD}} = \frac{\text{MSR} + \text{MSC} + (t-1)\,\text{MSE}}{(t+1)\,\text{MSE}}",
                         size=th.SIZE_MATH_SMALL)
        c2 = kit.prose(r"Rows and columns both join the error.", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        a = VGroup(f1, c1).arrange(DOWN, buff=0.3)
        b = VGroup(f2, c2).arrange(DOWN, buff=0.3)
        col = VGroup(intro, a, b).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "A Latin square has its own efficiency ratios. "
            "Here M S R, M S C, and M S E are the row, column, and error mean squares. "
            "The first compares the square with a randomised block design that uses the rows as blocks. "
            "The columns then join the error. "
            "The second compares it with a completely randomised design, where rows and columns both join the error. "
            "As before, the treatment degrees of freedom count as pure error. "
            "A ratio above 1 means the simpler layout would need that many times the plots."
        ) as t:
            self.play(FadeIn(intro), run_time=0.9)
            t.wait_until("The first compares")
            self.play(Write(f1), run_time=1.4)
            t.wait_until("The columns then")
            self.play(FadeIn(c1), run_time=0.8)
            t.wait_until("The second compares")
            self.play(Write(f2), run_time=1.4)
            self.play(FadeIn(c2), run_time=0.8)

    def missing_plot(self):
        self.slide("missing-plot", "Recovering a lost plot", book_section="s-missing-plots")
        tab = kit.table(
            [["1", "20", "24", "27", "21"], ["2", "17", "22", "?", "18"], ["3", "23", "26", "31", "24"]],
            header=["Field", "A", "B", "C", "D"], size=th.SIZE_SMALL, align="c", col_gap=0.55)
        qcell = tab.cells[2][3]
        qcell.set_color(th.BAD)
        est = kit.formula(r"x = \frac{rB + tT - G}{(r-1)(t-1)} = \frac{3(57) + 4(58) - 253}{6} = 25",
                          size=th.SIZE_MATH_SMALL)
        cond = kit.prose(r"One plot lost from a randomised block design; $B$, $T$, $G$ are observed totals.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=None)
        fixes = kit.bullets(
            [r"Error and total each lose 1 degree of freedom, so error has 5.",
             r"SSTr loses a bias, worked out below."],
            size=th.SIZE_SMALL, width=5.6, buff=0.3)
        bias = kit.formula(r"\frac{[B - (t-1)x]^2}{t(t-1)} = \frac{(57-75)^2}{12} = 27, \qquad "
                           r"\text{SSTr}: 107 \to 80", size=th.SIZE_MATH_SMALL)
        top = VGroup(tab, fixes).arrange(RIGHT, buff=0.8)
        col = VGroup(top, VGroup(est, cond).arrange(DOWN, buff=0.25), bias).arrange(DOWN, buff=0.45)
        self.place(col)
        new_cell = kit.prose("25", size=th.SIZE_SMALL, color=self.color, width=None).move_to(qcell)
        with self.narrate(
            "Suppose the plot for fertiliser C in field 2 is lost. "
            "Fill it with the value x that makes the error sum of squares as small as possible. "
            "This formula is for a randomised block design with one lost plot. "
            "With the observed block total 57, the treatment total 58, and the grand total 253, x is 25. "
            "The filled value is not data, so the analysis needs two corrections. "
            "Take one degree of freedom from error and from the total, which leaves 5 for error. "
            "Then subtract a bias from the treatment sum of squares. "
            "Here the bias is 27, so the treatment sum of squares falls from 107 to 80. "
            "The error sum of squares, 2, needs no correction."
        ) as t:
            self.play(FadeIn(tab), run_time=0.8)
            self.play(Indicate(qcell, color=th.BAD, scale_factor=1.4), run_time=0.8)
            t.wait_until("Fill it with")
            self.play(Write(est), FadeIn(cond), run_time=1.6)
            self.play(Transform(qcell, new_cell), run_time=0.8)
            t.wait_until("The filled value")
            self.play(FadeIn(fixes[0]), run_time=0.8)
            t.wait_until("Then subtract")
            self.play(FadeIn(fixes[1]), run_time=0.9)
            t.wait_until("Here the bias")
            self.play(Write(bias), run_time=1.6)

    def factorial_square(self):
        self.slide("two-level-factorial", "Two factors at two levels", book_section="s-factorial-experiments-at-two-levels")
        s = 2.6
        pts = {"(1)": (0, 0), "a": (1, 0), "b": (0, 1), "ab": (1, 1)}
        corners = {k: np.array([x * s, y * s, 0]) for k, (x, y) in pts.items()}
        box = Square(side_length=s, color=th.RULE_STRONG, stroke_width=3).move_to([s / 2, s / 2, 0])
        dots = VGroup(*[Dot(p, radius=0.11, color=self.color) for p in corners.values()])
        labs = VGroup()
        offsets = {"(1)": DL, "a": DR, "b": UL, "ab": UR}
        for k, p in corners.items():
            labs.add(kit.math_label(rf"{k}", size=th.SIZE_LABEL, color=th.INK_2).move_to(p + 0.42 * offsets[k] / 1.0))
        ax_a = kit.label("A low to high", size=th.SIZE_LABEL).move_to([s / 2, -0.95, 0])
        ax_b = kit.label("B low to high", size=th.SIZE_LABEL).rotate(PI / 2).move_to([-1.05, s / 2, 0])
        low_edge = Arrow(corners["(1)"] + RIGHT * 0.2 + DOWN * 0.0, corners["a"] + LEFT * 0.2, buff=0, color=self.colors[1],
                         stroke_width=5, max_tip_length_to_length_ratio=0.15)
        top_edge = Arrow(corners["b"] + RIGHT * 0.2, corners["ab"] + LEFT * 0.2, buff=0, color=self.colors[2],
                         stroke_width=5, max_tip_length_to_length_ratio=0.15)
        low_edge.shift(UP * 0.0)
        l_low = kit.math_label(r"a - (1)", size=th.SIZE_LABEL - 2, color=self.colors[1]).move_to(
            [s / 2, 0.38, 0])
        l_top = kit.math_label(r"ab - b", size=th.SIZE_LABEL - 2, color=self.colors[2]).move_to(
            [s / 2, s - 0.38, 0])
        picture = VGroup(box, dots, labs, ax_a, ax_b, low_edge, top_edge, l_low, l_top)
        eff_a = kit.formula(r"A = \frac{1}{2r}\big[(ab - b) + (a - (1))\big]", size=th.SIZE_MATH_SMALL)
        eff_ab = kit.formula(r"AB = \frac{1}{2r}\big[(ab - b) - (a - (1))\big]", size=th.SIZE_MATH_SMALL,
                             color=self.color)
        note = kit.prose(r"Each run's name also stands for its total over $r$ replicates.", size=th.SIZE_LABEL,
                         color=th.INK_3, width=5.8)
        right = VGroup(eff_a, eff_ab, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(picture, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "A two-level factorial runs every combination of the factors at a low and a high level. "
            "For two factors there are four runs. "
            "Name each run by the letters of its high factors, so the runs are one, a, b, and a b. "
            "Raising A at low B gives the bottom edge. "
            "Raising A at high B gives the top edge. "
            "The main effect of A averages the two edges. "
            "The interaction A B is half their difference, and it measures how the effect of A depends on B. "
            "Changing one factor at a time uses only one edge, and cannot see the interaction."
        ) as t:
            self.play(Create(box), FadeIn(dots), run_time=0.9)
            t.wait_until("Name each run")
            self.play(FadeIn(labs), FadeIn(ax_a), FadeIn(ax_b), run_time=0.9)
            t.wait_until("Raising A at low")
            self.play(GrowArrow(low_edge), FadeIn(l_low), run_time=0.8)
            t.wait_until("Raising A at high")
            self.play(GrowArrow(top_edge), FadeIn(l_top), run_time=0.8)
            t.wait_until("The main effect")
            self.play(Write(eff_a), run_time=1.2)
            t.wait_until("The interaction")
            self.play(Write(eff_ab), FadeIn(note), run_time=1.4)

    def yates(self):
        self.slide("yates", "Yates' algorithm", book_section="s-yates-algorithm")
        runs = ["$(1)$", "$a$", "$b$", "$ab$", "$c$", "$ac$", "$bc$", "$abc$"]
        tot = [38, 56, 38, 58, 42, 72, 44, 74]
        c1, c2, c3 = [], [], []
        cur = tot
        cols = []
        for _ in range(3):
            cur = [cur[i] + cur[i + 1] for i in range(0, 8, 2)] + [cur[i + 1] - cur[i] for i in range(0, 8, 2)]
            cols.append(cur)
        names = ["$I$", "A", "B", "AB", "C", "AC", "BC", "ABC"]
        est = [None, 12.25, 0.75, 0.25, 5.25, 2.75, 0.25, -0.25]

        def fmt(v):
            return f"${v}$" if v < 0 else str(v)

        rows = []
        for i in range(8):
            rows.append([runs[i], str(tot[i]), fmt(cols[0][i]), fmt(cols[1][i]), fmt(cols[2][i]), names[i],
                         "" if est[i] is None else (f"${est[i]}$" if est[i] < 0 else f"{est[i]}")])
        tab = kit.table(rows, header=["Run", "Total", "(1)", "(2)", "(3)", "Effect", "Estimate"], size=th.SIZE_LABEL + 2,
                        align="c", col_gap=0.55, row_gap=0.16)
        tag = kit.prose(r"Each pass: sums of pairs on top, differences below.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        est_note = kit.prose(r"Effect $= \text{contrast}/(r\,2^{k-1}) = \text{contrast}/8$.", size=th.SIZE_SMALL,
                             color=self.color, width=None)
        col = VGroup(tab, tag, est_note).arrange(DOWN, buff=0.35)
        self.place(col)
        columns = [VGroup(*[tab.cells[r][c] for r in range(9)]) for c in range(7)]
        with self.narrate(
            "Yates' algorithm finds all the contrasts in k passes. "
            "A chemist runs a two-cubed factorial for temperature, pressure, and catalyst, with 2 replicates. "
            "List the run totals in standard order. "
            "Each pass writes the sums of successive pairs in the top half, and the differences in the bottom half. "
            "After three passes, the first entry is the grand total. "
            "The others are the contrasts for A, B, A B, C, A C, B C, and A B C, in that order. "
            "Divide each by 8 to get the effect estimates."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(columns[0]), FadeIn(columns[1]), run_time=1.0)
            t.wait_until("Each pass writes")
            self.play(FadeIn(columns[2]), FadeIn(tag), run_time=1.0)
            self.play(FadeIn(columns[3]), run_time=0.8)
            t.wait_until("After three passes")
            self.play(FadeIn(columns[4]), run_time=0.8)
            t.wait_until("The others are")
            self.play(FadeIn(columns[5]), run_time=1.0)
            t.wait_until("Divide each")
            self.play(FadeIn(columns[6]), FadeIn(est_note), run_time=1.0)

    def confounding(self):
        self.slide("confounding", "When a block holds only four runs", book_section="s-yates-algorithm")
        u = np.array([1.0, 0.0, 0.0]) * 1.9
        v = np.array([0.0, 1.0, 0.0]) * 1.9
        w = np.array([0.8, 0.55, 0.0]) * 1.9
        names = {}
        verts = {}
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    nm = "".join(ch for ch, on in zip("abc", (a, b, c)) if on) or "(1)"
                    verts[nm] = a * u + b * v + c * w
        edges = []
        keys = list(verts)
        for i, k1 in enumerate(keys):
            for k2 in keys[i + 1:]:
                d = verts[k1] - verts[k2]
                if min(np.linalg.norm(d - e) for e in [u, -u, v, -v, w, -w]) < 1e-9:
                    edges.append(Line(verts[k1], verts[k2], color=th.RULE_STRONG, stroke_width=3))
        odd = {"a", "b", "c", "abc"}
        LABEL_DIR = {"(1)": DL, "a": DR, "b": UL, "ab": DR, "c": UL, "ac": DR, "bc": UL, "abc": UR}
        edge_group = VGroup(*edges)
        dots = VGroup()
        labs = VGroup()
        for k, p in verts.items():
            col = self.colors[0] if k in odd else self.colors[1]
            dots.add(Dot(p, radius=0.14, color=col))
            labs.add(kit.math_label(k, size=th.SIZE_LABEL, color=th.INK_2).move_to(p + 0.42 * LABEL_DIR[k]))
        cube = VGroup(edge_group, dots, labs)
        b1 = VGroup(kit.label("Block 1", size=th.SIZE_LABEL, color=self.colors[0], weight=SEMIBOLD),
                    kit.math_label(r"a,\ b,\ c,\ abc", size=th.SIZE_SMALL, color=th.INK_2)).arrange(DOWN, buff=0.15)
        b2 = VGroup(kit.label("Block 2", size=th.SIZE_LABEL, color=self.colors[1], weight=SEMIBOLD),
                    kit.math_label(r"(1),\ ab,\ ac,\ bc", size=th.SIZE_SMALL, color=th.INK_2)).arrange(DOWN, buff=0.15)
        for bb in (b1, b2):
            bb.arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        blocks = VGroup(b1, b2).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        verdict = kit.callout("warning", r"The $ABC$ contrast also measures the difference between blocks. $ABC$ is "
                                         r"\textbf{confounded} with blocks and lost. Every other effect stays clear.",
                              self.tier, title="Confounding", width=6.4, size=th.SIZE_SMALL)
        right = VGroup(blocks, verdict).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(cube, right).arrange(RIGHT, buff=1.0)
        self.place(row)
        with self.narrate(
            "Sometimes a block cannot hold all eight runs of a two-cubed design. "
            "Split them by the sign of the A B C contrast. "
            "The runs a, b, c, and a b c have a plus sign. "
            "They go in one block. "
            "The other four runs go in the second block. "
            "Then the A B C contrast also measures the difference between the two blocks. "
            "A B C is confounded with blocks, and you lose it. "
            "Every other effect stays clear."
        ) as t:
            self.play(Create(edge_group), run_time=1.0)
            self.play(FadeIn(dots), FadeIn(labs), run_time=0.8)
            t.wait_until("The runs a, b, c")
            self.play(Indicate(VGroup(*[d for d, k in zip(dots, verts) if k in odd]), color=self.colors[0],
                               scale_factor=1.4), FadeIn(b1), run_time=1.2)
            t.wait_until("The other four")
            self.play(FadeIn(b2), run_time=0.8)
            t.wait_until("Then the A B C")
            self.play(FadeIn(verdict), run_time=0.9)

    def worked_example(self):
        self.slide("worked-example", "Reading the chemist's results", book_section="s-a-worked-example")
        ax = kit.axes([0, 1, 1], [15, 40, 5], width=5.0, height=3.6, x_numbers=[0, 1], y_numbers=[20, 30, 40],
                      x_label=r"\text{Temperature (coded)}", y_label=r"\text{Yield}")
        lo = ax.plot(lambda x: 21.5 + 15.0 * x, x_range=[0, 1], color=self.colors[1], stroke_width=th.STROKE_CURVE)
        hi = ax.plot(lambda x: 19.0 + 9.5 * x, x_range=[0, 1], color=self.color, stroke_width=th.STROKE_CURVE)
        pts_hi = VGroup(Dot(ax.c2p(0, 21.5), color=self.colors[1]), Dot(ax.c2p(1, 36.5), color=self.colors[1]))
        pts_lo = VGroup(Dot(ax.c2p(0, 19.0), color=self.color), Dot(ax.c2p(1, 28.5), color=self.color))
        l_hi = kit.label("Catalyst high: +15", size=th.SIZE_LABEL, color=self.colors[1]).move_to(ax.c2p(0.33, 35.0))
        l_lo = kit.label("Catalyst low: +9.5", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(0.66, 20.5))
        plot = VGroup(ax, lo, hi, pts_hi, pts_lo, l_hi, l_lo)
        tab = kit.table([["A", "343"], ["C", "63"], ["AC", "17.3"], ["B", "1.29"]],
                        header=["Effect", r"$F$"], size=th.SIZE_SMALL, align="c", col_gap=0.8)
        crit = kit.prose(r"Critical value $F_{1,8,0.05} = 5.32$, with $\text{MSE} = 1.75$ on 8 degrees of freedom.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=4.8)
        sig = kit.prose(r"$(15 - 9.5)/2 = 2.75$ is the $AC$ interaction.", size=th.SIZE_SMALL, color=self.color,
                        width=4.8)
        right = VGroup(tab, crit, sig).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "The replicate pairs give an error sum of squares of 14, so the mean square for error is 1.75. "
            "The critical value is 5.32. "
            "The F ratios for A, C, and A C are 343, 63, and 17.3, so all three are significant. "
            "Pressure and the other interactions are not. "
            "Raising the temperature adds 9.5 points with the catalyst low, and 15 points with it high. "
            "Half that difference is 2.75, the A C interaction. "
            "So set temperature and catalyst high, and pressure wherever it is cheapest."
        ) as t:
            self.play(FadeIn(tab), run_time=1.0)
            t.wait_until("The critical value")
            self.play(FadeIn(crit), run_time=0.7)
            t.wait_until("Raising the temperature")
            self.play(Create(ax), run_time=0.8)
            self.play(Create(lo), FadeIn(pts_hi), FadeIn(l_hi), run_time=1.0)
            self.play(Create(hi), FadeIn(pts_lo), FadeIn(l_lo), run_time=1.0)
            t.wait_until("Half that difference")
            self.play(FadeIn(sig), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "When the analysis can fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Additivity} of block and treatment effects (rows, columns, and treatments in a Latin square).",
                r"\textbf{Randomisation} within each block.",
                r"\textbf{Normal errors}, constant variance.",
                r"\textbf{Independent} plots.",
                r"\textbf{Negligible} high-order interactions.",
            ],
            size=th.SIZE_BODY, width=10.5, buff=0.4)
        self.place(items, "top")
        with self.narrate(
            "Every one of these designs rests on assumptions. "
            "Block and treatment effects must add. "
            "For a Latin square, rows, columns, and treatments must all add. "
            "If a fertiliser helps more on poor soil, that interaction lands in the error, and costs you power. "
            "Tukey's one degree of freedom test checks for it. "
            "Randomise within each block, because a systematic layout can line up with a gradient. "
            "The errors should be normal with constant variance, so check the residuals. "
            "Plots must be independent, and fertiliser washing into a neighbour breaks that. "
            "And an unreplicated factorial has no error degrees of freedom. "
            "You can pool high-order interactions into error, but only if they are truly zero."
        ) as t:
            t.wait_until("Block and treatment")
            self.play(FadeIn(items[0], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("Randomise within")
            self.play(FadeIn(items[1], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("The errors should")
            self.play(FadeIn(items[2], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("Plots must be")
            self.play(FadeIn(items[3], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("And an unreplicated")
            self.play(FadeIn(items[4], shift=RIGHT * 0.1), run_time=0.7)
