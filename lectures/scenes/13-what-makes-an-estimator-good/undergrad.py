"""Chapter 13, undergraduate tier: bias, variance, MSE, efficiency, consistency, method of moments.

Teaches from content/chapters/13-what-makes-an-estimator-good/undergrad.md.
Numbers (checked with numpy/scipy):

- Mean against median, normal population, n = 101, 20000 samples
  (kit.rng(1331)): Var(median)/Var(mean) = 1.56, against the large-sample
  value pi/2 = 1.571 (57% more observations).
- Consistency of sigma-hat^2 = W/n for a normal population with
  sigma^2 = 1, where W = sum (X_i - X-bar)^2 ~ chi^2_{n-1}: bias -1/n,
  variance 2(n-1)/n^2, MSE 2(n-1)/n^2 + 1/n^2. n = 5: bias -0.2, MSE 0.36;
  n = 20: bias -0.05, MSE 0.0975; n = 100: bias -0.01, MSE 0.0199.
- Dividing by n - 1 or n, normal samples of n = 5 with sigma^2 = 1, 20000
  samples (kit.rng(1332)): average S^2 = 1.00, average of the divide-by-n
  version 0.80 (theory (n - 1)/n = 0.8).
- cW family with n = 10 (k = 9): MSE/sigma^4 = 2c^2 k + (ck - 1)^2 is
  0.2222 at c = 1/9 (= 1/(n - 1)), 0.1900 at c = 1/10, and 0.1818 at
  c = 1/11 (= 1/(n + 1)), the minimum. The slide and the narration round
  these to 0.222, 0.190, and 0.182.
- Worked example: rainfall 3.2, 5.1, 2.8, 6.4, 4.0, 3.9; x-bar = 25.4/6 =
  4.233; sum of squared deviations 8.733; sigma-hat^2 = 1.456;
  beta-hat = 0.344; alpha-hat = 12.31; alpha-hat beta-hat = 4.233.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

RAIN = np.array([3.2, 5.1, 2.8, 6.4, 4.0, 3.9])


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "What makes an estimator good, in numbers. "
                "You have several recipes for guessing a parameter. Which do you use?"
            )
        )
        self.already()
        self.bias_variance()
        self.mse()
        self.efficiency()
        self.consistency()
        self.n_minus_one()
        self.mom_general()
        self.biased_family()
        self.mse_curve()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"$\operatorname{MSE} = \operatorname{Var} + \operatorname{Bias}^2$.",
                r"Normal data: the median needs about $57\%$ more observations than the mean.",
                r"$\operatorname{MSE} \to 0$ implies consistency, by Chebyshev.",
                r"Dividing $W$ by $n+1$ beats the unbiased $n-1$ on MSE.",
            ],
            narration=(
                "Here is what to keep. Mean squared error is variance plus squared bias, and it ranks estimators "
                "whether or not they are unbiased. "
                "For normal data, the median needs about 57 percent more observations to match the mean. "
                "If the mean squared error goes to zero, Chebyshev's inequality gives consistency. "
                "And a little bias can buy a bigger cut in variance: for the normal variance, dividing by n plus "
                "1 beats the unbiased choice. "
                "The next chapter meets a single principle that produces an estimator for almost any model."
            ),
            stepping_up=(
                "The postgraduate lecture replaces squared error with a general loss, shows that risk functions "
                "cross, and asks what best can mean."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def already(self):
        self.slide("from-pictures", "From pictures to numbers", book_section="s-what-you-already-know")
        known = kit.bullets(
            [
                r"A statistic $T(X_1,\dots,X_n)$ is a random variable with a sampling distribution.",
                r"For an i.i.d.\ sample, $\mathbb{E}[\bar X] = \mu$ and $\operatorname{Var}(\bar X) = \sigma^2/n$.",
                r"$X_n \xrightarrow{p} c$ means $P(|X_n - c| > \varepsilon) \to 0$ for every $\varepsilon > 0$.",
                r"Chebyshev: $P(|Y - \mathbb{E}[Y]| \ge k) \le \operatorname{Var}(Y)/k^2$.",
            ],
            size=th.SIZE_SMALL,
            width=12.2,
            buff=0.32,
        )
        head = kit.label("You already have", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        goal = kit.callout(
            "note",
            r"The school lecture compared recipes by picture: centred correctly, and how much they scatter. "
            r"This lecture turns both pictures into numbers you can calculate.",
            self.tier,
            width=12.4,
            size=th.SIZE_SMALL,
        )
        col = VGroup(VGroup(head, known).arrange(DOWN, buff=0.3, aligned_edge=LEFT), goal).arrange(
            DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "You already have the tools. "
            "A statistic is a random variable with its own sampling distribution. "
            "The sample mean has mean μ and variance σ² over n. "
            "Convergence in probability means the chance of missing by epsilon goes to zero. "
            "And Chebyshev's inequality bounds that chance by a variance. "
            "The school lecture compared recipes by picture. "
            "This lecture turns both pictures, centring and scatter, into numbers."
        ) as t:
            self.play(FadeIn(head), run_time=0.4)
            for i, cue in enumerate(["A statistic is", "The sample mean has", "Convergence in probability",
                                     "And Chebyshev"]):
                t.wait_until(cue)
                self.play(FadeIn(known[i], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("This lecture turns")
            self.play(FadeIn(goal, shift=UP * 0.1), run_time=0.8)

    def bias_variance(self):
        self.slide("bias-and-variance", "Two ways to miss", book_section="s-bias-variance-and-mean-squared-error")
        ax = kit.axes([0, 10, 1], [0, 0.45, 0.1], width=7.4, height=3.4, show_y_axis=False)
        centre, sd, theta = 5.6, 1.0, 4.4
        dens = kit.density(ax, lambda x: stats.norm.pdf(x, centre, sd), color=self.color, fill_opacity=0.15)
        v_theta = kit.vline(ax, theta, 0.44, color=th.INK_2)
        v_mean = kit.vline(ax, centre, 0.44, color=self.color)
        l_theta = kit.math_label(r"\theta", size=th.SIZE_BODY, color=th.INK_2).next_to(ax.c2p(theta, 0), DOWN, 0.15)
        l_mean = kit.math_label(r"\mathbb{E}[\hat\theta]", size=th.SIZE_LABEL, color=self.color)
        l_mean.next_to(ax.c2p(centre, 0), DOWN, 0.15)
        y_b = ax.c2p(0, 0.44)[1]
        bias = DoubleArrow([ax.c2p(theta, 0)[0], y_b, 0], [ax.c2p(centre, 0)[0], y_b, 0], buff=0,
                           color=th.BAD, stroke_width=4, tip_length=0.18)
        b_lab = kit.prose("bias", size=th.SIZE_SMALL, color=th.BAD, width=None).next_to(bias, UP, buff=0.08)
        y_s = ax.c2p(0, stats.norm.pdf(centre + sd, centre, sd))[1]
        spread = DoubleArrow([ax.c2p(centre - sd, 0)[0], y_s, 0], [ax.c2p(centre + sd, 0)[0], y_s, 0], buff=0,
                             color=self.colors[1], stroke_width=4, tip_length=0.18)
        s_lab = kit.prose("spread", size=th.SIZE_SMALL, color=self.colors[1], width=None)
        s_lab.next_to(spread, RIGHT, buff=0.15)
        cap = kit.prose(r"sampling distribution of $\hat\theta$", size=th.SIZE_LABEL, color=self.color, width=None)
        cap.move_to(ax.c2p(8.3, 0.15))
        plot = VGroup(ax, dens, v_theta, v_mean, l_theta, l_mean, bias, b_lab, spread, s_lab, cap)
        defs = VGroup(
            kit.formula(r"\operatorname{Bias}(\hat\theta) = \mathbb{E}[\hat\theta] - \theta", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\operatorname{Var}(\hat\theta) = \mathbb{E}\big[(\hat\theta - \mathbb{E}[\hat\theta])^2\big]",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"Unbiased: $\operatorname{Bias}(\hat\theta) = 0$.", size=th.SIZE_SMALL, color=th.INK_3,
                      width=None),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, defs).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "An estimator θ hat of a parameter θ can miss in two distinct ways. "
            "Here is its sampling distribution. "
            "The bias is the gap between where the estimator points on average and the truth: the expected "
            "value of θ hat, minus θ. "
            "The variance is how much it moves from sample to sample around its own average. "
            "An estimator is unbiased exactly when its bias is zero."
        ) as t:
            t.wait_until("Here is its")
            self.play(Create(ax), FadeIn(dens), FadeIn(cap), Create(v_theta), FadeIn(l_theta), run_time=1.1)
            t.wait_until("The bias is")
            self.play(Create(v_mean), FadeIn(l_mean), GrowFromCenter(bias), FadeIn(b_lab), Write(defs[0]),
                      run_time=1.2)
            t.wait_until("The variance is")
            self.play(GrowFromCenter(spread), FadeIn(s_lab), Write(defs[1]), run_time=1.2)
            t.wait_until("An estimator is unbiased")
            self.play(FadeIn(defs[2]), run_time=0.6)

    def mse(self):
        self.slide("mse", "Mean squared error: one number", book_section="s-bias-variance-and-mean-squared-error")
        d = kit.Derivation(
            [
                r"\operatorname{MSE}(\hat\theta) &= \mathbb{E}\big[(\hat\theta - \theta)^2\big]",
                r"&= \mathbb{E}\Big[\big((\hat\theta - \mathbb{E}[\hat\theta]) + (\mathbb{E}[\hat\theta] - \theta)\big)^2\Big]",
                r"&= \operatorname{Var}(\hat\theta) + 2(\mathbb{E}[\hat\theta] - \theta)\,"
                r"\underbrace{\mathbb{E}\big[\hat\theta - \mathbb{E}[\hat\theta]\big]}_{=\,0} + "
                r"\operatorname{Bias}(\hat\theta)^2",
                r"&= \operatorname{Var}(\hat\theta) + \operatorname{Bias}(\hat\theta)^2",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.42,
        )
        note = kit.prose(r"For an unbiased estimator, MSE and variance coincide. Once bias enters, MSE is the number "
                         r"that ranks estimators fairly.", size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        col = VGroup(d, note).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The mean squared error combines the two. "
            "It is the expected squared distance from θ hat to the truth. "
            "Add and subtract the estimator's own mean inside the square. "
            "Expanding gives three terms. "
            "The cross term carries the expected deviation of θ hat from its own mean, which is zero by "
            "definition, so it vanishes. "
            "What remains is the variance plus the squared bias. "
            "For an unbiased estimator the two coincide. "
            "Once bias enters, mean squared error is the number that ranks estimators fairly."
        ) as t:
            t.wait_until("It is the expected")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Add and subtract")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Expanding gives")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("What remains")
            self.play(d.show(3), run_time=1.0)
            self.play(Circumscribe(d.lines[3], color=self.color, buff=0.12), run_time=1.0)
            t.wait_until("For an unbiased")
            self.play(FadeIn(note), run_time=0.7)

    def efficiency(self):
        self.slide("efficiency", "The mean against the median, with a number",
                   book_section="s-relative-efficiency-and-the-mean-versus-the-median")
        defn = kit.formula(r"\operatorname{eff}(\hat\theta_1, \hat\theta_2) = "
                           r"\frac{\operatorname{MSE}(\hat\theta_2)}{\operatorname{MSE}(\hat\theta_1)}",
                           size=th.SIZE_MATH_SMALL)
        normal = kit.formula(r"\operatorname{eff}(\bar X, \text{median}) = \frac{(\pi/2)\,\sigma^2/n}{\sigma^2/n} = "
                             r"\frac{\pi}{2} \approx 1.571", size=th.SIZE_MATH_SMALL)
        n = 101
        r = kit.rng(1331)
        x = r.normal(0, 1, (20000, n))
        means, meds = x.mean(axis=1), np.median(x, axis=1)
        ratio = float(meds.var() / means.var())
        ax = kit.axes([-0.45, 0.45, 0.15], [0, 4.6, 1], width=6.2, height=3.0, show_y_axis=False,
                      x_numbers=[-0.3, 0, 0.3], decimals=1)
        edges = np.arange(-0.45, 0.4501, 0.025)
        c1, _ = np.histogram(means, bins=edges)
        c2, _ = np.histogram(meds, bins=edges)
        h1 = kit.bars(ax, edges, c1 / (len(means) * 0.025), color=self.color, fill_opacity=0.25)
        h2 = kit.bars(ax, edges, c2 / (len(meds) * 0.025), color=th.TEAL, fill_opacity=0.0, stroke=2.5)
        key = kit.legend([(r"\bar X", self.color), (r"\text{median}", th.TEAL)])
        key.move_to(ax.c2p(0.33, 3.6))
        cap = kit.prose(rf"$N(0,1)$, $n = {n}$: variance ratio ${ratio:.2f}$", size=th.SIZE_LABEL, color=th.INK_3,
                        width=None)
        cap.next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        plot = VGroup(ax, h1, h2, key, cap)
        side = VGroup(
            kit.prose(r"Both unbiased by symmetry, so the ratio is a ratio of variances.", size=th.SIZE_SMALL,
                      width=4.8),
            kit.prose(r"The median needs about $57\%$ more observations to match the mean.", size=th.SIZE_SMALL,
                      color=self.color, width=4.8),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        col = VGroup(VGroup(defn, normal).arrange(RIGHT, buff=0.8), row).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "To compare two estimators, take the ratio of their mean squared errors: the relative efficiency. "
            "A value above one says the first estimator has the smaller error. "
            "For a normal population, x̄ has variance σ² over n. "
            "The median is also unbiased by symmetry, and its large-sample variance is π over 2 times σ² over n. "
            "So the efficiency of the mean relative to the median is π over 2, about 1.571. "
            "A simulation with samples of 101 gives a ratio of 1.56, close to the limit. "
            "Under normality, the median needs about 57 percent more observations to match the mean."
        ) as t:
            self.play(Write(defn), run_time=1.2)
            t.wait_until("For a normal population")
            self.play(Create(ax), FadeIn(h1), FadeIn(key), run_time=1.0)
            t.wait_until("The median is also")
            self.play(LaggedStart(*[Create(b) for b in h2], lag_ratio=0.02), FadeIn(side[0]), run_time=1.2)
            t.wait_until("So the efficiency")
            self.play(Write(normal), run_time=1.2)
            t.wait_until("A simulation")
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("Under normality")
            self.play(FadeIn(side[1]), run_time=0.6)

    def consistency(self):
        self.slide("consistency", "Consistency, from the mean squared error", book_section="s-consistency")
        d = kit.formula(r"P(|\hat\theta_n - \theta| \ge \varepsilon) \le \frac{\operatorname{MSE}(\hat\theta_n)}"
                        r"{\varepsilon^2}", size=th.SIZE_MATH_SMALL)
        sub = kit.prose(r"$\operatorname{MSE} \to 0$, that is variance and bias both $\to 0$, gives "
                        r"$\hat\theta_n \xrightarrow{p} \theta$.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        ax = kit.axes([0, 2.5, 0.5], [0, 4.2, 1], width=6.6, height=3.0, show_y_axis=False,
                      x_numbers=[0, 0.5, 1, 1.5, 2, 2.5], decimals=1)
        truth = kit.vline(ax, 1.0, 4.1, color=th.INK_3)
        t_lab = kit.math_label(r"\sigma^2 = 1", size=th.SIZE_LABEL, color=th.INK_3).next_to(truth, UP, buff=0.08)
        curves = VGroup()
        cols = [self.colors[1], self.colors[2], self.color]
        for m, c in zip((5, 20, 100), cols):
            curves.add(kit.density(ax, lambda v, m=m: stats.chi2.pdf(v * m, m - 1) * m, x_range=[0.005, 2.5],
                                   color=c, fill_opacity=0.08))
        key = kit.legend([(r"n = 5", cols[0]), (r"n = 20", cols[1]), (r"n = 100", cols[2])])
        key.move_to(ax.c2p(2.05, 3.0))
        cap = kit.prose(r"$\hat\sigma^2 = W/n$, normal data: biased low for every $n$, yet consistent.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        cap.next_to(ax, UP, buff=0.5).align_to(ax, LEFT)
        plot = VGroup(ax, truth, t_lab, curves, key, cap)
        tab = kit.table([["$5$", "$-0.20$", "$0.36$"], ["$20$", "$-0.05$", "$0.0975$"], ["$100$", "$-0.01$", "$0.0199$"]],
                        header=["$n$", "bias", "MSE"], align=["r", "r", "r"], size=th.SIZE_SMALL)
        se = kit.prose(r"$\operatorname{SE}(\hat\theta) = \sqrt{\operatorname{Var}(\hat\theta)}$; in practice "
                       r"report $\widehat{\operatorname{SE}}(\bar X) = S/\sqrt n$.", size=th.SIZE_SMALL, color=th.INK_2,
                       width=4.6)
        side = VGroup(tab, se).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        col = VGroup(VGroup(d, sub).arrange(DOWN, buff=0.2), row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "An estimator is consistent if it converges in probability to θ as n grows. "
            "Mean squared error gives a direct check. "
            "Chebyshev's inequality bounds the chance of missing by epsilon by the mean squared error over "
            "epsilon squared. "
            "So if the mean squared error goes to zero, the estimator is consistent. "
            "That needs both the variance and the bias to vanish, even if neither is zero at any finite n. "
            "The divide-by-n variance estimator shows this: it is biased low for every n, but the bias and the "
            "variance both shrink, and it piles onto σ². "
            "The standard error is the square root of an estimator's variance. "
            "For the mean, you report the estimated version, S over root n."
        ) as t:
            t.wait_until("Chebyshev's inequality")
            self.play(Write(d), run_time=1.2)
            t.wait_until("So if the mean")
            self.play(FadeIn(sub), run_time=0.6)
            t.wait_until("The divide-by-n")
            self.play(Create(ax), Create(truth), FadeIn(t_lab), FadeIn(cap), run_time=0.8)
            for i, c in enumerate(curves):
                anims = [FadeIn(c), FadeIn(key[i]), FadeIn(VGroup(*tab.cells[i + 1]))]
                if i == 0:
                    anims += [FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0]))]
                self.play(*anims, run_time=0.8)
            t.wait_until("The standard error")
            self.play(FadeIn(se), run_time=0.7)

    def n_minus_one(self):
        self.slide("n-minus-one", "Why S² divides by n − 1", book_section="s-why-s-2-divides-by-n-1")
        d = kit.Derivation(
            [
                r"\sum_{i=1}^n (X_i - \bar X)^2 &= \sum_{i=1}^n (X_i - \mu)^2 - n(\bar X - \mu)^2",
                r"\mathbb{E}\Big[\sum_{i=1}^n (X_i - \bar X)^2\Big] &= n\sigma^2 - n\operatorname{Var}(\bar X) "
                r"= n\sigma^2 - \sigma^2",
                r"&= (n-1)\,\sigma^2",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.42,
        )
        r = kit.rng(1332)
        x = r.normal(0, 1, (20000, 5))
        s2 = float(x.var(axis=1, ddof=1).mean())
        sh = float(x.var(axis=1).mean())
        ax = kit.axes([0, 2, 1], [0, 1.2, 0.2], width=3.4, height=2.6, show_y_axis=False)
        b1 = Rectangle(width=0.8, height=ax.c2p(0, s2)[1] - ax.c2p(0, 0)[1], fill_color=self.color, fill_opacity=0.5,
                       stroke_width=0).move_to(ax.c2p(0.5, s2 / 2))
        b2 = Rectangle(width=0.8, height=ax.c2p(0, sh)[1] - ax.c2p(0, 0)[1], fill_color=self.colors[1],
                       fill_opacity=0.5, stroke_width=0).move_to(ax.c2p(1.5, sh / 2))
        one = DashedLine(ax.c2p(0, 1), ax.c2p(2, 1), color=th.INK_3, stroke_width=2)
        one_lab = kit.math_label(r"\sigma^2 = 1", size=th.SIZE_LABEL, color=th.INK_3).next_to(one, RIGHT, 0.1)
        v1 = kit.math_label(rf"{s2:.2f}", size=th.SIZE_LABEL, color=self.color).next_to(b1, DOWN, 0.15)
        v2 = kit.math_label(rf"{sh:.2f}", size=th.SIZE_LABEL, color=self.colors[1]).next_to(b2, DOWN, 0.15)
        n1 = kit.math_label(r"\div (n-1)", size=th.SIZE_LABEL, color=self.color).next_to(v1, DOWN, 0.12)
        n2 = kit.math_label(r"\div n", size=th.SIZE_LABEL, color=self.colors[1]).next_to(v2, DOWN, 0.12)
        cap = kit.prose(r"Average over 20{,}000 normal samples, $n = 5$", size=th.SIZE_LABEL, color=th.INK_3,
                        width=3.6)
        bars = VGroup(ax, b1, b2, one, one_lab, v1, v2, n1, n2)
        right = VGroup(cap, bars).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        concl = kit.prose(r"Dividing by $n$ gives expectation $(n-1)\sigma^2/n$: biased low by a factor that tends to "
                          r"$1$ but never equals it.", size=th.SIZE_SMALL, color=th.INK_3, width=7.4)
        left = VGroup(d, concl).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Now the bias of S². "
            "Split the sum of squared deviations from x̄ into deviations from μ, minus n times the squared "
            "error of x̄. "
            "Take expectations. "
            "The first part has expectation n σ². "
            "The second is n times the variance of x̄, which is σ². "
            "So the expected sum of squares is n minus 1 times σ², and dividing by n minus 1 makes S² unbiased. "
            "Dividing by n instead is biased low, by a factor n minus 1 over n. "
            "With samples of 5, the two versions average 1.00 and 0.80."
        ) as t:
            t.wait_until("Split the sum")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Take expectations")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("So the expected")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Dividing by n instead")
            self.play(FadeIn(concl), run_time=0.7)
            t.wait_until("With samples of 5")
            self.play(FadeIn(cap), Create(one), FadeIn(one_lab), GrowFromEdge(b1, DOWN), GrowFromEdge(b2, DOWN),
                      FadeIn(v1), FadeIn(v2), FadeIn(n1), FadeIn(n2), run_time=1.2)

    def mom_general(self):
        self.slide("method-of-moments", "The method of moments, in general",
                   book_section="s-method-of-moments-in-general")
        rule = kit.formula(r"m_j = \frac1n\sum_{i=1}^n x_i^j = \mu_j(\hat\theta), \qquad j = 1,\dots,k",
                           size=th.SIZE_MATH_SMALL)
        sub = kit.prose(r"$k$ parameters, so match the first $k$ moments $\mu_j(\theta) = \mathbb{E}[X^j]$.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=None)
        head = kit.label("Gamma(α, β)", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        d = kit.Derivation(
            [
                r"\mu_1 &= \alpha\beta, \qquad \mu_2 = \alpha\beta^2 + (\alpha\beta)^2",
                r"\bar x &= \hat\alpha\hat\beta, \qquad \hat\sigma^2 = m_2 - m_1^2 = \hat\alpha\hat\beta^2",
                r"\hat\beta &= \frac{\hat\sigma^2}{\bar x}, \qquad \hat\alpha = \frac{\bar x^2}{\hat\sigma^2}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.42,
        )
        note = kit.prose(r"The moment equations give the divide-by-$n$ variance $\hat\sigma^2$, not $s^2$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(VGroup(rule, sub).arrange(DOWN, buff=0.2), VGroup(head, d).arrange(DOWN, buff=0.3,
                                                                                           aligned_edge=LEFT),
                     note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "With k unknown parameters, the method of moments matches the first k sample moments to their "
            "population formulas, and solves the system. "
            "For the gamma distribution with shape α and scale β, the first two raw moments are α β and "
            "α β² plus α β, squared. "
            "Matching them, and writing σ hat squared for the second moment minus the first squared, gives "
            "two equations. "
            "Divide one by the other to find β hat, then substitute back for α hat. "
            "The moment equations produce the divide-by-n variance, not s squared."
        ) as t:
            self.play(Write(rule), FadeIn(sub), run_time=1.4)
            t.wait_until("For the gamma")
            self.play(FadeIn(head), d.show(0), run_time=1.0)
            t.wait_until("Matching them")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Divide one by")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The moment equations")
            self.play(FadeIn(note), run_time=0.6)

    def biased_family(self):
        self.slide("biased-family", "A biased estimator that wins",
                   book_section="s-an-example-where-a-biased-estimator-beats-the-unbiased-one")
        setup = kit.prose(r"Estimate $\sigma^2$ by $\hat\theta_c = cW$, with $W = \sum_i (X_i - \bar X)^2$. Normal "
                          r"data: $W/\sigma^2 \sim \chi^2_{n-1}$, so $\mathbb{E}[W] = (n-1)\sigma^2$ and "
                          r"$\operatorname{Var}(W) = 2(n-1)\sigma^4$.", size=th.SIZE_SMALL, width=12.4)
        d = kit.Derivation(
            [
                r"\operatorname{Bias} &= c(n-1)\sigma^2 - \sigma^2, \qquad \operatorname{Var} = 2c^2(n-1)\sigma^4",
                r"\operatorname{MSE}(c) &= 2c^2k\sigma^4 + (ck-1)^2\sigma^4, \qquad k = n - 1",
                r"\frac{d}{dc}\operatorname{MSE} = 0 &\iff c^*(k+2) = 1 \iff c^* = \frac{1}{n+1}",
                r"\operatorname{MSE}(c^*) &= \frac{2\sigma^4}{n+1} < \frac{2\sigma^4}{n-1} = \operatorname{MSE}(S^2)",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.38,
        )
        col = VGroup(setup, d).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Here is a biased estimator that beats the unbiased one. "
            "Estimate σ² by c times W, the sum of squared deviations, for a constant c you choose. "
            "Under normality, W over σ² is chi-square with n minus 1 degrees of freedom, which gives its mean "
            "and variance. "
            "The bias and variance of c W follow directly. "
            "Write k for n minus 1, and collect the mean squared error as a function of c. "
            "Differentiate and set it to zero: the best c is one over n plus 1. "
            "Its mean squared error is 2 σ to the fourth over n plus 1, smaller than the 2 σ to the fourth over "
            "n minus 1 of the unbiased S², for every finite n."
        ) as t:
            t.wait_until("Estimate σ² by")
            self.play(FadeIn(setup), run_time=0.8)
            t.wait_until("The bias and variance")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Write k for")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Differentiate")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Its mean squared")
            self.play(d.show(3), run_time=1.0)

    def mse_curve(self):
        self.slide("mse-curve", "Trading a little bias for less variance",
                   book_section="s-an-example-where-a-biased-estimator-beats-the-unbiased-one")
        k = 9
        ax = kit.axes([0.06, 0.14, 0.01], [0, 0.4, 0.1], width=7.0, height=3.6,
                      y_numbers=[0, 0.1, 0.2, 0.3, 0.4], decimals=1)
        for v, txt in [(1 / 11, r"\tfrac{1}{11}"), (1 / 9, r"\tfrac{1}{9}")]:
            ax.add(kit.math_label(txt, size=th.SIZE_LABEL).next_to(ax.c2p(v, 0), DOWN, buff=0.18))
        ax.add(kit.math_label("c", size=th.SIZE_LABEL).next_to(ax.c2p(0.14, 0), DOWN, buff=0.25))
        mse = lambda c: 2 * c * c * k + (c * k - 1) ** 2
        var = lambda c: 2 * c * c * k
        b2 = lambda c: (c * k - 1) ** 2
        total = ax.plot(mse, x_range=[0.06, 0.135], color=self.color, stroke_width=th.STROKE_CURVE)
        vcurve = ax.plot(var, x_range=[0.06, 0.135], color=self.colors[1], stroke_width=2.5)
        bcurve = ax.plot(b2, x_range=[0.06, 0.135], color=self.colors[2], stroke_width=2.5)
        dots = VGroup(*[Dot(ax.c2p(c, mse(c)), radius=0.08, color=col)
                        for c, col in [(1 / 9, th.INK_2), (1 / 10, th.INK_3), (1 / 11, self.color)]])
        key = kit.legend([(r"\operatorname{MSE}/\sigma^4", self.color), (r"\operatorname{Var}/\sigma^4", self.colors[1]),
                          (r"\operatorname{Bias}^2/\sigma^4", self.colors[2])])
        plot = VGroup(ax, total, vcurve, bcurve, dots)
        tab = kit.table([[r"$S^2$", r"$1/9$", "$0.222$"], [r"divide by $n$", r"$1/10$", "$0.190$"],
                         [r"divide by $n + 1$", r"$1/11$", "$0.182$"]],
                        header=["", "$c$", r"$\operatorname{MSE}/\sigma^4$"], align=["l", "c", "r"], size=th.SIZE_SMALL)
        cap = kit.prose(r"$n = 10$. Shrinking $c$ below $1/(n-1)$ adds a little squared bias and removes more "
                        r"variance.", size=th.SIZE_SMALL, color=th.INK_3, width=4.8)
        side = VGroup(key, tab, cap).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Here is the trade-off for samples of 10. "
            "As c shrinks, the variance falls, and the squared bias rises from zero. "
            "Their sum, the mean squared error, is 0.222 for the unbiased choice, one over 9. "
            "Dividing by n gives 0.190. "
            "Dividing by n plus 1, one over 11, gives the minimum, 0.182. "
            "A little bias bought a bigger cut in variance."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("As c shrinks")
            self.play(Create(vcurve), Create(bcurve), FadeIn(key[1]), FadeIn(key[2]), run_time=1.4)
            t.wait_until("Their sum")
            self.play(Create(total), FadeIn(key[0]), run_time=1.0)
            self.play(FadeIn(dots[0]), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("Dividing by n gives")
            self.play(FadeIn(dots[1]), FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("Dividing by n plus")
            self.play(FadeIn(dots[2]), FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("A little bias")
            self.play(FadeIn(cap), run_time=0.7)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Finite variance.} For a Cauchy population MSE is undefined, and $\bar X$ is no more precise "
                r"than one observation.",
                r"\textbf{Normality, for $c^* = 1/(n+1)$.} Elsewhere the best $c$ shifts; the lesson survives.",
                r"\textbf{The median's $(\pi/2)\sigma^2/n$ is a large-sample result}, and needs a positive, smooth "
                r"density at the median.",
                r"\textbf{Moments must exist and be invertible} for the method of moments.",
                r"\textbf{Consistency is about the limit}, not about your $n$.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five assumptions carried these results. "
            "Everything needs a finite variance; for a Cauchy population, mean squared error is undefined. "
            "The optimal constant one over n plus 1 relies on normality, though the lesson that some bias can "
            "pay survives. "
            "The median's variance is a large-sample approximation, and it needs a smooth, positive density at "
            "the median. "
            "The method of moments needs moments that exist and equations that can be solved. "
            "And consistency says nothing about how large the error is at the n you actually have."
        ) as t:
            for i, cue in enumerate(["Everything needs", "The optimal constant", "The median's variance",
                                     "The method of moments needs", "And consistency"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "Fitting a gamma to six days of rain", book_section="s-a-worked-example")
        xb, v = float(RAIN.mean()), float(RAIN.var())
        beta, alpha = v / xb, xb ** 2 / v
        given = kit.prose(r"Rainfall in mm, modelled as Gamma$(\alpha, \beta)$: $3.2,\ 5.1,\ 2.8,\ 6.4,\ 4.0,\ 3.9$.",
                          size=th.SIZE_SMALL, width=12.4)
        d = kit.Derivation(
            [
                r"\bar x &= 25.4/6 \approx 4.233",
                r"\hat\sigma^2 &= 8.733/6 \approx 1.456",
                r"\hat\beta &= 1.456/4.233 \approx 0.344",
                r"\hat\alpha &= 4.233^2/1.456 \approx 12.31",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.38,
        )
        ax = kit.axes([0, 8, 1], [0, 0.4, 0.1], width=5.8, height=3.0, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8])
        fit = kit.density(ax, lambda x: stats.gamma.pdf(x, alpha, scale=beta), x_range=[0.01, 8], color=self.color,
                          fill_opacity=0.12)
        dots = kit.dots_on_axis(ax, RAIN, color=self.colors[1], radius=0.08, y=0.012)
        lab = kit.math_label(r"\text{Gamma}(12.3,\ 0.34)", size=th.SIZE_LABEL, color=self.color)
        lab.move_to(ax.c2p(6.6, 0.25))
        plot = VGroup(ax, fit, dots, lab)
        check = kit.prose(r"Check: $\hat\alpha\hat\beta \approx 4.23 = \bar x$, as the first equation demands.",
                          size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        row = VGroup(d, plot).arrange(RIGHT, buff=0.8)
        col = VGroup(given, row, check).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Six days of rainfall are modelled as draws from a gamma distribution. "
            "Step one: the sample mean is 25.4 over 6, about 4.233. "
            "Step two: the squared deviations sum to 8.733, so the divide-by-n variance is about 1.456. "
            "Step three: β hat is 1.456 over 4.233, about 0.344. "
            "And α hat is 4.233 squared over 1.456, about 12.31. "
            "The fitted gamma has shape near 12.3 and scale near 0.34 millimetres. "
            "Their product recovers the sample mean, as the first moment equation guarantees."
        ) as t:
            self.play(FadeIn(given), Create(ax), LaggedStart(*[FadeIn(p, scale=0.5) for p in dots], lag_ratio=0.1),
                      run_time=1.2)
            t.wait_until("Step one")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("Step two")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("Step three")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("And α hat")
            self.play(d.show(3), run_time=0.8)
            t.wait_until("The fitted gamma")
            self.play(FadeIn(fit), FadeIn(lab), run_time=1.0)
            t.wait_until("Their product")
            self.play(FadeIn(check), run_time=0.6)
