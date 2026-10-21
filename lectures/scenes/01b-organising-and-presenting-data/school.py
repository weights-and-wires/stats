"""Chapter 1b, school tier: organising and presenting data.

Teaches from content/chapters/01b-organising-and-presenting-data/school.md.
Numbers (checked with numpy): the 30 sorted commute times have median
(21 + 22)/2 = 21.5, Q1 = 15 (8th value), Q3 = 30 (23rd value), IQR = 15,
fences 15 - 22.5 = -7.5 and 30 + 22.5 = 52.5; the largest value inside the
fence is 45, so 70 is the outlier. Transport counts 6, 9, 12, 3 (n = 30) give
sector angles 72, 108, 144, 36 degrees. Class frequencies for 0-10, 10-20,
20-30, 30-40, 40-80 are 3, 9, 10, 4, 4; densities 0.3, 0.9, 1.0, 0.4, 0.1;
less-than counts 3, 12, 22, 26, 30; at-least counts 30, 27, 18, 8, 4. The
ogives cross at height 15 at 20 + (3/10) x 10 = 23. Shop sales 96,000 and
98,000: ratio 1.0208, about 2% more; truncated bars (axis at 95,000) are in
the ratio 1 : 3.
"""

from manim import *
import numpy as np

import kit
from kit import theme as th

TIMES = [5, 7, 8, 10, 12, 12, 14, 15, 15, 16, 18, 18, 20, 20, 21, 22, 22, 24, 25, 25,
         26, 28, 30, 32, 35, 36, 40, 42, 45, 70]
