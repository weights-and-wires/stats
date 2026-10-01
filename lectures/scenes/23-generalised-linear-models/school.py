"""Chapter 23, school tier: odds, log-odds, and logistic regression.

Teaches from content/chapters/23-generalised-linear-models/school.md.
Numbers (checked with numpy/scipy): pilot model log-odds = -3 + 0.5x.
p = 0.2, 0.5, 0.8 give odds 0.25, 1, 4 and log-odds -1.386, 0, 1.386.
Hours 6..10 give log-odds 0, 0.5, 1, 1.5, 2; odds 1, 1.649, 2.718, 4.482,
7.389; probabilities 0.500, 0.622, 0.731, 0.818, 0.881. e^0.5 = 1.6487
(about 1.65, a 65% rise in the odds). At x = 10: e^2 = 7.389, and
7.39/8.39 = 0.881 (about 0.88); four extra hours multiply the odds by
e^(0.5 x 4) = e^2, about 7.4.

Illustrations: pass/fail data (seed 2305), 40 students with hours U(1, 12)
and pass probability from the pilot model; the least-squares straight line
through the 0/1 data is 0.021 + 0.0831x, which passes 1 at about 11.8 hours
and reaches 1.35 at 16 hours. Counts (seed 2302): 50 points, x U(0, 10),
Poisson with mean exp(0.2 + 0.25x); largest count 21.
"""

from manim import *
from scipy.special import expit

import kit
from kit import theme as th

B0, B1 = -3.0, 0.5


