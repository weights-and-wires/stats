"""Chapter 1, school tier: populations, samples, and why a random sample works.

Teaches from content/chapters/01-what-statistics-answers/school.md.

Numbers from the tier (checked with numpy): xbar = 310/50 = 6.2 h;
sqrt(50) = 7.07; SE = 2.8/sqrt(50) = 0.396, shown as 0.40 h; halving the
error, 2.8/sqrt(n) = 0.2 gives sqrt(n) = 14 and n = 196; 2.8/sqrt(200) =
0.198, about 0.20, for the "four times the sample" curve.

Illustrations (not results): a simulated school of 1,200 sport-hour values
(gamma shape, rescaled to mean 6.0 and standard deviation 2.8, seed 101).
Three random samples of 50 (seed 211) have means 6.19, 5.42, and 5.91, shown
as 6.2, 5.4, and 5.9. The "outside the sports field" frame is 600 students
drawn with weights proportional to hours squared (seed 103); its mean is
7.46 h, against 6.0 for the school. Its samples of 50 and 500 stay centred
near 7.5 while random samples centre on 6.0.
"""

from manim import *

import kit
from kit import theme as th

N_POP = 1200


def population() -> np.ndarray:
    """The simulated school: 1,200 weekly sport hours, mean 6.0, sd 2.8."""
    r = kit.rng(101)
    raw = r.gamma(4.6, 1.3, N_POP)
    pop = (raw - raw.mean()) / raw.std() * 2.8 + 6.0
    return np.clip(pop, 0.0, None)


def dot_grid(cols: int, rows: int, spacing: float, radius: float, color) -> VGroup:
    """A rectangular grid of dots, filled row by row from the top left."""
    grid = VGroup()
    for k in range(cols * rows):
        r, c = divmod(k, cols)
        grid.add(Dot([c * spacing, -r * spacing, 0], radius=radius, color=color, stroke_width=0))
    grid.move_to(ORIGIN)
    return grid


