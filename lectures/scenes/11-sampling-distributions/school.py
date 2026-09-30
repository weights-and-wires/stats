"""Chapter 11, school tier: the sampling distribution of the sample mean.

Teaches from content/chapters/11-sampling-distributions/school.md. Numbers
(checked with scipy): SE = 5/sqrt(25) = 1 g; P(Xbar > 502) = P(Z > 2) =
0.0228; P(one bag > 502) = P(Z > 0.4) = 0.345; P(|Z| > 2) = 0.0455 and
P(|T| > 2) = 0.116 for 4 degrees of freedom.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

MU, SIGMA, N = 500, 5, 25


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Sampling distributions. If a statistic is computed from random data, "
                "what is the statistic's own distribution?"
            )
        )
        self.factory()
        self.every_sample()
        self.centre_and_spread()
        self.root_n()
        self.standardise()
        self.worked_example()
        self.t_distribution()
        self.two_more()
        self.mistakes()
        self.closing_slide(
            [
                r"$\bar X$ has its own distribution: the sampling distribution.",
                r"It is centred on $\mu$, with standard error $\sigma/\sqrt{n}$.",
                r"With $\sigma$ unknown, use $T$ and $t_{n-1}$.",
                r"Chi-square for one spread, $F$ for two.",
            ],
            narration=(
                "Here is what to keep. The sample mean has a distribution of its own, the sampling distribution. "
                "It is centred on μ, and its standard deviation, the standard error, is σ over root n. "
                "When σ is unknown, use T and the t-distribution with n minus 1 degrees of freedom. "
                "Chi-square answers questions about one spread, and F compares two. "
                "All of this assumed a normal population. The next chapter shows why these ideas survive "
                "when it is not."
            ),
            stepping_up=(
                r"The undergraduate lecture derives all of this, and shows why $\bar X$ and $S^2$ are independent."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def factory(self):
        self.slide("factory", "One sample, one average", book_section="s-the-idea")
        facts = kit.bullets(
            [
                r"One bag's weight $X$ is normal: mean $\mu = 500$ g, standard deviation $\sigma = 5$ g.",
                r"Each hour an inspector weighs $n = 25$ bags and records their average $\bar X$.",
            ],
            width=12.2,
        )
        self.place(facts, "top-left")
        line = NumberLine(
            x_range=[498, 502, 1],
            length=10,
            color=th.INK_3,
            stroke_width=th.STROKE_AXIS,
            include_numbers=False,
        )
        nums = VGroup(*[kit.math_label(str(v), size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, 0.18)
                        for v in range(498, 503)])
        title = kit.label("Hourly averages (g)", size=th.SIZE_LABEL, color=th.INK_3)
        axis = VGroup(line, nums)
        axis.move_to([0, -2.3, 0])
        title.next_to(line, UP, buff=0.95).align_to(line, LEFT)
        hours = [499.8, 500.6, 500.3, 499.1, 500.9, 499.6]
        dots = VGroup()
        tags = VGroup()
        for i, v in enumerate(hours):
            d = Dot(line.n2p(v), radius=0.09, color=self.color)
            d.shift(UP * (0.22 + 0.0 * i))
            dots.add(d)
            if i < 2:
                tag = kit.math_label(f"{v}", size=th.SIZE_LABEL, color=self.color).next_to(d, UP, buff=0.14)
                tags.add(tag)
        with self.narrate(
            "A factory packs tea into bags marked 500 grams. "
            "The machine is well calibrated, so one bag's weight follows a normal distribution, "
            "centred on 500 grams, with a standard deviation of 5 grams. "
            "Nobody can weigh every bag, so each hour an inspector weighs a random sample of 25 bags "
            "and works out their average. "
            "Hour after hour, the average bounces around: 499.8 grams one hour, 500.6 the next. "
            "This lecture is about the pattern hiding inside that bounce."
        ) as t:
            t.wait_until(1)
            self.play(FadeIn(facts[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until(2)
            self.play(FadeIn(facts[1], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until(3)
            self.play(Create(line), FadeIn(nums), FadeIn(title), run_time=0.8)
            self.play(FadeIn(dots[0], scale=0.5), FadeIn(tags[0]), run_time=0.5)
            self.play(FadeIn(dots[1], scale=0.5), FadeIn(tags[1]), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots[2:]], lag_ratio=0.3), run_time=1.5)

    def every_sample(self):
        self.slide("every-sample", "Every sample you could have drawn", book_section="s-the-idea")
        top = kit.axes([480, 520, 5], [0, 0.09, 0.03], width=11.5, height=1.7, show_y_axis=False,
                       x_numbers=[480, 490, 500, 510, 520])
        bottom = kit.axes([480, 520, 5], [0, 0.45, 0.1], width=11.5, height=2.0, show_y_axis=False,
                          x_numbers=[480, 490, 500, 510, 520])
        top_name = kit.label("One bag: the population", size=th.SIZE_LABEL, color=self.colors[1])
        bottom_name = kit.prose(r"Averages of 25 bags: $\bar X$", size=th.SIZE_LABEL, color=self.color, width=None)
        group = VGroup(top, bottom).arrange(DOWN, buff=0.75)
        self.place(group)
        group.shift(DOWN * 0.15)
        top_name.next_to(top, UP, buff=0.05).align_to(top, LEFT)
        bottom_name.next_to(bottom, UP, buff=0.05).align_to(bottom, LEFT)
        pop = kit.density(top, lambda x: stats.norm.pdf(x, MU, SIGMA), color=self.colors[1])
        demo = kit.RepeatedSampling(
            self, top, bottom, kit.rng(1101),
            draw=lambda r: r.normal(MU, SIGMA, N),
            statistic=np.mean,
            bin_width=0.5,
            color=self.color,
            sample_color=self.colors[1],
        )
        with self.narrate(
            "Now imagine drawing not one sample, but every sample of 25 bags the factory could ever produce. "
            "Here is one sample: twenty-five bags, spread across the population. "
            "Its average lands here, on the lower axis. "
            "Another sample gives another average. "
            "And another, and another. "
            "Keep going, thousands of times, and the averages build a distribution of their own. "
            "That distribution is called the sampling distribution of x̄."
        ) as t:
            self.play(Create(top), FadeIn(top_name), FadeIn(pop), run_time=1.0)
            self.play(Create(bottom), FadeIn(bottom_name), run_time=0.8)
            t.wait_until(1)
            demo.one(run_time=t.until(3) or 2.4)
            demo.one(run_time=2.0)
            t.wait_until(4)
            for _ in range(5):
                demo.one(run_time=0.9)
            t.wait_until(5)
            hist = demo.many(3000, edges=np.arange(496, 504.01, 0.5), run_time=2.0)
            curve = kit.density(bottom, lambda x: stats.norm.pdf(x, MU, SIGMA / np.sqrt(N)),
                                x_range=[495, 505], color=self.color, fill_opacity=0)
            t.wait_until(6)
            self.play(Create(curve.curve), run_time=1.2)

    def centre_and_spread(self):
        self.slide("centre-and-spread", "Same centre, narrower spread", book_section="s-the-formulas-you-need")
        ax = kit.axes([480, 520, 5], [0, 0.42, 0.1], width=7.2, height=3.6, show_y_axis=False,
                      x_numbers=[480, 490, 500, 510, 520])
        pop = kit.density(ax, lambda x: stats.norm.pdf(x, MU, SIGMA), color=self.colors[1])
        means = kit.density(ax, lambda x: stats.norm.pdf(x, MU, SIGMA / np.sqrt(N)),
                            x_range=[495, 505], color=self.color, fill_opacity=0.2)
        centre = kit.vline(ax, 500, 0.42, color=th.INK_4)
        pop_tag = kit.math_label(r"X \sim N(500,\ 5^2)", size=th.SIZE_LABEL, color=self.colors[1])
        pop_tag.move_to(ax.c2p(510.5, 0.12))
        mean_tag = kit.math_label(r"\bar X \sim N(500,\ 1^2)", size=th.SIZE_LABEL, color=self.color)
        mean_tag.move_to(ax.c2p(509, 0.33))
        plot = VGroup(ax, pop, means, centre, pop_tag, mean_tag)
        f1 = kit.formula(r"\mathbb{E}[\bar X] = \mu")
        f2 = kit.formula(r"\operatorname{SE}(\bar X) = \frac{\sigma}{\sqrt{n}}")
        f3 = kit.formula(r"= \frac{5}{\sqrt{25}} = 1 \text{ g}", size=th.SIZE_MATH_SMALL, color=self.color)
        c1 = kit.prose("Averaging does not move the centre.", size=th.SIZE_SMALL, color=th.INK_3, width=4.6)
        c2 = kit.prose(r"The spread shrinks by $\sqrt{n}$: the \textbf{standard error}.", size=th.SIZE_SMALL,
                       color=th.INK_3, width=4.6)
        right = VGroup(f1, c1, f2, f3, c2).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        f3.shift(RIGHT * 0.9)
        c1.shift(UP * 0.05)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Two facts hold whenever the bag weights are normal. "
            "First, the sampling distribution of x̄ is centred exactly on μ, the same 500 grams a single bag is "
            "centred on. Averaging does not move the centre. "
            "Second, it is narrower. Its standard deviation is σ over the square root of n, "
            "and it has its own name: the standard error. "
            "For 25 bags that is 5 over 5, which is 1 gram."
        ) as t:
            self.play(Create(ax), FadeIn(pop), FadeIn(pop_tag), run_time=1.0)
            self.play(FadeIn(means), FadeIn(mean_tag), run_time=1.0)
            t.wait_until(1)
            self.play(Create(centre), Write(f1), run_time=1.0)
            self.play(FadeIn(c1), run_time=0.6)
            t.wait_until(3)
            self.play(Write(f2), run_time=1.2)
            t.wait_until(4)
            self.play(FadeIn(c2), run_time=0.6)
            t.wait_until(5)
            self.play(Write(f3), run_time=1.0)

    def root_n(self):
        self.slide("bigger-samples", "Bigger samples, narrower averages", book_section="s-the-formulas-you-need")
        ax = kit.axes([485, 515, 5], [0, 0.85, 0.2], width=8.0, height=3.9, show_y_axis=False,
                      x_numbers=[485, 490, 495, 500, 505, 510, 515])
        sizes = [1, 4, 25, 100]
        tracker = ValueTracker(1)

        def curve():
            se = SIGMA / np.sqrt(tracker.get_value())
            return kit.density(ax, lambda x: stats.norm.pdf(x, MU, se), color=self.color, fill_opacity=0.18)

        live = always_redraw(curve)
        rows = [[f"${n}$", rf"$5/\sqrt{{{n}}}$", f"${SIGMA / np.sqrt(n):g}$ g"] for n in sizes]
        tab = kit.table(rows, header=["$n$", r"$\sigma/\sqrt{n}$", "SE"], align=["r", "c", "r"])
        note = kit.prose(r"Four times the bags, half the standard error.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=4.2)
        right = VGroup(tab, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(ax, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        band_rows = VGroup(*[
            Rectangle(width=tab.rules.width, height=0.52, fill_color=th.MARK, fill_opacity=1, stroke_width=0)
            .move_to([tab.get_center()[0], tab.cells[i + 1][0].get_center()[1], 0]).set_z_index(-1)
            for i in range(len(sizes))
        ])
        with self.narrate(
            "Why does the spread shrink by the square root of n, and not by n itself? "
            "In a bigger sample, bags that read high are balanced by bags that read low, "
            "so the extremes cancel more often than they add up. "
            "With one bag the standard error is the full 5 grams. "
            "Four bags halve it. Twenty-five bags bring it to 1 gram, and a hundred bags to half a gram. "
            "Every time you want to halve the standard error, you need four times as many bags."
        ) as t:
            self.play(Create(ax), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=1.0)
            self.add(live)
            t.wait_until(2)
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(band_rows[0]), run_time=0.6)
            band = band_rows[0]
            for i, n in enumerate(sizes[1:], start=1):
                if i < 3:
                    t.wait_until(i + 2)
                self.play(
                    tracker.animate.set_value(n),
                    FadeIn(VGroup(*tab.cells[i + 1])),
                    Transform(band, band_rows[i]),
                    run_time=1.4,
                )
            t.wait_until(5)
            self.play(FadeIn(note), run_time=0.8)

    def standardise(self):
        self.slide("standardise", "Standardising the average", book_section="s-the-formulas-you-need")
        f = kit.formula(r"Z", r"=", r"\frac{\bar X - \mu}{\sigma/\sqrt{n}}", r"\sim N(0,1)")
        f[2].set_color(th.INK)
        frac = f[2]
        brace_top = Brace(Line(frac.get_corner(UL), frac.get_corner(UR)), UP, color=th.INK_4)
        top_note = kit.prose("how far the average is from the centre", size=th.SIZE_SMALL, color=th.INK_3,
                             width=None).next_to(brace_top, UP, buff=0.12)
        brace_bot = Brace(Line(frac.get_corner(DL), frac.get_corner(DR)), DOWN, color=th.INK_4)
        bot_note = kit.prose("measured in standard errors", size=th.SIZE_SMALL, color=th.INK_3,
                             width=None).next_to(brace_bot, DOWN, buff=0.12)
        box = kit.callout(
            "note",
            r"Because $\bar X$ is itself normal, it standardises exactly as a single observation would, "
            r"with the standard error in place of $\sigma$.",
            self.tier,
            width=10.5,
            size=th.SIZE_SMALL,
        )
        centre = VGroup(top_note, brace_top, f, brace_bot, bot_note)
        col = VGroup(centre, box).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Because x̄ is itself normal, you can standardise it just as you would a single observation. "
            "Subtract the centre, μ. "
            "Then divide by the standard error, σ over root n. "
            "The result, Z, follows the standard normal distribution, so a table of Φ answers any "
            "question about the average."
        ) as t:
            self.play(Write(f), run_time=1.6)
            t.wait_until(1)
            self.play(GrowFromCenter(brace_top), FadeIn(top_note), run_time=0.8)
            t.wait_until(2)
            self.play(GrowFromCenter(brace_bot), FadeIn(bot_note), run_time=0.8)
            t.wait_until(3)
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.8)

    def worked_example(self):
        self.slide("worked-example", "How likely is an average above 502 g?", book_section="s-a-worked-example")
        steps = kit.Derivation(
            [
                r"\operatorname{SE}(\bar X) &= \frac{5}{\sqrt{25}} = 1",
                r"Z &= \frac{502 - 500}{1} = 2",
                r"P(\bar X > 502) &= P(Z > 2) \approx 0.0228",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([495, 505, 1], [0, 0.42, 0.1], width=5.6, height=2.8, show_y_axis=False,
                      x_numbers=[496, 498, 500, 502, 504])
        dens = kit.density(ax, lambda x: stats.norm.pdf(x, MU, 1), color=self.color, fill_opacity=0.12)
        shade = kit.tail(ax, dens.curve, 502, 505, color=th.BAD, opacity=0.45)
        cut = kit.vline(ax, 502, stats.norm.pdf(502, MU, 1) + 0.05, color=th.BAD)
        tag = kit.math_label(r"0.0228", size=th.SIZE_LABEL, color=th.BAD).move_to(ax.c2p(503.4, 0.12))
        plot = VGroup(ax, dens, shade, cut, tag)
        compare = kit.prose(
            r"One bag above 502 g: $P(Z > 0.4) \approx 0.345$. An average above 502 g is fifteen times rarer.",
            size=th.SIZE_SMALL, color=th.INK_3, width=6.2,
        )
        left = VGroup(steps, compare).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Here is a worked example. The machine runs to specification: μ is 500 grams and σ is 5. "
            "What is the chance that an average of 25 bags comes out above 502 grams? "
            "Step one: the standard error is 5 over root 25, which is 1 gram. "
            "Step two: standardise. 502 is two standard errors above 500, so Z is 2. "
            "Step three: the standard normal table gives P of Z above 2 as about 0.0228. "
            "Only about 2.3 percent of samples average above 502 grams. "
            "Compare a single bag: about 34 percent of bags weigh more than 502 grams. "
            "An average above 502 is not impossible, but it is unusual enough to be worth a second look "
            "at the machine."
        ) as t:
            self.play(Create(ax), FadeIn(dens), run_time=1.0)
            t.wait_until(3)
            self.play(steps.show(0), run_time=1.0)
            t.wait_until(4)
            self.play(steps.show(1), Create(cut), run_time=1.0)
            t.wait_until(6)
            self.play(steps.show(2), FadeIn(shade), FadeIn(tag), run_time=1.2)
            t.wait_until(8)
            self.play(FadeIn(compare, shift=UP * 0.1), run_time=0.8)

    def t_distribution(self):
        self.slide("unknown-sigma", "When σ is unknown: the t-distribution", book_section="s-the-formulas-you-need")
        f = kit.formula(r"T = \frac{\bar X - \mu}{S/\sqrt{n}} \sim t_{n-1}")
        ax = kit.axes([-4.5, 4.5, 1], [0, 0.42, 0.1], width=7.4, height=3.3, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4])
        normal = kit.density(ax, stats.norm.pdf, color=th.INK_4, fill_opacity=0)
        t4 = kit.density(ax, lambda x: stats.t.pdf(x, 4), color=self.color, fill_opacity=0.12)
        tails = VGroup(kit.tail(ax, t4.curve, 2, 4.5, color=self.color, opacity=0.4),
                       kit.tail(ax, t4.curve, -4.5, -2, color=self.color, opacity=0.4))
        key = kit.legend([(r"N(0,1)", th.INK_4), (r"t_4", self.color)])
        key.next_to(ax.c2p(4.5, 0.42), DL, buff=0.0).shift(DOWN * 0.1)
        plot = VGroup(ax, normal, t4, key, tails)
        n1 = kit.prose(r"$S$ is estimated from the same sample, so $T$ wanders further than $Z$.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=5.0)
        n2 = kit.prose(r"Degrees of freedom: $n - 1$. Computing $S$ uses up one piece of information.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=5.0)
        n3 = kit.prose(r"$P(|T| > 2) \approx 0.116$ for $t_4$, against $0.046$ for $Z$.",
                       size=th.SIZE_SMALL, color=self.color, width=5.0)
        right = VGroup(f, n1, n2, n3).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "In practice σ is often unknown, and you replace it with the sample standard deviation, S. "
            "The standardised statistic is then called T, and it no longer follows the normal distribution. "
            "Because S carries its own uncertainty, T wanders further than Z would, "
            "so its distribution, the t-distribution, has heavier tails. "
            "It has n minus 1 degrees of freedom, because computing S from the same sample uses up one piece "
            "of independent information. "
            "With 4 degrees of freedom, T lands more than 2 away from zero about 12 percent of the time. "
            "For Z, it is under 5 percent."
        ) as t:
            self.play(Create(ax), Create(normal.curve), run_time=1.0)
            t.wait_until(1)
            self.play(Write(f), run_time=1.2)
            t.wait_until(2)
            self.play(FadeIn(t4), FadeIn(key), FadeIn(n1), run_time=1.0)
            t.wait_until(3)
            self.play(FadeIn(n2), run_time=0.8)
            t.wait_until(4)
            self.play(FadeIn(tails), FadeIn(n3), run_time=1.0)

    def two_more(self):
        self.slide("spread", "Two more distributions, for spread", book_section="s-the-idea")
        c = self.colors
        ax1 = kit.axes([0, 45, 10], [0, 0.075, 0.025], width=5.4, height=1.8, show_y_axis=False,
                       x_numbers=[0, 10, 20, 30, 40])
        chi = kit.density(ax1, lambda x: stats.chi2.pdf(x, 19), color=c[0])
        ax2 = kit.axes([0, 4, 1], [0, 0.9, 0.3], width=5.4, height=1.8, show_y_axis=False,
                       x_numbers=[0, 1, 2, 3, 4])
        fd = kit.density(ax2, lambda x: stats.f.pdf(x, 9, 9) if x > 0 else 0.0, x_range=[0.001, 4], color=c[2])
        h1 = kit.label("Chi-square: one spread", size=th.SIZE_LABEL + 2, color=c[0], weight=SEMIBOLD)
        h2 = kit.label("F: two spreads compared", size=th.SIZE_LABEL + 2, color=c[2], weight=SEMIBOLD)
        f1 = kit.formula(r"\frac{(n-1)S^2}{\sigma^2} \sim \chi^2_{n-1}", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\frac{S_1^2}{S_2^2} \sim F_{n_1-1,\ n_2-1}", size=th.SIZE_MATH_SMALL)
        q1 = kit.prose("Is this machine more variable than its specification?", size=th.SIZE_SMALL - 2,
                       color=th.INK_3, width=5.4)
        q2 = kit.prose("Are two production lines equally variable?", size=th.SIZE_SMALL - 2, color=th.INK_3,
                       width=5.4)
        col1 = VGroup(h1, q1, f1, VGroup(ax1, chi)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        col2 = VGroup(h2, q2, f2, VGroup(ax2, fd)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(col1, col2).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        foot = kit.prose(r"Both assume normal data; $F$ also needs the two samples independent and, as written, equal "
                         r"population variances.", size=th.SIZE_LABEL, color=th.INK_4, width=12.5)
        foot.next_to(row, DOWN, buff=0.4).align_to(row, LEFT)
        self.place(VGroup(row, foot))
        with self.narrate(
            "The average is not the only statistic with a distribution of its own. "
            "Sometimes the question is about spread: is this machine more variable than its 5 gram "
            "specification allows? "
            "Scale the sample variance correctly, as n minus 1 times S squared over σ squared, and it follows "
            "a chi-square distribution with n minus 1 degrees of freedom. "
            "And sometimes the question compares two spreads: are two production lines equally variable? "
            "If they really are, the ratio of their sample variances follows an F-distribution, built from two "
            "independent chi-square results."
        ) as t:
            t.wait_until(1)
            self.play(FadeIn(h1), FadeIn(q1), run_time=0.8)
            t.wait_until(2)
            self.play(Write(f1), Create(ax1), FadeIn(chi), run_time=1.4)
            t.wait_until(3)
            self.play(FadeIn(h2), FadeIn(q2), run_time=0.8)
            t.wait_until(4)
            self.play(Write(f2), Create(ax2), FadeIn(fd), FadeIn(foot), run_time=1.4)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Using one bag's $\sigma = 5$ g as the average's spread. The average's is $\sigma/\sqrt{25} = 1$ g.",
                r"Assuming $\bar X$ is normal whatever the bags look like. This exact result needs a normal "
                r"population.",
                r"Using $Z$ when $\sigma$ is unknown. With only $S$, use $T$ and $t_{n-1}$.",
                r"Thinking a bigger sample moves the centre. It narrows the spread around $\mu$; the centre stays.",
                r"Mixing up $n$ and $n - 1$. The t-distribution here has $n - 1$ degrees of freedom.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is using one bag's standard deviation for the average: the average of 25 bags has a "
            "standard deviation of 1 gram, not 5. "
            "The second is assuming x̄ is normal whatever the bags look like. The exact result here needs a "
            "normal population. "
            "The third is using Z when σ is unknown. With only S, use T. "
            "The fourth is thinking a bigger sample moves the centre. It buys precision around μ, but the "
            "centre stays where it is. "
            "And the fifth is mixing up n and n minus 1 for the degrees of freedom."
        ) as t:
            for i, row in enumerate(items):
                t.wait_until([1, 2, 4, 6, 8][i])
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
