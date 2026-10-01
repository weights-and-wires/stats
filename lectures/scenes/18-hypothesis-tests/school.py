"""Chapter 18, school tier: null and alternative, two errors, the p-value.

Teaches from content/chapters/18-hypothesis-tests/school.md. Numbers
(checked with scipy):

- Exam: mu_0 = 68, sigma = 12, n = 36, so SE = 12/sqrt(36) = 2.
- Worked example, one mean: z = 4.5/2 = 2.25; z_0.05 = 1.645;
  p = P(Z >= 2.25) = 0.0122.
- Worked example, two means: SE = sqrt(144/36 + 121/36) = sqrt(7.36) = 2.71;
  z = 3.5/2.71 = 1.29; z_0.025 = 1.96.
- Trade-off illustration (an added alternative, mu = 72, SE 2): at
  alpha = 0.05 the cut-off is 68 + 1.645 * 2 = 71.29 and
  beta = P(N(72, 2^2) < 71.29) = 0.361; at alpha = 0.01 the cut-off is
  68 + 2.326 * 2 = 72.65 and beta = 0.628.
- Opening dot plot: 60 group averages drawn from N(68, 2^2) with
  kit.rng(1801); range 62.4 to 72.8, one of the 60 at or above 72.5.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

MU0, SIGMA, N, XBAR = 68, 12, 36, 72.5
SE = SIGMA / np.sqrt(N)  # 2

_FIX = [("Type II", "Type two"), ("Type I", "Type one"), ("H₀", "H nought"), ("H₁", "H one"),
        ("μ₀", "mew nought")]


def voice(text: str) -> str:
    """The spoken form of `text`, with the chapter's symbols read aloud."""
    out = []
    for s in split_sentences(text):
        for a, b in _FIX:
            s = s.replace(a, b)
        out.append(spoken(s))
    return " ".join(out)


