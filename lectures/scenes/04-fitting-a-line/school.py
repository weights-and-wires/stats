"""Chapter 4, school tier: least squares, residuals, and R².

Teaches from content/chapters/04-fitting-a-line/school.md. Numbers (checked
with numpy): eight students with hours x = 2..9 and marks
y = 50, 55, 59, 64, 66, 70, 72, 78 give x-bar = 5.5, y-bar = 64.25,
S_xx = 42, S_xy = 158, S_yy = 601.5; b = 158/42 ≈ 3.7619; a ≈ 43.560;
line ŷ = 43.57 + 3.76 x (tier rounding); at x = 9, ŷ ≈ 77.41 and residual
78 − 77.41 = 0.59; R² = 158²/(42 × 601.5) ≈ 0.988. Predicting at x-bar
returns y-bar exactly. The residuals slide highlights student 4 (x = 5,
y = 64): ŷ ≈ 62.37, residual ≈ +1.63. Extrapolating to 20 hours gives
43.56 + 3.7619 × 20 ≈ 118.8, shown as 119, above the cap of 100. The two-lines slide uses a constructed cloud
(seed 4104, n = 40, sample r exactly 0.5): both regression slopes are 0.5,
so b_yx b_xy = r² = 0.25 (each slope equals r only because both variables
have spread 1). Drawn as y against x, the x-on-y line has slope 2, four times
as steep as the y-on-x slope 0.5.
The eight-student fit has r ≈ 0.994, so those two lines nearly coincide
and are not the picture on that slide.
"""

from manim import *

import kit
from kit import theme as th

