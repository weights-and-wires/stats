"""Chapter 2, school tier: centre, spread, and shape of one variable.

Teaches from content/chapters/02-summarising-one-variable/school.md, with its
reading-challenge data 8, 10, 10, 10, 12, 13, 14, 15, 16, 17, 18, 97.

Numbers (checked with numpy): sum 240, mean 20, median 13.5, mode 10;
histogram counts in bins of 10 from 5: 7, 4, then 0 up to 95, then 1.
Deviations from 20: eleven negatives summing to -77, and +77 for the 97.
Sum of squared deviations 6576, of which 77^2 = 5929 (90.2%);
s^2 = 6576/12 = 548, s = 23.41. Without the 97: sum 143, mean 13, median
13, squared deviations sum to 108, s^2 = 108/11 = 9.82, s = 3.13.
Q1 = 10, Q3 = 16.5, IQR = 6.5; fences 10 - 9.75 = 0.25 and
16.5 + 9.75 = 26.25. Range 97 - 8 = 89.

The two-class illustration is made up for the slide: class A (55, 57, 58,
59, 60, 60, 61, 62, 63, 65) and class B (0, 25, 40, 55, 60, 65, 75, 90, 90,
100) both have mean 60; ranges 10 and 100.
"""

from manim import *

import kit
from kit import theme as th

DATA = [8, 10, 10, 10, 12, 13, 14, 15, 16, 17, 18, 97]


def dot_plot(ax, values, color, radius=0.05, gap=0.02, base=0.0):
    """Dots at their exact values; repeated values stack upwards."""
    group = VGroup()
    seen: dict[float, int] = {}
    for v in values:
        c = seen.get(v, 0)
        seen[v] = c + 1
        p = ax.c2p(v, base) + UP * (radius + 0.04 + c * (2 * radius + gap))
        group.add(Dot(p, radius=radius, color=color, stroke_width=0))
    return group


