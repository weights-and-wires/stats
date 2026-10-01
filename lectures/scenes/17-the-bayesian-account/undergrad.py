"""Chapter 17, undergraduate tier: posterior densities, conjugacy, and summaries.

Teaches from content/chapters/17-the-bayesian-account/undergrad.md. Numbers
(checked with scipy):

- Coin illustration: Beta(2, 2) prior, 8 heads in 10 tosses, posterior
  Beta(10, 4) with mean 10/14 = 0.714.
- Normal-normal illustration: mu_0 = 0, tau_0 = 1, sigma = 2, n = 4,
  xbar = 1.5. Prior precision 1, data precision n/sigma^2 = 1, so
  mu_n = 0.75 and tau_n^2 = 0.5. Prior weight 1/(1 + n/4): 0.8 at n = 1,
  0.5 at n = 4, 0.2 at n = 16, 0.038 at n = 100; posterior sd 0.894,
  0.707, 0.447, 0.196.
- Gamma-Poisson illustration: Gamma(2, 1) prior, counts 3, 1, 4, 2, 5
  (s = 15, n = 5), posterior Gamma(17, 6) with mean 2.83.
- Confidence picture (kit.rng(1711)): 12 samples of n = 60 from p = 0.82,
  each with phat +- 1.96 sqrt(phat(1 - phat)/60); 11 cover 0.82, 1 misses.
- Skewed posterior Beta(3, 10): mean 0.231, median 0.217, mode 2/11 = 0.182.
- Worked example: Beta(15, 5) prior (mean 0.75), x = 34 of n = 40
  (xhat = 0.85), posterior Beta(49, 11): mean 49/60 = 0.817, equal-tailed
  95% credible interval (0.710, 0.903). The tier prints "roughly
  (0.72, 0.90)"; the computed equal-tailed interval is shown as
  (0.71, 0.90).
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


def scaled(f, xs, peak):
    """f rescaled so its maximum over xs is `peak`: for drawing a likelihood beside densities."""
    m = max(f(x) for x in xs)
    return lambda x: f(x) * peak / m


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "The Bayesian account, with densities. What changes when the parameter itself has a distribution?"
            )
        )
        self.continuous()
        self.normalising()
        self.beta_binomial()
        self.normal_normal()
        self.gamma_poisson()
        self.squared_error()
        self.three_summaries()
        self.credible_vs_confidence()
        self.prior_fades()
        self.improper()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"$\pi(\theta \mid x) \propto L(\theta \mid x)\,\pi(\theta)$: recognise the kernel.",
                r"Conjugate pairs update by arithmetic on parameters.",
                r"Mean, median, mode: the best guess under three losses.",
                r"The prior's weight shrinks like $1/n$.",
            ],
            narration=(
                "Here is what to keep. The posterior is proportional to the likelihood times the prior, and you "
                "find it by recognising a named kernel. "
                "Conjugate pairs turn the update into arithmetic on parameters. "
                "The posterior mean, median, and mode are the best single guesses under three different losses. "
                "And the prior's weight shrinks like one over n, so with enough data the posterior forgets it. "
                "The next chapter turns to a different question: whether there is anything there at all."
            ),
            stepping_up=(
                "The postgraduate lecture derives Bayes estimators from decision theory, connects them to "
                "admissibility, and explains why the sample mean is inadmissible in three or more dimensions."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def continuous(self):
        self.slide("continuous", "From a table to a density", book_section="s-bayes-theorem-for-a-continuous-parameter")
        xs = np.linspace(0.001, 0.999, 400)
        ax = kit.axes([0, 1, 0.1], [0, 3.6, 1], width=8.4, height=3.8, show_y_axis=False,
                      x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0], decimals=1, x_label=r"\theta")
        bars = VGroup()
        for x, h in zip([0.3, 0.5, 0.7], [0.25, 0.5, 0.25]):
            p0, p1 = ax.c2p(x - 0.05, 0), ax.c2p(x + 0.05, h * 4)
            bars.add(Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=self.colors[1],
                               fill_opacity=0.5, stroke_width=0).move_to((p0 + p1) / 2))
        prior = kit.density(ax, lambda x: stats.beta.pdf(x, 2, 2), color=self.colors[1], fill_opacity=0.12)
        lik = kit.density(ax, scaled(lambda x: x ** 8 * (1 - x) ** 2, xs, 2.6), color=self.colors[2], fill_opacity=0)
        post = kit.density(ax, lambda x: stats.beta.pdf(x, 10, 4), color=self.color, fill_opacity=0.18)
        key = kit.legend([(r"\text{prior } \pi(\theta)", self.colors[1]),
                          (r"\text{likelihood } L(\theta \mid x)", self.colors[2]),
                          (r"\text{posterior } \pi(\theta \mid x)", self.color)])
        plot = VGroup(ax, bars, prior, lik, post)
        row = VGroup(plot, key).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The school tier allowed only three values for a coin's bias. "
            "Almost no real parameter comes with a short list. "
            "So replace the table with a prior density over every value from 0 to 1. "
            "Here the prior is a gentle hump centred on a half. "
            "The likelihood of 8 heads in 10 tosses is now a curve over θ, peaking at 0.8. "
            "Multiply the two, point by point, and rescale: the result is the posterior density. "
            "It is the same idea as the table, carried through without the shortcut."
        ) as t:
            self.play(Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.2), run_time=1.2)
            t.wait_until("So replace")
            self.play(FadeOut(bars), FadeIn(prior), FadeIn(key[0]), run_time=1.2)
            t.wait_until("The likelihood of 8")
            self.play(Create(lik.curve), FadeIn(key[1]), run_time=1.2)
            t.wait_until("Multiply the two")
            self.play(FadeIn(post), FadeIn(key[2]), run_time=1.4)

    def normalising(self):
        self.slide("posterior-density", "The posterior density", book_section="s-bayes-theorem-for-a-continuous-parameter")
        f = kit.formula(r"\pi(\theta \mid x)", r"=", r"\frac{L(\theta \mid x)\,\pi(\theta)}{m(x)},", r"\qquad",
                        r"m(x) = \int_\Theta L(\theta \mid x)\,\pi(\theta)\,d\theta")
        f[4].set_color(th.INK_3)
        b = Brace(f[4], DOWN, color=th.INK_4)
        bn = kit.prose("marginal likelihood: free of $\\theta$", size=th.SIZE_SMALL, color=th.INK_3,
                       width=None).next_to(b, DOWN, buff=0.12)
        prop = kit.formula(r"\pi(\theta \mid x) \propto L(\theta \mid x)\,\pi(\theta)", color=self.color)
        how = kit.callout("note", r"Recognise the right-hand side as the \textbf{kernel} of a named density, and read "
                          r"off its parameters. You almost never compute $m(x)$ directly.", self.tier,
                          width=11.5, size=th.SIZE_SMALL)
        col = VGroup(VGroup(f, b, bn), prop, how).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Treat θ as a random variable with a prior density π. "
            "Bayes' theorem gives the posterior density: the likelihood times the prior, divided by m of x. "
            "m of x is the marginal likelihood, the integral that makes the posterior integrate to 1. "
            "It does not depend on θ. "
            "So all the information about θ sits in the proportionality: the posterior is proportional to the "
            "likelihood times the prior. "
            "In practice you recognise that product as the kernel of a named density, and read off its "
            "parameters."
        ) as t:
            t.wait_until("Bayes' theorem")
            self.play(Write(f[0:3]), run_time=1.4)
            t.wait_until("m of x is")
            self.play(Write(f[4]), run_time=1.2)
            t.wait_until("It does not depend")
            self.play(GrowFromCenter(b), FadeIn(bn), run_time=0.7)
            t.wait_until("So all the information")
            self.play(Write(prop), run_time=1.2)
            t.wait_until("In practice")
            self.play(FadeIn(how, shift=UP * 0.1), run_time=0.8)

    def beta_binomial(self):
        self.slide("beta-binomial", "Beta prior, binomial data", book_section="s-conjugate-families")
        d = kit.Derivation(
            [
                r"\pi(\theta \mid x) &\propto \theta^x(1-\theta)^{n-x} \cdot \theta^{a-1}(1-\theta)^{b-1}",
                r"&= \theta^{a+x-1}(1-\theta)^{b+n-x-1}",
                r"\theta \mid x &\sim \text{Beta}(a+x,\ b+n-x)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        tag_l = kit.prose("likelihood", size=th.SIZE_LABEL, color=self.colors[2], width=None)
        tag_p = kit.prose("prior", size=th.SIZE_LABEL, color=self.colors[1], width=None)
        counts = kit.table(
            [["prior", "$a = 2$", "$b = 2$"], ["data", "$x = 8$", "$n - x = 2$"], ["posterior", "$10$", "$4$"]],
            header=["", "successes", "failures"], align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        cap = kit.prose(r"$a$ and $b$ act as prior counts, added to the observed counts.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=5.4)
        right = VGroup(counts, cap).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(d, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        line0 = d.lines[0]
        tag_l.next_to(line0[1], UP, buff=0.15).align_to(line0[1], LEFT).shift(RIGHT * 0.35)
        tag_p.next_to(line0[1], UP, buff=0.15).align_to(line0[1], RIGHT)
        with self.narrate(
            "A prior is conjugate to a likelihood when the posterior lands in the same family as the prior. "
            "Then updating is arithmetic on parameters, not an integral. "
            "Take a beta prior with parameters a and b, and binomial data with x successes in n trials. "
            "Multiply the likelihood by the prior, and the powers of θ and of 1 minus θ add. "
            "That is the kernel of another beta density, with parameters a plus x, and b plus n minus x. "
            "So a and b behave like prior counts of successes and failures. "
            "For the coin, a beta 2, 2 prior and 8 heads in 10 give a beta 10, 4 posterior."
        ) as t:
            t.wait_until("Multiply the likelihood")
            self.play(d.show(0), FadeIn(tag_l), FadeIn(tag_p), run_time=1.2)
            self.play(d.show(1), run_time=1.0)
            t.wait_until("That is the kernel")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("So a and b")
            self.play(FadeIn(counts.rules), FadeIn(VGroup(*counts.cells[0])), FadeIn(VGroup(*counts.cells[1])),
                      FadeIn(cap), run_time=0.9)
            t.wait_until("For the coin")
            self.play(FadeIn(VGroup(*counts.cells[2])), run_time=0.6)
            self.play(FadeIn(VGroup(*counts.cells[3]), shift=DOWN * 0.1), run_time=0.7)

    def normal_normal(self):
        self.slide("normal-normal", "Normal prior, normal data", book_section="s-conjugate-families")
        f1 = kit.formula(r"\mu_n = \frac{\mu_0/\tau_0^2 + n\bar x/\sigma^2}{1/\tau_0^2 + n/\sigma^2}",
                         size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\frac{1}{\tau_n^2} = \frac{1}{\tau_0^2} + \frac{n}{\sigma^2}", size=th.SIZE_MATH_SMALL)
        setup = kit.prose(r"$\theta \sim N(\mu_0, \tau_0^2)$ and $\bar X \mid \theta \sim N(\theta, \sigma^2/n)$, "
                          r"$\sigma^2$ known.", size=th.SIZE_SMALL, color=th.INK_2, width=5.6)
        words = kit.prose(r"A \textbf{precision-weighted} average: precision is one over variance, and precisions add.",
                          size=th.SIZE_SMALL, color=self.color, width=5.6)
        left = VGroup(setup, f1, f2, words).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        ax = kit.axes([-3, 4.5, 1], [0, 0.62, 0.2], width=6.0, height=3.2, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3, 4], x_label=r"\theta")
        prior = kit.density(ax, lambda x: stats.norm.pdf(x, 0, 1), color=self.colors[1], fill_opacity=0.08)
        lik = kit.density(ax, lambda x: stats.norm.pdf(x, 1.5, 1), color=self.colors[2], fill_opacity=0)
        post = kit.density(ax, lambda x: stats.norm.pdf(x, 0.75, np.sqrt(0.5)), color=self.color, fill_opacity=0.18)
        key = kit.legend([(r"N(0, 1)", self.colors[1]), (r"\bar x = 1.5,\ \sigma^2/n = 1", self.colors[2]),
                          (r"N(0.75,\ 0.5)", self.color)], size=th.SIZE_LABEL - 2)
        cap = kit.prose(r"$\mu_0 = 0,\ \tau_0 = 1,\ \sigma = 2,\ n = 4$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        plot = VGroup(ax, prior, lik, post)
        right = VGroup(cap, plot, key).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Now a normal prior for a mean θ, with normal data and known σ². "
            "The posterior is normal again. "
            "Its mean μ n is a precision-weighted average of the prior mean and the sample mean, where precision "
            "is one over variance. "
            "And the posterior precision is the prior precision plus the data precision. "
            "Here is an example. The prior is standard normal, and four observations with σ equal to 2 give x̄ "
            "equal to 1.5. "
            "The prior and the data carry equal precision, so the posterior mean lands halfway, at 0.75, and its "
            "variance halves, to 0.5."
        ) as t:
            self.play(FadeIn(setup), run_time=0.7)
            t.wait_until("Its mean")
            self.play(Write(f1), run_time=1.2)
            t.wait_until("And the posterior precision")
            self.play(Write(f2), FadeIn(words), run_time=1.2)
            t.wait_until("Here is an example")
            self.play(FadeIn(cap), Create(ax), FadeIn(prior), FadeIn(key[0]), run_time=1.0)
            self.play(Create(lik.curve), FadeIn(key[1]), run_time=1.0)
            t.wait_until("The prior and the data")
            self.play(FadeIn(post), FadeIn(key[2]), run_time=1.2)

    def gamma_poisson(self):
        self.slide("gamma-poisson", "Gamma prior, Poisson counts", book_section="s-conjugate-families")
        d = kit.Derivation(
            [
                r"\pi(\theta \mid x) &\propto \theta^{s} e^{-n\theta} \cdot \theta^{a-1}e^{-b\theta}",
                r"&= \theta^{a+s-1}e^{-(b+n)\theta}",
                r"\theta \mid x &\sim \text{Gamma}(a+s,\ b+n)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        setup = kit.prose(r"$\theta \sim \text{Gamma}(a, b)$; $X_1,\dots,X_n \mid \theta$ i.i.d.\ Poisson$(\theta)$; "
                          r"$s = \sum_i x_i$.", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        ax = kit.axes([0, 6, 1], [0, 0.95, 0.2], width=5.4, height=2.8, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4, 5, 6], x_label=r"\theta")
        prior = kit.density(ax, lambda x: stats.gamma.pdf(x, 2, scale=1.0), x_range=[0.001, 6], color=self.colors[1],
                            fill_opacity=0.08)
        post = kit.density(ax, lambda x: stats.gamma.pdf(x, 17, scale=1 / 6), x_range=[0.001, 6], color=self.color,
                           fill_opacity=0.18)
        key = kit.legend([(r"\text{Gamma}(2, 1)", self.colors[1]), (r"\text{Gamma}(17, 6)", self.color)])
        key.move_to(ax.c2p(4.8, 0.75))
        cap = kit.prose(r"Counts 3, 1, 4, 2, 5: $s = 15$, $n = 5$. Posterior mean $17/6 \approx 2.83$.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=5.4)
        right = VGroup(VGroup(ax, prior, post, key), cap).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(d, right).arrange(RIGHT, buff=0.6)
        col = VGroup(setup, row).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The third conjugate pair is for counts. "
            "Take a gamma prior on a Poisson rate θ, and write s for the total count in n observations. "
            "The likelihood contributes θ to the power s, times e to the minus n θ. "
            "Multiply by the prior and the exponents add again. "
            "The posterior is gamma, with shape a plus s and rate b plus n. "
            "With a gamma 2, 1 prior and five days of counts adding to 15, the posterior is gamma 17, 6, with "
            "mean about 2.83."
        ) as t:
            self.play(FadeIn(setup), run_time=0.7)
            t.wait_until("The likelihood contributes")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Multiply by the prior")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The posterior is gamma")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("With a gamma")
            self.play(Create(ax), FadeIn(prior), FadeIn(key[0]), run_time=0.9)
            self.play(FadeIn(post), FadeIn(key[1]), FadeIn(cap), run_time=1.0)

    def squared_error(self):
        self.slide("posterior-mean", "Why the posterior mean", book_section="s-point-estimates-from-the-posterior")
        f = kit.formula(r"\mathbb{E}[(\theta - c)^2 \mid x]", r"=", r"\operatorname{Var}(\theta \mid x)", r"+",
                        r"(\mathbb{E}[\theta \mid x] - c)^2", size=th.SIZE_MATH_SMALL)
        b1 = Brace(f[2], DOWN, color=th.INK_4)
        l1 = kit.prose("free of $c$", size=th.SIZE_SMALL, color=th.INK_3, width=None).next_to(b1, DOWN, 0.1)
        b2 = Brace(f[4], DOWN, color=self.color)
        l2 = kit.prose(r"zero at $c = \mathbb{E}[\theta \mid x]$", size=th.SIZE_SMALL, color=self.color,
                       width=None).next_to(b2, DOWN, 0.1)
        eq = VGroup(f, b1, l1, b2, l2)
        m, v = 3 / 13, stats.beta.var(3, 10)
        ax = kit.axes([0, 0.6, 0.1], [0, 0.16, 0.04], width=7.0, height=2.8, x_numbers=[0, 0.2, 0.4, 0.6],
                      decimals=1, x_label="c", show_y_axis=False)
        parab = ax.plot(lambda c: v + (m - c) ** 2, x_range=[0, 0.6, 0.005], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        floor = DashedLine(ax.c2p(0, v), ax.c2p(0.6, v), color=th.INK_4, stroke_width=2)
        f_tag = kit.math_label(r"\operatorname{Var}(\theta \mid x)", size=th.SIZE_LABEL, color=th.INK_3)
        f_tag.next_to(ax.c2p(0.6, v), UP, buff=0.08).align_to(ax.c2p(0.6, 0), RIGHT)
        mk = kit.vline(ax, m, v, color=self.color)
        mdot = Dot(ax.c2p(m, v), radius=0.08, color=self.color)
        plot = VGroup(ax, parab, floor, f_tag, mk, mdot)
        col = VGroup(eq, plot).arrange(DOWN, buff=0.6)
        self.place(col)
        c = ValueTracker(0.5)
        probe = always_redraw(lambda: Dot(ax.c2p(c.get_value(), v + (m - c.get_value()) ** 2), radius=0.09,
                                          color=th.INK))
        with self.narrate(
            "The posterior is a whole distribution, and reporting one number means choosing what that number "
            "should minimise. "
            "Take squared error. For any constant c, the posterior expected squared error splits into two terms. "
            "The posterior variance does not depend on c. "
            "The second term is a square, and it is zero exactly when c equals the posterior mean. "
            "So, as you slide c, the expected loss is a parabola whose lowest point is the posterior mean."
        ) as t:
            t.wait_until("Take squared error")
            self.play(Write(f), run_time=1.4)
            t.wait_until("The posterior variance")
            self.play(GrowFromCenter(b1), FadeIn(l1), run_time=0.7)
            t.wait_until("The second term")
            self.play(GrowFromCenter(b2), FadeIn(l2), run_time=0.7)
            t.wait_until("So, as you slide")
            self.play(Create(ax), Create(parab), Create(floor), FadeIn(f_tag), run_time=1.0)
            self.add(probe)
            self.play(c.animate.set_value(0.05), run_time=1.6)
            self.play(c.animate.set_value(m), run_time=1.2)
            self.play(Create(mk), FadeIn(mdot), run_time=0.6)

    def three_summaries(self):
        self.slide("three-summaries", "Mean, median, or mode", book_section="s-point-estimates-from-the-posterior")
        ax = kit.axes([0, 0.7, 0.1], [0, 4.0, 1], width=7.6, height=3.8, show_y_axis=False,
                      x_numbers=[0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7], decimals=1, x_label=r"\theta")
        dens = kit.density(ax, lambda x: stats.beta.pdf(x, 3, 10), color=self.color, fill_opacity=0.15)
        mean, med, mode = 3 / 13, stats.beta.median(3, 10), 2 / 11
        cols = [self.colors[1], self.colors[2], self.colors[3]]
        marks = VGroup(*[kit.vline(ax, v, stats.beta.pdf(v, 3, 10), color=c_, stroke=3)
                         for v, c_ in zip([mode, med, mean], cols)])
        cap = kit.prose(r"A skewed posterior, $\text{Beta}(3, 10)$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        plot = VGroup(cap, VGroup(ax, dens, marks)).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        rows = [
            [r"squared error", r"mean", rf"${mean:.3f}$"],
            [r"absolute error", r"median", rf"${med:.3f}$"],
            [r"0-1 loss", r"mode", rf"${mode:.3f}$"],
        ]
        tab = kit.table(rows, header=["loss", "summary", "value"], align=["l", "l", "r"], size=th.SIZE_SMALL)
        for r_, c_ in zip(range(1, 4), [cols[2], cols[1], cols[0]]):
            for cell in tab.cells[r_][1:]:
                cell.set_color(c_)
        note = kit.prose(r"For a symmetric, single-peaked posterior, all three coincide.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=4.6)
        side = VGroup(tab, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Each loss picks its own summary. "
            "Squared error picks the posterior mean. "
            "Absolute error picks the posterior median. "
            "And zero-one loss, in the limit of a narrow tolerance window, picks the mode, where the density peaks. "
            "For a symmetric, single-peaked posterior, such as the normal-normal case, all three coincide. "
            "For a skewed posterior, like most beta and gamma posteriors, they differ. "
            "Here the mode is about 0.18, the median 0.22, and the mean 0.23, and the choice depends on which "
            "error you would rather make."
        ) as t:
            self.play(FadeIn(cap), Create(ax), FadeIn(dens), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      run_time=1.0)
            for i, (cue, k) in enumerate([("Squared error picks", 2), ("Absolute error", 1), ("And zero-one loss", 0)]):
                t.wait_until(cue)
                self.play(Create(marks[k]), FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.8)
            t.wait_until("For a symmetric")
            self.play(FadeIn(note), run_time=0.7)

    def credible_vs_confidence(self):
        self.slide("credible-vs-confidence", "Credible and confidence: different questions",
                   book_section="s-credible-intervals-against-confidence-intervals")
        ax = kit.axes([0.3, 1.0, 0.1], [0, 7.5, 1], width=5.4, height=2.8, show_y_axis=False,
                      x_numbers=[0.4, 0.6, 0.8, 1.0], decimals=1, x_label=r"\theta")
        dens = kit.density(ax, lambda x: stats.beta.pdf(x, 49, 11), color=self.color, fill_opacity=0.08)
        lo, hi = stats.beta.ppf([0.025, 0.975], 49, 11)
        shade = kit.tail(ax, dens.curve, lo, hi, color=self.color, opacity=0.35)
        left_f = kit.formula(r"P(L(x) \le \theta \le U(x) \mid x) = 1 - \alpha", size=th.SIZE_MATH_SMALL - 4)
        left_t = kit.prose(r"Fixed interval, $\theta$ random: a statement about $\theta$ given \textit{these} data.",
                           size=th.SIZE_SMALL, color=th.INK_2, width=5.6)
        left_h = kit.label("Credible", size=th.SIZE_LABEL + 2, color=self.color, weight=SEMIBOLD)
        left = VGroup(left_h, VGroup(ax, dens, shade), left_f, left_t).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        ax2 = kit.axes([0.6, 1.0, 0.1], [0, 13, 2], width=5.4, height=2.8, show_y_axis=False,
                       x_numbers=[0.6, 0.7, 0.8, 0.9, 1.0], decimals=1, x_label=r"\theta")
        truth = 0.82
        r = kit.rng(1711)
        segs = VGroup()
        for i in range(12):
            x = r.binomial(60, truth)
            ph = x / 60
            h = 1.96 * np.sqrt(ph * (1 - ph) / 60)
            ok = ph - h <= truth <= ph + h
            segs.add(Line(ax2.c2p(ph - h, i + 0.8), ax2.c2p(ph + h, i + 0.8), color=self.colors[1] if ok else th.BAD,
                          stroke_width=3))
        tline = Line(ax2.c2p(truth, 0), ax2.c2p(truth, 12.6), color=th.INK, stroke_width=2.5)
        right_f = kit.formula(r"P_\theta(L(X) \le \theta \le U(X)) = 1 - \alpha", size=th.SIZE_MATH_SMALL - 4)
        right_t = kit.prose(r"Fixed $\theta$, random interval: a statement about the procedure, over repetitions.",
                            size=th.SIZE_SMALL, color=th.INK_2, width=5.6)
        right_h = kit.label("Confidence", size=th.SIZE_LABEL + 2, color=self.colors[1], weight=SEMIBOLD)
        right = VGroup(right_h, VGroup(ax2, tline, segs), right_f, right_t).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.8, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "A credible interval holds probability one minus α under the posterior. "
            "The interval is fixed once you have the data, and θ is the random quantity. "
            "So it is a probability statement about θ, given the data you observed. "
            "A confidence interval holds probability one minus α for every fixed θ, over the randomness in the "
            "data before you collect them. "
            "Once you plug in your data, that interval contains θ or it does not. "
            "The two answer different questions, and outside special cases with a flat prior, they are "
            "numerically different too."
        ) as t:
            self.play(FadeIn(left_h), Create(ax), FadeIn(dens), run_time=0.9)
            t.wait_until("The interval is fixed")
            self.play(FadeIn(shade), Write(left_f), run_time=1.0)
            t.wait_until("So it is a probability")
            self.play(FadeIn(left_t), run_time=0.6)
            t.wait_until("A confidence interval")
            self.play(FadeIn(right_h), Create(ax2), Create(tline), run_time=0.8)
            self.play(LaggedStart(*[Create(s) for s in segs], lag_ratio=0.2), Write(right_f), run_time=1.8)
            t.wait_until("Once you plug")
            self.play(FadeIn(right_t), run_time=0.6)

    def prior_fades(self):
        self.slide("prior-fades", "How much the prior matters as n grows",
                   book_section="s-how-much-the-prior-matters-as-n-grows")
        f = kit.formula(
            r"\mu_n =", r"\frac{1/\tau_0^2}{1/\tau_0^2 + n/\sigma^2}", r"\mu_0 +",
            r"\frac{n/\sigma^2}{1/\tau_0^2 + n/\sigma^2}", r"\bar x",
            size=th.SIZE_MATH_SMALL,
        )
        f[1].set_color(self.colors[1])
        f[3].set_color(self.colors[2])
        b1 = Brace(f[1], DOWN, color=self.colors[1])
        l1 = kit.label("prior weight", size=th.SIZE_LABEL, color=self.colors[1]).next_to(b1, DOWN, 0.1)
        b2 = Brace(f[3], DOWN, color=self.colors[2])
        l2 = kit.label("data weight", size=th.SIZE_LABEL, color=self.colors[2]).next_to(b2, DOWN, 0.1)
        eq = VGroup(f, b1, l1, b2, l2)
        ax = kit.axes([-2, 3, 1], [0, 2.2, 0.5], width=6.6, height=3.0, show_y_axis=False,
                      x_numbers=[-2, -1, 0, 1, 2, 3], x_label=r"\theta")
        n = ValueTracker(1)
        prior = kit.density(ax, lambda x: stats.norm.pdf(x, 0, 1), color=self.colors[1], fill_opacity=0.06)
        xbar_line = kit.vline(ax, 1.5, 2.1, color=self.colors[2])
        xbar_tag = kit.math_label(r"\bar x = 1.5", size=th.SIZE_LABEL, color=self.colors[2]).next_to(xbar_line, UP, 0.06)
        bar_w = 4.6
        frame = Rectangle(width=bar_w, height=0.42, stroke_color=th.INK_4, stroke_width=1.5)
        meter_cap = kit.label("weight on the prior mean", size=th.SIZE_LABEL, color=th.INK_3)
        cap_txt = kit.prose(r"$\mu_0 = 0,\ \tau_0 = 1,\ \sigma = 2$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        slot = kit.math_label(r"n = 100:\ \ 0.04", size=th.SIZE_BODY, color=th.INK).set_opacity(0)
        meter = VGroup(meter_cap, frame, slot, cap_txt).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        lower = VGroup(VGroup(ax, prior, xbar_line, xbar_tag), meter).arrange(RIGHT, buff=0.7)
        col = VGroup(eq, lower).arrange(DOWN, buff=0.55)
        before = col.width
        self.place(col)
        factor = col.width / before

        def weight():
            return 1 / (1 + n.get_value() / 4)

        def post():
            v = n.get_value()
            prec = 1 + v / 4
            return kit.density(ax, lambda x: stats.norm.pdf(x, (v / 4) * 1.5 / prec, np.sqrt(1 / prec)),
                               color=self.color, fill_opacity=0.18)

        def fill():
            w = weight()
            r_ = Rectangle(width=max(frame.width * w, 0.02), height=frame.height, fill_color=self.colors[1],
                           fill_opacity=0.6, stroke_width=0)
            return r_.align_to(frame, LEFT).set_y(frame.get_y())

        def readout():
            m = kit.math_label(rf"n = {int(round(n.get_value()))}:\ \ {weight():.2f}", size=th.SIZE_BODY,
                               color=th.INK)
            m.scale(factor)
            return m.move_to(slot).align_to(slot, LEFT)

        live_post, live_fill, live_read = always_redraw(post), always_redraw(fill), always_redraw(readout)
        with self.narrate(
            "In the normal-normal model you can read the prior's influence straight from the precisions. "
            "The posterior mean is the prior weight times μ nought, plus the data weight times x̄. "
            "The data weight grows with n, and the prior weight shrinks like one over n. "
            "Watch it happen. With one observation, the prior carries 80 percent of the weight. "
            "At four it carries half, and at a hundred, under 4 percent. "
            "The posterior narrows at rate one over n, matching the frequentist standard error, and its mean "
            "moves to x̄. "
            "For small n the prior earns its keep, pulling a noisy estimate towards a value you had reason to trust."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("The posterior mean is")
            self.play(GrowFromCenter(b1), FadeIn(l1), GrowFromCenter(b2), FadeIn(l2), run_time=0.8)
            t.wait_until("Watch it happen")
            self.play(Create(ax), FadeIn(prior), Create(xbar_line), FadeIn(xbar_tag), FadeIn(meter), run_time=0.9)
            self.add(live_post, live_fill, live_read)
            t.wait_until("At four it")
            self.play(n.animate.set_value(4), run_time=1.2)
            self.play(n.animate.set_value(100), run_time=3.0, rate_func=lambda a: smooth(a) ** 2)

    def improper(self):
        self.slide("improper", "Improper priors", book_section="s-improper-priors")
        ax = kit.axes([-1.5, 4.5, 1], [0, 0.5, 0.1], width=6.6, height=3.0, show_y_axis=False,
                      x_numbers=[-1, 0, 1, 2, 3, 4], x_label=r"\theta")
        flat = Line(ax.c2p(-1.5, 0.08), ax.c2p(4.5, 0.08), color=self.colors[1], stroke_width=th.STROKE_CURVE)
        flat_tag = kit.math_label(r"\pi(\theta) \propto 1", size=th.SIZE_LABEL, color=self.colors[1])
        flat_tag.next_to(ax.c2p(-1.5, 0.08), UP, buff=0.1).align_to(ax.c2p(-1.5, 0), LEFT)
        post = kit.density(ax, lambda x: stats.norm.pdf(x, 1.5, 1), color=self.color, fill_opacity=0.18)
        post_tag = kit.math_label(r"N(\bar x,\ \sigma^2/n)", size=th.SIZE_LABEL, color=self.color)
        post_tag.move_to(ax.c2p(3.3, 0.33))
        plot = VGroup(ax, flat, flat_tag, post, post_tag)
        items = kit.bullets(
            [
                r"\textbf{Improper}: $\int_\Theta \pi(\theta)\,d\theta$ diverges, as for $\pi(\theta) \propto 1$ "
                r"on $\mathbb{R}$, or $\pi(\sigma) \propto 1/\sigma$.",
                r"The posterior is still \textbf{proper} if $m(x) < \infty$.",
                r"Flat prior, normal data: the posterior is $N(\bar x, \sigma^2/n)$, the MLE's sampling distribution.",
                r"That match is special to a flat prior on a location parameter.",
            ],
            size=th.SIZE_SMALL,
            width=5.6,
        )
        row = VGroup(plot, items).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A prior is improper when its integral diverges, so it is not a probability density at all. "
            "A flat prior on the whole real line, or one over σ for a scale, are common choices meant to say: "
            "no strong opinion. "
            "An improper prior can still give a proper posterior, as long as the marginal likelihood is finite. "
            "With a flat prior and normal data, the posterior is exactly normal, centred on x̄ with variance σ² "
            "over n. "
            "That is the sampling distribution of the maximum likelihood estimator. "
            "The match is special to a flat prior on a location parameter."
        ) as t:
            self.play(FadeIn(items[0]), Create(ax), run_time=0.8)
            t.wait_until("A flat prior")
            self.play(Create(flat), FadeIn(flat_tag), run_time=0.9)
            t.wait_until("An improper prior can")
            self.play(FadeIn(items[1]), run_time=0.6)
            t.wait_until("With a flat prior")
            self.play(FadeIn(post), FadeIn(post_tag), FadeIn(items[2]), run_time=1.0)
            t.wait_until("The match is special")
            self.play(FadeIn(items[3]), run_time=0.6)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Conjugacy is a convenience.} Most likelihoods have none; the posterior is then "
                r"approximated numerically.",
                r"\textbf{Check an improper prior's posterior.} Some pairs give a posterior that does not integrate.",
                r"\textbf{i.i.d.\ given $\theta$.} Dependent data needs a joint likelihood built for it.",
                r"\textbf{The prior is a real input.} With little data, check how the posterior moves under other "
                r"priors.",
                r"\textbf{Credible intervals depend on the prior.} Coverage of a confidence interval does not.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five cautions. "
            "First, conjugacy is a convenience, not a requirement. Most likelihoods have no conjugate prior, and "
            "the posterior must then be approximated numerically. "
            "Second, an improper prior needs its posterior checked, because some pairs never integrate. "
            "Third, the observations are still assumed independent given θ. "
            "Fourth, the prior is a real input. With a small sample, report how the posterior changes under a few "
            "other priors. "
            "And fifth, a credible interval depends on the prior you chose, while a confidence interval's coverage "
            "does not."
        ) as t:
            for i, cue in enumerate(["First, conjugacy", "Second, an improper", "Third, the observations",
                                     "Fourth, the prior", "And fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "Worked example: a call centre", book_section="s-a-worked-example")
        a0, b0, n, x = 15, 5, 40, 34
        a1, b1 = a0 + x, b0 + n - x
        lo, hi = stats.beta.ppf([0.025, 0.975], a1, b1)
        ax = kit.axes([0.4, 1.0, 0.1], [0, 8.2, 2], width=7.0, height=3.6, show_y_axis=False,
                      x_numbers=[0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0], decimals=1, x_label=r"\theta")
        xs = np.linspace(0.4, 0.999, 300)
        prior = kit.density(ax, lambda v: stats.beta.pdf(v, a0, b0), color=self.colors[1], fill_opacity=0.06)
        lik = kit.density(ax, scaled(lambda v: v ** x * (1 - v) ** (n - x), xs, 6.5), color=self.colors[2],
                          fill_opacity=0)
        post = kit.density(ax, lambda v: stats.beta.pdf(v, a1, b1), color=self.color, fill_opacity=0.12)
        shade = kit.tail(ax, post.curve, lo, hi, color=self.color, opacity=0.3)
        marks = VGroup(kit.vline(ax, 0.75, stats.beta.pdf(0.75, a0, b0), color=self.colors[1]),
                       kit.vline(ax, 0.85, 6.5, color=self.colors[2]),
                       kit.vline(ax, a1 / (a1 + b1), stats.beta.pdf(a1 / (a1 + b1), a1, b1), color=self.color))
        key = kit.legend([(r"\text{prior Beta}(15, 5)", self.colors[1]), (r"\text{data } 34/40", self.colors[2]),
                          (r"\text{posterior Beta}(49, 11)", self.color)], size=th.SIZE_LABEL - 2)
        key.next_to(ax.c2p(0.4, 8.2), RIGHT, buff=0.1).align_to(ax.c2p(0.4, 8.2), UP)
        plot = VGroup(ax, prior, lik, post, shade, marks, key)
        steps = kit.Derivation(
            [
                r"\text{Beta}(15+34,\ 5+6) &= \text{Beta}(49, 11)",
                r"\mathbb{E}[\theta \mid x] &= 49/60 \approx 0.817",
                r"95\%\ \text{credible} &\approx (0.71,\ 0.90)",
            ],
            size=th.SIZE_MATH_SMALL - 4,
        )
        read = kit.prose(r"Between the prior mean 0.75 and $\hat p = 0.85$: 40 calls outweigh the prior's 20 "
                         r"pseudo-counts, but not entirely.", size=th.SIZE_SMALL, color=th.INK_3, width=5.0)
        side = VGroup(steps, read).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "A call centre wants θ, the probability that a customer rates a call as satisfactory. "
            "Experience across many centres suggests about 0.75, encoded as a beta 15, 5 prior. "
            "You sample 40 calls and find 34 satisfactory ratings, a sample proportion of 0.85. "
            "The posterior is beta 15 plus 34, 5 plus 6: beta 49, 11. "
            "Its mean is 49 over 60, about 0.817, and the central 95 percent credible interval runs from about "
            "0.71 to 0.90. "
            "The posterior mean sits between the prior's 0.75 and the data's 0.85. "
            "It is pulled towards the data, because 40 calls carry more information than the prior's 20 "
            "pseudo-counts, but not all the way."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Experience across")
            self.play(FadeIn(prior), Create(marks[0]), FadeIn(key[0]), run_time=1.0)
            t.wait_until("You sample 40")
            self.play(Create(lik.curve), Create(marks[1]), FadeIn(key[1]), run_time=1.0)
            t.wait_until("The posterior is beta")
            self.play(FadeIn(post), FadeIn(key[2]), steps.show(0), run_time=1.2)
            t.wait_until("Its mean is")
            self.play(steps.show(1), Create(marks[2]), run_time=0.9)
            self.play(steps.show(2), FadeIn(shade), run_time=0.9)
            t.wait_until("The posterior mean sits")
            self.play(FadeIn(read), run_time=0.8)
