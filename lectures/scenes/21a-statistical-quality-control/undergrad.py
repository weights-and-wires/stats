"""Chapter 21a, undergraduate tier: control charts as repeated tests.

Teaches from content/chapters/21a-statistical-quality-control/undergrad.md.
Numbers (checked with scipy, quad for the range moments, simulation for the
CUSUM and EWMA run lengths):
alpha = 2{1 - Phi(3)} = 0.0027, ARL0 = 370.4; P(at least one false alarm in
100 subgroups) = 0.237. Constants: n=2 d2 1.128 d3 0.853 A2 1.880 D3 0 D4 3.267;
n=4 2.059 0.880 0.729 0 2.282; n=5 2.326 0.864 0.577 0 2.114; n=7 2.704 0.833
0.419 0.076 1.924. n=5: c4 0.940, A3 1.427, B3 0 (raw -0.089), B4 2.089.
ARL1 (n=5): delta 1 -> p 0.222, ARL 4.5; delta 0.5 -> p 0.030, ARL 33.4;
individual values, delta 1: 43.9. Western Electric (all four rules, independent normal
individuals; 3000 and 6000 simulated runs): ARL0 92.1, one-sigma shift 9.3. CUSUM K=0.5,
H=5: ARL0 about 465 (467 from 4000 runs), ARL1 10.4 (10.34 from 20000 runs).
EWMA lambda 0.1, L 2.7: limit 2.7*sqrt(0.1/1.9) = 0.619, ARL0 371 (4000 runs),
ARL1 9.7 (9.73 from 20000 runs). Capability: standardised illustration with
LSL = -4, USL = 4, sigma = 1: Cp = 8/6 = 1.33; mean 0 gives Cpk 1.33, mean 1
gives Cpk 1.00. Plan n=50, c=1: Pa(0.01) = 0.911 (producer's risk 0.089),
Pa(0.08) = 0.083 (consumer's risk). AOQ illustration for N = 1000, n = 50,
c = 1: AOQL = 0.0159 at p = 0.032. Worked example: UCL 502.18, LCL 499.42,
R UCL 5.07, sigma-hat 1.032, Cp 1.29, Cpk 1.23, 139 ppm out of spec;
midpoint 501.
"""

import numpy as np
from manim import *
from scipy import stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

# Names the voice would misread; captions keep the written form.
_NAMES = [("Shewhart", "Shoo-hart"), ("Cusum", "Q sum"), ("CUSUM", "Q sum"), ("EWMA", "E W M A")]


def _voiced(text):
    for a, b in _NAMES:
        text = text.replace(a, b)
    return " ".join(spoken(x) for x in split_sentences(text))


def _trace(ax, xs, ys, flag=None, color=None, radius=0.07, flag_color=th.BAD):
    """A thin joined line with dots; points in `flag` are drawn in red."""
    flag = set(flag or [])
    pts = [ax.c2p(x, y) for x, y in zip(xs, ys)]
    line = VMobject(stroke_color=th.INK_4, stroke_width=2)
    line.set_points_as_corners(pts)
    dots = VGroup(*[
        Dot(p, radius=radius, color=flag_color if i in flag else color)
        for i, p in enumerate(pts)
    ])
    out = VGroup(line, dots)
    out.line, out.dots = line, dots
    return out


def _reveal(trace, run_time):
    return [
        Create(trace.line, run_time=run_time, rate_func=linear),
        LaggedStart(*[FadeIn(d, scale=0.5) for d in trace.dots], lag_ratio=1 / max(len(trace.dots), 1),
                    run_time=run_time),
    ]