assert len(TIMES) == 30 and np.median(TIMES) == 21.5
Q1, MED, Q3 = 15, 21.5, 30
assert np.median(TIMES[:15]) == Q1 and np.median(TIMES[15:]) == Q3
EDGES = [0, 10, 20, 30, 40, 80]
FREQ = [3, 9, 10, 4, 4]
assert list(np.histogram(TIMES, EDGES)[0]) == FREQ
DENS = [f / (b - a) for f, a, b in zip(FREQ, EDGES[:-1], EDGES[1:])]
LESS = [0, 3, 12, 22, 26, 30]
MORE = [30, 27, 18, 8, 4, 0]


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Organising and presenting data. "
                "Before you summarise a pile of numbers, how do you see its shape?"
            )
        )
        self.pile()
        self.categories()
        self.stem_leaf()
        self.histogram()
        self.ogive()
        self.five_numbers()
        self.box_plot()
        self.misleading()
        self.mistakes()
        self.closing_slide(
            [
                r"Sort and count first: a frequency table feeds every chart.",
                r"Histogram height is frequency density, so area is frequency.",
                r"An ogive reads the median at height $n/2$.",
                r"A box plot shows the middle half and flags outliers.",
            ],
            narration=(
                "Here is what to keep. Sort and count first, because every chart is drawn from a frequency table. "
                "In a histogram, height is frequency density, so area shows the frequency. "
                "An ogive reads the median at height n over 2. "
                "A box plot shows the middle half of the data and flags the outliers. "
                "Then check every chart against its numbers. "
                "The next chapter asks which few numbers can stand in for the whole shape."
            ),
            stepping_up=(
                r"The undergraduate level turns the ogive into the empirical distribution function "
                r"and gives quartiles exact definitions."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def pile(self):
        self.slide("the-pile", "A pile of raw values", book_section="s-the-idea")
        raw = kit.prose(r"22, \ 8, \ 45, \ 15, \ 30, \ 70, \ \dots", size=th.SIZE_BODY, width=None, color=th.INK_2)
        raw_cap = kit.label("30 commute times, in the order the forms came back", size=th.SIZE_LABEL, color=th.INK_3)
        top = VGroup(raw_cap, raw).arrange(DOWN, buff=0.2)
        root = kit.pill("Variable", th.INK_3)
        cat = kit.pill("Categorical", self.colors[0])
        num = kit.pill("Numerical", self.colors[1])
        disc = kit.pill("Discrete", self.colors[2])
        cont = kit.pill("Continuous", self.colors[3])
        ex_cat = kit.label("bus, bicycle", size=th.SIZE_LABEL, color=th.INK_3)
        ex_disc = kit.label("siblings", size=th.SIZE_LABEL, color=th.INK_3)
        ex_cont = kit.label("commute time", size=th.SIZE_LABEL, color=th.INK_3)
        cat.move_to([-4.2, -0.35, 0])
        num.move_to([2.6, -0.35, 0])
        root.move_to([-0.8, 0.55, 0])
        disc.move_to([0.4, -1.8, 0])
        cont.move_to([4.8, -1.8, 0])
        ex_cat.next_to(cat, DOWN, buff=0.3)
        ex_disc.next_to(disc, DOWN, buff=0.3)
        ex_cont.next_to(cont, DOWN, buff=0.3)
        top.move_to([0, 1.5, 0])
        edges = VGroup(*[
            Line(a.get_bottom(), b.get_top(), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
            for a, b in [(root, cat), (root, num), (num, disc), (num, cont)]
        ])
        tree = VGroup(edges, root, cat, num, disc, cont, ex_cat, ex_disc, ex_cont)
        self.place(VGroup(top, tree))
        with self.narrate(
            "Your class of 30 students fills in a survey. "
            "The forms come back in a pile, in no order at all. "
            "Reading the list tells you almost nothing, so first you sort it, count it, and draw it. "
            "Start by asking what kind of variable you have. "
            "A categorical variable puts each student in a group, such as bus or bicycle. "
            "A numerical variable is a number on a scale. "
            "It is discrete when it takes separate values, like the number of siblings, "
            "and continuous when it can take any value in a range, like a commute time."
        ) as t:
            self.play(FadeIn(top, shift=DOWN * 0.1), run_time=1.0)
            t.wait_until(3)
            self.play(FadeIn(root), run_time=0.5)
            t.wait_until(4)
            self.play(Create(edges[0]), FadeIn(cat), FadeIn(ex_cat), run_time=0.8)
            t.wait_until(5)
            self.play(Create(edges[1]), FadeIn(num), run_time=0.8)
            t.wait_until(6)
            self.play(Create(edges[2]), Create(edges[3]), FadeIn(disc), FadeIn(cont), FadeIn(ex_disc),
                      FadeIn(ex_cont), run_time=1.2)

    def categories(self):
        self.slide("categories", "Counting categories", book_section="s-the-idea")
        names = ["Walk", "Bicycle", "Bus", "Car"]
        counts = [6, 9, 12, 3]
        tab = kit.table([[str(c) for c in counts]], header=names, align="c", size=th.SIZE_SMALL - 2, col_gap=0.5)
        ax = kit.axes([0, 4, 1], [0, 14, 4], width=5.4, height=2.6, y_numbers=[0, 4, 8, 12])
        slot = 5.4 / 4
        bar_group = VGroup()
        bar_tags = VGroup()
        for i, (nm, c) in enumerate(zip(names, counts)):
            x = ax.c2p(i + 0.5, 0)[0]
            h = ax.c2p(0, c)[1] - ax.c2p(0, 0)[1]
            r = Rectangle(width=slot * 0.62, height=h, fill_color=self.colors[i], fill_opacity=0.55,
                          stroke_color=self.colors[i], stroke_width=1.5)
            r.move_to([x, ax.c2p(0, 0)[1] + h / 2, 0])
            bar_group.add(r)
            bar_tags.add(kit.label(nm, size=th.SIZE_LABEL - 4, color=th.INK_3).next_to([x, ax.c2p(0, 0)[1], 0], DOWN, buff=0.15))
        chart = VGroup(ax, bar_tags, bar_group)
        sectors = VGroup()
        angle = 90 * DEGREES
        tags = VGroup()
        radius = 1.35
        for i, c in enumerate(counts):
            a = -c / 30 * TAU
            s = Sector(radius=radius, start_angle=angle, angle=a, fill_color=self.colors[i], fill_opacity=0.6,
                       stroke_color=th.CANVAS, stroke_width=3)
            sectors.add(s)
            mid = angle + a / 2
            tag = kit.label(f"{names[i]} {round(c / 30 * 360)}°", size=th.SIZE_LABEL - 4, color=th.INK_2)
            tag.move_to(np.array([np.cos(mid), np.sin(mid), 0]) * (radius + 0.75))
            tags.add(tag)
            angle += a
        formula = kit.formula(r"\tfrac{12}{30} \times 360^\circ = 144^\circ", size=th.SIZE_MATH_SMALL, color=self.colors[2])
        pie = VGroup(sectors, tags)
        pie_col = VGroup(pie, formula).arrange(DOWN, buff=0.35)
        row = VGroup(chart, pie_col).arrange(RIGHT, buff=1.4)
        col = VGroup(tab, row).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Counting the transport answers gives a frequency table. "
            "A bar chart draws one bar per category, with gaps between the bars, "
            "because categories have no order on a scale. "
            "A pie chart shows each category's share of the whole. "
            "A sector's angle is its share of 360 degrees, so the bus gets 12 over 30 times 360, which is 144 degrees."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(tab.cells[0][0]), run_time=0.4)
            self.play(*[FadeIn(c) for c in tab.cells[0]], FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until(1)
            self.play(Create(ax), FadeIn(bar_tags), run_time=0.7)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bar_group], lag_ratio=0.25), run_time=1.6)
            t.wait_until(2)
            self.play(LaggedStart(*[FadeIn(s) for s in sectors], lag_ratio=0.3), FadeIn(tags), run_time=1.6)
            t.wait_until(3)
            self.play(Write(formula), run_time=1.2)

    def stem_leaf(self):
        self.slide("stem-and-leaf", "Stem-and-leaf: sort and display at once", book_section="s-the-idea")
        stems = {}
        for v in TIMES:
            stems.setdefault(v // 10, []).append(v % 10)
        rows = VGroup()
        for s in range(0, 8):
            leaves = " ".join(str(x) for x in stems.get(s, []))
            r = kit.label(f"{s} | {leaves}", size=th.SIZE_BODY, color=th.INK_2, font=th.MONO)
            rows.add(r)
        rows.arrange(DOWN, buff=0.16, aligned_edge=LEFT)
        key = kit.label("key: 2 | 1 means 21 minutes", size=th.SIZE_LABEL, color=th.INK_3, font=th.MONO)
        note = kit.prose(r"Turned on its side, the plot is a bar chart that keeps every value.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=4.8)
        left = VGroup(rows, key).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(left, note).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        self.place(row)
        mk = kit.mark(rows[2])
        with self.narrate(
            "Here are the 30 times, sorted. "
            "A stem-and-leaf plot sorts and displays them at once. "
            "The tens digit is the stem, and the units digit is the leaf. "
            "The 2 row holds 20, 20, 21, and so on up to 28. "
            "Turn the plot on its side and you have a bar chart that keeps every value. "
            "The lone 70 sits far from the rest."
        ) as t:
            t.wait_until(1)
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.1) for r in rows], lag_ratio=0.25), run_time=3.0)
            t.wait_until(2)
            self.play(FadeIn(key), run_time=0.6)
            t.wait_until(3)
            self.play(FadeIn(mk), run_time=0.6)
            self.bring_to_front(rows)
            t.wait_until(4)
            self.play(FadeIn(note), run_time=0.8)

    def histogram(self):
        self.slide("histogram", "Histogram: height is frequency density", book_section="s-the-formulas-you-need")
        ax = kit.axes([0, 80, 10], [0, 1.2, 0.5], width=7.6, height=3.6)
        for v in (0, 20, 40, 60, 80):
            ax.add(kit.math_label(f"{v}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, buff=0.16))
        for v in ("0", "0.5", "1.0"):
            ax.add(kit.math_label(v, size=th.SIZE_LABEL - 2).next_to(ax.c2p(0, float(v)), LEFT, buff=0.14))
        xl = kit.label("Minutes", size=th.SIZE_LABEL, color=th.INK_3)
        bars = kit.bars(ax, EDGES, DENS, color=self.color)
        wrong = kit.bars(ax, EDGES[-2:], [0.4], color=th.BAD, fill_opacity=0.35)
        wrong_tag = kit.prose(r"height $=$ frequency", size=th.SIZE_LABEL, color=th.BAD, width=None)
        plot = VGroup(ax, bars, wrong, wrong_tag)
        wrong_tag.move_to(ax.c2p(60, 0.55))
        xl.next_to(ax, DOWN, buff=0.1).align_to(ax, RIGHT)
        plot.add(xl)
        f1 = kit.formula(r"\text{frequency density} = \frac{f}{U - L}", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\frac{4}{40} = 0.1", size=th.SIZE_MATH_SMALL, color=self.color)
        note = kit.prose(r"Both end bars hold $4$ students. The wide one is spread four times as thin.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=4.6)
        right = VGroup(f1, f2, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        correct_last = bars[-1]
        wrong_last = wrong[0]
        wrong.remove(wrong_last)
        with self.narrate(
            "For larger datasets, group the values into classes. "
            "A histogram draws touching bars over those classes, and the area of each bar shows its frequency. "
            "Look at the last class, 40 to 80. It holds 4 students, the same as 30 to 40. "
            "Draw the height as the frequency, and the wide bar looks as crowded as its neighbour. "
            "That is wrong. Divide by the class width instead, and the height is the frequency density. "
            "For this class that is 4 over 40, which is 0.1, so the bar drops to a quarter of the height."
        ) as t:
            self.play(Create(ax), FadeIn(xl), run_time=0.8)
            t.wait_until(1)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars[:-1]], lag_ratio=0.2), run_time=1.6)
            t.wait_until(3)
            self.play(GrowFromEdge(wrong_last, DOWN), FadeIn(wrong_tag), run_time=1.0)
            t.wait_until(5)
            self.play(Write(f1), run_time=1.2)
            t.wait_until(6)
            self.play(FadeOut(wrong_tag), ReplacementTransform(wrong_last, correct_last), Write(f2), run_time=1.4)
            self.play(FadeIn(note), run_time=0.6)

    def ogive(self):
        self.slide("ogive", "Ogives: counts below any point", book_section="s-a-worked-example")
        ax = kit.axes([0, 80, 10], [0, 30, 10], width=7.6, height=3.7, x_numbers=[0, 20, 40, 60, 80],
                      y_numbers=[0, 10, 20, 30])

        def curve(ys, color):
            m = VMobject(color=color, stroke_width=th.STROKE_CURVE)
            m.set_points_as_corners([ax.c2p(x, y) for x, y in zip(EDGES, ys)])
            return m

        less = curve(LESS, self.color)
        more = curve(MORE, self.colors[1])
        dots_l = VGroup(*[Dot(ax.c2p(x, y), radius=0.06, color=self.color) for x, y in zip(EDGES, LESS)])
        dots_m = VGroup(*[Dot(ax.c2p(x, y), radius=0.06, color=self.colors[1]) for x, y in zip(EDGES, MORE)])
        cross = Dot(ax.c2p(23, 15), radius=0.1, color=th.BAD)
        guide_h = DashedLine(ax.c2p(0, 15), ax.c2p(23, 15), color=th.BAD, stroke_width=th.STROKE_AXIS)
        guide_v = DashedLine(ax.c2p(23, 15), ax.c2p(23, 0), color=th.BAD, stroke_width=th.STROKE_AXIS)
        key = kit.legend([(r"\text{Less than}", self.color), (r"\text{At least}", self.colors[1])])
        key.move_to(ax.c2p(62, 20))
        plot = VGroup(ax, less, more, dots_l, dots_m, cross, guide_h, guide_v, key)
        f1 = kit.formula(r"\tfrac{n}{2} = 15", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"20 + \tfrac{3}{10} \times 10 = 23", size=th.SIZE_MATH_SMALL, color=th.BAD)
        note = kit.prose(r"The true median is $21.5$. Grouping hides where values sit inside a class.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=4.6)
        right = VGroup(f1, f2, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "An ogive is a cumulative frequency curve. "
            "The less-than ogive plots the number of values below each upper boundary, and it rises from 0 to 30. "
            "The at-least ogive plots the number at or above each lower boundary, and it falls from 30 to 0. "
            "The two curves cross at height n over 2, which is 15, directly above the median. "
            "The first curve climbs from 12 at 20 minutes to 22 at 30 minutes, "
            "so it reaches 15 about three tenths of the way across, at 23 minutes. "
            "That is close to the true median of 21.5, but not equal to it."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until(1)
            self.play(Create(less), FadeIn(dots_l), run_time=1.6)
            t.wait_until(2)
            self.play(Create(more), FadeIn(dots_m), FadeIn(key), run_time=1.6)
            t.wait_until(3)
            self.play(FadeIn(cross, scale=2), Write(f1), run_time=0.8)
            t.wait_until(4)
            self.play(Create(guide_h), Create(guide_v), Write(f2), run_time=1.6)
            t.wait_until(5)
            self.play(FadeIn(note), run_time=0.8)

    def _line_with_dots(self, lo, hi, width, values):
        line = NumberLine(x_range=[lo, hi, 10], length=width, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False, tick_size=0.06)
        nums = VGroup(*[kit.math_label(f"{v}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, buff=0.16)
                        for v in range(0, hi + 1, 10)])
        counts = {}
        dots = VGroup()
        for v in values:
            c = counts.get(v, 0)
            counts[v] = c + 1
            dots.add(Dot(line.n2p(v) + UP * (0.1 + c * 0.14), radius=0.06, color=self.color))
        return line, nums, dots

    def five_numbers(self):
        self.slide("five-numbers", "The five-number summary", book_section="s-a-worked-example")
        line, nums, dots = self._line_with_dots(0, 80, 11.0, TIMES)
        base = VGroup(line, nums, dots).move_to([0, -0.9, 0])
        marks = {}
        specs = [("min", 5, "5"), ("$Q_1$", Q1, "15"), ("median", MED, "21.5"), ("$Q_3$", Q3, "30"), ("max", 70, "70")]
        tags = VGroup()
        guides = VGroup()
        for name, x, val in specs:
            g = DashedLine(line.n2p(x) + DOWN * 0.1, line.n2p(x) + UP * 1.9, color=th.BAD if name != "min" and name != "max" else th.INK_4,
                           stroke_width=th.STROKE_AXIS)
            t1 = kit.prose(name, size=th.SIZE_LABEL, color=th.INK_2, width=None)
            t2 = kit.math_label(val, size=th.SIZE_LABEL, color=th.INK)
            tag = VGroup(t1, t2).arrange(DOWN, buff=0.08).next_to(g, UP, buff=0.08)
            guides.add(g)
            tags.add(tag)
        # Nudge the neighbouring labels apart.
        tags[1].shift(LEFT * 0.35)
        tags[2].shift(RIGHT * 0.1)
        tags[3].shift(RIGHT * 0.35)
        note = kit.prose(
            r"Median: the mean of the 15th and 16th values, $(21 + 22)/2$. $Q_1$ is the 8th value and $Q_3$ is the 23rd.",
            size=th.SIZE_SMALL, color=th.INK_3, width=11.0)
        note.next_to(base, DOWN, buff=0.45)
        whole = VGroup(base, guides, tags, note)
        self.place(whole)
        with self.narrate(
            "Here are the same 30 times as a dotplot, one dot for each student. "
            "The five-number summary picks out five of them. "
            "The smallest is 5 minutes and the largest is 70. "
            "The median is the mean of the 15th and 16th values, 21 and 22, which is 21.5. "
            "The lower quartile is the median of the lower half, the 8th value, 15. "
            "The upper quartile is the median of the upper half, the 23rd value, 30."
        ) as t:
            self.play(Create(line), FadeIn(nums), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in dots], lag_ratio=0.05), run_time=2.0)
            t.wait_until(2)
            self.play(Create(guides[0]), FadeIn(tags[0]), Create(guides[4]), FadeIn(tags[4]), run_time=1.0)
            t.wait_until(3)
            self.play(Create(guides[2]), FadeIn(tags[2]), FadeIn(note), run_time=1.0)
            t.wait_until(4)
            self.play(Create(guides[1]), FadeIn(tags[1]), run_time=0.8)
            t.wait_until(5)
            self.play(Create(guides[3]), FadeIn(tags[3]), run_time=0.8)

    def box_plot(self):
        self.slide("box-plot", "Box plot: the middle half, and an outlier", book_section="s-a-worked-example")
        line = NumberLine(x_range=[-10, 80, 10], length=11.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False, tick_size=0.06)
        nums = VGroup(*[kit.math_label(f"{v}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, buff=0.16)
                        for v in range(-10, 81, 10)])
        y = 1.2
        h = 0.55
        p = lambda x, dy=0: line.n2p(x) + UP * (y + dy)
        box = Rectangle(width=p(Q3)[0] - p(Q1)[0], height=2 * h, fill_color=self.color, fill_opacity=0.25,
                        stroke_color=self.color, stroke_width=3).move_to([(p(Q1)[0] + p(Q3)[0]) / 2, p(0)[1], 0])
        med = Line(p(MED, -h), p(MED, h), color=self.color, stroke_width=5)
        w_lo = Line(p(5), p(Q1), color=self.color, stroke_width=3)
        w_hi = Line(p(Q3), p(45), color=self.color, stroke_width=3)
        cap_lo = Line(p(5, -0.22), p(5, 0.22), color=self.color, stroke_width=3)
        cap_hi = Line(p(45, -0.22), p(45, 0.22), color=self.color, stroke_width=3)
        out = Dot(p(70), radius=0.1, color=th.BAD)
        out_tag = kit.label("outlier", size=th.SIZE_LABEL, color=th.BAD).next_to(out, UP, buff=0.2)
        fences = VGroup()
        for x, txt in [(-7.5, "-7.5"), (52.5, "52.5")]:
            g = DashedLine(line.n2p(x) + DOWN * 0.1, p(x, 1.3), color=th.BAD, stroke_width=th.STROKE_AXIS)
            tg = kit.math_label(txt, size=th.SIZE_LABEL, color=th.BAD).next_to(g, UP, buff=0.08)
            fences.add(VGroup(g, tg))
        iqr = kit.formula(r"\text{IQR} = 30 - 15 = 15", size=th.SIZE_MATH_SMALL)
        fen = kit.formula(r"15 - 22.5 = -7.5 \qquad 30 + 22.5 = 52.5", size=th.SIZE_MATH_SMALL, color=th.BAD)
        notes = VGroup(iqr, fen).arrange(DOWN, buff=0.3)
        plot = VGroup(line, nums, box, med, w_lo, w_hi, cap_lo, cap_hi, out, out_tag, fences)
        notes.next_to(plot, DOWN, buff=0.5)
        self.place(VGroup(plot, notes))
        with self.narrate(
            "A box plot draws these numbers. "
            "The box runs from 15 to 30, with a line at the median. "
            "The distance from 15 to 30 is the interquartile range, 15. "
            "Fences sit 1.5 times that range beyond each quartile, at minus 7.5 and 52.5. "
            "The lower whisker reaches 5. "
            "The upper whisker stops at 45, the largest value inside the fence. "
            "The 70 lies outside, so it gets its own mark as an outlier, and it deserves a follow-up question."
        ) as t:
            self.play(Create(line), FadeIn(nums), run_time=0.7)
            t.wait_until(1)
            self.play(Create(box), Create(med), run_time=1.2)
            t.wait_until(2)
            self.play(Write(iqr), run_time=1.0)
            t.wait_until(3)
            self.play(Create(fences[0]), Create(fences[1]), Write(fen), run_time=1.6)
            t.wait_until(4)
            self.play(Create(w_lo), Create(cap_lo), run_time=0.8)
            t.wait_until(5)
            self.play(Create(w_hi), Create(cap_hi), run_time=0.8)
            t.wait_until(6)
            self.play(FadeIn(out, scale=2), FadeIn(out_tag), run_time=0.8)

    def misleading(self):
        self.slide("misleading-axis", "A chart can mislead", book_section="s-the-idea")
        base_y = -1.2

        def panel(offset_kind):
            if offset_kind == "cut":
                scale, floor = 0.7, 95
                title, lo_tag = "Axis starts at 95", "95"
            else:
                scale, floor = 0.0214, 0
                title, lo_tag = "Axis starts at 0", "0"
            xs = [-1.1, 1.1]
            bars = VGroup()
            for x, v, col in zip(xs, [96, 98], [self.colors[0], self.colors[1]]):
                hgt = (v - floor) * scale
                r = Rectangle(width=1.5, height=hgt, fill_color=col, fill_opacity=0.55, stroke_color=col,
                               stroke_width=1.5).move_to([x, base_y + hgt / 2, 0])
                bars.add(r)
            base = Line([-2.2, base_y, 0], [2.2, base_y, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
            vals = VGroup(*[kit.label(s, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to([x, base_y, 0], DOWN, buff=0.15)
                            for x, s in zip(xs, ["Shop A: 96", "Shop B: 98"])])
            floor_tag = kit.label(lo_tag, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to([-2.2, base_y, 0], LEFT, buff=0.15)
            ttl = kit.label(title, size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD).move_to([0, 1.7, 0])
            g = VGroup(base, bars, vals, floor_tag, ttl)
            g.bars = bars
            return g

        left = panel("cut")
        right = panel("zero")
        left.shift(LEFT * 3.4)
        right.shift(RIGHT * 3.4)
        unit = kit.label("Sales, thousand rupees", size=th.SIZE_LABEL, color=th.INK_4)
        look = kit.prose(r"Looks like three times as tall.", size=th.SIZE_SMALL, color=th.BAD, width=None)
        true = kit.prose(r"About $2\%$ more.", size=th.SIZE_SMALL, color=th.GOOD, width=None)
        look.move_to([left.get_center()[0], -2.25, 0])
        true.move_to([right.get_center()[0], -2.25, 0])
        unit.move_to([0, -3.0, 0])
        whole = VGroup(left, right, look, true, unit)
        self.place(whole)
        with self.narrate(
            "Each picture keeps some information and throws some away, and a chart can mislead. "
            "Here two shops sold 96 thousand and 98 thousand rupees. "
            "On the left, the axis starts at 95, so the bars are drawn 1 and 3 units tall. "
            "Shop B looks three times as large. "
            "On the right, the axis starts at zero, and the truth shows. "
            "Shop B sold only about 2 percent more. "
            "Other tricks include unequal class widths drawn by frequency, and pictures scaled in two directions."
        ) as t:
            self.play(FadeIn(left[0]), FadeIn(left[2]), FadeIn(left[3]), FadeIn(left[4]), run_time=0.8)
            t.wait_until(2)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in left.bars], lag_ratio=0.3), run_time=1.2)
            t.wait_until(3)
            self.play(FadeIn(look), run_time=0.6)
            t.wait_until(4)
            self.play(FadeIn(right[0]), FadeIn(right[2]), FadeIn(right[3]), FadeIn(right[4]), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in right.bars], lag_ratio=0.3), run_time=1.2)
            t.wait_until(5)
            self.play(FadeIn(true), FadeIn(unit), run_time=0.6)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Plotting frequency as height when class widths differ. Height is frequency density.",
                r"Plotting a less-than ogive at class marks, the midpoints. Use upper class boundaries.",
                r"Forgetting to correct inclusive classes, such as 10--19 and 20--29, which leave gaps. Move the limits to $9.5$, $19.5$, $29.5$.",
                r"Drawing a whisker out to an outlier. It stops at the most extreme value inside the fence.",
                r"Reading a truncated axis at face value. Check where it starts.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is plotting frequency as height when the class widths differ. Height is frequency density. "
            "The second is plotting a less-than ogive at class marks, which are the midpoints of the classes. Cumulative counts belong at upper boundaries. "
            "The third is forgetting to correct inclusive classes, where both ends belong to the class. "
            "Classes 10 to 19 and 20 to 29 leave a gap between them, so move the limits half a unit, to 9.5, 19.5, and 29.5. "
            "The fourth is drawing a whisker out to an outlier. A whisker stops at the most extreme value "
            "inside the fence. "
            "And the fifth is reading a truncated axis at face value. Check where the axis starts."
        ) as t:
            for i, row in enumerate(items):
                t.wait_until(i * 2 + 1)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
