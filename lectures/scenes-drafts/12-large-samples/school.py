"""Chapter 12, school tier: the law of large numbers and the central limit theorem.

Teaches from content/chapters/12-large-samples/school.md.
Numbers (checked with scipy):
- Worked example: SE = 30/sqrt(100) = 3; Z = (48 - 42)/3 = 2;
  P(Z > 2) = 0.0228.
- Binomial illustration (100 fair coin flips, P(X <= 45)): exact 0.184;
  normal with continuity correction Phi((45.5 - 50)/5) = 0.184; without the
  correction Phi(-1) = 0.159. np = n(1 - p) = 50.
- Running means (kit.rng(1203)): exponential population with mean 10 ends
  at 9.94 after 2000 draws; the Cauchy running mean is still jumping (1.43
  at n = 1500, -5.64 at n = 1600).
- Averages of an exponential population (mean 10, sd 10) have the exact
  Gamma(n, scale 10/n) law; the normal curve drawn is N(10, 100/n).
- "How large": skewness of a single observation is 1.15 for Gamma(3) and
  6.18 for lognormal(0, 1); the skewness of the mean is 0.21 for Gamma(3)
  at n = 30, 1.13 for the lognormal at n = 30, and 0.36 at n = 300. The
  slide shows 20000 simulated standardised means per panel.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Large samples. Why does nearly everything become normal when the sample is big enough?"
            )
        )
        self.battery()
        self.settle()
        self.bell_shape()
        self.growing_n()
        self.how_large()
        self.formulas()
        self.binomial()
        self.worked_example()
        self.mistakes()
        self.closing_slide(
            [
                r"Averages settle on $\mu$: the law of large numbers.",
                r"Averages take a bell shape: $\bar X \approx N(\mu, \sigma^2/n)$.",
                r"The more skewed the population, the larger $n$ must be.",
                r"For a binomial count, correct by $0.5$.",
            ],
            narration=(
                "Here is what to keep. Averages settle on the true mean μ as the sample grows: that is the law "
                "of large numbers. "
                "Averages also take a bell shape, centred on μ with standard error σ over root n: that is the "
                "central limit theorem. "
                "A more skewed population needs a larger sample before the bell shape is trustworthy. "
                "And when you approximate a binomial count, shift by a half. "
                "The next chapter uses this to ask which statistic to use as a guess at all."
            ),
            stepping_up=(
                "The undergraduate lecture defines two kinds of convergence, proves the law of large numbers, "
                "and derives the bell shape."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def battery(self):
        self.slide("battery", "A skewed population, a normal answer", book_section="s-the-idea")
        ax = kit.axes([0, 40, 5], [0, 0.1, 0.02], width=8.0, height=3.2, show_y_axis=False,
                      x_numbers=[0, 10, 20, 30, 40], x_label=r"\text{battery life (hours)}")
        pop = kit.density(ax, lambda x: stats.gamma.pdf(x, 3, scale=10 / 3) if x > 0 else 0.0,
                          x_range=[0.01, 40], color=self.colors[1])
        r = kit.rng(1201)
        sample = r.gamma(3, 10 / 3, 100)
        dots = kit.dots_on_axis(ax, sample, color=self.colors[1], radius=0.05, y=0.004, opacity=0.6)
        m = float(sample.mean())
        mark_line = kit.vline(ax, m, 0.09, color=self.color, dashed=False)
        tag = kit.math_label(r"\bar x", size=th.SIZE_LABEL, color=self.color).next_to(mark_line, UP, buff=0.08)
        pop_tag = kit.prose("every unit ever made", size=th.SIZE_LABEL, color=self.colors[1], width=None)
        pop_tag.move_to(ax.c2p(27, 0.05))
        plot = VGroup(ax, pop, dots, mark_line, tag, pop_tag)
        notes = kit.bullets(
            [
                r"Battery life is not bell-shaped.",
                r"A random sample of $100$ units gives one average, $\bar x$.",
                r"The advertised range still comes from the normal curve.",
            ],
            size=th.SIZE_SMALL,
            width=4.4,
        )
        row = VGroup(plot, notes).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A phone maker tests the battery life of a random sample of 100 phones before quoting a number in "
            "an advertisement. "
            "Across every unit ever made, battery life is not bell-shaped. "
            "Most batteries cluster near a typical life, and a long tail runs out to the right. "
            "The sample gives one average. "
            "The statistician still uses the normal curve to build the advertised range. "
            "This lecture is about why that is not a mistake."
        ) as t:
            t.wait_until("Across every unit")
            self.play(Create(ax), FadeIn(pop), FadeIn(pop_tag), FadeIn(notes[0]), run_time=1.2)
            t.wait_until("The sample gives")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.01), run_time=1.4)
            self.play(Create(mark_line), FadeIn(tag), FadeIn(notes[1]), run_time=0.8)
            t.wait_until("The statistician")
            self.play(FadeIn(notes[2]), run_time=0.7)

    def settle(self):
        self.slide("averages-settle", "Averages settle down", book_section="s-the-idea")
        N = 2000
        r = kit.rng(1203)
        e = r.exponential(10, N)
        c = r.standard_cauchy(N)
        k = np.arange(1, N + 1)
        me = np.cumsum(e) / k
        mc = np.clip(np.cumsum(c) / k, -7.9, 7.9)
        top = kit.axes([0, N, 250], [0, 20, 5], width=11.0, height=2.0, x_numbers=[0, 500, 1000, 1500, 2000],
                       y_numbers=[0, 10, 20])
        bottom = kit.axes([0, N, 250], [-8, 8, 4], width=11.0, height=2.0, x_numbers=[0, 500, 1000, 1500, 2000],
                          y_numbers=[-8, 0, 8], x_label=r"\text{observations so far}")
        # The bottom axes' numbers sit at y = -8; move the baseline to the middle visually by
        # drawing a zero line instead.
        group = VGroup(top, bottom).arrange(DOWN, buff=0.9)
        self.place(group)
        group.shift(RIGHT * 0.3 + DOWN * 0.1)
        mu_line = DashedLine(top.c2p(0, 10), top.c2p(N, 10), color=th.INK_4, stroke_width=2)
        zero_line = DashedLine(bottom.c2p(0, 0), bottom.c2p(N, 0), color=th.INK_4, stroke_width=2)
        path_e = VMobject(color=self.color, stroke_width=3).set_points_as_corners(
            [top.c2p(i, v) for i, v in zip(k, me)])
        path_c = VMobject(color=th.BAD, stroke_width=3).set_points_as_corners(
            [bottom.c2p(i, v) for i, v in zip(k, mc)])
        l1 = kit.prose(r"Skewed population with a finite average $\mu = 10$", size=th.SIZE_LABEL,
                       color=self.color, width=None)
        l1.next_to(top, UP, buff=0.12).align_to(top, LEFT)
        l2 = kit.prose(r"Cauchy population: no finite average", size=th.SIZE_LABEL, color=th.BAD, width=None)
        l2.next_to(bottom, UP, buff=0.12).align_to(bottom, LEFT)
        mu_tag = kit.math_label(r"\mu", size=th.SIZE_LABEL, color=th.INK_3).next_to(mu_line, RIGHT, buff=0.1)
        with self.narrate(
            "The first fact is the law of large numbers: averages settle down. "
            "Draw observations one at a time from a skewed population whose true average is 10, "
            "and plot the average so far. "
            "At first it wanders. "
            "Then, as the observations pile up, it settles onto 10 and stays there. "
            "This holds for any population with a genuine, finite average, whatever its shape. "
            "The Cauchy distribution is the exception. "
            "It has no finite average to settle towards, and its running average keeps jumping, "
            "however many observations you add."
        ) as t:
            self.play(Create(top), FadeIn(l1), Create(mu_line), FadeIn(mu_tag), run_time=1.0)
            t.wait_until("At first it wanders")
            self.play(Create(path_e), run_time=t.until("This holds for any") + 0.2, rate_func=linear)
            t.wait_until("The Cauchy distribution")
            self.play(Create(bottom), FadeIn(l2), Create(zero_line), run_time=0.8)
            self.play(Create(path_c), run_time=max(t.remaining - 0.4, 2.0), rate_func=linear)

    def bell_shape(self):
        self.slide("bell-shape", "Averages take a bell shape", book_section="s-the-idea")
        shape, scale = 2, 5  # mean 10, sd sqrt(50)
        n = 30
        se = np.sqrt(shape) * scale / np.sqrt(n)
        top = kit.axes([0, 40, 5], [0, 0.08, 0.02], width=11.5, height=1.7, show_y_axis=False,
                       x_numbers=[0, 10, 20, 30, 40])
        bottom = kit.axes([0, 40, 5], [0, 0.34, 0.1], width=11.5, height=2.0, show_y_axis=False,
                          x_numbers=[0, 10, 20, 30, 40])
        group = VGroup(top, bottom).arrange(DOWN, buff=0.75)
        self.place(group)
        group.shift(DOWN * 0.15)
        pop = kit.density(top, lambda x: stats.gamma.pdf(x, shape, scale=scale) if x > 0 else 0.0,
                          x_range=[0.01, 40], color=self.colors[1])
        name1 = kit.label("One observation: a skewed population", size=th.SIZE_LABEL, color=self.colors[1])
        name1.next_to(top, UP, buff=0.05).align_to(top, LEFT)
        name2 = kit.prose(r"Averages of $n = 30$: $\bar X$", size=th.SIZE_LABEL, color=self.color, width=None)
        name2.next_to(bottom, UP, buff=0.05).align_to(bottom, LEFT)
        demo = kit.RepeatedSampling(self, top, bottom, kit.rng(1204), draw=lambda g: g.gamma(shape, scale, n),
                                    statistic=np.mean, bin_width=0.5, color=self.color,
                                    sample_color=self.colors[1])
        with self.narrate(
            "The second fact is the surprising one. "
            "Here is a population with a long right tail. "
            "Take a sample of 30 and mark its average on the lower axis. "
            "Take another sample, and another. "
            "Repeat thousands of times, and the averages pile up into a shape of their own. "
            "It is a bell, centred on the population's mean, even though the population itself is nothing like "
            "a bell. "
            "This is the central limit theorem."
        ) as t:
            self.play(Create(top), FadeIn(pop), FadeIn(name1), Create(bottom), FadeIn(name2), run_time=1.2)
            t.wait_until("Take a sample of 30")
            demo.one(run_time=2.2)
            t.wait_until("Take another sample")
            for _ in range(4):
                demo.one(run_time=0.8)
            t.wait_until("Repeat thousands")
            demo.many(3000, edges=np.arange(4, 16.01, 0.5), run_time=2.0)
            t.wait_until("It is a bell")
            curve = kit.density(bottom, lambda x: stats.norm.pdf(x, 10, se), x_range=[4, 16], color=self.color,
                                fill_opacity=0)
            self.play(Create(curve.curve), run_time=1.2)

    def growing_n(self):
        self.slide("growing-n", "The bigger the sample, the better the bell", book_section="s-the-idea")
        ax = kit.axes([0, 30, 5], [0, 0.25, 0.05], width=8.4, height=3.8, show_y_axis=False,
                      x_numbers=[0, 5, 10, 15, 20, 25, 30])
        n = ValueTracker(1)

        def exact():
            k = n.get_value()
            return kit.density(ax, lambda x: stats.gamma.pdf(x, k, scale=10 / k), x_range=[0.05, 30],
                               color=self.colors[1], fill_opacity=0.18)

        def normal():
            k = n.get_value()
            return kit.density(ax, lambda x: stats.norm.pdf(x, 10, 10 / np.sqrt(k)), x_range=[0, 30],
                               color=self.color, fill_opacity=0)

        live_exact = always_redraw(exact)
        live_normal = always_redraw(normal)
        n_tag = always_redraw(lambda: kit.math_label(rf"n = {int(round(n.get_value()))}", size=th.SIZE_BODY,
                                                     color=th.INK).move_to(ax.c2p(24, 0.21)))
        key = kit.legend([(r"\text{true shape of } \bar X", self.colors[1]),
                          (r"N(\mu,\ \sigma^2/n)", self.color)])
        key.move_to(ax.c2p(23, 0.14))
        side = kit.bullets(
            [
                r"Population: skewed, $\mu = 10$, $\sigma = 10$.",
                r"At $n = 1$ the average is as skewed as the population.",
                r"By $n = 30$ the bell is a close match.",
            ],
            size=th.SIZE_SMALL,
            width=4.0,
        )
        row = VGroup(VGroup(ax, key), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "How does the bell appear? "
            "Take a strongly skewed population with mean 10 and standard deviation 10. "
            "The shaded curve is the true shape of the sample average, and the outline is the normal curve the "
            "theorem predicts. "
            "With one observation, the average is as skewed as the population, and the normal curve is a poor "
            "fit. "
            "Average two, then five, and the skew fades. "
            "By 30 observations the two curves nearly agree, and the spread has narrowed too."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.9)
            t.wait_until("The shaded curve")
            self.add(live_exact, live_normal, n_tag)
            self.play(FadeIn(key), run_time=0.8)
            t.wait_until("With one observation")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("Average two")
            self.play(n.animate.set_value(2), run_time=1.2)
            self.play(n.animate.set_value(5), run_time=1.4)
            t.wait_until("By 30 observations")
            self.play(n.animate.set_value(30), FadeIn(side[2]), run_time=2.4)

    def how_large(self):
        self.slide("how-large", "How large is large enough?", book_section="s-the-idea")
        reps = 20000
        panels = VGroup()
        specs = [
            ("Mildly skewed, $n = 30$", lambda g, n: g.gamma(3, 1, (reps, n)), 30, 3.0, 1.0, 1301),
            ("Long tail, $n = 30$", lambda g, n: g.lognormal(0, 1, (reps, n)), 30, np.exp(0.5),
             np.sqrt((np.e - 1) * np.e), 1302),
            ("Long tail, $n = 300$", lambda g, n: g.lognormal(0, 1, (reps, n)), 300, np.exp(0.5),
             np.sqrt((np.e - 1) * np.e), 1303),
        ]
        for name, draw, n, mu, sd, seed in specs:
            z = (draw(kit.rng(seed), n).mean(axis=1) - mu) / (sd / np.sqrt(n))
            edges = np.arange(-3.5, 3.51, 0.25)
            counts, _ = np.histogram(z, bins=edges)
            ax = kit.axes([-3.5, 3.5, 1], [0, 0.55, 0.1], width=3.7, height=2.6, show_y_axis=False,
                          x_numbers=[-3, 0, 3])
            hist = kit.bars(ax, edges, counts / (reps * 0.25), color=self.colors[1], fill_opacity=0.3)
            curve = kit.density(ax, stats.norm.pdf, x_range=[-3.5, 3.5], color=self.color, fill_opacity=0)
            head = kit.prose(name, size=th.SIZE_SMALL, color=th.INK_2, width=None)
            panel = VGroup(head, VGroup(ax, hist, curve)).arrange(DOWN, buff=0.25)
            panel.ax, panel.hist, panel.curve, panel.head = ax, hist, curve, head
            panels.add(panel)
        panels.arrange(RIGHT, buff=0.5, aligned_edge=UP)
        cap = kit.prose(r"Standardised averages, 20{,}000 samples each, against the standard normal curve.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        rule = kit.prose(r"$n \ge 30$ is a starting point for mild skew, not a guarantee.", size=th.SIZE_SMALL,
                         color=self.color, width=None)
        col = VGroup(panels, cap, rule).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "So how large is large enough? "
            "There is no single number, because it depends on how far the population is from symmetric. "
            "The usual rule of thumb is 30 or more, and for a mildly skewed population it works well. "
            "A population with a long tail, like household incomes, is slower. "
            "At 30 its averages are still visibly skewed. "
            "It can take a sample in the hundreds before the normal curve is a good stand-in. "
            "Treat 30 as a starting point, not a guarantee."
        ) as t:
            t.wait_until("The usual rule")
            p = panels[0]
            self.play(FadeIn(p.head), Create(p.ax), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in p.hist], lag_ratio=0.02), Create(p.curve.curve),
                      run_time=1.2)
            t.wait_until("At 30 its averages")
            p = panels[1]
            self.play(FadeIn(p.head), Create(p.ax), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in p.hist], lag_ratio=0.02), Create(p.curve.curve),
                      run_time=1.2)
            t.wait_until("It can take")
            p = panels[2]
            self.play(FadeIn(p.head), Create(p.ax), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in p.hist], lag_ratio=0.02), Create(p.curve.curve),
                      FadeIn(cap), run_time=1.2)
            t.wait_until("Treat 30")
            self.play(FadeIn(rule), run_time=0.7)

    def formulas(self):
        self.slide("formulas", "The central limit theorem, as a formula", book_section="s-the-formulas-you-need")
        f1 = kit.formula(r"\bar X \approx N\!\left(\mu,\ \frac{\sigma^2}{n}\right)")
        c1 = kit.prose(r"For large $n$, whatever the population's shape.", size=th.SIZE_SMALL, color=th.INK_3,
                       width=None)
        f2 = kit.formula(r"Z = \frac{\bar X - \mu}{\sigma/\sqrt{n}}", size=th.SIZE_MATH_SMALL)
        f3 = kit.formula(r"P(\bar X \le x) \approx \Phi\!\left(\frac{x - \mu}{\sigma/\sqrt{n}}\right)",
                         size=th.SIZE_MATH_SMALL)
        low = VGroup(f2, f3).arrange(RIGHT, buff=1.2)
        box = kit.callout(
            "note",
            r"The theorem is about the average $\bar X$. Single measurements stay exactly as skewed as ever.",
            self.tier,
            width=10.5,
            size=th.SIZE_SMALL,
        )
        col = VGroup(VGroup(f1, c1).arrange(DOWN, buff=0.25), low, box).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Here is the theorem as a formula. "
            "For large n, x̄ behaves like a normal random variable with mean μ and variance σ² over n, "
            "whatever the population's own shape. "
            "So you standardise it in the usual way: subtract μ, and divide by the standard error, σ over root n. "
            "Then Φ, the standard normal table, gives approximate probabilities for the average. "
            "Keep in mind what the theorem is about. "
            "It describes the average, not the individual measurements, which stay as skewed as ever."
        ) as t:
            self.play(Write(f1), run_time=1.4)
            t.wait_until("whatever the population")
            self.play(FadeIn(c1), run_time=0.6)
            t.wait_until("So you standardise")
            self.play(Write(f2), run_time=1.2)
            t.wait_until("Then Φ")
            self.play(Write(f3), run_time=1.4)
            t.wait_until("It describes the average")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.8)

    def binomial(self):
        self.slide("binomial", "A binomial count, and the continuity correction",
                   book_section="s-the-formulas-you-need")
        n, p, k = 100, 0.5, 45
        mu, sd = n * p, np.sqrt(n * p * (1 - p))
        ax = kit.axes([34, 66, 2], [0, 0.09, 0.02], width=7.6, height=3.6, show_y_axis=False,
                      x_numbers=[35, 40, 45, 50, 55, 60, 65])
        ks = np.arange(34, 66)
        pm = stats.binom.pmf(ks, n, p)
        edges = np.append(ks - 0.5, ks[-1] + 0.5)
        allbars = kit.bars(ax, edges, pm, color=th.INK_4, fill_opacity=0.18, stroke=1.2)
        low = VGroup(*[b for b, v in zip(allbars, ks) if v <= k])
        curve = kit.density(ax, lambda x: stats.norm.pdf(x, mu, sd), x_range=[34, 66], color=self.color,
                            fill_opacity=0)
        shade = kit.tail(ax, curve.curve, 34, k + 0.5, color=self.color, opacity=0.3)
        cut = kit.vline(ax, k + 0.5, 0.075, color=self.color)
        cut_tag = kit.math_label(r"45.5", size=th.SIZE_LABEL, color=self.color).next_to(cut, UP, buff=0.08)
        plot = VGroup(ax, allbars, shade, curve, cut, cut_tag)
        f = kit.formula(r"P(X \le k) \approx \Phi\!\left(\frac{k + 0.5 - np}{\sqrt{np(1-p)}}\right)",
                        size=th.SIZE_MATH_SMALL - 2)
        rows = [["exact", "$0.184$"], ["normal, with $+0.5$", "$0.184$"], ["normal, without", "$0.159$"]]
        tab = kit.table(rows, header=[r"$P(X \le 45)$", ""], align=["l", "r"], size=th.SIZE_SMALL)
        cond = kit.prose(r"Workable once $np$ and $n(1-p)$ are both at least about $5$.", size=th.SIZE_LABEL,
                         color=th.INK_3, width=4.8)
        side = VGroup(f, tab, cond).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "A binomial count is a sum of many small yes or no outcomes, so the theorem applies to it too. "
            "Flip a fair coin 100 times and count the heads. "
            "The count has mean 50 and standard deviation 5, and its bars follow a normal curve closely. "
            "What is the chance of at most 45 heads? "
            "The count only takes whole numbers, so the bar for 45 covers everything from 44.5 to 45.5. "
            "Read the normal curve up to 45.5, and you get 0.184, the same as the exact answer. "
            "Stop at 45 instead and you get 0.159, which is too small. "
            "That shift of a half is the continuity correction."
        ) as t:
            t.wait_until("Flip a fair coin")
            self.play(Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in allbars], lag_ratio=0.02),
                      run_time=1.4)
            t.wait_until("The count has mean")
            self.play(Create(curve.curve), run_time=1.0)
            t.wait_until("What is the chance")
            self.play(low.animate.set_fill(self.colors[1], opacity=0.35).set_stroke(self.colors[1]), run_time=0.8)
            t.wait_until("The count only takes")
            self.play(Create(cut), FadeIn(cut_tag), FadeIn(f), run_time=1.0)
            t.wait_until("Read the normal curve")
            self.play(FadeIn(shade), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), run_time=1.0)
            t.wait_until("Stop at 45")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("That shift")
            self.play(FadeIn(cond), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "Will the average order top $48?", book_section="s-a-worked-example")
        given = kit.prose(r"Profit per order is strongly right-skewed: $\mu = \$42$, $\sigma = \$30$. "
                          r"A manager samples $n = 100$ orders.", size=th.SIZE_SMALL, width=12.6)
        steps = kit.Derivation(
            [
                r"\operatorname{SE}(\bar X) &= \frac{30}{\sqrt{100}} = 3",
                r"\bar X &\approx N(42,\ 3^2)",
                r"Z &= \frac{48 - 42}{3} = 2",
                r"P(\bar X > 48) &\approx P(Z > 2) \approx 0.0228",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([32, 52, 2], [0, 0.14, 0.04], width=5.6, height=2.8, show_y_axis=False,
                      x_numbers=[33, 36, 39, 42, 45, 48, 51])
        dens = kit.density(ax, lambda x: stats.norm.pdf(x, 42, 3), color=self.color, fill_opacity=0.12)
        shade = kit.tail(ax, dens.curve, 48, 52, color=th.BAD, opacity=0.45)
        cut = kit.vline(ax, 48, 0.07, color=th.BAD)
        tag = kit.math_label(r"0.0228", size=th.SIZE_LABEL, color=th.BAD).move_to(ax.c2p(50.2, 0.045))
        plot = VGroup(ax, dens, shade, cut, tag)
        row = VGroup(steps, plot).arrange(RIGHT, buff=0.8)
        col = VGroup(given, row).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Here is a worked example. "
            "An online shop's profit per order is strongly right-skewed, with mean 42 dollars and standard "
            "deviation 30. "
            "A manager samples 100 orders. "
            "Step one: the standard error is 30 over root 100, which is 3 dollars. "
            "Step two: with 100 orders, the central limit theorem lets you treat x̄ as normal, centred on 42 "
            "with standard deviation 3. "
            "Step three: 48 dollars is two standard errors above 42, so Z is 2. "
            "Step four: the table gives P of Z above 2 as about 0.0228. "
            "So there is only about a 2 percent chance that the average of 100 orders tops 48 dollars, "
            "even though a single order looks nothing like a bell curve."
        ) as t:
            self.play(FadeIn(given), run_time=0.8)
            t.wait_until("Step one")
            self.play(steps.show(0), run_time=1.0)
            t.wait_until("Step two")
            self.play(steps.show(1), Create(ax), FadeIn(dens), run_time=1.2)
            t.wait_until("Step three")
            self.play(steps.show(2), Create(cut), run_time=1.0)
            t.wait_until("Step four")
            self.play(steps.show(3), FadeIn(shade), FadeIn(tag), run_time=1.2)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Treating $n \ge 30$ as a strict cut-off. A more skewed population needs more.",
                r"Thinking the population becomes normal. Only the average's distribution does.",
                r"Skipping the continuity correction for a whole-number count.",
                r"Applying the theorem to a population with no finite typical spread.",
                r"Putting $s$ in place of $\sigma$ without saying the answer is then approximate.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is treating 30 as a strict cut-off. It is a rough guide, and a more skewed population "
            "needs a bigger sample. "
            "The second is thinking the population becomes normal. The theorem is about the average; single "
            "measurements stay as skewed as ever. "
            "The third is skipping the continuity correction, which biases a binomial probability. "
            "The fourth is applying the theorem to a population with no finite typical spread, where no "
            "ordinary sample size makes the average behave. "
            "And the fifth is using the sample standard deviation s in place of σ without saying that this "
            "makes the answer an approximation."
        ) as t:
            for i, cue in enumerate(["The first is", "The second is", "The third is", "The fourth is",
                                     "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