HOURS = np.array([2, 3, 4, 5, 6, 7, 8, 9], dtype=float)
MARKS = np.array([50, 55, 59, 64, 66, 70, 72, 78], dtype=float)
XB, YB = 5.5, 64.25
SXX, SXY, SYY = 42.0, 158.0, 601.5
B = SXY / SXX
A = YB - B * XB
R2 = SXY**2 / (SXX * SYY)
# Tier-rounded display values used in the worked example.
A_SHOW, B_SHOW = 43.57, 3.76
YHAT9 = A_SHOW + B_SHOW * 9  # 77.41
RES9 = 78 - YHAT9  # 0.59


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Fitting a line. Given one measurement, what is your best guess at the other?"
            )
        )
        self.the_question()
        self.a_line()
        self.least_squares()
        self.two_lines()
        self.residuals()
        self.formulas()
        self.worked_sums()
        self.worked_fit()
        self.extrapolation()
        self.mistakes()
        self.closing_slide(
            [
                r"Least squares minimises the sum of squared vertical gaps.",
                r"$b = S_{xy}/S_{xx}$, \ $a = \bar y - b\bar x$; the line through $(\bar x,\bar y)$.",
                r"Residuals are actual minus predicted; $R^2$ is the fraction of variation explained.",
                r"Do not extrapolate, and do not read a slope as strength.",
            ],
            narration=(
                "Here is what to keep. Least squares chooses the line that makes the total squared vertical gap "
                "as small as possible. "
                "The slope is S x y over S x x, and the intercept forces the line through the point of means. "
                "A residual is actual minus predicted, and R squared is the fraction of variation the line "
                "accounts for. "
                "Do not stretch the line past the data you measured, and do not read the slope as the strength "
                "of the relationship. "
                "The next chapter is probability as a measure. A fitted line is a guess, and calling a guess good "
                "means saying how it would behave on data you have not seen, which needs a language for uncertainty."
            ),
            stepping_up=(
                r"The undergraduate lecture derives $b$ and $a$ by calculus, and shows why predictions shrink "
                r"towards the mean."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def the_question(self):
        self.slide("the-question", "Correlation cannot answer this", book_section="s-the-idea")
        ax = kit.axes([1, 10, 1], [45, 85, 5], width=6.2, height=4.2,
                      x_numbers=[2, 4, 6, 8, 10], y_numbers=[50, 60, 70, 80],
                      x_label=r"\text{hours}", y_label=r"\text{marks}")
        pts = kit.scatter(ax, HOURS, MARKS, color=self.color, radius=0.08, opacity=0.95)
        plot = VGroup(ax, pts)
        ask = kit.callout(
            "example",
            r"A student studies for 6 hours next week. What mark should they expect?",
            self.tier,
            width=5.4,
            size=th.SIZE_SMALL,
        )
        note = kit.prose(
            r"$r$ says the two move together. It never hands you a predicted mark.",
            size=th.SIZE_SMALL, color=th.INK_3, width=5.4,
        )
        right = VGroup(ask, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "A teacher has each student's weekly study hours and their marks on the last test. "
            "Plot them: the dots climb from lower left to upper right. "
            "Correlation can say the two numbers move together tightly. "
            "But the question a teacher actually has is different: if a particular student studies for six hours "
            "next week, what mark should they expect? "
            "A correlation coefficient never produces that number. "
            "This chapter builds the tool that does."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Plot them")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.1), run_time=1.6)
            t.wait_until("But the question")
            self.play(FadeIn(ask, shift=UP * 0.1), run_time=0.8)
            t.wait_until("A correlation coefficient")
            self.play(FadeIn(note), run_time=0.7)

    def a_line(self):
        self.slide("a-line", "A line has a slope and an intercept", book_section="s-the-idea")
        ax = kit.axes([0, 10, 1], [40, 85, 5], width=7.0, height=4.0,
                      x_numbers=[0, 2, 4, 6, 8, 10], y_numbers=[40, 50, 60, 70, 80],
                      x_label=r"\text{hours}", y_label=r"\text{marks}")
        pts = kit.scatter(ax, HOURS, MARKS, color=th.INK_4, radius=0.07, opacity=0.85)
        line = ax.plot(lambda v: A + B * v, x_range=[1.5, 9.5], color=self.color, stroke_width=th.STROKE_CURVE)
        # Slope triangle near x=5
        x0, x1 = 5.0, 6.0
        y0, y1 = A + B * x0, A + B * x1
        tri = VGroup(
            Line(ax.c2p(x0, y0), ax.c2p(x1, y0), color=th.WARN, stroke_width=3),
            Line(ax.c2p(x1, y0), ax.c2p(x1, y1), color=th.WARN, stroke_width=3),
        )
        rise = kit.math_label(r"b", size=th.SIZE_LABEL, color=th.WARN).next_to(tri[1], RIGHT, 0.1)
        run = kit.math_label(r"1", size=th.SIZE_LABEL, color=th.WARN).next_to(tri[0], DOWN, 0.1)
        intercept = Dot(ax.c2p(0, A), radius=0.09, color=self.color)
        a_tag = kit.math_label(r"a", size=th.SIZE_LABEL, color=self.color).next_to(intercept, LEFT, 0.12)
        stub = DashedLine(ax.c2p(0, A), ax.c2p(1.5, A + 1.5 * B), color=self.color, stroke_width=2)
        plot = VGroup(ax, pts, line, tri, rise, run, stub, intercept, a_tag)
        f = kit.formula(r"y = a + bx")
        notes = kit.bullets(
            [
                r"$b$: extra marks predicted for one extra hour.",
                r"$a$: predicted mark at zero hours.",
            ],
            size=th.SIZE_SMALL,
            width=5.0,
        )
        right = VGroup(f, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A straight line is written y equals a plus b x. "
            "The slope b is the number of extra marks the line predicts for one extra hour of study. "
            "The intercept a is the mark the line predicts at zero hours. "
            "That point sits on the line even if no real student studied zero hours. "
            "The job is to choose the single line that best represents the climb of the dots."
        ) as t:
            self.play(Create(ax), FadeIn(pts), Write(f), run_time=1.2)
            t.wait_until("The slope b")
            self.play(Create(line), run_time=1.0)
            self.play(Create(tri), FadeIn(rise), FadeIn(run), FadeIn(notes[0]), run_time=1.0)
            t.wait_until("The intercept a")
            self.play(Create(stub), FadeIn(intercept, scale=0.5), FadeIn(a_tag), FadeIn(notes[1]), run_time=0.8)

    def least_squares(self):
        self.slide("least-squares", "Least squares: the smallest total squared gap",
                   book_section="s-the-idea")
        ax = kit.axes([1, 10, 1], [45, 85, 5], width=6.4, height=4.2,
                      x_numbers=[2, 4, 6, 8, 10], y_numbers=[50, 60, 70, 80],
                      x_label=r"\text{hours}", y_label=r"\text{marks}")
        pts = kit.scatter(ax, HOURS, MARKS, color=self.color, radius=0.06, opacity=0.95)
        line = ax.plot(lambda v: A + B * v, x_range=[1.5, 9.5], color=self.color, stroke_width=th.STROKE_CURVE)
        resid_lines = VGroup()
        for x, y in zip(HOURS, MARKS):
            yhat = A + B * x
            resid_lines.add(Line(ax.c2p(x, yhat), ax.c2p(x, y), color=th.BAD, stroke_width=5))
        plot = VGroup(ax, line, pts, resid_lines)
        rule = kit.bullets(
            [
                r"Measure each vertical gap.",
                r"Square it, so signs cannot cancel.",
                r"Add the squares. Choose the line that makes the total smallest.",
            ],
            size=th.SIZE_SMALL,
            width=5.2,
        )
        why = kit.prose(r"Squaring also punishes a large gap more than several small ones.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=5.2)
        right = VGroup(rule, why).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Infinitely many lines pass near the dots. "
            "Least squares chooses among them by a plain rule. "
            "For a candidate line, measure the vertical gap between the line and every dot. "
            "Square each gap, so gaps above cannot cancel gaps below. "
            "Add the squares up. "
            "The best line is the one that makes this total as small as possible. "
            "Squaring also punishes a large gap far more than several small ones."
        ) as t:
            self.play(Create(ax), FadeIn(pts), run_time=1.0)
            t.wait_until("For a candidate")
            self.play(Create(line), run_time=0.8)
            self.play(LaggedStart(*[Create(r) for r in resid_lines], lag_ratio=0.12),
                      FadeIn(rule[0]), run_time=1.6)
            t.wait_until("Square each gap")
            self.play(FadeIn(rule[1]), run_time=0.5)
            t.wait_until("Add the squares")
            self.play(FadeIn(rule[2]), run_time=0.5)
            t.wait_until("Squaring also")
            self.play(FadeIn(why), run_time=0.6)

    def two_lines(self):
        self.slide("two-lines", "Two lines, not one", book_section="s-the-idea")
        # A moderate cloud (constructed r = 0.5), so the two lines are visibly apart.
        # On the eight-student data, r is about 0.994 and the lines nearly coincide.
        rng = kit.rng(4104)
        x = rng.normal(size=40)
        w = rng.normal(size=40)
        x = (x - x.mean()) / x.std()
        w = w - w.mean()
        w = w - (w @ x) / (x @ x) * x
        w = w / w.std()
        y = 0.5 * x + np.sqrt(1 - 0.5**2) * w
        ax = kit.axes([-3.2, 3.2, 1], [-3.2, 3.2, 1], width=5.4, height=4.4,
                      x_numbers=[-2, 0, 2], y_numbers=[-2, 0, 2])
        pts = kit.scatter(ax, x, y, color=th.INK_4, radius=0.055, opacity=0.9)
        y_on_x = ax.plot(lambda v: 0.5 * v, x_range=[-2.6, 2.6], color=self.color, stroke_width=th.STROKE_CURVE)
        # x-on-y minimises horizontal gaps: x = 0.5 y, so y = 2x on this plot.
        x_on_y = ax.plot(lambda v: 2.0 * v, x_range=[-1.4, 1.4], color=th.WARN, stroke_width=th.STROKE_CURVE)
        plot = VGroup(ax, pts, y_on_x, x_on_y)
        key = kit.legend([(r"y \text{ on } x", self.color), (r"x \text{ on } y", th.WARN)])
        fact = kit.formula(r"b_{yx}\, b_{xy} = r^2", size=th.SIZE_MATH_SMALL)
        note = kit.prose(
            r"Both variables have the same spread here, so each slope equals $r=0.5$ and their product is $r^2$. Drawn in this plot, the $x$-on-$y$ line has slope $2$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=5.6,
        )
        right = VGroup(key, fact, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The line above predicts marks from hours, by minimising vertical gaps. "
            "You could equally ask the reverse: predict hours from marks, by minimising horizontal gaps. "
            "That produces a different line. "
            "On a tight cloud the two lines nearly overlap, so here the correlation is a moderate 0.5. "
            "Both variables have the same spread here, so each regression slope equals r, 0.5, and their product is r squared. "
            "Drawn on this plot, the line that predicts x rises four times as steeply. "
            "The product equals 1 only when every point sits on one line. "
            "Use the y-on-x line only for predicting y."
        ) as t:
            self.play(Create(ax), FadeIn(pts), run_time=0.9)
            t.wait_until("The line above")
            self.play(Create(y_on_x), FadeIn(key), run_time=1.0)
            t.wait_until("You could equally")
            self.play(Create(x_on_y), run_time=1.0)
            t.wait_until("On a tight cloud")
            self.play(FadeIn(note), run_time=0.6)
            t.wait_until("Both variables")
            self.play(Write(fact), run_time=1.0)

    def residuals(self):
        self.slide("residuals", "Residuals and R²", book_section="s-the-idea")
        ax = kit.axes([1, 10, 1], [45, 85, 5], width=5.6, height=3.8,
                      x_numbers=[2, 4, 6, 8, 10], y_numbers=[50, 60, 70, 80])
        pts = kit.scatter(ax, HOURS, MARKS, color=self.color, radius=0.07, opacity=0.95)
        line = ax.plot(lambda v: A + B * v, x_range=[1.5, 9.5], color=self.color, stroke_width=th.STROKE_CURVE)
        # Highlight student 4 (x = 5, y = 64): residual about +1.63.
        x8, y8 = 5.0, 64.0
        yhat8 = A + B * x8
        gap = Line(ax.c2p(x8, yhat8), ax.c2p(x8, y8), color=th.BAD, stroke_width=6)
        tag = kit.prose(r"residual $=$ actual $-$ predicted", size=th.SIZE_LABEL, color=th.BAD, width=None)
        tag.next_to(ax.c2p(1, 82), RIGHT, buff=0.25)
        pointer = Arrow(tag.get_bottom(), gap.get_center() + LEFT * 0.16, buff=0.1, color=th.BAD, stroke_width=3,
                        tip_length=0.18, max_tip_length_to_length_ratio=0.12)
        plot = VGroup(ax, line, pts, gap, tag, pointer)
        r2 = kit.formula(rf"R^2 \approx {R2:.3f}", color=self.color)
        notes = kit.bullets(
            [
                r"Positive residual: scored above the line.",
                r"$R^2$: fraction of the up-and-down variation in marks the line accounts for.",
                r"$R^2$ near 1 means a tight fit overall, not a perfect prediction for one student.",
            ],
            size=th.SIZE_SMALL,
            width=6.0,
        )
        right = VGroup(r2, notes).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.55)
        self.place(row)
        with self.narrate(
            "For any one student, the residual is the gap between their real mark and the mark the line predicted. "
            "A positive residual means they scored above the line. "
            "R squared answers a different question: across every student, what fraction of the variation in marks "
            "does the line account for? "
            "It sits between 0 and 1. "
            "For these eight students it is about 0.988: the line accounts for almost all of the spread. "
            "That is a claim about the fit overall, not a guarantee about one new student."
        ) as t:
            self.play(Create(ax), Create(line), FadeIn(pts), run_time=1.0)
            t.wait_until("For any one")
            self.play(Create(gap), FadeIn(tag), GrowArrow(pointer), FadeIn(notes[0]), run_time=1.0)
            t.wait_until("R squared answers")
            self.play(Write(r2), FadeIn(notes[1]), run_time=1.0)
            t.wait_until("That is a claim")
            self.play(FadeIn(notes[2]), run_time=0.6)

    def formulas(self):
        self.slide("formulas", "The formulas you need", book_section="s-the-formulas-you-need")
        sums = kit.formula(r"S_{xx} = \sum (x_i-\bar x)^2, \qquad S_{xy} = \sum (x_i-\bar x)(y_i-\bar y)",
                           size=th.SIZE_MATH_SMALL)
        fit = kit.formula(r"b = \frac{S_{xy}}{S_{xx}}, \qquad a = \bar y - b\bar x", color=self.color)
        pred = kit.formula(r"\hat y = a + bx, \qquad \text{residual} = y - \hat y", size=th.SIZE_MATH_SMALL)
        r2 = kit.formula(r"R^2 = \frac{S_{xy}^2}{S_{xx}\,S_{yy}}", size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"The intercept formula forces the line through $(\bar x, \bar y)$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=11.5)
        col = VGroup(sums, fit, pred, r2, note).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Write S x x for the sum of squared deviations of x from its mean, and S x y for the sum of "
            "cross-products of the two deviations. "
            "The slope b is S x y over S x x. "
            "The intercept a is y bar minus b times x bar, which forces the line through the point of means. "
            "The prediction is a plus b x, and the residual is actual y minus that prediction. "
            "R squared is S x y squared over S x x times S y y."
        ) as t:
            self.play(Write(sums), run_time=1.2)
            t.wait_until("The slope b")
            self.play(Write(fit), run_time=1.2)
            t.wait_until("The intercept a")
            self.play(FadeIn(note), run_time=0.6)
            t.wait_until("The prediction is")
            self.play(Write(pred), run_time=1.0)
            t.wait_until("R squared is")
            self.play(Write(r2), run_time=1.0)

    def worked_sums(self):
        self.slide("worked-sums", "Eight students: means and sums", book_section="s-a-worked-example")
        rows = [[f"${i}$", f"${int(x)}$", f"${int(y)}$"] for i, (x, y) in enumerate(zip(HOURS, MARKS), 1)]
        rows.append([r"Sum", "$44$", "$514$"])
        tab = kit.table(rows, header=["", "Hours $x$", "Marks $y$"], align=["l", "r", "r"],
                        size=th.SIZE_SMALL, row_gap=0.12)
        means = kit.Derivation(
            [
                r"\bar x &= 44/8 = 5.5",
                r"\bar y &= 514/8 = 64.25",
                r"S_{xx} &= 42, \qquad S_{xy} = 158",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.35,
        )
        right = VGroup(means).arrange(DOWN)
        row = VGroup(tab, means).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Here is the worked example. Eight students report weekly study hours and marks out of 100. "
            "Step one: the means. 44 over 8 is 5.5 hours, and 514 over 8 is 64.25 marks. "
            "Step two: from the deviations, the two sums the slope needs are S x x equal to 42, and S x y "
            "equal to 158."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*[VGroup(*row) for row in tab.cells])),
                      run_time=1.2)
            t.wait_until("Step one")
            self.play(means.show(0), means.show(1), run_time=1.4)
            t.wait_until("Step two")
            self.play(means.show(2), run_time=1.0)

    def worked_fit(self):
        self.slide("worked-fit", "Slope, prediction, and R²", book_section="s-a-worked-example")
        d = kit.Derivation(
            [
                r"b &= 158/42 \approx 3.76",
                r"a &= 64.25 - 3.76\times 5.5 \approx 43.57",
                r"\hat y &= 43.57 + 3.76x",
                r"\text{at }x=9:\ \hat y &\approx 77.41,\ \text{residual }0.59",
                r"R^2 &= 158^2/(42\times 601.5) \approx 0.988",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.32,
        )
        ax = kit.axes([1, 10, 1], [45, 85, 5], width=5.4, height=4.0,
                      x_numbers=[2, 4, 6, 8, 10], y_numbers=[50, 60, 70, 80])
        pts = kit.scatter(ax, HOURS, MARKS, color=self.color, radius=0.07, opacity=0.95)
        line = ax.plot(lambda v: A_SHOW + B_SHOW * v, x_range=[1.5, 9.5], color=self.color,
                       stroke_width=th.STROKE_CURVE)
        mean_pt = Dot(ax.c2p(XB, YB), radius=0.1, color=th.WARN)
        mean_tag = kit.math_label(r"(\bar x,\bar y)", size=th.SIZE_LABEL, color=th.WARN).next_to(
            mean_pt, UL, buff=0.12)
        plot = VGroup(ax, pts, line, mean_pt, mean_tag)
        read = kit.prose(
            r"Each extra hour is associated with about 3.76 more marks in this sample.",
            size=th.SIZE_SMALL, color=th.INK_3, width=5.6,
        )
        left = VGroup(d, read).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.55)
        self.place(row)
        with self.narrate(
            "Step three: the slope is 158 over 42, about 3.76. "
            "The intercept is 64.25 minus 3.76 times 5.5, about 43.57. "
            "So the fitted line is 43.57 plus 3.76 x, and it passes through the point of means. "
            "For the student who studied 9 hours, the line predicts about 77.41; they scored 78, so the "
            "residual is 0.59 marks. "
            "R squared is about 0.988. "
            "Each extra hour is associated with about 3.76 more marks in this group, and the line accounts for "
            "almost all of the spread."
        ) as t:
            self.play(Create(ax), FadeIn(pts), run_time=0.8)
            t.wait_until("Step three")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("The intercept is")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("So the fitted")
            self.play(d.show(2), Create(line), FadeIn(mean_pt, scale=0.5), FadeIn(mean_tag), run_time=1.2)
            t.wait_until("For the student")
            self.play(d.show(3), run_time=0.9)
            t.wait_until("R squared is about")
            self.play(d.show(4), FadeIn(read), run_time=1.0)

    def extrapolation(self):
        self.slide("extrapolation", "The trap of extrapolation", book_section="s-the-idea")
        ax = kit.axes([0, 22, 2], [40, 130, 10], width=7.2, height=4.0,
                      x_numbers=[0, 5, 10, 15, 20], y_numbers=[50, 70, 90, 110],
                      x_label=r"\text{hours}", y_label=r"\text{marks}")
        pts = kit.scatter(ax, HOURS, MARKS, color=self.color, radius=0.07, opacity=0.95)
        # Solid over data range, dashed beyond
        solid = ax.plot(lambda v: A + B * v, x_range=[2, 9], color=self.color, stroke_width=th.STROKE_CURVE)
        dashed = DashedVMobject(
            ax.plot(lambda v: A + B * v, x_range=[9, 20], color=th.BAD, stroke_width=th.STROKE_CURVE),
            num_dashes=24,
        )
        # Below the x tick numbers, so it clears both the data and the 100 cap line.
        brace = BraceBetweenPoints(ax.c2p(2, 40), ax.c2p(9, 40), direction=DOWN, color=th.INK_3)
        brace.shift(DOWN * 0.5)
        brace_tag = kit.label("fitted range", size=th.SIZE_LABEL, color=th.INK_3).next_to(brace, DOWN, 0.1)
        # Cap at 100
        limit = DashedLine(ax.c2p(0, 100), ax.c2p(22, 100), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
        lim_tag = kit.label("marks capped at 100", size=th.SIZE_LABEL, color=th.INK_4)
        lim_tag.next_to(ax.c2p(6.5, 100), UP, buff=0.15)
        warn_pt = Dot(ax.c2p(20, A + B * 20), radius=0.1, color=th.BAD)
        warn_tag = kit.math_label(rf"{A+B*20:.0f}", size=th.SIZE_LABEL, color=th.BAD).next_to(warn_pt, UR, 0.1)
        plot = VGroup(ax, pts, solid, dashed, brace, brace_tag, limit, lim_tag, warn_pt, warn_tag)
        note = kit.prose(
            r"Nothing in the data says the straight climb continues past 9 hours.",
            size=th.SIZE_SMALL, color=th.INK_3, width=4.6,
        )
        row = VGroup(plot, note).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The line is trustworthy only across the range of hours you actually measured, here 2 to 9. "
            "Stretching it to 20 hours assumes the same straight climb keeps going. "
            "Nothing in the data supports that. "
            "Marks are capped at 100, so a student cannot keep gaining 3.76 marks per extra hour forever. "
            "Predicting outside the range you fitted is extrapolation."
        ) as t:
            self.play(Create(ax), FadeIn(pts), Create(solid), FadeIn(brace), FadeIn(brace_tag), run_time=1.4)
            t.wait_until("Stretching it")
            self.play(Create(dashed), FadeIn(warn_pt, scale=0.5), FadeIn(warn_tag), run_time=1.2)
            t.wait_until("Nothing in the data")
            self.play(FadeIn(note), run_time=0.6)
            t.wait_until("Marks are capped")
            self.play(Create(limit), FadeIn(lim_tag), run_time=0.8)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Extrapolating beyond the hours you measured.",
                r"Reading the slope as the strength of the relationship: units change $b$, not $R^2$.",
                r"Using the $y$-on-$x$ line to predict $x$ from $y$.",
                r"Treating a high $R^2$ as proof that hours caused the marks.",
            ],
            size=th.SIZE_BODY,
            width=12.2,
            marker_color=th.BAD,
            buff=0.4,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four mistakes to avoid. "
            "Extrapolating beyond the hours you measured. "
            "Reading the slope as the strength of the relationship: change the units of hours and the slope "
            "changes, while R squared stays put. "
            "Using the y-on-x line to predict hours from marks. "
            "And treating a high R squared as proof that studying caused the higher marks."
        ) as t:
            for row, cue in zip(items, ["Extrapolating beyond", "Reading the slope", "Using the y-on-x",
                                        "And treating a high"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
