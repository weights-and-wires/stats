"""Chapter 17, advanced undergraduate lecture: prediction, checking, and comparing models.

Follows content/chapters/17-the-bayesian-account/undergrad.md and draws on
deep/undergrad.md (the marginal likelihood and the predictive distribution,
the normal model with unknown variance, computing a posterior on a grid) and
postgrad.md (Bernstein-von Mises, as a pointer only). It teaches what neither
the undergraduate lecture (conjugate pairs, point summaries, credible against
confidence, the fading prior, improper priors) nor the postgraduate lecture
(Bayes risk, admissibility, Stein, Bernstein-von Mises, Jeffreys) covers.

Numbers (checked with numpy and scipy):

Free throws (the running binomial example)
- Prior Beta(7, 3): mean 0.7, sd 0.138. Sessions of 10 shots: 6, 9, 8 made.
  Shot order (1 = made): 1011010110 1110111111 1101111011.
- Posteriors after each session: Beta(13, 7) mean 0.65 sd 0.104;
  Beta(22, 8) mean 0.733 sd 0.079; Beta(30, 10) mean 0.75 sd 0.068,
  95% equal-tailed (0.607, 0.870).
- Exponential family: Beta(7, 3) = Beta(chi, nu - chi) with chi = 7, nu = 10.
  Posterior mean (7 + 23)/(10 + 30) = 0.75 = (10/40)(0.7) + (30/40)(23/30).
- Next shot: (a + x)/(a + b + n) = 30/40 = 0.75.
- Next 10 shots: beta-binomial(10, 30, 10) against binomial(10, 0.75).
  Variance 2.287 against 1.875; E[Var] = 1.829, Var[E] = 0.457.
  P(10 of 10) 0.077 against 0.056; P(at most 5) 0.101 against 0.078.

Support tickets (gamma-Poisson, predictive, checking)
- Counts over 12 days: 2 7 1 0 9 3 12 4 1 6 2 1; total 48, mean 4, S^2 = 14,
  dispersion index S^2 / xbar = 3.5.
- Prior Gamma(4, 1); posterior Gamma(52, 13), mean 4, 95% (2.99, 5.16).
- Prior predictive NB(4, 1/2): mean 4, variance 8, P(Y >= 10) = 0.046.
  Posterior predictive NB(52, 13/14): mean 4, variance 4.31 (Poisson(4): 4).
- Posterior predictive check, kit.rng(1731), 4000 replicate data sets of 12
  days: dispersion index median 0.94, 99th percentile 2.23, largest 3.93;
  P(T_rep >= 3.5) = 0.00025 (1 of 4000), shown as < 0.001;
  98.8% of replicates fall below 2.2. Largest count: P(max_rep >= 12) = 0.021.
  Zero days: P(zeros_rep >= 1) = 0.22.

Balance readings (normal, both parameters unknown)
- Ten errors (mg): 1.8 -0.6 2.4 3.1 0.2 1.5 2.9 -0.3 1.1 2.9.
  xbar = 1.5, S = 1.370, S^2 = 1.876, sum of squares 16.88, S/sqrt(n) = 0.433.
- Reference prior pi(theta, sigma) ~ 1/sigma: theta | x ~ t_9(1.5, 0.433^2);
  t_{9,0.025} = 2.262; 95% interval (0.52, 2.48), the t-interval exactly.
  Using 1.96 with S instead: (0.65, 2.35).
- Simulation kit.rng(1732): sigma^2 ~ InvGamma(4.5, 8.44), theta | sigma^2 ~
  N(1.5, sigma^2/10), 3000 draws.
- Informative prior mu0 = 0, kappa0 = 5, a0 = 3, b0 = 4 (prior mean of
  sigma^2 = 2): kappa_n = 15, mu_n = 1.0, a_n = 8, b_n = 16.19,
  theta | x ~ t_16(1.0, 0.367^2), 95% (0.22, 1.78).
- Predictive for the next reading (reference): t_9(1.5, 1.370^2 * 1.1),
  95% (-1.75, 4.75).
- P(|T_9| > 3) = 0.015 against P(|Z| > 3) = 0.0027.

Laplace approximation
- Beta(30, 10): mode 29/38 = 0.763, l'' = -210.2, sd 0.069; Laplace 95%
  (0.628, 0.898) against exact (0.607, 0.870).
- Logit scale: mode log 3 = 1.099 (theta 0.75), variance 1/30 + 1/10,
  sd 0.365; back-transformed 95% (0.595, 0.860).
- Non-conjugate: phi = logit theta ~ N(logit 0.7 = 0.847, 0.5^2), 23 of 30.
  Mode phi 1.047 (theta 0.740), sd 0.320; Laplace theta 95% (0.603, 0.842);
  grid (0.609, 0.846).
- Marginal likelihood, Beta(7, 3) prior, 23 of 30: exact 0.0807, Laplace
  0.0820 (ratio 1.016).
- Beta(3, 1) (uniform prior, 2 of 2): mode at the boundary theta = 1.
- Beta(2, 7): mode 1/7 = 0.143, Laplace sd sqrt((1/7)(6/7)/7) = 0.132;
  that normal puts probability 0.14 below 0.

Bayes factors (random bits)
- 100 bits, 60 ones. m0 = C(100, 60) 0.5^100 = 0.0108; uniform H1:
  m1 = 1/101 = 0.0099; B01 = 1.10; P(H0 | x) = 0.52 at even prior odds.
  z = 2.0: two-sided p 0.046 by the normal approximation (exact binomial
  0.057). Largest possible B10 over all H1 priors: L(0.6)/L(0.5) = 7.49.
- H1: theta ~ U(0.5 - w/2, 0.5 + w/2): B01 = 1.10 at w = 1, 0.43 at w = 0.2,
  smallest 0.38 at w = 0.28, 0.93 at w = 0.04. m1 = 0.0099 at w = 1,
  0.0285 at w = 0.28, 0.0117 at w = 0.04.
- Lindley, z = 2 held fixed: n = 100, x = 60, B01 = 1.10; n = 10,000,
  x = 5,100, B01 = 10.8; n = 1,000,000, x = 501,000, B01 = 108.
  Approximation sqrt(2n/pi) e^{-2}: 1.08, 10.8, 108.
"""

import re

from manim import *
from scipy import special, stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

SHOTS = [1, 0, 1, 1, 0, 1, 0, 1, 1, 0] + [1, 1, 1, 0, 1, 1, 1, 1, 1, 1] + [1, 1, 0, 1, 1, 1, 1, 0, 1, 1]
TICKETS = [2, 7, 1, 0, 9, 3, 12, 4, 1, 6, 2, 1]
READINGS = [1.8, -0.6, 2.4, 3.1, 0.2, 1.5, 2.9, -0.3, 1.1, 2.9]


def scaled(f, xs, peak):
    """f rescaled so its maximum over xs is `peak`: for drawing a likelihood beside densities."""
    m = max(f(x) for x in xs)
    return lambda x: f(x) * peak / m


def pmf_bars(ax, ks, ps, color, offset=0.0, width=0.7, opacity=0.45):
    """Bars for a probability mass function, one rectangle per value."""
    group = VGroup()
    for k, p in zip(ks, ps):
        p0, p1 = ax.c2p(k + offset - width / 2, 0), ax.c2p(k + offset + width / 2, max(p, 1e-4))
        r = Rectangle(width=p1[0] - p0[0], height=max(p1[1] - p0[1], 1e-3), fill_color=color,
                      fill_opacity=opacity, stroke_color=color, stroke_width=1.2)
        r.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
        group.add(r)
    return group


def expit(v):
    return 1 / (1 + np.exp(-v))


def say_for(text):
    """The spoken form of `text`, with fixes the automatic rules miss.

    The kit reads ν as "new" and "a n" as the article "an", so this says
    "noo" and "a sub n" instead, sentence by sentence.
    """
    out = []
    for sentence in split_sentences(text):
        sentence = sentence.replace("ν", "noo")
        sentence = re.sub(r"\ba n\b", "a sub n", sentence)
        out.append(spoken(sentence))
    return " ".join(out)