class Lecture(kit.Lecture):
    def construct(self):
        self.pop = population()
        self.title_slide(
            narration=(
                "What statistics answers. What can you learn about a whole population from a handful of it?"
            )
        )
        self.principal_question()
        self.parameter_and_statistic()
        self.random_sample()
        self.two_errors()
        self.formulas()
        self.standard_error()
        self.worked_example()
        self.halve_the_error()
        self.mistakes()
        self.closing_slide(
            [
                r"The population is the whole group; the sample is the part you measure.",
                r"A statistic such as $\bar x$ is a guess at a parameter such as $\mu$.",
                r"Random selection makes sampling error predictable: $\operatorname{SE}(\bar x) = \sigma/\sqrt{n}$.",
                r"Bias does not shrink with a bigger sample.",
            ],
            narration=(
                "Here is what to keep. The population is the whole group you care about, and the sample is the "
                "part you measure. "
                "A statistic, such as x̄, is a number you know, used as a guess at a parameter, such as μ, "
                "that you do not. "
                "Choosing the sample at random makes the sampling error predictable, and the standard error, "
                "σ over root n, measures it. "
                "Bias is different: a bigger sample does nothing to fix it. "
                "Next, a sample is only useful once you can compress it into a few numbers, so the next "
                "chapter asks which numbers are worth keeping."
            ),
            stepping_up=(
                r"The undergraduate lecture treats a sample as $n$ random variables and derives where the "
                r"$\sqrt{n}$ comes from."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def principal_question(self):
        self.slide("principal-question", "Ask 50 students, not 1,200", book_section="s-the-idea")
        grid = dot_grid(48, 25, 0.175, 0.052, th.INK_4)
        r = kit.rng(211)
        picked = r.choice(N_POP, 50, replace=False)
        chosen = VGroup(*[grid[i] for i in picked])
        pop_name = kit.label("Population", size=th.SIZE_BODY, color=th.INK, weight=SEMIBOLD)
        pop_text = kit.prose("All 1,200 students. It has one real average, measured or not.",
                             size=th.SIZE_SMALL, color=th.INK_3, width=3.6)
        smp_name = kit.label("Sample", size=th.SIZE_BODY, color=self.color, weight=SEMIBOLD)
        smp_text = kit.prose("The 50 you actually ask. A different 50 would give different numbers.",
                             size=th.SIZE_SMALL, color=th.INK_3, width=3.6)
        side = VGroup(VGroup(pop_name, pop_text).arrange(DOWN, buff=0.18, aligned_edge=LEFT),
                      VGroup(smp_name, smp_text).arrange(DOWN, buff=0.18, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.7, aligned_edge=LEFT)
        row = VGroup(grid, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Your principal asks how many hours a week the average student spends on sport. "
            "There are twelve hundred students in the school. "
            "Asking all of them takes weeks. "
            "Or you could ask 50 of them, in an afternoon. "
            "The whole group you want to know about is the population. "
            "The part you actually measure is the sample. "
            "Asking only 50 feels like cheating. It is not, and this lecture is about why not."
        ) as t:
            t.wait_until("There are twelve hundred")
            self.play(LaggedStart(*[FadeIn(d) for d in grid], lag_ratio=0.0015), run_time=2.0)
            t.wait_until("Or you could ask 50")
            self.play(LaggedStart(*[d.animate.set_color(self.color).scale(1.6) for d in chosen], lag_ratio=0.04),
                      run_time=2.0)
            t.wait_until("The whole group")
            self.play(FadeIn(side[0], shift=LEFT * 0.1), run_time=0.8)
            t.wait_until("The part you actually")
            self.play(FadeIn(side[1], shift=LEFT * 0.1), run_time=0.8)

    def parameter_and_statistic(self):
        self.slide("parameter-and-statistic", "A parameter you want, a statistic you have",
                   book_section="s-the-idea")
        grid = dot_grid(40, 30, 0.14, 0.042, th.INK_4)
        r = kit.rng(211)
        draws = [r.choice(N_POP, 50, replace=False) for _ in range(3)]
        means = [self.pop[d].mean() for d in draws]
        par = kit.callout(
            "definition",
            r"Describes the population: the average over all 1,200 students. One fixed value, and you do "
            r"not know it.",
            self.tier, title="Parameter", width=6.4, size=th.SIZE_SMALL,
        )
        stat = kit.callout(
            "definition",
            r"Computed from the sample: the average over your 50. You know it exactly, and it changes when "
            r"the sample does.",
            self.tier, title="Statistic", width=6.4, size=th.SIZE_SMALL,
        )
        mu = kit.formula(r"\mu = \ ?", size=th.SIZE_MATH)
        xbars = [kit.formula(rf"\bar x = {m:.1f}", size=th.SIZE_MATH, color=self.color) for m in means]
        right = VGroup(par, stat).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(grid, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        mu.next_to(grid, DOWN, buff=0.25).align_to(grid, LEFT)
        for x in xbars:
            x.next_to(grid, DOWN, buff=0.25).align_to(grid, RIGHT)
        if mu.get_bottom()[1] < th.SAFE_BOTTOM + 0.05:
            VGroup(row, mu, *xbars).shift(UP * (th.SAFE_BOTTOM + 0.05 - mu.get_bottom()[1]))
        # The first sample stays lit at the end; re-light the grid for each draw.
        with self.narrate(
            "Two more words describe these groups. "
            "A parameter is a number that describes the population, such as the average sport hours across all "
            "twelve hundred students. "
            "There is exactly one value, and you do not know it. "
            "A statistic is a number computed from the sample, such as the average of your 50. "
            "You know it exactly, because you computed it. "
            "But draw a different 50, and the statistic changes, while the parameter stays where it was. "
            "The whole of statistics is using a statistic you know to say something about a parameter you do not."
        ) as t:
            self.play(FadeIn(grid), run_time=0.8)
            t.wait_until("A parameter is")
            self.play(FadeIn(par, shift=UP * 0.1), Write(mu), run_time=1.0)
            t.wait_until("A statistic is")
            self.play(FadeIn(stat, shift=UP * 0.1), run_time=0.8)
            lit = VGroup(*[grid[i] for i in draws[0]])
            self.play(*[d.animate.set_color(self.color).scale(1.7) for d in lit], Write(xbars[0]), run_time=1.0)
            t.wait_until("But draw a different")
            current = xbars[0]
            for k in (1, 2):
                new = VGroup(*[grid[i] for i in draws[k]])
                self.play(*[d.animate.set_color(th.INK_4).scale(1 / 1.7) for d in lit], run_time=0.4)
                self.play(*[d.animate.set_color(self.color).scale(1.7) for d in new], Transform(current, xbars[k]),
                          run_time=0.8)
                lit = new
            t.wait_until("The whole of statistics")
            self.play(Indicate(mu, color=th.INK, scale_factor=1.15), run_time=1.0)

    def random_sample(self):
        self.slide("random-sample", "Random selection makes the error predictable", book_section="s-the-idea")
        top = kit.axes([0, 16, 2], [0, 0.17, 0.05], width=11.5, height=1.6, show_y_axis=False,
                       x_numbers=[0, 2, 4, 6, 8, 10, 12, 14, 16])
        bottom = kit.axes([0, 16, 2], [0, 1.3, 0.2], width=11.5, height=2.0, show_y_axis=False,
                          x_numbers=[0, 2, 4, 6, 8, 10, 12, 14, 16])
        group = VGroup(top, bottom).arrange(DOWN, buff=0.8)
        self.place(group)
        group.shift(DOWN * 0.15)
        edges = np.arange(0, 16.01, 1.0)
        counts, _ = np.histogram(np.clip(self.pop, 0, 15.99), bins=edges)
        pop_bars = kit.bars(top, edges, counts / (N_POP * 1.0), color=self.colors[1], fill_opacity=0.25)
        top_name = kit.label("Sport hours of the 1,200 students", size=th.SIZE_LABEL, color=self.colors[1])
        top_name.next_to(top, UP, buff=0.05).align_to(top, LEFT)
        bottom_name = kit.prose(r"Averages of random samples of 50: $\bar x$", size=th.SIZE_LABEL,
                                color=self.color, width=None)
        bottom_name.next_to(bottom, UP, buff=0.05).align_to(bottom, LEFT)
        mu = self.pop.mean()
        mu_line = kit.vline(bottom, mu, 1.25, color=th.INK_3)
        mu_tag = kit.math_label(r"\mu", size=th.SIZE_LABEL, color=th.INK_2).next_to(mu_line.get_top(), RIGHT,
                                                                                    buff=0.12)
        pop = self.pop
        demo = kit.RepeatedSampling(
            self, top, bottom, kit.rng(212),
            draw=lambda r: pop[r.choice(N_POP, 50, replace=False)],
            statistic=np.mean,
            bin_width=0.25,
            color=self.color,
            sample_color=self.colors[1],
        )
        with self.narrate(
            "Pick your 50 by a genuine chance mechanism, such as drawing 50 names from a hat holding all "
            "twelve hundred. "
            "That is a random sample: every student has the same chance of being picked. "
            "Here is one random sample, and its average. "
            "Here is another, and another. "
            "You do not know whether your particular 50 happen to be sporty. "
            "But repeat the draw thousands of times, and the averages pile up close to the true average, μ. "
            "Random selection makes the error predictable: you can work out how often a random 50 lands far "
            "from the truth."
        ) as t:
            self.play(Create(top), FadeIn(pop_bars), FadeIn(top_name), run_time=1.0)
            self.play(Create(bottom), FadeIn(bottom_name), run_time=0.8)
            t.wait_until("Here is one random")
            demo.one(run_time=2.4)
            t.wait_until("Here is another")
            for _ in range(4):
                demo.one(run_time=0.9)
            t.wait_until("But repeat the draw")
            demo.many(3000, edges=np.arange(3.5, 8.51, 0.25), run_time=2.0)
            self.play(Create(mu_line), FadeIn(mu_tag), run_time=0.8)

    def two_errors(self):
        self.slide("two-errors", "Two ways a sample goes wrong", book_section="s-the-idea")
        pop = self.pop
        r = kit.rng(103)
        w = pop ** 2
        frame = r.choice(N_POP, 600, replace=False, p=w / w.sum())
        r = kit.rng(104)
        k = 40
        sets = {
            ("hat", 50): [pop[r.choice(N_POP, 50, replace=False)].mean() for _ in range(k)],
            ("hat", 500): [pop[r.choice(N_POP, 500, replace=False)].mean() for _ in range(k)],
            ("field", 50): [pop[r.choice(frame, 50, replace=False)].mean() for _ in range(k)],
            ("field", 500): [pop[r.choice(frame, 500, replace=False)].mean() for _ in range(k)],
        }
        heights = kit.rng(105).uniform(0.15, 0.85, k)
        ax_hat = kit.axes([2, 10, 1], [0, 1, 0.5], width=8.4, height=1.2, show_y_axis=False)
        ax_field = kit.axes([2, 10, 1], [0, 1, 0.5], width=8.4, height=1.2, show_y_axis=False,
                            x_numbers=[2, 3, 4, 5, 6, 7, 8, 9, 10])
        axes_col = VGroup(ax_hat, ax_field).arrange(DOWN, buff=0.7)
        ax_hat.shift(RIGHT * (ax_field.c2p(2, 0)[0] - ax_hat.c2p(2, 0)[0]))
        l_hat = kit.prose(r"\textbf{Names from a hat}", size=th.SIZE_SMALL, color=self.color, width=None)
        l_field = kit.prose(r"\textbf{Outside the sports field}", size=th.SIZE_SMALL, color=th.BAD, width=None)
        units = kit.label("average sport hours", size=th.SIZE_LABEL, color=th.INK_3)
        plot = VGroup(axes_col)
        notes = VGroup(
            kit.prose(r"\textbf{Sampling error}: the luck of the draw. It shrinks as the sample grows.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.2),
            kit.prose(r"\textbf{Bias}: a tilt in how you chose. More data does not remove it.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.2),
        )
        row = VGroup(plot, notes).arrange(RIGHT, buff=0.5)
        self.place(row)
        l_hat.next_to(ax_hat, UP, buff=0.08).align_to(ax_hat, LEFT)
        l_field.next_to(ax_field, UP, buff=0.08).align_to(ax_field, LEFT)
        notes[0].move_to([notes[0].get_center()[0], ax_hat.get_center()[1], 0])
        notes[1].move_to([notes[1].get_center()[0], ax_field.get_center()[1], 0])
        left = notes.get_left()[0]
        for note in notes:
            note.shift(RIGHT * (left - note.get_left()[0]))
        mu = pop.mean()
        mu_line = DashedLine(ax_field.c2p(mu, 0), ax_hat.c2p(mu, 1.05), color=th.INK_3,
                             stroke_width=th.STROKE_AXIS)
        mu_tag = kit.math_label(r"\mu", size=th.SIZE_LABEL, color=th.INK_2).next_to(mu_line, UP, buff=0.06)
        units.next_to(ax_field, DOWN, buff=0.45).align_to(ax_field, RIGHT)
        n_tag = [kit.math_label(rf"n = {n}", size=th.SIZE_LABEL, color=th.INK_2) for n in (50, 500)]
        for tag in n_tag:
            tag.next_to(ax_hat, UP, buff=0.08).align_to(ax_hat, RIGHT)

        def dots(ax, values, color):
            return VGroup(*[Dot(ax.c2p(v, h), radius=0.06, color=color, fill_opacity=0.8, stroke_width=0)
                            for v, h in zip(values, heights)])

        hat50, hat500 = dots(ax_hat, sets[("hat", 50)], self.color), dots(ax_hat, sets[("hat", 500)], self.color)
        f50, f500 = dots(ax_field, sets[("field", 50)], th.BAD), dots(ax_field, sets[("field", 500)], th.BAD)
        with self.narrate(
            "Your estimate misses the parameter for two different reasons. "
            "Each dot here is the average from one sample of 50. "
            "The first reason is sampling error, the ordinary luck of the draw. "
            "Random samples scatter around the truth, and never land exactly on it. "
            "The second reason is bias, a systematic tilt in how you chose the sample. "
            "Collect your 50 by standing outside the sports field at four in the afternoon, and your sample "
            "leans sporty. "
            "Now take samples of 500 instead. "
            "The random averages close in on the truth. "
            "The sports-field averages close in too, but on the wrong value. "
            "Bias is the dangerous one, because more data hides it: it looks like a confident answer."
        ) as t:
            self.play(Create(ax_hat), Create(ax_field), FadeIn(l_hat), FadeIn(l_field), FadeIn(units),
                      Create(mu_line), FadeIn(mu_tag), FadeIn(n_tag[0]), run_time=1.2)
            t.wait_until("The first reason")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in hat50], lag_ratio=0.05), run_time=1.6)
            self.play(FadeIn(notes[0]), run_time=0.6)
            t.wait_until("Collect your 50")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in f50], lag_ratio=0.05), run_time=1.6)
            self.play(FadeIn(notes[1]), run_time=0.6)
            t.wait_until("Now take samples of 500")
            self.play(Transform(n_tag[0], n_tag[1]), run_time=0.6)
            t.wait_until("The random averages")
            self.play(Transform(hat50, hat500), run_time=1.6)
            t.wait_until("The sports-field averages")
            self.play(Transform(f50, f500), run_time=1.6)

    def formulas(self):
        self.slide("formulas", "Parameters, and the statistics that estimate them",
                   book_section="s-the-formulas-you-need")
        head = [kit.label("The population", size=th.SIZE_LABEL + 2, color=th.INK_3, weight=SEMIBOLD),
                kit.label("The sample", size=th.SIZE_LABEL + 2, color=self.color, weight=SEMIBOLD)]
        sizes = [kit.prose(r"$N$ values, $x_1,\dots,x_N$", size=th.SIZE_SMALL, width=None),
                 kit.prose(r"$n$ values you measured", size=th.SIZE_SMALL, width=None)]
        means = [kit.formula(r"\mu = \frac{1}{N}\sum_{i=1}^{N} x_i"),
                 kit.formula(r"\bar x = \frac{1}{n}\sum_{i=1}^{n} x_i", color=self.color)]
        prop_note = kit.prose(r"A yes-or-no question, with $x$ yes answers:", size=th.SIZE_SMALL,
                              color=th.INK_3, width=None)
        prop = kit.formula(r"\hat p = \frac{x}{n}", color=self.color)
        left = VGroup(head[0], sizes[0], means[0]).arrange(DOWN, buff=0.35)
        right = VGroup(head[1], sizes[1], means[1]).arrange(DOWN, buff=0.35)
        cols = VGroup(left, right).arrange(RIGHT, buff=2.4, aligned_edge=UP)
        arrow = Arrow(means[1].get_left(), means[0].get_right(), buff=0.25, color=th.INK_4,
                      stroke_width=3, max_tip_length_to_length_ratio=0.12)
        est = kit.label("estimates", size=th.SIZE_LABEL, color=th.INK_3).next_to(arrow, UP, buff=0.1)
        prop_row = VGroup(prop_note, prop).arrange(RIGHT, buff=0.4)
        col = VGroup(VGroup(cols, arrow, est), prop_row).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Now the symbols. "
            "Write capital N for the size of the population and small n for the size of the sample. "
            "The population mean, μ, adds up all N values and divides by N. It is a parameter. "
            "The sample mean, x̄, does the same with the n values you measured. It is a statistic, and it "
            "estimates μ. "
            "For a yes-or-no question, count the yes answers, x, and divide by n. "
            "That gives the sample proportion, written p hat."
        ) as t:
            self.play(FadeIn(head[0]), FadeIn(head[1]), run_time=0.6)
            t.wait_until("Write capital N")
            self.play(FadeIn(sizes[0]), FadeIn(sizes[1]), run_time=0.8)
            t.wait_until("The population mean")
            self.play(Write(means[0]), run_time=1.2)
            t.wait_until("The sample mean")
            self.play(Write(means[1]), run_time=1.2)
            self.play(GrowArrow(arrow), FadeIn(est), run_time=0.8)
            t.wait_until("For a yes-or-no")
            self.play(FadeIn(prop_note), run_time=0.6)
            t.wait_until("That gives")
            self.play(Write(prop), run_time=1.0)

    def standard_error(self):
        self.slide("standard-error", "Four times the sample, half the error", book_section="s-the-formulas-you-need")
        f = kit.formula(r"\operatorname{SE}(\bar x) = \frac{\sigma}{\sqrt{n}}")
        f_note = kit.prose(r"How much $\bar x$ moves from sample to sample. $\sigma$ is the population's "
                           r"standard deviation, usually estimated.", size=th.SIZE_SMALL, color=th.INK_3,
                           width=4.4)
        ax = kit.axes([0, 400, 50], [0, 0.9, 0.2], width=7.2, height=3.6, x_numbers=[0, 100, 200, 300, 400],
                      x_label="n", y_label=r"\operatorname{SE}")
        for v in (0.2, 0.4, 0.6, 0.8):
            ax.add(kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(0, v), LEFT, buff=0.14))
        sigma = 2.8
        curve = ax.plot(lambda n: sigma / np.sqrt(n), x_range=[10, 400, 1], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        p50, p200 = ax.c2p(50, sigma / np.sqrt(50)), ax.c2p(200, sigma / np.sqrt(200))
        d50 = Dot(p50, radius=0.08, color=self.color)
        d200 = Dot(p200, radius=0.08, color=self.color)
        g50 = VGroup(DashedLine(ax.c2p(50, 0), p50, color=th.INK_4, stroke_width=2),
                     DashedLine(ax.c2p(0, sigma / np.sqrt(50)), p50, color=th.INK_4, stroke_width=2))
        g200 = VGroup(DashedLine(ax.c2p(200, 0), p200, color=th.INK_4, stroke_width=2),
                      DashedLine(ax.c2p(0, sigma / np.sqrt(200)), p200, color=th.INK_4, stroke_width=2))
        t50 = kit.math_label(r"n = 50:\ 0.40", size=th.SIZE_LABEL, color=self.color).next_to(p50, UR, buff=0.12)
        t200 = kit.math_label(r"n = 200:\ 0.20", size=th.SIZE_LABEL, color=self.color).next_to(p200, UP, buff=0.2)
        cap = kit.prose(r"With $\sigma = 2.8$ hours.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        plot = VGroup(ax, curve, g50, g200, d50, d200, t50, t200)
        cap.next_to(ax, UP, buff=0.1).align_to(ax, RIGHT)
        plot.add(cap)
        right = VGroup(f, f_note).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "How far does a sample average typically land from the truth? "
            "The standard error answers that. It is σ, the population's standard deviation, divided by the "
            "square root of n. "
            "In practice σ is a parameter too, so you usually estimate it from the sample. "
            "The curve shows the standard error for a spread of 2.8 hours. "
            "With 50 students, it is about 0.4 hours. "
            "With 200 students, four times as many, it is about 0.2. "
            "Four times the sample gives half the error, not a quarter of it. "
            "Precision improves with the square root of effort."
        ) as t:
            t.wait_until("The standard error answers")
            self.play(Write(f), run_time=1.2)
            t.wait_until("In practice σ")
            self.play(FadeIn(f_note), run_time=0.8)
            t.wait_until("The curve shows")
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            self.play(Create(curve), run_time=1.4)
            t.wait_until("With 50 students")
            self.play(Create(g50), FadeIn(d50, scale=0.5), FadeIn(t50), run_time=1.0)
            t.wait_until("With 200 students")
            self.play(Create(g200), FadeIn(d200, scale=0.5), FadeIn(t200), run_time=1.0)
            t.wait_until("Four times the sample")
            self.play(Circumscribe(f, color=self.color, buff=0.12), run_time=1.2)

    def worked_example(self):
        self.slide("worked-example", "How precise is 6.2 hours?", book_section="s-a-worked-example")
        given = kit.prose(r"50 students drawn at random from 1,200. Their hours sum to 310, with standard "
                          r"deviation $s = 2.8$.", size=th.SIZE_SMALL, color=th.INK_2, width=12.5)
        steps = kit.Derivation(
            [
                r"\bar x &= \frac{310}{50} = 6.2 \text{ hours}",
                r"\operatorname{SE}(\bar x) &\approx \frac{s}{\sqrt{50}} = \frac{2.8}{7.07} = 0.40 \text{ hours}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        line = NumberLine(x_range=[5, 7.5, 0.5], length=5.2, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False)
        nums = VGroup(*[kit.math_label(f"{v:g}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, 0.16)
                        for v in (5, 5.5, 6, 6.5, 7, 7.5)])
        est = Dot(line.n2p(6.2), radius=0.1, color=self.color)
        band = Line(line.n2p(5.8), line.n2p(6.6), color=self.color, stroke_width=10).set_opacity(0.35)
        band.shift(UP * 0.35)
        caps = VGroup(Line(UP * 0.14, DOWN * 0.14, color=self.color, stroke_width=3).move_to(band.get_start()),
                      Line(UP * 0.14, DOWN * 0.14, color=self.color, stroke_width=3).move_to(band.get_end()))
        band_tag = kit.prose(r"$6.2 \pm 0.4$: a typical miss", size=th.SIZE_LABEL, color=self.color, width=None)
        band_tag.next_to(band, UP, buff=0.18)
        scale = VGroup(line, nums, est, band, caps, band_tag)
        read = kit.prose(r"Defensible: ``near 6.2, give or take under an hour.'' Not defensible: ``exactly 6.2.''",
                         size=th.SIZE_SMALL, color=th.INK_3, width=5.6)
        right = VGroup(scale, read).arrange(DOWN, buff=0.6)
        row = VGroup(steps, right).arrange(RIGHT, buff=0.8)
        col = VGroup(given, row).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Here is the worked example. You draw 50 students at random. "
            "Their hours sum to 310, with a standard deviation of 2.8. "
            "Step one: the sample mean is 310 over 50, which is 6.2 hours. "
            "Step two: you do not know σ, so use the sample's standard deviation in its place. "
            "The standard error is 2.8 over root 50, about 0.4 hours. "
            "Step three: a typical sample of this size lands about 0.4 hours from the truth. "
            "So near 6.2, give or take under an hour, is a defensible claim. "
            "Exactly 6.2 is not."
        ) as t:
            self.play(FadeIn(given), run_time=0.8)
            t.wait_until("Step one")
            self.play(steps.show(0), run_time=1.0)
            self.play(Create(line), FadeIn(nums), FadeIn(est, scale=0.5), run_time=0.8)
            t.wait_until("The standard error is")
            self.play(steps.show(1), run_time=1.0)
            t.wait_until("Step three")
            self.play(GrowFromCenter(band), FadeIn(caps), FadeIn(band_tag), run_time=1.0)
            t.wait_until("So near 6.2")
            self.play(FadeIn(read), run_time=0.8)

    def halve_the_error(self):
        self.slide("halve-the-error", "Half the error costs four times the sample",
                   book_section="s-a-worked-example")
        steps = kit.Derivation(
            [
                r"\frac{2.8}{\sqrt{n}} &= 0.2",
                r"\sqrt{n} &= 14",
                r"n &= 196",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        small = dot_grid(10, 5, 0.2, 0.06, self.color)
        big = dot_grid(14, 14, 0.2, 0.06, self.color)
        l_small = kit.math_label(r"n = 50", size=th.SIZE_LABEL, color=th.INK_2)
        l_big = kit.math_label(r"n = 196", size=th.SIZE_LABEL, color=th.INK_2)
        s_small = kit.math_label(r"\operatorname{SE} \approx 0.4", size=th.SIZE_LABEL, color=self.color)
        s_big = kit.math_label(r"\operatorname{SE} = 0.2", size=th.SIZE_LABEL, color=self.color)
        c_small = VGroup(l_small, small, s_small).arrange(DOWN, buff=0.25)
        c_big = VGroup(l_big, big, s_big).arrange(DOWN, buff=0.25)
        grids = VGroup(c_small, c_big).arrange(RIGHT, buff=0.9, aligned_edge=DOWN)
        row = VGroup(steps, grids).arrange(RIGHT, buff=1.2)
        self.place(row)
        with self.narrate(
            "Step four. Suppose the principal wants the error down to 0.2 hours, half of what you have. "
            "Set 2.8 over root n equal to 0.2. "
            "Then root n is 14, and n is 196. "
            "That is four times the sample, for half the error, exactly as the square root predicts. "
            "So the answer for the principal: students average about 6.2 hours of sport a week, and asking 50 of "
            "them pins that down to within roughly half an hour."
        ) as t:
            self.play(FadeIn(c_small), run_time=0.8)
            t.wait_until("Set 2.8")
            self.play(steps.show(0), run_time=1.0)
            t.wait_until("Then root n")
            self.play(steps.show(1), run_time=0.8)
            self.play(steps.show(2), run_time=0.8)
            t.wait_until("That is four times")
            self.play(FadeIn(l_big), LaggedStart(*[FadeIn(d, scale=0.5) for d in big], lag_ratio=0.01),
                      run_time=1.6)
            self.play(FadeIn(s_big), run_time=0.6)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Calling a large sample a good sample. Size fixes sampling error, not bias.",
                r"Confusing $s$ with the standard error. $s$ is the spread of students; $s/\sqrt{n}$ is the "
                r"spread of the average.",
                r"Treating the statistic as the parameter. Write $\bar x = 6.2$, not $\mu = 6.2$.",
                r"Sampling from the wrong population. Define the population before you draw.",
                r"Forgetting the people who did not answer. Non-response is a form of bias.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.34,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is calling a large sample a good sample: a self-selected poll with a hundred thousand "
            "replies is weaker evidence than a random sample of a thousand. "
            "The second is confusing the standard deviation, the spread of the students, with the standard "
            "error, the spread of the average. "
            "The third is writing μ equals 6.2, which claims you measured every student. "
            "The fourth is sampling from the wrong population. "
            "And the fifth is forgetting the people who did not answer: if only 38 of 50 reply, your sample is "
            "those 38."
        ) as t:
            for i, cue in enumerate(["The first is", "The second is", "The third is", "The fourth is",
                                     "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
