"""Chapter 13, school tier: estimators, unbiasedness, precision, and the method of moments.

Teaches from content/chapters/13-what-makes-an-estimator-good/school.md.
Numbers (checked with numpy):

- Illustration population for commute times: normal, mean 32 minutes, sd 8
  (an illustration; the tier names no population). Surveys of n = 40.
- One survey (kit.rng(1303), rounded to whole minutes, clipped to 5..60):
  mean 30.5, median 30.0. The next two surveys from the same generator:
  means 32.225 and 33.25 (shown as 32.2 and 33.3), medians 31.5 and 32.5.
- 5000 surveys (kit.rng(1301)): means average 32.01 with sd 1.25
  (theory 8/sqrt 40 = 1.26); medians average 32.02 with sd 1.54 (large-n
  theory 1.26 sqrt(pi/2) = 1.59). Both centred on 32.
- Long commutes (kit.rng(1302)): each student independently has a 5% chance
  of a 120 to 180 minute commute. Over 5000 surveys the mean has sd 4.22,
  the median sd 1.62.
- Median illustration: 41, 18, 33, 27, 52, 30, 24 sorts to 18, 24, 27, 30,
  33, 41, 52; median x_(4) = 30; mean 225/7 = 32.14.
- Worked example: 2.1 + 3.4 + 1.2 + 4.5 + 2.8 + 1.9 + 3.0 + 2.1 = 21.0;
  x-bar = 21.0/8 = 2.625; lambda-hat = 1/2.625 = 0.381.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

MU, SIGMA, N = 32, 8, 40


def survey(r):
    return np.clip(r.normal(MU, SIGMA, N), 5, 60).round()


def one_decimal(v: float) -> str:
    return f"{np.floor(v * 10 + 0.5) / 10:.1f}"


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "What makes an estimator good. "
                "You have several recipes for guessing a parameter. Which do you use?"
            )
        )
        self.two_answers()
        self.recipe()
        self.aimed()
        self.steady_but_wrong()
        self.wander()
        self.extremes()
        self.formulas()
        self.moments()
        self.worked_example()
        self.mistakes()
        self.closing_slide(
            [
                r"An estimator is a recipe; an estimate is the number it gives.",
                r"Unbiased: right on average over repeated samples.",
                r"Precise: estimates cluster tightly. You need both.",
                r"Method of moments: solve $\bar x = g(\hat\theta)$.",
            ],
            narration=(
                "Here is what to keep. An estimator is a recipe, and an estimate is the number it gives on "
                "one sample. "
                "An unbiased recipe is right on average across repeated samples. "
                "A precise recipe gives estimates that cluster tightly, and you want both. "
                "Which recipe wins can depend on the population's shape. "
                "And when no recipe is obvious, the method of moments builds one. "
                "The next chapter meets a single principle that produces an estimator for almost any model."
            ),
            stepping_up=(
                "The undergraduate lecture puts numbers on bias and variance, and combines them into the mean "
                "squared error."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def _dotplot(self, values, color, width=10.0, height=2.6):
        ax = kit.axes([4, 60, 2], [0, 1, 1], width=width, height=height, show_y_axis=False,
                      x_numbers=[10, 20, 30, 40, 50])
        dots = kit.stacked_dots(ax, values, bin_width=1, color=color, radius=0.07, gap=0.02)
        return ax, dots

    def two_answers(self):
        self.slide("two-answers", "Same forty students, two answers", book_section="s-the-idea")
        sample = survey(kit.rng(1303))
        ax, dots = self._dotplot(sample, self.colors[1])
        xlab = kit.label("commute time (minutes)", size=th.SIZE_LABEL, color=th.INK_3)
        xlab.next_to(ax, DOWN, buff=0.55).align_to(ax, RIGHT)
        plot = VGroup(ax, dots, xlab)
        self.place(plot)
        plot.shift(DOWN * 0.15)
        mean, med = float(sample.mean()), float(np.median(sample))
        top_y = ax.c2p(0, 0)[1] + 2.2
        m_line = Line(ax.c2p(mean, 0), [ax.c2p(mean, 0)[0], top_y, 0], color=self.color, stroke_width=4)
        d_line = Line(ax.c2p(med, 0), [ax.c2p(med, 0)[0], top_y, 0], color=th.TEAL, stroke_width=4)
        m_tag = kit.prose(rf"Priya, mean: {mean:.1f}", size=th.SIZE_SMALL, color=self.color, width=None)
        m_tag.next_to(m_line, UP, buff=0.1).shift(RIGHT * 1.4)
        d_tag = kit.prose(rf"Rohan, median: {med:.1f}", size=th.SIZE_SMALL, color=th.TEAL, width=None)
        d_tag.next_to(d_line, UP, buff=0.1).shift(LEFT * 1.6)
        if d_tag.get_right()[0] > m_tag.get_left()[0] - 0.2:
            d_tag.shift(LEFT * (d_tag.get_right()[0] - m_tag.get_left()[0] + 0.2))
        with self.narrate(
            "Your class wants the average daily commute time for everyone in your school. "
            "Priya surveys forty students and reports their average. "
            "Rohan takes the same forty answers, lines them up, and reports the middle value. "
            "Here, Priya says 30.5 minutes and Rohan says 30. "
            "Both are honest guesses at the same target, from the same data, and they disagree. "
            "This lecture is about which number deserves more trust, and how to measure that trust."
        ) as t:
            t.wait_until("Priya surveys")
            self.play(Create(ax), FadeIn(xlab), LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.03),
                      run_time=1.6)
            self.play(Create(m_line), FadeIn(m_tag), run_time=0.7)
            t.wait_until("Rohan takes")
            self.play(Create(d_line), FadeIn(d_tag), run_time=0.7)

    def recipe(self):
        self.slide("recipe-and-number", "The recipe and the number", book_section="s-the-idea")
        r = kit.rng(1303)
        samples = [survey(r) for _ in range(3)]
        ax = kit.axes([4, 60, 2], [0, 1, 1], width=7.6, height=2.6, show_y_axis=False, x_numbers=[10, 20, 30, 40, 50])
        rows = [[f"Survey {i + 1}", f"${one_decimal(s.mean())}$"] for i, s in enumerate(samples)]
        tab = kit.table(rows, header=["", r"mean $\bar x$"], align=["l", "r"], size=th.SIZE_SMALL)
        defs = VGroup(
            kit.prose(r"\textbf{Estimator}: the recipe, ``average the sample''.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"\textbf{Estimate}: the number the recipe gives on one sample.", size=th.SIZE_SMALL,
                      width=5.2),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        right = VGroup(defs, tab).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(ax, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Two words matter here. "
            "An estimator is the recipe, such as average the sample. "
            "An estimate is the number that recipe produces from one particular sample. "
            "Follow the same recipe on a different forty students, and you get a different estimate. "
            "And another forty give another number again. "
            "That is why the last two chapters treated a statistic as something that varies from sample to "
            "sample."
        ) as t:
            t.wait_until("An estimator is")
            self.play(FadeIn(defs[0]), Create(ax), run_time=0.8)
            t.wait_until("An estimate is")
            self.play(FadeIn(defs[1]), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            cues = ["An estimate is", "Follow the same", "And another forty"]
            current = None
            for i, s in enumerate(samples):
                if i:
                    t.wait_until(cues[i])
                dots = kit.stacked_dots(ax, s, bin_width=1, color=self.colors[1], radius=0.06, gap=0.02)
                mark = Line(ax.c2p(s.mean(), 0), ax.c2p(s.mean(), 0) + UP * 2.0, color=self.color, stroke_width=4)
                group = VGroup(dots, mark)
                if current is None:
                    self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.02), run_time=1.0)
                    self.play(Create(mark), FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
                else:
                    self.play(FadeOut(current), run_time=0.3)
                    self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.02), run_time=0.9)
                    self.play(Create(mark), FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.6)
                current = group

    def aimed(self):
        self.slide("aimed", "Is the recipe aimed at the right target?", book_section="s-the-idea")
        top = kit.axes([12, 52, 4], [0, 0.06, 0.02], width=11.5, height=1.5, show_y_axis=False,
                       x_numbers=[12, 20, 28, 32, 36, 44, 52])
        bottom = kit.axes([12, 52, 4], [0, 0.34, 0.1], width=11.5, height=2.1, show_y_axis=False,
                          x_numbers=[12, 20, 28, 32, 36, 44, 52])
        n1 = kit.label("All students: commute times centred on 32 minutes", size=th.SIZE_LABEL, color=self.colors[1])
        n2 = kit.prose(r"Priya's means and Rohan's medians, from many surveys of $40$", size=th.SIZE_LABEL,
                       color=self.color, width=None)
        p1 = VGroup(n1, top).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        p2 = VGroup(n2, bottom).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        group = VGroup(p1, p2).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(group)
        pop = kit.density(top, lambda x: stats.norm.pdf(x, MU, SIGMA), color=self.colors[1])
        demo = kit.RepeatedSampling(self, top, bottom, kit.rng(1304), draw=lambda g: g.normal(MU, SIGMA, N),
                                    statistic=np.mean, bin_width=0.5, color=self.color, sample_color=self.colors[1])
        r = kit.rng(1301)
        x = r.normal(MU, SIGMA, (5000, N))
        med = np.median(x, axis=1)
        edges = np.arange(26, 38.01, 0.5)
        counts, _ = np.histogram(med, bins=edges)
        med_bars = kit.bars(bottom, edges, counts / (len(med) * 0.5), color=th.TEAL, fill_opacity=0.0, stroke=2.5)
        centre = kit.vline(bottom, MU, 0.34, color=th.INK_3)
        key = kit.legend([("\\text{means}", self.color), ("\\text{medians}", th.TEAL)])
        key.move_to(bottom.c2p(46, 0.22))
        with self.narrate(
            "Imagine repeating Priya's survey thousands of times, each with a fresh forty students. "
            "Each survey gives an average. "
            "Some land above the true average, some below, from the luck of who got picked. "
            "Pile them up, and the averages centre on the truth. "
            "Overs and unders cancel exactly, so the recipe is called unbiased. "
            "For a population spread symmetrically like this one, Rohan's medians centre on the truth too. "
            "Neither recipe has a systematic tilt."
        ) as t:
            self.play(Create(top), FadeIn(pop), FadeIn(n1), Create(bottom), FadeIn(n2), run_time=1.2)
            t.wait_until("Each survey gives")
            demo.one(run_time=1.8)
            t.wait_until("Some land above")
            for _ in range(4):
                demo.one(run_time=0.8)
            t.wait_until("Pile them up")
            demo.many(5000, edges=edges, run_time=1.8)
            self.play(Create(centre), run_time=0.6)
            t.wait_until("For a population")
            self.play(LaggedStart(*[Create(b) for b in med_bars], lag_ratio=0.03), FadeIn(key), run_time=1.4)

    def steady_but_wrong(self):
        self.slide("steady-but-wrong", "Steady is not the same as accurate", book_section="s-the-idea")
        ax = kit.axes([24, 40, 2], [0, 1.1, 0.25], width=9.0, height=3.4, show_y_axis=False,
                      x_numbers=[24, 26, 28, 30, 32, 34, 36, 38, 40])
        r = kit.rng(1301)
        means = r.normal(MU, SIGMA, (5000, N)).mean(axis=1)
        edges = np.arange(26, 38.01, 0.5)
        counts, _ = np.histogram(means, bins=edges)
        hist = kit.bars(ax, edges, counts / (len(means) * 0.5), color=self.color, fill_opacity=0.3)
        spike = Rectangle(width=0.12, height=ax.c2p(0, 1.0)[1] - ax.c2p(0, 0)[1], fill_color=th.BAD,
                          fill_opacity=0.9, stroke_width=0)
        spike.move_to(ax.c2p(30, 0.5))
        truth = kit.vline(ax, MU, 1.05, color=th.INK_3)
        t_lab = kit.prose("true average, 32", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        t_lab.next_to(truth, UP, buff=0.08).shift(RIGHT * 0.9)
        s_lab = kit.prose(r"``always 30''", size=th.SIZE_SMALL, color=th.BAD, width=None)
        s_lab.next_to(spike, LEFT, buff=0.15).shift(UP * 1.0)
        m_lab = kit.prose("sample means", size=th.SIZE_LABEL, color=self.color, width=None)
        m_lab.move_to(ax.c2p(36.2, 0.22))
        plot = VGroup(ax, hist, spike, truth, t_lab, s_lab, m_lab)
        note = kit.prose(r"No scatter at all, but wrong by the same $2$ minutes every time, and more data never "
                         r"fixes it.", size=th.SIZE_SMALL, color=th.INK_2, width=11.0)
        col = VGroup(plot, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Unbiasedness alone does not settle the argument. "
            "Suppose a third analyst always reports 30 minutes, without looking at the survey. "
            "That guess never wobbles. "
            "It has no scatter whatsoever. "
            "But suppose the true average is 32. "
            "Then it misses by 2 minutes every time, in the same direction, and no extra data will correct it. "
            "Steadiness is not the same thing as accuracy."
        ) as t:
            self.play(Create(ax), FadeIn(hist), FadeIn(m_lab), run_time=1.0)
            t.wait_until("Suppose a third")
            self.play(GrowFromEdge(spike, DOWN), FadeIn(s_lab), run_time=0.8)
            t.wait_until("But suppose")
            self.play(Create(truth), FadeIn(t_lab), run_time=0.7)
            t.wait_until("Then it misses")
            self.play(FadeIn(note), run_time=0.7)

    def _two_hists(self, a, b, edges, labels, colors, x_range, ymax):
        panels = VGroup()
        for vals, lab, col in zip((a, b), labels, colors):
            ax = kit.axes(x_range, [0, ymax, ymax / 2], width=5.4, height=2.6, show_y_axis=False,
                          x_numbers=list(range(int(x_range[0]), int(x_range[1]) + 1, int(x_range[2]))))
            counts, _ = np.histogram(vals, bins=edges)
            hist = kit.bars(ax, edges, counts / (len(vals) * np.diff(edges)[0]), color=col, fill_opacity=0.3)
            sd = float(np.std(vals))
            m = float(np.mean(vals))
            y = ax.c2p(0, ymax * 0.92)[1]
            br = DoubleArrow([ax.c2p(m - sd, 0)[0], y, 0], [ax.c2p(m + sd, 0)[0], y, 0], buff=0, color=col,
                             stroke_width=3, tip_length=0.15)
            head = kit.prose(lab, size=th.SIZE_SMALL, color=col, width=None)
            sd_tag = kit.prose(rf"spread (sd) ${sd:.2f}$", size=th.SIZE_LABEL, color=col, width=None)
            sd_tag.next_to(br, UP, buff=0.08)
            panel = VGroup(head, VGroup(ax, hist, br, sd_tag)).arrange(DOWN, buff=0.2)
            panel.parts = (ax, hist, br, sd_tag, head)
            panels.add(panel)
        panels.arrange(RIGHT, buff=0.8, aligned_edge=UP)
        return panels

    def wander(self):
        self.slide("wander", "How much does the recipe wander?", book_section="s-the-idea")
        r = kit.rng(1301)
        x = r.normal(MU, SIGMA, (5000, N))
        panels = self._two_hists(x.mean(axis=1), np.median(x, axis=1), np.arange(26, 38.01, 0.5),
                                 ["Priya: sample means", "Rohan: sample medians"], [self.color, th.TEAL],
                                 [26, 38, 2], 0.42)
        note = kit.prose(r"Both centred on $32$. The means cluster more tightly: the mean is the more "
                         r"\textbf{precise} recipe here.", size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        col = VGroup(panels, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Being right on average is not the same as being close on any one survey. "
            "The remaining question is how far a typical estimate strays: a question about spread. "
            "Here are the same five thousand surveys, scored both ways. "
            "Priya's means stray by about 1.25 minutes. "
            "Rohan's medians stray by about 1.54. "
            "A recipe whose estimates cluster tightly is called precise, and for this population the mean wins."
        ) as t:
            t.wait_until("Here are the same")
            for p in panels:
                ax, hist, br, sd_tag, head = p.parts
                self.play(FadeIn(head), Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist],
                                                                lag_ratio=0.02), run_time=1.0)
            t.wait_until("Priya's means stray")
            self.play(GrowFromCenter(panels[0].parts[2]), FadeIn(panels[0].parts[3]), run_time=0.7)
            t.wait_until("Rohan's medians stray")
            self.play(GrowFromCenter(panels[1].parts[2]), FadeIn(panels[1].parts[3]), run_time=0.7)
            t.wait_until("A recipe whose")
            self.play(FadeIn(note), run_time=0.7)

    def extremes(self):
        self.slide("long-commutes", "A few long commutes change the winner", book_section="s-the-idea")
        r = kit.rng(1302)
        x = r.normal(MU, SIGMA, (5000, N))
        far = r.random((5000, N)) < 0.05
        x[far] = r.uniform(120, 180, far.sum())
        panels = self._two_hists(x.mean(axis=1), np.median(x, axis=1), np.arange(24, 54.01, 1.0),
                                 ["Sample means", "Sample medians"], [self.color, th.TEAL], [24, 54, 6], 0.3)
        setup = kit.prose(r"Now each student has a $5\%$ chance of a two- to three-hour commute.",
                          size=th.SIZE_SMALL, color=th.INK_2, width=None)
        note = kit.prose(r"One long value drags the mean; the median only asks which value is in the middle.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        col = VGroup(setup, panels, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "That is not a law of nature. "
            "Suppose a few students live far away and commute two or three hours. "
            "Every value pulls on the average with equal weight, so those few drag the mean a long way, "
            "and by different amounts from survey to survey. "
            "The means now stray by about 4.2 minutes. "
            "The median barely reacts, because it only cares which value sits in the middle. "
            "It strays by about 1.6. "
            "Which recipe wins depends on the population, and choosing is a trade-off you make on purpose."
        ) as t:
            t.wait_until("Suppose a few")
            self.play(FadeIn(setup), run_time=0.6)
            t.wait_until("Every value pulls")
            p = panels[0]
            ax, hist, br, sd_tag, head = p.parts
            self.play(FadeIn(head), Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.02),
                      run_time=1.2)
            t.wait_until("The means now")
            self.play(GrowFromCenter(br), FadeIn(sd_tag), run_time=0.7)
            t.wait_until("The median barely")
            ax, hist, br, sd_tag, head = panels[1].parts
            self.play(FadeIn(head), Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.02),
                      run_time=1.2)
            t.wait_until("It strays by")
            self.play(GrowFromCenter(br), FadeIn(sd_tag), run_time=0.7)
            t.wait_until("Which recipe wins")
            self.play(FadeIn(note), run_time=0.7)

    def formulas(self):
        self.slide("mean-and-median", "The two recipes, written down", book_section="s-the-formulas-you-need")
        f1 = kit.formula(r"\bar x = \frac{1}{n}\sum_{i=1}^{n} x_i", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\text{median} = \begin{cases} x_{((n+1)/2)} & n \text{ odd} \\[4pt] "
                         r"\dfrac{x_{(n/2)} + x_{(n/2+1)}}{2} & n \text{ even} \end{cases}", size=th.SIZE_MATH_SMALL)
        sub = kit.prose(r"$x_{(1)} \le x_{(2)} \le \dots \le x_{(n)}$: the values sorted.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=None)
        left = VGroup(f1, f2, sub).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        vals = [41, 18, 33, 27, 52, 30, 24]
        raw = VGroup(*[kit.math_label(str(v), size=th.SIZE_BODY, color=th.INK_2) for v in vals]).arrange(RIGHT, buff=0.45)
        srt = sorted(vals)
        sorted_row = VGroup(*[kit.math_label(str(v), size=th.SIZE_BODY, color=th.INK_2) for v in srt]).arrange(
            RIGHT, buff=0.45)
        h1 = kit.label("seven answers", size=th.SIZE_LABEL, color=th.INK_3)
        h2 = kit.label("sorted", size=th.SIZE_LABEL, color=th.INK_3)
        block = VGroup(h1, raw, h2, sorted_row).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        mid = sorted_row[3]
        ring = SurroundingRectangle(mid, color=th.TEAL, buff=0.12, corner_radius=0.08)
        mid_lab = kit.prose(r"$x_{(4)} = 30$", size=th.SIZE_SMALL, color=th.TEAL, width=None)
        mid_lab.next_to(ring, DOWN, buff=0.2)
        mean_lab = kit.prose(r"mean: $225/7 \approx 32.14$", size=th.SIZE_SMALL, color=self.color, width=None)
        mean_lab.next_to(mid_lab, DOWN, buff=0.25).align_to(block, LEFT)
        right = VGroup(block, ring, mid_lab, mean_lab)
        row = VGroup(left, right).arrange(RIGHT, buff=1.0)
        self.place(row)
        with self.narrate(
            "Here are the two recipes written down. "
            "The sample mean adds the n values and divides by n. "
            "For the median, sort the values from smallest to largest. "
            "With an odd number of values, the median is the middle one. "
            "With an even number, it is the average of the two in the middle. "
            "For these seven answers, the fourth sorted value, 30, is the median, while the mean is about 32.14."
        ) as t:
            t.wait_until("The sample mean")
            self.play(Write(f1), run_time=1.0)
            t.wait_until("For the median")
            self.play(FadeIn(h1), FadeIn(raw), run_time=0.6)
            self.play(FadeIn(h2), TransformFromCopy(raw, sorted_row, path_arc=0.3), FadeIn(sub), run_time=1.2)
            t.wait_until("With an odd number")
            self.play(Write(f2), Create(ring), run_time=1.2)
            t.wait_until("For these seven")
            self.play(FadeIn(mid_lab), FadeIn(mean_lab), run_time=0.8)

    def moments(self):
        self.slide("method-of-moments", "Building a recipe: the method of moments", book_section="s-the-formulas-you-need")
        steps = kit.bullets(
            [
                r"Find a fact linking the population mean to the parameter: $\mathbb{E}[X] = g(\theta)$.",
                r"Put the sample mean in its place: $\bar x = g(\hat\theta)$.",
                r"Solve for $\hat\theta$.",
            ],
            size=th.SIZE_SMALL,
            width=6.0,
            buff=0.35,
        )
        ex = kit.Derivation(
            [r"\mathbb{E}[X] &= \frac{1}{\lambda}", r"\bar x &= \frac{1}{\hat\lambda}",
             r"\hat\lambda &= \frac{1}{\bar x}"],
            size=th.SIZE_MATH_SMALL,
        )
        ex_head = kit.label("Exponential waiting times, rate λ", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        right = VGroup(ex_head, ex).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(steps, right).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "So far the recipes already existed. "
            "The method of moments builds one when nothing obvious is at hand. "
            "First, find a fact connecting the population's mean to the parameter you want. "
            "Second, put the sample mean in place of the population mean. "
            "Third, solve for the parameter. "
            "For waiting times between events that follow an exponential distribution with rate λ, "
            "the population mean is one over λ. "
            "Replace it by x̄ and solve: the estimate of λ is one over x̄."
        ) as t:
            for i, cue in enumerate(["First, find", "Second, put", "Third, solve"]):
                t.wait_until(cue)
                self.play(FadeIn(steps[i], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("For waiting times")
            self.play(FadeIn(ex_head), ex.show(0), run_time=1.0)
            t.wait_until("Replace it by")
            self.play(ex.show(1), run_time=0.8)
            self.play(ex.show(2), run_time=0.8)

    def worked_example(self):
        self.slide("worked-example", "How often does a bus break down?", book_section="s-a-worked-example")
        data = [2.1, 3.4, 1.2, 4.5, 2.8, 1.9, 3.0, 2.1]
        given = kit.prose(r"Distances between eight breakdowns, thousand km: "
                          r"$2.1,\ 3.4,\ 1.2,\ 4.5,\ 2.8,\ 1.9,\ 3.0,\ 2.1$", size=th.SIZE_SMALL, width=12.4)
        d = kit.Derivation(
            [
                r"\textstyle\sum x_i &= 21.0",
                r"\bar x &= \frac{21.0}{8} = 2.625",
                r"\hat\lambda &= \frac{1}{2.625} \approx 0.381",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        lam = 1 / np.mean(data)
        ax = kit.axes([0, 8, 1], [0, 0.42, 0.1], width=5.8, height=2.8, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8])
        fit = kit.density(ax, lambda x: lam * np.exp(-lam * x), x_range=[0, 8], color=self.color, fill_opacity=0.12)
        dots = kit.dots_on_axis(ax, data, color=self.colors[1], radius=0.08, y=0.015)
        bar = kit.vline(ax, float(np.mean(data)), 0.3, color=th.INK_3)
        bar_lab = kit.math_label(r"\bar x", size=th.SIZE_LABEL, color=th.INK_3).next_to(bar, UP, buff=0.08)
        fit_lab = kit.math_label(r"\text{fitted rate } 0.381", size=th.SIZE_LABEL, color=self.color)
        fit_lab.move_to(ax.c2p(5.6, 0.2))
        plot = VGroup(ax, fit, dots, bar, bar_lab, fit_lab)
        read = kit.prose(r"About $0.38$ breakdowns per thousand km: one every $2.6$ thousand km on average.",
                         size=th.SIZE_SMALL, color=self.color, width=12.4)
        row = VGroup(d, plot).arrange(RIGHT, buff=0.9)
        col = VGroup(given, row, read).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "A bus company assumes the distance between breakdowns follows an exponential distribution with "
            "rate λ, per thousand kilometres. "
            "A mechanic logs eight distances. "
            "Step one: they add up to 21.0. "
            "Step two: divide by 8, so x̄ is 2.625 thousand kilometres. "
            "Step three: the method of moments gives λ hat equal to one over 2.625, about 0.381. "
            "That is about 0.38 breakdowns per thousand kilometres, the same as one breakdown roughly every "
            "2.6 thousand kilometres."
        ) as t:
            t.wait_until("A mechanic logs")
            self.play(FadeIn(given), Create(ax), LaggedStart(*[FadeIn(p, scale=0.5) for p in dots], lag_ratio=0.1),
                      run_time=1.2)
            t.wait_until("Step one")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("Step two")
            self.play(d.show(1), Create(bar), FadeIn(bar_lab), run_time=0.9)
            t.wait_until("Step three")
            self.play(d.show(2), FadeIn(fit), FadeIn(fit_lab), run_time=1.1)
            t.wait_until("That is about")
            self.play(FadeIn(read), run_time=0.7)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Treating ``unbiased'' as ``always accurate''. One estimate can still land far away.",
                r"Picking the steadiest recipe without checking what it is aimed at.",
                r"Confusing the estimator, a recipe, with the estimate, a number.",
                r"Assuming the mean is always the right centre. With extreme values, a median or trimmed mean "
                r"can serve better.",
                r"Applying the method of moments to the wrong fact, such as a variance formula for the mean.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is treating unbiased as always accurate: a single estimate can still land far from the "
            "truth. "
            "The second is picking the steadiest recipe without checking what it is aimed at. "
            "The third is confusing the estimator, which is a recipe, with the estimate, which is a number. "
            "The fourth is assuming the mean is always the right centre. "
            "And the fifth is matching the wrong fact in the method of moments."
        ) as t:
            for i, cue in enumerate(["The first is", "The second is", "The third is", "The fourth is",
                                     "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
