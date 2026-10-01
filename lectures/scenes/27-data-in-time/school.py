"""Chapter 27, school tier: time series, index numbers, and control charts.

Teaches from content/chapters/27-data-in-time/school.md. Numbers (checked
with numpy):

- Control-chart worked example (the tier's table): subgroup means 500.0,
  500.0, 500.5, 499.5, 509.5 and ranges 2, 4, 3, 3, 3; grand mean
  2509.5 / 5 = 501.9; mean range 15 / 5 = 3.0; A2 = 0.729, D3 = 0,
  D4 = 2.282 for n = 4; 0.729 x 3.0 = 2.187, so UCL = 504.09 and
  LCL = 499.71; UCL_R = 6.846 (6.85), LCL_R = 0.
  Hour 4's mean, 499.5, lies 0.21 below the LCL of 499.71. The tier's Step 6
  says hours 1 to 4 sit inside the limits; that is true for hours 1 to 3
  only, so the scene states hour 4's position as it is (reported upstream).
- Index-number illustration (made up for the slide): plastic, caps, labels
  with p0 = 50, 10, 20; q0 = 20, 30, 10; p1 = 80, 12, 22; q1 = 15, 32, 10.
  Sum p0 q0 = 1500, sum p1 q0 = 2180, Laspeyres 145.3; sum p1 q1 = 1804,
  sum p0 q1 = 1270, Paasche 142.0. Plastic alone: 50, 56, 65, 74, 80 gives
  indices 100, 112, 130, 148, 160.
- Moving average illustration (seed 2701): 70 days, 200 + t + a weekly
  pattern (-10, -8, -5, 0, 5, 25, -7, summing to zero) + N(0, 4^2) noise;
  least squares gives a = 199.7, b = 1.00.
- Components and the opening chart are unlabelled illustrations.
"""

from manim import *

import kit
from kit import theme as th

HOURS = [
    [499, 501, 500, 500],
    [498, 502, 501, 499],
    [501, 499, 500, 502],
    [500, 498, 501, 499],
    [509, 511, 508, 510],
]
A2, D3, D4 = 0.729, 0, 2.282


