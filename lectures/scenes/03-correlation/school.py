"""Chapter 3, school tier: scatter plots, Pearson's r, and Spearman's r_s.

Teaches from content/chapters/03-correlation/school.md. Numbers (checked
with numpy and scipy):

- Worked example (eight students): x-bar = 48/8 = 6, y-bar = 208/8 = 26;
  sum dx dy = 92, sum dx^2 = 28, sum dy^2 = 310; sqrt(28 * 310) =
  sqrt(8680) = 93.17; r = 92/93.17 = 0.9875, about 0.99.
- Ranks illustration (not in the tier; built for this slide): eight points
  x = 1..8, y = 2, 3, 3.5, 4.5, 5, 6, 6.5, 7.5 give Pearson r = 0.998 and
  Spearman r_s = 1. Adding one point (30, 1) gives Pearson r = -0.350;
  its ranks give sum d^2 = 72, so r_s = 1 - 6(72)/(9 * 80) = 0.40.
- Every other scatter is built so its sample r is exactly the value shown:
  standardised x and an orthogonal standardised w, then y = rho x +
  sqrt(1 - rho^2) w. The hidden-curve cloud is symmetric in x with equal
  noise on mirror points, so its r is exactly 0.
"""

from manim import *

import kit
from kit import theme as th

# Worked example from the tier.
HOURS = [4, 6, 8, 5, 7, 9, 3, 6]
SCORES = [20, 28, 32, 22, 30, 35, 15, 26]


def exact_cloud(seed: int, n: int):
    """Returns standardised (x, w) with sample mean 0, sd 1, and corr(x, w) = 0."""
    r = kit.rng(seed)
    x = r.normal(size=n)
    w = r.normal(size=n)
    x = (x - x.mean()) / x.std()
    w = w - w.mean()
    w = w - (w @ x) / (x @ x) * x
    w = w / w.std()
    return x, w


def with_r(x, w, rho):
    return rho * x + np.sqrt(max(0.0, 1 - rho**2)) * w


