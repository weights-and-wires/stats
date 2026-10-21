"""Chapter 02a, school tier: centre and spread from a frequency table.

Teaches from content/chapters/02a-grouped-data-and-dispersion/school.md.
Numbers (checked with numpy/scipy): N = 50; cf = 5, 14, 29, 42, 50;
sum fu = 10; sum fu^2 = 74; mean = 50 + 20 * 10/50 = 54;
s = 20 * sqrt(1.48 - 0.04) = 20 * 1.2 = 24; median = 40 + 11/15 * 20 = 54.667;
mode = 40 + 6/8 * 20 = 55; Q1 = 20 + 7.5/9 * 20 = 36.667;
Q3 = 60 + 8.5/13 * 20 = 73.077; QD = 18.205 (18.21); MD about the mean =
992/50 = 19.84; range = 100; P90 = 80 + 3/8 * 20 = 87.5; percentile rank of
60 = 29/50 * 100 = 58; CV_A = 24/54 = 44.4%; CV_B = 16/62 = 25.8%;
combined mean = 4560/80 = 57; d1 = -3, d2 = 5; combined variance =
37680/80 = 471; s = 21.70; shift-back error without h: 50 + 10/50 = 50.2.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

EDGES = [0, 20, 40, 60, 80, 100]
FREQ = [5, 9, 15, 13, 8]
MIDS = [10, 30, 50, 70, 90]
U = [-2, -1, 0, 1, 2]
CLASSES = ["0–20", "20–40", "40–60", "60–80", "80–100"]


def tex_int(v):
    return f"${v}$" if v >= 0 else f"$-{abs(v)}$"


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Grouped data and dispersion. If your data arrives as a frequency table, "
                "how do you still find its centre and spread?"
            )
        )
        self.frequency_table()
        self.mean_step()
        self.standard_deviation()
        self.median()
        self.mode()
        self.quartiles()
        self.spreads()
        self.consistency()
        self.combining()
        self.mistakes()
        self.closing_slide(
            [
                r"Treat each class as its midpoint, and spread evenly inside it.",
                r"Mean and standard deviation from small whole numbers $u$.",
                r"Median, quartiles, percentiles, mode: interpolate in a class.",
                r"Compare with CV; combine with weights and gaps.",
            ],
            narration=(
                "Here is what to keep. "
                "Treat each class as its midpoint for sums, and spread evenly inside it for positions. "
                "Small whole numbers give the mean and the standard deviation. "
                "Interpolation gives the median, quartiles, and percentiles. "
                "The coefficient of variation compares consistency, and combining groups needs weights and gaps. "
                "Every summary so far describes one variable at a time. The next chapter asks how two quantities move together."
            ),
            stepping_up=(
                r"The undergraduate lecture on summarising one variable treats each summary as an estimate, "
                r"and shows why the sample variance divides by $n-1$."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def frequency_table(self):
        self.slide("frequency-table", "A table, not a list", book_section="s-the-idea")
        rows = [[c, str(f)] for c, f in zip(CLASSES, FREQ)] + [["Total", "50"]]
        tab = kit.table(rows, header=["Minutes", "$f$"], align=["l", "r"])
        ax = kit.axes([0, 100, 20], [0, 18, 6], width=6.6, height=3.6, x_numbers=EDGES,
                      y_numbers=[0, 6, 12, 18], x_label="minutes")
        bars = kit.bars(ax, EDGES, FREQ, color=self.color)
        dots = VGroup()
        tags = VGroup()
        for m, f in zip(MIDS, FREQ):
            d = Dot(ax.c2p(m, f), radius=0.09, color=self.colors[1])
            tg = kit.math_label(str(m), size=th.SIZE_LABEL, color=self.colors[1]).next_to(d, UP, buff=0.08)
            dots.add(d)
            tags.add(tg)
        plot = VGroup(ax, bars, dots, tags)
        row = VGroup(tab, plot).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "A survey asked 50 students in section A how long they spent on homework. "
            "The report gives counts, not 50 numbers. "
            "Five students spent under 20 minutes, nine spent 20 to 40, fifteen spent 40 to 60, "
            "thirteen spent 60 to 80, and eight spent 80 to 100. "
            "Where each value sits inside its class is lost. "
            "So we make one honest assumption: every value sits at its class midpoint. "
            "Fifteen students in the 40 to 60 class count as fifteen 50s."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Five students")
            self.play(Create(ax), run_time=0.8)
            for i in range(5):
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), GrowFromEdge(bars[i], DOWN), run_time=0.8)
            t.wait_until("Where each value")
            self.play(FadeIn(VGroup(*tab.cells[6])), run_time=0.5)
            t.wait_until("So we make")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.2),
                      LaggedStart(*[FadeIn(g) for g in tags], lag_ratio=0.2), run_time=2.0)
            t.wait_until("Fifteen students")
            self.play(Indicate(dots[2], color=self.colors[1]), run_time=0.8)

    def mean_step(self):
        self.slide("mean-step-deviation", "The mean by step deviation", book_section="s-the-formulas-you-need")
        rows = [[c, str(f), str(m), tex_int(u), tex_int(f * u)]
                for c, f, m, u in zip(CLASSES, FREQ, MIDS, U)]
        rows.append(["Total", "50", "", "", "$10$"])
        tab = kit.table(rows, header=["Minutes", "$f$", "$x$", "$u$", "$fu$"], align=["l", "r", "r", "r", "r"])
        d = kit.Derivation(
            [
                r"u &= \frac{x - A}{h}, \quad A = 50,\ h = 20",
                r"\bar x &= A + h \times \frac{\sum fu}{N}",
                r"&= 50 + 20 \times \frac{10}{50}",
                r"&= 54",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        row = VGroup(tab, d).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Pick a middle midpoint as the assumed mean: A is 50. Divide by the class width, h is 20. "
            "Subtracting A puts the middle at 0, and dividing by h counts in whole class widths. "
            "The values u are small whole numbers: minus 2, minus 1, 0, 1, and 2. "
            "Multiply each by its frequency and add them up to get 10. "
            "Then undo both steps: multiply by h and add A. The mean is A plus h times 10 over 50, which is 54 minutes."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for i in range(5):
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.35)
            self.play(d.show(0), run_time=0.8)
            t.wait_until("Multiply each")
            self.play(FadeIn(VGroup(*tab.cells[6])), run_time=0.7)
            t.wait_until("Then undo both")
            self.play(d.show(1), run_time=0.8)
            self.play(d.show(2), run_time=0.8)
            self.play(d.show(3), run_time=0.8)

    def standard_deviation(self):
        self.slide("standard-deviation", "The standard deviation, same table", book_section="s-the-formulas-you-need")
        rows = [[tex_int(u), str(f), str(f * u * u)] for u, f in zip(U, FREQ)]
        rows.append(["Total", "50", "$74$"])
        tab = kit.table(rows, header=["$u$", "$f$", "$fu^2$"], align=["r", "r", "r"])
        d = kit.Derivation(
            [
                r"s &= h\sqrt{\frac{\sum fu^2}{N} - \left(\frac{\sum fu}{N}\right)^2}",
                r"&= 20\sqrt{\frac{74}{50} - \left(\frac{10}{50}\right)^2}",
                r"&= 20\sqrt{1.48 - 0.04} = 20 \times 1.2",
                r"&= 24 \text{ minutes}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        row = VGroup(tab, d).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "The same u values give the spread. "
            "Square each u, weight it by its frequency, and add: the total is 74. "
            "Then take 74 over 50, minus the square of 10 over 50. "
            "That leaves 1.44, whose root is 1.2. "
            "A shift never changes a spread, so there is no A to add back. "
            "Multiply by the class width, 20, and the standard deviation is 24 minutes."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Square each")
            for i in range(5):
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.35)
            self.play(FadeIn(VGroup(*tab.cells[6])), run_time=0.6)
            t.wait_until("Then take")
            self.play(d.show(0), run_time=0.8)
            self.play(d.show(1), run_time=0.8)
            t.wait_until("That leaves")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("Multiply by the class")
            self.play(d.show(3), run_time=0.8)

    def median(self):
        self.slide("median", "The median by interpolation", book_section="s-the-formulas-you-need")
        w = 11.0
        ax = NumberLine(x_range=[0, 100, 20], length=w, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                        include_numbers=False)
        cells = VGroup()
        cf_labels = VGroup()
        f_labels = VGroup()
        cum = 0
        for i, (lo, hi, f) in enumerate(zip(EDGES[:-1], EDGES[1:], FREQ)):
            cum += f
            p0, p1 = ax.n2p(lo), ax.n2p(hi)
            r = Rectangle(width=p1[0] - p0[0], height=0.8, fill_color=self.color if i == 2 else th.SUNK,
                          fill_opacity=0.25 if i == 2 else 1, stroke_color=th.RULE_STRONG, stroke_width=2)
            r.move_to([(p0[0] + p1[0]) / 2, 0.55, 0])
            cells.add(r)
            f_labels.add(kit.math_label(f"f = {f}", size=th.SIZE_LABEL, color=th.INK_2)
                         .move_to(r.get_center() + LEFT * (r.width * 0.25)))
            cf_labels.add(kit.math_label(f"cf = {cum}", size=th.SIZE_LABEL, color=self.colors[1])
                          .next_to(ax.n2p(hi), DOWN, buff=0.7))
        cum_line = VGroup(ax)
        nums = VGroup(*[kit.math_label(str(v), size=th.SIZE_LABEL - 2).next_to(ax.n2p(v), DOWN, buff=0.15)
                        for v in EDGES])
        # cf labels sit under the number labels
        for lab in cf_labels:
            lab.shift(DOWN * 0.0)
        med_x = 40 + 11 / 15 * 20
        marker = Dot(ax.n2p(med_x) + UP * 0.55, radius=0.1, color=th.BAD)
        stem = Line(ax.n2p(med_x), ax.n2p(med_x) + UP * 0.95, color=th.BAD, stroke_width=3)
        med_tag = kit.math_label(r"\text{median} \approx 54.67", size=th.SIZE_LABEL, color=th.BAD)
        med_tag.next_to(stem, UP, buff=0.1)
        strip = VGroup(ax, cells, f_labels, nums, cf_labels, stem, med_tag)
        d = kit.Derivation(
            [
                r"\tfrac{N}{2} = 25, \qquad 25 - 14 = 11 \text{ of the } 15",
                r"\text{median} = 40 + \frac{25 - 14}{15} \times 20 \approx 54.67",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        col = VGroup(strip, d).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Add the frequencies down the table: 5, 14, 29, 42, 50. "
            "The median has 25 values below it. "
            "Fourteen lie below 40 and 29 lie below 60, so the median is inside the 40 to 60 class. "
            "You need 11 more values from that class of 15. "
            "So it sits 11 fifteenths of the way across: 40 plus 11 over 15 times 20, which is about 54.67 minutes."
        ) as t:
            self.play(Create(ax), FadeIn(nums), FadeIn(cells), FadeIn(f_labels), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(c) for c in cf_labels], lag_ratio=0.25), run_time=2.0)
            t.wait_until("The median has")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("Fourteen lie")
            self.play(Indicate(cells[2], color=self.color), run_time=1.0)
            t.wait_until("So it sits")
            self.play(Create(stem), FadeIn(med_tag), d.show(1), run_time=1.2)

    def mode(self):
        self.slide("mode", "The mode, pulled to the heavier side", book_section="s-the-formulas-you-need")
        ax = kit.axes([0, 100, 20], [0, 18, 6], width=6.4, height=3.4, x_numbers=EDGES, y_numbers=[0, 6, 12, 18])
        cols = [self.colors[1], self.colors[1], self.color, self.colors[1], self.colors[1]]
        bars = VGroup(*[kit.bars(ax, [EDGES[i], EDGES[i + 1]], [FREQ[i]], color=cols[i],
                                 fill_opacity=0.5 if i == 2 else 0.2)[0] for i in range(5)])
        tags = VGroup(
            kit.math_label(r"f_0 = 9", color=self.colors[1]).next_to(ax.c2p(30, 9), UP, buff=0.1),
            kit.math_label(r"f_1 = 15", color=self.color).next_to(ax.c2p(50, 15), UP, buff=0.1),
            kit.math_label(r"f_2 = 13", color=self.colors[1]).next_to(ax.c2p(72, 13), UP, buff=0.1),
        )
        mode_line = kit.vline(ax, 55, 15, color=th.BAD)
        mode_tag = kit.math_label(r"55", color=th.BAD).next_to(ax.c2p(55, 0), DOWN, buff=0.55)
        plot = VGroup(ax, bars, tags, mode_line, mode_tag)
        d = kit.Derivation(
            [
                r"\text{mode} = l + \frac{f_1 - f_0}{2f_1 - f_0 - f_2} \times h",
                r"= 40 + \frac{15 - 9}{30 - 9 - 13} \times 20",
                r"= 40 + 15 = 55",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(r"Mean $54$, median $54.67$, mode $55$: close to symmetric.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        right = VGroup(d, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "The modal class is the one with the largest frequency: 40 to 60, with 15 students. "
            "The single most common value is hidden, so a formula estimates it. "
            "The class before has 9 and the class after has 13. "
            "The heavier neighbour on the right pulls the mode up from the midpoint 50. "
            "It lands at 40 plus 6 over 8 times 20, which is 55 minutes. "
            "Mean 54, median 54.67, and mode 55 nearly agree, so the distribution is close to symmetric."
        ) as t:
            self.play(Create(ax), FadeIn(bars), run_time=1.0)
            self.play(Indicate(bars[2], color=self.color), FadeIn(tags[1]), run_time=0.9)
            t.wait_until("The class before")
            self.play(FadeIn(tags[0]), FadeIn(tags[2]), d.show(0), run_time=1.0)
            t.wait_until("The heavier")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("It lands")
            self.play(d.show(2), Create(mode_line), FadeIn(mode_tag), run_time=1.0)
            t.wait_until("Mean 54, median")
            self.play(FadeIn(note), run_time=0.8)

    def quartiles(self):
        self.slide("quartiles-percentiles", "Quartiles and percentiles", book_section="s-the-formulas-you-need")
        rows = [
            [r"$Q_1$", r"$N/4 = 12.5$", "20–40", r"$20 + \frac{12.5 - 5}{9} \times 20 \approx 36.67$"],
            [r"$Q_3$", r"$3N/4 = 37.5$", "60–80", r"$60 + \frac{37.5 - 29}{13} \times 20 \approx 73.08$"],
            [r"$P_{90}$", r"$90N/100 = 45$", "80–100", r"$80 + \frac{45 - 42}{8} \times 20 = 87.5$"],
        ]
        tab = kit.table(rows, header=["", "Values below", "Class", "Value"], align=["l", "l", "l", "l"], size=th.SIZE_SMALL)
        line = NumberLine(x_range=[0, 100, 20], length=10.5, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False)
        nums = VGroup(*[kit.math_label(str(v), size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, buff=0.15)
                        for v in EDGES])
        pts = [(r"Q_1", 36.67), (r"\text{median}", 54.67), (r"Q_3", 73.08), (r"P_{90}", 87.5)]
        ticks = VGroup()
        for i, (name, v) in enumerate(pts):
            tick = Line(line.n2p(v) + DOWN * 0.15, line.n2p(v) + UP * 0.35,
                        color=self.color if i != 1 else th.BAD, stroke_width=4)
            tag = kit.math_label(name, size=th.SIZE_LABEL, color=self.color if i != 1 else th.BAD)
            tag.next_to(tick, UP, buff=0.08)
            ticks.add(VGroup(tick, tag))
        scale = VGroup(line, nums, ticks)
        rank = kit.prose(r"29 of 50 students spent under 60 minutes: $29/50 \times 100 = 58$, "
                         r"so 60 minutes has \textbf{percentile rank} 58.", size=th.SIZE_SMALL, color=th.INK_2,
                         width=10.5)
        col = VGroup(tab, scale, rank).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The same recipe finds any position. "
            "A quarter of the way, 12.5 values, falls in the 20 to 40 class, so the first quartile is about 36.67. "
            "Three quarters, 37.5 values, falls in 60 to 80, so the third quartile is about 73.08. "
            "The 90th percentile needs 45 values below it. "
            "That lands in 80 to 100, and gives 87.5 minutes. "
            "The reverse question is a rank: 29 students spent under 60 minutes, "
            "so 58 percent of the class spent less, a percentile rank of 58."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), Create(line), FadeIn(nums), run_time=0.8)
            t.wait_until("A quarter of the way")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(ticks[0]), run_time=1.0)
            t.wait_until("Three quarters")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(ticks[1]), FadeIn(ticks[2]), run_time=1.0)
            t.wait_until("The 90th percentile")
            self.play(FadeIn(VGroup(*tab.cells[3])), FadeIn(ticks[3]), run_time=1.0)
            t.wait_until("The reverse question")
            self.play(FadeIn(rank), run_time=0.8)

    def spreads(self):
        self.slide("four-spreads", "Four measures of spread", book_section="s-a-worked-example")
        items = [
            ("Range", r"\text{top} - \text{bottom} = 100 - 0", 100.0, "100"),
            ("Quartile deviation", r"\frac{Q_3 - Q_1}{2}", 18.205, "18.21"),
            ("Mean deviation", r"\frac{\sum f\,|x - \bar x|}{N}", 19.84, "19.84"),
            ("Standard deviation", r"s", 24.0, "24"),
        ]
        scale = 4.5 / 100
        rows = VGroup()
        y = 0.0
        for i, (name, tex, v, txt) in enumerate(items):
            col = self.color if i < 3 else self.colors[1]
            nm = kit.label(name, size=th.SIZE_SMALL, color=th.INK_2)
            nm.move_to([-2.6 - nm.width / 2, y, 0])
            bar = Rectangle(width=v * scale, height=0.5, fill_color=col, fill_opacity=0.45,
                            stroke_color=col, stroke_width=2)
            bar.move_to([-2.4 + bar.width / 2, y, 0])
            vl = kit.label(f"{txt} min", size=th.SIZE_LABEL, color=th.INK_2)
            vl.next_to(bar, RIGHT, buff=0.2)
            fm = kit.math_label(tex, size=th.SIZE_LABEL, color=th.INK_3)
            fm.move_to([4.0 + fm.width / 2, y, 0])
            rows.add(VGroup(nm, bar, vl, fm))
            y -= 1.15
        group = VGroup(*rows)
        self.place(group)
        with self.narrate(
            "The range is the top limit minus the bottom limit: 100 minutes. "
            "The quartile deviation is half the gap between the quartiles: 18.21 minutes. "
            "The mean deviation averages the distances from the mean, without squaring them: 19.84 minutes. "
            "The standard deviation, as in the last chapter, is 24 minutes."
        ) as t:
            for i, r in enumerate(rows):
                t.wait_until(i)
                self.play(FadeIn(r[0]), GrowFromEdge(r[1], LEFT), run_time=0.9)
                self.play(FadeIn(r[2]), FadeIn(r[3]), run_time=0.3)

    def consistency(self):
        self.slide("consistency", "Which section is steadier?", book_section="s-a-worked-example")
        ax = kit.axes([0, 120, 20], [0, 0.03, 0.01], width=6.6, height=3.2, show_y_axis=False,
                      x_numbers=[0, 40, 80, 120])
        a = kit.density(ax, lambda x: stats.norm.pdf(x, 54, 24), color=self.color)
        b = kit.density(ax, lambda x: stats.norm.pdf(x, 62, 16), color=self.colors[1])
        leg = kit.legend([("Section $A$", self.color), ("Section $B$", self.colors[1])])
        leg.next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        plot = VGroup(ax, a, b, leg)
        tab = kit.table(
            [["A", "$54$", "$24$", r"$44.4\%$"], ["B", "$62$", "$16$", r"$25.8\%$"]],
            header=["", r"$\bar x$", "$s$", "CV"], align=["l", "r", "r", "r"],
        )
        f = kit.formula(r"\text{CV} = \frac{s}{\bar x} \times 100", size=th.SIZE_MATH_SMALL)
        note = kit.prose("Smaller CV, more consistent. Positive data only.", size=th.SIZE_SMALL, color=th.INK_3, width=5.4)
        right = VGroup(f, tab, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "A standard deviation of 24 minutes is large when the mean is 54, and small when the mean is 240. "
            "The coefficient of variation measures spread as a percentage of the mean. "
            "Section A gives 24 over 54, which is 44.4 percent. "
            "Section B has mean 62 and standard deviation 16, giving 25.8 percent. "
            "The smaller value marks the more consistent group, so section B is steadier. "
            "Use it only for positive data."
        ) as t:
            self.play(Create(ax), FadeIn(a), FadeIn(leg), run_time=1.2)
            t.wait_until("The coefficient of variation")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Section A gives")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("Section B has")
            self.play(FadeIn(b), FadeIn(VGroup(*tab.cells[2])), run_time=1.0)
            t.wait_until("The smaller value")
            self.play(Indicate(tab.cells[2][3], color=th.GOOD), run_time=1.0)
            t.wait_until("Use it only")
            self.play(FadeIn(note), run_time=0.8)

    def combining(self):
        self.slide("combining-groups", "Combining two sections", book_section="s-a-worked-example")
        line = NumberLine(x_range=[45, 70, 5], length=7.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False)
        nums = VGroup(*[kit.math_label(str(v), size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, buff=0.15)
                        for v in (45, 50, 55, 60, 65, 70)])
        da = Dot(line.n2p(54), radius=0.30, color=self.color).shift(UP * 0.5)
        db = Dot(line.n2p(62), radius=0.23, color=self.colors[1]).shift(UP * 0.5)
        dc = Dot(line.n2p(57), radius=0.12, color=th.BAD).shift(UP * 0.5)
        ta = VGroup(kit.math_label(r"A:\ n = 50", size=th.SIZE_LABEL, color=self.color),
                    kit.math_label(r"\text{mean } 54", size=th.SIZE_LABEL, color=self.color)
                    ).arrange(DOWN, buff=0.08).next_to(da, UP, buff=0.3)
        tb = VGroup(kit.math_label(r"B:\ n = 30", size=th.SIZE_LABEL, color=self.colors[1]),
                    kit.math_label(r"\text{mean } 62", size=th.SIZE_LABEL, color=self.colors[1])
                    ).arrange(DOWN, buff=0.08).next_to(db, UP, buff=0.3)
        tc = kit.math_label(r"\text{combined mean } 57", size=th.SIZE_LABEL, color=th.BAD)
        tc.move_to(line.n2p(57) + DOWN * 0.85)
        scale = VGroup(line, nums, da, db, dc, ta, tb, tc)
        d = kit.Derivation(
            [
                r"\bar x &= \frac{50 \times 54 + 30 \times 62}{80} = 57",
                r"d_1 &= -3, \quad d_2 = 5",
                r"s^2 &= \frac{50(576 + 9) + 30(256 + 25)}{80} = 471",
                r"s &\approx 21.70",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        row = VGroup(scale, d).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Section B has 30 students, with mean 62 and standard deviation 16. "
            "The combined mean weights each mean by group size: 50 times 54 plus 30 times 62, over 80, is 57. "
            "The gaps from 57 are minus 3 and 5. "
            "Add each group's variance and squared gap, weighted by size, and the combined variance is 471. "
            "The standard deviation is about 21.70 minutes, not 20, the plain average of 24 and 16, "
            "because the gap between the two means adds spread."
        ) as t:
            self.play(Create(line), FadeIn(nums), FadeIn(da), FadeIn(ta), FadeIn(db), FadeIn(tb), run_time=1.2)
            t.wait_until("The combined mean")
            self.play(d.show(0), FadeIn(dc), FadeIn(tc), run_time=1.2)
            t.wait_until("The gaps from")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("Add each")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The standard deviation is")
            self.play(d.show(3), run_time=0.8)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Using class limits, not midpoints. Fifteen times 40 instead of 50 drags the mean down.",
                r"Taking $cf$ of the median class itself. It belongs to the class before.",
                r"Forgetting to multiply by $h$. Adding back $A$ alone gives $50.2$, not $54$.",
                r"Comparing consistency by standard deviation alone. Different means need the CV.",
                r"Averaging two standard deviations. The average of 24 and 16 is 20; the true value is about 21.7.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "Using class limits instead of midpoints drags the mean down. "
            "Using the cumulative frequency of the median class itself is wrong, because it belongs to the class before. "
            "Forgetting to multiply by h gives 50.2, not 54. "
            "Comparing consistency by standard deviation alone fails when the means differ. "
            "And averaging two standard deviations gives 20, not the true 21.7."
        ) as t:
            for i, row in enumerate(items):
                t.wait_until([1, 2, 3, 4, 5][i])
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
