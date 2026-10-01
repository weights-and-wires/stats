"""Chapter 7, school tier: random variables, mass functions, densities, F.

Teaches from content/chapters/07-random-variables/school.md. Numbers
(checked with exact fractions and scipy):

- Two fair dice: the sums 2..12 come from 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1 of
  the 36 pairs; the counts add to 36.
- p(2) = 1/36, p(7) = 6/36 = 1/6; F(4) = (1 + 2 + 3)/36 = 6/36 = 1/6.
- Running totals F(2..12) = 1/36, 1/12, 1/6, 5/18, 5/12, 7/12, 13/18, 5/6,
  11/12, 35/36, 1.
- Illustration added for the continuous case: a wait equally likely to be
  anywhere in 0 to 10 minutes, so f(x) = 1/10 there; P(2 <= X <= 5) =
  3 x 1/10 = 0.3; an interval of width w has probability w/10 (width 1: 0.1,
  width 0.1: 0.01); F(5) = 0.5. Squeezed into half a minute, f(x) = 2 there
  and the area is still 1.
"""

from manim import *

import kit
from kit import theme as th

COUNTS = {s: 6 - abs(s - 7) for s in range(2, 13)}  # pairs giving each sum


def cum(s: int) -> float:
    """F(s) for the sum of two dice."""
    return sum(COUNTS[t] for t in range(2, s + 1)) / 36


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Random variables. How do you turn an uncertain outcome into a number you can calculate with?"
            )
        )
        self.a_rule()
        self.count_the_ways()
        self.mass_function()
        self.running_total()
        self.worked_example()
        self.area()
        self.single_point()
        self.not_a_probability()
        self.smooth_f()
        self.mistakes()
        self.closing_slide(
            [
                r"A random variable is a rule that turns an outcome into a number.",
                r"Discrete: a mass function $p(x)$, with $p(x) \ge 0$ and $\sum_x p(x) = 1$.",
                r"Continuous: a density $f(x)$, and probability is area under it.",
                r"$F(x) = P(X \le x)$ describes both: a staircase or a smooth rise.",
            ],
            narration=(
                "Here is what to keep. A random variable is a rule that turns each outcome into a number. "
                "A discrete one has a mass function: no value is negative, and the values add up to 1. "
                "A continuous one has a density, and probability is the area under it. "
                "The distribution function, the chance of landing at or below x, describes both: "
                "a staircase for dice, a smooth rise for a waiting time. "
                "Once outcomes are numbers, the next chapter, Expectation and moments, asks what they are worth on average."
            ),
            stepping_up=(
                "The undergraduate lecture defines a random variable as a function on outcomes, proves the "
                "properties of $F$, and builds distributions that mix jumps with smooth growth."
            ),
            book_section="s-stepping-up",
        )

    # Builders -----------------------------------------------------------

    def dice_grid(self, cell: float = 0.56, sums: bool = True) -> VGroup:
        """A 6 by 6 grid of the pairs of faces, with face numbers on two sides.

        Returns a VGroup with `cells` (each a VGroup of square and sum, with a
        `.sum` attribute), `numbers`, and `heads`.
        """
        cells = VGroup()
        for r in range(6):
            for c in range(6):
                sq = Square(cell, stroke_color=th.RULE_STRONG, stroke_width=1.5, fill_color=th.RAISE,
                            fill_opacity=1)
                sq.move_to([c * cell, -r * cell, 0])
                num = kit.math_label(str(r + c + 2), size=th.SIZE_LABEL - 2, color=th.INK_2).move_to(sq)
                g = VGroup(sq, num)
                g.sum = r + c + 2
                g.square, g.num = sq, num
                cells.add(g)
        rows = VGroup(*[kit.math_label(str(i + 1), size=th.SIZE_LABEL - 2, color=self.colors[1])
                        .next_to(cells[6 * i], LEFT, buff=0.2) for i in range(6)])
        cols = VGroup(*[kit.math_label(str(i + 1), size=th.SIZE_LABEL - 2, color=self.colors[2])
                        .next_to(cells[i], UP, buff=0.16) for i in range(6)])
        row_head = kit.label("first die", size=th.SIZE_LABEL - 2, color=self.colors[1])
        row_head.rotate(PI / 2).next_to(rows, LEFT, buff=0.18)
        col_head = kit.label("second die", size=th.SIZE_LABEL - 2, color=self.colors[2])
        col_head.next_to(cols, UP, buff=0.14)
        grid = VGroup(cells, rows, cols, row_head, col_head)
        grid.cells, grid.numbers, grid.heads = cells, VGroup(rows, cols), VGroup(row_head, col_head)
        if not sums:
            for g in cells:
                g.num.set_opacity(0)
        return grid

    def pmf_bars(self, ax, color=None, opacity=0.35, half=0.36) -> VGroup:
        """Separate bars of p(x) = count/36 at x = 2..12."""
        color = color or self.color
        group = VGroup()
        for s in range(2, 13):
            p0, p1 = ax.c2p(s - half, 0), ax.c2p(s + half, COUNTS[s] / 36)
            r = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=color, fill_opacity=opacity,
                          stroke_color=color, stroke_width=1.5)
            r.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
            r.sum = s
            group.add(r)
        return group

    def staircase(self, ax, color=None):
        """The dice F as flats and jumps: flats[i] starts at x = 1 + i."""
        color = color or self.color
        flats, jumps, dots = VGroup(), VGroup(), VGroup()
        flats.add(Line(ax.c2p(1, 0), ax.c2p(2, 0), color=color, stroke_width=th.STROKE_CURVE))
        for s in range(2, 13):
            lo, hi = cum(s - 1) if s > 2 else 0.0, cum(s)
            jumps.add(DashedLine(ax.c2p(s, lo), ax.c2p(s, hi), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE,
                                 dash_length=0.05))
            end = s + 1 if s < 12 else 13
            flats.add(Line(ax.c2p(s, hi), ax.c2p(end, hi), color=color, stroke_width=th.STROKE_CURVE))
            dots.add(Dot(ax.c2p(s, hi), radius=0.05, color=color))
        return flats, jumps, dots

    def dice_axes(self, width=7.6, top_h=1.35, bottom_h=2.5):
        top = kit.axes([1, 13, 1], [0, 7 / 36, 1 / 36], width=width, height=top_h, show_y_axis=False,
                       x_numbers=list(range(2, 13)))
        bottom = kit.axes([1, 13, 1], [0, 1.05, 0.25], width=width, height=bottom_h,
                          x_numbers=list(range(2, 13)))
        return top, bottom

    @staticmethod
    def y_ticks(ax, values, texs, size=th.SIZE_LABEL - 2):
        return VGroup(*[kit.math_label(t, size=size, color=th.INK_3).next_to(ax.c2p(ax.x_range[0], v), LEFT, 0.14)
                        for v, t in zip(values, texs)])

    def uniform_plot(self, width=7.6, height=2.6, y_max=0.15, y_step=0.05, x_max=12):
        ax = kit.axes([0, x_max, 1], [0, y_max, y_step], width=width, height=height,
                      x_numbers=list(range(0, x_max + 1, 2)), x_label=r"\text{minutes}")
        return ax

    # Slides ---------------------------------------------------------------

    def a_rule(self):
        self.slide("a-rule", "A rule, not a die", book_section="s-the-idea")
        grid = self.dice_grid(sums=False)
        text = kit.bullets(
            [
                r"An outcome is a pair of faces: 36 pairs, all equally likely.",
                r"The random variable $X$ is a rule: add the two faces.",
                r"Capital $X$ names the rule. Lower-case $x$ is a value it takes, such as $x = 7$.",
            ],
            size=th.SIZE_SMALL,
            width=6.2,
        )
        row = VGroup(grid, text).arrange(RIGHT, buff=0.9)
        self.place(row)
        sevens = [g.square for g in grid.cells if g.sum == 7]
        with self.narrate(
            "Roll two dice at a board game. "
            "The outcome is not a number. It is a pair of faces, one from each die, and there are 36 equally "
            "likely pairs. "
            "What you care about is one number built from that pair: the sum. "
            "A rule that turns every outcome into a number is called a random variable. "
            "Write it as a capital X, and write a value it might take in lower case, such as x equals 7. "
            "Six different pairs give that same value."
        ) as t:
            self.play(FadeIn(VGroup(*[g.square for g in grid.cells])), FadeIn(grid.numbers), FadeIn(grid.heads),
                      run_time=1.0)
            t.wait_until("The outcome is not")
            self.play(FadeIn(text[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("What you care about")
            nums = [g.num for g in grid.cells]
            for n in nums:
                n.set_opacity(1)
            self.play(LaggedStart(*[FadeIn(n, scale=0.6) for n in nums], lag_ratio=0.04), run_time=2.2)
            t.wait_until("A rule that turns")
            self.play(FadeIn(text[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Write it as")
            self.play(FadeIn(text[2], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Six different pairs")
            self.play(*[sq.animate.set_fill(th.tint(self.color, 0.3)) for sq in sevens], run_time=0.8)

    def count_the_ways(self):
        self.slide("count-the-ways", "Count the ways, not the values", book_section="s-a-worked-example")
        grid = self.dice_grid(cell=0.5)
        cw = 0.5
        base = Line(LEFT * 3.0, RIGHT * 3.0, color=th.INK_3, stroke_width=th.STROKE_AXIS)
        sums = VGroup(*[kit.math_label(str(s), size=th.SIZE_LABEL - 2, color=th.INK_3)
                        .move_to([(s - 7) * cw, -0.25, 0]) for s in range(2, 13)])
        counts = VGroup(*[kit.math_label(str(COUNTS[s]), size=th.SIZE_LABEL, color=self.color)
                          .move_to([(s - 7) * cw, -0.68, 0]) for s in range(2, 13)])
        axis = VGroup(base, sums)
        axis_name = VGroup(
            kit.label("sum", size=th.SIZE_LABEL - 2, color=th.INK_3).move_to([-3.35, -0.25, 0]),
            kit.label("ways", size=th.SIZE_LABEL - 2, color=self.color).move_to([-3.35, -0.68, 0]),
        )
        # Room above the base for the tallest column plus its count.
        frame = Rectangle(width=6.0, height=3.9, stroke_opacity=0).next_to(base, UP, buff=0)
        right = VGroup(frame, axis, axis_name, counts)
        row = VGroup(grid, right).arrange(RIGHT, buff=0.8, aligned_edge=DOWN)
        self.place(row)
        # Target positions for each cell's copy.
        heights = {s: 0 for s in range(2, 13)}
        copies, moves = VGroup(), []
        order = sorted(grid.cells, key=lambda g: g.sum)
        for g in order:
            k = heights[g.sum]
            heights[g.sum] += 1
            x = sums[g.sum - 2].get_center()[0]
            y = base.get_center()[1] + cw / 2 + k * cw
            c = g.copy()
            c.square.set_fill(th.tint(self.color, 0.28 if g.sum == 7 else 0.12))
            copies.add(c)
            moves.append(c.animate.move_to([x, y, 0]))
        with self.narrate(
            "There are 11 possible sums, from 2 to 12, but they are not equally likely. "
            "To find out how likely each one is, sort the 36 pairs by the sum they give. "
            "A sum of 2 comes only from a one and a one. "
            "A sum of 7 comes from six pairs. "
            "The counts rise from 1 to 6 and fall back to 1, and together they account for all 36 pairs. "
            "Count the ways, not the values."
        ) as t:
            self.play(FadeIn(grid), Create(base), FadeIn(sums), FadeIn(axis_name[0]), run_time=1.0)
            t.wait_until("To find out")
            self.add(*copies)
            self.play(LaggedStart(*moves, lag_ratio=0.06), run_time=t.until("A sum of 7") + 0.8)
            t.wait_until("The counts rise")
            self.play(FadeIn(axis_name[1]), LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in counts], lag_ratio=0.1),
                      run_time=1.4)

    def mass_function(self):
        self.slide("mass-function", "The probability mass function", book_section="s-the-idea")
        ax = kit.axes([1, 13, 1], [0, 7 / 36, 1 / 36], width=7.4, height=2.7, show_y_axis=False,
                      x_numbers=list(range(2, 13)))
        bars = self.pmf_bars(ax)
        l2 = kit.math_label(r"\tfrac{1}{36}", size=th.SIZE_LABEL, color=self.color).next_to(bars[0], UP, 0.1)
        l7 = kit.math_label(r"\tfrac{6}{36} = \tfrac{1}{6}", size=th.SIZE_LABEL, color=self.color)
        l7.next_to(bars[5], UP, 0.1)
        plot = VGroup(ax, bars, l2, l7)
        strip_w = 7.4
        strip = VGroup()
        x = 0.0
        for s in range(2, 13):
            w = strip_w * COUNTS[s] / 36
            seg = Rectangle(width=w, height=0.42, fill_color=self.color, fill_opacity=0.35,
                            stroke_color=th.CANVAS, stroke_width=2)
            seg.move_to([x + w / 2, 0, 0])
            strip.add(seg)
            x += w
        brace = Brace(strip, DOWN, color=th.INK_4, buff=0.08)
        one = kit.math_label(r"\text{total} = 1", size=th.SIZE_LABEL, color=th.INK_2).next_to(brace, DOWN, 0.08)
        bottom = VGroup(strip, brace, one)
        left = VGroup(plot, bottom).arrange(DOWN, buff=0.45)
        f1 = kit.formula(r"p(x) = P(X = x)")
        f2 = kit.formula(r"p(x) \ge 0", size=th.SIZE_MATH_SMALL)
        f3 = kit.formula(r"\sum_{x} p(x) = 1", size=th.SIZE_MATH_SMALL)
        right = VGroup(f1, f2, f3).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Divide each count by 36, and you have the probability of each sum. "
            "This list is the probability mass function, written p of x: the chance that X lands exactly on x. "
            "A sum of 2 has probability 1 in 36. A sum of 7 has 6 in 36, which is one sixth. "
            "Two facts hold for every mass function. "
            "No probability is negative. "
            "And every roll gives some sum, so the probabilities add up to exactly 1. "
            "Lay the bars end to end and they fill one whole."
        ) as t:
            self.play(Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.08), run_time=1.6)
            t.wait_until("This list is")
            self.play(Write(f1), run_time=1.0)
            t.wait_until("A sum of 2 has")
            self.play(FadeIn(l2), run_time=0.5)
            t.wait_until("A sum of 7 has")
            self.play(FadeIn(l7), run_time=0.5)
            t.wait_until("No probability")
            self.play(Write(f2), run_time=0.8)
            t.wait_until("And every roll")
            self.play(Write(f3), run_time=0.8)
            t.wait_until("Lay the bars")
            self.play(LaggedStart(*[TransformFromCopy(b, seg) for b, seg in zip(bars, strip)], lag_ratio=0.08),
                      run_time=1.8)
            self.play(GrowFromCenter(brace), FadeIn(one), run_time=0.6)

    def running_total(self):
        self.slide("running-total", "A running total: the distribution function", book_section="s-the-idea")
        top, bottom = self.dice_axes()
        bars = self.pmf_bars(top, opacity=0.3)
        ylab = self.y_ticks(bottom, [0, 0.5, 1], ["0", r"\tfrac12", "1"])
        flats, jumps, dots = self.staircase(bottom)
        tname = kit.math_label(r"p(x)", size=th.SIZE_LABEL, color=self.color).next_to(top.c2p(1, 7 / 36), RIGHT, 0.1)
        bname = kit.math_label(r"F(x)", size=th.SIZE_LABEL, color=self.color)
        bname.next_to(bottom.c2p(1, 1.0), RIGHT, 0.2)
        plots = VGroup(VGroup(top, bars, tname), VGroup(bottom, ylab, bname, flats, jumps, dots)).arrange(DOWN, buff=0.5)
        f = kit.formula(r"F(x) = P(X \le x)", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"= \sum_{t \le x} p(t)", size=th.SIZE_MATH_SMALL)
        n1 = kit.prose(r"Each jump is one bar, $p(x)$.", size=th.SIZE_SMALL, color=th.INK_2, width=3.9)
        n2 = kit.prose(r"Flat in between: the sum is never $4.5$.", size=th.SIZE_SMALL, color=th.INK_2, width=3.9)
        right = VGroup(f, f2, n1, n2).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        f2.shift(RIGHT * 0.5)
        row = VGroup(plots, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        # The plots moved with `row`, so rebuild nothing: every piece is in `plots`.
        with self.narrate(
            "Often you want the chance of landing at or below a value, not exactly on it. "
            "The cumulative distribution function, written F of x, is the probability that X is at most x. "
            "It is a running total of the mass function. "
            "Picture it as a staircase. It starts at 0, and every time you pass a value X can take, it climbs "
            "by that value's bar. "
            "Between values it stays flat, because two dice can never total four and a half. "
            "Past 12, it has collected every bar, and it sits at 1."
        ) as t:
            self.play(Create(top), FadeIn(bars), FadeIn(tname), run_time=1.0)
            t.wait_until("The cumulative")
            self.play(Create(bottom), FadeIn(ylab), FadeIn(bname), Write(f), run_time=1.2)
            t.wait_until("It is a running total")
            self.play(Write(f2), run_time=0.8)
            t.wait_until("Picture it")
            self.play(Create(flats[0]), run_time=0.4)
            steps = []
            for i in range(11):
                steps.append(AnimationGroup(TransformFromCopy(bars[i], jumps[i]), FadeIn(dots[i]),
                                            Create(flats[i + 1]), lag_ratio=0.3))
            self.play(LaggedStart(*steps, lag_ratio=0.5), FadeIn(n1), run_time=t.until("Between values") + 1.0)
            t.wait_until("Between values")
            self.play(FadeIn(n2), Indicate(flats[3], color=self.colors[1], scale_factor=1.0), run_time=1.0)

    def worked_example(self):
        self.slide("worked-example", "The chance of 4 or less", book_section="s-a-worked-example")
        top, bottom = self.dice_axes(width=6.6, top_h=1.3, bottom_h=2.4)
        bars = self.pmf_bars(top, color=th.INK_4, opacity=0.18)
        hot = VGroup(*[b.copy().set_fill(self.color, 0.45).set_stroke(self.color) for b in bars[:3]])
        ylab = self.y_ticks(bottom, [0, 1], ["0", "1"])
        flats, jumps, dots = self.staircase(bottom, color=th.INK_4)
        mark = Dot(bottom.c2p(4, 1 / 6), radius=0.08, color=self.color)
        guide = DashedLine(bottom.c2p(1, 1 / 6), bottom.c2p(4, 1 / 6), color=self.color, stroke_width=2)
        tag = kit.math_label(r"F(4) = \tfrac16", size=th.SIZE_LABEL, color=self.color)
        tag.next_to(bottom.c2p(2.4, 1 / 6), UP, 0.12)
        plots = VGroup(VGroup(top, bars, hot), VGroup(bottom, ylab, flats, jumps, dots, guide, mark, tag))
        plots.arrange(DOWN, buff=0.5)
        steps = kit.Derivation(
            [
                r"F(4) &= p(2) + p(3) + p(4)",
                r"&= \frac{1 + 2 + 3}{36}",
                r"&= \frac{6}{36} = \frac{1}{6}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(r"The same as $p(7) = \tfrac{6}{36}$: a coincidence of these dice, not a rule.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=5.0)
        right = VGroup(steps, note).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        row = VGroup(plots, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "What is the chance that your total is 4 or less? "
            "That is F of 4, the running total up to 4. "
            "Add the bars for 2, 3, and 4. "
            "Their counts are 1, 2, and 3, which make 6 pairs out of 36. "
            "So F of 4 is 6 over 36, which is one sixth. "
            "There is a 1 in 6 chance of rolling 4 or less. "
            "That happens to equal the chance of rolling exactly 7, a coincidence of these dice, not a rule."
        ) as t:
            self.play(Create(top), FadeIn(bars), Create(bottom), FadeIn(ylab), FadeIn(flats), FadeIn(jumps),
                      FadeIn(dots), run_time=1.0)
            t.wait_until("That is F of 4")
            self.play(steps.show(0), run_time=0.9)
            t.wait_until("Add the bars")
            self.play(LaggedStart(*[FadeIn(h) for h in hot], lag_ratio=0.3), run_time=1.0)
            t.wait_until("Their counts")
            self.play(steps.show(1), run_time=0.9)
            t.wait_until("So F of 4")
            self.play(steps.show(2), Create(guide), FadeIn(mark), FadeIn(tag), run_time=1.1)
            t.wait_until("That happens")
            self.play(FadeIn(note), run_time=0.8)

    def area(self):
        self.slide("area", "When values cannot be listed, probability is area", book_section="s-the-idea")
        ax = self.uniform_plot()
        dens = kit.density(ax, lambda x: 0.1, x_range=[0, 10], color=self.color, fill_opacity=0.1)
        edge = Line(ax.c2p(10, 0), ax.c2p(10, 0.1), color=self.color, stroke_width=th.STROKE_CURVE)
        fl = kit.math_label(r"f(x) = \tfrac{1}{10}", size=th.SIZE_LABEL, color=self.color)
        fl.next_to(ax.c2p(7.5, 0.1), UP, 0.12)
        shade = kit.tail(ax, dens.curve, 2, 5, color=self.color, opacity=0.45)
        al = kit.math_label(r"3 \times \tfrac{1}{10} = 0.3", size=th.SIZE_LABEL, color=th.INK)
        al.next_to(ax.c2p(3.5, 0.1), UP, 0.12)
        plot = VGroup(ax, dens, edge, fl, shade, al)
        f = kit.formula(r"P(a \le X \le b) = \int_a^b f(x)\,dx", size=th.SIZE_MATH_SMALL)
        n1 = kit.prose(r"A \textbf{continuous} random variable can land anywhere in a stretch of the line.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=4.4)
        n2 = kit.prose(r"Its \textbf{density} $f(x)$ is a curve. Probability is the area under it.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=4.4)
        right = VGroup(n1, n2, f).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Not every random variable can be listed. "
            "Suppose a bus comes every 10 minutes and you arrive at a random moment. "
            "Your wait can be any number of minutes from 0 to 10, not only whole numbers. "
            "A random variable like this is continuous. "
            "In place of a mass function it has a density, a curve. "
            "Every wait is equally likely here, so the density is flat, at one tenth. "
            "The chance of waiting between 2 and 5 minutes is the area under the curve between them: "
            "3 times one tenth, which is 0.3."
        ) as t:
            t.wait_until("Suppose a bus")
            self.play(Create(ax), run_time=0.8)
            t.wait_until("A random variable like this")
            self.play(FadeIn(n1), run_time=0.7)
            t.wait_until("In place of")
            self.play(FadeIn(n2), run_time=0.7)
            t.wait_until("Every wait")
            self.play(FadeIn(dens), Create(edge), FadeIn(fl), run_time=1.0)
            t.wait_until("The chance of waiting")
            self.play(FadeIn(shade), Write(f), run_time=1.2)
            self.play(FadeIn(al), run_time=0.6)

    def single_point(self):
        self.slide("single-point", "One exact value carries no area", book_section="s-the-idea")
        ax = self.uniform_plot()
        dens = kit.density(ax, lambda x: 0.1, x_range=[0, 10], color=self.color, fill_opacity=0.1)
        edge = Line(ax.c2p(10, 0), ax.c2p(10, 0.1), color=self.color, stroke_width=th.STROKE_CURVE)
        w = ValueTracker(3.0)
        shade = always_redraw(lambda: Rectangle(
            width=max(ax.c2p(3 + w.get_value(), 0)[0] - ax.c2p(3, 0)[0], 1e-3),
            height=ax.c2p(0, 0.1)[1] - ax.c2p(0, 0)[1],
            fill_color=self.color, fill_opacity=0.45, stroke_width=0,
        ).move_to(ax.c2p(3, 0), aligned_edge=DL))
        plot = VGroup(ax, dens, edge)
        rows = [["$3$", "$0.3$"], ["$1$", "$0.1$"], ["$0.1$", "$0.01$"], [r"$\to 0$", r"$\to 0$"]]
        tab = kit.table(rows, header=["width", "area"], align=["r", "r"])
        res = kit.formula(r"P(X = 3) = 0", size=th.SIZE_MATH_SMALL, color=th.BAD)
        note = kit.prose(r"An exact wait of 3 minutes carries no area. Any band around 3 has positive probability.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=4.3)
        right = VGroup(tab, res, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        cut = kit.vline(ax, 3, 0.14, color=th.BAD)
        with self.narrate(
            "What is the chance of waiting exactly 3 minutes? "
            "Start with a band from 3 to 6 minutes. Its area is 0.3. "
            "Narrow it to one minute, and the area is 0.1. "
            "Narrow it to a tenth of a minute, and the area is 0.01. "
            "Keep narrowing, and the area shrinks towards zero. "
            "A single point has no width, so an exact wait of 3 minutes carries no area. "
            "Any band around 3 minutes has positive probability."
        ) as t:
            self.play(Create(ax), FadeIn(dens), Create(edge), run_time=0.8)
            t.wait_until("Start with a band")
            self.add(shade)
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      run_time=0.8)
            t.wait_until("Narrow it to one")
            self.play(w.animate.set_value(1.0), FadeIn(VGroup(*tab.cells[2])), run_time=1.2)
            t.wait_until("Narrow it to a tenth")
            self.play(w.animate.set_value(0.1), FadeIn(VGroup(*tab.cells[3])), run_time=1.2)
            t.wait_until("Keep narrowing")
            self.play(w.animate.set_value(0.0), FadeIn(VGroup(*tab.cells[4])), run_time=1.4)
            self.remove(shade)
            self.play(Create(cut), run_time=0.5)
            t.wait_until("A single point")
            self.play(Write(res), run_time=0.9)
            t.wait_until("Any band around")
            self.play(FadeIn(note), run_time=0.8)

    def not_a_probability(self):
        self.slide("not-a-probability", "A density is not a probability", book_section="s-common-mistakes")
        ax = kit.axes([0, 10.5, 1], [0, 2.3, 0.5], width=7.2, height=3.4,
                      x_numbers=[0, 2, 4, 6, 8, 10], x_label=r"\text{minutes}")
        ylab = self.y_ticks(ax, [0, 1, 2], ["0", "1", "2"])
        one = DashedLine(ax.c2p(0, 1), ax.c2p(10.5, 1), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
        w = ValueTracker(10.0)

        def block():
            wv = w.get_value()
            p0, p1 = ax.c2p(0, 0), ax.c2p(wv, 1 / wv)
            return Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=self.color, fill_opacity=0.3,
                             stroke_color=self.color, stroke_width=th.STROKE_CURVE).move_to(p0, aligned_edge=DL)

        live = always_redraw(block)
        plot = VGroup(ax, ylab, one)
        f1 = kit.formula(r"f(x) \ge 0", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\int_{-\infty}^{\infty} f(x)\,dx = 1", size=th.SIZE_MATH_SMALL)
        n = kit.prose(r"Only area is probability. A tall, narrow density is perfectly valid.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.4)
        right = VGroup(f1, f2, n).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        area_tag = kit.math_label(r"\text{area} = 1", size=th.SIZE_LABEL, color=th.INK)
        area_tag.next_to(ax.c2p(0.5, 2.0), RIGHT, 0.2)
        height_tag = kit.math_label(r"f(x) = 2", size=th.SIZE_LABEL, color=self.color)
        height_tag.next_to(ax.c2p(0.5, 2.0), RIGHT, 0.2).shift(DOWN * 0.45)
        with self.narrate(
            "A density has two rules of its own. It is never negative, and the whole area under it is exactly 1. "
            "That area plays the part that adding to 1 plays for a mass function. "
            "Now suppose the bus comes every half minute, so your wait is spread over only half a minute. "
            "The area must still be 1, so the density has to rise to 2. "
            "A density of 2 is not a probability of 2. "
            "Only the area under the curve, over some range, is a probability."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), Create(one), run_time=0.8)
            self.add(live)
            self.play(FadeIn(live), Write(f1), run_time=0.8)
            self.play(Write(f2), run_time=0.9)
            t.wait_until("Now suppose")
            self.play(w.animate.set_value(0.5), run_time=3.0, rate_func=smooth)
            t.wait_until("The area must")
            self.play(FadeIn(area_tag), FadeIn(height_tag), run_time=0.7)
            t.wait_until("Only the area")
            self.play(FadeIn(n), run_time=0.8)

    def smooth_f(self):
        self.slide("smooth-f", "A distribution function with no jumps", book_section="s-the-idea")
        top = kit.axes([0, 12, 1], [0, 0.15, 0.05], width=7.4, height=1.5, x_numbers=[0, 2, 4, 6, 8, 10, 12])
        bottom = kit.axes([0, 12, 1], [0, 1.1, 0.25], width=7.4, height=2.5, x_numbers=[0, 2, 4, 6, 8, 10, 12],
                          x_label=r"\text{minutes}")
        ylab = self.y_ticks(bottom, [0, 0.5, 1], ["0", r"\tfrac12", "1"])
        tname = kit.math_label(r"f(x)", size=th.SIZE_LABEL, color=self.color)
        bname = kit.math_label(r"F(x)", size=th.SIZE_LABEL, color=self.color)
        plots = VGroup(VGroup(top, tname), VGroup(bottom, ylab, bname)).arrange(DOWN, buff=0.5)
        n1 = kit.prose(r"$F(x)$ is the area under $f$ from the far left up to $x$.", size=th.SIZE_SMALL,
                       color=th.INK_2, width=4.3)
        n2 = kit.prose(r"No single point carries probability, so $F$ rises smoothly, with no jumps.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=4.3)
        right = VGroup(n1, n2).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plots, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        tname.next_to(top.c2p(10, 0.1), UR, 0.08)
        bname.next_to(bottom.c2p(1.2, 1.0), RIGHT, 0.1)
        dens = kit.density(top, lambda x: 0.1, x_range=[0, 10], color=self.color, fill_opacity=0.08)
        edge = Line(top.c2p(10, 0), top.c2p(10, 0.1), color=self.color, stroke_width=th.STROKE_CURVE)
        x = ValueTracker(0.001)
        shade = always_redraw(lambda: Rectangle(
            width=max(top.c2p(x.get_value(), 0)[0] - top.c2p(0, 0)[0], 1e-3),
            height=top.c2p(0, 0.1)[1] - top.c2p(0, 0)[1],
            fill_color=self.color, fill_opacity=0.4, stroke_width=0,
        ).move_to(top.c2p(0, 0), aligned_edge=DL))
        ramp = always_redraw(lambda: Line(bottom.c2p(0, 0), bottom.c2p(x.get_value(), x.get_value() / 10),
                                          color=self.color, stroke_width=th.STROKE_CURVE))
        tip = always_redraw(lambda: Dot(bottom.c2p(x.get_value(), x.get_value() / 10), radius=0.07,
                                        color=self.color))
        flat = Line(bottom.c2p(10, 1), bottom.c2p(12, 1), color=self.color, stroke_width=th.STROKE_CURVE)
        m5 = Dot(bottom.c2p(5, 0.5), radius=0.07, color=self.colors[1])
        g5 = DashedLine(bottom.c2p(5, 0), bottom.c2p(5, 0.5), color=self.colors[1], stroke_width=2)
        t5 = kit.math_label(r"F(5) = 0.5", size=th.SIZE_LABEL, color=self.colors[1]).next_to(m5, RIGHT, 0.15)
        t5.shift(DOWN * 0.15)
        with self.narrate(
            "The distribution function still makes sense for a continuous variable. "
            "F of x is still the chance of landing at or below x, and now it is the area under the density "
            "from the far left up to x. "
            "Sweep x to the right, and the shaded area grows. "
            "At 5 minutes, half the area is behind you, so F of 5 is one half. "
            "By 10 minutes, F has reached 1. "
            "Unlike the dice staircase, it climbs without a single jump, because no single point carries "
            "any probability of its own."
        ) as t:
            self.play(Create(top), FadeIn(dens), Create(edge), FadeIn(tname), Create(bottom), FadeIn(ylab),
                      FadeIn(bname), run_time=1.0)
            t.wait_until("F of x is still")
            self.play(FadeIn(n1), run_time=0.7)
            t.wait_until("Sweep x")
            self.add(shade, ramp, tip)
            self.play(x.animate.set_value(5), run_time=t.until("At 5 minutes") + 0.4, rate_func=linear)
            self.play(Create(g5), FadeIn(m5), FadeIn(t5), run_time=0.7)
            t.wait_until("By 10 minutes")
            self.play(x.animate.set_value(10), run_time=1.6, rate_func=linear)
            self.play(Create(flat), run_time=0.4)
            t.wait_until("Unlike the dice")
            self.play(FadeIn(n2), run_time=0.8)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Treating all 11 sums as equally likely. Count the ways, not the values.",
                r"Leaving a value out of the table, so the probabilities fall short of 1.",
                r"Reading a density value as a probability. Only area is a probability.",
                r"Mixing up $P(X = x)$, one bar, and $P(X \le x)$, the running total.",
                r"Reading probability zero as impossible, for a continuous variable.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.34,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is treating all 11 sums as equally likely. More pairs make a 7 than a 2. "
            "The second is leaving a value out of the table, say the 12, so the probabilities no longer "
            "add up to 1. "
            "The third is reading a density value as a probability. A density can be bigger than 1. "
            "The fourth is mixing up landing exactly on x with landing at or below it: one bar, against a "
            "running total. "
            "And the fifth is treating probability zero as impossible, for a continuous variable."
        ) as t:
            for i, cue in enumerate(["The first", "The second", "The third", "The fourth", "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
