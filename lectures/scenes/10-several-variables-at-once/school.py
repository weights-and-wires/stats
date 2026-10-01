"""Chapter 10, school tier: joint, marginal, conditional from a quiz table.

Teaches from content/chapters/10-several-variables-at-once/school.md.
Numbers (checked):

- Counts: (0,0)=8, (0,1)=12, (1,0)=5, (1,1)=15; n = 40.
- Joints: 0.200, 0.300, 0.125, 0.375.
- P(X=1) = 0.5; P(Y=1) = 0.675; P(Y=1 | X=1) = 15/20 = 0.75.
- Independence product: 0.5 × 0.675 = 0.3375 ≠ 0.375.
- E[X] = 0.5, E[Y] = 0.675, E[X+Y] = 1.175 (both routes).
- Rescaled row X = 1: 5/20 = 0.25, 15/20 = 0.75.
- Area picture: 0.5 × 0.675 = 0.3375 (if independent); 0.5 × 0.75 = 0.375 (table).
- Total score X + Y: P(0) = 0.200, P(1) = 0.300 + 0.125 = 0.425, P(2) = 0.375;
  balance point 0(0.2) + 1(0.425) + 2(0.375) = 1.175.
- The 40 student dots are dealt to cells in an order shuffled by kit.rng(1001).
"""

import numpy as np
from manim import *

import kit
from kit import theme as th


