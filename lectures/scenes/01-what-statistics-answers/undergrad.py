"""Chapter 1, undergraduate tier: the sampling model, and the two moments of x-bar.

Teaches from content/chapters/01-what-statistics-answers/undergrad.md.

Numbers from the tier (checked with numpy): worked example 6/sqrt(n) <= 0.5
gives n >= 144; sampling fraction 144/12000 = 1.2%; (N - n)/(N - 1) =
0.988, whose square root 0.994 shaves 0.6% off the standard error;
stratified variance 4 * 0.25^2 * 3.5^2 / 36 = 0.0851, SE 0.29 against
6/sqrt(144) = 0.5; an SRS matching 0.29 would need (6/0.2917)^2 = 423
students, 2.9 times 144. At a 5% sampling fraction the correction to the
standard error is 1 - sqrt(0.95) = 2.5%.

Illustrations (not results): the population F is Gamma(3, scale 2), mean 6,
median 5.35. The dependence panel uses equicorrelated normal samples of 25
with correlation 0.1 (seed 1105): the simulated sd of x-bar is 0.37 against
sigma/sqrt(n) = 0.2. The Cauchy panel is one running mean of 1000 standard
Cauchy draws (seed 129), which is still swinging at n = 1000 (-2.5), beside a
normal running mean. The bias panels use a made-up bias of 1.5 (slide 7) and
1 (MSE plot) with sigma = 6. Stratum means for the stratification picture
are 12.1, 14.0, 17.0, and 24.9 with sd 3.5 inside each, so the pooled
population has sd 6.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

F_SHAPE, F_SCALE = 3, 2.0  # the illustrative population F


def f_pdf(x):
    return stats.gamma.pdf(x, F_SHAPE, scale=F_SCALE)


def dot_grid(cols, rows, spacing, radius, color):
    grid = VGroup()
    for k in range(cols * rows):
        r, c = divmod(k, cols)
        grid.add(Dot([c * spacing, -r * spacing, 0], radius=radius, color=color, stroke_width=0))
    grid.move_to(ORIGIN)
    return grid


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "What statistics answers, with probability. What can you learn about a whole population from a "
                "handful of it?"
            )
        )
        self.sample_as_variables()
        self.sampling_model()
        self.statistic_is_random()
        self.mean_unbiased()
        self.variance_of_mean()
        self.bias_and_variance()
        self.mse()
        self.designs()
        self.stratification()
        self.assumptions()
        self.failures()
        self.worked_size()
        self.worked_strata()
        self.closing_slide(
            [
                r"A sample is $X_1,\dots,X_n$ i.i.d. from $F$; a statistic is a random variable.",
                r"$\mathbb{E}[\bar X] = \mu$ by linearity; $\operatorname{Var}(\bar X) = \sigma^2/n$ by independence.",
                r"$\operatorname{MSE} = \operatorname{Var} + \operatorname{Bias}^2$: only the variance shrinks with $n$.",
                r"Designs trade cost and precision; stratification can cut variance.",
            ],
            narration=(
                "Here is what to keep. A random sample is n independent draws from one distribution F, so every "
                "statistic is a random variable with its own sampling distribution. "
                "Linearity alone makes x̄ unbiased for μ, and independence gives its variance, σ² over n. "
                "Mean squared error is variance plus bias squared, and only the variance shrinks as n grows. "
                "And the design matters: stratifying on what you already know can cut the variance. "
                "The next chapter asks which few numbers are worth keeping from a sample."
            ),
            stepping_up=(
                r"The postgraduate lecture makes the model a family $\{P_\theta\}$ of measures, asks when "
                r"$\theta$ is identifiable, and what i.i.d. stands in for."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def sample_as_variables(self):
        self.slide("sample-as-variables", "A sample is n random variables", book_section="s-the-sampling-model")
        r = kit.rng(1101)
        draws = [r.gamma(F_SHAPE, F_SCALE, 5) for _ in range(3)]
        icons = VGroup()
        axes_list = []
        for i in range(5):
            ax = kit.axes([0, 20, 5], [0, 0.15, 0.05], width=2.1, height=0.9, show_y_axis=False)
            d = kit.density(ax, f_pdf, x_range=[0.01, 20], color=self.colors[1], fill_opacity=0.12, stroke=3)
            name = kit.math_label(rf"X_{i + 1}", size=th.SIZE_BODY, color=th.INK)
            icon = VGroup(name, VGroup(ax, d)).arrange(DOWN, buff=0.15)
            icons.add(icon)
            axes_list.append(ax)
        icons.arrange(RIGHT, buff=0.45)
        left = kit.prose(r"A list of numbers admits arithmetic.", size=th.SIZE_SMALL, color=th.INK_3, width=5.6)
        right = kit.prose(r"Random variables admit probability: how often a guess lands near $\theta$.",
                          size=th.SIZE_SMALL, color=self.color, width=5.6)
        foot = VGroup(left, right).arrange(RIGHT, buff=0.8, aligned_edge=UP)
        col = VGroup(icons, foot).arrange(DOWN, buff=1.5)
        self.place(col)

        def values(k):
            dots = VGroup()
            labels = VGroup()
            for i, ax in enumerate(axes_list):
                v = draws[k][i]
                dots.add(Dot(ax.c2p(min(v, 19.5), 0), radius=0.08, color=self.color))
                labels.add(kit.math_label(rf"x_{i + 1} = {v:.1f}", size=th.SIZE_LABEL, color=self.color)
                           .next_to(ax, DOWN, buff=0.2))
            return VGroup(dots, labels)

        shown = values(0)
        with self.narrate(
            "The school lecture gave you a rule: draw at random, and your error becomes predictable. "
            "This lecture explains it, by changing what a sample is. "
            "Stop thinking of a sample as n numbers you happen to have. "
            "Think of it as n random variables, X1 to Xn, each with the population's distribution. "
            "The numbers you see are one set of their values. "
            "Draw again, and you get another set. "
            "A list of numbers admits arithmetic and nothing else. "
            "Random variables admit probability, and probability turns a guess into a claim with a known "
            "failure rate."
        ) as t:
            t.wait_until("Think of it as")
            self.play(LaggedStart(*[FadeIn(ic, shift=UP * 0.1) for ic in icons], lag_ratio=0.15), run_time=1.6)
            t.wait_until("The numbers you see")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in shown[0]], lag_ratio=0.1),
                      FadeIn(shown[1]), run_time=1.2)
            t.wait_until("Draw again")
            for k in (1, 2):
                self.play(Transform(shown, values(k)), run_time=0.9)
            t.wait_until("A list of numbers")
            self.play(FadeIn(left), run_time=0.7)
            t.wait_until("Random variables admit")
            self.play(FadeIn(right), run_time=0.7)

    def sampling_model(self):
        self.slide("sampling-model", "The population is a distribution F", book_section="s-the-sampling-model")
        ax = kit.axes([0, 20, 2], [0, 0.16, 0.05], width=7.0, height=3.4, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16, 20])
        dens = kit.density(ax, f_pdf, x_range=[0.01, 20], color=self.colors[1], fill_opacity=0.12)
        f_tag = kit.math_label("F", size=th.SIZE_BODY, color=self.colors[1]).move_to(ax.c2p(17.5, 0.035))
        mu_line = kit.vline(ax, 6, f_pdf(6) + 0.02, color=self.color)
        mu_tag = kit.math_label(r"\mu = \mathbb{E}[X]", size=th.SIZE_LABEL, color=self.color)
        mu_tag.next_to(mu_line.get_top(), UR, buff=0.08)
        med = stats.gamma.median(F_SHAPE, scale=F_SCALE)
        med_line = kit.vline(ax, med, f_pdf(med) + 0.035, color=th.INK_3)
        med_tag = kit.label("median", size=th.SIZE_LABEL, color=th.INK_3).next_to(med_line.get_top(), UL, buff=0.06)
        area = kit.tail(ax, dens.curve, 10, 14, color=self.color, opacity=0.35)
        p_tag = kit.math_label(r"p = P(X \in A)", size=th.SIZE_LABEL, color=self.color)
        p_tag.move_to(ax.c2p(13.5, 0.09))
        a_brace = kit.math_label("A", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(12, 0), UP, buff=0.08)
        plot = VGroup(ax, dens, f_tag, mu_line, mu_tag, med_line, med_tag, area, p_tag, a_brace)
        theta = kit.prose(r"The quantity you want is a functional of $F$. Call it $\theta$.", size=th.SIZE_SMALL,
                          color=th.INK_2, width=4.8)
        iid = kit.callout(
            "definition",
            r"$X_1,\dots,X_n$ independent, each with distribution $F$: \textbf{i.i.d.}",
            self.tier, title="A random sample of size $n$", width=4.9, size=th.SIZE_SMALL,
        )
        parts = kit.bullets([r"\textit{Identically distributed}: one population.",
                             r"\textit{Independent}: no draw tells you about another."],
                            size=th.SIZE_LABEL + 2, width=4.8, buff=0.2)
        right = VGroup(theta, iid, parts).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Write the population as a distribution, F, rather than as a list. "
            "The quantities you want are features of F: the mean μ, the variance σ², a median, or a proportion, "
            "the probability that X falls in some set A. "
            "Call the one you want θ. "
            "A random sample of size n is then n independent random variables, each with distribution F. "
            "The shorthand is i.i.d., for independent and identically distributed. "
            "Identically distributed says every observation comes from the same population. "
            "Independent says no observation tells you anything about another."
        ) as t:
            self.play(Create(ax), FadeIn(dens), FadeIn(f_tag), run_time=1.0)
            t.wait_until("The quantities you want")
            self.play(Create(mu_line), FadeIn(mu_tag), run_time=0.7)
            self.play(Create(med_line), FadeIn(med_tag), run_time=0.7)
            self.play(FadeIn(area), FadeIn(p_tag), FadeIn(a_brace), run_time=0.8)
            t.wait_until("Call the one")
            self.play(FadeIn(theta), run_time=0.7)
            t.wait_until("A random sample of size")
            self.play(FadeIn(iid, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Identically distributed says")
            self.play(FadeIn(parts[0]), run_time=0.6)
            t.wait_until("Independent says")
            self.play(FadeIn(parts[1]), run_time=0.6)

    def statistic_is_random(self):
        self.slide("statistic-is-random", "A statistic has its own distribution", book_section="s-the-sampling-model")
        top = kit.axes([0, 20, 2], [0, 0.16, 0.05], width=8.2, height=1.5, show_y_axis=False,
                       x_numbers=[0, 4, 8, 12, 16, 20])
        bottom = kit.axes([0, 20, 2], [0, 0.45, 0.1], width=8.2, height=1.9, show_y_axis=False,
                          x_numbers=[0, 4, 8, 12, 16, 20])
        plots = VGroup(top, bottom).arrange(DOWN, buff=0.75)
        side = VGroup(
            kit.prose(r"A \textbf{statistic} $T(X_1,\dots,X_n)$ uses no unknown parameters. It is a random "
                      r"variable.", size=th.SIZE_SMALL, color=th.INK_2, width=4.0),
            kit.prose(r"An \textbf{estimator} $\hat\theta$ is a statistic meant as a guess at $\theta$.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.0),
            kit.prose(r"$\hat\theta$: what you reason about. The number from data is what you report.",
                      size=th.SIZE_SMALL, color=self.color, width=4.0),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        row = VGroup(plots, side).arrange(RIGHT, buff=0.45)
        self.place(row)
        pop = kit.density(top, f_pdf, x_range=[0.01, 20], color=self.colors[1], fill_opacity=0.12, stroke=3)
        l_top = kit.math_label(r"F", size=th.SIZE_LABEL, color=self.colors[1]).next_to(top, UP, buff=0.02).align_to(
            top, LEFT)
        l_bot = kit.prose(r"$\hat\theta = \bar X$ from $n = 10$: the sampling distribution", size=th.SIZE_LABEL,
                          color=self.color, width=None).next_to(bottom, UP, buff=0.02).align_to(bottom, LEFT)
        demo = kit.RepeatedSampling(self, top, bottom, kit.rng(1102), draw=lambda r: r.gamma(F_SHAPE, F_SCALE, 10),
                                    statistic=np.mean, bin_width=0.4, color=self.color, sample_color=self.colors[1])
        with self.narrate(
            "A statistic is any function of the sample that does not depend on unknown parameters. "
            "Because it is a function of random variables, a statistic is itself a random variable. "
            "Here the statistic is the sample mean of 10 draws from F. "
            "Each sample gives one value. "
            "Repeat, and the values build a distribution of their own, called the sampling distribution. "
            "An estimator is a statistic you intend as a guess at θ, written θ hat. "
            "Keep two things apart: θ hat, the random variable you reason about, and the number you computed "
            "from your data, which is what you report."
        ) as t:
            self.play(Create(top), FadeIn(pop), FadeIn(l_top), Create(bottom), FadeIn(l_bot), run_time=1.0)
            self.play(FadeIn(side[0]), run_time=0.7)
            t.wait_until("Here the statistic")
            demo.one(run_time=2.0)
            t.wait_until("Each sample gives")
            for _ in range(4):
                demo.one(run_time=0.8)
            t.wait_until("Repeat, and")
            demo.many(3000, edges=np.arange(1.2, 12.01, 0.4), run_time=1.8)
            t.wait_until("An estimator is")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("Keep two things")
            self.play(FadeIn(side[2]), run_time=0.7)

    def mean_unbiased(self):
        self.slide("mean-unbiased", "The mean of x̄, by linearity alone",
                   book_section="s-the-two-moments-of-the-sample-mean")
        d = kit.Derivation(
            [
                r"\mathbb{E}[\bar X] &= \mathbb{E}\Big[\frac{1}{n}\sum_{i=1}^{n} X_i\Big]",
                r"&= \frac{1}{n}\sum_{i=1}^{n}\mathbb{E}[X_i]",
                r"&= \frac{1}{n}\cdot n\mu = \mu",
            ],
            size=th.SIZE_MATH,
            buff=0.45,
        )
        tags = VGroup(
            kit.prose("definition of $\\bar X$", size=th.SIZE_LABEL, color=self.color, width=None),
            kit.prose("linearity of expectation", size=th.SIZE_LABEL, color=self.color, width=None),
            kit.prose("each $X_i$ has mean $\\mu$", size=th.SIZE_LABEL, color=self.color, width=None),
        )
        box = kit.callout("definition", r"An estimator with $\mathbb{E}[\hat\theta] = \theta$ is \textbf{unbiased}. "
                          r"Here that needed neither independence nor any shape for $F$.", self.tier,
                          width=11.0, size=th.SIZE_SMALL)
        col = VGroup(d, box).arrange(DOWN, buff=0.6)
        self.place(col)
        d.shift(LEFT * 1.6)
        for tag, line in zip(tags, d.lines):
            tag.move_to([th.SAFE_RIGHT - 0.3 - tag.width / 2, line.get_center()[1], 0])
        with self.narrate(
            "Take the sample mean, x̄, as an estimator of μ. "
            "Its expectation is the expectation of one over n times the sum. "
            "Expectation is linear, so it passes inside the sum. "
            "Each observation has mean μ, so the sum is n μ, and dividing by n leaves μ. "
            "An estimator whose expectation equals the parameter is called unbiased. "
            "Notice what the argument did not use: no independence, and no shape for the distribution."
        ) as t:
            t.wait_until("Its expectation")
            self.play(d.show(0), FadeIn(tags[0]), run_time=1.0)
            t.wait_until("Expectation is linear")
            self.play(d.show(1), FadeIn(tags[1]), run_time=1.0)
            t.wait_until("Each observation")
            self.play(d.show(2), FadeIn(tags[2]), run_time=1.0)
            t.wait_until("An estimator whose")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.8)

    def variance_of_mean(self):
        self.slide("variance-of-mean", "The variance of x̄: independence does the work",
                   book_section="s-the-two-moments-of-the-sample-mean")
        d = kit.Derivation(
            [
                r"\operatorname{Var}(\bar X) &= \frac{1}{n^2}\operatorname{Var}\Big(\sum_{i=1}^{n} X_i\Big)",
                r"&= \frac{1}{n^2}\sum_{i=1}^{n}\operatorname{Var}(X_i)",
                r"&= \frac{n\sigma^2}{n^2} = \frac{\sigma^2}{n}",
                r"\operatorname{SE}(\bar X) &= \frac{\sigma}{\sqrt{n}}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        tags = VGroup(
            kit.prose(r"$\operatorname{Var}(aX) = a^2\operatorname{Var}(X)$", size=th.SIZE_LABEL, color=th.INK_3,
                      width=None),
            kit.prose(r"\textbf{independence}: the covariances vanish", size=th.SIZE_LABEL, color=self.color,
                      width=None),
            kit.prose(r"each $X_i$ has variance $\sigma^2$", size=th.SIZE_LABEL, color=th.INK_3, width=None),
            kit.prose(r"square root", size=th.SIZE_LABEL, color=th.INK_3, width=None),
        )
        note = kit.prose(r"The $\sqrt{n}$ is not a convention: variances add, and you divide by $n^2$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        col = VGroup(d, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "left")
        col.shift(RIGHT * 0.35)
        for tag, line in zip(tags, d.lines):
            tag.move_to([th.SAFE_RIGHT - 0.2 - tag.width / 2, line.get_center()[1], 0])
        band = kit.mark(d.lines[1], buff=0.1)
        with self.narrate(
            "For the variance, independence does the work. "
            "Pull the one over n out of the variance, and it comes out squared. "
            "Now the key step: for independent variables, the variance of a sum is the sum of the variances, "
            "because every covariance is zero. "
            "That leaves n σ² over n², which is σ² over n. "
            "Take the square root, and you have the standard error the school lecture asserted: σ over root n. "
            "The root n is not a convention. It is what you get when variances add and you divide by n²."
        ) as t:
            t.wait_until("Pull the one")
            self.play(d.show(0), FadeIn(tags[0]), run_time=1.0)
            t.wait_until("Now the key step")
            self.play(d.show(1), FadeIn(tags[1]), run_time=1.0)
            self.play(FadeIn(band), run_time=0.6)
            t.wait_until("That leaves")
            self.play(d.show(2), FadeIn(tags[2]), run_time=1.0)
            t.wait_until("Take the square root")
            self.play(d.show(3), FadeIn(tags[3]), run_time=1.0)
            t.wait_until("The root n is not")
            self.play(FadeIn(note), run_time=0.8)

    def bias_and_variance(self):
        self.slide("bias-and-variance", "Bias and variance are different failures",
                   book_section="s-bias-and-variance-are-different-failures")
        ax = kit.axes([-4, 5, 1], [0, 0.95, 0.2], width=8.0, height=3.6, show_y_axis=False)
        theta_line = kit.vline(ax, 0, 0.92, color=th.INK_3)
        theta_tag = kit.math_label(r"\theta", size=th.SIZE_BODY, color=th.INK).next_to(ax.c2p(0, 0), DOWN, buff=0.15)
        n = ValueTracker(10)
        bias = 1.5

        def curves():
            sd = 6 / np.sqrt(n.get_value())
            good = kit.density(ax, lambda x: stats.norm.pdf(x, 0, sd), color=self.color, fill_opacity=0.12)
            bad = kit.density(ax, lambda x: stats.norm.pdf(x, bias, sd), color=th.BAD, fill_opacity=0.12)
            return VGroup(good, bad)

        live = always_redraw(curves)
        n_tag = always_redraw(lambda: kit.math_label(rf"n = {int(round(n.get_value()))}", size=th.SIZE_BODY,
                                                     color=th.INK_2).move_to(ax.c2p(-3, 0.8)))
        key = kit.legend([(r"\text{random design}", self.color), (r"\text{biased frame}", th.BAD)])
        key.move_to(ax.c2p(3.6, 0.8))
        bias_arrow = DoubleArrow(ax.c2p(0, 0.05), ax.c2p(bias, 0.05), buff=0, color=th.BAD, stroke_width=3,
                                 tip_length=0.15)
        bias_tag = kit.math_label(r"\text{bias}", size=th.SIZE_LABEL, color=th.BAD).next_to(bias_arrow, DOWN,
                                                                                           buff=0.35)
        plot = VGroup(ax, theta_line, theta_tag, key)
        defs = VGroup(
            kit.formula(r"\operatorname{Bias}(\hat\theta) = \mathbb{E}[\hat\theta] - \theta", size=th.SIZE_MATH_SMALL),
            kit.prose(r"where it points on average, against the truth", size=th.SIZE_LABEL, color=th.INK_3, width=4.0),
            kit.formula(r"\operatorname{Var}(\hat\theta)", size=th.SIZE_MATH_SMALL),
            kit.prose(r"how much it moves from sample to sample", size=th.SIZE_LABEL, color=th.INK_3, width=4.0),
        ).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        defs[2].shift(DOWN * 0.25)
        defs[3].shift(DOWN * 0.25)
        row = VGroup(plot, defs).arrange(RIGHT, buff=0.6)
        self.place(row)
        bias_arrow.move_to(ax.c2p(bias / 2, 0.05))
        bias_tag.next_to(ax.c2p(bias, 0), DOWN, buff=0.15)
        with self.narrate(
            "Two numbers describe how an estimator misses. "
            "The bias is the gap between where the estimator points on average and the truth. "
            "The variance is how much it moves from sample to sample. "
            "Here are two sampling distributions: one from a random design, and one from a frame that tilts "
            "the sample. "
            "Now let n grow. "
            "Both narrow, as σ² over n says they must. "
            "But the biased one narrows around the wrong value. It converges, rapidly and confidently, to the "
            "wrong answer."
        ) as t:
            self.play(Create(ax), Create(theta_line), FadeIn(theta_tag), run_time=0.8)
            t.wait_until("The bias is")
            self.play(Write(defs[0]), FadeIn(defs[1]), run_time=1.0)
            t.wait_until("The variance is")
            self.play(Write(defs[2]), FadeIn(defs[3]), run_time=1.0)
            t.wait_until("Here are two")
            self.add(live, n_tag)
            self.play(FadeIn(live), FadeIn(n_tag), FadeIn(key), GrowFromCenter(bias_arrow), FadeIn(bias_tag),
                      run_time=1.0)
            t.wait_until("Now let n grow")
            self.play(n.animate.set_value(160), run_time=t.until_end("Both narrow"), rate_func=smooth)

    def mse(self):
        self.slide("mse", "Mean squared error splits in two",
                   book_section="s-bias-and-variance-are-different-failures")
        d = kit.Derivation(
            [
                r"\operatorname{MSE}(\hat\theta) &= \mathbb{E}\big[(\hat\theta - \mathbb{E}\hat\theta "
                r"+ \mathbb{E}\hat\theta - \theta)^2\big]",
                r"&= \operatorname{Var}(\hat\theta) + 2(\mathbb{E}\hat\theta - \theta)\,"
                r"\underbrace{\mathbb{E}[\hat\theta - \mathbb{E}\hat\theta]}_{0} + (\mathbb{E}\hat\theta - \theta)^2",
                r"&= \operatorname{Var}(\hat\theta) + \operatorname{Bias}(\hat\theta)^2",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        ax = kit.axes([0, 400, 50], [0, 3, 1], width=5.6, height=2.6, x_numbers=[0, 100, 200, 300, 400],
                      y_numbers=[0, 1, 2, 3], x_label="n", y_label=r"\operatorname{MSE}")
        good = ax.plot(lambda n: 36 / n, x_range=[12, 400, 1], color=self.color, stroke_width=th.STROKE_CURVE)
        bad = ax.plot(lambda n: 36 / n + 1, x_range=[18, 400, 1], color=th.BAD, stroke_width=th.STROKE_CURVE)
        floor = DashedLine(ax.c2p(0, 1), ax.c2p(400, 1), color=th.BAD, stroke_width=2).set_opacity(0.6)
        floor_tag = kit.math_label(r"\operatorname{Bias}^2", size=th.SIZE_LABEL, color=th.BAD)
        floor_tag.next_to(ax.c2p(400, 1), DOWN, buff=0.1).shift(LEFT * 0.4)
        key = kit.legend([(r"\text{unbiased}", self.color), (r"\text{biased}", th.BAD)])
        key.next_to(ax.c2p(400, 3), DL, buff=0.1)
        plot = VGroup(ax, good, bad, floor, floor_tag, key)
        note = kit.prose(r"$\operatorname{Var}(\bar X) = \sigma^2/n \to 0$. The bias term does not move at all.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=5.2)
        lower = VGroup(note, plot).arrange(RIGHT, buff=0.6)
        col = VGroup(d, lower).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The mean squared error combines the two failures. "
            "Inside the square, add and subtract the estimator's expectation. "
            "Expand, and the cross term carries the expectation of theta hat minus its own mean, which is zero. "
            "What remains is the variance plus the bias squared. "
            "This is why a warning about bias is not a matter of taste. "
            "As n grows, the variance falls towards zero, but the bias term stays exactly where it was. "
            "More data drives the unbiased design's error to zero, and leaves the biased one on a floor."
        ) as t:
            t.wait_until("Inside the square")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Expand, and")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("What remains")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("As n grows")
            self.play(FadeIn(note), Create(ax), FadeIn(key), run_time=0.8)
            self.play(Create(good), Create(bad), run_time=1.6)
            t.wait_until("More data drives")
            self.play(Create(floor), FadeIn(floor_tag), run_time=0.8)

    def designs(self):
        self.slide("designs", "Four ways to draw a probability sample",
                   book_section="s-where-sampling-designs-come-from")
        cols, rows, sp = 10, 8, 0.27
        panels = VGroup()
        picks = []
        r = kit.rng(1103)
        srs = list(r.choice(80, 12, replace=False))
        strat = [int(h * 20 + j) for h in range(4) for j in r.choice(20, 3, replace=False)]
        # Clusters are 2x2 blocks: 5 across, 4 down.
        blocks = [[(br * 2 + a) * cols + bc * 2 + b for a in (0, 1) for b in (0, 1)]
                  for br in range(4) for bc in range(5)]
        chosen_blocks = list(r.choice(20, 3, replace=False))
        clus = [u for k in chosen_blocks for u in blocks[k]]
        syst = list(range(2, 80, 7))
        picks = [srs, strat, clus, syst]
        names = ["Simple random", "Stratified", "Cluster", "Systematic"]
        whys = [
            r"Every subset of size $n$ equally likely. The baseline.",
            r"Sample within each stratum. Cuts variance when strata differ.",
            r"Take whole groups. Cheap to reach; raises variance.",
            r"Every $k$th unit. Fine, unless the list has period $k$.",
        ]
        extras = []
        for i in range(4):
            grid = dot_grid(cols, rows, sp, 0.06, th.INK_4)
            extra = VGroup()
            if i == 1:
                for h in range(4):
                    band = Rectangle(width=cols * sp, height=2 * sp, stroke_width=0,
                                     fill_color=self.colors[h % 4], fill_opacity=0.10)
                    band.move_to([grid.get_center()[0], grid[h * 20].get_center()[1] - sp / 2, 0])
                    extra.add(band)
            if i == 2:
                for blk in blocks:
                    sq = Square(side_length=2 * sp - 0.04, stroke_color=th.RULE_STRONG, stroke_width=1.5)
                    sq.move_to(VGroup(*[grid[u] for u in blk]).get_center())
                    extra.add(sq)
            extra.set_z_index(-1)
            name = kit.label(names[i], size=th.SIZE_LABEL + 2, color=th.INK, weight=SEMIBOLD)
            why = kit.prose(whys[i], size=th.SIZE_LABEL, color=th.INK_3, width=cols * sp)
            panel = VGroup(name, VGroup(extra, grid), why).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
            panel.grid = grid
            panels.add(panel)
            extras.append(extra)
        panels.arrange(RIGHT, buff=0.45, aligned_edge=UP)
        frame = kit.prose(r"Every design draws from a \textbf{sampling frame}: a list you can enumerate. Most real "
                          r"bias starts where the frame and the population differ.", size=th.SIZE_SMALL,
                          color=th.INK_2, width=12.4)
        col = VGroup(frame, panels).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")

        def light(i):
            g = panels[i].grid
            return LaggedStart(*[g[u].animate.set_color(self.color).scale(1.6) for u in picks[i]], lag_ratio=0.08)

        with self.narrate(
            "A random sample needs a sampling frame, a list of the population you can draw from. "
            "The frame is where most real bias starts: a telephone list misses people without telephones. "
            "Given a frame, several designs give valid probability samples. "
            "Simple random sampling makes every subset of size n equally likely. "
            "Stratified sampling splits the frame into groups and samples inside each one. "
            "Cluster sampling takes whole groups and measures everyone in them, which is cheap but raises the "
            "variance. "
            "Systematic sampling takes every k-th unit from a list, which is fine unless the list repeats with "
            "that same period."
        ) as t:
            self.play(FadeIn(frame), run_time=0.8)
            t.wait_until("Given a frame")
            self.play(LaggedStart(*[FadeIn(VGroup(p[0], p[1])) for p in panels], lag_ratio=0.15), run_time=1.2)
            for i, cue in enumerate(["Simple random", "Stratified sampling", "Cluster sampling",
                                     "Systematic sampling"]):
                t.wait_until(cue)
                self.play(light(i), FadeIn(panels[i][2]), run_time=1.4)

    def stratification(self):
        self.slide("stratification", "Stratifying on what you already know",
                   book_section="s-where-sampling-designs-come-from")
        means = [12.08, 14.05, 17.0, 24.88]
        ax = kit.axes([0, 36, 4], [0, 0.13, 0.04], width=7.2, height=3.4, show_y_axis=False,
                      x_numbers=[0, 8, 16, 24, 32])
        pooled = kit.density(ax, lambda x: 0.25 * sum(stats.norm.pdf(x, m, 3.5) for m in means),
                             color=th.INK_4, fill_opacity=0.08)
        parts = VGroup(*[kit.density(ax, lambda x, m=m: 0.25 * stats.norm.pdf(x, m, 3.5), color=c,
                                     fill_opacity=0.18, stroke=3)
                         for m, c in zip(means, self.colors)])
        tags = kit.legend([(rf"\text{{year {i + 1}}}", c) for i, c in enumerate(self.colors)], size=th.SIZE_LABEL - 2)
        tags.next_to(ax.c2p(36, 0.13), DL, buff=0.05)
        units = kit.label("weekly study hours", size=th.SIZE_LABEL, color=th.INK_3)
        plot = VGroup(ax, pooled, parts, tags)
        f = kit.formula(r"\operatorname{Var}(\bar X_{\text{strat}}) = \sum_{h=1}^{H} \frac{w_h^2\,\sigma_h^2}{n_h}",
                        size=th.SIZE_MATH_SMALL)
        txt = VGroup(
            kit.prose(r"$w_h$: stratum weight. $\sigma_h^2$: variance \textit{inside} stratum $h$.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.6),
            kit.prose(r"When most variance lies \textit{between} strata, this is far below $\sigma^2/n$.",
                      size=th.SIZE_SMALL, color=self.color, width=4.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        right = VGroup(f, txt).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        units.next_to(ax, DOWN, buff=0.5).align_to(ax, RIGHT)
        with self.narrate(
            "Stratification repays a sentence of arithmetic. "
            "Here is a population of students, wide overall. "
            "Split it by year of study, and each year is narrow, sitting in its own place. "
            "With H strata, weights w h, and variances σ h squared inside each, the stratified estimator has "
            "this variance. "
            "Only the variation inside the strata appears. "
            "When most of the population's variance lies between the strata, the total is far below σ² over n. "
            "You bought precision by knowing something about the population before you sampled."
        ) as t:
            t.wait_until("Here is a population")
            self.play(Create(ax), FadeIn(pooled), FadeIn(units), run_time=1.0)
            t.wait_until("Split it by year")
            self.play(LaggedStart(*[FadeIn(p) for p in parts], lag_ratio=0.2), FadeIn(tags), run_time=1.6)
            t.wait_until("With H strata")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Only the variation")
            self.play(FadeIn(txt[0]), run_time=0.7)
            t.wait_until("When most of")
            self.play(FadeIn(txt[1]), run_time=0.7)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Identically distributed.} Pool two schools and you estimate a mixture that describes "
                r"neither.",
                r"\textbf{Independent.} Without replacement, the exact variance carries $\frac{N-n}{N-1}$; "
                r"below a 5\% sampling fraction, drop it. Clustered or time-ordered data inflate the variance.",
                r"\textbf{Finite variance.} Without it, averaging buys nothing.",
                r"\textbf{The frame equals the population.} Coverage error and non-response enter as bias.",
                r"\textbf{Accurate measurement.} A mis-calibrated instrument shifts $\mathbb{E}[X_i]$ away from "
                r"$\mu$.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five assumptions carried those results. "
            "First, identically distributed: pool two schools with different sport cultures, and you estimate a "
            "mixture that describes neither. "
            "Second, independence. Sampling without replacement from a finite population makes the draws "
            "slightly dependent, and the exact variance carries the finite population correction; below a "
            "five percent sampling fraction you can drop it. "
            "Clustered, repeated, or time-ordered data push the other way, inflating the true variance. "
            "Third, a finite variance. "
            "Fourth, a frame that matches the population: coverage error and non-response enter as bias, and no "
            "formula here captures them. "
            "Fifth, accurate measurement, since a mis-calibrated instrument is bias by another route."
        ) as t:
            for i, cue in enumerate(["First, identically", "Second, independence", "Third, a finite",
                                     "Fourth, a frame", "Fifth, accurate"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def failures(self):
        self.slide("failures", "Two assumptions failing", book_section="s-assumptions-and-when-they-fail")
        # Left: positively correlated observations.
        r = kit.rng(1105)
        rho, n = 0.1, 25
        z0 = r.normal(size=(6000, 1))
        zi = r.normal(size=(6000, n))
        xbar = (np.sqrt(rho) * z0 + np.sqrt(1 - rho) * zi).mean(axis=1)
        edges = np.arange(-1.5, 1.501, 0.1)
        counts, _ = np.histogram(xbar, bins=edges)
        ax1 = kit.axes([-1.5, 1.5, 0.5], [0, 2.1, 0.5], width=5.4, height=2.8, show_y_axis=False,
                       x_numbers=[-1, 0, 1])
        hist = kit.bars(ax1, edges, counts / (len(xbar) * 0.1), color=th.BAD, fill_opacity=0.3)
        claim = kit.density(ax1, lambda x: stats.norm.pdf(x, 0, 1 / np.sqrt(n)), color=self.color, fill_opacity=0)
        h1 = kit.prose(r"\textbf{Correlated data}, $n = 25$", size=th.SIZE_SMALL, color=th.INK, width=None)
        c1 = kit.prose(r"True spread of $\bar X$ against the $\sigma/\sqrt{n}$ curve: the reported error is too "
                       r"small.", size=th.SIZE_LABEL, color=th.INK_3, width=5.4)
        left = VGroup(h1, VGroup(ax1, hist, claim), c1).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        # Right: a Cauchy running mean.
        r2 = kit.rng(129)
        m = np.arange(1, 1001)
        cauchy = np.cumsum(r2.standard_cauchy(1000)) / m
        normal = np.cumsum(r2.normal(0, 1, 1000)) / m
        ax2 = kit.axes([0, 1000, 250], [-3, 3, 1], width=5.4, height=2.8, x_numbers=[0, 500, 1000],
                       y_numbers=[-2, 0, 2], x_label="n")
        pts = lambda ys: [ax2.c2p(i + 1, float(np.clip(y, -3, 3))) for i, y in enumerate(ys)]
        c_path = VMobject(color=th.BAD, stroke_width=3).set_points_as_corners(pts(cauchy[4:]))
        n_path = VMobject(color=self.color, stroke_width=3).set_points_as_corners(pts(normal[4:]))
        h2 = kit.prose(r"\textbf{Infinite variance}: running $\bar X$", size=th.SIZE_SMALL, color=th.INK,
                       width=None)
        key = kit.legend([(r"\text{Cauchy}", th.BAD), (r"\text{normal}", self.color)], size=th.SIZE_LABEL - 2)
        c2 = kit.prose(r"The Cauchy mean never settles: $\bar X$ has the law of one observation.",
                       size=th.SIZE_LABEL, color=th.INK_3, width=5.4)
        right = VGroup(h2, VGroup(ax2, c_path, n_path), c2).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        self.place(row)
        key.next_to(ax2.c2p(1000, 3), DL, buff=0.05)
        with self.narrate(
            "Here are two of those assumptions failing. "
            "On the left, samples of 25 whose observations are positively correlated, as clustered data are. "
            "The smooth curve is what σ over root n promises. "
            "The true spread of x̄ is far wider, so an analysis that ignores the correlation reports a standard "
            "error that is too small. "
            "That is the most common way a real study overstates its evidence. "
            "On the right, the running mean of a Cauchy sample, which has no finite variance. "
            "The normal running mean settles down. "
            "The Cauchy one keeps jumping, because its x̄ has the same distribution as a single observation, "
            "however large n is."
        ) as t:
            t.wait_until("On the left")
            self.play(FadeIn(h1), Create(ax1), run_time=0.8)
            t.wait_until("The smooth curve")
            self.play(Create(claim.curve), run_time=0.8)
            t.wait_until("The true spread")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.4)
            self.play(FadeIn(c1), run_time=0.6)
            t.wait_until("On the right")
            self.play(FadeIn(h2), Create(ax2), FadeIn(key), run_time=0.8)
            t.wait_until("The normal running")
            self.play(Create(n_path), run_time=1.6)
            t.wait_until("The Cauchy one")
            self.play(Create(c_path), run_time=2.4)
            self.play(FadeIn(c2), run_time=0.6)

    def worked_size(self):
        self.slide("worked-size", "How many students, and whether to correct", book_section="s-a-worked-example")
        given = kit.prose(r"$N = 12{,}000$ students. Target: mean weekly study hours $\mu$. A pilot suggests "
                          r"$\sigma \approx 6$.", size=th.SIZE_SMALL, color=th.INK_2, width=12.4)
        d = kit.Derivation(
            [
                r"\frac{6}{\sqrt{n}} &\le 0.5",
                r"\sqrt{n} &\ge 12, \quad n \ge 144",
                r"\frac{N - n}{N - 1} &= \frac{11{,}856}{11{,}999} = 0.988",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        drop = kit.prose(r"Sampling fraction 1.2\%. The correction shaves 0.6\% off the standard error: drop it.",
                         size=th.SIZE_SMALL, color=self.color, width=5.4)
        left = VGroup(d, drop).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = kit.axes([0, 400, 50], [0, 1.6, 0.5], width=5.6, height=3.0, x_numbers=[0, 144, 300, 400],
                      x_label="n", y_label=r"\operatorname{SE}")
        for v in (0.5, 1.0, 1.5):
            ax.add(kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(0, v), LEFT, buff=0.14))
        curve = ax.plot(lambda n: 6 / np.sqrt(n), x_range=[15, 400, 1], color=self.color, stroke_width=th.STROKE_CURVE)
        target = DashedLine(ax.c2p(0, 0.5), ax.c2p(400, 0.5), color=th.INK_3, stroke_width=2)
        at = kit.vline(ax, 144, 0.5, color=th.INK_3)
        hit = Dot(ax.c2p(144, 0.5), radius=0.08, color=self.color)
        plot = VGroup(ax, curve, target, at, hit)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.8)
        col = VGroup(given, row).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Now a worked example. A university has twelve thousand students, and you want their mean weekly "
            "study hours. "
            "A pilot study suggests σ is about 6 hours. "
            "You want a standard error of at most half an hour. "
            "So 6 over root n must be at most 0.5, which means root n is at least 12, and n at least 144. "
            "Should you correct for sampling without replacement? "
            "With 144 out of twelve thousand, the sampling fraction is 1.2 percent, and the correction factor is "
            "0.988. "
            "That shaves 0.6 percent off the standard error, so you drop it."
        ) as t:
            self.play(FadeIn(given), run_time=0.8)
            t.wait_until("You want a standard")
            self.play(Create(ax), Create(curve), Create(target), run_time=1.2)
            self.play(d.show(0), run_time=0.8)
            t.wait_until("So 6 over root n")
            self.play(d.show(1), Create(at), FadeIn(hit, scale=0.5), run_time=1.2)
            t.wait_until("With 144 out of")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("That shaves")
            self.play(FadeIn(drop), run_time=0.8)

    def worked_strata(self):
        self.slide("worked-strata", "Stratifying by year of study", book_section="s-a-worked-example")
        given = kit.prose(r"Four years of 3,000 students: $w_h = 0.25$, within-year $\sigma_h \approx 3.5$ "
                          r"(not 6), and $n_h = 36$ in each.", size=th.SIZE_SMALL, color=th.INK_2, width=12.4)
        d = kit.Derivation(
            [
                r"\operatorname{Var}(\bar X_{\text{strat}}) &= \sum_{h=1}^{4} \frac{0.25^2 \times 3.5^2}{36}",
                r"&= 4 \times \frac{0.0625 \times 12.25}{36} = 0.085",
                r"\operatorname{SE} &= \sqrt{0.085} = 0.29",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        ax = kit.axes([-1.6, 1.6, 0.4], [0, 1.45, 0.5], width=5.4, height=2.8, show_y_axis=False,
                      x_numbers=[-1, 0, 1], x_label=r"\bar X - \mu")
        srs = kit.density(ax, lambda x: stats.norm.pdf(x, 0, 0.5), color=th.INK_4, fill_opacity=0.08)
        strat = kit.density(ax, lambda x: stats.norm.pdf(x, 0, 0.2917), color=self.color, fill_opacity=0.18)
        key = kit.legend([(r"\text{simple random, SE } 0.5", th.INK_4), (r"\text{stratified, SE } 0.29", self.color)],
                         size=th.SIZE_LABEL - 2)
        key.next_to(ax, UP, buff=0.1).align_to(ax, LEFT)
        plot = VGroup(ax, srs, strat, key)
        worth = kit.prose(r"A simple random sample would need about 3 times as many students to match.",
                          size=th.SIZE_SMALL, color=self.color, width=5.6)
        left = VGroup(d, worth).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        col = VGroup(given, row).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Now suppose you know every student's year of study, and final-year students study far more. "
            "Split into four strata of three thousand, each with weight a quarter. "
            "Within a year, the standard deviation is near 3.5 hours rather than 6. "
            "Put 36 students in each stratum. "
            "The stratified variance is four times 0.0625 times 12.25, over 36, which is about 0.085. "
            "Its square root is 0.29 hours, against 0.5 for a simple random sample of the same size. "
            "Knowing the year of study before sampling was worth roughly a tripling of the sample size."
        ) as t:
            self.play(FadeIn(given), run_time=0.8)
            t.wait_until("Put 36 students")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The stratified variance")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Its square root")
            self.play(d.show(2), Create(ax), FadeIn(srs), run_time=1.0)
            self.play(FadeIn(strat), FadeIn(key), run_time=1.0)
            t.wait_until("Knowing the year")
            self.play(FadeIn(worth), run_time=0.8)