def _hline(ax, y, x0, x1, color=th.INK_3, dashed=True):
    cls = DashedLine if dashed else Line
    return cls(ax.c2p(x0, y), ax.c2p(x1, y), color=color, stroke_width=th.STROKE_AXIS)


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, tail=th.NARRATION_TAIL):
        return super().narrate(text, say or _voiced(text), tail)

    def construct(self):
        self.title_slide(
            narration=(
                "Statistical quality control. A control chart is a hypothesis test, repeated every time "
                "the operator plots a point. When should the operator stop the line?"
            )
        )
        self.two_kinds()
        self.chart_as_test()
        self.xbar_r()
        self.other_charts()
        self.run_length()
        self.runs_rules()
        self.cusum()
        self.ewma()
        self.capability()
        self.oc_curve()
        self.aoq_double()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"A control chart is a test repeated in time; $\mathrm{ARL}_0 \approx 370$.",
                r"$\bar X$–$R$ limits use $A_2 = 3/(d_2\sqrt n)$.",
                r"CUSUM and EWMA accumulate evidence for small shifts.",
                r"$C_{pk} \le C_p$; an OC curve is a power function.",
            ],
            narration=(
                "A control chart runs one test per point, and its false alarms are counted by the average run length: about 370. "
                "The x̄ and R chart takes its limits from the range, through A 2. "
                "Cusum and EWMA charts accumulate evidence, so they catch small shifts far sooner. "
                "Capability indices compare spread with specification, and C p k never exceeds C p. "
                "An acceptance plan is a test whose power function is the OC curve. "
                "The card names the linear model next, for a target that depends on several inputs. "
                "Stopping whenever the data look interesting stays open here, and the later chapter on anytime-valid inference takes it up."
            ),
            stepping_up=(
                "This chapter has no postgraduate lecture. A graduate course in sequential analysis proves the "
                "CUSUM optimal, and adds change-point detection and Hotelling's T² chart."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def two_kinds(self):
        self.slide("two-kinds", "Chance causes and assignable causes",
                   book_section="s-chance-causes-assignable-causes-and-subgroups")
        r = kit.rng(2)
        ys = np.concatenate([np.clip(r.normal(0, 0.8, 20), -2.2, 2.2), np.clip(r.normal(-1.9, 0.8, 11), -3.2, -0.6)])
        xs = np.arange(1, 32)
        ax = kit.axes([0, 32, 4], [-4, 4, 1], width=9.4, height=3.3, show_y_axis=False)
        shift = _hline(ax, 0, 0, 32, th.INK_4, dashed=False)
        tr = _trace(ax, xs, ys, flag=range(20, 31), color=self.color)
        mark = DashedLine(ax.c2p(20.5, -3.8), ax.c2p(20.5, 2.5), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        left = kit.label("chance causes only", size=th.SIZE_LABEL, color=th.INK_3)
        left.move_to(ax.c2p(10, 3.3))
        right = kit.label("an assignable cause acts", size=th.SIZE_LABEL, color=th.BAD)
        right.move_to(ax.c2p(26.2, 3.3))
        cap = kit.label("subgroup means, in time order", size=th.SIZE_LABEL, color=th.INK_3)
        cap.next_to(ax, DOWN, buff=0.15).align_to(ax, LEFT)
        plot = VGroup(ax, shift, tr, mark, left, right, cap)
        note = kit.prose(r"Rational subgroups: $n = 4$ or $5$, taken close together in time.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(plot, note).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Walter Shewhart split variation into two kinds. "
            "Chance causes are the many small, stable influences. "
            "While only they act, the output behaves like independent draws from one fixed distribution. "
            "Then an assignable cause arrives, and the mean shifts. "
            "You watch through rational subgroups of four or five items, taken close together. "
            "Within a subgroup only chance acts, so its spread estimates σ."
        ) as t:
            self.play(Create(ax), Create(shift), FadeIn(left), run_time=0.8)
            self.play(*_reveal(tr, 4.0))
            t.wait_until("Then an assignable")
            self.play(Create(mark), FadeIn(right), run_time=0.8)
            t.wait_until("You watch through")
            self.play(FadeIn(cap), FadeIn(note), run_time=0.8)

    def chart_as_test(self):
        self.slide("chart-as-test", "A control chart is a repeated test",
                   book_section="s-the-control-chart-as-a-repeated-test")
        r = kit.rng(3)
        ys = list(np.clip(r.normal(0, 0.9, 24), -2.3, 2.3)) + [3.5]
        xs = np.arange(1, 26)
        ax = kit.axes([0, 26, 5], [-4.5, 4.5, 1], width=6.6, height=3.6, show_y_axis=False)
        centre = _hline(ax, 0, 0, 26, th.INK_4, dashed=False)
        ucl = _hline(ax, 3, 0, 26, th.BAD)
        lcl = _hline(ax, -3, 0, 26, th.BAD)
        lab_u = kit.label("UCL", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(26, 3), RIGHT, buff=0.12)
        lab_l = kit.label("LCL", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(26, -3), RIGHT, buff=0.12)
        lab_c = kit.math_label(r"\mu_0", color=th.INK_3).next_to(ax.c2p(26, 0), RIGHT, buff=0.12)
        tr = _trace(ax, xs, ys, flag=[24], color=self.color)
        chart = VGroup(ax, centre, ucl, lcl, lab_u, lab_l, lab_c, tr)
        f1 = kit.formula(r"\mathrm{UCL} = \mu_0 + 3\,\sigma/\sqrt{n}", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\mathrm{LCL} = \mu_0 - 3\,\sigma/\sqrt{n}", size=th.SIZE_MATH_SMALL)
        f3 = kit.formula(r"\alpha = 2\{1 - \Phi(3)\} = 0.0027", size=th.SIZE_MATH_SMALL, colors={r"0.0027": th.BAD})
        forms = VGroup(f1, f2, f3).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(chart, forms).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Plot each subgroup mean against time, with a centre line at μ₀ and limits three standard errors "
            "either side. "
            "Each point is a two-sided z-test of μ equals μ₀, with critical value 3. "
            "For independent normal data in control, its size is α equals 0.0027. "
            "A point outside the limits is rare enough to stop the line, but three sigma is only a convention."
        ) as t:
            self.play(Create(ax), Create(centre), FadeIn(lab_c), run_time=0.8)
            self.play(Create(ucl), Create(lcl), FadeIn(lab_u), FadeIn(lab_l), Write(f1), Write(f2), run_time=1.6)
            t.wait_until("Each point")
            self.play(*_reveal(tr, 3.0))
            t.wait_until("For independent normal data in")
            self.play(Write(f3), run_time=1.2)

    def xbar_r(self):
        self.slide("xbar-r", "Limits from the range",
                   book_section="s-charts-for-the-mean-and-the-spread")
        forms = VGroup(
            kit.formula(r"\hat\sigma = \bar R / d_2", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\bar{\bar x} \pm A_2\bar R,\quad A_2 = \frac{3}{d_2\sqrt n}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"[D_3\bar R,\ D_4\bar R]", size=th.SIZE_MATH_SMALL),
            kit.formula(r"D_{3,4} = 1 \mp 3d_3/d_2", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        rows = [["2", "1.128", "0.853", "1.880", "0", "3.267"],
                ["4", "2.059", "0.880", "0.729", "0", "2.282"],
                ["5", "2.326", "0.864", "0.577", "0", "2.114"],
                ["7", "2.704", "0.833", "0.419", "0.076", "1.924"]]
        tab = kit.table(rows, header=[r"$n$", r"$d_2$", r"$d_3$", r"$A_2$", r"$D_3$", r"$D_4$"],
                        align=["c"] * 6, col_gap=0.45)
        hi = kit.mark(VGroup(*tab.cells[3]))
        row = VGroup(forms, VGroup(tab, hi)).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "For a normal sample, the expected range is d 2 times σ. "
            "So the average range over twenty or so in-control subgroups, divided by d 2, estimates σ. "
            "Substitute that into the three-sigma limits and the x̄ chart is the grand mean plus or minus A 2 "
            "times R bar, with A 2 equal to 3 over d 2 root n. "
            "The R chart runs from D 3 to D 4 times R bar. "
            "For n equal to 5, A 2 is 0.577, and the R chart has no lower limit."
        ) as t:
            self.play(Write(forms[0]), run_time=1.0)
            t.wait_until("Substitute that")
            self.play(Write(forms[1]), run_time=1.6)
            t.wait_until("The R chart runs")
            self.play(Write(forms[2]), Write(forms[3]), run_time=1.4)
            t.wait_until("For n equal to 5")
            self.play(FadeIn(tab.rules), *[FadeIn(VGroup(*tab.cells[i]), run_time=0.5) for i in range(5)])
            self.play(FadeIn(hi), run_time=0.6)

    def other_charts(self):
        self.slide("other-charts", "Charts for large subgroups, proportions, and counts",
                   book_section="s-charts-for-proportions-and-counts")
        rows = [
            [r"$\bar X$–$s$", r"$\bar{\bar x} \pm A_3\bar s,\ \ [B_3\bar s,\ B_4\bar s]$", r"$n > 10$"],
            [r"$p$", r"$\bar p \pm 3\sqrt{\bar p(1-\bar p)/n}$", "fraction nonconforming"],
            [r"$np$", r"$n\bar p \pm 3\sqrt{n\bar p(1-\bar p)}$", "count nonconforming"],
            [r"$c$", r"$\bar c \pm 3\sqrt{\bar c}$", "defects on a unit"],
            [r"$u$", r"$\bar u \pm 3\sqrt{\bar u/n_i}$", "defects per unit"],
        ]
        tab = kit.table(rows, header=["Chart", "Limits", "Used for"], align=["l", "l", "l"], col_gap=0.6)
        note = kit.prose(r"$A_3 = 3/(c_4\sqrt n)$. For $n = 5$: $c_4 = 0.940$, $A_3 = 1.427$, $B_3 = 0$, $B_4 = 2.089$. "
                         r"A negative lower limit is set to 0.", size=th.SIZE_SMALL, color=th.INK_2, width=11)
        col = VGroup(tab, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "For subgroups above about ten, the range wastes information, so you use the standard deviation s. "
            "The x̄ and s chart is the same, with c 4 in place of d 2. "
            "When each item is conforming or not, the count is binomial, which gives the p chart and the n p chart. "
            "Defects on a unit are Poisson, which gives the c chart and the u chart. "
            "Limits are always three standard deviations out, and a negative lower limit becomes zero."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("When each item")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(VGroup(*tab.cells[3])), run_time=0.8)
            t.wait_until("Defects on a unit")
            self.play(FadeIn(VGroup(*tab.cells[4])), FadeIn(VGroup(*tab.cells[5])), run_time=0.8)
            t.wait_until("Limits are always")
            self.play(FadeIn(note), run_time=0.8)

    def run_length(self):
        self.slide("run-length", "Average run length",
                   book_section="s-average-run-length-and-runs-rules")
        n = 5

        def p_of(d):
            s = d * n ** 0.5
            return stats.norm.cdf(-3 + s) + stats.norm.cdf(-3 - s)

        ax = kit.axes([0, 2, 0.5], [0, 2.8, 1], width=5.8, height=3.5, x_numbers=[0, 0.5, 1, 1.5, 2],
                      x_label=r"\delta", decimals=1)
        ticks = VGroup()
        for v, txt in [(0, "1"), (1, "10"), (2, "100")]:
            ticks.add(kit.math_label(txt, size=th.SIZE_LABEL - 2).next_to(ax.c2p(0, v), LEFT, buff=0.14))
        ylab = kit.label("average run length (log scale)", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, 2.8), UP, buff=0.2)
        ylab.align_to(ax.c2p(0, 0), LEFT)
        curve = ax.plot(lambda d: float(np.log10(1 / p_of(d))), x_range=[0, 2, 0.01], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        pts = VGroup()
        labs = VGroup()
        for d, txt, shift in [(0, "370", UR * 0.0 + RIGHT * 0.5), (0.5, "33.4", UR * 0.45), (1, "4.5", UR * 0.45)]:
            pt = Dot(ax.c2p(d, np.log10(1 / p_of(d))), radius=0.09, color=th.BAD)
            pts.add(pt)
            lb = kit.math_label(txt, size=th.SIZE_LABEL, color=th.BAD).move_to(pt.get_center() + shift)
            labs.add(lb)
        plot = VGroup(ax, ticks, ylab, curve, pts, labs)
        f1 = kit.formula(r"\mathrm{ARL} = 1/p", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"p_\delta = \Phi(-3 + \delta\sqrt n) + \Phi(-3 - \delta\sqrt n)", size=th.SIZE_MATH_SMALL)
        f3 = kit.prose(r"$n = 5$, $\mathrm{ARL}_0 \approx 370$", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        forms = VGroup(f1, f2, f3).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, forms).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The run length is the number of points plotted until the first signal. "
            "If each point signals independently with probability p, it is geometric, so the average is 1 over p. "
            "In control, with normal data, p is 0.0027, and the average run length is about 370. "
            "After a shift of δ sigma, signals come sooner. "
            "With subgroups of 5 and δ equal to 1, the average run length falls to 4.5. "
            "For δ equal to a half, it is 33.4. Small shifts take a long time to show."
        ) as t:
            self.play(Create(ax), FadeIn(ticks), FadeIn(ylab), run_time=0.9)
            self.play(Write(f1), run_time=0.8)
            t.wait_until("In control")
            self.play(FadeIn(pts[0]), FadeIn(labs[0]), Write(f3), run_time=0.8)
            t.wait_until("After a shift")
            self.play(Create(curve), Write(f2), run_time=2.2)
            t.wait_until("With subgroups of 5")
            self.play(FadeIn(pts[2]), FadeIn(labs[2]), run_time=0.6)
            t.wait_until("For δ equal to a half")
            self.play(FadeIn(pts[1]), FadeIn(labs[1]), run_time=0.6)

    def runs_rules(self):
        self.slide("runs-rules", "Runs rules buy sensitivity",
                   book_section="s-average-run-length-and-runs-rules")
        ax = kit.axes([0, 10, 1], [-3.4, 3.4, 1], width=5.4, height=3.5, show_y_axis=False)
        lines = VGroup()
        labs = VGroup()
        for k in (1, 2, 3):
            for s in (k, -k):
                lines.add(_hline(ax, s, 0, 10, th.BAD if k == 3 else th.INK_4))
            labs.add(kit.math_label(rf"{k}\sigma", size=th.SIZE_LABEL - 2).next_to(ax.c2p(10, k), RIGHT, buff=0.12))
        centre = _hline(ax, 0, 0, 10, th.INK_3, dashed=False)
        ys = [0.3, 0.8, 0.4, 0.9, 0.5, 0.7, 0.35, 0.6]
        tr = _trace(ax, np.arange(1, 9) + 0.8, ys, flag=[7], color=self.color)
        chart = VGroup(ax, lines, labs, centre, tr)
        rules = kit.bullets([
            r"one point beyond $3\sigma$",
            r"two of three beyond $2\sigma$",
            r"four of five beyond $1\sigma$",
            r"eight in a row on one side",
        ], size=th.SIZE_SMALL, width=5.4, buff=0.3)
        row = VGroup(chart, rules).arrange(RIGHT, buff=0.9)
        note = kit.prose(r"All four rules: $\mathrm{ARL}_0$ falls from 370 to about 92.", size=th.SIZE_SMALL,
                         color=self.color, width=None)
        col = VGroup(row, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "The Western Electric rules add sensitivity. "
            "Besides one point beyond three sigma, they signal on two of three points beyond two sigma, "
            "four of five beyond one sigma, "
            "or eight in a row on one side of the centre line. "
            "Each rule is one more test, so false alarms add up. "
            "For independent normal data, all four together cut the in-control average run length from 370 to about 92. "
            "On individual values, a shift of one sigma is caught in about 9 points instead of 44, "
            "at the price of four times as many false stops."
        ) as t:
            self.play(Create(ax), Create(centre), Create(lines), FadeIn(labs), run_time=1.0)
            t.wait_until("Besides one point")
            self.play(*[FadeIn(r_, shift=RIGHT * 0.15) for r_ in rules[:3]], run_time=2.5)
            t.wait_until("or eight in a row")
            self.play(FadeIn(rules[3], shift=RIGHT * 0.15), *_reveal(tr, 3.0))
            t.wait_until("all four together")
            self.play(FadeIn(note), run_time=0.8)

    def cusum(self):
        self.slide("cusum", "CUSUM accumulates evidence",
                   book_section="s-cusum-and-ewma-charts-for-small-shifts")
        r = kit.rng(1)
        x = np.concatenate([r.normal(0, 1, 15), r.normal(1, 1, 15)])
        cp, cs = 0.0, []
        for v in x:
            cp = max(0.0, v - 0.5 + cp)
            cs.append(cp)
        sig = int(np.argmax(np.array(cs) > 5))
        xs = np.arange(1, 31)
        top = kit.axes([0, 31, 5], [-3.6, 3.6, 1], width=7.2, height=1.9, show_y_axis=False)
        bot = kit.axes([0, 31, 5], [0, 6.2, 1], width=7.2, height=1.9, show_y_axis=False)
        t_lines = VGroup(_hline(top, 3, 0, 31, th.BAD), _hline(top, -3, 0, 31, th.BAD),
                         _hline(top, 0, 0, 31, th.INK_4, dashed=False))
        h_line = _hline(bot, 5, 0, 31, th.BAD)
        tr_x = _trace(top, xs, x, color=self.color, radius=0.06)
        tr_c = _trace(bot, xs, cs, flag=[sig], color=self.color, radius=0.06)
        l1 = kit.label("individual values", size=th.SIZE_LABEL, color=th.INK_3).next_to(top, UP, buff=0.08).align_to(top, LEFT)
        l2 = kit.math_label(r"C_i^+", size=th.SIZE_LABEL, color=th.INK_3).next_to(bot, UP, buff=0.08).align_to(bot, LEFT)
        lH = kit.math_label(r"H", size=th.SIZE_LABEL, color=th.BAD).next_to(bot.c2p(31, 5), RIGHT, buff=0.12)
        VGroup(VGroup(top, t_lines, tr_x), VGroup(bot, h_line, tr_c)).arrange(DOWN, buff=0.7)
        VGroup(bot, h_line, tr_c).shift(RIGHT * (top.get_left()[0] - bot.get_left()[0]))
        l1.next_to(top, UP, buff=0.08).align_to(top, LEFT)
        l2.next_to(bot, UP, buff=0.08).align_to(top, LEFT)
        lH.next_to(bot.c2p(31, 5), RIGHT, buff=0.12)
        plots = VGroup(l1, top, t_lines, tr_x, l2, bot, h_line, lH, tr_c)
        # shift markers were positioned before arranging; build them after instead.
        shifts = VGroup(
            DashedLine(top.c2p(15.5, -3.6), top.c2p(15.5, 3.6), color=th.INK_3, stroke_width=th.STROKE_AXIS),
            DashedLine(bot.c2p(15.5, 0), bot.c2p(15.5, 6.2), color=th.INK_3, stroke_width=th.STROKE_AXIS),
        )
        plots.add(shifts)
        kh = kit.prose(r"$K = 0.5\sigma$, $H = 5\sigma$", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        tab = kit.table([["Shewhart", "43.9"], ["CUSUM", "10.4"]], header=["Chart", r"$\mathrm{ARL}_1$ at $\delta = 1$"],
                        align=["l", "r"], col_gap=0.6)
        side = VGroup(kh, tab).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plots, side).arrange(RIGHT, buff=0.6)
        f = kit.formula(r"C_i^+ = \max\{0,\ x_i - (\mu_0 + K) + C_{i-1}^+\}", size=th.SIZE_MATH_SMALL)
        col = VGroup(row, f).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "A Shewhart chart uses the most recent point alone. "
            "The mean shifts by one sigma after point 15, and no single point reaches the limits. "
            "The CUSUM keeps a running sum of excesses over a reference value K, never letting it go below zero. "
            "Each point adds a little, and the sum climbs steadily. "
            "It crosses H after 9 points. "
            "On average, the CUSUM catches a one-sigma shift in 10.4 points, against 43.9 for the Shewhart chart."
        ) as t:
            self.play(Create(top), Create(bot), Create(t_lines), Create(h_line), FadeIn(l1), FadeIn(l2), FadeIn(lH),
                      run_time=0.9)
            self.play(*_reveal(tr_x, 3.0), Create(shifts[0], run_time=1.0))
            t.wait_until("The CUSUM keeps")
            self.play(Write(f), FadeIn(kh), run_time=1.4)
            t.wait_until("Each point adds")
            self.play(*_reveal(tr_c, 3.0), Create(shifts[1], run_time=1.0))
            t.wait_until("On average")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      FadeIn(VGroup(*tab.cells[2])), run_time=1.0)

    def ewma(self):
        self.slide("ewma", "EWMA smooths instead",
                   book_section="s-cusum-and-ewma-charts-for-small-shifts")
        r = kit.rng(1)
        x = np.concatenate([r.normal(0, 1, 15), r.normal(1, 1, 15)])
        z, zs = 0.0, []
        for v in x:
            z = 0.1 * v + 0.9 * z
            zs.append(z)
        lim = 2.7 * (0.1 / 1.9) ** 0.5
        sig = int(np.argmax(np.abs(zs) > lim))
        ax = kit.axes([0, 31, 5], [-0.85, 0.95, 0.5], width=6.6, height=3.4, show_y_axis=False)
        lines = VGroup(_hline(ax, lim, 0, 31, th.BAD), _hline(ax, -lim, 0, 31, th.BAD),
                       _hline(ax, 0, 0, 31, th.INK_4, dashed=False))
        tr = _trace(ax, np.arange(1, 31), zs, flag=[sig], color=self.color, radius=0.06)
        lab = kit.math_label(r"z_i", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, UP, buff=0.08).align_to(ax, LEFT)
        plot = VGroup(lab, ax, lines, tr)
        f1 = kit.formula(r"z_i = \lambda x_i + (1-\lambda)z_{i-1}", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\mu_0 \pm L\sigma\sqrt{\frac{\lambda}{2-\lambda}}", size=th.SIZE_MATH_SMALL)
        pr = kit.prose(r"$\lambda = 0.1$, $L = 2.7$", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        tab = kit.table([["Shewhart", "370", "43.9"], ["EWMA", "370", "9.7"]],
                        header=["Chart", r"$\mathrm{ARL}_0$", r"$\mathrm{ARL}_1$"], align=["l", "r", "r"], col_gap=0.5)
        side = VGroup(f1, f2, pr, tab).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The EWMA chart smooths instead. "
            "The exponentially weighted moving average z blends the newest value with the previous z, "
            "giving weight λ to the newest. "
            "Its variance settles at σ² times λ over 2 minus λ, which gives the steady-state limits. "
            "With λ equal to 0.1 and L equal to 2.7, the in-control average run length is 370, as for the Shewhart chart. "
            "A one-sigma shift is caught in about 9.7 points, for independent normal values."
        ) as t:
            self.play(Create(ax), Create(lines), FadeIn(lab), run_time=0.9)
            self.play(Write(f1), run_time=1.4)
            t.wait_until("Its variance settles")
            self.play(Write(f2), FadeIn(pr), run_time=1.4)
            t.wait_until("With λ equal to 0.1")
            self.play(*_reveal(tr, 3.0))
            t.wait_until("A one-sigma shift")
            self.play(FadeIn(tab.rules), *[FadeIn(VGroup(*tab.cells[i])) for i in range(3)], run_time=1.0)

    def capability(self):
        self.slide("capability", "Process capability",
                   book_section="s-process-capability")
        m = ValueTracker(0)
        ax = kit.axes([-5, 5, 1], [0, 0.5, 0.1], width=6.2, height=3.0, show_y_axis=False)
        lsl = DashedLine(ax.c2p(-4, 0), ax.c2p(-4, 0.47), color=th.BAD, stroke_width=th.STROKE_AXIS)
        usl = DashedLine(ax.c2p(4, 0), ax.c2p(4, 0.47), color=th.BAD, stroke_width=th.STROKE_AXIS)
        l_l = kit.label("LSL", size=th.SIZE_LABEL, color=th.BAD).next_to(lsl, UP, buff=0.08)
        l_u = kit.label("USL", size=th.SIZE_LABEL, color=th.BAD).next_to(usl, UP, buff=0.08)
        curve = lambda: kit.density(ax, lambda v: stats.norm.pdf(v, m.get_value(), 1), color=self.color)
        live = always_redraw(curve)
        plot = VGroup(ax, lsl, usl, l_l, l_u)
        f1 = kit.formula(r"C_p = \frac{\mathrm{USL} - \mathrm{LSL}}{6\sigma}", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"C_{pk} = \frac{\min(\mathrm{USL} - \mu,\ \mu - \mathrm{LSL})}{3\sigma}", size=th.SIZE_MATH_SMALL)
        v1 = kit.formula(r"C_p = 1.33", size=th.SIZE_MATH_SMALL, color=self.color)
        v2 = kit.formula(r"C_{pk} = 1.00", size=th.SIZE_MATH_SMALL, color=th.BAD)
        vals = VGroup(v1, v2).arrange(RIGHT, buff=0.7)
        side = VGroup(f1, f2, vals).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        # The live curve is drawn at the axes' final position, so add it after placing.
        self.add(live)
        note = kit.prose(r"Here $\mathrm{USL} - \mathrm{LSL} = 8\sigma$; a common target is $C_{pk} \ge 1.33$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=None)
        note.next_to(row, DOWN, buff=0.4)
        with self.narrate(
            "A process in control can still miss the specification. "
            "C p compares the full width of the specification with the process spread, six σ. "
                        "C p k uses only the distance to the nearer limit, so it accounts for centring. "
            "Here the limits sit four σ either side, so a centred process has both indices at 1.33. "
            "Slide the mean one σ off centre: C p stays at 1.33, but C p k falls to 1. "
            "So C p k never exceeds C p, with equality when the mean sits midway."
        ) as t:
            self.play(Create(ax), Create(lsl), Create(usl), FadeIn(l_l), FadeIn(l_u), run_time=0.9)
            t.wait_until("C p compares")
            self.play(Write(f1), run_time=1.2)
            t.wait_until("C p k uses only")
            self.play(Write(f2), run_time=1.6)
            t.wait_until("Here the limits")
            self.play(FadeIn(v1), FadeIn(note), run_time=0.8)
            t.wait_until("Slide the mean")
            self.play(m.animate.set_value(1), run_time=2.0, rate_func=smooth)
            self.play(FadeIn(v2), run_time=0.6)

    def oc_curve(self):
        self.slide("oc-curve", "Acceptance sampling and the OC curve",
                   book_section="s-acceptance-sampling")
        n, c = 50, 1
        Pa = lambda p: stats.binom.cdf(c, n, p)
        ax = kit.axes([0, 0.12, 0.02], [0, 1, 0.25], width=5.8, height=3.4,
                      x_numbers=[0, 0.04, 0.08, 0.12], y_numbers=[0, 0.5, 1], decimals=2, x_label=r"p")
        curve = ax.plot(lambda p: float(Pa(p)), x_range=[0, 0.12, 0.0005], color=self.color, stroke_width=th.STROKE_CURVE)
        d1 = Dot(ax.c2p(0.01, Pa(0.01)), radius=0.09, color=th.BAD)
        d2 = Dot(ax.c2p(0.08, Pa(0.08)), radius=0.09, color=th.BAD)
        v1 = kit.vline(ax, 0.01, Pa(0.01))
        v2 = kit.vline(ax, 0.08, Pa(0.08))
        t1 = kit.math_label(r"\mathrm{AQL}", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(0.01, 0), UP, buff=0.12).shift(RIGHT * 0.6)
        t2 = kit.math_label(r"\mathrm{LTPD}", size=th.SIZE_LABEL, color=th.BAD).move_to(ax.c2p(0.08, 0.27))
        plot = VGroup(ax, curve, v1, v2, d1, d2, t1, t2)
        plan = kit.prose(r"Plan $n = 50$, $c = 1$:", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        f = kit.formula(r"P_a(p) = \sum_{d=0}^{c} \binom{n}{d} p^d (1-p)^{n-d}", size=th.SIZE_MATH_SMALL)
        tab = kit.table([[r"$1\%$", "$0.911$", "$0.089$"], [r"$8\%$", "$0.083$", "$0.083$"]],
                        header=["Defective", r"$P_a$", "Risk"], align=["l", "r", "r"], col_gap=0.5)
        kinds = kit.prose(r"Producer's risk at AQL; consumer's risk at LTPD.", size=th.SIZE_SMALL, color=th.INK_2, width=5.2)
        side = VGroup(f, plan, tab, kinds).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "In acceptance sampling, a buyer inspects n items from a lot and accepts if at most c are defective. "
            "With the lot large compared with n, the chance of acceptance at defective fraction p is a binomial sum. "
            "Plotted against p, it is the operating characteristic curve. "
            "One minus it is the power function of the test. "
            "Two points pin a plan down. "
            "At the acceptable quality level, 1 percent, a good lot is rejected with probability 0.089, the producer's risk. "
            "At the lot tolerance percent defective, 8 percent, a bad lot is accepted with probability 0.083, the consumer's risk."
        ) as t:
            self.play(Create(ax), Write(f), run_time=1.4)
            t.wait_until("Plotted against p")
            self.play(Create(curve), FadeIn(plan), run_time=2.0)
            t.wait_until("Two points pin")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("At the acceptable")
            self.play(Create(v1), FadeIn(d1), FadeIn(t1), FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("At the lot tolerance")
            self.play(Create(v2), FadeIn(d2), FadeIn(t2), FadeIn(VGroup(*tab.cells[2])), FadeIn(kinds), run_time=1.0)

    def aoq_double(self):
        self.slide("aoq-double", "Rectifying inspection and double sampling",
                   book_section="s-acceptance-sampling")
        n, c, N = 50, 1, 1000
        aoq = lambda p: p * stats.binom.cdf(c, n, p) * (N - n) / N
        ps = np.linspace(0.0005, 0.12, 800)
        pk = ps[np.argmax(aoq(ps))]
        ax = kit.axes([0, 0.12, 0.02], [0, 0.02, 0.005], width=5.2, height=3.0, x_numbers=[0, 0.04, 0.08, 0.12],
                      decimals=2, x_label=r"p")
        curve = ax.plot(lambda p: float(aoq(p)), x_range=[0, 0.12, 0.0005], color=self.color, stroke_width=th.STROKE_CURVE)
        peak = Dot(ax.c2p(pk, aoq(pk)), radius=0.09, color=th.BAD)
        pl = kit.math_label(r"\mathrm{AOQL}", size=th.SIZE_LABEL, color=th.BAD).next_to(peak, UP, buff=0.12)
        f1 = kit.formula(r"\mathrm{AOQ}(p) = p\,P_a(p)\,\frac{N-n}{N}", size=th.SIZE_MATH_SMALL)
        left = VGroup(VGroup(ax, curve, peak, pl), f1).arrange(DOWN, buff=0.4)
        rules = kit.bullets([
            r"inspect $n_1$: accept if $d_1 \le c_1$",
            r"reject if $d_1 > c_2$",
            r"else inspect $n_2$ more; accept if $d_1 + d_2 \le c_2$",
        ], size=th.SIZE_SMALL, width=5.8, buff=0.3)
        f2 = kit.formula(r"\mathrm{ASN}(p) = n_1 + n_2\,P(c_1 < d_1 \le c_2)", size=th.SIZE_MATH_SMALL)
        aoql = kit.prose(r"Here $N = 1000$, $n = 50$, $c = 1$: $\mathrm{AOQL} \approx 0.016$ at $p \approx 0.032$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=5.8)
        right = VGroup(rules, f2, aoql).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Under rectifying inspection, every rejected lot is screened completely and its defectives replaced. "
            "The average outgoing quality is p times P a, scaled by N minus n over N. "
            "It is small for good lots and, after screening, for bad ones, so it peaks. "
            "That peak is the average outgoing quality limit, the worst long-run quality the buyer receives, about 0.016 here. "
            "A double sampling plan inspects n 1 items first. "
            "It accepts if d 1 is at most c 1, rejects if d 1 exceeds c 2, and otherwise inspects n 2 more. "
            "Clear-cut lots end at the first sample, so the average sample number is often smaller than a single plan's."
        ) as t:
            self.play(Create(ax), Write(f1), run_time=1.2)
            t.wait_until("It is small")
            self.play(Create(curve), run_time=2.0)
            t.wait_until("That peak")
            self.play(FadeIn(peak), FadeIn(pl), FadeIn(aoql), run_time=0.8)
            t.wait_until("A double sampling")
            self.play(FadeIn(rules[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("It accepts if")
            self.play(FadeIn(rules[1], shift=RIGHT * 0.15), FadeIn(rules[2], shift=RIGHT * 0.15), run_time=1.6)
            t.wait_until("Clear-cut lots")
            self.play(Write(f2), run_time=1.4)

    def assumptions(self):
        self.slide("assumptions", "Where the results fail",
                   book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets([
            r"\textbf{Independence.} Autocorrelation makes limits too tight.",
            r"\textbf{Normality.} The $0.0027$ needs $\bar X$ normal.",
            r"\textbf{Estimated limits.} $\mathrm{ARL}_0$ varies widely around $370$.",
            r"\textbf{Capability needs control.} An unstable process has no one $\sigma$.",
            r"\textbf{Random sampling.} The OC curve fails if you sample the top layer.",
        ], size=th.SIZE_BODY, width=11.5, buff=0.38)
        self.place(rows)
        with self.narrate(
            "The run-length formula treats points as independent. "
            "Positive autocorrelation makes the limits too tight, so false alarms come far more often than once in 370. "
            "The 0.0027 needs x̄ to be normal. "
            "Limits from twenty subgroups carry estimation error, so the true run length varies widely. "
            "Capability needs control, because an unstable process has no single σ. "
            "And the OC curve assumes random sampling from the lot, not the top layer of a pallet."
        ) as t:
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.8)
            for row, cue in zip(rows[1:], ["The 0.0027", "Limits from twenty", "Capability needs", "And the OC"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.8)

    def worked_example(self):
        self.slide("worked-example", "A worked example: the filling line",
                   book_section="s-a-worked-example")
        ax = kit.axes([0, 4, 1], [498.6, 503.6, 1], width=4.6, height=3.5, show_y_axis=False)
        ucl = _hline(ax, 502.18, 0, 4)
        lcl = _hline(ax, 499.42, 0, 4)
        mid = _hline(ax, 500.80, 0, 4, th.INK_4, dashed=False)
        for ln in (ucl, lcl):
            ln.set_color(th.BAD)
        lu = kit.math_label(r"502.18", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(4, 502.18), RIGHT, buff=0.12)
        ll = kit.math_label(r"499.42", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(4, 499.42), RIGHT, buff=0.12)
        lm = kit.math_label(r"500.80", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(4, 500.80), RIGHT, buff=0.12)
        pt = Dot(ax.c2p(2, 502.4), radius=0.11, color=th.BAD)
        lp = kit.math_label(r"502.4", size=th.SIZE_LABEL, color=th.BAD).next_to(pt, UP, buff=0.12)
        chart = VGroup(ax, ucl, lcl, mid, lu, ll, lm, pt, lp)
        tab = kit.table([
            [r"$\bar X$ chart", r"$499.42$ to $502.18$ ml"],
            [r"$R$ chart", r"$0$ to $5.07$ ml"],
            [r"$\hat\sigma = \bar R/d_2$", r"$1.032$ ml"],
            [r"$C_p$", r"$1.29$"],
            [r"$C_{pk}$", r"$1.23$"],
        ], header=["Quantity", "Value"], align=["l", "r"], col_gap=0.7)
        note = kit.prose(r"$n = 5$, $\bar{\bar x} = 500.80$, $\bar R = 2.40$, specification $497$ to $505$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=None)
        row = VGroup(chart, tab).arrange(RIGHT, buff=0.9)
        col = VGroup(note, row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "A filling line takes subgroups of 5 bottles. "
            "Over twenty subgroups, the grand mean is 500.80 millilitres and the average range is 2.40 millilitres. "
                        "With A 2 equal to 0.577, the x̄ chart runs from 499.42 to 502.18, and the R chart from 0 to 5.07. "
            "The next subgroup averages 502.4, above the upper limit. "
            "So the operator stops the line. "
            "The estimate σ hat is 1.032, so C p is 1.29. "
            "But C p k is 1.23, short of 1.33, because the mean sits 0.2 millilitres below the midpoint, 501. "
            "Centring the fill would lift C p k to C p."
        ) as t:
            self.play(FadeIn(note), run_time=0.8)
            t.wait_until("With A 2")
            self.play(Create(ax), Create(ucl), Create(lcl), Create(mid), FadeIn(lu), FadeIn(ll), FadeIn(lm),
                      FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      FadeIn(VGroup(*tab.cells[2])), run_time=1.6)
            t.wait_until("The next subgroup")
            self.play(FadeIn(pt, scale=2), FadeIn(lp), run_time=0.8)
            t.wait_until("The estimate")
            self.play(FadeIn(VGroup(*tab.cells[3])), FadeIn(VGroup(*tab.cells[4])), FadeIn(VGroup(*tab.cells[5])),
                      run_time=1.2)