def box_plot(ax, lo, q1, med, q3, hi, y, height, color):
    """A horizontal box plot at axis height `y`, `height` in scene units."""
    yc = ax.c2p(0, y)[1]
    x = lambda v: ax.c2p(v, 0)[0]
    box = Rectangle(width=x(q3) - x(q1), height=height, stroke_color=color, stroke_width=3,
                    fill_color=color, fill_opacity=0.15).move_to([(x(q1) + x(q3)) / 2, yc, 0])
    mid = Line([x(med), yc - height / 2, 0], [x(med), yc + height / 2, 0], color=color, stroke_width=4)
    left = Line([x(lo), yc, 0], [x(q1), yc, 0], color=color, stroke_width=3)
    right = Line([x(q3), yc, 0], [x(hi), yc, 0], color=color, stroke_width=3)
    caps = VGroup(Line([x(lo), yc - height / 4, 0], [x(lo), yc + height / 4, 0], color=color, stroke_width=3),
                  Line([x(hi), yc - height / 4, 0], [x(hi), yc + height / 4, 0], color=color, stroke_width=3))
    g = VGroup(box, mid, left, right, caps)
    g.box, g.mid, g.left, g.right, g.caps = box, mid, left, right, caps
    return g


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration="Summarising one variable. Which few numbers can stand in for a thousand?"
        )
        self.reading_club()
        self.histogram()
        self.three_centres()
        self.same_centre()
        self.why_square()
        self.quartiles()
        self.outlier_rule()
        self.outlier_effect()
        self.squared_deviations()
        self.mistakes()
        self.closing_slide(
            [
                r"Look at the shape first: symmetric, or skewed left or right.",
                r"Centre: mean, median, mode. The median resists a stray value.",
                r"Spread: range, variance, standard deviation, and the IQR.",
                r"The 1.5 IQR rule flags a value to check, not to delete.",
            ],
            narration=(
                "Here is what to keep. Look at the shape before you compute anything. "
                "For centre: mean, median, and mode; only the median shrugs off a stray extreme. "
                "For spread: range, variance, standard deviation, and the IQR; only the IQR ignores the tails. "
                "The 1.5 IQR rule flags a value to check, not to delete. "
                "Next: how two quantities move together."
            ),
            stepping_up=(
                r"The undergraduate lecture treats each summary as an estimator, divides the variance by "
                r"$n - 1$, and measures robustness with the breakdown point."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def data_axis(self, width=11.5, numbers=True):
        return kit.axes([0, 100, 10], [0, 1, 0.5], width=width, height=1.0, show_y_axis=False,
                        x_numbers=list(range(0, 101, 10)) if numbers else None)

    def reading_club(self):
        self.slide("reading-club", "Twelve numbers, one question", book_section="s-the-idea")
        nums = VGroup(*[kit.math_label(str(v), size=th.SIZE_BODY, color=th.INK_2) for v in DATA])
        nums.arrange(RIGHT, buff=0.42)
        nums[-1].set_color(self.colors[1])
        ax = self.data_axis()
        unit = kit.label("pages read", size=th.SIZE_LABEL, color=th.INK_3)
        col = VGroup(nums, ax).arrange(DOWN, buff=1.2)
        self.place(col)
        unit.next_to(ax, DOWN, buff=0.55).align_to(ax, RIGHT)
        dots = dot_plot(ax, DATA, self.color, radius=0.06)
        dots[-1].set_color(self.colors[1])
        ask = kit.prose(r"\textit{So how did the class do?}", size=th.SIZE_BODY, color=th.INK_3, width=None)
        ask.next_to(ax, UP, buff=0.35).shift(RIGHT * 2.2)
        with self.narrate(
            "Your school's reading club tracked how many pages each of 12 students read during challenge week. "
            "The numbers run from 8 to 18, and then there is a 97, because one student read almost a whole "
            "novel. "
            "Put them on a line, and eleven sit together at the low end while one sits far away. "
            "Someone asks, so how did the class do? "
            "You cannot read out 12 numbers and call that an answer. "
            "You need one or two numbers that stand in for all twelve."
        ) as t:
            self.play(LaggedStart(*[FadeIn(n, shift=DOWN * 0.1) for n in nums], lag_ratio=0.12), run_time=2.0)
            t.wait_until("Put them on a line")
            self.play(Create(ax), FadeIn(unit), run_time=0.8)
            self.play(LaggedStart(*[TransformFromCopy(n, d) for n, d in zip(nums, dots)], lag_ratio=0.08),
                      run_time=2.0)
            t.wait_until("Someone asks")
            self.play(FadeIn(ask), run_time=0.8)

    def histogram(self):
        self.slide("histogram", "Look at the shape first", book_section="s-the-idea")
        rows = [["5--15", "7"], ["15--25", "4"], ["25--95", "0"], ["95--105", "1"]]
        tab = kit.table(rows, header=["Pages read", "Frequency"], align=["l", "r"])
        ax = kit.axes([5, 105, 10], [0, 8, 2], width=6.4, height=2.6, x_numbers=list(range(5, 106, 20)),
                      y_numbers=[0, 2, 4, 6, 8])
        unit = kit.label("pages", size=th.SIZE_LABEL, color=th.INK_3)
        plot = VGroup(ax, unit)
        unit.next_to(ax, DOWN, buff=0.12).align_to(ax, RIGHT)
        top = VGroup(tab, plot).arrange(RIGHT, buff=0.7)
        # Three shape icons.
        shapes = VGroup()
        icon_fs = [
            ("left-skewed", lambda x: stats_beta(x, 5, 2)),
            ("symmetric", lambda x: stats_beta(x, 4, 4)),
            ("right-skewed", lambda x: stats_beta(x, 2, 5)),
        ]
        for name, f in icon_fs:
            a = kit.axes([0, 1, 0.5], [0, 2.6, 1], width=2.2, height=0.8, show_y_axis=False)
            a.x_axis.set_opacity(0.6)
            d = kit.density(a, f, x_range=[0.001, 0.999], color=self.color, fill_opacity=0.15)
            lab = kit.label(name, size=th.SIZE_LABEL, color=th.INK_3).next_to(a, DOWN, buff=0.12)
            shapes.add(VGroup(a, d, lab))
        shapes.arrange(RIGHT, buff=0.9)
        col = VGroup(top, shapes).arrange(DOWN, buff=0.5)
        self.place(col)
        counts = [7, 4, 0, 0, 0, 0, 0, 0, 0, 1]
        bars = kit.bars(ax, np.arange(5, 106, 10), counts, color=self.color, fill_opacity=0.35)
        with self.narrate(
            "Before computing anything, look at how the values are spread out. "
            "Group them into bins of width 10. "
            "Seven students read between 5 and 15 pages, four between 15 and 25, and then nobody until 95. "
            "A histogram shows a tall block at the low end and one lonely bar far to the right. "
            "A longer stretch trailing right is right-skewed. "
            "Trailing left is left-skewed; balanced around the centre is symmetric."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Seven students")
            for i in range(1, 5):
                self.play(FadeIn(VGroup(*tab.cells[i])), run_time=0.35)
            t.wait_until("A histogram shows")
            self.play(Create(ax), FadeIn(unit), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.1), run_time=1.3)
            t.wait_until("A longer stretch")
            self.play(FadeIn(shapes[2], shift=UP * 0.1), run_time=0.6)
            t.wait_until("Trailing left")
            self.play(FadeIn(shapes[0], shift=UP * 0.1), FadeIn(shapes[1], shift=UP * 0.1), run_time=0.7)

    def three_centres(self):
        self.slide("three-centres", "Three measures of centre", book_section="s-the-idea")
        ax = self.data_axis()
        mean_f = kit.formula(r"\bar x = \frac{1}{n}\sum_{i=1}^{n} x_i = \frac{240}{12} = 20", size=th.SIZE_MATH_SMALL)
        med_f = kit.prose(r"\textbf{Median}: the middle of the sorted list. With 12 values, the average of the "
                          r"6th and 7th: $(13 + 14)/2 = 13.5$.", size=th.SIZE_SMALL, color=th.INK_2, width=6.2)
        mode_f = kit.prose(r"\textbf{Mode}: the most common value, 10. It also works for data that are not "
                           r"numbers.", size=th.SIZE_SMALL, color=th.INK_2, width=5.4)
        info = VGroup(mean_f, VGroup(med_f, mode_f).arrange(RIGHT, buff=0.6, aligned_edge=UP)).arrange(
            DOWN, buff=0.35, aligned_edge=LEFT)
        sig = kit.prose(r"Mean above median above mode: the signature of right skew.", size=th.SIZE_SMALL,
                        color=self.color, width=None)
        col = VGroup(info, ax, sig).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        dots = dot_plot(ax, DATA, th.INK_3, radius=0.055)
        base_y = ax.c2p(0, 0)[1]
        marks = VGroup()
        names = [("mode 10", 10, 1.15, self.colors[2]), ("median 13.5", 13.5, 0.8, self.colors[1]),
                 ("mean 20", 20, 0.45, self.color)]
        for text, v, h, c in names:
            line = Line([ax.c2p(v, 0)[0], base_y, 0], [ax.c2p(v, 0)[0], base_y + h, 0], color=c, stroke_width=3)
            lab = kit.label(text, size=th.SIZE_LABEL, color=c, weight=SEMIBOLD).next_to(line.get_top(), RIGHT,
                                                                                         buff=0.1)
            marks.add(VGroup(line, lab))
        fulcrum = Triangle(color=self.color, fill_color=self.color, fill_opacity=1, stroke_width=0).scale(0.13)
        fulcrum.move_to([ax.c2p(20, 0)[0], base_y - 0.14, 0])
        with self.narrate(
            "Three ways to say where the data is centred. "
            "The mean is 240 over 12, which is 20 pages. "
            "Every value gets an equal vote, so the 97 pulls the balance point right. "
            "The median is the middle of the sorted list: average of 13 and 14, so 13.5. "
            "It does not care how large the largest value is. "
            "The mode is the most common value, here 10. "
            "Mean above median above mode is the signature of right-skewed data."
        ) as t:
            self.play(Create(ax), FadeIn(dots), run_time=0.8)
            t.wait_until("The mean is")
            self.play(Write(mean_f), run_time=1.0)
            t.wait_until("Every value gets")
            self.play(FadeIn(fulcrum, shift=UP * 0.1), Create(marks[2][0]), FadeIn(marks[2][1]), run_time=0.9)
            t.wait_until("The median is")
            self.play(FadeIn(med_f), Create(marks[1][0]), FadeIn(marks[1][1]), run_time=0.9)
            t.wait_until("The mode is")
            self.play(FadeIn(mode_f), Create(marks[0][0]), FadeIn(marks[0][1]), run_time=0.9)
            t.wait_until("Mean above median")
            self.play(FadeIn(sig), run_time=0.7)

    def same_centre(self):
        self.slide("same-centre", "Same centre, different spread", book_section="s-the-idea")
        a_vals = [55, 57, 58, 59, 60, 60, 61, 62, 63, 65]
        b_vals = [0, 25, 40, 55, 60, 65, 75, 90, 90, 100]
        ax_a = kit.axes([0, 100, 10], [0, 1, 0.5], width=10.5, height=0.8, show_y_axis=False)
        ax_b = kit.axes([0, 100, 10], [0, 1, 0.5], width=10.5, height=0.8, show_y_axis=False,
                        x_numbers=list(range(0, 101, 10)))
        axes_col = VGroup(ax_a, ax_b).arrange(DOWN, buff=1.0)
        rng_f = kit.formula(r"\text{range} = \max(x_i) - \min(x_i)", size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"Easy to compute, easy to misread: it depends on only two values.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        foot = VGroup(rng_f, note).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        col = VGroup(axes_col, foot).arrange(DOWN, buff=0.8, aligned_edge=LEFT)
        self.place(col)
        col.shift(DOWN * 0.2)
        la = kit.label("Class A", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        lb = kit.label("Class B", size=th.SIZE_LABEL, color=self.colors[1], weight=SEMIBOLD)
        la.next_to(ax_a, UP, buff=0.05).align_to(ax_a, LEFT)
        lb.next_to(ax_b, UP, buff=0.05).align_to(ax_b, LEFT)
        da = dot_plot(ax_a, a_vals, self.color, radius=0.07)
        db = dot_plot(ax_b, b_vals, self.colors[1], radius=0.07)
        mean_line = DashedLine(ax_b.c2p(60, 0), ax_a.c2p(60, 1.3), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        mean_tag = kit.label("both means: 60", size=th.SIZE_LABEL, color=th.INK_2).next_to(mean_line, UP, buff=0.08)
        ra = kit.label("range 10", size=th.SIZE_LABEL, color=self.color).next_to(ax_a.c2p(65, 0.5), RIGHT, buff=0.3)
        rb = kit.label("range 100", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax_b.c2p(100, 0.9), UP,
                                                                                     buff=0.08).shift(LEFT * 0.4)
        with self.narrate(
            "Centre alone hides how consistent the data is. "
            "Here are two classes with the same average score, 60. "
            "One class clusters within five marks of it. "
            "The other spans from zero to a hundred. "
            "You need a number for spread. "
            "The simplest is the range: the largest value minus the smallest. "
            "It is easy to compute and easy to misread, because it depends on only two data points."
        ) as t:
            self.play(Create(ax_a), Create(ax_b), FadeIn(la), FadeIn(lb), run_time=0.8)
            t.wait_until("Here are two classes")
            self.play(Create(mean_line), FadeIn(mean_tag), run_time=0.8)
            t.wait_until("One class clusters")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in da], lag_ratio=0.1), run_time=1.2)
            t.wait_until("The other spans")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in db], lag_ratio=0.1), run_time=1.2)
            t.wait_until("The simplest is")
            self.play(Write(rng_f), FadeIn(ra), FadeIn(rb), run_time=1.2)
            t.wait_until("It is easy")
            self.play(FadeIn(note), run_time=0.8)

    def why_square(self):
        self.slide("why-square", "Why the deviations are squared", book_section="s-the-formulas-you-need")
        devs = [v - 20 for v in DATA]
        ax = kit.axes([0, 12.5, 1], [-20, 80, 20], width=6.4, height=4.2, y_numbers=[-20, 0, 20, 40, 60, 80],
                      y_label=r"x_i - \bar x")
        zero = Line(ax.c2p(0, 0), ax.c2p(12.5, 0), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        ax.x_axis.set_opacity(0)
        right = VGroup(
            kit.prose(r"Deviations from the mean always cancel: $-77 + 77 = 0$.", size=th.SIZE_SMALL,
                      color=th.INK_2, width=5.2),
            kit.prose(r"Squaring makes each one positive, so spread in either direction adds up.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=5.2),
            kit.formula(r"s^2 = \frac{1}{n}\sum_{i=1}^{n} (x_i - \bar x)^2", size=th.SIZE_MATH_SMALL),
            kit.formula(r"s = \sqrt{s^2}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"The square root returns to pages, not pages squared.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=5.2),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, zero), right).arrange(RIGHT, buff=0.6)
        self.place(row)
        bars = VGroup()
        for i, d in enumerate(devs):
            x0 = i + 0.6
            p0, p1 = ax.c2p(x0 - 0.35, 0), ax.c2p(x0 + 0.35, d)
            c = self.colors[1] if d > 0 else self.color
            r = Rectangle(width=p1[0] - p0[0], height=abs(p1[1] - p0[1]), fill_color=c, fill_opacity=0.5,
                          stroke_color=c, stroke_width=1.5)
            r.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
            bars.add(r)
        neg = kit.math_label(r"\text{sum} = -77", size=th.SIZE_LABEL, color=self.color)
        neg.next_to(VGroup(*bars[:11]), DOWN, buff=0.15)
        pos = kit.math_label(r"+77", size=th.SIZE_LABEL, color=self.colors[1]).next_to(bars[11], LEFT, buff=0.12)
        with self.narrate(
            "The variance measures typical squared distance from the mean. "
            "Why squared? "
            "Here is each value's deviation from 20. "
            "The eleven below add to minus 77; the 97 alone is 77 above. "
            "They cancel, so averaging plain deviations always gives zero. "
            "Squaring makes every deviation positive, so spread adds up. "
            "Average the squares for the variance. "
            "Take the square root, and the standard deviation is back in pages."
        ) as t:
            t.wait_until("Here is each")
            self.play(Create(ax), Create(zero), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, UP if d < 0 else DOWN) for b, d in zip(bars, devs)],
                                  lag_ratio=0.08), run_time=1.6)
            t.wait_until("The eleven below")
            self.play(FadeIn(neg), FadeIn(pos), run_time=0.7)
            t.wait_until("They cancel")
            self.play(FadeIn(right[0]), run_time=0.6)
            t.wait_until("Squaring makes")
            self.play(FadeIn(right[1]), run_time=0.6)
            t.wait_until("Average the squares")
            self.play(Write(right[2]), run_time=0.9)
            t.wait_until("Take the square root")
            self.play(Write(right[3]), FadeIn(right[4]), run_time=0.9)

    def quartiles(self):
        self.slide("quartiles", "Quartiles and the five-number summary", book_section="s-the-idea")
        cells = VGroup()
        for v in DATA:
            box = Square(side_length=0.72, stroke_color=th.RULE_STRONG, stroke_width=2, fill_color=th.RAISE,
                         fill_opacity=1)
            num = kit.math_label(str(v), size=th.SIZE_SMALL, color=th.INK_2).move_to(box)
            cells.add(VGroup(box, num))
        cells.arrange(RIGHT, buff=0.12)
        ax = self.data_axis(width=11.0)
        five = kit.table([["8", "10", "13.5", "16.5", "97"]], header=["min", "$Q_1$", "median", "$Q_3$", "max"],
                         align="c", col_gap=0.9)
        iqr = kit.formula(r"\text{IQR} = Q_3 - Q_1 = 16.5 - 10 = 6.5", size=th.SIZE_MATH_SMALL, color=self.color)
        bottom = VGroup(five, iqr).arrange(RIGHT, buff=0.9)
        col = VGroup(cells, ax, bottom).arrange(DOWN, buff=0.75)
        self.place(col)

        def divider(i, color, h=1.0):
            x = (cells[i - 1].get_right()[0] + cells[i].get_left()[0]) / 2
            yc = cells.get_center()[1]
            return Line([x, yc - h / 2, 0], [x, yc + h / 2, 0], color=color, stroke_width=4)

        d_med = divider(6, self.colors[1], 1.1)
        d_q1 = divider(3, self.color, 0.9)
        d_q3 = divider(9, self.color, 0.9)
        t_med = kit.math_label(r"13.5", size=th.SIZE_LABEL, color=self.colors[1]).next_to(d_med, UP, buff=0.08)
        t_q1 = kit.math_label(r"Q_1 = 10", size=th.SIZE_LABEL, color=self.color).next_to(d_q1, UP, buff=0.08)
        t_q3 = kit.math_label(r"Q_3 = 16.5", size=th.SIZE_LABEL, color=self.color).next_to(d_q3, UP, buff=0.08)
        bp = box_plot(ax, 8, 10, 13.5, 16.5, 97, 0.55, 0.5, self.color)
        with self.narrate(
            "The median splits the sorted data into a lower half and an upper half. "
            "Split each half again to get the quartiles. "
            "Q1 is the median of the lower half, 10. "
            "Q3 is the median of the upper half, 16.5. "
            "Those five numbers are the five-number summary. "
            "As a box plot, the box holds the middle half. "
            "Its width is the IQR, 6.5 pages, which barely reacts to a stray extreme."
        ) as t:
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.1) for c in cells], lag_ratio=0.06), run_time=1.2)
            self.play(Create(d_med), FadeIn(t_med), run_time=0.7)
            t.wait_until("Q1 is the median")
            self.play(Create(d_q1), FadeIn(t_q1), run_time=0.6)
            t.wait_until("Q3 is the median")
            self.play(Create(d_q3), FadeIn(t_q3), run_time=0.6)
            t.wait_until("Those five numbers")
            self.play(FadeIn(five), run_time=0.7)
            t.wait_until("As a box plot")
            self.play(Create(ax), run_time=0.5)
            self.play(Create(bp), run_time=1.0)
            t.wait_until("Its width")
            self.play(Write(iqr), run_time=0.9)

    def outlier_rule(self):
        self.slide("outlier-rule", "The 1.5 IQR rule for outliers", book_section="s-the-formulas-you-need")
        fences = kit.formula(r"Q_1 - 1.5 \times \text{IQR}", r"\quad \text{and} \quad", r"Q_3 + 1.5 \times \text{IQR}",
                             size=th.SIZE_MATH_SMALL)
        calc = kit.formula(r"10 - 9.75 = 0.25", r"\qquad", r"16.5 + 9.75 = 26.25", size=th.SIZE_MATH_SMALL,
                           color=self.color)
        ax = self.data_axis(width=11.5)
        note = kit.prose(r"An outlier is a flag to check, not a verdict that the value is wrong.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(fences, calc, ax, note).arrange(DOWN, buff=0.5)
        ax.shift(DOWN * 0.5)
        note.shift(DOWN * 0.4)
        self.place(col)
        calc[0].move_to([fences[0].get_center()[0], calc.get_center()[1], 0])
        calc[2].move_to([fences[2].get_center()[0], calc.get_center()[1], 0])
        bp = box_plot(ax, 8, 10, 13.5, 16.5, 97, 0.55, 0.5, self.color)
        bp_new = box_plot(ax, 8, 10, 13.5, 16.5, 18, 0.55, 0.5, self.color)
        lo = DashedLine(ax.c2p(0.25, 0), ax.c2p(0.25, 1.4), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        hi = DashedLine(ax.c2p(26.25, 0), ax.c2p(26.25, 1.4), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        hi_tag = kit.math_label(r"26.25", size=th.SIZE_LABEL, color=th.INK_2).next_to(hi, UP, buff=0.06)
        lo_tag = kit.math_label(r"0.25", size=th.SIZE_LABEL, color=th.INK_2).next_to(lo, UP, buff=0.06)
        out = Dot(ax.c2p(97, 0.55), radius=0.1, color=th.BAD)
        out_tag = kit.label("97: outlier", size=th.SIZE_LABEL, color=th.BAD, weight=SEMIBOLD)
        out_tag.next_to(out, UP, buff=0.15)
        with self.narrate(
            "An outlier sits unusually far from the rest. "
            "The rule: take 1.5 times the IQR, and mark fences that far below Q1 and above Q3. "
            "Here that is 9.75, so the fences sit at 0.25 and 26.25. "
            "The 97 sits far outside the upper fence. "
            "The whisker stops at 18, and the 97 is drawn on its own. "
            "An outlier is a flag to check, not a verdict that the value is wrong."
        ) as t:
            self.play(Create(ax), Create(bp), run_time=0.9)
            t.wait_until("The rule")
            self.play(Write(fences), run_time=1.0)
            t.wait_until("Here that is")
            self.play(FadeIn(calc), Create(lo), Create(hi), FadeIn(lo_tag), FadeIn(hi_tag), run_time=1.0)
            t.wait_until("The 97 sits")
            self.play(FadeIn(out, scale=0.5), FadeIn(out_tag), run_time=0.7)
            t.wait_until("The whisker stops")
            self.play(Transform(bp, bp_new), run_time=1.0)
            t.wait_until("An outlier is a flag")
            self.play(FadeIn(note), run_time=0.7)

    def outlier_effect(self):
        self.slide("outlier-effect", "Drop one value: the mean moves, the median barely does",
                   book_section="s-a-worked-example")
        ax = self.data_axis(width=11.5)
        tab = kit.table(
            [["All 12", r"$240/12 = 20$", "13.5"], ["Without the 97", r"$143/11 = 13$", "13"],
             ["Change", r"$-7$ pages", r"$-0.5$ pages"]],
            header=["", "Mean", "Median"], align=["l", "r", "r"], col_gap=0.9,
        )
        col = VGroup(tab, ax).arrange(DOWN, buff=1.9)
        self.place(col)
        dots = dot_plot(ax, DATA, th.INK_3, radius=0.055)
        dots[-1].set_color(self.colors[1])
        base_y = ax.c2p(0, 0)[1]

        def marker(v, h, color, text):
            line = Line([ax.c2p(v, 0)[0], base_y, 0], [ax.c2p(v, 0)[0], base_y + h, 0], color=color, stroke_width=3)
            lab = kit.label(text, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD).next_to(line.get_top(), RIGHT,
                                                                                             buff=0.1)
            return VGroup(line, lab)

        mean_m = marker(20, 0.6, self.color, "mean 20")
        med_m = marker(13.5, 1.05, self.colors[1], "median 13.5")
        mean_after = marker(13, 0.6, self.color, "mean 13")
        med_after = marker(13, 1.05, self.colors[1], "median 13")
        with self.narrate(
            "Now the worked example, and the most useful experiment in the chapter. "
            "With all 12 values, the mean is 20 pages and the median is 13.5. "
            "Drop the 97. The remaining 11 values sum to 143, so the mean falls to 13. "
            "The median becomes the sixth of the eleven values, also 13. "
            "Removing one value out of twelve dropped the mean by seven pages, but the median by only half a page. "
            "Dropping the largest value hardly changes which value sits in the middle."
        ) as t:
            self.play(Create(ax), FadeIn(dots), run_time=0.8)
            t.wait_until("With all 12")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      Create(mean_m[0]), FadeIn(mean_m[1]), Create(med_m[0]), FadeIn(med_m[1]), run_time=1.2)
            t.wait_until("Drop the 97")
            self.play(dots[-1].animate.shift(UP * 1.2).set_opacity(0), run_time=0.8)
            self.play(Transform(mean_m, mean_after), run_time=1.4)
            t.wait_until("The median becomes")
            self.play(Transform(med_m, med_after), FadeIn(VGroup(*tab.cells[2])), run_time=1.0)
            t.wait_until("Removing one value")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.8)

    def squared_deviations(self):
        self.slide("squared-deviations", "One student, 90% of the variance", book_section="s-a-worked-example")
        devs = [abs(v - 20) for v in DATA]
        unit = 0.05  # scene units per page of deviation
        squares = VGroup()
        for d in devs[:-1]:
            squares.add(Square(side_length=d * unit, fill_color=self.color, fill_opacity=0.45,
                               stroke_color=self.color, stroke_width=1.5))
        small = VGroup(*squares).arrange(RIGHT, buff=0.08, aligned_edge=DOWN)
        big = Square(side_length=77 * unit, fill_color=self.colors[1], fill_opacity=0.35,
                     stroke_color=self.colors[1], stroke_width=2)
        pic = VGroup(small, big).arrange(RIGHT, buff=0.4, aligned_edge=DOWN)
        big_tag = kit.math_label(r"77^2 = 5929", size=th.SIZE_SMALL, color=self.colors[1]).move_to(big)
        small_tag = kit.math_label(r"\text{the other 11: } 647", size=th.SIZE_LABEL, color=self.color)
        small_tag.next_to(small, UP, buff=0.2)
        steps = kit.Derivation(
            [
                r"s^2 &= \frac{6576}{12} = 548",
                r"s &\approx 23.4 \text{ pages}",
                r"s_{\text{no outlier}} &= \sqrt{108/11} \approx 3.1",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        share = kit.prose(r"$5929/6576$: over 90\% from one value.", size=th.SIZE_SMALL, color=th.INK_3,
                          width=4.2)
        right = VGroup(steps, share).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(VGroup(pic, big_tag, small_tag), right).arrange(RIGHT, buff=0.6)
        self.place(row)
        verdict = kit.prose(r"Report the median, 13.5 pages, as typical, and flag the 97 as outstanding.",
                            size=th.SIZE_SMALL, color=self.color, width=None)
        verdict.next_to(row, DOWN, buff=0.4)
        if verdict.get_bottom()[1] < th.SAFE_BOTTOM:
            VGroup(row, verdict).shift(UP * (th.SAFE_BOTTOM + 0.05 - verdict.get_bottom()[1]))
        with self.narrate(
            "Spread tells the same story more loudly. "
            "Draw each squared deviation as a square. "
            "The eleven ordinary students give small squares. "
            "The 97 gives this one: 77 squared is 5929. "
            "Together they make 6576, so the variance is 548 and s is about 23.4. "
            "Over 90 percent came from one value. "
            "Without the 97, s falls to about 3.1 pages. "
            "Report the median, 13.5, as typical, and flag the 97 as outstanding."
        ) as t:
            t.wait_until("The eleven ordinary")
            self.play(LaggedStart(*[GrowFromEdge(s, DOWN) for s in squares], lag_ratio=0.08), FadeIn(small_tag),
                      run_time=1.2)
            t.wait_until("The 97 gives")
            self.play(GrowFromEdge(big, DOWN), run_time=1.0)
            self.play(FadeIn(big_tag), run_time=0.4)
            t.wait_until("Together they make")
            self.play(steps.show(0), run_time=0.8)
            self.play(steps.show(1), run_time=0.7)
            t.wait_until("Over 90 percent")
            self.play(FadeIn(share), run_time=0.7)
            t.wait_until("Without the 97")
            self.play(steps.show(2), big.animate.set_opacity(0.12), big_tag.animate.set_opacity(0.4), run_time=0.9)
            t.wait_until("Report the median")
            self.play(FadeIn(verdict), run_time=0.7)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Reporting the mean for skewed data with an outlier. A mean of 20 pages describes nobody here.",
                r"Confusing the range with the IQR. The range, 89, is the outlier talking; the IQR, 6.5, "
                r"describes the middle half.",
                r"Reporting the variance as a spread. It is in pages squared; take the square root first.",
                r"Treating ``outlier'' as ``mistake''. Deleting a genuine value without checking misleads.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.4,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four mistakes to avoid. "
            "The first is reporting the mean for skewed data with an outlier: a mean of 20 pages describes "
            "nobody in this class well. "
            "The second is confusing the range with the interquartile range. The range, 89, is dominated by the "
            "outlier, while the IQR, 6.5, describes the consistent middle half. "
            "The third is reporting the variance as a spread, when it is in pages squared. "
            "And the fourth is treating outlier as a synonym for mistake. The rule flags a value as unusual, "
            "not as wrong."
        ) as t:
            for i, cue in enumerate(["The first is", "The second is", "The third is", "And the fourth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)


def stats_beta(x, a, b):
    """Beta density, for the shape icons."""
    from scipy import stats

    return stats.beta.pdf(x, a, b)
