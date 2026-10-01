"""Chapter 19, school tier: power, one-sided against two-sided, likelihood ratio.

Teaches from content/chapters/19-optimal-tests/school.md. Numbers (checked
with scipy):

- sigma = 10, n = 25, SE = 10/5 = 2; H0: mu = 100; true mu_1 = 104.
- z_0.05 = 1.645, z_0.025 = 1.96.
- One-sided cut-off 100 + 1.645 * 2 = 103.29; z = (103.29 - 104)/2 =
  -0.355; power P(Z > -0.355) = 0.639, about 64%.
- Two-sided upper cut-off 100 + 1.96 * 2 = 103.92; z = -0.04; power
  P(Z > -0.04) = 0.516, about 52%; the lower tail adds 4e-5.
- Likelihood ratio for the sample mean, N(104, 2^2) against N(100, 2^2):
  Lambda = exp(xbar - 102); Lambda = 1 at 102, 3.63 at 103.29, 7.39 at
  104, 0.14 at 100.
- Power curves over the true mean: one-sided 0.000, 0.004, 0.05, 0.259,
  0.639, 0.912 and two-sided 0.516, 0.170, 0.05, 0.170, 0.516, 0.851 at
  mu = 96, 98, 100, 102, 104, 106.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

MU0, MU1, SE = 100, 104, 2.0
Z1, Z2 = stats.norm.isf(0.05), stats.norm.isf(0.025)
C1, C2 = MU0 + 1.645 * SE, MU0 + 1.96 * SE  # 103.29, 103.92, as the chapter rounds them


def swatch(color, tex: str, opacity: float = 0.45) -> VGroup:
    """A filled square and a prose label, for legends of shaded areas."""
    box = Square(side_length=0.26, fill_color=color, fill_opacity=opacity, stroke_color=color, stroke_width=1.5)
    name = kit.prose(tex, size=th.SIZE_LABEL, color=th.INK_2, width=None)
    return VGroup(box, name).arrange(RIGHT, buff=0.18)


def xbar_axes(width=8.0, height=3.2, lo=92, hi=110):
    return kit.axes([lo, hi, 2], [0, 0.22, 0.05], width=width, height=height, show_y_axis=False,
                    x_numbers=list(range(lo, hi + 1, 4)))


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Optimal tests. Among all tests with the same error rate, which one is the most powerful?"
            )
        )
        self.two_rules()
        self.power()
        self.budget()
        self.two_stories()
        self.formulas()
        self.one_sided_power()
        self.two_sided_power()
        self.power_curves()
        self.mistakes()
        self.closing_slide(
            [
                r"Power: how often a test catches a real effect.",
                r"Compare tests only at the same $\alpha$.",
                r"One-sided spends all of $\alpha$ where the effect can be: $64\%$ against $52\%$ here.",
                r"The likelihood ratio compares two stories about the data.",
            ],
            narration=(
                "Here is what to keep. Power is how often a test catches an effect that is really there, and it "
                "is a different number from the false-alarm rate. "
                "Compare tests only at the same false-alarm rate. "
                "When the direction is known in advance, the one-sided test spends the whole budget where the "
                "effect can appear: 64 percent power against 52 here. "
                "Underneath a good test is a likelihood ratio: two stories about where the data came from."
            ),
            stepping_up=(
                "The undergraduate lecture proves the likelihood-ratio rule is the most powerful test possible, "
                "and extends it to the likelihood ratio test."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def two_rules(self):
        self.slide("two-rules", "Same false-alarm rate, two different rules", book_section="s-the-idea")
        setup = kit.prose(
            r"A fertiliser should raise the mean yield above $100$ kg per plot. Two agronomists test it, and both "
            r"allow a false alarm $5\%$ of the time.",
            size=th.SIZE_BODY, width=12.4,
        )
        a = kit.callout("note", r"Rejects if the yield is unusual in \textbf{either direction}, up or down.",
                        self.tier, title="Agronomist A: two-sided", width=5.9, size=th.SIZE_SMALL)
        b = kit.callout("result", r"The chemistry rules out a drop, so rejects only if the yield is "
                        r"\textbf{unusually high}.", self.tier, title="Agronomist B: one-sided", width=5.9,
                        size=th.SIZE_SMALL)
        cards = VGroup(a, b).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        pa = kit.pill("false alarms 5%", th.BAD, filled=False).next_to(a, DOWN, buff=0.3)
        pb = kit.pill("false alarms 5%", th.BAD, filled=False).next_to(b, DOWN, buff=0.3)
        ask = kit.prose(r"Same data, same $5\%$. Which rule catches a genuine increase more often?",
                        size=th.SIZE_BODY, color=self.color, width=12.4)
        col = VGroup(setup, VGroup(cards, pa, pb), ask).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "A fertiliser should raise yield above 100 kilograms per plot. "
            "Two agronomists both cap false alarms at 5 percent. "
            "The first rejects the no-effect claim if the yield moves in either direction. "
            "The second knows a drop is impossible, so he rejects only if the yield is unusually high. "
            "Both rules hold the same false-alarm rate. "
            "One of them catches a real increase more often."
        ) as t:
            self.play(FadeIn(setup), run_time=0.8)
            t.wait_until("The first rejects")
            self.play(FadeIn(a, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The second knows")
            self.play(FadeIn(b, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Both rules hold")
            self.play(FadeIn(pa), FadeIn(pb), run_time=0.7)
            t.wait_until("One of them catches")
            self.play(FadeIn(ask), run_time=0.7)

    def power(self):
        self.slide("power", "Power: how often a test notices", book_section="s-the-idea")
        ax = xbar_axes()
        null = kit.density(ax, lambda x: stats.norm.pdf(x, MU0, SE), color=th.INK_3, fill_opacity=0)
        alt = kit.density(ax, lambda x: stats.norm.pdf(x, MU1, SE), color=self.color, fill_opacity=0)
        a_area = kit.tail(ax, null.curve, C1, 110, color=th.BAD, opacity=0.55)
        p_area = kit.tail(ax, alt.curve, C1, 110, color=self.color, opacity=0.3)
        cut = kit.vline(ax, C1, 0.21, color=th.INK_2)
        l0 = kit.prose(r"no effect: $\mu = 100$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        l0.move_to(ax.c2p(95.0, 0.17))
        l1 = kit.prose(r"real effect: $\mu = 104$", size=th.SIZE_LABEL, color=self.color, width=None)
        l1.move_to(ax.c2p(108.0, 0.17))
        xl = kit.label("sample mean yield (kg)", size=th.SIZE_LABEL, color=th.INK_3)
        xl.next_to(ax, DOWN, buff=0.5)
        plot = VGroup(ax, null, alt, l0, l1, xl)
        key = VGroup(
            swatch(th.BAD, r"false-alarm rate, $\alpha$", 0.55),
            swatch(self.color, r"power", 0.3),
        ).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        defs = kit.bullets(
            [r"$\alpha$ is chosen in advance and applies when $H_0$ is true.",
             r"Power applies when $H_0$ is false: the rate at which the rule notices."],
            size=th.SIZE_SMALL, width=4.4, buff=0.3,
        )
        side = VGroup(key, defs).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Call the rate at which a test correctly detects a real effect its power. "
            "It is not the same number as the false-alarm rate. "
            "Here is the sample mean's distribution if nothing changed, and its distribution if the fertiliser "
            "really lifts the mean to 104. "
            "A rule rejects when the sample mean passes a cut-off. "
            "The red area, under the no-effect curve, is the false-alarm rate, which you choose in advance. "
            "The green area, under the real-effect curve, is the power: how often the rule notices."
        ) as t:
            t.wait_until("Here is the sample")
            self.play(Create(ax), FadeIn(xl), Create(null.curve), FadeIn(l0), run_time=1.0)
            self.play(Create(alt.curve), FadeIn(l1), run_time=1.0)
            t.wait_until("A rule rejects")
            self.play(Create(cut), run_time=0.6)
            t.wait_until("The red area")
            self.play(FadeIn(a_area), FadeIn(key[0]), FadeIn(defs[0]), run_time=0.9)
            t.wait_until("The green area")
            self.play(FadeIn(p_area), FadeIn(key[1]), FadeIn(defs[1]), run_time=0.9)

    def budget(self):
        self.slide("budget", "Where you spend the 5% budget", book_section="s-the-idea")
        ax = xbar_axes(width=9.0, height=3.4)
        null = kit.density(ax, lambda x: stats.norm.pdf(x, MU0, SE), color=th.INK_3, fill_opacity=0.06)
        s = ValueTracker(0.0)

        def cuts():
            left_a = 0.025 * (1 - s.get_value())
            right_a = 0.025 + 0.025 * s.get_value()
            lo = MU0 - stats.norm.isf(left_a) * SE if left_a > 1e-6 else 92.0
            hi = MU0 + stats.norm.isf(right_a) * SE
            return max(lo, 92.0), hi

        left = always_redraw(lambda: kit.tail(ax, null.curve, 92, max(cuts()[0], 92.01), color=th.BAD, opacity=0.55))
        right = always_redraw(lambda: kit.tail(ax, null.curve, cuts()[1], 110, color=th.BAD, opacity=0.55))
        rline = always_redraw(lambda: kit.vline(ax, cuts()[1], 0.2, color=th.BAD))
        tags0 = VGroup(
            kit.math_label(r"2.5\%", color=th.BAD).move_to(ax.c2p(94.0, 0.04)),
            kit.math_label(r"2.5\%", color=th.BAD).move_to(ax.c2p(106.2, 0.04)),
            kit.math_label(r"103.92", color=th.BAD).move_to(ax.c2p(105.6, 0.215)),
            kit.math_label(r"96.08", color=th.BAD).move_to(ax.c2p(94.4, 0.215)),
        )
        lline = kit.vline(ax, MU0 - Z2 * SE, 0.2, color=th.BAD)
        tags1 = VGroup(
            kit.math_label(r"5\%", color=th.BAD).move_to(ax.c2p(106.2, 0.04)),
            kit.math_label(r"103.29", color=th.BAD).move_to(ax.c2p(105.0, 0.215)),
        )
        plot = VGroup(ax, null)
        h2 = kit.prose(r"Two-sided: $z_{\alpha/2} = 1.96$, half the budget on a drop that cannot happen.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=12.0)
        h1 = kit.prose(r"One-sided: $z_\alpha = 1.645$, the whole budget on the side where the effect can show.",
                       size=th.SIZE_SMALL, color=self.color, width=12.0)
        notes = VGroup(h2, h1).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        col = VGroup(plot, notes).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Think of the 5 percent as a budget of false alarms. "
            "The two-sided rule splits it, rejecting above 103.92 or below 96.08. "
            "A drop cannot happen, so the left half of that budget is wasted. "
            "The one-sided rule moves all of it to the right. "
            "The cut-off falls to 103.29, so a smaller increase counts, at the same false-alarm rate."
        ) as t:
            self.play(Create(ax), FadeIn(null), run_time=0.8)
            t.wait_until("The two-sided rule")
            self.play(FadeIn(left), FadeIn(right), FadeIn(rline), FadeIn(lline), FadeIn(tags0), FadeIn(h2),
                      run_time=1.0)
            t.wait_until("The one-sided rule")
            self.play(FadeOut(lline), FadeOut(tags0), run_time=0.5)
            self.play(s.animate.set_value(1.0), run_time=2.4)
            t.wait_until("The cut-off falls")
            self.play(FadeIn(tags1), FadeIn(h1), run_time=0.8)

    def two_stories(self):
        self.slide("two-stories", "Two stories about the data", book_section="s-the-idea")
        ax = xbar_axes(width=7.4, height=3.4)
        null = kit.density(ax, lambda x: stats.norm.pdf(x, MU0, SE), color=th.INK_3, fill_opacity=0)
        alt = kit.density(ax, lambda x: stats.norm.pdf(x, MU1, SE), color=self.color, fill_opacity=0)
        l0 = kit.prose(r"$\mu = 100$", size=th.SIZE_LABEL, color=th.INK_3, width=None).move_to(ax.c2p(95.2, 0.17))
        l1 = kit.prose(r"$\mu = 104$", size=th.SIZE_LABEL, color=self.color, width=None).move_to(ax.c2p(108.6, 0.17))
        x = ValueTracker(100.0)
        h0 = always_redraw(lambda: Line(ax.c2p(x.get_value(), 0), ax.c2p(x.get_value(), stats.norm.pdf(
            x.get_value(), MU0, SE)), color=th.INK_3, stroke_width=7).shift(LEFT * 0.06))
        h1 = always_redraw(lambda: Line(ax.c2p(x.get_value(), 0), ax.c2p(x.get_value(), stats.norm.pdf(
            x.get_value(), MU1, SE)), color=self.color, stroke_width=7).shift(RIGHT * 0.06))
        mark = always_redraw(lambda: Triangle(fill_color=th.INK, fill_opacity=1, stroke_width=0).scale(0.11)
                             .move_to(ax.c2p(x.get_value(), 0) + DOWN * 0.55))
        mtag = always_redraw(lambda: kit.math_label(r"\bar x", color=th.INK).next_to(mark, DOWN, buff=0.08))
        plot = VGroup(ax, null, alt, l0, l1)
        f = kit.formula(r"\Lambda = \frac{P(\text{data} \mid \mu_1)}{P(\text{data} \mid \mu_0)}",
                        size=th.SIZE_MATH_SMALL)
        lam_name = kit.math_label(r"\Lambda =", size=th.SIZE_BODY, color=self.color)
        lam_val = DecimalNumber(1.0, num_decimal_places=2, color=self.color, font_size=th.SIZE_BODY * th.TEX_SCALE)
        lam_val.add_updater(lambda m: m.set_value(np.exp(x.get_value() - 102)))
        lam = VGroup(lam_name, lam_val)
        lam_name.next_to(ORIGIN, LEFT, buff=0.1)
        lam_val.next_to(lam_name, RIGHT, buff=0.15)
        read = kit.prose(r"Large $\Lambda$: the data fit the real-effect story far better. A test that rejects "
                         r"for large $\Lambda$ gets the most power out of its $\alpha$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
        side = VGroup(f, lam, read).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        lam_val.next_to(lam_name, RIGHT, buff=0.15)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        lam_val.next_to(lam_name, RIGHT, buff=0.15)
        with self.narrate(
            "Every test compares two stories about the data: no effect, and a real effect. "
            "That comparison is the likelihood ratio. "
            "At a mean of 100 the no-effect story fits better, and the ratio is small. "
            "At 102, halfway, both stories fit equally well, and the ratio is 1. "
            "At 104 the data are about seven times more probable under the real-effect story. "
            "A test built directly from this ratio squeezes the most power out of a given false-alarm rate."
        ) as t:
            self.play(Create(ax), Create(null.curve), Create(alt.curve), FadeIn(l0), FadeIn(l1), run_time=1.2)
            t.wait_until("That comparison")
            self.play(FadeIn(mark), FadeIn(mtag), Create(h0), Create(h1), run_time=0.8)
            t.wait_until("At a mean of 100")
            self.play(Write(f), FadeIn(lam), run_time=1.2)
            t.wait_until("At 102, halfway")
            self.play(x.animate.set_value(102.0), run_time=1.6)
            t.wait_until("At 104 the data")
            self.play(x.animate.set_value(104.0), run_time=1.6)
            t.wait_until("A test built")
            self.play(FadeIn(read), run_time=0.8)

    def formulas(self):
        self.slide("formulas", "The formulas you need", book_section="s-the-formulas-you-need")
        rows = VGroup(
            VGroup(kit.label("Test statistic", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD),
                   kit.formula(r"Z = \frac{\bar x - \mu_0}{\sigma/\sqrt{n}}", size=th.SIZE_MATH_SMALL)),
            VGroup(kit.label("One-sided rule", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD),
                   kit.formula(r"\text{reject if } Z > z_\alpha = 1.645", size=th.SIZE_MATH_SMALL)),
            VGroup(kit.label("Two-sided rule", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD),
                   kit.formula(r"\text{reject if } |Z| > z_{\alpha/2} = 1.96", size=th.SIZE_MATH_SMALL)),
            VGroup(kit.label("Power", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD),
                   kit.formula(r"P(\text{reject } H_0 \mid \text{true mean is } \mu_1)", size=th.SIZE_MATH_SMALL)),
            VGroup(kit.label("Likelihood ratio", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD),
                   kit.formula(r"\Lambda = \frac{P(\text{data} \mid \mu_1)}{P(\text{data} \mid \mu_0)}",
                               size=th.SIZE_MATH_SMALL)),
        )
        for r in rows:
            r[1].next_to(r[0], RIGHT, buff=0.4)
        width = max(r[0].width for r in rows)
        for r in rows:
            r[1].shift(RIGHT * (width - r[0].width))
        rows.arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        self.place(rows)
        with self.narrate(
            "Here are the formulas in one place, for α equal to 0.05. "
            "The test statistic counts how many standard errors the sample mean sits from μ nought. "
            "The one-sided rule rejects when it passes 1.645. "
            "The two-sided rule rejects beyond 1.96 in either direction. "
            "Power is the chance of rejecting when the true mean is μ one. "
            "And the likelihood ratio compares the data's probability under the two stories."
        ) as t:
            for i, cue in enumerate(["The test statistic", "The one-sided rule", "The two-sided rule", "Power is the",
                                     "And the likelihood"]):
                t.wait_until(cue)
                self.play(FadeIn(rows[i], shift=RIGHT * 0.15), run_time=0.7)

    def _rule_plot(self, cut, shade_color):
        ax = xbar_axes(width=6.6, height=3.2, lo=94, hi=110)
        alt = kit.density(ax, lambda x: stats.norm.pdf(x, MU1, SE), color=self.color, fill_opacity=0.06)
        area = kit.tail(ax, alt.curve, cut, 110, color=shade_color, opacity=0.45)
        line = kit.vline(ax, cut, 0.21, color=th.INK_2)
        lab = kit.prose(r"true $\mu = 104$", size=th.SIZE_LABEL, color=self.color, width=None)
        lab.move_to(ax.c2p(98.0, 0.17))
        return ax, alt, area, line, lab

    def one_sided_power(self):
        self.slide("one-sided-power", "Worked example: the one-sided rule", book_section="s-a-worked-example")
        given = kit.prose(r"$\sigma = 10$, $n = 25$, so $\sigma/\sqrt n = 2$. $H_0: \mu = 100$; truth $\mu_1 = 104$.",
                          size=th.SIZE_SMALL, color=th.INK_2, width=None)
        ax, alt, area, line, lab = self._rule_plot(C1, self.color)
        ctag = kit.math_label(r"103.29", color=th.INK_2).next_to(line, UP, buff=0.08)
        ptag = kit.math_label(r"0.64", size=th.SIZE_BODY, color=self.color).move_to(ax.c2p(106.0, 0.08))
        plot = VGroup(ax, alt, area, line, lab, ctag, ptag)
        d = kit.Derivation(
            [
                r"\text{cut-off} &= 100 + 1.645 \times 2 = 103.29",
                r"Z &= \frac{103.29 - 104}{2} = -0.355",
                r"\text{power} &= P(Z > -0.355) \approx 0.64",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        row = VGroup(d, plot).arrange(RIGHT, buff=0.6)
        col = VGroup(given, row).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Now put numbers on it. σ is 10 kilograms and there are 25 plots, so the standard error is 2. "
            "Suppose the fertiliser really lifts the mean to 104. "
            "The one-sided rule rejects when the sample mean passes 100 plus 1.645 times 2, which is 103.29. "
            "That cut-off sits 0.355 standard errors below the true mean of 104. "
            "So the power is the chance a standard normal exceeds minus 0.355: about 64 percent."
        ) as t:
            self.play(FadeIn(given), run_time=0.7)
            t.wait_until("Suppose the fertiliser")
            self.play(Create(ax), Create(alt.curve), FadeIn(alt.area), FadeIn(lab), run_time=1.0)
            t.wait_until("The one-sided rule")
            self.play(d.show(0), Create(line), FadeIn(ctag), run_time=1.0)
            t.wait_until("That cut-off sits")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So the power")
            self.play(d.show(2), FadeIn(area), FadeIn(ptag), run_time=1.2)

    def two_sided_power(self):
        self.slide("two-sided-power", "Worked example: the two-sided rule", book_section="s-a-worked-example")
        ax, alt, area, line, lab = self._rule_plot(C2, th.ORANGE)
        ghost = kit.vline(ax, C1, 0.21, color=th.INK_4)
        ctag = kit.math_label(r"103.92", color=th.INK_2).next_to(line, UP, buff=0.08).shift(RIGHT * 0.45)
        gtag = kit.math_label(r"103.29", color=th.INK_4).next_to(ghost, UP, buff=0.08).shift(LEFT * 0.45)
        ptag = kit.math_label(r"0.52", size=th.SIZE_BODY, color=th.ORANGE).move_to(ax.c2p(106.0, 0.08))
        plot = VGroup(ax, alt, area, ghost, line, lab, ctag, gtag, ptag)
        d = kit.Derivation(
            [
                r"\text{cut-off} &= 100 + 1.96 \times 2 = 103.92",
                r"Z &= \frac{103.92 - 104}{2} = -0.04",
                r"\text{power} &= P(Z > -0.04) \approx 0.52",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        bars_ax = kit.axes([0, 2, 1], [0, 1, 0.25], width=2.6, height=2.2, show_y_axis=False)
        b1 = Rectangle(width=0.7, height=2.2 * 0.64, fill_color=self.color, fill_opacity=0.5, stroke_width=0)
        b2 = Rectangle(width=0.7, height=2.2 * 0.52, fill_color=th.ORANGE, fill_opacity=0.5, stroke_width=0)
        b1.move_to(bars_ax.c2p(0.5, 0), aligned_edge=DOWN)
        b2.move_to(bars_ax.c2p(1.5, 0), aligned_edge=DOWN)
        t1 = kit.math_label(r"64\%", color=self.color).next_to(b1, UP, buff=0.08)
        t2 = kit.math_label(r"52\%", color=th.ORANGE).next_to(b2, UP, buff=0.08)
        n1 = kit.label("one-sided", size=th.SIZE_LABEL, color=th.INK_3).next_to(b1, DOWN, buff=0.15)
        n2 = kit.label("two-sided", size=th.SIZE_LABEL, color=th.INK_3).next_to(b2, DOWN, buff=0.15)
        n1.shift(LEFT * 0.15)
        n2.shift(RIGHT * 0.15)
        compare = VGroup(bars_ax, b1, b2, t1, t2, n1, n2)
        left = VGroup(d, compare).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The two-sided rule needs the sample mean to pass 100 plus 1.96 times 2, which is 103.92. "
            "Its lower tail adds almost nothing here, since a drop is unlikely when the truth is 104. "
            "The cut-off sits only 0.04 standard errors below 104, so the power is about 52 percent. "
            "Both rules hold the same 5 percent false-alarm rate. "
            "The one-sided rule catches the real improvement about 64 times in 100, and the two-sided rule "
            "about 52. "
            "Building the known direction into the test is worth 12 points of power, for free."
        ) as t:
            self.play(Create(ax), Create(alt.curve), FadeIn(alt.area), FadeIn(lab), Create(ghost), FadeIn(gtag),
                      run_time=1.0)
            self.play(d.show(0), Create(line), FadeIn(ctag), run_time=1.0)
            t.wait_until("The cut-off sits only")
            self.play(d.show(1), run_time=0.8)
            self.play(d.show(2), FadeIn(area), FadeIn(ptag), run_time=1.0)
            t.wait_until("The one-sided rule catches")
            self.play(GrowFromEdge(b1, DOWN), FadeIn(t1), FadeIn(n1), run_time=0.8)
            self.play(GrowFromEdge(b2, DOWN), FadeIn(t2), FadeIn(n2), run_time=0.8)

    def power_curves(self):
        self.slide("power-curves", "Best against one effect is not best against all",
                   book_section="s-common-mistakes")
        ax = kit.axes([94, 108, 2], [0, 1.05, 0.25], width=8.2, height=3.8, x_numbers=[94, 96, 98, 100, 102, 104,
                                                                                         106, 108],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"\text{true mean } \mu")
        one = ax.plot(lambda m: stats.norm.sf((C1 - m) / SE), x_range=[94, 108, 0.02], color=self.color,
                      stroke_width=th.STROKE_CURVE)
        two = ax.plot(lambda m: stats.norm.sf((C2 - m) / SE) + stats.norm.cdf((MU0 - 1.96 * SE - m) / SE),
                      x_range=[94, 108, 0.02], color=th.ORANGE, stroke_width=th.STROKE_CURVE)
        aline = DashedLine(ax.c2p(94, 0.05), ax.c2p(108, 0.05), color=th.BAD, stroke_width=2)
        key = kit.legend([(r"\text{one-sided}", self.color), (r"\text{two-sided}", th.ORANGE)])
        key.move_to(ax.c2p(101.0, 0.85))
        dot = Dot(ax.c2p(104, stats.norm.sf((C1 - 104) / SE)), radius=0.08, color=self.color)
        plot = VGroup(ax, aline, one, two, key, dot)
        notes = kit.bullets(
            [r"For an increase, the one-sided rule wins.",
             r"For a drop, it almost never rejects, while the two-sided rule does.",
             r"Power depends on which alternative is true."],
            size=th.SIZE_SMALL, width=4.2, buff=0.35,
        )
        row = VGroup(plot, notes).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Power is not one number. It depends on which alternative is true. "
            "Here is each rule's power against every possible true mean. "
            "For any increase, the one-sided curve sits above the two-sided one, and at 104 it gives the 64 "
            "percent you computed. "
            "But for a drop, the one-sided rule almost never rejects, while the two-sided rule still does. "
            "A rule tuned for one kind of effect can lose to another rule against a different effect. "
            "Here the chemistry rules a drop out, which is why the one-sided rule is the right choice."
        ) as t:
            t.wait_until("Here is each")
            self.play(Create(ax), Create(aline), FadeIn(key), run_time=0.8)
            self.play(Create(one), Create(two), run_time=1.6)
            t.wait_until("For any increase")
            self.play(FadeIn(dot, scale=0.5), FadeIn(notes[0]), run_time=0.8)
            t.wait_until("But for a drop")
            self.play(FadeIn(notes[1]), run_time=0.7)
            t.wait_until("A rule tuned")
            self.play(FadeIn(notes[2]), run_time=0.7)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Treating a two-sided test as automatically safer. Caution about an impossible direction costs "
                r"power.",
                r"Choosing the direction after looking at the data. It must come from outside knowledge.",
                r"Assuming a test that wins one comparison wins every comparison.",
                r"Raising $\alpha$ and calling the result a better test. Compare power only at the same $\alpha$.",
                r"Forgetting that power also grows with the sample size and the size of the real effect.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes to avoid. "
            "First, a two-sided test is not automatically safer: caution about a ruled-out direction costs power. "
            "Second, choosing the direction after seeing the data invalidates the false-alarm rate. "
            "Third, winning one comparison does not mean winning every comparison. "
            "Fourth, raising α raises power, and it also raises the false-alarm rate. "
            "And fifth, power also grows with the sample size and the size of the effect."
        ) as t:
            for i, cue in enumerate(["First, a two-sided", "Second, choosing", "Third, winning", "Fourth, raising",
                                     "And fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