def pearson(x, y):
    return float(np.corrcoef(x, y)[0, 1])


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Correlation. How do you measure whether two things move together?"
            )
        )
        self.one_dot()
        self.three_shapes()
        self.one_number()
        self.ranks()
        self.why_multiply()
        self.worked_table()
        self.worked_result()
        self.not_cause()
        self.hidden_curve()
        self.mistakes()
        self.closing_slide(
            [
                r"Plot first: the scatter shows direction and shape.",
                r"$r$ runs from $-1$ to $1$ and measures straight-line tilt.",
                r"Spearman's $r_s$ uses ranks, so one extreme value does less damage.",
                r"A strong $r$ is not cause, and $r = 0$ is not unrelated.",
            ],
            narration=(
                "Here is what to keep. Plot the data first: the scatter shows the direction and the shape. "
                "Pearson's r runs from minus 1 to 1 and measures how tightly the points hug a straight line. "
                "Spearman's coefficient works on ranks, so one extreme value does far less damage. "
                "And a strong r is not proof of cause, while an r of zero does not mean unrelated. "
                "The next chapter turns a correlation into a rule for predicting one variable from the other."
            ),
            stepping_up=(
                r"The undergraduate lecture defines $\rho$ for random variables and proves that it can never "
                r"leave $[-1, 1]$."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def one_dot(self):
        self.slide("one-dot", "One dot for every pair", book_section="s-the-idea")
        x, w = exact_cloud(301, 18)
        y = with_r(x, w, 0.72)
        ax = kit.axes([-3, 3, 1], [-3, 3, 1], width=6.4, height=4.4)
        ax.x_axis.set_opacity(0)
        ax.y_axis.set_opacity(0)
        frame = VGroup(
            Line(ax.c2p(-3, -3), ax.c2p(3, -3), color=th.INK_3, stroke_width=th.STROKE_AXIS),
            Line(ax.c2p(-3, -3), ax.c2p(-3, 3), color=th.INK_3, stroke_width=th.STROKE_AXIS),
        )
        xl = kit.label("Rainfall in the season", size=th.SIZE_LABEL, color=th.INK_3)
        xl.next_to(frame[0], DOWN, buff=0.2)
        yl = kit.label("Crop yield", size=th.SIZE_LABEL, color=th.INK_3).rotate(PI / 2)
        yl.next_to(frame[1], LEFT, buff=0.2)
        plot = VGroup(ax, frame, xl, yl)
        side = kit.bullets(
            [
                r"Each year of records becomes one dot.",
                r"Across: that year's rainfall. Up: that year's yield.",
                r"The shape of the cloud comes before any formula.",
            ],
            size=th.SIZE_SMALL,
            width=5.2,
        )
        row = VGroup(plot, side).arrange(RIGHT, buff=0.8)
        self.place(row)
        dots = kit.scatter(ax, x, y, color=self.color, radius=0.075, opacity=0.9)
        i0 = int(np.argmax(x))
        p = ax.c2p(x[i0], y[i0])
        guide = VGroup(
            DashedLine(ax.c2p(x[i0], -3), p, color=th.INK_4, stroke_width=th.STROKE_HAIRLINE),
            DashedLine(ax.c2p(-3, y[i0]), p, color=th.INK_4, stroke_width=th.STROKE_HAIRLINE),
        )
        with self.narrate(
            "A geography teacher has many years of records: each season's rainfall, and that year's crop yield. "
            "A table of numbers hides the pattern, so plot it instead. "
            "Every year becomes one dot: across by its rainfall, and up by its yield. "
            "Year after year, the dots fill in. "
            "Some years buck the trend, but the cloud climbs from lower left to upper right. "
            "This chapter gives you the number that goes with that picture."
        ) as t:
            self.play(Create(frame), FadeIn(xl), FadeIn(yl), run_time=1.0)
            t.wait_until("Every year becomes")
            self.play(FadeIn(side[1], shift=RIGHT * 0.15), FadeIn(side[0], shift=RIGHT * 0.15), run_time=0.7)
            self.play(Create(guide), run_time=0.6)
            self.play(FadeIn(dots[i0], scale=0.4), run_time=0.5)
            t.wait_until("Year after year")
            others = [d for i, d in enumerate(dots) if i != i0]
            self.play(FadeOut(guide), LaggedStart(*[FadeIn(d, scale=0.4) for d in others], lag_ratio=0.15),
                      run_time=2.6)
            t.wait_until("This chapter")
            self.play(FadeIn(side[2], shift=RIGHT * 0.15), run_time=0.7)

    def three_shapes(self):
        self.slide("three-shapes", "Three shapes a cloud can take", book_section="s-the-idea")
        x, w = exact_cloud(302, 40)
        specs = [
            (0.85, "Positive correlation", "both rise together", self.color),
            (-0.85, "Negative correlation", "one rises as the other falls", th.BAD),
            (0.0, "No linear correlation", "no visible tilt", th.INK_3),
        ]
        panels = VGroup()
        for rho, name, sub, col in specs:
            ax = kit.axes([-3.2, 3.2, 1], [-3.2, 3.2, 1], width=3.5, height=3.5)
            ax.x_axis.set_opacity(0)
            ax.y_axis.set_opacity(0)
            box = Square(side_length=3.5, color=th.RULE_STRONG, stroke_width=th.STROKE_HAIRLINE).move_to(ax)
            pts = kit.scatter(ax, x, with_r(x, w, rho), color=col, radius=0.055, opacity=0.85)
            head = kit.label(name, size=th.SIZE_LABEL, color=col, weight=SEMIBOLD)
            note = kit.label(sub, size=th.SIZE_LABEL - 2, color=th.INK_3)
            cap = VGroup(head, note).arrange(DOWN, buff=0.12)
            cap.next_to(box, DOWN, buff=0.25)
            panel = VGroup(ax, box, pts, cap)
            panel.pts, panel.box, panel.cap = pts, box, cap
            panels.add(panel)
        panels.arrange(RIGHT, buff=0.55, aligned_edge=UP)
        self.place(panels)
        with self.narrate(
            "The shape of the dots tells you almost everything before you calculate anything. "
            "If they drift from bottom left to top right, both variables tend to rise together: "
            "a positive correlation. "
            "If they drift from top left to bottom right, one tends to rise as the other falls: "
            "a negative correlation. "
            "And if they form a shapeless cloud with no tilt, the two show no linear correlation."
        ) as t:
            self.play(*[Create(p.box) for p in panels], run_time=0.8)
            for p, cue in zip(panels, ["If they drift from bottom", "If they drift from top", "And if they form"]):
                t.wait_until(cue)
                self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in p.pts], lag_ratio=0.02),
                          FadeIn(p.cap, shift=UP * 0.1), run_time=1.4)

    def one_number(self):
        self.slide("one-number", "One number for the tilt: r", book_section="s-the-idea")
        x, w = exact_cloud(303, 60)
        rho = ValueTracker(0.0)
        ax = kit.axes([-3.6, 3.6, 1], [-3.6, 3.6, 1], width=5.3, height=5.3)
        ax.x_axis.set_opacity(0)
        ax.y_axis.set_opacity(0)
        box = Square(side_length=5.3, color=th.RULE_STRONG, stroke_width=th.STROKE_HAIRLINE).move_to(ax)
        readout_tpl = kit.math_label(r"r = -0.00", size=th.SIZE_HEADING + 6, color=self.color)
        # Strength guide for |r|.
        bar_len = 6.0
        bar = VGroup()
        bands = [(0.0, 0.3, "weak", th.INK_4), (0.3, 0.7, "moderate", th.WARN), (0.7, 1.0, "strong", self.color)]
        seg_labels = VGroup()
        for lo, hi, name, col in bands:
            seg = Rectangle(width=bar_len * (hi - lo), height=0.22, fill_color=col, fill_opacity=0.35,
                            stroke_width=0)
            seg.move_to(RIGHT * bar_len * ((lo + hi) / 2 - 0.5))
            bar.add(seg)
            lab = kit.label(name, size=th.SIZE_LABEL, color=col)
            lab.next_to(seg, DOWN, buff=0.15)
            seg_labels.add(lab)
        ticks = VGroup()
        for v in (0, 0.3, 0.7, 1):
            tk = kit.math_label(f"{v:g}", size=th.SIZE_LABEL - 2, color=th.INK_3)
            tk.next_to(RIGHT * bar_len * (v - 0.5) + UP * 0.11, UP, buff=0.1)
            ticks.add(tk)
        bar_title = kit.math_label(r"|r|", size=th.SIZE_LABEL, color=th.INK_3)
        bar_title.next_to(bar, LEFT, buff=0.25)
        guide = VGroup(bar, seg_labels, ticks, bar_title)
        ends = VGroup(
            kit.prose(r"$r = 1$: every point on a rising straight line.", size=th.SIZE_SMALL, color=th.INK_2,
                      width=None),
            kit.prose(r"$r = -1$: every point on a falling straight line.", size=th.SIZE_SMALL, color=th.INK_2,
                      width=None),
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        right = VGroup(readout_tpl, ends, guide).arrange(DOWN, buff=0.6)
        row = VGroup(VGroup(ax, box), right).arrange(RIGHT, buff=0.7)
        self.place(row)
        readout_pos = readout_tpl.get_center()

        def pts():
            v = rho.get_value()
            return kit.scatter(ax, x, with_r(x, w, v), color=self.color, radius=0.055, opacity=0.85)

        def readout():
            v = rho.get_value()
            s = f"{v:.2f}"
            if s == "-0.00":
                s = "0.00"
            return kit.math_label(rf"r = {s}", size=th.SIZE_HEADING + 6, color=self.color).move_to(readout_pos)

        def marker():
            v = min(1.0, abs(rho.get_value()))
            return Triangle(color=th.INK, fill_opacity=1, stroke_width=0).scale(0.11).rotate(PI).move_to(
                bar.get_center() + RIGHT * bar_len * (v - 0.5) + UP * 0.26)

        live_pts = always_redraw(pts)
        live_r = always_redraw(readout)
        live_m = always_redraw(marker)
        with self.narrate(
            "Karl Pearson's coefficient, written r, turns the shape into a single number. "
            "It always falls between minus 1 and 1. "
            "As the cloud tilts upwards and tightens, r grows. "
            "At r equal to 1, every point sits exactly on a rising straight line. "
            "At minus 1, every point sits on a falling one. "
            "Real data never sits exactly on a line, so real values of r lie strictly in between. "
            "As a rough guide, a size above 0.7 is strong, 0.3 to 0.7 is moderate, and below 0.3 is weak, "
            "though what counts as strong depends on the subject."
        ) as t:
            self.play(Create(box), FadeIn(live_pts), FadeIn(live_r), run_time=1.0)
            t.wait_until("As the cloud tilts")
            self.play(rho.animate.set_value(0.6), run_time=2.0)
            t.wait_until("At r equal to 1")
            self.play(rho.animate.set_value(1.0), run_time=1.6)
            self.play(FadeIn(ends), run_time=0.5)
            t.wait_until("At minus 1")
            self.play(rho.animate.set_value(-1.0), run_time=2.4)
            t.wait_until("Real data never")
            self.play(rho.animate.set_value(-0.55), run_time=1.4)
            t.wait_until("As a rough guide")
            self.play(FadeIn(guide), FadeIn(live_m), run_time=0.8)
            self.play(rho.animate.set_value(0.82), run_time=2.6)

    def ranks(self):
        self.slide("ranks", "When ranks are more honest than values", book_section="s-the-idea")
        xs = np.array([1, 2, 3, 4, 5, 6, 7, 8, 30.0])
        ys = np.array([2, 3, 3.5, 4.5, 5, 6, 6.5, 7.5, 1.0])
        ax = kit.axes([0, 32, 4], [0, 9, 1], width=6.0, height=4.3, x_numbers=[0, 8, 16, 24, 32],
                      y_numbers=[0, 3, 6, 9])
        pts = kit.scatter(ax, xs[:8], ys[:8], color=self.color, radius=0.075, opacity=0.9)
        odd = Dot(ax.c2p(xs[8], ys[8]), radius=0.1, color=th.BAD)
        odd_tag = kit.label("one extreme value", size=th.SIZE_LABEL, color=th.BAD)
        odd_tag.next_to(odd, UP, buff=0.18).shift(LEFT * 0.4)
        plot = VGroup(ax, pts, odd, odd_tag)
        rows = [["Eight points", "$0.998$", "$1$"], ["Add the extreme point", "$-0.35$", "$0.40$"]]
        tab = kit.table(rows, header=["", r"Pearson $r$", r"Spearman $r_s$"], align=["l", "r", "r"])
        f = kit.formula(r"r_s = 1 - \frac{6\sum d^2}{n(n^2-1)}", size=th.SIZE_MATH_SMALL)
        fnote = kit.prose(r"$d$: the difference between an individual's two ranks; $n$: the number of pairs.",
                          size=th.SIZE_LABEL, color=th.INK_3, width=5.6)
        right = VGroup(tab, f, fnote).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Pearson's r works on the actual numbers, which makes it sensitive to one unusually large or "
            "small value. "
            "These eight points climb almost perfectly: r is about 0.998. "
            "Now add one extreme point, far to the right and low down. "
            "Pearson's r swings all the way to minus 0.35. One point has flipped its sign. "
            "Spearman's rank correlation replaces every value by its rank, 1 for the smallest, "
            "2 for the next, and so on. "
            "The extreme point becomes only the highest rank in x, and the lowest in y, and r s falls "
            "to 0.4, still positive. "
            "Use ranks when your data are already positions, or when a few extreme values would dominate."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("These eight points")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts], lag_ratio=0.1),
                      FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=1.2)
            self.play(FadeIn(VGroup(*tab.cells[1][:2])), run_time=0.5)
            t.wait_until("Now add one")
            self.play(FadeIn(odd, scale=0.4), FadeIn(odd_tag), run_time=0.8)
            t.wait_until("swings all the way")
            self.play(FadeIn(VGroup(*tab.cells[2][:2])), run_time=0.6)
            t.wait_until("Spearman's rank")
            self.play(Write(f), FadeIn(fnote), FadeIn(tab.cells[1][2]), run_time=1.2)
            t.wait_until("The extreme point")
            self.play(FadeIn(tab.cells[2][2]), run_time=0.6)
            self.play(Circumscribe(tab.cells[2][2], color=self.color, buff=0.08), run_time=1.0)

    def why_multiply(self):
        self.slide("why-multiply", "Why the formula multiplies deviations", book_section="s-the-formulas-you-need")
        x, w = exact_cloud(304, 36)
        y = with_r(x, w, 0.6)
        ax = kit.axes([-3, 3, 1], [-3, 3, 1], width=5.2, height=4.6)
        ax.x_axis.set_opacity(0)
        ax.y_axis.set_opacity(0)
        box = Rectangle(width=5.2, height=4.6, color=th.RULE_STRONG, stroke_width=th.STROKE_HAIRLINE).move_to(ax)
        vx = DashedLine(ax.c2p(0, -3), ax.c2p(0, 3), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        hy = DashedLine(ax.c2p(-3, 0), ax.c2p(3, 0), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        lx = kit.math_label(r"\bar x", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, -3), DOWN, buff=0.12)
        ly = kit.math_label(r"\bar y", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(-3, 0), LEFT, buff=0.12)
        plus = VGroup(
            kit.math_label(r"+", size=th.SIZE_HEADING, color=self.color).move_to(ax.c2p(2.5, 2.5)),
            kit.math_label(r"+", size=th.SIZE_HEADING, color=self.color).move_to(ax.c2p(-2.5, -2.5)),
        )
        minus = VGroup(
            kit.math_label(r"-", size=th.SIZE_HEADING, color=th.BAD).move_to(ax.c2p(-2.5, 2.5)),
            kit.math_label(r"-", size=th.SIZE_HEADING, color=th.BAD).move_to(ax.c2p(2.5, -2.5)),
        )
        grey = kit.scatter(ax, x, y, color=th.INK_4, radius=0.06, opacity=0.9)
        sign_cols = [self.color if a * b > 0 else th.BAD for a, b in zip(x, y)]
        coloured = VGroup(*[Dot(ax.c2p(a, b), radius=0.06, color=c, stroke_width=0)
                            for a, b, c in zip(x, y, sign_cols)])
        plot = VGroup(ax, box, vx, hy, lx, ly, plus, minus, grey)
        f = kit.formula(r"r", r"=", r"\frac{\sum d_x d_y}{\sqrt{\sum d_x^2 \, \sum d_y^2}}")
        num = kit.prose(r"$\sum d_x d_y$ is a vote: same-side points push it up, opposite-side points pull it "
                        r"down.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=5.8)
        den = kit.prose(r"The denominator removes the units. The resulting $r$ lies between $-1$ and $1$.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=5.8)
        defs = kit.prose(r"$d_x = x - \bar x$, \ $d_y = y - \bar y$", size=th.SIZE_SMALL, color=th.INK_3,
                         width=None)
        right = VGroup(defs, f, num, den).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        coloured.move_to(grey)
        with self.narrate(
            "Why does the formula look the way it does? "
            "Draw a vertical line through x̄ and a horizontal line through ȳ. "
            "They cut the plot into four boxes. "
            "A point above average on both, or below average on both, has deviations of the same sign, "
            "so their product is positive. "
            "A point above on one and below on the other gives a negative product. "
            "Adding the products is a vote: same-side points vote for a rising pattern, the others for a falling one. "
            "Dividing by the root of the two spreads removes the units. The resulting r lies between minus 1 and 1."
        ) as t:
            self.play(Create(box), FadeIn(grey), run_time=0.8)
            t.wait_until("Draw a vertical")
            self.play(Create(vx), Create(hy), FadeIn(lx), FadeIn(ly), FadeIn(defs), run_time=1.0)
            t.wait_until("A point above average")
            self.play(FadeIn(plus), run_time=0.6)
            t.wait_until("A point above on one")
            self.play(FadeIn(minus), run_time=0.6)
            t.wait_until("Adding the products")
            self.play(FadeTransform(grey, coloured), Write(f), run_time=1.4)
            self.play(FadeIn(num), run_time=0.6)
            t.wait_until("Dividing by the root")
            self.play(FadeIn(den), run_time=0.7)

    def worked_table(self):
        self.slide("worked-table", "Eight students, three sums", book_section="s-a-worked-example")
        xb, yb = 6, 26
        rows = []
        for i, (a, b) in enumerate(zip(HOURS, SCORES), start=1):
            dx, dy = a - xb, b - yb
            rows.append([f"${i}$", f"${a}$", f"${b}$", f"${dx}$", f"${dy}$", f"${dx * dy}$", f"${dx * dx}$",
                         f"${dy * dy}$"])
        rows.append([r"Sum", "$48$", "$208$", "$0$", "$0$", r"$\mathbf{92}$", r"$\mathbf{28}$",
                     r"$\mathbf{310}$"])
        header = ["", "$x$", "$y$", "$d_x$", "$d_y$", "$d_x d_y$", "$d_x^2$", "$d_y^2$"]
        tab = kit.table(rows, header=header, align=["l"] + ["r"] * 7, size=th.SIZE_LABEL, row_gap=0.13,
                        col_gap=0.55)
        means = VGroup(kit.formula(r"\bar x = \tfrac{48}{8} = 6", size=th.SIZE_MATH_SMALL),
                       kit.formula(r"\bar y = \tfrac{208}{8} = 26", size=th.SIZE_MATH_SMALL)
                       ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        check = kit.prose(r"Both deviation columns sum to $0$: that check catches most slips.",
                          size=th.SIZE_SMALL, color=th.INK_3, width=4.2)
        side = VGroup(means, check).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(tab, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        n = len(rows)

        def col(c, upto=n):
            return VGroup(*[tab.cells[r][c] for r in range(0, upto + 1)])

        sum_band = kit.mark(VGroup(*tab.cells[n][5:]))
        with self.narrate(
            "Here is the worked example. Eight students report their hours of study, x, and their test score "
            "out of 50, y. "
            "Step one: the means. 48 over 8 is 6 hours, and 208 over 8 is 26 marks. "
            "Step two: each student's deviations from those means. "
            "Both columns sum to zero, which catches most arithmetic slips. "
            "Step three: multiply the deviations, and square them. "
            "The three sums the formula needs are 92, 28, and 310."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(col(0, n - 1)), FadeIn(col(1, n - 1)), FadeIn(col(2, n - 1)),
                      run_time=1.2)
            t.wait_until("Step one")
            self.play(FadeIn(VGroup(*tab.cells[n][:3])), run_time=0.6)
            self.play(Write(means), run_time=1.2)
            t.wait_until("Step two")
            self.play(FadeIn(col(3, n - 1)), FadeIn(col(4, n - 1)), run_time=1.0)
            t.wait_until("Both columns")
            self.play(FadeIn(VGroup(*tab.cells[n][3:5])), FadeIn(check), run_time=0.8)
            t.wait_until("Step three")
            for c in (5, 6, 7):
                self.play(FadeIn(col(c, n - 1)), run_time=0.6)
            t.wait_until("The three sums")
            self.play(FadeIn(sum_band), FadeIn(VGroup(*tab.cells[n][5:])), run_time=0.8)

    def worked_result(self):
        self.slide("worked-result", "Hours and scores: r is about 0.99", book_section="s-a-worked-example")
        ax = kit.axes([2, 10, 1], [10, 40, 5], width=5.6, height=4.0, x_numbers=[2, 4, 6, 8, 10],
                      y_numbers=[10, 20, 30, 40], x_label=r"\text{hours}", y_label=r"\text{score}")
        pts = kit.scatter(ax, HOURS, SCORES, color=self.color, radius=0.08, opacity=0.95)
        vx = DashedLine(ax.c2p(6, 10), ax.c2p(6, 40), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
        hy = DashedLine(ax.c2p(2, 26), ax.c2p(10, 26), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
        plot = VGroup(ax, pts, vx, hy)
        d = kit.Derivation(
            [
                r"r &= \frac{92}{\sqrt{28 \times 310}}",
                r"&= \frac{92}{\sqrt{8680}} = \frac{92}{93.17}",
                r"&\approx 0.99",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        read = kit.prose(r"Almost exactly on a rising line, for these eight students. It does not say "
                         r"studying \textit{caused} the scores.", size=th.SIZE_SMALL, color=th.INK_3, width=5.6)
        right = VGroup(d, read).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Step four: substitute the sums into the formula. "
            "92, over the root of 28 times 310. "
            "That is 92 over the root of 8680, which is 92 over 93.17. "
            "So r is about 0.99. "
            "In this group of eight students, hours of study and score sit almost exactly on a rising line. "
            "It does not say that studying more caused the higher scores, only that the two moved together "
            "this closely."
        ) as t:
            self.play(Create(ax), LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.1),
                      Create(vx), Create(hy), run_time=1.4)
            t.wait_until("92, over the root")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("That is 92")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So r is about")
            self.play(d.show(2), run_time=0.8)
            self.play(Circumscribe(d.lines[2], color=self.color, buff=0.1), run_time=1.0)
            t.wait_until("It does not say")
            self.play(FadeIn(read), run_time=0.8)

    def not_cause(self):
        self.slide("not-cause", "Moving together is not causing", book_section="s-common-mistakes")

        def node(text, col):
            word = kit.label(text, size=th.SIZE_SMALL, color=th.INK, weight=MEDIUM)
            boxm = RoundedRectangle(width=word.width + 0.6, height=word.height + 0.5, corner_radius=0.12,
                                    fill_color=th.tint(col, 0.12), fill_opacity=1, stroke_color=col,
                                    stroke_width=2)
            word.move_to(boxm)
            return VGroup(boxm, word)

        ice = node("Ice-cream sales", self.color).move_to(LEFT * 3.9 + DOWN * 1.4)
        drown = node("Drowning deaths", self.color).move_to(RIGHT * 3.9 + DOWN * 1.4)
        heat = node("Warm weather", th.WARN).move_to(UP * 1.3)
        link = DashedLine(ice.get_right(), drown.get_left(), color=th.INK_3, stroke_width=th.STROKE_AXIS, buff=0.15)
        link_tag = kit.label("strong positive r", size=th.SIZE_LABEL, color=th.INK_3).next_to(link, UP, buff=0.4)
        cross = VGroup(Line(UL, DR), Line(UR, DL)).set_stroke(th.BAD, 6).scale(0.28).move_to(link)
        no_tag = kit.label("no cause", size=th.SIZE_LABEL, color=th.BAD).next_to(link, DOWN, buff=0.4)
        a1 = Arrow(heat.get_bottom(), ice.get_top(), color=th.WARN, stroke_width=5, buff=0.15)
        a2 = Arrow(heat.get_bottom(), drown.get_top(), color=th.WARN, stroke_width=5, buff=0.15)
        drives = kit.label("drives both", size=th.SIZE_LABEL, color=th.WARN).next_to(heat, RIGHT, buff=0.4)
        diagram = VGroup(ice, drown, heat, link, link_tag, cross, no_tag, a1, a2, drives)
        foot = kit.prose(r"A high $r$ says two variables move together. Ruling out other explanations needs a "
                         r"designed experiment.", size=th.SIZE_SMALL, color=th.INK_3, width=11.5)
        col = VGroup(diagram, foot).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The first mistake shows up in every newspaper's health section. "
            "Ice-cream sales and drowning deaths rise and fall together across the months of the year. "
            "Their correlation is strongly positive. "
            "But nobody eating an ice cream is at greater risk of drowning. "
            "Warmer weather drives both of them. "
            "A high r says two variables move together, not that one drives the other."
        ) as t:
            t.wait_until("Ice-cream sales")
            self.play(FadeIn(ice), FadeIn(drown), run_time=0.8)
            t.wait_until("Their correlation")
            self.play(Create(link), FadeIn(link_tag), run_time=0.8)
            t.wait_until("But nobody")
            self.play(Create(cross), FadeIn(no_tag), run_time=0.7)
            t.wait_until("Warmer weather")
            self.play(FadeIn(heat, shift=DOWN * 0.1), GrowArrow(a1), GrowArrow(a2), FadeIn(drives), run_time=1.2)
            t.wait_until("A high r says")
            self.play(FadeIn(foot), run_time=0.7)

    def hidden_curve(self):
        self.slide("hidden-curve", "r = 0 can hide a strong curve", book_section="s-common-mistakes")
        r = kit.rng(305)
        half = np.sort(r.uniform(0.1, 3.0, 20))
        noise = r.normal(0, 0.45, 20)
        xs = np.concatenate([-half, half])
        ys = np.concatenate([9 - half**2 + noise, 9 - half**2 + noise])
        assert abs(pearson(xs, ys)) < 1e-12
        ax = kit.axes([-3.2, 3.2, 1], [-1, 10, 1], width=6.4, height=4.2)
        ax.y_axis.set_opacity(0)
        pts = kit.scatter(ax, xs, ys, color=self.color, radius=0.07, opacity=0.9)
        curve = ax.plot(lambda v: 9 - v**2, x_range=[-3.0, 3.0], color=th.INK_4, stroke_width=3)
        plot = VGroup(ax, pts, curve)
        tag = kit.formula(r"r = 0.00", color=self.color)
        notes = kit.bullets(
            [
                r"Knowing $x$ tells you a lot about $y$.",
                r"The left half tilts up, the right half tilts down, and the votes cancel.",
                r"$r$ catches straight-line patterns only. Plot the points.",
            ],
            size=th.SIZE_SMALL,
            width=5.4,
        )
        right = VGroup(tag, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "The second mistake runs the other way: trusting an r of zero to mean unrelated. "
            "Here y rises and then falls as x increases. "
            "Knowing x tells you a great deal about y. "
            "Yet r is exactly zero. "
            "The left half tilts up, the right half tilts down, and the votes cancel. "
            "Pearson's r only catches straight-line patterns, so plot the points before you trust the number."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Here y rises")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.03), run_time=1.6)
            self.play(Create(curve), run_time=0.8)
            t.wait_until("Knowing x")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Yet r is")
            self.play(Write(tag), run_time=0.8)
            t.wait_until("The left half")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Pearson's r only")
            self.play(FadeIn(notes[2], shift=RIGHT * 0.15), run_time=0.6)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Reading a strong $r$ as proof of cause and effect.",
                r"Trusting $r = 0$ to mean unrelated: a curve can hide behind it.",
                r"Letting one outlier decide: plot the points before trusting $r$.",
                r"Using Pearson's $r$ on ranks or ratings: use Spearman's $r_s$.",
                r"Reporting $r$ without the scatter plot: one value, many pictures.",
            ],
            size=th.SIZE_BODY,
            width=12.2,
            marker_color=th.BAD,
            buff=0.36,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes to avoid. "
            "Reading a strong r as proof that one variable causes the other. "
            "Trusting an r of zero to mean the variables are unrelated. "
            "Letting one outlier decide the answer. "
            "Using Pearson's r on ranks or ratings, where Spearman's coefficient is the honest tool. "
            "And reporting r without the scatter plot. "
            "The same value of r can come from a clean line, a curve with outliers, or two separate clusters."
        ) as t:
            for row, cue in zip(items, ["Reading a strong", "Trusting an r", "Letting one", "Using Pearson",
                                        "And reporting"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