def swatch(color, tex: str, opacity: float = 0.45) -> VGroup:
    """A filled square and a prose label, for legends of shaded areas."""
    box = Square(side_length=0.26, fill_color=color, fill_opacity=opacity, stroke_color=color, stroke_width=1.5)
    name = kit.prose(tex, size=th.SIZE_LABEL, color=th.INK_2, width=None)
    return VGroup(box, name).arrange(RIGHT, buff=0.18)


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kw):
        return super().narrate(text, say=say or voice(text), **kw)

    def construct(self):
        self.title_slide(
            narration="Hypothesis tests. When is a difference big enough to believe?"
        )
        self.is_it_luck()
        self.boring_answer()
        self.two_errors()
        self.trade_off()
        self.critical_region()
        self.p_value()
        self.worked_one()
        self.worked_two()
        self.mistakes()
        self.closing_slide(
            [
                r"$H_0$ is the boring claim, the one you can calculate with.",
                r"Type I error: reject a true $H_0$ (rate $\alpha$). Type II: miss a real effect ($\beta$).",
                r"$z = (\bar x - \mu_0)/(\sigma/\sqrt n)$; reject when $p < \alpha$.",
                r"The p-value is not the probability that $H_0$ is true.",
            ],
            narration=(
                "Here is what to keep. The null is the boring claim you can calculate with. "
                "A Type I error rejects a true null, at a rate α chosen in advance. A Type II error misses a "
                "real effect. "
                "Standardise the sample mean, and reject when the p-value falls below α. "
                "The p-value is not the probability that the null is true."
            ),
            stepping_up=(
                r"The undergraduate lecture replaces $\sigma$ with $s$, which leads to the $t$-test, and turns "
                r"Type II errors into power and sample size."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def is_it_luck(self):
        self.slide("is-it-luck", "A rise of 4.5 marks: real, or luck?", book_section="s-the-idea")
        facts = kit.bullets(
            [
                r"For years the exam has averaged $68$ marks, with standard deviation $12$.",
                r"$36$ students try a new study method. Their average is $72.5$.",
            ],
            width=12.4,
        )
        self.place(facts, "top-left")
        ax = kit.axes([62, 76, 1], [0, 1, 1], width=11.4, height=1.6, show_y_axis=False,
                      x_numbers=[62, 64, 66, 68, 70, 72, 74, 76])
        ax.move_to([0, -2.2, 0])
        values = kit.rng(1801).normal(MU0, SE, 60)
        dots = kit.stacked_dots(ax, values, bin_width=0.5, color=th.INK_4, radius=0.07)
        cap = kit.label("Averages of 36 students, if the method changes nothing", size=th.SIZE_LABEL,
                        color=th.INK_3)
        cap.next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        mark = Line(ax.c2p(XBAR, 0), ax.c2p(XBAR, 0) + UP * 1.15, color=self.color, stroke_width=5)
        tag = kit.prose(r"the method's group: $72.5$", size=th.SIZE_LABEL, color=self.color, width=None)
        tag.next_to(mark, UP, buff=0.1).align_to(mark, RIGHT).shift(RIGHT * 0.25)
        with self.narrate(
            "For years, a school's maths exam has averaged 68 marks, with a standard deviation of 12. "
            "A tutor claims a new study method raises scores, and 36 students try it. Their average is 72.5. "
            "But even if the method did nothing, a random group of 36 would not average exactly 68. "
            "Here are sixty such groups, from a world where nothing changed. "
            "So is 72.5 the kind of average luck produces, or is it more than luck?"
        ) as t:
            self.play(FadeIn(facts[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("A tutor claims")
            self.play(FadeIn(facts[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Here are sixty")
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.04), run_time=2.2)
            t.wait_until("So is 72.5")
            self.play(Create(mark), FadeIn(tag), run_time=1.0)

    def boring_answer(self):
        self.slide("boring-answer", "Start from the boring answer", book_section="s-the-idea")
        h0 = kit.formula(r"H_0:\ \mu = 68", color=th.INK)
        h0n = kit.prose("The method changes nothing.", size=th.SIZE_SMALL, color=th.INK_3, width=4.6)
        h1 = kit.formula(r"H_1:\ \mu > 68", color=self.color)
        h1n = kit.prose("The method raises the average.", size=th.SIZE_SMALL, color=th.INK_3, width=4.6)
        why = kit.prose(r"Only $H_0$ tells you exactly how $\bar x$ should behave, so $H_0$ is the one you test.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
        left = VGroup(h0, h0n, h1, h1n, why).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        h1.shift(DOWN * 0.15)
        h1n.shift(DOWN * 0.15)
        why.shift(DOWN * 0.35)
        ax = kit.axes([60, 76, 2], [0, 0.22, 0.05], width=7.0, height=3.4, show_y_axis=False,
                      x_numbers=[60, 64, 68, 72, 76])
        dens = kit.density(ax, lambda x: stats.norm.pdf(x, MU0, SE), color=th.INK_3, fill_opacity=0.1)
        lab = kit.prose(r"If $H_0$ is true: $\bar x$ centred on $68$, SE $= 12/\sqrt{36} = 2$",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        lab.next_to(ax, UP, buff=0.2)
        cut = kit.vline(ax, XBAR, 0.12, color=self.color)
        ctag = kit.math_label(r"72.5", size=th.SIZE_LABEL, color=self.color).next_to(cut, UP, buff=0.08)
        plot = VGroup(ax, dens, lab, cut, ctag)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Start by writing down the boring possibility on purpose. "
            "The null hypothesis, H₀, says nothing has changed: the true average is still 68. "
            "The alternative, H₁, is what you suspect: the method raises the average. "
            "You always test the null, because it is the one you can calculate with. "
            "If nothing changed, the average of 36 students wobbles around 68, with a standard error of "
            "12 over root 36, which is 2 marks. "
            "So assume the boring answer, and ask how unlikely 72.5 would be."
        ) as t:
            t.wait_until("The null hypothesis")
            self.play(Write(h0), FadeIn(h0n), run_time=1.0)
            t.wait_until("The alternative")
            self.play(Write(h1), FadeIn(h1n), run_time=1.0)
            t.wait_until("You always test")
            self.play(FadeIn(why), run_time=0.7)
            t.wait_until("If nothing changed")
            self.play(Create(ax), FadeIn(dens), FadeIn(lab), run_time=1.2)
            t.wait_until("So assume")
            self.play(Create(cut), FadeIn(ctag), run_time=0.8)

    def two_errors(self):
        self.slide("two-errors", "Two ways to be wrong", book_section="s-the-idea")
        bad, warn = th.BAD, th.WARN
        rows = [
            [r"\textbf{You reject $H_0$}", r"Type I error, probability $\alpha$", "Correct decision"],
            [r"\textbf{You do not reject $H_0$}", "Correct decision", r"Type II error, probability $\beta$"],
        ]
        tab = kit.table(rows, header=["", r"$H_0$ is actually true", r"$H_0$ is actually false"],
                        align=["l", "c", "c"], size=th.SIZE_SMALL, col_gap=0.7, row_gap=0.45)
        t1 = tab.cells[1][1]
        t2 = tab.cells[2][2]
        t1.set_color(bad)
        t2.set_color(warn)
        b1 = kit.mark(t1, color=th.tint(bad, 0.12), buff=0.14)
        b2 = kit.mark(t2, color=th.tint(warn, 0.14), buff=0.14)
        n1 = kit.prose(r"Type I: crediting a useless method. You choose $\alpha$ before seeing the data, "
                       r"usually $0.05$.", size=th.SIZE_SMALL, color=th.INK_2, width=11.8)
        n2 = kit.prose(r"Type II: clearing a method that genuinely helps.", size=th.SIZE_SMALL, color=th.INK_2,
                       width=11.8)
        notes = VGroup(n1, n2).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        col = VGroup(VGroup(b1, b2, tab), notes).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Whatever rule you use, two kinds of mistake are possible. "
            "Either the null is true or it is false, and either you reject it or you do not. "
            "A Type I error rejects the null when it is actually true: you credit a method that does nothing. "
            "Its probability is the level of significance, α, chosen before you see the data, usually 0.05. "
            "A Type II error fails to reject a false null: you clear a method that genuinely helps. Its "
            "probability is written β."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(tab.cells[1][0]),
                      FadeIn(tab.cells[2][0]), run_time=1.0)
            t.wait_until("Either the null")
            self.play(FadeIn(tab.cells[1][2]), FadeIn(tab.cells[2][1]), run_time=0.8)
            t.wait_until("A Type I error")
            self.play(FadeIn(b1), FadeIn(t1), run_time=0.8)
            t.wait_until("Its probability is the level")
            self.play(FadeIn(n1, shift=UP * 0.1), run_time=0.7)
            t.wait_until("A Type II error")
            self.play(FadeIn(b2), FadeIn(t2), FadeIn(n2, shift=UP * 0.1), run_time=0.9)

    def trade_off(self):
        self.slide("trade-off", "A stricter test makes the other error likelier", book_section="s-the-idea")
        c05 = MU0 + stats.norm.isf(0.05) * SE
        c01 = MU0 + stats.norm.isf(0.01) * SE
        ax = kit.axes([60, 80, 2], [0, 0.23, 0.05], width=7.6, height=3.6, show_y_axis=False,
                      x_numbers=[60, 64, 68, 72, 76, 80])
        null = kit.density(ax, lambda x: stats.norm.pdf(x, MU0, SE), color=th.INK_3, fill_opacity=0)
        alt = kit.density(ax, lambda x: stats.norm.pdf(x, 72, SE), color=self.color, fill_opacity=0)
        l0 = kit.prose(r"$H_0$: $\mu = 68$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        l0.move_to(ax.c2p(63.2, 0.17))
        l1 = kit.prose(r"if $\mu = 72$", size=th.SIZE_LABEL, color=self.color, width=None)
        l1.move_to(ax.c2p(76.8, 0.17))
        cut = ValueTracker(c05)
        a_area = always_redraw(lambda: kit.tail(ax, null.curve, cut.get_value(), 80, color=th.BAD, opacity=0.5))
        b_area = always_redraw(lambda: kit.tail(ax, alt.curve, 60, cut.get_value(), color=th.WARN, opacity=0.3))
        line = always_redraw(lambda: kit.vline(ax, cut.get_value(), 0.215, color=th.INK_2))
        plot = VGroup(ax, null, alt, l0, l1)
        key = VGroup(swatch(th.BAD, r"$\alpha$: reject a true $H_0$", 0.5),
                     swatch(th.WARN, r"$\beta$: miss a real rise", 0.3)).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        tab = kit.table([[r"$0.05$", r"$71.3$", r"$0.36$"], [r"$0.01$", r"$72.7$", r"$0.63$"]],
                        header=[r"$\alpha$", "cut-off", r"$\beta$"], align=["l", "c", "r"], size=th.SIZE_SMALL)
        foot = kit.prose(r"Fixed $n$: you cannot shrink both.", size=th.SIZE_SMALL, color=th.INK_2, width=4.2)
        side = VGroup(key, tab, foot).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The two errors pull against each other. "
            "Suppose, for illustration, that the method really adds 4 marks, so the true average is 72. "
            "With α at 5 percent, you reject when the average passes about 71.3. "
            "Red is the false-alarm risk, and orange, about 0.36, is the chance of missing the real rise. "
            "Now make the test stricter, with α at 1 percent. "
            "The cut-off moves to about 72.7. Red shrinks, but orange grows to about 0.63. "
            "With a fixed sample size, you cannot drive both errors to zero at once."
        ) as t:
            self.play(Create(ax), Create(null.curve), FadeIn(l0), run_time=1.0)
            t.wait_until("Suppose, for illustration")
            self.play(Create(alt.curve), FadeIn(l1), run_time=1.0)
            t.wait_until("With α at 5 percent")
            self.play(FadeIn(line), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("Red is the false-alarm")
            self.play(FadeIn(a_area), FadeIn(b_area), FadeIn(key), FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("Now make the test")
            self.play(cut.animate.set_value(c01), run_time=2.0)
            t.wait_until("The cut-off moves")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("With a fixed sample")
            self.play(FadeIn(foot), run_time=0.7)

    def critical_region(self):
        self.slide("critical-region", "The test statistic and the critical region",
                   book_section="s-the-formulas-you-need")
        f = kit.formula(r"z = \frac{\bar x - \mu_0}{\sigma/\sqrt{n}}")
        sub = kit.prose(r"Under $H_0$, $z$ follows the standard normal distribution.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=None)
        top = VGroup(f, sub).arrange(RIGHT, buff=0.7)

        def panel(title, two_sided):
            ax = kit.axes([-4, 4, 1], [0, 0.42, 0.1], width=5.6, height=2.5, show_y_axis=False,
                          x_numbers=[-3, -2, -1, 0, 1, 2, 3])
            d = kit.density(ax, stats.norm.pdf, color=th.INK_3, fill_opacity=0.06)
            parts = VGroup()
            if two_sided:
                c = 1.96
                parts.add(kit.tail(ax, d.curve, c, 4, color=th.BAD, opacity=0.5),
                          kit.tail(ax, d.curve, -4, -c, color=th.BAD, opacity=0.5),
                          kit.vline(ax, c, 0.2, color=th.BAD), kit.vline(ax, -c, 0.2, color=th.BAD))
                tags = VGroup(kit.math_label(r"1.96", color=th.BAD).move_to(ax.c2p(2.9, 0.12)),
                              kit.math_label(r"-1.96", color=th.BAD).move_to(ax.c2p(-2.95, 0.12)),
                              kit.math_label(r"2.5\%", color=th.BAD).move_to(ax.c2p(3.0, 0.045)),
                              kit.math_label(r"2.5\%", color=th.BAD).move_to(ax.c2p(-3.0, 0.045)))
            else:
                c = 1.645
                parts.add(kit.tail(ax, d.curve, c, 4, color=th.BAD, opacity=0.5),
                          kit.vline(ax, c, 0.2, color=th.BAD))
                tags = VGroup(kit.math_label(r"1.645", color=th.BAD).move_to(ax.c2p(2.75, 0.12)),
                              kit.math_label(r"5\%", color=th.BAD).move_to(ax.c2p(2.9, 0.045)))
            head = kit.prose(title, size=th.SIZE_SMALL, color=th.INK, width=None)
            head.next_to(ax, UP, buff=0.25)
            return VGroup(head, ax, d, parts, tags)

        one = panel(r"One-tailed, $H_1: \mu > \mu_0$", False)
        two = panel(r"Two-tailed, $H_1: \mu \neq \mu_0$", True)
        panels = VGroup(one, two).arrange(RIGHT, buff=0.8, aligned_edge=UP)
        col = VGroup(top, panels).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "To turn how unlikely into a number, standardise the sample mean. "
            "Subtract what the null predicts, μ₀, and divide by the standard error. "
            "Under the null, this test statistic follows the standard normal distribution. "
            "The critical region is the set of values extreme enough to reject the null. "
            "This alternative says the mean is higher, so the test is one-tailed: at α equal to 0.05, it "
            "rejects beyond 1.645. "
            "If the alternative allowed a change in either direction, you would split the 5 percent across "
            "both tails, and reject beyond 1.96 on either side."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("Under the null")
            self.play(FadeIn(sub), run_time=0.6)
            t.wait_until("The critical region")
            self.play(FadeIn(one[0]), Create(one[1]), FadeIn(one[2]), run_time=1.0)
            t.wait_until("This alternative says")
            self.play(FadeIn(one[3]), FadeIn(one[4]), run_time=1.0)
            t.wait_until("If the alternative allowed")
            self.play(FadeIn(two[0]), Create(two[1]), FadeIn(two[2]), run_time=1.0)
            self.play(FadeIn(two[3]), FadeIn(two[4]), run_time=1.0)

    def p_value(self):
        self.slide("p-value", "The p-value, read correctly", book_section="s-the-idea")
        zobs = 1.5
        ax = kit.axes([-4, 4, 1], [0, 0.42, 0.1], width=6.4, height=3.0, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3])
        d = kit.density(ax, stats.norm.pdf, color=th.INK_3, fill_opacity=0.06)
        cut = kit.vline(ax, zobs, 0.2, color=self.color)
        ztag = kit.math_label(r"z_{\text{obs}}", size=th.SIZE_LABEL, color=self.color).next_to(cut, UP, buff=0.08)
        area = kit.tail(ax, d.curve, zobs, 4, color=self.color, opacity=0.45)
        ptag = kit.math_label(r"p", size=th.SIZE_BODY, color=self.color).move_to(ax.c2p(2.6, 0.09))
        under = kit.prose(r"calculated assuming $H_0$ is true", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        under.next_to(ax, DOWN, buff=0.55)
        plot = VGroup(ax, d, cut, ztag, area, ptag, under)
        f = kit.formula(r"p = P(Z \ge z_{\text{obs}})", size=th.SIZE_MATH_SMALL)
        is_ = kit.prose(r"How surprising your data is, if $H_0$ is true.", size=th.SIZE_SMALL, color=th.INK_2,
                        width=5.0)
        nots = kit.bullets(
            [r"\textbf{Not} the probability that $H_0$ is true.",
             r"\textbf{Not} the probability the result is due to chance."],
            size=th.SIZE_SMALL, width=5.2, marker_color=th.BAD, buff=0.25,
        )
        side = VGroup(f, is_, nots).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The p-value is the probability, calculated assuming the null is true, of a test statistic at "
            "least as extreme as the one you observed. "
            "For a one-tailed test, it is the area beyond your statistic. "
            "It measures how surprising your data is under the boring assumption. "
            "Here is the reading to refuse. The p-value is not the probability that the null is true. "
            "And it is not the probability that the result is due to chance. "
            "The calculation starts by assuming the null, so it cannot tell you how likely the null is."
        ) as t:
            self.play(Create(ax), FadeIn(d), FadeIn(under), run_time=1.0)
            self.play(Create(cut), FadeIn(ztag), run_time=0.6)
            t.wait_until("For a one-tailed")
            self.play(FadeIn(area), FadeIn(ptag), Write(f), run_time=1.2)
            t.wait_until("It measures")
            self.play(FadeIn(is_), run_time=0.7)
            t.wait_until("Here is the reading")
            self.play(FadeIn(nots[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("And it is not")
            self.play(FadeIn(nots[1], shift=RIGHT * 0.15), run_time=0.7)

    def worked_one(self):
        self.slide("worked-one-mean", "Worked example: does the method raise scores?",
                   book_section="s-a-worked-example")
        steps = kit.Derivation(
            [
                r"H_0:\ \mu = 68, \quad H_1:\ \mu > 68",
                r"z &= \frac{72.5 - 68}{12/\sqrt{36}} = \frac{4.5}{2} = 2.25",
                r"2.25 &> z_{0.05} = 1.645",
                r"p &= P(Z \ge 2.25) \approx 0.0122 < 0.05",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        ax = kit.axes([-4, 4, 1], [0, 0.42, 0.1], width=5.4, height=2.7, show_y_axis=False,
                      x_numbers=[-2, 0, 2])
        d = kit.density(ax, stats.norm.pdf, color=th.INK_3, fill_opacity=0.06)
        region = kit.tail(ax, d.curve, 1.645, 4, color=th.BAD, opacity=0.18)
        rtag = kit.math_label(r"1.645", color=th.BAD).next_to(ax.c2p(1.645, 0), DOWN, buff=0.55)
        cut = kit.vline(ax, 2.25, 0.2, color=self.color)
        ztag = kit.math_label(r"z = 2.25", color=self.color).next_to(cut, UP, buff=0.08)
        pshade = kit.tail(ax, d.curve, 2.25, 4, color=self.color, opacity=0.6)
        ptag = kit.math_label(r"0.0122", color=self.color).move_to(ax.c2p(3.2, 0.1))
        plot = VGroup(ax, d, region, rtag, cut, ztag, pshade, ptag)
        concl = kit.prose(
            r"Reject $H_0$ at the 5\% level. A method that did nothing would produce an average this high "
            r"only about 1.2\% of the time.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.4,
        )
        row = VGroup(steps, plot).arrange(RIGHT, buff=0.6)
        col = VGroup(row, concl).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Now the worked example, at α equal to 0.05. "
            "Step one: the null says μ is 68, and the alternative says it is higher. "
            "Step two: z is 4.5 over a standard error of 2, which is 2.25. "
            "Step three: 2.25 is past the one-tailed critical value, 1.645. "
            "Step four: the p-value, the area beyond 2.25, is about 0.0122, below 0.05. "
            "Step five: reject the null. A useless method would average this high only about 1.2 percent of "
            "the time."
        ) as t:
            self.play(Create(ax), FadeIn(d), run_time=0.8)
            t.wait_until("Step one")
            self.play(steps.show(0), run_time=0.9)
            t.wait_until("Step two")
            self.play(steps.show(1), Create(cut), FadeIn(ztag), run_time=1.1)
            t.wait_until("Step three")
            self.play(steps.show(2), FadeIn(region), FadeIn(rtag), run_time=1.0)
            t.wait_until("Step four")
            self.play(steps.show(3), FadeIn(pshade), FadeIn(ptag), run_time=1.1)
            t.wait_until("Step five")
            self.play(FadeIn(concl, shift=UP * 0.1), run_time=0.8)

    def worked_two(self):
        self.slide("worked-two-means", "Worked example: two classes compared", book_section="s-a-worked-example")
        given = VGroup(
            kit.prose(r"Class A, used the method: $n_1 = 36$, $\bar x_1 = 72.5$, $\sigma_1 = 12$.",
                      size=th.SIZE_SMALL, width=None),
            kit.prose(r"Class B, did not: $n_2 = 36$, $\bar x_2 = 69.0$, $\sigma_2 = 11$.", size=th.SIZE_SMALL,
                      width=None),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        f = kit.formula(
            r"z = \frac{72.5 - 69.0}{\sqrt{144/36 + 121/36}} = \frac{3.5}{\sqrt{7.36}} = \frac{3.5}{2.71} "
            r"\approx 1.29",
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([-4, 4, 1], [0, 0.42, 0.1], width=5.8, height=2.3, show_y_axis=False,
                      x_numbers=[-2, 0, 2])
        d = kit.density(ax, stats.norm.pdf, color=th.INK_3, fill_opacity=0.06)
        reg = VGroup(kit.tail(ax, d.curve, 1.96, 4, color=th.BAD, opacity=0.4),
                     kit.tail(ax, d.curve, -4, -1.96, color=th.BAD, opacity=0.4))
        rt = VGroup(kit.math_label(r"1.96", color=th.BAD).move_to(ax.c2p(2.9, 0.13)),
                    kit.math_label(r"-1.96", color=th.BAD).move_to(ax.c2p(-2.95, 0.13)))
        cut = kit.vline(ax, 1.29, 0.3, color=self.color)
        ztag = kit.math_label(r"1.29", color=self.color).next_to(cut, UP, buff=0.08)
        plot = VGroup(ax, d, reg, rt, cut, ztag)
        verdict = kit.prose(
            r"$1.29 < 1.96$: do not reject $H_0$. A gap this size is plausible by chance, even though "
            r"Class A did average higher.",
            size=th.SIZE_SMALL, color=th.INK_2, width=5.6,
        )
        row = VGroup(plot, verdict).arrange(RIGHT, buff=0.6)
        col = VGroup(given, f, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Now compare two classes of 36 directly. "
            "Class A used the method and averaged 72.5. Class B did not, and averaged 69. "
            "Divide the gap, 3.5, by the standard error of a difference, about 2.71, and z is about 1.29. "
            "This test is two-tailed, so the cut-off is 1.96 on either side. "
            "1.29 falls short, so you do not reject the null: a gap this size is plausible by chance, even "
            "though Class A did average higher."
        ) as t:
            self.play(FadeIn(given[0]), run_time=0.6)
            t.wait_until("Class A used")
            self.play(FadeIn(given[1]), run_time=0.8)
            t.wait_until("Divide the gap")
            self.play(Write(f), run_time=2.0)
            t.wait_until("This test is two-tailed")
            self.play(Create(ax), FadeIn(d), FadeIn(reg), FadeIn(rt), run_time=1.0)
            t.wait_until("1.29 falls short")
            self.play(Create(cut), FadeIn(ztag), run_time=0.8)
            self.play(FadeIn(verdict), run_time=0.8)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Reading the p-value as the probability that $H_0$ is true.",
                r"Choosing a one-tailed test after seeing which way the data leans.",
                r"Treating ``do not reject $H_0$'' as ``$H_0$ is proven true''.",
                r"Mixing up Type I errors (crediting a useless method) and Type II errors (clearing one that works).",
                r"Picking $\alpha$ after seeing how close the p-value came.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is reading the p-value as the probability that the null is true. "
            "The second is choosing a one-tailed test after seeing which way the data leans. "
            "The third is treating do not reject as proven true: a small sample can miss a real effect. "
            "The fourth is mixing up the two errors, which are different mistakes with different "
            "probabilities. "
            "And the fifth is picking α after seeing the p-value, which defeats the point of a standard set "
            "in advance."
        ) as t:
            for i, cue in enumerate(["The first is", "The second is", "The third is", "The fourth is",
                                     "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