COUNTS = [[8, 12], [5, 15]]
N = 40


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Several variables at once. What happens when the quantities you care about are tangled "
                "together?"
            )
        )
        self.quiz()
        self.joint()
        self.marginal()
        self.conditional()
        self.independence()
        self.sum_adds()
        self.formulas()
        self.worked()
        self.mistakes()
        self.closing_slide(
            [
                r"Joint: probability of every pair.",
                r"Marginal: row or column sums; conditional: rescale one row.",
                r"Independent iff joint $=$ product of marginals.",
                r"$\mathbb{E}[X+Y]=\mathbb{E}[X]+\mathbb{E}[Y]$ always.",
            ],
            narration=(
                "Here is what to keep. The joint distribution lists the probability of every pair. "
                "Marginals are the row and column sums, and a conditional rescales one row so it sums to 1. "
                "Two variables are independent only when every joint equals the product of the two "
                "marginals. "
                "And the average of a sum always adds, whether or not the variables are connected. "
                "The next chapter is Sampling distributions: a statistic computed from a sample is a function "
                "of many variables, so it has a distribution of its own."
            ),
            stepping_up=(
                "The undergraduate lecture builds joint densities, covariance, and the distribution of a "
                "function of several variables."
            ),
            book_section="s-stepping-up",
        )

    def _table(self, show_probs=False, row_gap=0.26):
        if show_probs:
            body = [
                [f"{COUNTS[0][0]/N:.3f}", f"{COUNTS[0][1]/N:.3f}", "0.500"],
                [f"{COUNTS[1][0]/N:.3f}", f"{COUNTS[1][1]/N:.3f}", "0.500"],
                ["0.325", "0.675", "1"],
            ]
            header = [r"$Y{=}0$", r"$Y{=}1$", "Row"]
        else:
            body = [
                [str(COUNTS[0][0]), str(COUNTS[0][1]), "20"],
                [str(COUNTS[1][0]), str(COUNTS[1][1]), "20"],
                ["13", "27", "40"],
            ]
            header = [r"$Y{=}0$", r"$Y{=}1$", "Total"]
        # Row 0 of `cells` is the header; rows 1 and 2 are X = 0 and X = 1.
        cells = [
            [r"$X{=}0$", body[0][0], body[0][1], body[0][2]],
            [r"$X{=}1$", body[1][0], body[1][1], body[1][2]],
            ["Total", body[2][0], body[2][1], body[2][2]],
        ]
        return kit.table(cells, header=["", header[0], header[1], header[2]],
                         align=["l", "c", "c", "c"], row_gap=row_gap)

    def _cell_colors(self):
        """One colour per answer pair (x, y), shared by the quiz and joint slides."""
        return [[th.INK_4, self.colors[1]], [self.colors[2], self.color]]

    def _dot_grid(self):
        """Four boxes, one per answer pair, each holding one dot per student."""
        w, h, gap = 2.0, 1.4, 0.18
        colors = self._cell_colors()
        boxes, dots = VGroup(), {}
        for i in range(2):
            for j in range(2):
                box = RoundedRectangle(width=w, height=h, corner_radius=0.08,
                                       stroke_color=th.RULE_STRONG, stroke_width=1.5,
                                       fill_color=th.tint(colors[i][j], 0.08), fill_opacity=1)
                box.move_to([j * (w + gap), -i * (h + gap), 0])
                boxes.add(box)
                cell = VGroup()
                for m in range(COUNTS[i][j]):
                    r, c = divmod(m, 5)
                    cell.add(Dot(box.get_corner(UL) + np.array([0.3 + 0.35 * c, -0.32 - 0.36 * r, 0]),
                                 radius=0.09, color=colors[i][j], stroke_width=0))
                dots[(i, j)] = cell
        heads = VGroup(*[kit.math_label(rf"Y={j}", size=th.SIZE_LABEL).next_to(boxes[j], UP, 0.15)
                         for j in range(2)])
        rows = VGroup(*[kit.math_label(rf"X={i}", size=th.SIZE_LABEL).next_to(boxes[2 * i], LEFT, 0.2)
                        for i in range(2)])
        grid = VGroup(boxes, heads, rows, *dots.values())
        grid.boxes, grid.cells = boxes, dots
        return grid

    def quiz(self):
        self.slide("quiz", "A two-question quiz, forty students", book_section="s-the-idea")
        setup = kit.prose(
            r"For each student: $X=1$ if Q1 right, $Y=1$ if Q2 right. Count every pair.",
            size=th.SIZE_SMALL, color=th.INK_2, width=None,
        )
        grid = self._dot_grid()
        tab = self._table(show_probs=False)
        note = kit.prose(
            r"Looking at Q1 alone or Q2 alone cannot tell you whether the questions are connected.",
            size=th.SIZE_SMALL, color=th.INK_3, width=None,
        )
        row = VGroup(grid, tab).arrange(RIGHT, buff=1.1)
        col = VGroup(setup, row, note).arrange(DOWN, buff=0.4)
        self.place(col)
        # The class starts as one unsorted block, then each student walks to the box of their pair.
        targets = [d for key in [(0, 0), (0, 1), (1, 0), (1, 1)] for d in grid.cells[key]]
        order = kit.rng(1001).permutation(N)
        centre = grid.boxes.get_center()
        students = VGroup()
        for s in range(N):
            r, c = divmod(s, 8)
            students.add(Dot(centre + np.array([(c - 3.5) * 0.4, (2 - r) * 0.4, 0]), radius=0.09,
                             color=th.INK_3, stroke_width=0))
        with self.narrate(
            "Your teacher hands back a two-question quiz. "
            "For each of forty students, record whether they got question 1 right, and whether they got "
            "question 2 right. "
            "Counting every student by their pair of answers fills a two-way table. "
            "Eight students missed both, twelve got only question 2, five got only question 1, and fifteen "
            "got both. "
            "Looking at either question alone answers how the class did on that question, and misses "
            "whether the questions are connected."
        ) as t:
            self.play(FadeIn(setup), run_time=0.7)
            t.wait_until("For each of forty")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in students], lag_ratio=0.03),
                      run_time=1.4)
            t.wait_until("Counting every")
            self.play(FadeIn(grid.boxes), FadeIn(grid[1]), FadeIn(grid[2]), run_time=0.6)
            self.play(LaggedStart(*[students[s].animate.move_to(targets[order[s]].get_center())
                                    .set_color(targets[order[s]].get_color()) for s in range(N)],
                                  lag_ratio=0.04), run_time=2.6)
            t.wait_until("Eight students")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(VGroup(*tab.cells[i])) for i in range(1, 4)],
                                  lag_ratio=0.25), run_time=1.4)
            t.wait_until("Looking at either")
            self.play(FadeIn(note), run_time=0.6)

    def joint(self):
        self.slide("joint", "Divide by 40: the joint distribution", book_section="s-the-idea")
        tab = self._table(show_probs=True)
        # One bar of length 1, split into the four joint probabilities.
        length, height = 10.0, 0.7
        colors = self._cell_colors()
        segs, vals, tags = VGroup(), VGroup(), VGroup()
        x = 0.0
        for k in range(4):
            i, j = divmod(k, 2)
            p = COUNTS[i][j] / N
            seg = Rectangle(width=length * p, height=height, fill_color=colors[i][j], fill_opacity=0.35,
                            stroke_color=colors[i][j], stroke_width=2)
            seg.move_to([x + length * p / 2, 0, 0])
            x += length * p
            segs.add(seg)
            vals.add(kit.label(f"{p:.3f}", size=th.SIZE_LABEL, color=th.INK).move_to(seg))
            tags.add(kit.math_label(rf"({i},{j})", size=th.SIZE_LABEL).next_to(seg, UP, 0.12))
        ends = VGroup(kit.label("0", size=th.SIZE_LABEL, color=th.INK_3).next_to(segs[0], DOWN, 0.14)
                      .align_to(segs[0], LEFT),
                      kit.label("1", size=th.SIZE_LABEL, color=th.INK_3).next_to(segs[3], DOWN, 0.14)
                      .align_to(segs[3], RIGHT))
        check = kit.label("They sum to 1: every student counted once.",
                          size=th.SIZE_LABEL, color=th.INK_3).next_to(segs, DOWN, 0.14)
        strip = VGroup(segs, vals, tags, ends, check)
        defn = kit.callout(
            "definition",
            r"The \textbf{joint distribution} assigns a probability to every combination of outcomes.",
            self.tier, width=6.4, size=th.SIZE_SMALL,
        )
        top = VGroup(tab, defn).arrange(RIGHT, buff=0.8)
        col = VGroup(top, strip).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Divide every count by 40, and you get the joint distribution of X and Y: the probability of "
            "every combination, in one table. "
            "Point two zero zero missed both, point three got only question 2, point one two five got only "
            "question 1, and point three seven five got both. "
            "These four numbers sum to 1, a quick check that no student was miscounted. "
            "The joint answers a question that X alone and Y alone cannot."
        ) as t:
            self.play(FadeIn(tab), run_time=1.0)
            t.wait_until("Point two")
            for k in range(4):
                self.play(GrowFromEdge(segs[k], LEFT), FadeIn(vals[k]), FadeIn(tags[k]),
                          run_time=0.8)
            t.wait_until("These four")
            self.play(FadeIn(ends), FadeIn(check), run_time=0.6)
            t.wait_until("The joint answers")
            self.play(FadeIn(defn), run_time=0.7)

    def marginal(self):
        self.slide("marginal", "Row and column sums: the marginals", book_section="s-the-idea")
        tab = self._table(show_probs=True)
        d = kit.Derivation(
            [
                r"P(X=1)&=0.125+0.375=0.5",
                r"P(Y=1)&=0.300+0.375=0.675",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(
            r"A \textbf{marginal} is one variable on its own: exactly what earlier chapters computed, "
            r"sitting inside the joint as a row or column sum.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.0,
        )
        row = VGroup(tab, d).arrange(RIGHT, buff=0.9)
        col = VGroup(row, note).arrange(DOWN, buff=0.6)
        self.place(col)
        row_band = kit.mark(VGroup(*tab.cells[2]), buff=0.1)
        col_band = kit.mark(VGroup(*[tab.cells[r][2] for r in range(4)]),
                            color=th.tint(self.colors[1], 0.22), buff=0.1)
        with self.narrate(
            "Add along a row or a column and you get back a marginal distribution: one variable on its "
            "own, ignoring the other. "
            "The row for X equals 1 sums to 0.5. "
            "The column for Y equals 1 sums to 0.675. "
            "That is exactly the answer you would get by studying each question in isolation. "
            "The marginal is what earlier chapters computed all along, sitting inside the joint as its "
            "row and column sums."
        ) as t:
            self.play(FadeIn(tab), run_time=0.9)
            t.wait_until("The row for")
            self.play(FadeIn(row_band), d.show(0), run_time=1.0)
            t.wait_until("The column for")
            self.play(FadeIn(col_band), d.show(1), run_time=1.0)
            t.wait_until("That is exactly")
            self.play(FadeIn(note), run_time=0.7)

    def conditional(self):
        self.slide("conditional", "One row, rescaled: the conditional", book_section="s-the-idea")
        tab = self._table(show_probs=False, row_gap=0.16)
        d = kit.Derivation(
            [
                r"P(Y=1\mid X=1)&=\frac{15}{20}=0.75",
                r"P(Y=0\mid X=1)&=\frac{5}{20}=0.25",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        top = VGroup(tab, d).arrange(RIGHT, buff=0.9)
        # Two bars: the marginal chance on Q2 against the chance given Q1 right.
        scale = 1.45
        base = Line(LEFT * 1.9, RIGHT * 1.9, color=th.INK_3, stroke_width=th.STROKE_AXIS)
        plot = VGroup(base)
        bars = VGroup()
        for k, (p, name, color) in enumerate([(0.675, "marginal", th.INK_4),
                                              (0.75, "given X = 1", self.color)]):
            bar = Rectangle(width=1.0, height=scale * p, fill_color=color, fill_opacity=0.5,
                            stroke_width=0)
            bar.move_to(base.get_center() + RIGHT * (1.0 if k else -1.0), aligned_edge=DOWN)
            val = kit.label(f"{p:g}", size=th.SIZE_LABEL, color=th.INK).next_to(bar, UP, 0.1)
            nm = kit.label(name, size=th.SIZE_LABEL, color=th.INK_3).next_to(bar, DOWN, 0.14)
            bars.add(VGroup(bar, val, nm))
        plot.add(bars)
        gap = kit.callout(
            "result",
            r"Knowing Q1 was right raises the chance on Q2 from 0.675 to 0.75. That gap is what it means "
            r"for two variables to be connected.",
            self.tier, width=8.2, size=th.SIZE_SMALL,
        )
        bottom = VGroup(plot, gap).arrange(RIGHT, buff=0.8)
        col = VGroup(top, bottom).arrange(DOWN, buff=0.3)
        self.place(col)
        band = kit.mark(VGroup(*tab.cells[2]), buff=0.07)
        others = VGroup(*tab.cells[1], *tab.cells[3])
        with self.narrate(
            "Pick one row and rescale it so it sums to 1, and you get a conditional distribution: the "
            "distribution of Y once you already know X. "
            "Among the twenty students who got question 1 right, fifteen also got question 2, so the "
            "conditional probability is 0.75. "
            "The other five rescale to 0.25, so the row sums to 1 again. "
            "Compare 0.75 with the marginal 0.675. "
            "Knowing a student got question 1 right raises your estimate of their chance on question 2. "
            "That gap is what it means for two variables to be connected."
        ) as t:
            self.play(FadeIn(tab), run_time=0.8)
            self.play(FadeIn(band), others.animate.set_opacity(0.3), run_time=0.9)
            t.wait_until("Among the twenty")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The other five")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("Compare 0.75")
            self.play(Create(base), GrowFromEdge(bars[0][0], DOWN), FadeIn(bars[0][1:]), run_time=1.0)
            t.wait_until("Knowing a student")
            self.play(GrowFromEdge(bars[1][0], DOWN), FadeIn(bars[1][1:]), run_time=1.0)
            t.wait_until("That gap")
            self.play(FadeIn(gap), run_time=0.8)

    def independence(self):
        self.slide("independence", "Independence: multiply and compare", book_section="s-the-idea")
        d = kit.Derivation(
            [
                r"P(X{=}1)\,P(Y{=}1)&=0.3375",
                r"P(X{=}1,Y{=}1)&=0.375\quad\text{(table)}",
                r"0.375&\ne 0.3375",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        verdict = kit.callout(
            "result",
            r"The product rule fails, so the questions are \textbf{not} independent. Doing well on Q1 "
            r"goes with a higher chance on Q2.",
            self.tier, width=6.6, size=th.SIZE_SMALL,
        )
        left = VGroup(d, verdict).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        # The whole class as a unit square; the right half is X = 1. Area is probability.
        s, sw = 3.0, 3.6  # height and width of the box; the width carries P(X), the height P(Y | X)
        square = Rectangle(width=sw, height=s, stroke_color=th.RULE_STRONG, stroke_width=2,
                           fill_color=th.SUNK, fill_opacity=1)
        mid = DashedLine(square.get_top(), square.get_bottom(), color=th.INK_4, stroke_width=1.5)
        corner = square.get_corner(DR)
        prod = Rectangle(width=sw / 2, height=0.675 * s, fill_color=self.colors[1], fill_opacity=0.45,
                         stroke_color=self.colors[1], stroke_width=2)
        prod.move_to(corner, aligned_edge=DR)
        prod_lab = VGroup(kit.math_label(r"0.5\times0.675", size=th.SIZE_LABEL, color=th.INK),
                          kit.math_label(r"=0.3375", size=th.SIZE_LABEL, color=th.INK)
                          ).arrange(DOWN, buff=0.12).move_to(prod)
        strip = Rectangle(width=sw / 2, height=0.075 * s, fill_color=self.color, fill_opacity=0.55,
                          stroke_width=0)
        strip.move_to(prod.get_top(), aligned_edge=DOWN)
        actual = Rectangle(width=sw / 2, height=0.75 * s, fill_opacity=0, stroke_color=self.color,
                           stroke_width=3.5).move_to(corner, aligned_edge=DR)
        act_lab = kit.label("table: 0.375", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        act_lab.next_to(actual.get_corner(UR), RIGHT, 0.15)
        xs = VGroup(kit.math_label(r"X=0", size=th.SIZE_LABEL).next_to(square, DOWN, 0.15)
                    .shift(LEFT * sw / 4),
                    kit.math_label(r"X=1", size=th.SIZE_LABEL).next_to(square, DOWN, 0.15)
                    .shift(RIGHT * sw / 4))
        pic = VGroup(square, mid, prod, strip, actual, prod_lab, act_lab, xs)
        row = VGroup(left, pic).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "If the gap were zero, the two variables would be independent. "
            "Independence has an exact test: the joint probability of every pair must equal the product "
            "of the two marginals. "
            "If these questions were independent, P of both right would be 0.5 times 0.675, which is "
            "0.3375. "
            "The table shows 0.375 instead. "
            "The product rule fails, so the questions are not independent."
        ) as t:
            self.play(FadeIn(square), Create(mid), FadeIn(xs), run_time=0.9)
            t.wait_until("If these questions")
            self.play(d.show(0), GrowFromEdge(prod, DOWN), run_time=1.2)
            self.play(FadeIn(prod_lab), run_time=0.5)
            t.wait_until("The table shows")
            self.play(d.show(1), GrowFromEdge(strip, DOWN), Create(actual), FadeIn(act_lab), run_time=1.1)
            t.wait_until("The product rule")
            self.play(d.show(2), FadeIn(verdict), run_time=0.8)

    def formulas(self):
        self.slide("formulas", "The formulas you need", book_section="s-the-formulas-you-need")
        items = VGroup(
            kit.formula(r"P(X=x,Y=y)=\frac{\text{count in that cell}}{n}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"P(X=x)=\sum_{y}P(X=x,Y=y)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"P(Y=y\mid X=x)=\frac{P(X=x,Y=y)}{P(X=x)}", size=th.SIZE_MATH_SMALL),
            kit.prose(
                r"$X$ and $Y$ are independent if and only if "
                r"$P(X=x,Y=y)=P(X=x)\,P(Y=y)$ for every $x$ and $y$.",
                size=th.SIZE_SMALL, width=12.2,
            ),
            kit.formula(r"\mathbb{E}[X+Y]=\mathbb{E}[X]+\mathbb{E}[Y]", size=th.SIZE_MATH_SMALL,
                        color=self.color),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        self.place(items, "top-left")
        with self.narrate(
            "Here are the formulas in one place. "
            "The joint probability is the cell count over n. "
            "The marginal adds across a row or down a column. "
            "The conditional divides the joint by the marginal of the conditioning variable. "
            "Independence holds when every joint equals the product of the two marginals. "
            "And the expectation of a sum always equals the sum of the expectations."
        ) as t:
            cues = ["The joint probability", "The marginal adds", "The conditional divides",
                    "Independence holds", "And the expectation"]
            for i, cue in enumerate(cues):
                t.wait_until(cue)
                self.play(Write(items[i]), run_time=0.85)

    def worked(self):
        self.slide("worked", "Worked example: average total score", book_section="s-a-worked-example")
        top = kit.formula(r"\mathbb{E}[X]+\mathbb{E}[Y]=0.5+0.675", r"=1.175", size=th.SIZE_MATH_SMALL)
        d = kit.Derivation(
            [
                r"(0{+}0)(0.200)+(0{+}1)(0.300)+(1{+}0)(0.125)+(1{+}1)(0.375)",
                r"=0+0.300+0.125+0.750=1.175",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        # The distribution of the total score X + Y, with its balance point.
        ax = kit.axes([-0.5, 2.5, 1], [0, 0.5, 0.25], width=4.8, height=1.8, show_y_axis=False,
                      x_numbers=[0, 1, 2])
        probs = [0.200, 0.425, 0.375]
        bars, vals = VGroup(), VGroup()
        for k, p in enumerate(probs):
            lo, hi = ax.c2p(k - 0.3, 0), ax.c2p(k + 0.3, p)
            bar = Rectangle(width=hi[0] - lo[0], height=hi[1] - lo[1], fill_color=self.color,
                            fill_opacity=0.35, stroke_color=self.color, stroke_width=2)
            bar.move_to([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0])
            bars.add(bar)
            vals.add(kit.label(f"{p:.3f}", size=th.SIZE_LABEL, color=th.INK).next_to(bar, UP, 0.1))
        # A fulcrum under the axis at the mean, clear of the tick numbers 1 and 2.
        mean = Triangle(fill_color=th.BAD, fill_opacity=1, stroke_width=0).scale(0.15)
        mean.move_to(ax.c2p(1.175, 0), aligned_edge=UP)
        mean_lab = kit.label("balance point 1.175", size=th.SIZE_LABEL, color=th.BAD)
        mean_lab.next_to(mean, DOWN, 0.36)
        plot = VGroup(ax, bars, vals, mean, mean_lab)
        note = kit.prose(
            r"Both routes agree. The class averages 1.175 marks out of 2, even though the questions are "
            r"not independent.",
            size=th.SIZE_SMALL, color=self.color, width=6.2,
        )
        bottom = VGroup(plot, note).arrange(RIGHT, buff=0.8)
        col = VGroup(top, d, bottom).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        bottom.set_x(0)
        self.place(col, "top")
        with self.narrate(
            "Use the quiz table to find the class's average total score out of 2. "
            "The average on question 1 is 0.5, and on question 2 is 0.675. "
            "Add them: 1.175. "
            "Check directly against every cell of the joint table: zero plus one times point three, plus "
            "one times point one two five, plus two times point three seven five, also 1.175. "
            "Group the cells by total score, and the chances of 0, 1, and 2 marks are 0.2, 0.425, and "
            "0.375. "
            "Those bars balance at 1.175. "
            "The two calculations agree, even though the questions are not independent."
        ) as t:
            t.wait_until("The average on")
            self.play(FadeIn(top[0]), run_time=0.9)
            t.wait_until("Add them")
            self.play(FadeIn(top[1]), run_time=0.7)
            t.wait_until("Check directly")
            self.play(d.show(0), run_time=1.0)
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Group the cells")
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.3),
                      FadeIn(vals), run_time=1.4)
            t.wait_until("Those bars")
            self.play(FadeIn(mean, shift=UP * 0.2), FadeIn(mean_lab), run_time=0.8)
            t.wait_until("The two calculations")
            self.play(FadeIn(note), run_time=0.7)

    def sum_adds(self):
        self.slide("sum-adds", "Averages add whether or not variables connect",
                   book_section="s-the-idea")
        main = kit.formula(r"\mathbb{E}[X+Y]=\mathbb{E}[X]+\mathbb{E}[Y]")
        bullets = kit.bullets(
            [
                r"True for the quiz questions (dependent).",
                r"True for two friends' commute times that share the same traffic jam.",
                r"Dependence changes how spread out the total is — not what it averages to.",
            ],
            width=12.0, size=th.SIZE_SMALL,
        )
        col = VGroup(main, bullets).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "One more fact about this table matters more than it looks. "
            "The average of a sum always equals the sum of the averages, whether or not the variables "
            "are connected. "
            "It holds for the quiz questions, which are dependent. "
            "It holds for two friends' commute times that share the same traffic jam. "
            "Independence changes plenty about a joint distribution. It never changes what an average of "
            "a sum adds up to."
        ) as t:
            self.play(Write(main), run_time=1.1)
            t.wait_until("It holds for the quiz")
            self.play(FadeIn(bullets[0]), run_time=0.55)
            t.wait_until("It holds for two")
            self.play(FadeIn(bullets[1]), run_time=0.55)
            t.wait_until("Independence changes")
            self.play(FadeIn(bullets[2]), run_time=0.55)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Dividing by the grand total of 40 for a conditional. Use the row total (20).",
                r"Confusing $P(X{=}1,Y{=}1)=0.375$ with $P(Y{=}1\mid X{=}1)=0.75$.",
                r"Assuming independence instead of multiplying the marginals and comparing.",
                r"Thinking ``averages add'' means everything about a sum adds — spread is different.",
                r"Swapping which variable a row or column belongs to.",
            ],
            size=th.SIZE_SMALL, width=12.4, marker_color=th.BAD, buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is dividing by the grand total when finding a conditional: use the row total. "
            "The second is confusing a joint probability with a conditional one: here they are 0.375 "
            "and 0.75. "
            "The third is assuming independence instead of checking it. "
            "The fourth is thinking that averages adding means everything about a sum adds. "
            "And the fifth is swapping which variable a row or column belongs to."
        ) as t:
            for i, cue in enumerate(["The first is", "The second is", "The third is",
                                     "The fourth is", "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.55)