class Lecture(kit.Lecture):
    def narrate_fixed(self, text):
        """`narrate` with the spoken overrides of `say_for`."""
        return self.narrate(text, say=say_for(text))

    def construct(self):
        self.title_slide(
            narration=(
                "The Bayesian account, advanced undergraduate lecture. "
                "What changes when the parameter itself has a distribution? "
                "This time the question is what you can do with a posterior once you have one."
            )
        )
        self.recap()
        self.foundations()
        self.three_objects()
        self.roadmap()
        # Thread 1: sequential updating and the exponential family.
        self.sequential_rule()
        self.sequential_shots()
        self.sequential_order()
        self.expfam_form()
        self.expfam_conjugate()
        self.expfam_table()
        self.expfam_mean()
        # Thread 2: predictive distributions and checks.
        self.predictive_idea()
        self.next_shot()
        self.next_ten()
        self.extra_spread()
        self.nb_mixture()
        self.nb_tickets()
        self.ppc_idea()
        self.ppc_dispersion()
        self.ppc_statistics()
        # Thread 3: the normal model with both parameters unknown.
        self.nig_setup()
        self.nig_prior()
        self.nig_update()
        self.nig_marginal()
        self.nig_reference()
        self.nig_informative()
        self.nig_predictive()
        # Thread 4: the Laplace approximation.
        self.laplace_idea()
        self.laplace_beta()
        self.laplace_scale()
        self.laplace_nonconjugate()
        self.laplace_limits()
        self.laplace_evidence()
        # Thread 5: Bayes factors and Lindley's paradox.
        self.bf_odds()
        self.bf_bits()
        self.bf_average()
        self.bf_occam()
        self.bf_vs_p()
        self.lindley_table()
        self.lindley_curve()
        self.lindley_why()
        self.bf_cautions()
        self.closing_slide(
            [
                r"Predictive distributions average over $\theta$; checks compare data with them.",
                r"Integrating out $\sigma^2$ gives a $t$; the reference prior gives the $t$-interval.",
                r"Conjugate priors are pseudo-data; updating adds sufficient statistics.",
                r"Laplace: a normal at the mode. Bayes factors: ratios of marginal likelihoods.",
            ],
            narration=(
                "Here is what to keep. "
                "A predictive distribution averages the model over the posterior, and a posterior predictive "
                "check asks whether data like yours are plausible under it. "
                "With both normal parameters unknown, integrating σ² out gives a t distribution, and the reference "
                "prior reproduces the t-interval. "
                "In an exponential family a conjugate prior is pseudo-data, and updating adds sufficient "
                "statistics. "
                "Laplace's method replaces a posterior by a normal at its mode, and Bayes factors compare models "
                "by their marginal likelihoods, which can disagree sharply with a p-value when n is large. "
                "The next chapter asks whether there is anything there at all."
            ),
            stepping_up=(
                "Chapter 17a computes posteriors that no formula or parabola reaches, by Markov chain Monte "
                "Carlo. Chapter 23a builds hierarchical models, where each unit gets its own parameter."
            ),
            book_section="s-stepping-up",
        )

    # Opening ---------------------------------------------------------------

    def recap(self):
        self.slide("recap", "What the other two lectures cover", book_section="s-what-you-already-know")
        rows = [
            ("Undergraduate", self.colors[1],
             r"Posterior densities; beta-binomial, normal-normal, gamma-Poisson; mean, median, and mode; "
             r"credible against confidence intervals; how the prior fades; improper priors."),
            ("Postgraduate", th.PURPLE,
             r"Bayes risk and admissibility; the Stein phenomenon and empirical Bayes; Bernstein-von Mises; "
             r"Jeffreys' prior."),
            ("This lecture", self.color,
             r"Material neither covers: sequential updating and exponential families; predictive "
             r"distributions and model checks; both normal parameters unknown; Laplace's approximation; "
             r"Bayes factors and Lindley's paradox."),
        ]
        group = VGroup()
        for name, col, text in rows:
            tag = kit.pill(name, col, size=th.SIZE_LABEL)
            body = kit.prose(text, size=th.SIZE_SMALL, color=th.INK_2, width=9.4)
            tag_box = VGroup(tag).set_width(tag.width)
            row = VGroup(tag_box, body).arrange(RIGHT, buff=0.4, aligned_edge=UP)
            group.add(row)
        group.arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        # Align the bodies in one column.
        col_x = max(r[0].get_right()[0] for r in group) + 0.4
        for r in group:
            r[1].shift(RIGHT * (col_x - r[1].get_left()[0]))
        band = kit.mark(group[2][1], color=th.tint(self.color, 0.12), buff=0.12)
        self.place(VGroup(group, band))
        with self.narrate(
            "Before anything else, here is where this lecture sits. "
            "The undergraduate lecture covers posterior densities, the three standard conjugate pairs, the "
            "posterior mean, median, and mode, credible against confidence intervals, how the prior fades as n "
            "grows, and improper priors. "
            "The postgraduate lecture covers Bayes risk and admissibility, the Stein phenomenon and empirical Bayes, the "
            "Bernstein-von Mises theorem, and Jeffreys' prior. "
            "Everything after this slide is material that neither lecture covers. "
            "You don't need to have seen either one: the next two slides build what you need from scratch."
        ) as t:
            t.wait_until("The undergraduate lecture")
            self.play(FadeIn(group[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("The postgraduate lecture")
            self.play(FadeIn(group[1], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Everything after")
            self.play(FadeIn(band), FadeIn(group[2], shift=RIGHT * 0.15), run_time=0.9)

    def foundations(self):
        self.slide("foundations", "Prior times likelihood, in one picture",
                   book_section="s-bayes-theorem-for-a-continuous-parameter")
        xs = np.linspace(0.001, 0.999, 400)
        ax = kit.axes([0, 1, 0.1], [0, 6.5, 1], width=7.4, height=3.8, show_y_axis=False,
                      x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0], decimals=1, x_label=r"\theta")
        prior = kit.density(ax, lambda v: stats.beta.pdf(v, 7, 3), color=self.colors[1], fill_opacity=0.08)
        lik = kit.density(ax, scaled(lambda v: v ** 23 * (1 - v) ** 7, xs, 4.6), color=self.colors[2],
                          fill_opacity=0)
        post = kit.density(ax, lambda v: stats.beta.pdf(v, 30, 10), color=self.color, fill_opacity=0.2)
        key = kit.legend([(r"\text{prior Beta}(7, 3)", self.colors[1]),
                          (r"\text{likelihood: 23 of 30}", self.colors[2]),
                          (r"\text{posterior Beta}(30, 10)", self.color)], size=th.SIZE_LABEL - 2)
        key.next_to(ax.c2p(0, 6.5), RIGHT, buff=0.1).align_to(ax.c2p(0, 6.5), UP)
        plot = VGroup(ax, prior, lik, post, key)
        rule = kit.formula(r"\pi(\theta \mid x) \propto L(\theta \mid x)\,\pi(\theta)", size=th.SIZE_MATH_SMALL)
        count = kit.formula(r"\text{Beta}(a, b) \;\to\; \text{Beta}(a + x,\ b + n - x)", size=th.SIZE_MATH_SMALL - 4,
                            color=self.color)
        note = kit.prose(r"$\theta$: the chance a shot goes in. Posterior mean $30/40 = 0.75$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=4.2)
        side = VGroup(rule, count, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Here is the whole Bayesian method in one picture. "
            "A basketball player's free-throw success rate θ is unknown. "
            "Before watching, you describe your belief about θ with a prior density: a beta 7, 3, centred on 0.7. "
            "Then you watch 30 shots and see 23 go in. "
            "The likelihood says how probable those 23 makes are at each value of θ. "
            "Multiply the prior by the likelihood, rescale so the area is 1, and you have the posterior. "
            "Because the beta prior is conjugate to binomial data, the posterior is beta again: add the makes to "
            "the first parameter and the misses to the second, giving beta 30, 10."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Before watching")
            self.play(FadeIn(prior), FadeIn(key[0]), run_time=1.0)
            t.wait_until("The likelihood says")
            self.play(Create(lik.curve), FadeIn(key[1]), run_time=1.0)
            t.wait_until("Multiply the prior")
            self.play(FadeIn(post), FadeIn(key[2]), Write(rule), run_time=1.2)
            t.wait_until("Because the beta")
            self.play(Write(count), run_time=1.0)
            self.play(FadeIn(note), run_time=0.6)

    def three_objects(self):
        self.slide("marginal-likelihood", "The constant that does two more jobs",
                   book_section="s-bayes-theorem-for-a-continuous-parameter")
        f = kit.formula(r"\pi(\theta \mid x)", r"=", r"\frac{L(\theta \mid x)\,\pi(\theta)}{m(x)}", r",\qquad",
                        r"m(x) = \int_\Theta L(\theta \mid x)\,\pi(\theta)\,d\theta")
        f[4].set_color(self.color)
        b = Brace(f[4], DOWN, color=self.color)
        bl = kit.prose(r"the probability of the data, with $\theta$ averaged over the prior", size=th.SIZE_SMALL,
                       color=self.color, width=None).next_to(b, DOWN, buff=0.12)
        jobs = kit.bullets(
            [
                r"\textbf{Normalising:} it makes the posterior integrate to 1.",
                r"\textbf{Predicting:} the same averaging, over the posterior, forecasts the next observation.",
                r"\textbf{Comparing models:} a ratio of two such constants is a Bayes factor.",
            ],
            size=th.SIZE_SMALL, width=11.0,
        )
        col = VGroup(VGroup(f, b, bl), jobs).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Written out in full, Bayes' theorem divides by a constant, m of x. "
            "It is the integral of likelihood times prior over every value of θ. "
            "Read it as the probability of the data you saw, with θ averaged over the prior. "
            "Its first job is bookkeeping: it makes the posterior integrate to 1. "
            "But the same averaging, done over the posterior instead of the prior, forecasts the next "
            "observation. "
            "And a ratio of two such constants, one per model, is a Bayes factor. "
            "Both of those jobs come later in this lecture."
        ) as t:
            self.play(Write(f[0:3]), run_time=1.2)
            t.wait_until("It is the integral")
            self.play(Write(f[3:]), run_time=1.2)
            t.wait_until("Read it as")
            self.play(GrowFromCenter(b), FadeIn(bl), run_time=0.8)
            for i, cue in enumerate(["Its first job", "But the same averaging", "And a ratio"]):
                t.wait_until(cue)
                self.play(FadeIn(jobs[i], shift=RIGHT * 0.15), run_time=0.6)

    def roadmap(self):
        self.slide("roadmap", "Five things to do with a posterior", book_section="s-conjugate-families")
        items = [
            ("1", "Update it one batch at a time, and see conjugacy as pseudo-data."),
            ("2", "Predict the next observations, and check the model against its predictions."),
            ("3", r"Handle a normal model with $\mu$ and $\sigma^2$ both unknown."),
            ("4", "Approximate a posterior with no closed form by a normal at its peak."),
            ("5", "Compare two models with a Bayes factor, and meet Lindley's paradox."),
        ]
        rows = VGroup()
        for num, text in items:
            badge = kit.pill(num, self.color, size=th.SIZE_LABEL)
            body = kit.prose(text, size=th.SIZE_BODY - 2, color=th.INK_2, width=10.6)
            rows.add(VGroup(badge, body).arrange(RIGHT, buff=0.35))
        rows.arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        self.place(rows, "top-left")
        with self.narrate(
            "This lecture follows five threads, each starting from the posterior you have seen. "
            "First, updating in stages, and why conjugate priors behave like imaginary data. "
            "Second, prediction, and using predictions to check a model. "
            "Third, the normal model when the variance is unknown as well as the mean. "
            "Fourth, Laplace's approximation, for posteriors with no closed form. "
            "And fifth, comparing two models with a Bayes factor."
        ) as t:
            for i, cue in enumerate(["First, updating", "Second, prediction", "Third, the normal", "Fourth, Laplace",
                                     "And fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(rows[i], shift=RIGHT * 0.15), run_time=0.6)

    # Thread 1: sequential updating and the exponential family ----------------

    def sequential_rule(self):
        self.slide("sequential-rule", "Yesterday's posterior is today's prior", book_section="s-conjugate-families")
        d = kit.Derivation(
            [
                r"\pi(\theta \mid x_1, x_2) &\propto f(x_1, x_2 \mid \theta)\,\pi(\theta)",
                r"&= f(x_2 \mid \theta)\,f(x_1 \mid \theta)\,\pi(\theta)",
                r"&\propto f(x_2 \mid \theta)\,\pi(\theta \mid x_1)",
            ]
        )
        b = Brace(d.lines[2][1], DOWN, color=self.color)
        bl = kit.prose(r"likelihood of batch 2 $\times$ posterior after batch 1", size=th.SIZE_SMALL,
                       color=self.color, width=None).next_to(b, DOWN, buff=0.12)
        cond = kit.callout("assumption", r"$X_1$ and $X_2$ independent \textbf{given} $\theta$, and the same "
                           r"$\theta$ for both batches.", self.tier, width=10.5, size=th.SIZE_SMALL)
        col = VGroup(VGroup(d, b, bl), cond).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Suppose the data arrive in two batches, x one and then x two. "
            "Updating on both at once uses their joint likelihood times the prior. "
            "If the batches are independent given θ, that joint likelihood factorises. "
            "Group the first likelihood with the prior, and you recognise the posterior after batch one. "
            "So the posterior after batch one plays the part of the prior for batch two. "
            "The step needs one condition: both batches share the same θ, and are independent once you know it."
        ) as t:
            t.wait_until("Updating on both")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("If the batches")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Group the first")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("So the posterior after")
            self.play(GrowFromCenter(b), FadeIn(bl), run_time=0.8)
            t.wait_until("The step needs")
            self.play(FadeIn(cond, shift=UP * 0.1), run_time=0.8)

    def sequential_shots(self):
        self.slide("thirty-shots", "Thirty shots, one at a time", book_section="s-conjugate-families")
        ax = kit.axes([0, 1, 0.1], [0, 6.5, 1], width=7.6, height=3.6, show_y_axis=False,
                      x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0], decimals=1, x_label=r"\theta")
        prior = kit.density(ax, lambda v: stats.beta.pdf(v, 7, 3), color=self.colors[1], fill_opacity=0.0,
                            stroke=2.5)
        dots = VGroup()
        for i, s in enumerate(SHOTS):
            dot = Circle(radius=0.085, stroke_color=self.color, stroke_width=2,
                         fill_color=self.color, fill_opacity=1.0 if s else 0.0)
            dots.add(dot)
        dots.arrange(RIGHT, buff=0.08)
        for j in (10, 20):
            for d in dots[j:]:
                d.shift(RIGHT * 0.22)
        legend = kit.prose(r"filled: made \quad open: missed", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        top = VGroup(dots, legend).arrange(DOWN, buff=0.2)
        k = ValueTracker(0)
        readout_slot = kit.math_label(r"\text{Beta}(30, 10):\ \text{mean } 0.750", size=th.SIZE_BODY).set_opacity(0)
        panel = VGroup(readout_slot)
        col = VGroup(top, VGroup(ax, prior), panel).arrange(DOWN, buff=0.35)
        self.place(col)

        def counts():
            i = int(round(k.get_value()))
            made = sum(SHOTS[:i])
            return 7 + made, 3 + i - made

        def post():
            a, b = counts()
            return kit.density(ax, lambda v: stats.beta.pdf(v, a, b), color=self.color, fill_opacity=0.2)

        def readout():
            a, b = counts()
            m = kit.math_label(rf"\text{{Beta}}({a}, {b}):\ \text{{mean }} {a / (a + b):.3f}", size=th.SIZE_BODY,
                               color=th.INK)
            return m.move_to(readout_slot)

        def pointer():
            i = int(round(k.get_value()))
            if i == 0:
                return VGroup()
            d = dots[i - 1]
            return Triangle(color=self.color, fill_opacity=1, stroke_width=0).scale(0.07).rotate(PI).next_to(d, UP,
                                                                                                          buff=0.06)

        live, live_read, live_ptr = always_redraw(post), always_redraw(readout), always_redraw(pointer)
        with self.narrate(
            "Watch it shot by shot. "
            "The faint curve is the beta 7, 3 prior. "
            "Each make adds 1 to the first parameter, and each miss adds 1 to the second. "
            "After the first session of ten, with six makes, the posterior is beta 13, 7, with mean 0.65. "
            "The second session goes nine for ten, and the posterior moves to beta 22, 8. "
            "After the third, it is beta 30, 10, exactly what the single update on all 30 shots gave. "
            "Each step is small, and the curve narrows as the evidence piles up."
        ) as t:
            self.play(Create(ax), FadeIn(prior), FadeIn(legend), run_time=0.8)
            self.add(live, live_read, live_ptr)
            t.wait_until("Each make adds")
            self.play(LaggedStart(*[FadeIn(d) for d in dots[:10]], lag_ratio=0.15),
                      k.animate(rate_func=linear).set_value(10), run_time=t.until("After the first session") + 1.5)
            t.wait_until("The second session")
            self.play(LaggedStart(*[FadeIn(d) for d in dots[10:20]], lag_ratio=0.15),
                      k.animate(rate_func=linear).set_value(20), run_time=3.0)
            t.wait_until("After the third")
            self.play(LaggedStart(*[FadeIn(d) for d in dots[20:]], lag_ratio=0.15),
                      k.animate(rate_func=linear).set_value(30), run_time=3.0)

    def sequential_order(self):
        self.slide("order-free", "The order of the shots does not matter", book_section="s-assumptions-and-when-they-fail")
        ax = kit.axes([0, 30, 5], [0.5, 0.85, 0.05], width=7.2, height=3.6, x_numbers=[0, 10, 20, 30],
                      y_numbers=[0.5, 0.6, 0.7, 0.8], decimals=0, x_label=r"\text{shots seen}",
                      y_label=r"\mathbb{E}[\theta \mid \text{shots}]")
        for lab, v in zip(ax.number_labels[4:], [0.5, 0.6, 0.7, 0.8]):
            lab.become(kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, v), LEFT, buff=0.14))

        def path(seq):
            a, b, pts = 7, 3, [(0, 0.7)]
            for i, s in enumerate(seq):
                a += s
                b += 1 - s
                pts.append((i + 1, a / (a + b)))
            return VMobject().set_points_as_corners([ax.c2p(x, y) for x, y in pts])

        fwd = path(SHOTS).set_stroke(self.color, width=th.STROKE_CURVE)
        rev = path(SHOTS[::-1]).set_stroke(self.colors[1], width=th.STROKE_CURVE)
        end = Dot(ax.c2p(30, 0.75), radius=0.09, color=th.INK)
        end_tag = kit.math_label(r"0.75", size=th.SIZE_LABEL, color=th.INK).next_to(end, RIGHT, buff=0.12)
        key = kit.legend([(r"\text{as shot}", self.color), (r"\text{reversed}", self.colors[1])])
        plot = VGroup(ax, fwd, rev, end, end_tag)
        notes = kit.bullets(
            [
                r"The posterior depends on the data only through $n$ and the count of makes.",
                r"If the player warms up or tires, $\theta$ is not one number, and the order matters.",
            ],
            size=th.SIZE_SMALL, width=4.6,
        )
        side = VGroup(key, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Here is the posterior mean after each shot, in the order the shots happened. "
            "Reverse the order and the path is different, because the early shots are different. "
            "But both paths end at exactly 0.75. "
            "The posterior depends on the data only through the number of shots and the number of makes, so "
            "any order gives the same answer. "
            "That is a consequence of the model, not of the data. "
            "If the player warms up during a session, θ is not one fixed number, and a model that ignores the "
            "order is wrong."
        ) as t:
            self.play(Create(ax), FadeIn(key[0]), run_time=0.7)
            self.play(Create(fwd), run_time=2.0)
            t.wait_until("Reverse the order")
            self.play(Create(rev), FadeIn(key[1]), run_time=2.0)
            t.wait_until("But both paths")
            self.play(FadeIn(end, scale=0.5), FadeIn(end_tag), run_time=0.6)
            t.wait_until("The posterior depends")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("If the player")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)

    def expfam_form(self):
        self.slide("exponential-family", "One shape behind the conjugate pairs", book_section="s-conjugate-families")
        f = kit.formula(r"f(x \mid \eta)", r"=", r"h(x)\,", r"\exp\{", r"\eta\,T(x)", r"-", r"A(\eta)", r"\}")
        f[4].set_color(self.color)
        f[6].set_color(self.colors[1])
        b1 = Brace(f[4], DOWN, color=self.color)
        l1 = kit.prose(r"natural parameter $\times$ sufficient statistic", size=th.SIZE_LABEL, color=self.color,
                       width=None).next_to(b1, DOWN, buff=0.1)
        b2 = Brace(f[6], UP, color=self.colors[1])
        l2 = kit.prose(r"normaliser", size=th.SIZE_LABEL, color=self.colors[1], width=None).next_to(b2, UP, 0.1)
        eq = VGroup(f, b1, l1, b2, l2)
        ex = kit.Derivation(
            [
                r"\theta^x(1-\theta)^{1-x} &= \exp\Big\{x \log\tfrac{\theta}{1-\theta} + \log(1-\theta)\Big\}",
                r"\eta &= \log\tfrac{\theta}{1-\theta}, \quad T(x) = x, \quad A(\eta) = \log(1 + e^{\eta})",
            ],
            size=th.SIZE_MATH_SMALL - 2,
        )
        cap = kit.prose(r"Bernoulli, one shot:", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        exg = VGroup(cap, ex).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        col = VGroup(eq, exg).arrange(DOWN, buff=0.8)
        self.place(col)
        with self.narrate(
            "Why do the beta, gamma, and normal priors work so neatly? "
            "Their likelihoods share one shape, the exponential family. "
            "The density is a function of x alone, times the exponential of a parameter eta times a statistic T "
            "of x, minus a normalising function A of eta. "
            "Eta is called the natural parameter, and T is the sufficient statistic. "
            "A single free throw fits the pattern. "
            "Rewrite θ to the x times one minus θ to the one minus x as an exponential, and you can read off eta "
            "as the log-odds, T of x as x itself, and A as the log of one plus e to the eta."
        ) as t:
            t.wait_until("The density is")
            self.play(Write(f), run_time=1.6)
            t.wait_until("Eta is called")
            self.play(GrowFromCenter(b1), FadeIn(l1), GrowFromCenter(b2), FadeIn(l2), run_time=0.8)
            t.wait_until("A single free")
            self.play(FadeIn(cap), ex.show(0), run_time=1.2)
            t.wait_until("Rewrite θ")
            self.play(ex.show(1), run_time=1.2)

    def expfam_conjugate(self):
        self.slide("pseudo-data", "A conjugate prior is imaginary data", book_section="s-completing-the-square-the-normal-normal-posterior-derived")
        d = kit.Derivation(
            [
                r"L(\eta \mid x) &\propto \exp\Big\{\eta \textstyle\sum_i T(x_i) - n\,A(\eta)\Big\}",
                r"\pi(\eta) &\propto \exp\big\{\eta\,\chi - \nu\,A(\eta)\big\}",
                r"\pi(\eta \mid x) &\propto \exp\Big\{\eta\,\big(\chi + \textstyle\sum_i T(x_i)\big) - (\nu + n)\,A(\eta)\Big\}",
            ]
        )
        d.lines[1].set_color(self.colors[1])
        lab = VGroup(
            kit.prose(r"$n$ real observations, total $\sum T(x_i)$", size=th.SIZE_SMALL, color=th.INK_3, width=None),
            kit.prose(r"$\nu$ imaginary observations, total $\chi$", size=th.SIZE_SMALL, color=self.colors[1],
                      width=None),
            kit.prose(r"add the totals, add the counts", size=th.SIZE_SMALL, color=self.color, width=None),
        )
        for line, l in zip(d.lines, lab):
            l.next_to(line, DOWN, buff=0.12).align_to(d, LEFT)
        d2 = VGroup(*[VGroup(line, l) for line, l in zip(d.lines, lab)]).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(d2)
        with self.narrate_fixed(
            "With n observations, the likelihood keeps the same shape. "
            "The statistic is summed, and A of eta is multiplied by n. "
            "Choose a prior with the same shape, with two numbers in place of the data: a total χ, and a count "
            "ν. "
            "That prior is exactly the likelihood of ν imaginary observations whose statistics add to χ. "
            "Multiply prior and likelihood, and the exponents add. "
            "The posterior has the same shape with total χ plus the sum of T, and count ν plus n. "
            "So updating is adding totals and adding counts, which is why the parameters of a conjugate prior "
            "read as pseudo-data."
        ) as t:
            self.play(d.show(0), FadeIn(lab[0]), run_time=1.2)
            t.wait_until("Choose a prior")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("That prior is exactly")
            self.play(FadeIn(lab[1]), run_time=0.6)
            t.wait_until("Multiply prior")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("So updating")
            self.play(FadeIn(lab[2]), run_time=0.6)

    def expfam_table(self):
        self.slide("three-pairs", "Three familiar pairs, one recipe", book_section="s-conjugate-families")
        rows = [
            [r"Bernoulli$(\theta)$", r"$x$", r"$\log\frac{\theta}{1-\theta}$", r"$\text{Beta}(\chi,\ \nu - \chi)$"],
            [r"Poisson$(\theta)$", r"$x$", r"$\log\theta$", r"$\text{Gamma}(\chi,\ \nu)$"],
            [r"$N(\theta, \sigma^2)$, $\sigma^2$ known", r"$x$", r"$\theta/\sigma^2$", r"$N(\chi/\nu,\ \sigma^2/\nu)$"],
        ]
        tab = kit.table(rows, header=["data model", r"$T(x)$", r"$\eta$", "conjugate prior in $\\theta$"],
                        align=["l", "c", "c", "l"], size=th.SIZE_SMALL, row_gap=0.36)
        reading = kit.bullets(
            [
                r"Beta$(7, 3)$: 7 makes in $\nu = 10$ imaginary shots.",
                r"Gamma$(a, b)$: $a$ events in $b$ imaginary days.",
                r"$N(\mu_0, \sigma^2/\nu)$: $\nu$ imaginary readings averaging $\mu_0$.",
            ],
            size=th.SIZE_SMALL, width=11.0, buff=0.22,
        )
        col = VGroup(tab, reading).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate_fixed(
            "Run the recipe on three data models. "
            "For Bernoulli data the conjugate prior, written as a density in θ, is a beta with parameters χ "
            "and ν minus χ. "
            "For Poisson counts it is a gamma with shape χ and rate ν. "
            "For a normal mean with known variance, it is a normal centred at χ over ν, with variance σ² over ν. "
            "So the free-throw prior beta 7, 3 is seven makes in ten imaginary shots. "
            "A gamma a, b prior is a events in b imaginary days. "
            "And a normal prior is ν imaginary readings with mean μ nought."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            for i, cue in enumerate(["For Bernoulli", "For Poisson", "For a normal mean"]):
                t.wait_until(cue)
                self.play(FadeIn(VGroup(*tab.cells[i + 1]), shift=RIGHT * 0.1), run_time=0.7)
            for i, cue in enumerate(["So the free-throw", "A gamma a, b", "And a normal prior"]):
                t.wait_until(cue)
                self.play(FadeIn(reading[i], shift=RIGHT * 0.15), run_time=0.6)

    def expfam_mean(self):
        self.slide("linear-mean", "The posterior mean is linear in the data", book_section="s-conjugate-families")
        f = kit.formula(r"\mathbb{E}\big[\mathbb{E}(T \mid \eta) \,\big|\, x\big]", r"=",
                        r"\frac{\chi + \sum_i T(x_i)}{\nu + n}", r"=",
                        r"\frac{\nu}{\nu + n}", r"\frac{\chi}{\nu}", r"+", r"\frac{n}{\nu + n}", r"\bar T",
                        size=th.SIZE_MATH_SMALL)
        f[4].set_color(self.colors[1])
        f[7].set_color(self.colors[2])
        b1 = Brace(f[4:6], DOWN, color=self.colors[1])
        l1 = kit.label("prior mean", size=th.SIZE_LABEL, color=self.colors[1]).next_to(b1, DOWN, 0.1)
        b2 = Brace(f[7:9], DOWN, color=self.colors[2])
        l2 = kit.label("data mean", size=th.SIZE_LABEL, color=self.colors[2]).next_to(b2, DOWN, 0.1)
        eq = VGroup(f, b1, l1, b2, l2)
        ex = kit.formula(r"\text{free throws: }\ \frac{7 + 23}{10 + 30} = \frac{10}{40}(0.70) + \frac{30}{40}(0.767) = 0.75",
                         size=th.SIZE_MATH_SMALL - 2, color=self.color)
        cond = kit.callout("note", r"Exact for a prior of this form with density in $\eta$ (Diaconis and Ylvisaker). "
                           r"Outside exponential families, conjugate priors of fixed size are rare.", self.tier,
                           width=11.0, size=th.SIZE_SMALL)
        col = VGroup(eq, ex, cond).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate_fixed(
            "The pseudo-data reading has a striking consequence. "
            "The posterior mean of the expected statistic is the total over the count: χ plus the sum of T, over "
            "ν plus n. "
            "Split that fraction and it is a weighted average of the prior's mean and the data's mean, with "
            "weights proportional to the imaginary and real sample sizes. "
            "For the free throws, ten imaginary shots at 0.7 and thirty real ones at about 0.77 average to 0.75. "
            "This linearity is exact for a conjugate prior of this form, a result due to Diaconis and Ylvisaker. "
            "Beyond exponential families, a conjugate prior with a fixed number of parameters is rare, which is "
            "why most real posteriors need the approximations later in this lecture."
        ) as t:
            t.wait_until("The posterior mean of")
            self.play(Write(f[0:3]), run_time=1.2)
            t.wait_until("Split that fraction")
            self.play(Write(f[3:]), run_time=1.2)
            self.play(GrowFromCenter(b1), FadeIn(l1), GrowFromCenter(b2), FadeIn(l2), run_time=0.8)
            t.wait_until("For the free throws")
            self.play(Write(ex), run_time=1.2)
            t.wait_until("This linearity")
            self.play(FadeIn(cond, shift=UP * 0.1), run_time=0.8)

    # Thread 2: predictive distributions and checks ---------------------------

    def predictive_idea(self):
        self.slide("predictive", "Predicting means averaging over θ",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        f = kit.formula(r"p(\tilde y \mid x)", r"=", r"\int_\Theta", r"f(\tilde y \mid \theta)", r"\,",
                        r"\pi(\theta \mid x)", r"\,d\theta")
        f[3].set_color(self.colors[2])
        f[5].set_color(self.color)
        b1 = Brace(f[3], DOWN, color=self.colors[2])
        l1 = kit.prose("model for a future $\\tilde y$", size=th.SIZE_LABEL, color=self.colors[2],
                       width=None).next_to(b1, DOWN, 0.1)
        b2 = Brace(f[5], UP, color=self.color)
        l2 = kit.prose("what you believe about $\\theta$", size=th.SIZE_LABEL, color=self.color,
                       width=None).next_to(b2, UP, 0.1)
        eq = VGroup(f, b1, l1, b2, l2)
        two = kit.table(
            [[r"plug-in", r"$f(\tilde y \mid \hat\theta)$", r"treats $\hat\theta$ as the truth"],
             [r"predictive", r"$\int f(\tilde y \mid \theta)\,\pi(\theta \mid x)\,d\theta$",
              r"carries the uncertainty about $\theta$"]],
            header=["", "distribution", "what it assumes"], align=["l", "l", "l"], size=th.SIZE_SMALL,
        )
        col = VGroup(eq, two).arrange(DOWN, buff=0.8)
        self.place(col)
        with self.narrate(
            "Often the goal is not θ at all, but the next observation, call it y tilde. "
            "Given θ, the model says how y tilde behaves. "
            "You don't know θ, but you have a posterior for it. "
            "So weight each possible θ by its posterior density and average: that is the posterior predictive "
            "distribution. "
            "The tempting shortcut is to plug in a single estimate and use the model at that value. "
            "The plug-in forgets that θ is uncertain, so its predictions are too confident. "
            "The predictive distribution keeps that uncertainty."
        ) as t:
            t.wait_until("Given θ")
            self.play(Write(f), run_time=1.4)
            self.play(GrowFromCenter(b1), FadeIn(l1), run_time=0.6)
            t.wait_until("You don't know")
            self.play(GrowFromCenter(b2), FadeIn(l2), run_time=0.6)
            t.wait_until("The tempting shortcut")
            self.play(FadeIn(two.rules), FadeIn(VGroup(*two.cells[0])), FadeIn(VGroup(*two.cells[1])), run_time=0.8)
            t.wait_until("The predictive distribution keeps")
            self.play(FadeIn(VGroup(*two.cells[2])), run_time=0.7)

    def next_shot(self):
        self.slide("next-shot", "The next shot", book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        d = kit.Derivation(
            [
                r"P(\tilde y = 1 \mid x) &= \int_0^1 \theta\,\pi(\theta \mid x)\,d\theta",
                r"&= \mathbb{E}[\theta \mid x] = \frac{a + x}{a + b + n}",
                r"&= \frac{30}{40} = 0.75",
            ]
        )
        ax = kit.axes([0, 1, 0.1], [0, 6.5, 1], width=5.4, height=2.8, show_y_axis=False,
                      x_numbers=[0, 0.5, 1.0], decimals=1, x_label=r"\theta")
        post = kit.density(ax, lambda v: stats.beta.pdf(v, 30, 10), color=self.color, fill_opacity=0.2)
        mean_l = kit.vline(ax, 0.75, stats.beta.pdf(0.75, 30, 10), color=self.color)
        plot = VGroup(ax, post, mean_l)
        laplace = kit.callout("note", r"Uniform prior, $a = b = 1$: Laplace's rule of succession, "
                              r"$(x + 1)/(n + 2)$. After 10 makes in 10, it says $11/12$, not 1.", self.tier,
                              width=5.8, size=th.SIZE_SMALL)
        right = VGroup(plot, laplace).arrange(DOWN, buff=0.4)
        row = VGroup(d, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Start with one shot. "
            "Given θ, the next shot goes in with probability θ. "
            "Averaging θ over the posterior gives the posterior mean. "
            "For a beta prior and binomial data, that is a plus x over a plus b plus n. "
            "For the free throws it is 30 over 40, so 0.75. "
            "With a uniform prior this is Laplace's rule of succession. "
            "After ten makes in ten shots, it predicts eleven twelfths for the next one, not certainty."
        ) as t:
            t.wait_until("Given θ")
            self.play(d.show(0), Create(ax), FadeIn(post), run_time=1.2)
            t.wait_until("Averaging θ")
            self.play(Create(mean_l), run_time=0.6)
            t.wait_until("For a beta prior")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("For the free throws")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("With a uniform")
            self.play(FadeIn(laplace, shift=UP * 0.1), run_time=0.8)

    def next_ten(self):
        self.slide("next-ten", "The next ten shots: wider than binomial",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        ks = np.arange(0, 11)
        bb = stats.betabinom(10, 30, 10).pmf(ks)
        bi = stats.binom(10, 0.75).pmf(ks)
        ax = kit.axes([-0.6, 10.6, 1], [0, 0.3, 0.1], width=8.0, height=3.8, x_numbers=list(range(0, 11)),
                      y_numbers=[0, 0.1, 0.2, 0.3], decimals=0, x_label=r"\text{makes in the next 10}")
        for lab, v in zip(ax.number_labels[11:], [0, 0.1, 0.2, 0.3]):
            relabel = kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(-0.6, v), LEFT, buff=0.14)
            lab.become(relabel)
        bars_bi = pmf_bars(ax, ks, bi, self.colors[1], offset=-0.19, width=0.36, opacity=0.35)
        bars_bb = pmf_bars(ax, ks, bb, self.color, offset=0.19, width=0.36, opacity=0.55)
        key = kit.legend([(r"\text{plug-in Binomial}(10, 0.75)", self.colors[1]),
                          (r"\text{predictive beta-binomial}", self.color)], size=th.SIZE_LABEL - 2)
        key.next_to(ax.c2p(0.4, 0.3), RIGHT, buff=0.1).align_to(ax.c2p(0.4, 0.3), UP)
        plot = VGroup(ax, bars_bi, bars_bb, key)
        tab = kit.table(
            [[r"variance", "1.88", "2.29"], [r"$P(10 \text{ of } 10)$", "0.056", "0.077"],
             [r"$P(\le 5)$", "0.078", "0.101"]],
            header=["", "plug-in", "predictive"], align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        for cell in [tab.cells[r][2] for r in range(1, 4)]:
            cell.set_color(self.color)
        row = VGroup(plot, tab).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "For ten future shots the difference shows. "
            "The plug-in answer is binomial with ten trials and probability 0.75. "
            "The predictive answer averages that binomial over the beta 30, 10 posterior, which gives the "
            "beta-binomial distribution. "
            "Both have mean 7.5, but the predictive is more spread out. "
            "Its variance is 2.29 against 1.88. "
            "A perfect ten has predictive probability 0.077, not 0.056, and five or fewer has 0.10, not 0.08. "
            "Both tails are heavier, because the player might be better or worse than 0.75."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("The plug-in answer")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars_bi], lag_ratio=0.06), FadeIn(key[0]),
                      run_time=1.2)
            t.wait_until("The predictive answer")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars_bb], lag_ratio=0.06), FadeIn(key[1]),
                      run_time=1.2)
            t.wait_until("Its variance")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("A perfect ten")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(VGroup(*tab.cells[3])), run_time=0.8)

    def extra_spread(self):
        self.slide("extra-spread", "Where the extra spread comes from",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        f = kit.formula(r"\operatorname{Var}(\tilde Y \mid x)", r"=",
                        r"\mathbb{E}\big[\operatorname{Var}(\tilde Y \mid \theta) \,\big|\, x\big]", r"+",
                        r"\operatorname{Var}\big(\mathbb{E}[\tilde Y \mid \theta] \,\big|\, x\big)",
                        size=th.SIZE_MATH_SMALL)
        f[2].set_color(self.colors[1])
        f[4].set_color(self.color)
        b1 = Brace(f[2], DOWN, color=self.colors[1])
        l1 = kit.prose(r"noise in the shots\\ $1.83$", size=th.SIZE_SMALL, color=self.colors[1], width=3.4,
                       align="center").next_to(b1, DOWN, 0.1)
        b2 = Brace(f[4], DOWN, color=self.color)
        l2 = kit.prose(r"uncertainty about $\theta$\\ $0.46$", size=th.SIZE_SMALL, color=self.color, width=3.4,
                       align="center").next_to(b2, DOWN, 0.1)
        eq = VGroup(f, b1, l1, b2, l2)
        # A bar split into the two parts.
        unit = 2.4
        part1 = Rectangle(width=1.829 * unit, height=0.5, fill_color=self.colors[1], fill_opacity=0.5, stroke_width=0)
        part2 = Rectangle(width=0.457 * unit, height=0.5, fill_color=self.color, fill_opacity=0.7, stroke_width=0)
        bar = VGroup(part1, part2).arrange(RIGHT, buff=0)
        plug = Rectangle(width=1.875 * unit, height=0.5, stroke_color=th.INK_3, stroke_width=2, fill_opacity=0)
        plug.align_to(bar, LEFT).next_to(bar, DOWN, buff=0.3, coor_mask=[0, 1, 0])
        tl = kit.prose(r"predictive variance $2.29$", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        tl.next_to(bar, RIGHT, buff=0.3)
        pl = kit.prose(r"plug-in variance $10(0.75)(0.25) = 1.88$", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        pl.next_to(plug, RIGHT, buff=0.3)
        bars_g = VGroup(bar, plug, tl, pl)
        shrink = kit.prose(r"As $n$ grows the second part shrinks like $1/n$; the first never does.",
                           size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(eq, bars_g, shrink).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "The law of total variance explains the gap. "
            "The predictive variance is the average variance given θ, plus the variance of the conditional mean. "
            "The first part is the shot-to-shot noise, about 1.83. "
            "The second is your uncertainty about θ itself, about 0.46. "
            "The plug-in keeps something like the first part and drops the second entirely. "
            "As n grows, the posterior narrows and the second part shrinks like one over n. "
            "The first part never shrinks: ten shots stay random even if you knew θ exactly."
        ) as t:
            t.wait_until("The predictive variance is")
            self.play(Write(f), run_time=1.4)
            t.wait_until("The first part is")
            self.play(GrowFromCenter(b1), FadeIn(l1), GrowFromEdge(part1, LEFT), run_time=0.9)
            t.wait_until("The second is")
            self.play(GrowFromCenter(b2), FadeIn(l2), GrowFromEdge(part2, LEFT), FadeIn(tl), run_time=0.9)
            t.wait_until("The plug-in keeps")
            self.play(Create(plug), FadeIn(pl), run_time=0.8)
            t.wait_until("As n grows")
            self.play(FadeIn(shrink), run_time=0.7)

    def nb_mixture(self):
        self.slide("gamma-poisson-mixture", "Mixing Poissons gives a negative binomial",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        ks = np.arange(0, 16)
        ax = kit.axes([-0.6, 15.6, 1], [0, 0.34, 0.05], width=7.4, height=3.8, x_numbers=[0, 5, 10, 15],
                      show_y_axis=False, x_label=r"y")
        thetas = [1.6, 2.8, 4.0, 5.6, 7.5]
        polys = VGroup()
        for i, lam in enumerate(thetas):
            pts = [ax.c2p(k, stats.poisson.pmf(k, lam)) for k in ks]
            line = VMobject().set_points_as_corners(pts).set_stroke(th.INK_4, width=2, opacity=0.8)
            dts = VGroup(*[Dot(p, radius=0.04, color=th.INK_4) for p in pts])
            polys.add(VGroup(line, dts))
        nb = stats.nbinom(4, 0.5).pmf(ks)
        nb_bars = pmf_bars(ax, ks, nb, self.color, width=0.7, opacity=0.45)
        plot = VGroup(ax, polys, nb_bars)
        f = kit.formula(r"\theta \sim \text{Gamma}(a, b),\quad Y \mid \theta \sim \text{Poisson}(\theta)",
                        size=th.SIZE_MATH_SMALL - 4)
        g = kit.formula(r"p(y) = \frac{\Gamma(a + y)}{\Gamma(a)\,y!}\Big(\frac{b}{b+1}\Big)^{a}\Big(\frac{1}{b+1}\Big)^{y}",
                        size=th.SIZE_MATH_SMALL - 4, color=self.color)
        mv = kit.formula(r"\mathbb{E}Y = \frac{a}{b},\quad \operatorname{Var}Y = \frac{a}{b} + \frac{a}{b^2}",
                         size=th.SIZE_MATH_SMALL - 4)
        cap = kit.prose(r"Grey: Poisson for single rates. Bars: the mixture for Gamma$(4, 1)$, mean 4, variance 8.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=5.2)
        side = VGroup(f, g, mv, cap).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The same averaging works for counts. "
            "A help desk logs support tickets each day, and you model a day's count as Poisson with rate θ. "
            "Each grey curve is the Poisson distribution for one possible rate. "
            "Put a gamma a, b distribution on the rate, and average the Poissons with gamma weights. "
            "The integral has a closed form: the negative binomial distribution. "
            "Its mean is a over b, the same as the Poisson's average rate. "
            "Its variance has an extra term, a over b squared, which comes from not knowing the rate. "
            "For a gamma 4, 1 prior, the mean is 4 and the variance is 8, twice what a Poisson with rate 4 allows."
        ) as t:
            self.play(Create(ax), FadeIn(f), run_time=0.8)
            t.wait_until("Each grey curve")
            self.play(LaggedStart(*[Create(p) for p in polys], lag_ratio=0.3), run_time=2.0)
            t.wait_until("Put a gamma")
            self.play(polys.animate.set_opacity(0.35), LaggedStart(*[GrowFromEdge(b, DOWN) for b in nb_bars],
                                                                   lag_ratio=0.05), run_time=1.6)
            t.wait_until("The integral has")
            self.play(Write(g), run_time=1.2)
            t.wait_until("Its mean is")
            self.play(Write(mv), run_time=1.0)
            t.wait_until("For a gamma 4, 1")
            self.play(FadeIn(cap), run_time=0.7)

    def nb_tickets(self):
        self.slide("ticket-predictive", "Before and after twelve days of tickets",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        ks = np.arange(0, 16)
        ax = kit.axes([-0.6, 15.6, 1], [0, 0.22, 0.05], width=7.4, height=3.4, x_numbers=[0, 5, 10, 15],
                      show_y_axis=False, x_label=r"\text{tickets tomorrow}")
        prior_p = pmf_bars(ax, ks, stats.nbinom(4, 0.5).pmf(ks), self.colors[1], offset=-0.19, width=0.36,
                           opacity=0.35)
        post_p = pmf_bars(ax, ks, stats.nbinom(52, 13 / 14).pmf(ks), self.color, offset=0.19, width=0.36,
                          opacity=0.6)
        key = kit.legend([(r"\text{prior predictive NB}(4, \tfrac12)", self.colors[1]),
                          (r"\text{posterior predictive NB}(52, \tfrac{13}{14})", self.color)], size=th.SIZE_LABEL - 2)
        key.next_to(ax.c2p(15.6, 0.22), LEFT, buff=0.1).align_to(ax.c2p(15.6, 0.22), UP)
        plot = VGroup(ax, prior_p, post_p, key)
        data = kit.prose(r"Counts: 2, 7, 1, 0, 9, 3, 12, 4, 1, 6, 2, 1. \quad Total 48 in 12 days.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=None)
        upd = kit.formula(r"\text{Gamma}(4, 1) \;\to\; \text{Gamma}(4 + 48,\ 1 + 12) = \text{Gamma}(52, 13)",
                          size=th.SIZE_MATH_SMALL - 4)
        tab = kit.table([["prior predictive", "4", "8.00"], ["posterior predictive", "4", "4.31"],
                         [r"Poisson$(4)$ plug-in", "4", "4.00"]],
                        header=["", "mean", "variance"], align=["l", "r", "r"], size=th.SIZE_SMALL)
        side = VGroup(upd, tab).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        col = VGroup(data, row).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Here are twelve days of tickets, 48 in total, an average of 4 a day. "
            "Before any data, the gamma 4, 1 prior gives a wide prior predictive, a negative binomial with "
            "variance 8. "
            "The gamma-Poisson update adds the count to the shape and the days to the rate, giving gamma 52, 13. "
            "The posterior predictive is negative binomial again, much tighter, with variance 4.31. "
            "That is barely more than the plug-in Poisson's 4, because twelve days pin the rate down well. "
            "So the model expects tomorrow's count to look Poisson with a rate near 4. "
            "Is that believable, given the data? Look again at the counts: a zero, a nine, a twelve."
        ) as t:
            self.play(FadeIn(data), Create(ax), run_time=0.8)
            t.wait_until("Before any data")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in prior_p], lag_ratio=0.04), FadeIn(key[0]),
                      FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=1.2)
            t.wait_until("The gamma-Poisson update")
            self.play(Write(upd), run_time=1.0)
            t.wait_until("The posterior predictive is")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in post_p], lag_ratio=0.04), FadeIn(key[1]),
                      FadeIn(VGroup(*tab.cells[2])), run_time=1.2)
            t.wait_until("That is barely")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)

    def ppc_idea(self):
        self.slide("ppc-recipe", "Check a model against its own predictions",
                   book_section="s-assumptions-and-when-they-fail")
        steps = kit.bullets(
            [
                r"Draw $\theta^{(r)}$ from the posterior $\pi(\theta \mid x)$.",
                r"Draw a replicate data set $x^{\text{rep}(r)}$ of the same size from $f(\cdot \mid \theta^{(r)})$.",
                r"Compute a statistic $T(x^{\text{rep}(r)})$ that targets a feature you doubt.",
                r"Repeat, and compare the observed $T(x)$ with the replicates: "
                r"$p_{\text{ppc}} = P\big(T(x^{\text{rep}}) \ge T(x) \mid x\big)$.",
            ],
            size=th.SIZE_SMALL, width=11.6, buff=0.3,
        )
        stat = kit.callout("example", r"Tickets: $T = S^2/\bar x$, the dispersion index. A Poisson model expects "
                           r"about 1. Observed: $14/4 = 3.5$.", self.tier, width=11.6, size=th.SIZE_SMALL)
        col = VGroup(steps, stat).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "A posterior predictive check makes that question precise. "
            "First, draw a value of θ from the posterior. "
            "Second, simulate a replicate data set of the same size from the model at that θ. "
            "Third, compute a statistic that targets a feature of the model you doubt. "
            "Repeat many times, and see where the observed statistic falls among the replicates. "
            "If the model is adequate, data like yours should look typical among its own predictions. "
            "For the tickets, the natural statistic is the dispersion index, the sample variance over the mean. "
            "A Poisson model expects it near 1. The observed value is 14 over 4, which is 3.5."
        ) as t:
            for i, cue in enumerate(["First, draw", "Second, simulate", "Third, compute", "Repeat many"]):
                t.wait_until(cue)
                self.play(FadeIn(steps[i], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("For the tickets")
            self.play(FadeIn(stat, shift=UP * 0.1), run_time=0.8)

    def ppc_dispersion(self):
        self.slide("ppc-dispersion", "The Poisson model cannot produce this spread",
                   book_section="s-assumptions-and-when-they-fail")
        r = kit.rng(1731)
        reps = 4000
        thetas = r.gamma(52, 1 / 13, reps)
        ys = r.poisson(thetas[:, None], (reps, 12))
        T = ys.var(1, ddof=1) / np.maximum(ys.mean(1), 1e-9)
        ax = kit.axes([0, 4.2, 0.5], [0, 1.4, 0.5], width=8.4, height=3.6, x_numbers=[0, 1, 2, 3, 4],
                      show_y_axis=False, x_label=r"T = S^2 / \bar x")
        edges = np.arange(0, 4.21, 0.1)
        hist = kit.RunningHistogram(ax, edges, color=self.colors[1], fill_opacity=0.45)
        obs = kit.vline(ax, 3.5, 1.25, color=self.color, stroke=4, dashed=False)
        obs_tag = kit.prose(r"observed $3.5$", size=th.SIZE_SMALL, color=self.color, width=None)
        obs_tag.next_to(obs, UP, buff=0.08)
        count = Integer(0, font_size=th.SIZE_SMALL * th.TEX_SCALE, color=th.INK_2)
        count_lab = kit.prose(r"replicate data sets:", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        counter = VGroup(count_lab, count).arrange(RIGHT, buff=0.15)
        res = kit.formula(rf"p_{{\text{{ppc}}}} = P(T^{{\text{{rep}}}} \ge 3.5 \mid x) < 0.001",
                          size=th.SIZE_MATH_SMALL - 2, color=self.color)
        lower = VGroup(counter, res).arrange(RIGHT, buff=1.0)
        col = VGroup(VGroup(ax, hist.bars, obs, obs_tag), lower).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Here is the check, run four thousand times. "
            "Each replicate draws a rate from the gamma 52, 13 posterior, then twelve Poisson days at that rate, "
            "and records the dispersion index. "
            "The replicates pile up around 1, as a Poisson model must. "
            "About ninety-nine percent of them fall below about 2.2. "
            "The observed value, 3.5, sits far out in the right tail. "
            "Only one replicate in four thousand reached it. "
            "The days vary far more than any single Poisson rate allows, so the model is wrong, however good its "
            "posterior for θ looks."
        ) as t:
            self.play(Create(ax), FadeIn(counter), run_time=0.8)
            self.add(hist.bars)
            done = 0
            for batch in (20, 80, 300, 1100, 2500):
                hist.add(T[done:done + batch])
                done += batch
                self.play(hist.update(), count.animate.set_value(done), run_time=0.9)
            t.wait_until("The observed value")
            self.play(Create(obs), FadeIn(obs_tag), run_time=0.8)
            t.wait_until("Only one replicate")
            self.play(Write(res), run_time=1.0)

    def ppc_statistics(self):
        self.slide("ppc-statistics", "A check sees only what its statistic measures",
                   book_section="s-assumptions-and-when-they-fail")
        tab = kit.table(
            [[r"dispersion $S^2/\bar x$", "3.5", r"$< 0.001$"],
             [r"largest count", "12", "0.02"],
             [r"number of zero days", "1", "0.22"]],
            header=["statistic $T$", "observed", r"$p_{\text{ppc}}$"], align=["l", "r", "r"], size=th.SIZE_SMALL,
            row_gap=0.32,
        )
        notes = kit.bullets(
            [
                r"Pick statistics that target an assumption: here, variance equal to the mean.",
                r"The data are used twice, so $p_{\text{ppc}}$ is conservative: it is not uniform when the model holds.",
                r"A fix: give each day its own rate. Counts become negative binomial; that is a hierarchical model "
                r"(chapter 23a).",
            ],
            size=th.SIZE_SMALL, width=11.4, buff=0.28,
        )
        col = VGroup(tab, notes).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The verdict depends on the statistic you choose. "
            "The dispersion index flags the model decisively. "
            "The largest count, 12, is also unusual, with a posterior predictive p-value of about 0.02. "
            "But the number of zero days looks entirely typical, at 0.22. "
            "A check sees only the feature its statistic measures, so choose statistics that target an assumption. "
            "Also, because the data are used twice, once to fit and once to check, these p-values tend to sit "
            "nearer a half than a uniform would. A small one is a strong signal, and a middling one proves little. "
            "The natural repair gives each day its own rate, which makes the counts negative binomial. "
            "That is a hierarchical model, the subject of chapter 23a."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for i, cue in enumerate(["The dispersion index", "The largest count", "But the number"]):
                t.wait_until(cue)
                self.play(FadeIn(VGroup(*tab.cells[i + 1]), shift=RIGHT * 0.1), run_time=0.6)
            for i, cue in enumerate(["A check sees", "Also, because", "The natural repair"]):
                t.wait_until(cue)
                self.play(FadeIn(notes[i], shift=RIGHT * 0.15), run_time=0.6)

    # Thread 3: normal model, both parameters unknown ---------------------------

    def nig_setup(self):
        self.slide("both-unknown", "When σ² is unknown too",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        x = np.array(READINGS)
        ax = kit.axes([-1.5, 4, 0.5], [0, 1, 1], width=8.6, height=1.4, show_y_axis=False,
                      x_numbers=[-1, 0, 1, 2, 3, 4], x_label=r"\text{error (mg)}")
        dots = kit.stacked_dots(ax, x, bin_width=0.25, color=self.colors[1], radius=0.09)
        xbar = kit.vline(ax, 1.5, 0.95, color=self.color, stroke=3, dashed=False)
        xbar_tag = kit.math_label(r"\bar x = 1.5", size=th.SIZE_LABEL, color=self.color).next_to(xbar, UP, 0.08)
        plot = VGroup(ax, dots, xbar, xbar_tag)
        stats_line = kit.formula(r"n = 10,\quad \bar x = 1.5,\quad S = 1.37,\quad S/\sqrt{n} = 0.433",
                                 size=th.SIZE_MATH_SMALL - 2)
        q = kit.callout("note", r"The normal-normal update assumed $\sigma^2$ known. Here both $\mu$ and $\sigma^2$ "
                        r"are unknown, and the prior must be a joint distribution for the pair.", self.tier,
                        width=11.0, size=th.SIZE_SMALL)
        col = VGroup(plot, stats_line, q).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The third thread is the normal model with both parameters unknown. "
            "A lab checks a balance against a reference mass, and records ten errors in milligrams. "
            "The sample mean is 1.5 and the sample standard deviation is 1.37. "
            "The normal prior for a mean that you may have met assumed σ² was known. "
            "Here it is not, so the parameter is the pair, μ and σ², and the prior must be a joint distribution "
            "for both. "
            "You want a posterior for μ that accounts honestly for not knowing σ²."
        ) as t:
            t.wait_until("A lab checks")
            self.play(Create(ax), LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.1), run_time=1.4)
            t.wait_until("The sample mean")
            self.play(Create(xbar), FadeIn(xbar_tag), Write(stats_line), run_time=1.0)
            t.wait_until("The normal prior")
            self.play(FadeIn(q, shift=UP * 0.1), run_time=0.8)

    def nig_prior(self):
        self.slide("nig-prior", "The normal-inverse-gamma prior",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        f1 = kit.formula(r"\sigma^2 \sim \text{Inv-Gamma}(a_0, b_0)", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\mu \mid \sigma^2 \sim N\!\big(\mu_0,\ \sigma^2/\kappa_0\big)", size=th.SIZE_MATH_SMALL)
        fs = VGroup(f1, f2).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        reading = kit.table(
            [[r"$\mu_0$, $\kappa_0$", r"$\kappa_0$ earlier readings, averaging $\mu_0$"],
             [r"$a_0$, $b_0$", r"$2a_0$ readings' worth of spread; $\mathbb{E}\sigma^2 = b_0/(a_0 - 1)$"]],
            header=["parameters", "read as pseudo-data"], align=["l", "l"], size=th.SIZE_SMALL,
        )
        why = kit.prose(r"The prior for $\mu$ scales with $\sigma^2$: a noisier balance makes you less sure of its "
                        r"offset too. That coupling is what keeps the update conjugate.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=10.5)
        col = VGroup(fs, reading, why).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The conjugate choice is built in two layers. "
            "First, σ² gets an inverse gamma prior, with shape a nought and scale b nought. "
            "Then, given σ², the mean is normal around μ nought, with variance σ² over kappa nought. "
            "Each parameter has a pseudo-data reading. "
            "Kappa nought is the number of earlier readings behind μ nought. "
            "And a nought and b nought describe the spread as if from about two a nought earlier readings. "
            "The prior for μ is scaled by σ², so a noisier instrument makes you less sure of its offset too. "
            "That coupling is what keeps the update conjugate."
        ) as t:
            t.wait_until("First, σ²")
            self.play(Write(f1), run_time=1.0)
            t.wait_until("Then, given σ²")
            self.play(Write(f2), run_time=1.0)
            t.wait_until("Each parameter has")
            self.play(FadeIn(reading.rules), FadeIn(VGroup(*reading.cells[0])), run_time=0.6)
            t.wait_until("Kappa nought is")
            self.play(FadeIn(VGroup(*reading.cells[1])), run_time=0.6)
            t.wait_until("And a nought")
            self.play(FadeIn(VGroup(*reading.cells[2])), run_time=0.6)
            t.wait_until("The prior for μ is")
            self.play(FadeIn(why), run_time=0.7)

    def nig_update(self):
        self.slide("nig-update", "Updating four numbers",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        d = kit.Derivation(
            [
                r"\kappa_n &= \kappa_0 + n",
                r"\mu_n &= \frac{\kappa_0\mu_0 + n\bar x}{\kappa_n}",
                r"a_n &= a_0 + \frac{n}{2}",
                r"b_n &= b_0 + \frac12\sum_i (x_i - \bar x)^2 + \frac{\kappa_0 n(\bar x - \mu_0)^2}{2\kappa_n}",
            ],
            dim=False,
        )
        tags = VGroup(
            kit.prose("counts add", size=th.SIZE_SMALL, color=self.color, width=None),
            kit.prose("pseudo-data average", size=th.SIZE_SMALL, color=self.color, width=None),
            kit.prose("half a degree of freedom per reading", size=th.SIZE_SMALL, color=self.color, width=None),
            kit.prose("spread within + prior-data conflict", size=th.SIZE_SMALL, color=self.color, width=None),
        )
        for line, tag in zip(d.lines, tags):
            tag.next_to(line, RIGHT, buff=0.5)
        x_right = max(t_.get_left()[0] for t_ in tags)
        for tag in tags:
            tag.shift(RIGHT * (x_right - tag.get_left()[0]))
        res = kit.formula(r"\text{posterior: } \text{Normal-Inv-Gamma}(\mu_n, \kappa_n, a_n, b_n)",
                          size=th.SIZE_MATH_SMALL - 2, color=self.color)
        col = VGroup(VGroup(d, tags), res).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate_fixed(
            "Multiplying the normal likelihood by this prior and collecting terms gives the same two-layer form, "
            "with four updated numbers. "
            "Kappa n is kappa nought plus n: the counts add. "
            "μ n is the pseudo-data average of μ nought and x̄. "
            "The shape a n gains a half for every reading. "
            "And the scale b n gains two pieces. "
            "The first is half the sum of squares within the sample. "
            "The second grows when x̄ is far from μ nought, so a conflict between prior and data widens the "
            "posterior for σ²."
        ) as t:
            t.wait_until("Kappa n is")
            self.play(d.show(0), FadeIn(tags[0]), run_time=0.8)
            t.wait_until("μ n is")
            self.play(d.show(1), FadeIn(tags[1]), run_time=0.8)
            t.wait_until("The shape a n")
            self.play(d.show(2), FadeIn(tags[2]), run_time=0.8)
            t.wait_until("And the scale")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("The second grows")
            self.play(FadeIn(tags[3]), FadeIn(res), run_time=0.8)

    def nig_marginal(self):
        self.slide("integrate-sigma", "Integrating σ² out gives a t",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        f = kit.formula(r"\pi(\mu \mid x) = \int_0^\infty \pi(\mu \mid \sigma^2, x)\,\pi(\sigma^2 \mid x)\,d\sigma^2",
                        size=th.SIZE_MATH_SMALL - 2)
        res = kit.formula(r"\mu \mid x \sim t_{2a_n}\!\Big(\mu_n,\ \frac{b_n}{a_n\kappa_n}\Big)",
                          size=th.SIZE_MATH_SMALL - 2, color=self.color)
        top = VGroup(f, res).arrange(RIGHT, buff=0.8)
        ax = kit.axes([-0.5, 3.5, 0.5], [0, 1.0, 0.5], width=8.4, height=3.3, x_numbers=[-0.5, 0.5, 1.5, 2.5, 3.5],
                      decimals=1, show_y_axis=False, x_label=r"\mu")
        edges = np.arange(-0.5, 3.51, 0.1)
        hist = kit.RunningHistogram(ax, edges, color=self.colors[1], fill_opacity=0.4)
        se = float(np.std(READINGS, ddof=1) / np.sqrt(10))
        tcurve = kit.density(ax, lambda v: stats.t.pdf(v, 9, 1.5, se), color=self.color, fill_opacity=0)
        ncurve = kit.density(ax, lambda v: stats.norm.pdf(v, 1.5, se), color=th.INK_3, fill_opacity=0, stroke=2.5)
        key = kit.legend([(r"t_9(1.5,\ 0.433^2)", self.color), (r"N(1.5,\ 0.433^2)", th.INK_3)],
                         size=th.SIZE_LABEL - 2)
        key.next_to(ax.c2p(3.5, 1.0), LEFT, buff=0.1).align_to(ax.c2p(3.5, 1.0), UP)
        plot = VGroup(ax, hist.bars, tcurve, ncurve, key)
        cap = kit.prose(r"Draws: $\sigma^2$ from its posterior, then $\mu \mid \sigma^2$. Reference prior "
                        r"(next slide), so $2a_n = n - 1 = 9$.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        col = VGroup(top, plot, cap).arrange(DOWN, buff=0.35)
        self.place(col)
        r = kit.rng(1732)
        ss = float(np.sum((np.array(READINGS) - 1.5) ** 2))
        sig2 = stats.invgamma.rvs(4.5, scale=ss / 2, size=3000, random_state=r)
        mus = r.normal(1.5, np.sqrt(sig2 / 10))
        with self.narrate_fixed(
            "You usually care about μ, and σ² is a nuisance. "
            "So integrate it out: average the conditional normal for μ over the posterior for σ². "
            "Watch that averaging happen by simulation, under the reference prior from the next slide. "
            "Each draw takes a σ² from its posterior, then a μ from the normal given that σ². "
            "Some draws of σ² are large, and those throw μ further out. "
            "The histogram settles onto a Student t distribution, with 2 a n degrees of freedom. "
            "Compare the grey normal with the same scale: the t has heavier tails, because σ² was estimated, "
            "not known. "
            "That is the Bayesian version of replacing z by t."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("Watch that averaging")
            self.play(Create(ax), FadeIn(cap), run_time=0.7)
            self.add(hist.bars)
            done = 0
            for batch in (30, 120, 450, 2400):
                hist.add(mus[done:done + batch])
                done += batch
                self.play(hist.update(), run_time=0.9)
            t.wait_until("The histogram settles")
            self.play(Create(tcurve.curve), Write(res), FadeIn(key[0]), run_time=1.2)
            t.wait_until("Compare the grey")
            self.play(Create(ncurve.curve), FadeIn(key[1]), run_time=1.0)

    def nig_reference(self):
        self.slide("reference-t", "The reference prior gives back the t-interval", book_section="s-improper-priors")
        d = kit.Derivation(
            [
                r"\pi(\mu, \sigma) \propto 1/\sigma &: \ \kappa_0 \to 0,\ a_0 \to -\tfrac12,\ b_0 \to 0",
                r"2a_n &= n - 1, \qquad \frac{b_n}{a_n \kappa_n} = \frac{S^2}{n}",
                r"\mu \mid x &\sim t_{n-1}\big(\bar x,\ S^2/n\big)",
                r"\bar x \pm t_{9,\,0.025}\,\frac{S}{\sqrt n} &= 1.5 \pm 2.262 \times 0.433 = (0.52,\ 2.48)",
            ],
            size=th.SIZE_MATH_SMALL - 2,
        )
        same = kit.callout("result", r"The $95\%$ credible interval equals the $95\%$ $t$ confidence interval "
                           r"from chapter 16, number for number. The interpretations still differ.", self.tier,
                           width=10.6, size=th.SIZE_SMALL)
        col = VGroup(d, same).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Take the improper prior proportional to one over σ, which is the limit of this family as kappa "
            "nought and b nought go to zero and a nought goes to minus a half. "
            "Then the degrees of freedom become n minus 1, and the squared scale becomes S² over n. "
            "So the posterior for μ is a t with n minus 1 degrees of freedom, centred on x̄, with scale S over "
            "root n. "
            "Its central 95 percent interval is x̄ plus or minus the t critical value times S over root n. "
            "For the balance that is 0.52 to 2.48: exactly the t confidence interval from chapter 16. "
            "The numbers agree, but one is a probability statement about μ, and the other a statement about the "
            "procedure."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Then the degrees")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So the posterior for μ")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Its central")
            self.play(d.show(3), run_time=1.2)
            t.wait_until("For the balance")
            self.play(FadeIn(same, shift=UP * 0.1), run_time=0.8)

    def nig_informative(self):
        self.slide("informative-nig", "An informative prior pulls and tightens",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        se = float(np.std(READINGS, ddof=1) / np.sqrt(10))
        ax = kit.axes([-1, 3.5, 0.5], [0, 1.2, 0.5], width=7.4, height=3.6, x_numbers=[-1, 0, 1, 2, 3],
                      show_y_axis=False, x_label=r"\mu")
        ref = kit.density(ax, lambda v: stats.t.pdf(v, 9, 1.5, se), color=self.colors[1], fill_opacity=0.08)
        inf = kit.density(ax, lambda v: stats.t.pdf(v, 16, 1.0, 0.36731), color=self.color, fill_opacity=0.2)
        lo1, hi1 = 0.52, 2.48
        lo2, hi2 = stats.t.ppf([0.025, 0.975], 16, 1.0, 0.36731)
        bar1 = Line(ax.c2p(lo1, 0), ax.c2p(hi1, 0), color=self.colors[1], stroke_width=5).shift(DOWN * 0.75)
        bar2 = Line(ax.c2p(lo2, 0), ax.c2p(hi2, 0), color=self.color, stroke_width=5).shift(DOWN * 0.95)
        key = kit.legend([(r"\text{reference: } t_9(1.5,\ 0.433^2)", self.colors[1]),
                          (r"\text{informative: } t_{16}(1.0,\ 0.367^2)", self.color)], size=th.SIZE_LABEL - 2)
        key.next_to(ax, UP, buff=0.25).align_to(ax, LEFT)
        bar_tag = kit.prose(r"$95\%$ intervals", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        bar_tag.next_to(VGroup(bar1, bar2), LEFT, buff=0.3)
        plot = VGroup(ax, ref, inf, bar1, bar2, bar_tag, key)
        tab = kit.table(
            [[r"$\kappa_n$", "15"], [r"$\mu_n$", "1.0"], [r"$a_n$", "8"], [r"$b_n$", "16.19"],
             [r"$95\%$", r"$(0.22,\ 1.78)$"]],
            header=["", "value"], align=["l", "r"], size=th.SIZE_SMALL,
        )
        prior = kit.prose(r"Prior: $\mu_0 = 0$, $\kappa_0 = 5$, $a_0 = 3$, $b_0 = 4$.", size=th.SIZE_SMALL,
                          color=th.INK_2, width=4.0)
        side = VGroup(prior, tab).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Suppose instead the balance was calibrated to zero error last month, and you trust that like five "
            "readings. "
            "Set μ nought to 0 and kappa nought to 5, with a nought 3 and b nought 4, a prior mean of 2 for σ². "
            "The update gives kappa n of 15, and μ n of 1.0: ten readings at 1.5 and five imaginary ones at 0. "
            "The degrees of freedom rise to 16, because the prior contributes information about σ² too. "
            "The 95 percent interval runs from 0.22 to 1.78. "
            "It is pulled towards zero, and narrower than the reference interval from 0.52 to 2.48."
        ) as t:
            self.play(Create(ax), FadeIn(ref), FadeIn(key[0]), Create(bar1), FadeIn(bar_tag), run_time=1.0)
            t.wait_until("Set μ nought")
            self.play(FadeIn(prior), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("The update gives")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), FadeIn(inf), FadeIn(key[1]),
                      run_time=1.0)
            t.wait_until("The degrees of freedom")
            self.play(FadeIn(VGroup(*tab.cells[3])), FadeIn(VGroup(*tab.cells[4])), run_time=0.7)
            t.wait_until("The 95 percent")
            self.play(FadeIn(VGroup(*tab.cells[5])), Create(bar2), run_time=0.8)

    def nig_predictive(self):
        self.slide("next-reading", "Predicting the next reading",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        s = float(np.std(READINGS, ddof=1))
        se = s / np.sqrt(10)
        ax = kit.axes([-3, 6, 1], [0, 1.0, 0.5], width=8.6, height=3.2, x_numbers=[-3, -2, -1, 0, 1, 2, 3, 4, 5, 6],
                      show_y_axis=False, x_label=r"\text{next error (mg)}")
        mu_post = kit.density(ax, lambda v: stats.t.pdf(v, 9, 1.5, se), color=th.INK_3, fill_opacity=0.0, stroke=2.5)
        pred = kit.density(ax, lambda v: stats.t.pdf(v, 9, 1.5, s * np.sqrt(1.1)), color=self.color,
                           fill_opacity=0.2)
        lo, hi = stats.t.ppf([0.025, 0.975], 9, 1.5, s * np.sqrt(1.1))
        shade = kit.tail(ax, pred.curve, lo, hi, color=self.color, opacity=0.25)
        key = kit.legend([(r"\text{posterior for } \mu", th.INK_3), (r"\text{predictive for } \tilde x", self.color)],
                         size=th.SIZE_LABEL - 2)
        key.next_to(ax.c2p(6, 1.0), LEFT, buff=0.1).align_to(ax.c2p(6, 1.0), UP)
        plot = VGroup(ax, mu_post, pred, shade, key)
        f = kit.formula(r"\tilde x \mid x \sim t_{n-1}\Big(\bar x,\ S^2\big(1 + \tfrac1n\big)\Big)", r"\;\Rightarrow\;",
                        r"95\%:\ (-1.75,\ 4.75)", size=th.SIZE_MATH_SMALL - 2)
        f[2].set_color(self.color)
        note = kit.prose(r"$S^2$: the reading's own noise, which never shrinks. $S^2/n$: uncertainty about $\mu$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(plot, f, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Prediction works the same way here. "
            "Under the reference prior, the next reading has a t distribution with n minus 1 degrees of freedom, "
            "centred on x̄. "
            "Its squared scale is S² times one plus one over n. "
            "The S² is the noise in a single reading, and the S² over n is the remaining uncertainty about μ. "
            "The 95 percent predictive interval runs from minus 1.75 to 4.75, far wider than the interval for μ. "
            "This is the frequentist prediction interval for a normal sample, recovered as a predictive "
            "distribution."
        ) as t:
            self.play(Create(ax), FadeIn(mu_post), FadeIn(key[0]), run_time=0.8)
            t.wait_until("Under the reference")
            self.play(FadeIn(pred), FadeIn(key[1]), run_time=1.0)
            t.wait_until("Its squared scale")
            self.play(Write(f[0]), run_time=1.0)
            t.wait_until("The S² is")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("The 95 percent")
            self.play(FadeIn(shade), Write(f[1:]), run_time=1.0)

    # Thread 4: the Laplace approximation -------------------------------------

    def laplace_idea(self):
        self.slide("laplace-idea", "Near its peak, a log posterior is a parabola",
                   book_section="s-computing-a-posterior-on-a-grid-and-checking-its-coverage")
        d = kit.Derivation(
            [
                r"\ell(\theta) &= \log\big(L(\theta \mid x)\,\pi(\theta)\big)",
                r"\ell(\theta) &\approx \ell(\hat\theta) + \underbrace{\ell'(\hat\theta)}_{=\,0}(\theta - \hat\theta) "
                r"+ \tfrac12\,\ell''(\hat\theta)(\theta - \hat\theta)^2",
                r"\pi(\theta \mid x) &\approx N\!\big(\hat\theta,\ \hat\sigma^2\big), \qquad "
                r"\hat\sigma^2 = -1/\ell''(\hat\theta)",
            ],
            size=th.SIZE_MATH_SMALL - 2,
        )
        a, b = 30, 10
        mode = 29 / 38
        ax = kit.axes([0.45, 0.95, 0.05], [0, 6.5, 2], width=6.0, height=2.6, x_numbers=[0.5, 0.6, 0.7, 0.8, 0.9],
                      decimals=1, show_y_axis=False, x_label=r"\theta")
        lp = lambda v: 6 + (a - 1) * np.log(v / mode) + (b - 1) * np.log((1 - v) / (1 - mode))
        exact = ax.plot(lp, x_range=[0.5, 0.925, 0.002], color=self.color, stroke_width=th.STROKE_CURVE)
        quad = ax.plot(lambda v: 6 - 0.5 * 210.24 * (v - mode) ** 2, x_range=[0.53, 0.95, 0.002],
                       color=self.colors[1], stroke_width=3)
        quad = DashedVMobject(quad, num_dashes=40)
        key = kit.legend([(r"\ell(\theta) - \ell(\hat\theta)", self.color), (r"\text{parabola}", self.colors[1])],
                         size=th.SIZE_LABEL - 2)
        key.next_to(ax, RIGHT, buff=0.4)
        plot = VGroup(ax, exact, quad, key)
        col = VGroup(d, plot).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The fourth thread is for posteriors with no closed form. "
            "Write ell for the log of likelihood times prior, and let θ hat be its maximum, the posterior mode. "
            "Expand ell in a Taylor series around θ hat. "
            "The first derivative is zero at a maximum, so near the peak ell is a downward parabola. "
            "The exponential of a parabola is a normal density. "
            "So the posterior is approximately normal, centred at the mode, with variance minus one over the "
            "second derivative. "
            "This is Laplace's approximation: curvature becomes precision. "
            "The plot shows it for the beta 30, 10 posterior: the parabola hugs the log density near the peak, "
            "and drifts away in the tails."
        ) as t:
            t.wait_until("Write ell")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Expand ell")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("So the posterior is")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("The plot shows")
            self.play(Create(ax), Create(exact), FadeIn(key[0]), run_time=1.0)
            self.play(Create(quad), FadeIn(key[1]), run_time=1.0)

    def laplace_beta(self):
        self.slide("laplace-beta", "Laplace against the exact beta posterior",
                   book_section="s-computing-a-posterior-on-a-grid-and-checking-its-coverage")
        a, b = 30, 10
        mode = 29 / 38
        sd = np.sqrt(mode * (1 - mode) / 38)
        ax = kit.axes([0.4, 1.0, 0.1], [0, 6.5, 1], width=7.4, height=3.6, x_numbers=[0.4, 0.6, 0.8, 1.0], decimals=1,
                      show_y_axis=False, x_label=r"\theta")
        ex = kit.density(ax, lambda v: stats.beta.pdf(v, a, b), color=self.color, fill_opacity=0.18)
        ap = kit.density(ax, lambda v: stats.norm.pdf(v, mode, sd), color=self.colors[1], fill_opacity=0.0)
        key = kit.legend([(r"\text{exact Beta}(30, 10)", self.color), (r"\text{Laplace } N(0.763,\ 0.069^2)",
                                                                       self.colors[1])], size=th.SIZE_LABEL - 2)
        key.next_to(ax.c2p(0.4, 6.5), RIGHT, buff=0.1).align_to(ax.c2p(0.4, 6.5), UP)
        plot = VGroup(ax, ex, ap, key)
        d = kit.Derivation(
            [
                r"\hat\theta &= \frac{a - 1}{a + b - 2} = \frac{29}{38} = 0.763",
                r"\ell''(\hat\theta) &= -\frac{a-1}{\hat\theta^2} - \frac{b-1}{(1-\hat\theta)^2} = -210.2",
                r"\hat\sigma &= 0.069",
            ],
            size=th.SIZE_MATH_SMALL - 6,
        )
        tab = kit.table([["exact", r"$(0.607,\ 0.870)$"], ["Laplace", r"$(0.628,\ 0.898)$"]],
                        header=["", r"$95\%$ interval"], align=["l", "r"], size=th.SIZE_SMALL)
        side = VGroup(d, tab).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Test it where you know the answer. "
            "For the beta 30, 10 posterior, the mode is 29 over 38, about 0.763. "
            "The second derivative of the log density there is about minus 210, so the approximate standard "
            "deviation is 0.069. "
            "The normal sits a little to the right of the exact curve, because the beta is skewed to the left "
            "while the normal is symmetric about the mode. "
            "The Laplace interval runs from 0.63 to 0.90, against the exact 0.61 to 0.87. "
            "Close, but shifted by about two hundredths."
        ) as t:
            self.play(Create(ax), FadeIn(ex), FadeIn(key[0]), run_time=0.9)
            t.wait_until("For the beta 30")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("The second derivative")
            self.play(d.show(1), run_time=1.0)
            self.play(d.show(2), Create(ap.curve), FadeIn(key[1]), run_time=1.0)
            t.wait_until("The Laplace interval")
            self.play(FadeIn(tab), run_time=0.8)

    def laplace_scale(self):
        self.slide("laplace-logit", "Choose the scale before you approximate",
                   book_section="s-computing-a-posterior-on-a-grid-and-checking-its-coverage")
        a, b = 30, 10
        ax = kit.axes([-0.5, 2.7, 0.5], [0, 1.2, 0.5], width=6.6, height=3.4, x_numbers=[0, 1, 2], show_y_axis=False,
                      x_label=r"\phi = \log\frac{\theta}{1-\theta}")
        exact = lambda p: stats.beta.pdf(expit(p), a, b) * expit(p) * (1 - expit(p))
        ex = kit.density(ax, exact, color=self.color, fill_opacity=0.18)
        sd = np.sqrt(1 / a + 1 / b)
        ap = kit.density(ax, lambda p: stats.norm.pdf(p, np.log(3), sd), color=self.colors[1], fill_opacity=0.0)
        key = kit.legend([(r"\text{exact, on the log-odds scale}", self.color),
                          (r"\text{Laplace } N(\log 3,\ 0.365^2)", self.colors[1])], size=th.SIZE_LABEL - 2)
        key.next_to(ax.c2p(-0.5, 1.2), RIGHT, buff=0.1).align_to(ax.c2p(-0.5, 1.2), UP)
        plot = VGroup(ax, ex, ap, key)
        tab = kit.table(
            [["exact", r"$(0.607,\ 0.870)$"], [r"Laplace on $\theta$", r"$(0.628,\ 0.898)$"],
             [r"Laplace on $\phi$, mapped back", r"$(0.595,\ 0.860)$"]],
            header=["", r"$95\%$ interval for $\theta$"], align=["l", "r"], size=th.SIZE_SMALL,
        )
        notes = kit.prose(r"On the log-odds scale the parameter is unbounded and the posterior more symmetric. "
                          r"The interval also stays inside $(0, 1)$.", size=th.SIZE_SMALL, color=th.INK_3, width=5.0)
        side = VGroup(tab, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The approximation depends on the scale you apply it on. "
            "Change variables to the log-odds, phi, which runs over the whole real line. "
            "On that scale the posterior is far more symmetric, and the normal fits it closely. "
            "Its mode is log 3, and its variance is one over 30 plus one over 10, so its standard deviation is 0.365. "
            "The 95 percent interval on that scale is log 3 plus or minus 1.96 times 0.365. "
            "Map that interval back to θ, and you get 0.595 to 0.860. "
            "That is much closer to the exact interval than the θ-scale version, and it can never stray outside zero "
            "and one. "
            "The rule of thumb: approximate on a scale where the parameter is unbounded."
        ) as t:
            t.wait_until("Change variables")
            self.play(Create(ax), FadeIn(ex), FadeIn(key[0]), run_time=1.0)
            t.wait_until("Its mode is")
            self.play(Create(ap.curve), FadeIn(key[1]), run_time=1.0)
            t.wait_until("Map that interval")
            self.play(FadeIn(tab), run_time=0.8)
            t.wait_until("The rule of thumb")
            self.play(FadeIn(notes), run_time=0.7)

    def laplace_nonconjugate(self):
        self.slide("laplace-nonconjugate", "Where Laplace earns its keep: no conjugate prior",
                   book_section="s-computing-a-posterior-on-a-grid-and-checking-its-coverage")
        m0, s0 = np.log(0.7 / 0.3), 0.5

        def lp(p):
            return 23 * p - 30 * np.log1p(np.exp(p)) + stats.norm.logpdf(p, m0, s0)

        g = np.linspace(-1, 3, 4001)
        w = np.exp(lp(g) - lp(1.0465))
        z = w.sum() * (g[1] - g[0])
        ax = kit.axes([-0.2, 2.4, 0.5], [0, 1.4, 0.5], width=6.6, height=3.4, x_numbers=[0, 1, 2], show_y_axis=False,
                      x_label=r"\phi")
        grid = kit.density(ax, lambda p: np.exp(lp(p) - lp(1.0465)) / z, color=self.color, fill_opacity=0.18)
        lap = kit.density(ax, lambda p: stats.norm.pdf(p, 1.0465, 0.3199), color=self.colors[1], fill_opacity=0.0)
        lap.curve.set_stroke(width=3)
        lap_d = DashedVMobject(lap.curve, num_dashes=50)
        key = kit.legend([(r"\text{grid}", self.color), (r"\text{Laplace}", self.colors[1])], size=th.SIZE_LABEL - 2)
        key.next_to(ax.c2p(-0.2, 1.4), RIGHT, buff=0.1).align_to(ax.c2p(-0.2, 1.4), UP)
        plot = VGroup(ax, grid, lap_d, key)
        setup = kit.formula(r"\phi \sim N(\log\tfrac{0.7}{0.3},\ 0.5^2),\quad 23 \text{ of } 30",
                            size=th.SIZE_MATH_SMALL - 6)
        d = kit.Derivation(
            [
                r"\ell(\phi) &= 23\phi - 30\log(1 + e^{\phi}) - \frac{(\phi - 0.847)^2}{2(0.5)^2}",
                r"\hat\phi &= 1.047 \quad (\hat\theta = 0.740)",
                r"\hat\sigma^2 &= \big(30\,\hat\theta(1-\hat\theta) + 1/0.5^2\big)^{-1} = 0.320^2",
            ],
            size=th.SIZE_MATH_SMALL - 8,
        )
        tab = kit.table([["grid", r"$(0.609,\ 0.846)$"], ["Laplace", r"$(0.603,\ 0.842)$"]],
                        header=["", r"$95\%$ for $\theta$"], align=["l", "r"], size=th.SIZE_SMALL)
        side = VGroup(setup, d, tab).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Here is a case with no conjugate prior. "
            "A coach states belief about the player on the log-odds scale: normal, centred at the log-odds of "
            "0.7, with standard deviation 0.5. "
            "Times the binomial likelihood, that has no named form. "
            "But ell is easy to write down, its maximum takes one line of numerical optimisation, and its second "
            "derivative has a formula. "
            "The mode is 1.047, which is θ of 0.740, and the standard deviation is 0.32. "
            "Against a brute-force grid, the Laplace curve is almost indistinguishable. "
            "Its 95 percent interval for θ, 0.603 to 0.842, is within a hundredth of the grid's."
        ) as t:
            self.play(FadeIn(setup), run_time=0.6)
            t.wait_until("Times the binomial")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The mode is")
            self.play(d.show(1), run_time=0.8)
            self.play(d.show(2), run_time=0.8)
            t.wait_until("Against a brute-force")
            self.play(Create(ax), FadeIn(grid), FadeIn(key[0]), run_time=1.0)
            self.play(Create(lap_d), FadeIn(key[1]), run_time=1.0)
            t.wait_until("Its 95 percent")
            self.play(FadeIn(tab), run_time=0.7)

    def laplace_limits(self):
        self.slide("laplace-limits", "When the parabola misleads", book_section="s-bernstein-von-mises")
        ax1 = kit.axes([0, 1, 0.5], [0, 3.2, 1], width=3.4, height=2.2, x_numbers=[0, 0.5, 1], decimals=1,
                       show_y_axis=False, x_label=r"\theta")
        c1 = kit.density(ax1, lambda v: stats.beta.pdf(v, 3, 1), color=self.color, fill_opacity=0.18)
        t1 = kit.prose(r"Peak on the boundary: Beta$(3, 1)$ after 2 makes in 2, uniform prior. "
                       r"$\ell'(\hat\theta) \ne 0$.", size=th.SIZE_LABEL, color=th.INK_2, width=3.6)
        ax2 = kit.axes([-4, 4, 2], [0, 0.32, 0.1], width=3.4, height=2.2, x_numbers=[-4, 0, 4], show_y_axis=False,
                       x_label=r"\theta")
        c2 = kit.density(ax2, lambda v: 0.5 * stats.norm.pdf(v, -1.8, 0.7) + 0.5 * stats.norm.pdf(v, 1.8, 0.7),
                         color=self.color, fill_opacity=0.18)
        t2 = kit.prose(r"Two peaks: one parabola describes one of them.", size=th.SIZE_LABEL, color=th.INK_2, width=3.6)
        ax3 = kit.axes([-0.3, 1, 0.5], [0, 3.2, 1], width=3.4, height=2.2, x_numbers=[0, 0.5, 1], decimals=1,
                       show_y_axis=False, x_label=r"\theta")
        c3 = kit.density(ax3, lambda v: stats.beta.pdf(v, 2, 7), x_range=[0, 1], color=self.color, fill_opacity=0.18)
        zero3 = kit.vline(ax3, 0, 3.0, color=th.INK_4)
        n3 = kit.density(ax3, lambda v: stats.norm.pdf(v, 1 / 7, np.sqrt((1 / 7) * (6 / 7) / 7)), color=self.colors[1],
                         fill_opacity=0.0)
        t3 = kit.prose(r"Little data, strong skew: the normal leaks below 0.", size=th.SIZE_LABEL, color=th.INK_2,
                       width=3.6)
        panels = VGroup(*[VGroup(VGroup(a_, c_), t_).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
                          for a_, c_, t_ in [(ax1, c1, t1), (ax2, c2, t2), (VGroup(ax3, zero3, n3), c3, t3)]])
        panels.arrange(RIGHT, buff=0.6, aligned_edge=UP)
        ptr = kit.callout("note", r"With more data the posterior does become normal under regularity conditions: "
                          r"the postgraduate lecture's Bernstein-von Mises theorem. Beyond that, chapter 17a samples "
                          r"the posterior instead.", self.tier, width=11.6, size=th.SIZE_SMALL)
        col = VGroup(panels, ptr).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The parabola can mislead in three ways. "
            "If the peak sits on the boundary, the first derivative is not zero, and there is no parabola to fit. "
            "Two makes in two shots with a uniform prior gives a beta 3, 1, which peaks at θ equal to 1. "
            "If the posterior has two peaks, a parabola at one of them ignores the other. "
            "And with little data and strong skew, the normal puts probability where θ cannot be, here below "
            "zero. "
            "With more data, the posterior does become normal under regularity conditions: that is the "
            "Bernstein-von Mises theorem in the postgraduate lecture. "
            "When the data are too few for that, chapter 17a samples from the posterior instead."
        ) as t:
            t.wait_until("If the peak sits")
            self.play(FadeIn(panels[0]), run_time=0.9)
            t.wait_until("If the posterior has")
            self.play(FadeIn(panels[1]), run_time=0.9)
            t.wait_until("And with little")
            self.play(FadeIn(panels[2]), run_time=0.9)
            t.wait_until("With more data")
            self.play(FadeIn(ptr, shift=UP * 0.1), run_time=0.8)

    def laplace_evidence(self):
        self.slide("laplace-evidence", "Laplace also approximates m(x)",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        d = kit.Derivation(
            [
                r"m(x) &= \int e^{\ell(\theta)}\,d\theta",
                r"&\approx e^{\ell(\hat\theta)} \int e^{-(\theta - \hat\theta)^2 / 2\hat\sigma^2}\,d\theta",
                r"&= L(\hat\theta \mid x)\,\pi(\hat\theta)\,\sqrt{2\pi}\,\hat\sigma",
            ]
        )
        b = Brace(d.lines[2][1], DOWN, color=self.color)
        bl = kit.prose(r"peak height $\times$ width", size=th.SIZE_SMALL, color=self.color,
                       width=None).next_to(b, DOWN, 0.1)
        tab = kit.table([["exact", "0.0807"], ["Laplace", "0.0820"]],
                        header=[r"Beta$(7, 3)$ prior, 23 of 30", r"$m(x)$"], align=["l", "r"], size=th.SIZE_SMALL)
        ptr = kit.prose(r"In $d$ dimensions the width becomes $(2\pi)^{d/2}|\hat\Sigma|^{1/2}$; dropping the terms "
                        r"that do not grow with $n$ gives BIC (chapter 25).", size=th.SIZE_SMALL, color=th.INK_3,
                        width=10.5)
        col = VGroup(VGroup(d, b, bl), tab, ptr).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The same expansion handles the constant m of x. "
            "It is the integral of e to the ell. "
            "Replace ell by its parabola, and the integral becomes a Gaussian one you can do exactly. "
            "The answer is the peak height, likelihood times prior at the mode, times a width, root two pi times "
            "σ hat. "
            "For the free throws, the exact marginal likelihood is 0.0807 and Laplace gives 0.0820, under 2 "
            "percent high. "
            "In several dimensions the width becomes a determinant, and keeping only the terms that grow with n "
            "gives the Bayesian information criterion, which chapter 25 develops. "
            "The marginal likelihood is the bridge to the last thread."
        ) as t:
            self.play(d.show(0), run_time=0.8)
            t.wait_until("Replace ell")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The answer is")
            self.play(d.show(2), run_time=1.0)
            self.play(GrowFromCenter(b), FadeIn(bl), run_time=0.6)
            t.wait_until("For the free throws")
            self.play(FadeIn(tab), run_time=0.8)
            t.wait_until("In several dimensions")
            self.play(FadeIn(ptr), run_time=0.7)

    # Thread 5: Bayes factors and Lindley's paradox ---------------------------

    def bf_odds(self):
        self.slide("bayes-factor", "Two models, one ratio",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        f = kit.formula(r"\frac{P(H_0 \mid x)}{P(H_1 \mid x)}", r"=", r"\frac{m_0(x)}{m_1(x)}", r"\times",
                        r"\frac{P(H_0)}{P(H_1)}")
        f[2].set_color(self.color)
        b1 = Brace(f[0], DOWN, color=th.INK_4)
        l1 = kit.label("posterior odds", size=th.SIZE_LABEL, color=th.INK_3).next_to(b1, DOWN, 0.1)
        b2 = Brace(f[2], DOWN, color=self.color)
        l2 = kit.prose(r"Bayes factor $B_{01}$", size=th.SIZE_SMALL, color=self.color, width=None).next_to(b2, DOWN, 0.1)
        b3 = Brace(f[4], DOWN, color=th.INK_4)
        l3 = kit.label("prior odds", size=th.SIZE_LABEL, color=th.INK_3).next_to(b3, DOWN, 0.1)
        eq = VGroup(f, b1, l1, b2, l2, b3, l3)
        defs = kit.formula(r"m_j(x) = \int L(\theta \mid x)\,\pi_j(\theta)\,d\theta", size=th.SIZE_MATH_SMALL - 2)
        read = kit.prose(r"$B_{01} > 1$: the data favour $H_0$. It measures how much better $H_0$ \textit{predicted} "
                         r"the data than $H_1$ did.", size=th.SIZE_SMALL, color=th.INK_3, width=10.5)
        col = VGroup(eq, defs, read).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The last thread compares two models. "
            "Give each hypothesis a prior probability, and give the parameter a prior within each one. "
            "Bayes' theorem, applied to the hypotheses themselves, says the posterior odds equal a ratio of "
            "marginal likelihoods times the prior odds. "
            "That ratio is the Bayes factor, B zero one. "
            "Each marginal likelihood averages the likelihood over that model's own prior. "
            "So the Bayes factor measures how much better one model predicted the data you actually saw. "
            "It does not depend on the prior odds, which is why people report it."
        ) as t:
            t.wait_until("Bayes' theorem, applied")
            self.play(Write(f), run_time=1.4)
            self.play(GrowFromCenter(b1), FadeIn(l1), GrowFromCenter(b3), FadeIn(l3), run_time=0.7)
            t.wait_until("That ratio is")
            self.play(GrowFromCenter(b2), FadeIn(l2), run_time=0.6)
            t.wait_until("Each marginal")
            self.play(Write(defs), run_time=1.0)
            t.wait_until("So the Bayes factor")
            self.play(FadeIn(read), run_time=0.7)

    def bf_bits(self):
        self.slide("random-bits", "A point null against a spread-out alternative",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        hyp = kit.table(
            [[r"$H_0$", r"$\theta = 0.5$ exactly", r"$m_0 = \binom{100}{60}0.5^{100} = 0.0108$"],
             [r"$H_1$", r"$\theta \sim \text{Uniform}(0, 1)$", r"$m_1 = \int_0^1 \binom{100}{60}\theta^{60}(1-\theta)^{40}d\theta = \frac{1}{101}$"]],
            header=["", "prior for $\\theta$", "marginal likelihood"], align=["l", "l", "l"], size=th.SIZE_SMALL,
            row_gap=0.4,
        )
        res = kit.formula(r"B_{01} = \frac{0.0108}{0.0099} = 1.10", r"\qquad", r"P(H_0 \mid x) = 0.52",
                          size=th.SIZE_MATH_SMALL)
        res[0].set_color(self.color)
        cap = kit.prose(r"Even prior odds, $P(H_0) = P(H_1) = \tfrac12$.", size=th.SIZE_LABEL, color=th.INK_3,
                        width=None)
        scen = kit.prose(r"A hardware random-bit generator is designed to be exactly fair. A test run gives "
                         r"\textbf{60 ones in 100 bits}.", size=th.SIZE_SMALL, color=th.INK_2, width=11.0)
        col = VGroup(scen, hyp, VGroup(res, cap).arrange(DOWN, buff=0.15)).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Here is a setting where a point null is believable. "
            "A hardware random-bit generator is designed to be exactly fair, and a test run gives 60 ones in 100 "
            "bits. "
            "Under H nought, θ is exactly a half, and the marginal likelihood is the binomial probability of 60 "
            "ones, about 0.0108. "
            "Under H one, θ could be anything, with a uniform prior. "
            "Averaging the binomial over a uniform θ gives one over 101 for every possible count, about 0.0099. "
            "The Bayes factor is 1.10, barely favouring fairness. "
            "With even prior odds, the posterior probability that the generator is fair is 0.52."
        ) as t:
            self.play(FadeIn(scen), run_time=0.8)
            t.wait_until("Under H nought")
            self.play(FadeIn(hyp.rules), FadeIn(VGroup(*hyp.cells[0])), FadeIn(VGroup(*hyp.cells[1])), run_time=0.9)
            t.wait_until("Under H one")
            self.play(FadeIn(VGroup(*hyp.cells[2])), run_time=0.9)
            t.wait_until("The Bayes factor")
            self.play(Write(res[0]), run_time=1.0)
            t.wait_until("With even prior")
            self.play(Write(res[1:]), FadeIn(cap), run_time=0.9)

    def bf_average(self):
        self.slide("average-likelihood", "The marginal likelihood is an average height",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")
        ax = kit.axes([0, 1, 0.1], [0, 0.085, 0.02], width=8.8, height=3.8, x_numbers=[0, 0.2, 0.4, 0.5, 0.6, 0.8, 1.0],
                      decimals=1, show_y_axis=False, x_label=r"\theta")
        L = lambda v: stats.binom.pmf(60, 100, v)
        curve = ax.plot(L, x_range=[0, 1, 0.002], color=self.colors[2], stroke_width=th.STROKE_CURVE)
        lt = kit.math_label(r"L(\theta \mid x)", size=th.SIZE_LABEL, color=self.colors[2]).next_to(
            ax.c2p(0.6, L(0.6)), RIGHT, buff=0.15)
        h0 = Dot(ax.c2p(0.5, L(0.5)), radius=0.09, color=self.colors[1])
        h0_line = kit.vline(ax, 0.5, L(0.5), color=self.colors[1])
        h0t = kit.math_label(r"m_0 = 0.0108", size=th.SIZE_SMALL, color=self.colors[1])
        w = ValueTracker(1.0)

        def m1(width):
            lo, hi = 0.5 - width / 2, 0.5 + width / 2
            return (stats.beta.cdf(hi, 61, 41) - stats.beta.cdf(lo, 61, 41)) / 101 / width

        def band():
            width = w.get_value()
            lo, hi = 0.5 - width / 2, 0.5 + width / 2
            y = m1(width)
            r_ = Rectangle(width=ax.c2p(hi, 0)[0] - ax.c2p(lo, 0)[0], height=ax.c2p(0, y)[1] - ax.c2p(0, 0)[1],
                           fill_color=self.color, fill_opacity=0.18, stroke_color=self.color, stroke_width=2)
            return r_.move_to([(ax.c2p(lo, 0)[0] + ax.c2p(hi, 0)[0]) / 2, (ax.c2p(0, 0)[1] + ax.c2p(0, y)[1]) / 2, 0])

        slot = kit.math_label(r"w = 0.00:\ \ m_1 = 0.0000", size=th.SIZE_SMALL, color=self.color)
        slot.next_to(ax.c2p(0, 0.08), RIGHT, buff=0).align_to(ax.c2p(0, 0.08), UP).set_opacity(0)
        h0t.next_to(slot, DOWN, buff=0.2).align_to(slot, LEFT)

        def tag():
            y = m1(w.get_value())
            m = kit.math_label(rf"w = {w.get_value():.2f}:\ \ m_1 = {y:.4f}", size=th.SIZE_SMALL, color=self.color)
            return m.move_to(slot).align_to(slot, LEFT)

        plot = VGroup(ax, curve, lt, h0_line, h0, h0t, slot)
        cap = kit.prose(r"Under $H_1 \sim \text{Uniform}(0.5 - w/2,\ 0.5 + w/2)$, $m_1$ is the average of "
                        r"$L$ across the band, so the rectangle's area equals the area under the curve over that band.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=11.0)
        col = VGroup(plot, cap).arrange(DOWN, buff=0.4)
        self.place(col)
        live_band, live_tag = always_redraw(band), always_redraw(tag)
        with self.narrate(
            "A picture makes the marginal likelihood concrete. "
            "The curve is the likelihood for 60 ones in 100. "
            "H nought puts all its prior weight at a half, so its marginal likelihood is the height of the curve "
            "there. "
            "H one spreads its weight uniformly, so its marginal likelihood is the average height of the curve "
            "over the prior's range. "
            "Over the whole interval from 0 to 1, that average is low, because most of the range predicts the data "
            "badly. "
            "Concentrate the prior near the middle, and the average rises above H nought's height. "
            "Concentrate it too much, and it falls back, because the alternative becomes almost the null. "
            "The best width here is about 0.28."
        ) as t:
            self.play(Create(ax), Create(curve), FadeIn(lt), run_time=1.0)
            t.wait_until("H nought puts")
            self.play(Create(h0_line), FadeIn(h0, scale=0.5), FadeIn(h0t), run_time=0.8)
            t.wait_until("H one spreads")
            self.add(live_band, live_tag)
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("Concentrate the prior")
            self.play(w.animate.set_value(0.28), run_time=2.5)
            t.wait_until("Concentrate it too")
            self.play(w.animate.set_value(0.04), run_time=2.0)
            t.wait_until("The best width")
            self.play(w.animate.set_value(0.28), run_time=1.5)

    def bf_occam(self):
        self.slide("occam", "Too vague and too sharp both lose",
                   book_section="s-the-marginal-likelihood-and-the-predictive-distribution")

        def b01(width):
            lo, hi = 0.5 - width / 2, 0.5 + width / 2
            m1 = (stats.beta.cdf(hi, 61, 41) - stats.beta.cdf(lo, 61, 41)) / 101 / width
            return stats.binom.pmf(60, 100, 0.5) / m1

        ax = kit.axes([0, 1, 0.1], [0, 1.2, 0.2], width=7.6, height=3.8, x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0],
                      y_numbers=[0, 0.4, 0.8, 1.2], decimals=1, x_label=r"\text{prior width } w \text{ under } H_1",
                      y_label=r"B_{01}")
        for lab, v in zip(ax.number_labels[6:], [0, 0.4, 0.8, 1.2]):
            lab.become(kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, v), LEFT, buff=0.14))
        curve = ax.plot(b01, x_range=[0.01, 1, 0.005], color=self.color, stroke_width=th.STROKE_CURVE)
        one = DashedLine(ax.c2p(0, 1), ax.c2p(1, 1), color=th.INK_4, stroke_width=2)
        one_t = kit.math_label(r"B_{01} = 1", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0.02, 1), UP,
                                                                                            buff=0.08).align_to(
            ax.c2p(0.02, 1), LEFT)
        pts = VGroup(*[Dot(ax.c2p(x_, b01(x_)), radius=0.07, color=th.INK) for x_ in (1.0, 0.28, 0.04)])
        plot = VGroup(ax, one, one_t, curve, pts)
        tab = kit.table([["1.00", "1.10"], ["0.28", "0.38"], ["0.04", "0.93"]], header=[r"$w$", r"$B_{01}$"],
                        align=["r", "r"], size=th.SIZE_SMALL)
        bound = kit.prose(r"No prior under $H_1$ can do better than a point at $\hat\theta = 0.6$: "
                          r"$B_{10} \le L(0.6)/L(0.5) = 7.5$.", size=th.SIZE_SMALL, color=th.INK_3, width=4.4)
        side = VGroup(tab, bound).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Plot the Bayes factor against the width of the alternative's prior. "
            "With the full uniform, B zero one is 1.10. "
            "At a width of about 0.28 it bottoms out near 0.38, about 2.6 to 1 in favour of a biased generator. "
            "At a width of 0.04 it climbs back to 0.93. "
            "This is an automatic Occam's razor: a model that spreads its predictions too thinly pays for every "
            "outcome it predicted and did not see. "
            "There is also a ceiling. "
            "Even a point alternative at 0.6, chosen after seeing the data, gives 7.5 to 1 against the null, and no "
            "prior under H one can do better."
        ) as t:
            self.play(Create(ax), Create(one), FadeIn(one_t), run_time=0.8)
            self.play(Create(curve), run_time=1.6)
            t.wait_until("With the full")
            self.play(FadeIn(pts[0], scale=0.5), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("At a width of about")
            self.play(FadeIn(pts[1], scale=0.5), FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("At a width of 0.04")
            self.play(FadeIn(pts[2], scale=0.5), FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("There is also")
            self.play(FadeIn(bound), run_time=0.7)

    def bf_vs_p(self):
        self.slide("p-against-b", "A p-value near 0.05, a Bayes factor near 1",
                   book_section="s-credible-intervals-against-confidence-intervals")
        f1 = kit.formula(r"z = \frac{60 - 50}{\sqrt{100 \cdot 0.25}} = 2.0", r"\quad\Rightarrow\quad",
                         r"p \approx 0.05", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"B_{01} = 1.10", r"\quad\Rightarrow\quad", r"P(H_0 \mid x) = 0.52",
                         size=th.SIZE_MATH_SMALL, color=self.color)
        fs = VGroup(f1, f2).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        rows = kit.table(
            [[r"$p$-value", r"$P(\text{data this extreme} \mid H_0)$", r"uses $H_0$ only"],
             [r"Bayes factor", r"$m_0(x)/m_1(x)$", r"needs a stated $H_1$"]],
            header=["", "what it computes", "what it needs"], align=["l", "l", "l"], size=th.SIZE_SMALL,
        )
        note = kit.prose(r"Normal approximation; the exact two-sided binomial $p$ is $0.057$.", size=th.SIZE_LABEL,
                         color=th.INK_4, width=None)
        col = VGroup(fs, rows, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Set the two summaries side by side. "
            "Sixty ones in a hundred is two standard errors above fifty, so the two-sided p-value is about 0.05, "
            "the conventional edge of significance. "
            "The Bayes factor with a uniform alternative is 1.10, and the posterior probability of fairness is "
            "0.52, essentially unchanged from a half. "
            "They answer different questions. "
            "The p-value asks how surprising the data are if the null holds, and never mentions an alternative. "
            "The Bayes factor asks which of two stated models predicted the data better. "
            "A result that surprises the null can still be predicted no better by a vague alternative."
        ) as t:
            t.wait_until("Sixty ones")
            self.play(Write(f1), run_time=1.2)
            t.wait_until("The Bayes factor with")
            self.play(Write(f2), run_time=1.2)
            t.wait_until("They answer")
            self.play(FadeIn(rows.rules), FadeIn(VGroup(*rows.cells[0])), FadeIn(note), run_time=0.6)
            t.wait_until("The p-value asks")
            self.play(FadeIn(VGroup(*rows.cells[1])), run_time=0.6)
            t.wait_until("The Bayes factor asks")
            self.play(FadeIn(VGroup(*rows.cells[2])), run_time=0.6)

    def lindley_table(self):
        self.slide("lindley-table", "Hold z at 2 and let n grow",
                   book_section="s-credible-intervals-against-confidence-intervals")
        tab = kit.table(
            [["100", "60", "0.600", "0.05", "1.1"],
             ["10,000", "5,100", "0.510", "0.05", "10.8"],
             ["1,000,000", "501,000", "0.501", "0.05", "108"]],
            header=[r"$n$", "ones", r"$\hat\theta$", r"$p$ (approx.)", r"$B_{01}$"],
            align=["r", "r", "r", "r", "r"], size=th.SIZE_BODY - 2, row_gap=0.4, col_gap=0.9,
        )
        for r_ in range(1, 4):
            tab.cells[r_][4].set_color(self.color)
        note = kit.prose(r"Every row has $z = 2$. Uniform prior on $\theta$ under $H_1$ in every row.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(tab, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Run the bit test at three sizes, each time with a count exactly two standard errors above half. "
            "At a hundred bits, that is sixty ones, and the Bayes factor is 1.1. "
            "At ten thousand bits, it is 5,100 ones, and the Bayes factor is 10.8 in favour of fairness. "
            "At a million bits, it is 501,000 ones, and the Bayes factor is 108. "
            "In every row z equals 2, the edge of significance at the 5 percent level, so a z test rejects fairness each time. "
            "The Bayes factor says the opposite, more and more firmly. "
            "This is Lindley's paradox."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            for i, cue in enumerate(["At a hundred", "At ten thousand", "At a million"]):
                t.wait_until(cue)
                self.play(FadeIn(VGroup(*tab.cells[i + 1][:3])), FadeIn(tab.cells[i + 1][4]), run_time=0.7)
            t.wait_until("In every row")
            self.play(*[FadeIn(tab.cells[r_][3]) for r_ in range(1, 4)], FadeIn(note), run_time=0.8)

    def lindley_curve(self):
        self.slide("lindley-curve", "Lindley's paradox",
                   book_section="s-credible-intervals-against-confidence-intervals")
        ax = kit.axes([2, 6, 1], [-0.5, 2.5, 1], width=8.0, height=3.6)

        def bf(logn):
            n = 10 ** logn
            x = n / 2 + np.sqrt(n)
            lg = (np.log(n + 1) + special.gammaln(n + 1) - special.gammaln(x + 1) - special.gammaln(n - x + 1)
                  + n * np.log(0.5))
            return np.log10(np.exp(lg))

        xl = VGroup(*[kit.math_label(rf"10^{k}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(k, -0.5), DOWN,
                                                                                                  buff=0.16)
                      for k in range(2, 7)])
        yl = VGroup(*[kit.math_label(lab, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(2, k), LEFT,
                                                                                         buff=0.14)
                      for k, lab in [(0, "1"), (1, "10"), (2, "100")]])
        xt = kit.math_label(r"n \text{ (log scale)}", size=th.SIZE_LABEL, color=th.INK_3).next_to(xl, DOWN, buff=0.15)
        xt.align_to(ax.c2p(6, 0), RIGHT)
        yt = kit.math_label(r"B_{01}", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(2, 2.5), UP, buff=0.12)
        curve = ax.plot(bf, x_range=[2, 6, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        one = DashedLine(ax.c2p(2, 0), ax.c2p(6, 0), color=th.INK_4, stroke_width=2)
        one_t = kit.label("even", size=th.SIZE_LABEL - 2, color=th.INK_4).next_to(ax.c2p(6, 0), UP, buff=0.08).align_to(
            ax.c2p(6, 0), RIGHT)
        plot = VGroup(ax, xl, yl, xt, yt, one, one_t, curve)
        f = kit.formula(r"B_{01} \approx \sqrt{\frac{2n}{\pi}}\;e^{-z^2/2}", size=th.SIZE_MATH_SMALL, color=self.color)
        sub = kit.prose(r"grows like $\sqrt n$ at fixed $z$", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        side = VGroup(f, sub).arrange(DOWN, buff=0.3)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        k = ValueTracker(2)

        def dot():
            return Dot(ax.c2p(k.get_value(), bf(k.get_value())), radius=0.09, color=th.INK)

        live = always_redraw(dot)
        with self.narrate(
            "Here is the whole curve, on log scales. "
            "Keep the evidence against the null fixed at z equal to 2, and let n grow. "
            "The Bayes factor for the null climbs steadily. "
            "For large n it is close to root of two n over pi, times e to the minus z squared over 2. "
            "So at any fixed z, it grows like the square root of n. "
            "For a large enough sample, a result that is significant at any level you choose can still be strong "
            "evidence for the null."
        ) as t:
            self.play(Create(ax), FadeIn(xl), FadeIn(yl), FadeIn(xt), FadeIn(yt), Create(one), FadeIn(one_t),
                      run_time=0.9)
            t.wait_until("Keep the evidence")
            self.add(live)
            self.play(Create(curve), k.animate.set_value(6), run_time=t.until("For large n") + 0.3, rate_func=linear)
            t.wait_until("For large n")
            self.play(Write(f), run_time=1.2)
            t.wait_until("So at any")
            self.play(FadeIn(sub), run_time=0.6)

    def lindley_why(self):
        self.slide("lindley-why", "Why the two answers part company",
                   book_section="s-credible-intervals-against-confidence-intervals")
        d = kit.Derivation(
            [
                r"m_0 &\approx L(\hat\theta)\,e^{-z^2/2}",
                r"m_1 &\approx L(\hat\theta)\,\pi_1(\hat\theta)\,\sqrt{2\pi}\,\operatorname{SE}, \qquad "
                r"\operatorname{SE} = \frac{1}{2\sqrt n}",
                r"B_{01} &\approx \frac{e^{-z^2/2}}{\pi_1(\hat\theta)\,\sqrt{2\pi}\,\operatorname{SE}}",
            ],
            size=th.SIZE_MATH_SMALL - 2,
        )
        pts = kit.bullets(
            [
                r"The likelihood narrows like $1/\sqrt n$; the uniform prior keeps density 1 per unit of $\theta$.",
                r"So $H_1$ puts ever less prior mass where the data are, and its average height falls.",
                r"$H_0$ predicted $\hat\theta = 0.501$ almost exactly. Most of $H_1$'s range predicted it badly.",
            ],
            size=th.SIZE_SMALL, width=11.2, buff=0.26,
        )
        col = VGroup(d, pts).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Laplace's approximation from the previous thread explains it. "
            "The null's marginal likelihood is the likelihood at a half, which is e to the minus z squared over "
            "2 below the peak. "
            "The alternative's is the peak height times its prior density, times a width proportional to the "
            "standard error. "
            "Divide, and the standard error lands in the denominator, so the Bayes factor grows like root n. "
            "In words: as n grows, the likelihood narrows, but the uniform prior keeps its density fixed, so "
            "the alternative puts ever less prior mass where the data are. "
            "At a million bits the estimate is 0.501. "
            "The null predicted a value that close to a half almost exactly, while most of the alternative's "
            "range predicted it badly."
        ) as t:
            t.wait_until("The null's marginal")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("The alternative's is")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Divide, and")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("In words")
            self.play(FadeIn(pts[0], shift=RIGHT * 0.15), run_time=0.6)
            self.play(FadeIn(pts[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("At a million")
            self.play(FadeIn(pts[2], shift=RIGHT * 0.15), run_time=0.6)

    def bf_cautions(self):
        self.slide("bf-cautions", "Using Bayes factors with care",
                   book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{The prior under $H_1$ matters, at any $n$.} Unlike a posterior, $B_{01}$ never forgets it: "
                r"report it for a few reasonable priors.",
                r"\textbf{No improper priors under $H_1$.} $m_1(x)$ carries an arbitrary constant, so $B_{01}$ is "
                r"undefined.",
                r"\textbf{A point null must be believable.} A fair bit generator, yes; a treatment effect of exactly "
                r"zero, rarely.",
                r"\textbf{Neither number is the size of an effect.} At a million bits, $\hat\theta = 0.501$ may not "
                r"matter at all (chapter 18).",
            ],
            size=th.SIZE_SMALL, width=12.4, buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four cautions. "
            "First, the Bayes factor depends on the prior under the alternative, and unlike a posterior it does "
            "not forget that prior as n grows. Report it under a few reasonable choices. "
            "Second, an improper prior is not allowed under the alternative: its arbitrary constant passes "
            "straight into the Bayes factor. "
            "Third, a point null should be believable. A fair bit generator is designed to be exact, but a "
            "treatment effect of exactly zero rarely is. "
            "And fourth, neither a p-value nor a Bayes factor measures the size of an effect. "
            "An estimate of 0.501 may matter to a cryptographer and to nobody else."
        ) as t:
            for i, cue in enumerate(["First, the Bayes", "Second, an improper", "Third, a point", "And fourth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