def polyline(ax, xs, ys, col, width=3.0, dots=False, radius=0.045):
    pts = [ax.c2p(x, y) for x, y in zip(xs, ys)]
    line = VMobject(color=col, stroke_width=width).set_points_as_corners(pts)
    if not dots:
        return line
    return VGroup(line, VGroup(*[Dot(p, radius=radius, color=col) for p in pts]))


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration="Data in time. What changes when the observations arrive in order?"
        )
        self.three_records()
        self.components()
        self.smoothing()
        self.index_numbers()
        self.laspeyres_paasche()
        self.chance_or_cause()
        self.xbar_limits()
        self.read_charts()
        self.mistakes()
        self.closing_slide(
            [
                r"A time series mixes trend, season, cycle, and irregular.",
                r"A moving average over one full season shows the trend.",
                r"Laspeyres weights by base quantities; Paasche by current ones.",
                r"Control limits separate chance variation from assignable causes.",
            ],
            narration=(
                "Keep four facts. "
                "A time series mixes a trend, a season, a cycle, and irregular shocks. "
                "A moving average over one full season shows the trend. "
                "Laspeyres uses the base year's quantities, and Paasche uses the current year's. "
                "Control limits separate chance variation from an assignable cause. "
                "Next, the undergraduate lecture asks what happens when neighbouring observations are correlated."
            ),
            stepping_up=(
                "The undergraduate lecture shows how much a mean's variance grows when neighbouring observations "
                "are correlated, and defines stationarity."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def three_records(self):
        self.slide("three-records", "Three records, all in order", book_section="s-the-idea")
        r = kit.rng(2702)
        panels = VGroup()
        specs = [
            ("Bottles sold, each month", np.arange(36),
             120 + 1.5 * np.arange(36) + 18 * np.sin(2 * np.pi * (np.arange(36) - 3) / 12) + r.normal(0, 4, 36),
             self.color),
            ("Cost of a bottle, each year", np.arange(5), np.array([100, 112, 130, 148, 160]), self.colors[1]),
            ("Fill volume, each hour", np.arange(24), 500 + r.normal(0, 1, 24), self.colors[2]),
        ]
        for name, xs, ys, col in specs:
            pad = 0.12 * (ys.max() - ys.min())
            ax = kit.axes([xs.min() - 0.5, xs.max() + 0.5, 1], [ys.min() - pad, ys.max() + pad, 1], width=3.6,
                          height=2.2, show_y_axis=False)
            ax.x_axis.set_opacity(0.6)
            line = polyline(ax, xs, ys, col, dots=len(xs) < 30)
            title = kit.label(name, size=th.SIZE_LABEL, color=col, weight=SEMIBOLD)
            panel = VGroup(title, VGroup(ax, line)).arrange(DOWN, buff=0.25)
            panels.add(panel)
        panels.arrange(RIGHT, buff=0.55, aligned_edge=UP)
        intro = kit.prose(r"Bright Springs bottles drinking water.", size=th.SIZE_BODY, color=th.INK, width=None)
        foot = kit.prose(r"A \textbf{time series}: values recorded at successive, evenly spaced points in time. "
                         r"The order carries information no single value does.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=12.0)
        col = VGroup(intro, panels, foot).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Bright Springs bottles drinking water. "
            "Each month it records how many bottles it sold. "
            "Each year it tracks what the materials for a bottle cost. "
            "Each hour it checks how much water went into a bottle. "
            "All three are time series: values recorded at successive, evenly spaced times. "
            "Each record needs a different tool."
        ) as t:
            self.play(FadeIn(intro), run_time=0.7)
            for i, cue in enumerate(["Each month", "Each year", "Each hour"]):
                t.wait_until(cue)
                self.play(FadeIn(panels[i][0]), Create(panels[i][1][0]), FadeIn(panels[i][1][1]), run_time=1.2)
            t.wait_until("All three are")
            self.play(FadeIn(foot), run_time=0.8)

    def components(self):
        self.slide("components", "Trend, season, cycle, irregular", book_section="s-the-idea")
        t_ = np.arange(1, 49)
        r = kit.rng(2703)
        trend = 100 + 1.2 * t_
        season = 14 * np.sin(2 * np.pi * (t_ - 3) / 12)
        cycle = 9 * np.sin(2 * np.pi * (t_ - 6) / 34)
        irregular = r.normal(0, 2.5, 48)
        irregular[29] -= 22  # a one-off shock, such as a flood
        stages = [trend, trend + season, trend + season + cycle, trend + season + cycle + irregular]
        ax = kit.axes([0, 49, 12], [70, 190, 20], width=7.8, height=4.2, show_y_axis=False,
                      x_numbers=[0, 12, 24, 36, 48])
        xt = kit.label("Month", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, DOWN, buff=0.55)
        lines = [polyline(ax, t_, s, self.color, width=3.5) for s in stages]
        trend_ghost = polyline(ax, t_, trend, th.INK_4, width=2.5)
        names = [
            ("Trend", "the long-term direction"),
            ("Seasonal", "repeats over a fixed period, here a year"),
            ("Cyclical", "longer swings with no fixed length"),
            ("Irregular", "one-off shocks, such as a flood"),
        ]
        rows = VGroup()
        for i, (n_, d_) in enumerate(names):
            head = kit.label(n_, size=th.SIZE_SMALL, color=self.color, weight=SEMIBOLD)
            desc = kit.label(d_, size=th.SIZE_LABEL, color=th.INK_3)
            rows.add(VGroup(head, desc).arrange(DOWN, buff=0.08, aligned_edge=LEFT))
        rows.arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, xt, *lines, trend_ghost), rows).arrange(RIGHT, buff=0.6)
        self.place(row)
        shock = Circle(radius=0.3, color=th.BAD, stroke_width=3).move_to(ax.c2p(30, stages[3][29]))
        with self.narrate(
            "Monthly sales mix four things. "
            "The trend is the long-term direction, once you look past the wobble. "
            "The seasonal part repeats over a fixed period. Bright Springs sells more every summer. "
            "The cyclical part rises and falls over a longer stretch, with no fixed length. "
            "The irregular part is what remains: one-off shocks, such as a flood."
        ) as t:
            t.wait_until("The trend is")
            self.play(Create(ax), FadeIn(xt), Create(lines[0]), FadeIn(rows[0]), run_time=1.2)
            t.wait_until("The seasonal part")
            self.add(trend_ghost)
            self.play(Transform(lines[0], lines[1]), FadeIn(rows[1]), run_time=1.4)
            t.wait_until("The cyclical part")
            self.play(Transform(lines[0], lines[2]), FadeIn(rows[2]), run_time=1.4)
            t.wait_until("The irregular part")
            self.play(Transform(lines[0], lines[3]), FadeIn(rows[3]), run_time=1.4)
            self.play(Create(shock), run_time=0.6)

    def smoothing(self):
        self.slide("smoothing", "A moving average, then a trend line", book_section="s-the-formulas-you-need")
        r = kit.rng(2701)
        d = np.arange(1, 71)
        week = np.array([-10, -8, -5, 0, 5, 25, -7])
        y = 200 + 1.0 * d + week[(d - 1) % 7] + r.normal(0, 4, 70)
        k = 7
        ma_t = d[3:-3]
        ma = np.array([y[i - 3:i + 4].mean() for i in range(3, 67)])
        b, a = np.polyfit(d, y, 1)
        ax = kit.axes([0, 71, 10], [180, 310, 20], width=7.4, height=4.0, x_numbers=[0, 10, 20, 30, 40, 50, 60, 70],
                      y_numbers=[200, 240, 280])
        xt = kit.label("Day", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, DOWN, buff=0.55)
        raw = polyline(ax, d, y, th.INK_4, width=2.0, dots=True, radius=0.03)
        smooth = polyline(ax, ma_t, ma, self.color, width=5)
        fit = ax.plot(lambda v: a + b * v, x_range=[1, 70], color=self.colors[1], stroke_width=4)
        f_ma = kit.formula(r"M_t = \frac{1}{k}\sum_{j=-(k-1)/2}^{(k-1)/2} Y_{t+j}", size=th.SIZE_MATH_SMALL,
                           color=self.color)
        n_ma = kit.prose(r"Here $k = 7$: one full week, so the weekend peak cancels.", size=th.SIZE_SMALL,
                         width=4.8)
        f_fit = kit.formula(rf"\hat Y_t = a + bt = {a:.1f} + {b:.2f}\,t", size=th.SIZE_MATH_SMALL,
                            color=self.colors[1])
        n_fit = kit.prose(r"Least squares, with time on the horizontal axis.", size=th.SIZE_SMALL, width=4.8)
        right = VGroup(f_ma, n_ma, f_fit, n_fit).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, xt, raw, smooth, fit), right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Daily sales spike every weekend. "
            "A moving average shows the trend through that wobble. "
            "Replace each day with the average of it and three neighbours on each side. "
            "Seven days is one full week, so every average holds one weekend and the peaks cancel. "
            "Then fit a straight line by least squares, with time along the horizontal axis. "
            f"Here a is about {a:.0f}, the level at time zero, and b is about {b:.0f} bottle a day."
        ) as t:
            self.play(Create(ax), FadeIn(xt), Create(raw[0]), FadeIn(raw[1]), run_time=1.4)
            t.wait_until("Replace each day")
            self.play(Write(f_ma), run_time=1.0)
            t.wait_until("Seven days is")
            self.play(Create(smooth), FadeIn(n_ma), run_time=1.6)
            t.wait_until("Then fit a")
            self.play(Create(fit), run_time=1.0)
            t.wait_until("Here a is")
            self.play(Write(f_fit), FadeIn(n_fit), run_time=1.0)

    def index_numbers(self):
        self.slide("index-numbers", "Index numbers: the base year is 100", book_section="s-the-idea")
        years = [2020, 2021, 2022, 2023, 2024]
        price = [50, 56, 65, 74, 80]
        idx = [round(100 * p / price[0]) for p in price]
        ax = kit.axes([0, 5, 1], [0, 180, 20], width=6.2, height=3.8, y_numbers=[0, 100, 160])
        bars = VGroup()
        tags = VGroup()
        yl = VGroup()
        for i, (yr, v) in enumerate(zip(years, idx)):
            p0, p1 = ax.c2p(i + 0.18, 0), ax.c2p(i + 0.82, v)
            rect = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=self.colors[1], fill_opacity=0.4,
                             stroke_color=self.colors[1], stroke_width=2)
            rect.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
            bars.add(rect)
            tags.add(kit.math_label(str(v), size=th.SIZE_LABEL, color=th.INK_2).next_to(rect, UP, buff=0.08))
            yl.add(kit.math_label(str(yr), size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(i + 0.5, 0), DOWN,
                                                                                         buff=0.16))
        base = DashedLine(ax.c2p(0, 100), ax.c2p(5, 100), color=th.INK_4, stroke_width=2)
        plot = VGroup(ax, bars, tags, yl, base)
        f = kit.formula(r"\text{index} = \frac{\text{price this year}}{\text{price in 2020}} \times 100",
                        size=th.SIZE_MATH_SMALL)
        n1 = kit.prose(r"Plastic: 50 in 2020, 80 in 2024, so its index is 160: 60\% dearer.", size=th.SIZE_SMALL,
                       width=5.0)
        n2 = kit.prose(r"A basket of many inputs needs weights. Whose quantities?", size=th.SIZE_SMALL,
                       color=self.color, width=5.0)
        right = VGroup(f, n1, n2).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "An index number compares a quantity with a base period, and that base is set to 100. "
            "Plastic cost 50 in 2020 and 80 in 2024, so the 2024 index is 160: sixty percent higher. "
            "Bright Springs also buys caps and labels, in different amounts. "
            "A basket index has to choose whose quantities to use as weights."
        ) as t:
            self.play(Create(ax), FadeIn(yl), Create(base), run_time=0.8)
            t.wait_until("An index number")
            self.play(Write(f), GrowFromEdge(bars[0], DOWN), FadeIn(tags[0]), run_time=1.0)
            t.wait_until("Plastic cost")
            self.play(LaggedStart(*[AnimationGroup(GrowFromEdge(b_, DOWN), FadeIn(t_)) for b_, t_ in
                                    zip(bars[1:], tags[1:])], lag_ratio=0.3), FadeIn(n1), run_time=1.8)
            t.wait_until("Bright Springs also")
            self.play(FadeIn(n2), run_time=0.8)

    def laspeyres_paasche(self):
        self.slide("laspeyres-paasche", "Laspeyres and Paasche", book_section="s-the-formulas-you-need")
        rows = [["Plastic", "$50$", "$20$", "$80$", "$15$"], ["Caps", "$10$", "$30$", "$12$", "$32$"],
                ["Labels", "$20$", "$10$", "$22$", "$10$"]]
        tab = kit.table(rows, header=["", "$p_0$", "$q_0$", "$p_1$", "$q_1$"], align=["l", "r", "r", "r", "r"],
                        size=th.SIZE_SMALL, row_gap=0.25, col_gap=0.55)
        cap = kit.prose(r"2020 is period 0; 2024 is period 1. Made-up figures.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None)
        lf = kit.formula(r"P_{01}^{L} = \frac{\sum p_1 q_0}{\sum p_0 q_0} \times 100", r"= \frac{2180}{1500} \times 100",
                         r"\approx 145.3", size=th.SIZE_MATH_SMALL)
        pf = kit.formula(r"P_{01}^{P} = \frac{\sum p_1 q_1}{\sum p_0 q_1} \times 100", r"= \frac{1804}{1270} \times 100",
                         r"\approx 142.0", size=th.SIZE_MATH_SMALL)
        lf[2].set_color(self.color)
        pf[2].set_color(self.colors[1])
        lq = kit.prose(r"Laspeyres: what would this year's prices cost for the base year's basket?",
                       size=th.SIZE_LABEL, color=th.INK_3, width=6.6)
        pq = kit.prose(r"Paasche: what does this year's basket cost, against base-year prices?", size=th.SIZE_LABEL,
                       color=th.INK_3, width=6.6)
        right = VGroup(lf, lq, pf, pq).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        pf.shift(DOWN * 0.25)
        pq.shift(DOWN * 0.25)
        left = VGroup(tab, cap).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        why = kit.prose(r"Plastic got dearest, and its quantity fell. Laspeyres keeps the old, larger quantity, so it "
                        r"shows the bigger rise.", size=th.SIZE_SMALL, color=th.INK_2, width=12.4)
        col = VGroup(row, why).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Here is a made-up basket for 2020 and 2024. "
            "Laspeyres weights prices with the base year's quantities: the 2020 basket at this year's prices. "
            "Here that comes to about 145. "
            "Paasche weights with this year's quantities instead. "
            "Here that comes to about 142. "
            "Plastic rose the most, and the company bought less of it. "
            "Laspeyres keeps the old, larger quantity, so it shows the bigger rise."
        ) as t:
            self.play(FadeIn(tab.rules), *[FadeIn(VGroup(*row_)) for row_ in tab.cells], FadeIn(cap), run_time=1.0)
            t.wait_until("Laspeyres weights")
            self.play(Write(lf[0]), FadeIn(lq), run_time=1.0)
            t.wait_until("Here that comes to about 145")
            self.play(Write(lf[1:]), run_time=1.0)
            t.wait_until("Paasche weights")
            self.play(Write(pf[0]), FadeIn(pq), run_time=1.0)
            t.wait_until("Here that comes to about 142")
            self.play(Write(pf[1:]), run_time=1.0)
            t.wait_until("Plastic rose")
            self.play(FadeIn(why), Indicate(VGroup(tab.cells[1][2], tab.cells[1][4]), color=self.color), run_time=1.0)

    def chance_or_cause(self):
        self.slide("chance-or-cause", "Chance variation, or an assignable cause",
                   book_section="s-the-idea")
        r = kit.rng(2704)
        hours = np.arange(1, 31)
        means = 500 + r.normal(0, 0.5, 30)
        means[22:] += 2.4  # a valve sticks at hour 23
        ax = kit.axes([0, 31, 5], [497.5, 504.5, 1], width=7.2, height=3.6, x_numbers=[5, 10, 15, 20, 25, 30],
                      y_numbers=[498, 500, 502, 504])
        xt = kit.label("Hour", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, DOWN, buff=0.5)
        centre = Line(ax.c2p(0, 500), ax.c2p(31, 500), color=th.INK_3, stroke_width=2)
        ucl = DashedLine(ax.c2p(0, 501.5), ax.c2p(31, 501.5), color=th.BAD, stroke_width=2.5)
        lcl = DashedLine(ax.c2p(0, 498.5), ax.c2p(31, 498.5), color=th.BAD, stroke_width=2.5)
        labs = VGroup(
            kit.label("upper limit", size=th.SIZE_LABEL, color=th.BAD).next_to(ucl, RIGHT, buff=0.12),
            kit.label("centre line", size=th.SIZE_LABEL, color=th.INK_3).next_to(centre, RIGHT, buff=0.12),
            kit.label("lower limit", size=th.SIZE_LABEL, color=th.BAD).next_to(lcl, RIGHT, buff=0.12),
        )
        before = polyline(ax, hours[:22], means[:22], self.color, width=2.5, dots=True, radius=0.07)
        after = polyline(ax, hours[21:], means[21:], self.color, width=2.5, dots=True, radius=0.07)
        flagged = VGroup(*[Circle(radius=0.16, color=th.BAD, stroke_width=3).move_to(ax.c2p(h, m))
                           for h, m in zip(hours, means) if m > 501.5])
        plot = VGroup(ax, xt, centre, ucl, lcl, labs, before, after, flagged)
        defs = VGroup(
            kit.prose(r"\textbf{Chance variation}: vibration, temperature, tolerances. Always there.",
                      size=th.SIZE_SMALL, width=3.7),
            kit.prose(r"\textbf{Assignable cause}: a worn valve, a bad batch of caps. Find it and fix it.",
                      size=th.SIZE_SMALL, color=th.BAD, width=3.7),
        ).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, defs).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "No machine fills every bottle to exactly 500 millilitres. "
            "Some of the wobble is chance variation, present even when the line is working. "
            "Each hour, plot the mean of a small subgroup of bottles. "
            "A control chart draws a centre line and limits above and below it. "
            "Points that stay inside, with no unusual pattern, mean the process is in control. "
            "An assignable cause is something you can name, such as a worn valve. "
            "A point outside the limits is the signal to investigate."
        ) as t:
            self.play(FadeIn(defs[0]), run_time=0.7)
            t.wait_until("Each hour, plot")
            self.play(Create(ax), FadeIn(xt), Create(before[0]), FadeIn(before[1]), run_time=1.6)
            t.wait_until("A control chart draws")
            self.play(Create(centre), Create(ucl), Create(lcl), FadeIn(labs), run_time=1.0)
            t.wait_until("An assignable cause")
            self.play(Create(after[0]), FadeIn(after[1]), FadeIn(defs[1]), run_time=1.4)
            t.wait_until("A point outside")
            self.play(Create(flagged), run_time=0.8)

    def xbar_limits(self):
        self.slide("xbar-limits", "Building the limits", book_section="s-a-worked-example")
        rows = []
        for i, h in enumerate(HOURS):
            rows.append([f"${i + 1}$", ", ".join(str(v) for v in h), f"${np.mean(h):.1f}$", f"${max(h) - min(h)}$"])
        tab = kit.table(rows, header=["Hour", "Fills (ml)", "Mean", "Range"], align=["c", "l", "r", "r"],
                        size=th.SIZE_SMALL, row_gap=0.2, col_gap=0.5)
        steps = kit.Derivation(
            [
                r"\bar{\bar x} &= \tfrac{2509.5}{5} = 501.9",
                r"\bar R &= \tfrac{15}{5} = 3.0",
                r"UCL &= 501.9 + 0.729 \times 3.0 = 504.09",
                r"LCL &= 501.9 - 2.19 = 499.71",
                r"UCL_R &= 2.282 \times 3.0 = 6.85, \quad LCL_R = 0",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.3,
        )
        consts = kit.prose(r"For $n = 4$: $A_2 = 0.729$, $D_3 = 0$, $D_4 = 2.282$.", size=th.SIZE_SMALL,
                           color=self.color, width=None)
        right = VGroup(steps, consts).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(tab, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Bright Springs samples 4 bottles every hour. "
            "Step one: the grand mean is 2509.5 over 5, so 501.9 millilitres. "
            "Step two: the mean range is 15 over 5, so 3. "
            "Step three: for subgroups of 4, A2 is 0.729, D3 is zero, and D4 is 2.282. "
            "Step four: the upper limit is 501.9 plus 0.729 times 3, so 504.09. The lower limit is 499.71. "
            "Step five: the R chart's upper limit is 2.282 times 3, about 6.85, and its lower limit is zero."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      LaggedStart(*[FadeIn(VGroup(*tab.cells[r_][:2])) for r_ in range(1, 6)], lag_ratio=0.2),
                      run_time=1.4)
            self.play(LaggedStart(*[FadeIn(VGroup(*tab.cells[r_][2:])) for r_ in range(1, 6)], lag_ratio=0.2),
                      run_time=1.0)
            t.wait_until("Step one")
            self.play(steps.show(0), run_time=0.8)
            t.wait_until("Step two")
            self.play(steps.show(1), run_time=0.8)
            t.wait_until("Step three")
            self.play(FadeIn(consts), run_time=0.7)
            t.wait_until("Step four")
            self.play(steps.show(2), run_time=0.8)
            t.wait_until("The lower limit")
            self.play(steps.show(3), run_time=0.8)
            t.wait_until("Step five")
            self.play(steps.show(4), run_time=0.8)

    def read_charts(self):
        self.slide("read-charts", "The signal is in the X-bar chart", book_section="s-a-worked-example")
        means = [np.mean(h) for h in HOURS]
        ranges = [max(h) - min(h) for h in HOURS]
        gm, rbar = np.mean(means), np.mean(ranges)
        ucl, lcl = gm + A2 * rbar, gm - A2 * rbar
        uclr = D4 * rbar
        ax1 = kit.axes([0.5, 5.5, 1], [498, 511, 2], width=5.2, height=3.4, x_numbers=[1, 2, 3, 4, 5],
                       y_numbers=[498, 502, 506, 510])
        ax2 = kit.axes([0.5, 5.5, 1], [0, 8, 2], width=5.2, height=3.4, x_numbers=[1, 2, 3, 4, 5],
                       y_numbers=[0, 2, 4, 6, 8])

        def chart(ax, vals, centre, hi, lo, name, hi_tag, lo_tag):
            c = Line(ax.c2p(0.5, centre), ax.c2p(5.5, centre), color=th.INK_3, stroke_width=2)
            u = DashedLine(ax.c2p(0.5, hi), ax.c2p(5.5, hi), color=th.BAD, stroke_width=2.5)
            parts = [c, u]
            if lo is not None:
                parts.append(DashedLine(ax.c2p(0.5, lo), ax.c2p(5.5, lo), color=th.BAD, stroke_width=2.5))
            ut = kit.math_label(hi_tag, size=th.SIZE_LABEL - 2, color=th.BAD).next_to(ax.c2p(5.5, hi), RIGHT, buff=0.1)
            parts.append(ut)
            if lo_tag:
                parts.append(kit.math_label(lo_tag, size=th.SIZE_LABEL - 2, color=th.BAD)
                             .next_to(ax.c2p(5.5, lo), RIGHT, buff=0.1).shift(DOWN * 0.08))
            pts = polyline(ax, range(1, 6), vals, self.color, width=2.5, dots=True, radius=0.08)
            title = kit.label(name, size=th.SIZE_SMALL, color=th.INK_2, weight=SEMIBOLD).next_to(ax, UP, buff=0.2)
            title.align_to(ax, LEFT)
            return VGroup(*parts), pts, title

        lim1, pts1, t1 = chart(ax1, means, gm, ucl, lcl, "X-bar chart: subgroup means", r"504.09", r"499.71")
        lim2, pts2, t2 = chart(ax2, ranges, rbar, uclr, None, "R chart: subgroup ranges", r"6.85", None)
        flag5 = Circle(radius=0.2, color=th.BAD, stroke_width=3).move_to(ax1.c2p(5, means[4]))
        flag4 = Circle(radius=0.2, color=th.WARN, stroke_width=3).move_to(ax1.c2p(4, means[3]))
        g1 = VGroup(t1, ax1, lim1, pts1, flag5, flag4)
        g2 = VGroup(t2, ax2, lim2, pts2)
        charts = VGroup(g1, g2).arrange(RIGHT, buff=1.4)
        verdict = kit.prose(r"Hour 5 shifted the average without becoming less consistent: inspect the filling valve "
                            r"used in hour 5, not the whole machine.", size=th.SIZE_SMALL, color=th.INK_2, width=12.4)
        col = VGroup(charts, verdict).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Plot the five hours on both charts. "
            "On the X-bar chart, hours 1 to 3 sit inside the limits. "
            "Hour 4's mean, 499.5, falls 0.21 below the lower limit of 499.71. "
            "Hour 5's mean, 509.5, sits far above the upper limit. "
            "On the R chart, every range sits inside zero to 6.85. "
            "The average fill shifted up, and the fill did not become less consistent. "
            "Inspect the valve used in hour 5, not the whole machine."
        ) as t:
            self.play(FadeIn(t1), FadeIn(t2), Create(ax1), Create(ax2), FadeIn(lim1), FadeIn(lim2), run_time=1.2)
            t.wait_until("On the X-bar chart")
            self.play(FadeIn(pts1[1][:3]), run_time=0.8)
            t.wait_until("Hour 4's mean")
            self.play(FadeIn(pts1[1][3]), Create(flag4), run_time=0.8)
            t.wait_until("Hour 5's mean")
            self.play(Create(pts1[0]), FadeIn(pts1[1][4]), Create(flag5), run_time=1.0)
            t.wait_until("On the R chart")
            self.play(Create(pts2[0]), FadeIn(pts2[1]), run_time=1.2)
            t.wait_until("The average fill")
            self.play(FadeIn(verdict), run_time=0.8)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Mixing up seasonal (a fixed period) and cyclical (no fixed length).",
                r"Weighting a price index with the wrong period's quantities.",
                r"Treating control limits as a target. They describe chance variation, not a specification.",
                r"Trusting a process because it is in control. It can be stable and centred on the wrong value.",
                r"Chasing chance variation. Adjusting without a cause makes the process less consistent.",
            ],
            size=th.SIZE_SMALL,
            width=12.2,
            marker_color=th.BAD,
            buff=0.36,
        )
        self.place(items, "top-left")
        items.shift(DOWN * 0.15)
        with self.narrate(
            "Five mistakes come up often. "
            "The first mixes up seasonal, which has a fixed period, and cyclical, which has none. "
            "The second weights a price index with the wrong period's quantities. "
            "The third treats control limits as a target. They describe chance variation, not a specification. "
            "The fourth trusts a process because it is in control. It can still be centred on the wrong average. "
            "And the fifth chases chance variation, which adds variation."
        ) as t:
            for i, cue in enumerate(["The first", "The second", "The third", "The fourth", "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
