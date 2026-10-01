"""Chapter 16, school tier: confidence intervals for a mean and a proportion.

Teaches from content/chapters/16-confidence-intervals/school.md. Numbers
(checked with scipy):

- z_{0.025} = 1.95996, shown as 1.96.
- Worked example: n = 49, xbar = 38, s = 7: SE = 7/7 = 1; 38 +- 1.96 gives
  (36.04, 39.96).
- Sample size for E = 0.5: (1.96 x 7 / 0.5)^2 = 27.44^2 = 752.95, so 753;
  753 / 49 = 15.4, "about sixteen times".
- Small sample: n = 10, t_{9, 0.025} = 2.2622; 7/sqrt(10) = 2.2136;
  margin 2.262 x 2.214 = 5.007; interval (32.99, 43.01), "33.0 to 43.0".
- Proportion: 120/200 = 0.6; SE = sqrt(0.6 x 0.4 / 200) = 0.03464;
  margin 1.96 x 0.0346 = 0.0679; interval (0.532, 0.668).
- Coverage picture (kit.rng(1601)): 50 samples of 49 from N(38, 7^2), each
  interval xbar +- 1.96; 47 of the 50 contain 38.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

MU, SIGMA, N = 38, 7, 49
Z = 1.96


def number_line(lo, hi, width, numbers, step=1, size=th.SIZE_LABEL - 2):
    """A bare horizontal axis for minutes or proportions, built from kit.axes."""
    return kit.axes([lo, hi, step], [0, 1, 1], width=width, height=0.6, show_y_axis=False,
                    x_numbers=numbers, number_size=size, decimals=0 if step >= 1 else 1)


def interval_bar(ax, lo, hi, color, y=0.35, stroke=6):
    """An interval drawn above an axis, with end caps."""
    a, b = ax.c2p(lo, y), ax.c2p(hi, y)
    bar = Line(a, b, color=color, stroke_width=stroke)
    caps = VGroup(Line(a + DOWN * 0.13, a + UP * 0.13, color=color, stroke_width=stroke),
                  Line(b + DOWN * 0.13, b + UP * 0.13, color=color, stroke_width=stroke))
    return VGroup(bar, caps)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Confidence intervals. How do you report a guess together with how wrong it might be?"
            )
        )
        self.point_estimate()
        self.a_range()
        self.coverage()
        self.wrong_reading()
        self.mean_formula()
        self.worked_example()
        self.sample_size()
        self.small_sample()
        self.proportion()
        self.mistakes()
        self.closing_slide(
            [
                r"An interval is estimate $\pm$ critical value $\times$ standard error.",
                r"95\% describes the method: about 95\% of its intervals cover the truth.",
                r"Small sample, $\sigma$ unknown: use $t_{n-1,\alpha/2}$ and $s$.",
                r"Halving the margin of error needs four times the sample.",
            ],
            narration=(
                "Here is what to keep. A confidence interval is an estimate, plus or minus a critical value "
                "times a standard error. "
                "The 95 percent describes the method: about 95 percent of the intervals it builds cover the "
                "true value. "
                "With a small sample and σ unknown, use the t-value with n minus 1 degrees of freedom, and s. "
                "And halving the margin of error needs four times the sample. "
                "The next chapter asks what changes if the parameter itself is given a distribution."
            ),
            stepping_up=(
                "The undergraduate lecture derives every interval here from one idea, the pivotal quantity, "
                "and uses it to build an interval for a variance."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def point_estimate(self):
        self.slide("point-estimate", "One number hides the wobble", book_section="s-the-idea")
        facts = kit.bullets(
            [
                r"A courier company times $n = 49$ deliveries across the city.",
                r"Their average is $\bar x = 38$ minutes: a \textbf{point estimate} of the true average.",
            ],
            width=12.2,
        )
        self.place(facts, "top-left")
        ax = number_line(34, 42, 10.5, [34, 36, 38, 40, 42])
        ax.move_to([0, -1.9, 0])
        cap = kit.label("Sample averages (minutes)", size=th.SIZE_LABEL, color=th.INK_3)
        cap.next_to(ax, DOWN, buff=0.15)
        ours = Dot(ax.c2p(38, 0.35), radius=0.11, color=self.color)
        ours_tag = kit.math_label(r"\bar x = 38", size=th.SIZE_LABEL, color=self.color).next_to(ours, UP, 0.18)
        others = kit.rng(1602).normal(MU, 1.0, 6)
        ghost = VGroup(*[Dot(ax.c2p(v, 0.35), radius=0.09, color=self.colors[1], fill_opacity=0.7)
                         for v in others])
        ghost_tag = kit.label("other samples of 49", size=th.SIZE_LABEL, color=self.colors[1])
        ghost_tag.next_to(ax.c2p(40.6, 0.35), UP, buff=0.55)
        with self.narrate(
            "A courier company wants to know the average time it takes to deliver a package across the city. "
            "Timing every delivery would take months, so it times a sample of 49 deliveries. "
            "Their average is 38 minutes. "
            "That single number is a point estimate: the best single guess at the true average. "
            "But a different sample of 49 deliveries would have given a different average. "
            "On its own, a point estimate does not say how much to trust it."
        ) as t:
            t.wait_until("Timing every")
            self.play(FadeIn(facts[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Their average")
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            self.play(FadeIn(ours, scale=0.5), FadeIn(ours_tag), run_time=0.6)
            t.wait_until("That single number")
            self.play(FadeIn(facts[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("But a different")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in ghost], lag_ratio=0.25),
                      FadeIn(ghost_tag), run_time=2.0)

    def a_range(self):
        self.slide("a-range", "Report a range, not a point", book_section="s-the-idea")
        ax = number_line(34, 42, 10.5, [34, 36, 38, 40, 42])
        bar = interval_bar(ax, 36.04, 39.96, self.color)
        mid = Dot(ax.c2p(38, 0.35), radius=0.1, color=self.color)
        lo_tag = kit.math_label("36.0", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(36.04, 0.35), UP, 0.3)
        hi_tag = kit.math_label("40.0", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(39.96, 0.35), UP, 0.3)
        brace = BraceBetweenPoints(ax.c2p(38, 0.35), ax.c2p(39.96, 0.35), DOWN, color=th.INK_4)
        brace.shift(DOWN * 0.95)
        m_tag = kit.label("margin of error", size=th.SIZE_LABEL, color=th.INK_3).next_to(brace, DOWN, 0.1)
        est_tag = kit.label("point estimate", size=th.SIZE_LABEL, color=th.INK_3)
        est_tag.next_to(ax.c2p(38, 0.35), UP, buff=0.9)
        est_line = Line(est_tag.get_bottom() + DOWN * 0.05, mid.get_top() + UP * 0.08, color=th.INK_4,
                        stroke_width=th.STROKE_HAIRLINE)
        pill = kit.pill("95% confidence", self.color)
        plot = VGroup(ax, bar, mid, lo_tag, hi_tag, brace, m_tag, est_tag, est_line)
        pill.next_to(plot, UP, buff=0.5).align_to(plot, LEFT)
        note = kit.prose(r"Wider: the data pinned the average down loosely. Narrower, at the same level: tightly.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=11.0)
        col = VGroup(VGroup(pill, plot), note).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "A confidence interval fixes that. "
            "Instead of one number, you report a range around the estimate. "
            "For the courier, the range runs from about 36 to 40 minutes. "
            "You attach a confidence level, such as 95 percent, which describes how the range was built, "
            "not this one range in particular. "
            "A wide range says the data pinned the average down loosely. "
            "A narrower one, at the same level, says they pinned it down tightly."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            self.play(FadeIn(mid, scale=0.5), FadeIn(est_tag), Create(est_line), run_time=0.7)
            t.wait_until("For the courier")
            self.play(GrowFromCenter(bar), run_time=1.0)
            self.play(FadeIn(lo_tag), FadeIn(hi_tag), GrowFromCenter(brace), FadeIn(m_tag), run_time=0.8)
            t.wait_until("You attach")
            self.play(FadeIn(pill, shift=DOWN * 0.1), run_time=0.6)
            t.wait_until("A wide range")
            self.play(FadeIn(note), run_time=0.8)

    def coverage(self):
        self.slide("coverage", "What 95% describes: the method", book_section="s-the-idea")
        reps = 50
        r = kit.rng(1601)
        means = r.normal(MU, SIGMA, size=(reps, N)).mean(axis=1)
        se = SIGMA / np.sqrt(N)
        hit = np.abs(means - MU) <= Z * se
        ax = kit.axes([33, 43, 1], [0, reps + 1, 10], width=7.4, height=4.9, show_y_axis=False,
                      x_numbers=[34, 36, 38, 40, 42])
        truth = Line(ax.c2p(MU, 0), ax.c2p(MU, reps + 1), color=th.INK, stroke_width=3)
        truth_tag = kit.math_label(r"\mu = 38", size=th.SIZE_LABEL, color=th.INK).next_to(truth, UP, 0.1)
        rows = VGroup()
        for i, (m, h) in enumerate(zip(means, hit)):
            color = self.color if h else th.BAD
            y = i + 1
            seg = Line(ax.c2p(m - Z * se, y), ax.c2p(m + Z * se, y), color=color, stroke_width=3.2)
            dot = Dot(ax.c2p(m, y), radius=0.035, color=color)
            rows.add(VGroup(seg, dot))
        plot = VGroup(ax, truth, truth_tag, rows)
        setup = kit.prose(r"Suppose the true average is $\mu = 38$, with $\sigma = 7$. Each line is one sample "
                          r"of 49 and its interval $\bar x \pm 1.96$.", size=th.SIZE_SMALL, color=th.INK_2, width=4.9)
        miss = kit.prose(r"Red intervals miss $\mu$.", size=th.SIZE_SMALL, color=th.BAD, width=4.9)
        count = kit.prose(rf"{int(hit.sum())} of {reps} cover $\mu$ in this run.", size=th.SIZE_BODY,
                          color=self.color, width=4.9)
        meaning = kit.prose(r"The method catches $\mu$ in about 95\% of repetitions.", size=th.SIZE_SMALL,
                            color=th.INK_2, width=4.9)
        side = VGroup(setup, miss, count, meaning).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Here is the exact meaning of the 95 percent. "
            "Suppose, for the picture, the true average is 38 minutes, with σ equal to 7. "
            "Draw a sample of 49 deliveries and build its interval. "
            "Draw another sample, and build another. "
            "Repeat fifty times. "
            "Most intervals cross the true value, but a few, in red, miss it entirely. "
            "In this run, 47 of the 50 cover it. "
            "The method catches the true average in about 95 percent of repetitions, "
            "and that long-run rate is what 95 percent confidence means."
        ) as t:
            self.play(Create(ax), Create(truth), FadeIn(truth_tag), run_time=1.0)
            t.wait_until("Suppose, for")
            self.play(FadeIn(setup), run_time=0.7)
            t.wait_until("Draw a sample")
            self.play(Create(rows[0][0]), FadeIn(rows[0][1]), run_time=1.0)
            t.wait_until("Draw another")
            self.play(Create(rows[1][0]), FadeIn(rows[1][1]), run_time=1.0)
            t.wait_until("Repeat fifty")
            self.play(LaggedStart(*[FadeIn(g) for g in rows[2:]], lag_ratio=0.12), run_time=t.until("Most") + 1.5)
            t.wait_until("Most intervals")
            self.play(FadeIn(miss), *[Indicate(g, color=th.BAD, scale_factor=1.0) for g, h in zip(rows, hit) if not h],
                      run_time=1.0)
            t.wait_until("In this run")
            self.play(FadeIn(count), run_time=0.7)
            t.wait_until("The method catches")
            self.play(FadeIn(meaning), run_time=0.7)

    def wrong_reading(self):
        self.slide("wrong-reading", "The reading that is wrong", book_section="s-the-idea")
        warn = kit.callout(
            "warning",
            r"``There is a 95\% chance the true average lies between 36.0 and 40.0.'' The true average is fixed; "
            r"it is not random.",
            self.tier,
            width=12.0,
            size=th.SIZE_SMALL,
        )
        ax = number_line(33, 43, 9.5, [34, 36, 38, 40, 42])
        bar = interval_bar(ax, 36.04, 39.96, self.color)
        inside = Triangle(color=th.INK, fill_opacity=1).scale(0.12).rotate(PI).move_to(ax.c2p(37.2, 0.95))
        inside_tag = kit.label("either here: covered", size=th.SIZE_LABEL, color=th.INK_2)
        inside_tag.next_to(inside, UP, buff=0.15)
        outside = Triangle(color=th.BAD, fill_opacity=1).scale(0.12).rotate(PI).move_to(ax.c2p(41.4, 0.95))
        outside_tag = kit.label("or here: missed", size=th.SIZE_LABEL, color=th.BAD)
        outside_tag.next_to(outside, UP, buff=0.15)
        plot = VGroup(ax, bar, inside, inside_tag, outside, outside_tag)
        foot = kit.prose(r"What was random is \textit{which} interval you got. The 95\% belongs to the method.",
                         size=th.SIZE_BODY, color=th.INK_2, width=12.0)
        col = VGroup(warn, plot, foot).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Once you have drawn your one sample and built your one interval, the percentage has done its work. "
            "So this sentence is wrong: there is a 95 percent chance the true average lies between 36 and 40. "
            "The true average is not random. It has one fixed value. "
            "Either it sits inside this interval, or it sits outside and the interval missed it. "
            "What was random is which interval you happened to get. "
            "The 95 percent belongs to the method, and you trust this interval because you trust the method "
            "that made it."
        ) as t:
            self.play(Create(ax), GrowFromCenter(bar), run_time=1.0)
            t.wait_until("So this sentence")
            self.play(FadeIn(warn, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Either it sits")
            self.play(FadeIn(inside, shift=DOWN * 0.2), FadeIn(inside_tag), run_time=0.7)
            self.play(FadeIn(outside, shift=DOWN * 0.2), FadeIn(outside_tag), run_time=0.7)
            t.wait_until("What was random")
            self.play(FadeIn(foot), run_time=0.8)

    def mean_formula(self):
        self.slide("mean-formula", "The interval for a mean", book_section="s-the-formulas-you-need")
        f = kit.formula(r"\bar x", r"\pm", r"z_{\alpha/2}", r"\frac{\sigma}{\sqrt n}")
        f[2].set_color(self.color)
        b1 = Brace(f[0], DOWN, color=th.INK_4)
        l1 = kit.label("estimate", size=th.SIZE_LABEL, color=th.INK_3).next_to(b1, DOWN, 0.1)
        b2 = Brace(f[2], DOWN, color=self.color)
        l2 = kit.label("critical value", size=th.SIZE_LABEL, color=self.color).next_to(b2, DOWN, 0.1)
        b3 = Brace(f[3], DOWN, color=th.INK_4)
        l3 = kit.label("standard error", size=th.SIZE_LABEL, color=th.INK_3).next_to(b3, DOWN, 0.1)
        l1.shift(LEFT * 0.35)
        l3.shift(RIGHT * 0.45)
        eq = VGroup(f, b1, l1, b2, l2, b3, l3)
        cond = kit.prose(r"$\sigma$ known, or $n$ large enough for $s$ to stand in for it.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=5.2)
        left = VGroup(eq, cond).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        ax = kit.axes([-3.5, 3.5, 1], [0, 0.42, 0.1], width=6.2, height=3.0, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3])
        dens = kit.density(ax, stats.norm.pdf, color=th.INK_4, fill_opacity=0)
        mid = kit.tail(ax, dens.curve, -Z, Z, color=self.color, opacity=0.3)
        tails = VGroup(kit.tail(ax, dens.curve, -3.5, -Z, color=th.BAD, opacity=0.45),
                       kit.tail(ax, dens.curve, Z, 3.5, color=th.BAD, opacity=0.45))
        cuts = VGroup(kit.vline(ax, -Z, 0.36, color=self.color), kit.vline(ax, Z, 0.36, color=self.color))
        cut_tags = VGroup(kit.math_label("-1.96", size=th.SIZE_LABEL, color=self.color).next_to(cuts[0], UP, 0.08),
                          kit.math_label("1.96", size=th.SIZE_LABEL, color=self.color).next_to(cuts[1], UP, 0.08))
        mid_tag = kit.math_label(r"95\%", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(0, 0.15))
        tail_tag = kit.math_label(r"2.5\% \text{ each}", size=th.SIZE_LABEL, color=th.BAD).move_to(ax.c2p(2.75, 0.1))
        plot = VGroup(ax, dens, mid, tails, cuts, cut_tags, mid_tag, tail_tag)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Here is the recipe for a mean. "
            "It works when the standard deviation σ is known, or when the sample is large enough for s to "
            "stand in for it. "
            "Start at the sample mean, your estimate. "
            "Then step out in each direction by a number of standard errors, where the standard error is σ "
            "over root n. "
            "How many standard errors? "
            "For 95 percent confidence, the critical value z is 1.96: the point on the standard normal curve "
            "that cuts off 2.5 percent in each tail."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("It works when")
            self.play(FadeIn(cond), run_time=0.6)
            t.wait_until("Start at")
            self.play(GrowFromCenter(b1), FadeIn(l1), run_time=0.6)
            t.wait_until("Then step out")
            self.play(GrowFromCenter(b3), FadeIn(l3), run_time=0.6)
            t.wait_until("How many")
            self.play(GrowFromCenter(b2), FadeIn(l2), Create(ax), Create(dens.curve), run_time=1.0)
            t.wait_until("For 95 percent")
            self.play(FadeIn(mid), FadeIn(mid_tag), Create(cuts), FadeIn(cut_tags), run_time=1.0)
            self.play(FadeIn(tails), FadeIn(tail_tag), run_time=0.8)

    def worked_example(self):
        self.slide("worked-example", "Worked example: 49 deliveries", book_section="s-a-worked-example")
        given = kit.prose(r"$n = 49$, \ $\bar x = 38$ minutes, \ $s = 7$ minutes; $n$ is large enough to use $s$ "
                          r"for $\sigma$.", size=th.SIZE_BODY, width=12.5)
        steps = kit.Derivation(
            [
                r"\text{SE} &= \frac{s}{\sqrt n} = \frac{7}{\sqrt{49}} = 1 \text{ minute}",
                r"\bar x \pm 1.96 \times \text{SE} &= 38 \pm 1.96",
                r"\text{interval} &= (36.04,\ 39.96)",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        ax = number_line(35, 41, 5.4, [35, 36, 37, 38, 39, 40, 41])
        mid = Dot(ax.c2p(38, 0.35), radius=0.09, color=self.color)
        bar = interval_bar(ax, 36.04, 39.96, self.color)
        plot = VGroup(ax, bar, mid)
        row = VGroup(steps, plot).arrange(RIGHT, buff=0.8)
        read = kit.prose(r"Report: about 36.0 to 40.0 minutes, from a method that covers the true average in about "
                         r"95\% of repeated samples of this size.", size=th.SIZE_SMALL, color=th.INK_3, width=12.5)
        col = VGroup(given, row, read).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Here is the worked example. "
            "The company timed 49 deliveries, with a mean of 38 minutes and a standard deviation of 7. "
            "Step one: the standard error is 7 over root 49, which is 7 over 7: 1 minute. "
            "Step two: the interval is 38, plus or minus 1.96 times 1. "
            "Step three: that runs from 36.04 to 39.96 minutes. "
            "The company can report an average of about 36 to 40 minutes, from a method that covers the true "
            "average in about 95 percent of repeated samples of this size."
        ) as t:
            t.wait_until("The company timed")
            self.play(FadeIn(given), Create(ax), run_time=0.9)
            self.play(FadeIn(mid, scale=0.5), run_time=0.4)
            t.wait_until("Step one")
            self.play(steps.show(0), run_time=1.0)
            t.wait_until("Step two")
            self.play(steps.show(1), run_time=1.0)
            t.wait_until("Step three")
            self.play(steps.show(2), GrowFromCenter(bar), run_time=1.2)
            t.wait_until("The company can")
            self.play(FadeIn(read), run_time=0.8)

    def sample_size(self):
        self.slide("sample-size", "Halving the margin takes four times the data", book_section="s-the-formulas-you-need")
        f = kit.formula(r"n = \left(\frac{z_{\alpha/2}\,\sigma}{E}\right)^2")
        ex = kit.formula(r"\left(\frac{1.96 \times 7}{0.5}\right)^2 = 27.44^2 \approx 753", size=th.SIZE_MATH_SMALL,
                         color=self.color)
        top = VGroup(f, ex).arrange(RIGHT, buff=0.9)
        ax = number_line(35, 41, 10.0, [35, 36, 37, 38, 39, 40, 41])
        n = ValueTracker(49)

        def live_bar():
            e = Z * SIGMA / np.sqrt(n.get_value())
            return interval_bar(ax, 38 - e, 38 + e, self.color)

        def live_tag():
            v = n.get_value()
            e = Z * SIGMA / np.sqrt(v)
            return kit.math_label(rf"n = {int(round(v))}, \quad E = {e:.2f}", size=th.SIZE_BODY, color=self.color
                                  ).move_to(ax.c2p(38, 1.3))

        mid = Dot(ax.c2p(38, 0.35), radius=0.09, color=self.color)
        rule = kit.prose(r"$E$ shrinks like $1/\sqrt n$: a quarter of the margin needs about sixteen times the "
                         r"deliveries.", size=th.SIZE_SMALL, color=th.INK_3, width=11.5)
        col = VGroup(top, VGroup(ax, mid), rule).arrange(DOWN, buff=0.9)
        self.place(col)
        bar = always_redraw(live_bar)
        tag = always_redraw(live_tag)
        with self.narrate(
            "How many deliveries would the company need for a margin of error of half a minute? "
            "Rearrange the formula for n. "
            "With σ about 7, n is 1.96 times 7 over 0.5, all squared, which is about 753. "
            "Watch the interval as the sample grows from 49 to 753. "
            "The margin shrinks with the square root of n, not with n itself. "
            "Cutting it by a factor of about four needs about sixteen times the sample."
        ) as t:
            self.play(Create(ax), FadeIn(mid), run_time=0.8)
            self.add(bar, tag)
            t.wait_until("Rearrange")
            self.play(Write(f), run_time=1.2)
            t.wait_until("With σ about")
            self.play(Write(ex), run_time=1.4)
            t.wait_until("Watch the interval")
            self.play(n.animate.set_value(753), run_time=4.0, rate_func=lambda a: smooth(a) ** 0.6)
            t.wait_until("Cutting it")
            self.play(FadeIn(rule), run_time=0.8)

    def small_sample(self):
        self.slide("small-sample", "Ten deliveries: use t, not z", book_section="s-a-worked-example")
        t9 = stats.t.ppf(0.975, 9)
        f = kit.formula(r"\bar x \pm t_{n-1,\alpha/2}\,\frac{s}{\sqrt n}", size=th.SIZE_MATH_SMALL)
        calc = kit.formula(r"2.262 \times \frac{7}{\sqrt{10}} \approx 5.0 \text{ minutes}", size=th.SIZE_MATH_SMALL,
                           color=self.color)
        ax = kit.axes([-4, 4, 1], [0, 0.42, 0.1], width=5.8, height=2.6, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4])
        normal = kit.density(ax, stats.norm.pdf, color=th.INK_4, fill_opacity=0)
        tcurve = kit.density(ax, lambda x: stats.t.pdf(x, 9), color=self.color, fill_opacity=0.12)
        cz = kit.vline(ax, Z, 0.3, color=th.INK_4)
        ct = kit.vline(ax, t9, 0.3, color=self.color)
        key = kit.legend([(r"N(0,1):\ 1.96", th.INK_4), (r"t_9:\ 2.262", self.color)])
        key.move_to(ax.c2p(-2.6, 0.33))
        curves = VGroup(ax, normal, tcurve, cz, ct, key)
        left = VGroup(f, curves, calc).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        line = number_line(32, 44, 5.8, [32, 34, 36, 38, 40, 42, 44], step=2)
        big = interval_bar(line, 36.04, 39.96, th.INK_4, y=0.3)
        small = interval_bar(line, 38 - t9 * 7 / np.sqrt(10), 38 + t9 * 7 / np.sqrt(10), self.color, y=0.95)
        big_tag = kit.label("n = 49: 36.0 to 40.0", size=th.SIZE_LABEL, color=th.INK_3)
        big_tag.next_to(line.c2p(38, 0.3), UP, buff=0.12)
        small_tag = kit.label("n = 10: 33.0 to 43.0", size=th.SIZE_LABEL, color=self.color)
        small_tag.next_to(line.c2p(38, 0.95), UP, buff=0.12)
        right = VGroup(line, big, small, big_tag, small_tag)
        row = VGroup(left, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Now suppose the company could time only 10 deliveries, still with s equal to 7, and σ unknown. "
            "Replacing σ by s adds uncertainty, so use the t-distribution with n minus 1, that is 9, degrees of "
            "freedom. "
            "Its heavier tails push the 95 percent cut-off out to 2.262, noticeably bigger than 1.96. "
            "The margin of error becomes 2.262 times 7 over root 10: about 5 minutes. "
            "The interval runs from about 33 to 43 minutes. "
            "Ten deliveries pin the average down far less precisely than forty-nine do."
        ) as t:
            self.play(Create(line), Create(big), FadeIn(big_tag), run_time=1.0)
            t.wait_until("Replacing σ")
            self.play(Write(f), Create(ax), Create(normal.curve), run_time=1.2)
            self.play(FadeIn(tcurve), run_time=0.8)
            t.wait_until("Its heavier")
            self.play(Create(cz), Create(ct), FadeIn(key), run_time=1.0)
            t.wait_until("The margin of error")
            self.play(Write(calc), run_time=1.2)
            t.wait_until("The interval runs")
            self.play(GrowFromCenter(small), FadeIn(small_tag), run_time=1.0)

    def proportion(self):
        self.slide("proportion", "An interval for a proportion", book_section="s-the-formulas-you-need")
        grid = VGroup(*[Dot(radius=0.075) for _ in range(200)]).arrange_in_grid(10, 20, buff=0.1)
        for i, d in enumerate(grid):
            d.set_color(self.color if i < 120 else th.RULE_STRONG)
        cap = kit.label("200 voters; 120 support the policy", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(grid, cap).arrange(DOWN, buff=0.3)
        f = kit.formula(r"\hat p \pm z_{\alpha/2}\sqrt{\frac{\hat p(1-\hat p)}{n}}", size=th.SIZE_MATH_SMALL)
        steps = kit.Derivation(
            [
                r"\hat p &= 120/200 = 0.6",
                r"\text{SE} &= \sqrt{0.6 \times 0.4/200} \approx 0.035",
                r"0.6 \pm 1.96 \times 0.035 &\approx 0.6 \pm 0.068",
                r"\text{interval} &\approx (0.532,\ 0.668)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        right = VGroup(f, steps).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.8)
        read = kit.prose(r"Between roughly 53\% and 67\% of all voters support it, with 95\% confidence in the "
                         r"method.", size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        col = VGroup(row, read).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The same recipe works for a proportion. "
            "A survey of 200 voters finds 120 who support a policy. "
            "The sample proportion, p hat, is 120 over 200, which is 0.6. "
            "Its standard error is the square root of 0.6 times 0.4 over 200: about 0.035. "
            "The interval is 0.6, plus or minus 1.96 times 0.035, which is 0.6 plus or minus 0.068. "
            "It runs from about 0.532 to 0.668. "
            "So between roughly 53 and 67 percent of all voters support the policy, with 95 percent confidence "
            "in the method."
        ) as t:
            self.play(Write(f), run_time=1.0)
            t.wait_until("A survey")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in grid], lag_ratio=0.01), FadeIn(cap), run_time=2.0)
            t.wait_until("The sample proportion")
            self.play(steps.show(0), run_time=0.8)
            t.wait_until("Its standard error")
            self.play(steps.show(1), run_time=0.8)
            t.wait_until("The interval is")
            self.play(steps.show(2), run_time=0.8)
            t.wait_until("It runs from")
            self.play(steps.show(3), run_time=0.8)
            t.wait_until("So between")
            self.play(FadeIn(read), run_time=0.8)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Reading 95\% as the chance that \textit{this} interval holds the truth. It describes the method.",
                r"Using $z$ for a small sample with $\sigma$ unknown. Use $t_{n-1,\alpha/2}$, which is wider.",
                r"Confusing $s$ with the standard error. $s$ is the spread of deliveries; $s/\sqrt n$ of the average.",
                r"Taking a narrower interval as a better sample. It usually means a bigger or less variable one.",
                r"Expecting an interval to fix a biased sample. It covers only the ordinary luck of the draw.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is reading 95 percent as the chance that this particular interval holds the truth. "
            "It describes how often the method succeeds. "
            "The second is using z for a small sample when σ is unknown. The t interval is the right one, "
            "and it is wider. "
            "The third is confusing s with the standard error. s describes single deliveries, and s over root n "
            "describes the average. "
            "The fourth is taking a narrower interval as proof of a better sample. It usually means only a "
            "bigger or less variable one. "
            "And the fifth is expecting an interval to repair a biased sample. If the company timed only quiet "
            "afternoons, no interval width fixes that."
        ) as t:
            for i, cue in enumerate(["The first", "The second", "The third", "The fourth", "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