def number_line(lo, hi, ticks, width, label, color, arrow=False):
    line = NumberLine(x_range=[lo, hi, 1], length=width, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                      include_ticks=False, include_tip=arrow, tip_width=0.18, tip_height=0.18)
    marks = VGroup()
    for v, txt in ticks:
        tick = Line(line.n2p(v) + DOWN * 0.08, line.n2p(v) + UP * 0.08, color=th.INK_3, stroke_width=2)
        num = kit.math_label(txt, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(tick, DOWN, buff=0.12)
        marks.add(VGroup(tick, num))
    name = kit.label(label, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
    name.next_to(line, LEFT, buff=0.4)
    group = VGroup(line, marks, name)
    group.line = line
    return group


def prob_axes(width, height, x_max=12, x_step=2, x_numbers=(0, 4, 8, 12), x_label=r"\text{hours}", y_lo=0.0,
              y_hi=1.0, y_label=None):
    """Axes for a probability against hours, with 0, 0.5, and 1 marked on the y-axis."""
    ax = kit.axes([0, x_max, x_step], [y_lo, y_hi, 0.25 if y_hi <= 1 else 0.2], width=width, height=height,
                  x_numbers=list(x_numbers), x_label=x_label, y_label=y_label)
    for v, txt in [(0, "0"), (0.5, "0.5"), (1, "1")]:
        n = kit.math_label(txt, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, v), LEFT, buff=0.14)
        ax.add(n)
    return ax


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Generalised linear models. What do you do when the response is a count, or a yes or no?"
            )
        )
        self.line_fails()
        self.odds()
        self.log_odds()
        self.model()
        self.coefficient()
        self.counts()
        self.formulas()
        self.worked_half()
        self.worked_ten()
        self.mistakes()
        self.closing_slide(
            [
                r"Odds are $p/(1-p)$; log-odds can be any real number.",
                r"Logistic regression fits a straight line to the log-odds.",
                r"One more unit of $x$ multiplies the odds by $e^{b_1}$.",
                r"Counts use Poisson regression: a line for the log of the mean count.",
            ],
            narration=(
                "Here is what to keep. Odds are p over 1 minus p, and log-odds can be any real number. "
                "Logistic regression fits a straight line to the log-odds, and that line bends into an S-curve "
                "for the probability. "
                "One more unit of x multiplies the odds by e to the b1. "
                "Counts use Poisson regression: a line for the log of the average count. "
                "Next: what to do when you would rather not name a distribution at all."
            ),
            stepping_up=(
                "The undergraduate lecture derives the S-curve from a distribution and a link, and fits the "
                "coefficients by maximum likelihood."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def line_fails(self):
        self.slide("straight-line-fails", "A straight line is the wrong shape", book_section="s-the-idea")
        r = kit.rng(2305)
        xs = np.sort(r.uniform(1, 12, 40))
        ys = (r.uniform(size=40) < expit(B0 + B1 * xs)).astype(float)
        b1, b0 = np.polyfit(xs, ys, 1)
        ax = prob_axes(8.2, 4.4, x_max=16, x_numbers=(0, 4, 8, 12, 16), x_label=r"\text{hours studied}",
                       y_lo=-0.2, y_hi=1.4)
        jitter = r.uniform(-0.025, 0.025, 40)
        dots = kit.scatter(ax, xs, ys + jitter, color=th.INK_2, radius=0.06, opacity=0.8)
        one = DashedLine(ax.c2p(0, 1), ax.c2p(16, 1), color=th.INK_4, stroke_width=2)
        zero = DashedLine(ax.c2p(0, 0), ax.c2p(16, 0), color=th.INK_4, stroke_width=2)
        cross = (1 - b0) / b1
        line_ok = Line(ax.c2p(0, b0), ax.c2p(cross, 1), color=self.colors[1], stroke_width=4)
        line_bad = Line(ax.c2p(cross, 1), ax.c2p(16, b0 + 16 * b1), color=th.BAD, stroke_width=5)
        bad_tag = kit.prose(r"a chance above 1", size=th.SIZE_LABEL, color=th.BAD, width=None)
        bad_tag.next_to(ax.c2p(14.2, b0 + 14.2 * b1), UL, buff=0.1)
        s_curve = ax.plot(lambda x: float(expit(B0 + B1 * x)), x_range=[0, 16, 0.05], color=self.color,
                          stroke_width=5)
        s_tag = kit.prose(r"S-shaped curve", size=th.SIZE_LABEL, color=self.color, width=None)
        s_tag.next_to(ax.c2p(10.5, float(expit(B0 + B1 * 10.5))), DR, buff=0.12)
        names = VGroup(
            kit.label("pass", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(16, 1), RIGHT, buff=0.12),
            kit.label("fail", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(16, 0), RIGHT, buff=0.12),
        )
        plot = VGroup(ax, one, zero, dots, line_ok, line_bad, bad_tag, s_curve, s_tag, names)
        self.place(plot)
        with self.narrate(
            "Predict whether a student passes from the hours they studied. "
            "The answer is yes or no, so the points sit in two rows: fail at 0, pass at 1. "
            "Fit an ordinary straight line, and it keeps rising. "
            "Push it far enough and it predicts a chance above 1. "
            "What you want is an S-shaped curve that hugs 0, hugs 1, and rises in between."
        ) as t:
            self.play(Create(ax), Create(one), Create(zero), FadeIn(names), run_time=1.0)
            t.wait_until("The answer is")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.04), run_time=2.0)
            t.wait_until("Fit an ordinary")
            self.play(Create(line_ok), run_time=1.2)
            t.wait_until("Push it far")
            self.play(Create(line_bad), FadeIn(bad_tag), run_time=1.0)
            t.wait_until("What you want")
            self.play(Create(s_curve), FadeIn(s_tag), run_time=1.6)

    def odds(self):
        self.slide("odds", "First change of scale: odds", book_section="s-the-idea")
        p_line = number_line(0, 1, [(0, "0"), (0.2, "0.2"), (0.5, "0.5"), (0.8, "0.8"), (1, "1")], 9.0,
                             "probability", self.colors[1])
        odds_line = number_line(0, 5, [(0, "0"), (0.25, "0.25"), (1, "1"), (2, "2"), (3, "3"), (4, "4")], 9.0,
                                "odds", self.color, arrow=True)
        stack = VGroup(p_line, odds_line).arrange(DOWN, buff=1.3)
        p_line.shift(RIGHT * (odds_line.line.get_left()[0] - p_line.line.get_left()[0]))
        formula = kit.formula(r"\text{odds} = \frac{p}{1-p}", size=th.SIZE_MATH_SMALL)
        example = kit.prose(r"80 pass for every 20 who fail: $p = 0.8$, odds 4 to 1.", size=th.SIZE_SMALL,
                            color=th.INK_2, width=None)
        top = VGroup(formula, example).arrange(RIGHT, buff=0.8)
        note = kit.prose(r"Odds run from 0 to infinity, but can never go below 0.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(top, stack, note).arrange(DOWN, buff=0.6)
        self.place(col)
        pairs = [(0.2, 0.25), (0.5, 1.0), (0.8, 4.0)]
        arrows = VGroup(*[Arrow(p_line.line.n2p(p) + DOWN * 0.45, odds_line.line.n2p(o) + UP * 0.12, buff=0,
                                color=th.INK_4, stroke_width=2.5, max_tip_length_to_length_ratio=0.12, tip_length=0.16)
                          for p, o in pairs])
        dots_p = VGroup(*[Dot(p_line.line.n2p(p), radius=0.08, color=self.colors[1]) for p, _ in pairs])
        dots_o = VGroup(*[Dot(odds_line.line.n2p(o), radius=0.08, color=self.color) for _, o in pairs])
        with self.narrate(
            "Getting that curve takes two changes of scale. "
            "The first is odds. "
            "If 80 out of 100 students pass, the probability is 0.8. "
            "The odds state the same fact as 80 pass for every 20 who fail, or 4 to 1. "
            "A probability of 0.5 gives odds of 1 to 1, and anything above 0.5 gives odds above 1. "
            "Odds run from 0 up to infinity, but they still cannot go below 0."
        ) as t:
            self.play(FadeIn(p_line), run_time=0.8)
            t.wait_until("The first is odds")
            self.play(FadeIn(odds_line), Write(formula), run_time=1.2)
            t.wait_until("If 80 out")
            self.play(FadeIn(dots_p[2], scale=0.5), run_time=0.5)
            t.wait_until("The odds state")
            self.play(GrowArrow(arrows[2]), FadeIn(dots_o[2], scale=0.5), FadeIn(example), run_time=1.0)
            t.wait_until("A probability of 0.5")
            self.play(FadeIn(dots_p[:2]), GrowArrow(arrows[0]), GrowArrow(arrows[1]), FadeIn(dots_o[:2]),
                      run_time=1.2)
            t.wait_until("Odds run from")
            self.play(FadeIn(note), run_time=0.8)

    def log_odds(self):
        self.slide("log-odds", "Second change of scale: log-odds", book_section="s-the-idea")
        p_line = number_line(0, 1, [(0, "0"), (0.2, "0.2"), (0.5, "0.5"), (0.8, "0.8"), (1, "1")], 9.0,
                             "probability", self.colors[1])
        odds_line = number_line(0, 5, [(0, "0"), (0.25, "0.25"), (1, "1"), (2, "2"), (3, "3"), (4, "4")], 9.0,
                                "odds", self.color, arrow=True)
        lo_line = number_line(-2.5, 2.5, [(-1.386, "-1.39"), (0, "0"), (1.386, "1.39")], 9.0, "log-odds",
                              self.colors[2], arrow=True)
        lo_line.line.add_tip(at_start=True, tip_width=0.18, tip_length=0.18)
        stack = VGroup(p_line, odds_line, lo_line).arrange(DOWN, buff=1.0)
        for g in (p_line, lo_line):
            g.shift(RIGHT * (odds_line.line.get_left()[0] - g.line.get_left()[0]))
        formula = kit.formula(r"\text{logit}(p) = \ln\!\left(\frac{p}{1-p}\right)", size=th.SIZE_MATH_SMALL)
        sym = kit.prose(r"Symmetric about 0, and free to run to $\pm\infty$: a straight line makes sense here.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(formula, stack, sym).arrange(DOWN, buff=0.5)
        self.place(col)
        trip = [(0.2, 0.25, -1.386), (0.5, 1.0, 0.0), (0.8, 4.0, 1.386)]
        d_p = VGroup(*[Dot(p_line.line.n2p(a), radius=0.08, color=self.colors[1]) for a, _, _ in trip])
        d_o = VGroup(*[Dot(odds_line.line.n2p(b), radius=0.08, color=self.color) for _, b, _ in trip])
        d_l = VGroup(*[Dot(lo_line.line.n2p(c), radius=0.08, color=self.colors[2]) for _, _, c in trip])
        a1 = VGroup(*[Arrow(p_line.line.n2p(a) + DOWN * 0.45, odds_line.line.n2p(b) + UP * 0.12, buff=0,
                            color=th.INK_4, stroke_width=2.5, max_tip_length_to_length_ratio=0.15, tip_length=0.16) for a, b, _ in trip])
        a2 = VGroup(*[Arrow(odds_line.line.n2p(b) + DOWN * 0.45, lo_line.line.n2p(c) + UP * 0.12, buff=0,
                            color=th.INK_4, stroke_width=2.5, max_tip_length_to_length_ratio=0.15, tip_length=0.16) for _, b, c in trip])
        with self.narrate(
            "The second change is the logarithm of the odds. "
            "The log-odds of a 50-50 chance is 0. "
            "A probability of 0.8 and a probability of 0.2 sit the same distance either side of 0. "
            "As the probability approaches 1 or 0, the log-odds runs towards plus or minus infinity. "
            "So a straight line finally makes sense as a model for the log-odds."
        ) as t:
            self.play(FadeIn(p_line), FadeIn(odds_line), FadeIn(d_p), FadeIn(d_o), FadeIn(a1), run_time=0.9)
            self.play(FadeIn(lo_line), Write(formula), run_time=1.0)
            t.wait_until("The log-odds of a 50-50")
            self.play(GrowArrow(a2[1]), FadeIn(d_l[1], scale=0.5), run_time=0.8)
            t.wait_until("A probability of 0.8")
            self.play(GrowArrow(a2[2]), FadeIn(d_l[2], scale=0.5), GrowArrow(a2[0]), FadeIn(d_l[0], scale=0.5),
                      run_time=1.2)
            t.wait_until("So a straight line")
            self.play(FadeIn(sym), run_time=0.8)

    def model(self):
        self.slide("logistic-model", "A straight line on the log-odds scale", book_section="s-the-idea")
        f = kit.formula(r"\text{log-odds of passing} = b_0 + b_1 \times \text{hours studied}",
                        size=th.SIZE_MATH_SMALL)
        ax1 = kit.axes([0, 12, 2], [-3, 3, 1], width=5.2, height=3.4, x_numbers=[0, 4, 8, 12], y_numbers=[-3, 0, 3],
                       x_label=r"\text{hours}", y_label=r"\text{log-odds}")
        ax2 = prob_axes(5.2, 3.4, y_label=r"\text{probability}")
        line = ax1.plot(lambda x: B0 + B1 * x, x_range=[0, 12], color=self.colors[2], stroke_width=4)
        curve = ax2.plot(lambda x: float(expit(B0 + B1 * x)), x_range=[0, 12, 0.05], color=self.color,
                         stroke_width=4)
        zero1 = DashedLine(ax1.c2p(0, 0), ax1.c2p(12, 0), color=th.INK_4, stroke_width=1.5)
        panels = VGroup(VGroup(ax1, zero1, line), VGroup(ax2, curve)).arrange(RIGHT, buff=1.1)
        arrow = Arrow(panels[0].get_right(), panels[1].get_left(), buff=0.1, color=th.INK_4, stroke_width=3)
        how = kit.prose(r"exponentiate, then $p = \text{odds}/(1+\text{odds})$", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None)
        col = VGroup(f, VGroup(panels, arrow), how).arrange(DOWN, buff=0.5)
        self.place(col)
        hx = ValueTracker(2)
        p1 = always_redraw(lambda: Dot(ax1.c2p(hx.get_value(), B0 + B1 * hx.get_value()), radius=0.09,
                                       color=self.colors[2]))
        p2 = always_redraw(lambda: Dot(ax2.c2p(hx.get_value(), float(expit(B0 + B1 * hx.get_value()))),
                                       radius=0.09, color=self.color))
        with self.narrate(
            "A logistic regression is a straight line fitted to the log-odds. "
            "On the log-odds scale it rises steadily with hours studied. "
            "To get back to a probability, exponentiate, then turn the odds into a probability. "
            "Follow one student along the line. "
            "As the log-odds climbs, the probability traces the S-shaped curve, flattening near 0 and near 1."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("On the log-odds")
            self.play(Create(ax1), Create(zero1), Create(line), run_time=1.2)
            t.wait_until("To get back")
            self.play(GrowArrow(arrow), FadeIn(how), Create(ax2), run_time=1.0)
            t.wait_until("Follow one student")
            self.add(p1, p2)
            self.play(FadeIn(p1), FadeIn(p2), run_time=0.4)
            t.wait_until("As the log-odds")
            self.play(hx.animate.set_value(11), Create(curve), run_time=4.0, rate_func=linear)

    def coefficient(self):
        self.slide("odds-multiplier", "One more hour multiplies the odds", book_section="s-the-idea")
        hours = [6, 7, 8, 9, 10]
        rows = []
        for i, h in enumerate(hours):
            eta = B0 + B1 * h
            mult = r"$\times 1.65$" if i else ""
            step = f"$+{expit(eta) - expit(eta - B1):.2f}$" if i else ""
            rows.append([f"${h}$", f"${eta:g}$", f"${np.exp(eta):.2f}$", mult, f"${expit(eta):.2f}$", step])
        tab = kit.table(rows, header=["hours", "log-odds", "odds", "×", "probability", "+"],
                        align=["r", "r", "r", "r", "r", "r"], size=th.SIZE_SMALL, row_gap=0.24, col_gap=0.55)
        for r_ in range(2, 6):
            tab.cells[r_][3].set_color(self.color)
            tab.cells[r_][5].set_color(th.INK_3)
        table_group = tab
        rule = kit.callout("result", r"$b_1 = 0.5$: each hour multiplies the odds by $e^{0.5} \approx 1.65$, a "
                           r"65\% rise in the odds, at every level of hours. The change in probability is "
                           r"different at every point.", self.tier, width=4.8, size=th.SIZE_SMALL)
        row = VGroup(table_group, rule).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Take the pilot model: log-odds equals minus 3 plus a half times hours. "
            "Each extra hour adds 0.5 to the log-odds, and multiplies the odds by e to the 0.5, about 1.65. "
            "That is a 65 percent rise in the odds, the same at every level of study. "
            "The probability does not move by a fixed amount: 12 points from 6 to 7 hours, but only 6 from 9 to "
            "10."
        ) as t:
            t.wait_until("Take the pilot")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      *[FadeIn(tab.cells[r][c]) for r in range(1, 6) for c in (0, 1)], run_time=1.2)
            t.wait_until("Each extra hour")
            self.play(*[FadeIn(tab.cells[r][2]) for r in range(1, 6)], run_time=0.8)
            self.play(LaggedStart(*[FadeIn(tab.cells[r][3], shift=DOWN * 0.1) for r in range(2, 6)],
                                  lag_ratio=0.3), run_time=1.4)
            t.wait_until("That is a 65")
            self.play(FadeIn(rule, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The probability does")
            self.play(*[FadeIn(tab.cells[r][4]) for r in range(1, 6)], run_time=0.8)
            self.play(LaggedStart(*[FadeIn(tab.cells[r][5], shift=DOWN * 0.1) for r in range(2, 6)],
                                  lag_ratio=0.3), run_time=1.0)

    def counts(self):
        self.slide("counts", "Beyond yes or no: counts", book_section="s-the-idea")
        r = kit.rng(2302)
        xs = np.sort(r.uniform(0, 10, 50))
        ys = r.poisson(np.exp(0.2 + 0.25 * xs))
        ax = kit.axes([0, 10, 2], [0, 24, 4], width=6.4, height=4.0, x_numbers=[0, 2, 4, 6, 8, 10],
                      y_numbers=[0, 8, 16, 24], x_label=r"\text{busyness of the day}", y_label=r"\text{complaints}")
        dots = kit.scatter(ax, xs, ys, color=th.INK_2, radius=0.06, opacity=0.8)
        mean = ax.plot(lambda x: float(np.exp(0.2 + 0.25 * x)), x_range=[0, 10], color=self.color, stroke_width=4)
        plot = VGroup(ax, dots, mean)
        f = kit.formula(r"\ln(\text{average count}) = b_0 + b_1 x", size=th.SIZE_MATH_SMALL, color=self.color)
        pts = kit.bullets(
            [
                r"A count is a whole number, never negative.",
                r"It spreads out more when its average is higher.",
                r"\textbf{Poisson regression} fits a straight line to the log of the average count.",
            ],
            size=th.SIZE_SMALL,
            width=5.2,
        )
        side = VGroup(pts, f).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The same idea reaches counts. "
            "A shop that predicts complaints in a day faces a count. "
            "A count cannot be negative. "
            "And it tends to spread out more when its average is higher. "
            "Counts get Poisson regression. "
            "It fits a straight line to the log of the average count."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("A shop that")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.03), run_time=1.6)
            t.wait_until("A count cannot")
            self.play(FadeIn(pts[0], shift=RIGHT * 0.1), run_time=0.6)
            t.wait_until("And it tends")
            self.play(FadeIn(pts[1], shift=RIGHT * 0.1), run_time=0.6)
            t.wait_until("Counts get")
            self.play(FadeIn(pts[2], shift=RIGHT * 0.1), run_time=0.6)
            t.wait_until("It fits a straight")
            self.play(Write(f), Create(mean), run_time=1.4)

    def formulas(self):
        self.slide("formulas", "The formulas you need", book_section="s-the-formulas-you-need")
        items = [
            ("Odds", r"\text{odds} = \frac{p}{1-p}"),
            ("Log-odds, the logit", r"\text{logit}(p) = \ln\!\left(\frac{p}{1-p}\right)"),
            ("The model", r"\ln\!\left(\frac{p}{1-p}\right) = b_0 + b_1 x"),
            ("Solved for $p$", r"p = \frac{1}{1 + e^{-(b_0 + b_1 x)}}"),
            ("Odds multiplier per unit of $x$", r"e^{b_1}"),
        ]
        cards = VGroup(*[kit.callout("result", kit.formula(tex, size=th.SIZE_MATH_SMALL - 2), self.tier,
                                     title=name, width=4.0) for name, tex in items])
        for c in cards:
            c.panel.stretch_to_fit_height(2.0)
            c[1].stretch_to_fit_height(1.8)
            c[2].move_to(c.panel).align_to(c.panel, LEFT).shift(RIGHT * 0.44)
        top = VGroup(*cards[:3]).arrange(RIGHT, buff=0.3)
        bottom = VGroup(*cards[3:]).arrange(RIGHT, buff=0.3)
        grid = VGroup(top, bottom).arrange(DOWN, buff=0.35)
        self.place(grid)
        with self.narrate(
            "Here are the formulas in one place. "
            "The odds are p over 1 minus p. "
            "The log-odds, also called the logit, is the natural log of the odds. "
            "The logistic regression model sets the log-odds equal to b nought plus b1 times x. "
            "Solved for p, that gives the S-shaped curve: 1 over 1 plus e to the minus b nought plus b1 x. "
            "And one extra unit of x multiplies the odds by e to the b1."
        ) as t:
            for i, cue in enumerate(["The odds are", "The log-odds, also", "The logistic regression",
                                     "Solved for p", "And one extra"]):
                t.wait_until(cue)
                self.play(FadeIn(cards[i], shift=UP * 0.1), run_time=0.7)

    def worked_half(self):
        self.slide("worked-fifty-percent", "Worked example: a 50% pass rate", book_section="s-a-worked-example")
        given = kit.prose(r"Pilot model: $\ln(p/(1-p)) = -3 + 0.5x$, with $x$ the hours studied per week.",
                          size=th.SIZE_SMALL, color=th.INK_2, width=None)
        d = kit.Derivation(
            [
                r"\text{odds} &= \frac{0.5}{1 - 0.5} = 1",
                r"\text{logit}(0.5) &= \ln(1) = 0",
                r"-3 + 0.5(6) &= 0",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        ax = prob_axes(5.2, 3.4, x_numbers=(0, 2, 4, 6, 8, 10, 12))
        curve = ax.plot(lambda x: float(expit(B0 + B1 * x)), x_range=[0, 12, 0.05], color=self.color,
                        stroke_width=4)
        h = DashedLine(ax.c2p(0, 0.5), ax.c2p(6, 0.5), color=th.INK_4, stroke_width=2)
        v = DashedLine(ax.c2p(6, 0), ax.c2p(6, 0.5), color=th.INK_4, stroke_width=2)
        dot = Dot(ax.c2p(6, 0.5), radius=0.1, color=self.colors[1])
        plot = VGroup(ax, curve, h, v, dot)
        row = VGroup(d, plot).arrange(RIGHT, buff=0.9)
        col = VGroup(given, row).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "A pilot study fits the model: log-odds equals minus 3 plus 0.5 times hours studied per week. "
            "A separate group of students who study 6 hours a week has an observed pass rate of exactly 50 "
            "percent. "
            "A probability of 0.5 means odds of 0.5 over 0.5, which is 1. "
            "The log of 1 is 0. "
            "And the fitted model at 6 hours gives minus 3 plus 3, which is also 0. "
        ) as t:
            self.play(FadeIn(given), Create(ax), Create(curve), run_time=1.2)
            t.wait_until("A probability of 0.5")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The log of 1")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("And the fitted")
            self.play(d.show(2), Create(v), Create(h), FadeIn(dot, scale=0.5), run_time=1.2)

    def worked_ten(self):
        self.slide("worked-ten-hours", "Worked example: ten hours a week", book_section="s-a-worked-example")
        d = kit.Derivation(
            [
                r"\text{log-odds} &= -3 + 0.5(10) = 2",
                r"\text{odds} &= e^2 \approx 7.39",
                r"p &= \frac{7.39}{1 + 7.39} = \frac{7.39}{8.39} \approx 0.88",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        left = d
        ax = prob_axes(5.4, 3.6, x_numbers=(0, 2, 4, 6, 8, 10, 12))
        curve = ax.plot(lambda x: float(expit(B0 + B1 * x)), x_range=[0, 12, 0.05], color=self.color,
                        stroke_width=4)
        d6 = Dot(ax.c2p(6, 0.5), radius=0.09, color=self.colors[1])
        d10 = Dot(ax.c2p(10, float(expit(2))), radius=0.1, color=self.colors[1])
        v10 = DashedLine(ax.c2p(10, 0), ax.c2p(10, float(expit(2))), color=th.INK_4, stroke_width=2)
        h10 = DashedLine(ax.c2p(0, float(expit(2))), ax.c2p(10, float(expit(2))), color=th.INK_4, stroke_width=2)
        tag = kit.math_label(r"0.88", size=th.SIZE_LABEL, color=self.colors[1]).next_to(d10, UL, buff=0.08)
        plot = VGroup(ax, curve, d6, v10, h10, d10, tag)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.8)
        meaning = kit.prose(r"Four extra hours multiplied the odds by $e^{0.5 \times 4} = e^2 \approx 7.4$: from a "
                            r"50\% chance to about 88\%.", size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        col = VGroup(row, meaning).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "What does the model predict for a student who studies 10 hours a week? "
            "Step one: compute the log-odds. Minus 3 plus 5 is 2. "
            "Step two: exponentiate to get the odds. e squared is about 7.39. "
            "Step three: turn the odds into a probability. 7.39 over 8.39 is about 0.88. "
            "So this student has roughly an 88 percent chance of passing, against 50 percent at 6 hours. "
            "Four extra hours multiplied the odds by e squared, about 7.4."
        ) as t:
            self.play(Create(ax), Create(curve), FadeIn(d6), run_time=1.0)
            t.wait_until("Step one")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Step two")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Step three")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("So this student")
            self.play(Create(v10), Create(h10), FadeIn(d10, scale=0.5), FadeIn(tag), run_time=1.0)
            t.wait_until("Four extra hours")
            self.play(FadeIn(meaning), run_time=0.8)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Reading $b_1$ as a change in probability. It multiplies the odds.",
                r"Mixing up odds and probability: odds of 4 to 1 mean $p = 0.8$, not $p = 4$.",
                r"Fitting probability with a straight line: it can pass 1 or fall below 0.",
                r"Adding odds multipliers: two extra hours multiply the odds by $e^{2b_1}$, not $2e^{b_1}$.",
                r"Using log-odds for a count. Counts need the log link of Poisson regression.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.34,
        )
        self.place(items, "top-left")
        with self.narrate(
            "The slope is a multiplier on the odds, not an addition to the probability. "
            "Odds of 4 to 1 mean a probability of 0.8. A probability of 4 is not a probability at all. "
            "A straight line for the probability itself can still predict values above 1 or below 0. "
            "Two extra hours multiply the odds by e to the b1 twice, which is e to the 2 b1, not twice e to "
            "the b1. "
            "And log-odds is built for a yes or no. A count needs the log link of Poisson regression."
        ) as t:
            for i, cue in enumerate(["The slope is a", "Odds of 4 to 1", "A straight line for", "Two extra hours",
                                     "And log-odds is"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
