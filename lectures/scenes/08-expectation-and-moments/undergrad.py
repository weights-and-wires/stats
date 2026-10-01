"""Chapter 8, undergraduate tier: continuous expectation, MGFs, and tail bounds.

Teaches from content/chapters/08-expectation-and-moments/undergrad.md.
Numbers (checked with numpy/scipy):

- Uniform(0,1): E[X] = 1/2, E[X^2] = 1/3, Var = 1/12 ≈ 0.0833.
- Exponential(1): E[X] = 1, E[X^2] = 2, Var = 1; skewness = 2; kurtosis = 9
  (excess kurtosis 6).
- Normal MGF: M(t) = exp(μt + σ²t²/2). Independent N(μ₁,σ₁²) and N(μ₂,σ₂²)
  multiply to N(μ₁+μ₂, σ₁²+σ₂²).
- Poisson(λ): M(t) = exp(λ(e^t − 1)); Poisson(3) × Poisson(2) → Poisson(5).
- Chebyshev: P(|X−μ| ≥ kσ) ≤ 1/k². For Z ~ N(0,1), P(|Z| ≥ 2) ≈ 0.0455
  against the bound 0.25; P(|Z| ≥ 3) ≈ 0.0027 against 1/9 ≈ 0.111.
- Jensen picture: two-point law on ±1.5, g(x)=x². E[g(X)] = 2.25 and
  g(E[X]) = g(0) = 0.
- Cauchy density 1/(π(1+x²)): ∫|x|f(x) dx diverges (behaves like 1/(π|x|)).
- Worked example data [2,4,1,3,5,2,3,4,2,3]: sample mean 2.9; unbiased
  sample variance 12.9/9 = 1.433 (ratio to the mean 0.49).
- Markov picture: Y = 0.5x + 0.2 on [0, 6], a = 2.5, so Y = a at x = 4.6 and
  the step a·1{Y ≥ a} jumps there; Y ≥ step everywhere (Y ≥ 0.2 left of 4.6).
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

DATA = np.array([2, 4, 1, 3, 5, 2, 3, 4, 2, 3])
MEAN = float(DATA.mean())          # 2.9
SVAR = float(DATA.var(ddof=1))     # 1.433...


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Expectation and moments, for continuous variables. "
                "What is a random quantity worth on average, and how far does it stray?"
            )
        )
        self.already()
        self.continuous()
        self.lotus()
        self.moments()
        self.mgf()
        self.mgf_sums()
        self.markov()
        self.chebyshev()
        self.jensen()
        self.cauchy()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"$\mathbb{E}[X] = \int x f(x)\,dx$, provided $\mathbb{E}|X| < \infty$.",
                r"LOTUS: $\mathbb{E}[g(X)] = \int g(x) f(x)\,dx$.",
                r"$M_X(t) = \mathbb{E}[e^{tX}]$ recovers moments and factorises over independent sums.",
                r"Markov needs only $\mathbb{E}[Y]$ for $Y \ge 0$; Chebyshev a variance; Jensen convexity.",
            ],
            narration=(
                "Here is what to keep. For a continuous variable, expectation is an integral of x times the "
                "density, and it exists only when the absolute integral is finite. "
                "The law of the unconscious statistician lets you average a function of X without finding "
                "the distribution of that function. "
                "A moment generating function, when it exists near zero, hands you every moment by differentiation "
                "and turns independent sums into products. "
                "Markov needs only the mean of a non-negative variable. "
                "Chebyshev needs a mean and a variance, and Jensen a convex cost. "
                "The next chapter, The standard families, meets the handful of named distributions these tools are built for."
            ),
            stepping_up=(
                "The postgraduate lecture replaces the sum and the integral with one Lebesgue integral, adds "
                "convergence theorems, and shows why characteristic functions are the right general tool."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def already(self):
        self.slide("already", "What the school lecture left unfinished",
                   book_section="s-what-you-already-know")
        cards = VGroup(
            kit.callout("result", kit.formula(r"\mathbb{E}[X] = \sum_x x\,p(x)", size=th.SIZE_MATH_SMALL),
                        self.tier, title="Discrete sum", width=5.9),
            kit.callout("note",
                        r"Linearity, variance as $\mathbb{E}[X^2]-(\mathbb{E}[X])^2$, and "
                        r"$\operatorname{Var}(aX+b)=a^2\operatorname{Var}(X)$.",
                        self.tier, title="Already in hand", width=5.9, size=th.SIZE_SMALL),
        ).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        gaps = kit.bullets(
            [
                r"What replaces the sum when $X$ takes values on a continuum?",
                r"When does a mean fail to exist at all?",
                r"What can you say about a tail if you know only a mean, or a mean and a variance?",
            ],
            size=th.SIZE_BODY,
            width=12.0,
            marker_color=self.color,
        )
        head = kit.label("Three questions this lecture answers", size=th.SIZE_LABEL, color=self.color,
                         weight=SEMIBOLD)
        col = VGroup(cards, VGroup(head, gaps).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The school lecture defined expectation as a finite weighted sum. "
            "That covers dice and lotteries, but not waiting times or measurement errors. "
            "This lecture rebuilds expectation for a continuous random variable. "
            "It asks when a mean fails to exist at all. "
            "And it asks what you can still say about a tail, knowing only a mean, or a mean and a variance."
        ) as t:
            t.wait_until("That covers")
            self.play(FadeIn(cards[0], shift=UP * 0.1), FadeIn(cards[1], shift=UP * 0.1), run_time=1.0)
            t.wait_until("This lecture rebuilds")
            self.play(FadeIn(head), run_time=0.5)
            for i, cue in enumerate(["This lecture rebuilds", "It asks when", "And it asks what"]):
                if i > 0:
                    t.wait_until(cue)
                self.play(FadeIn(gaps[i], shift=RIGHT * 0.15), run_time=0.6)

    def continuous(self):
        self.slide("continuous", "Expectation as an integral",
                   book_section="s-expectation-for-a-continuous-random-variable")
        ax = kit.axes([0, 5, 1], [0, 1.1, 0.25], width=6.8, height=3.2, x_numbers=[0, 1, 2, 3, 4, 5],
                      x_label=r"x")
        dens = kit.density(ax, lambda x: np.exp(-x), x_range=[0.001, 5], color=self.color, fill_opacity=0.12)
        # Weighted curve x f(x) = x e^{-x}
        weighted = ax.plot(lambda x: x * np.exp(-x), x_range=[0.001, 5], color=self.colors[1],
                           stroke_width=th.STROKE_CURVE)
        key = kit.legend([(r"f(x) = e^{-x}", self.color), (r"x f(x)", self.colors[1])])
        key.next_to(ax.c2p(4.2, 0.95), DL, buff=0.05)
        plot = VGroup(ax, dens, weighted, key)
        f1 = kit.formula(r"\mathbb{E}[X] = \int_{-\infty}^{\infty} x\, f(x)\, dx", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\mathbb{E}|X| = \int |x|\, f(x)\, dx < \infty", size=th.SIZE_MATH_SMALL,
                         color=self.color)
        n = kit.prose(r"For Exponential(1): $\mathbb{E}[X] = 1$. Without the absolute condition the two "
                      r"halves of the integral need not cancel.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=5.0)
        right = VGroup(f1, f2, n).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "If X has a density f, expectation replaces the sum with an integral: x times f of x, integrated "
            "over the whole line. "
            "That expectation exists precisely when the integral of the absolute value is finite. "
            "Without that condition, the positive and negative halves can each diverge, and they do not cancel "
            "to a well-defined number. "
            "For an exponential with rate 1, the density is e to the minus x, and the expectation is 1."
        ) as t:
            self.play(Create(ax), FadeIn(dens), FadeIn(key), run_time=1.0)
            t.wait_until("If X has a density")
            self.play(Write(f1), run_time=1.2)
            t.wait_until("That expectation exists")
            self.play(Write(f2), run_time=1.2)
            t.wait_until("For an exponential")
            self.play(Create(weighted), FadeIn(n), run_time=1.2)

    def lotus(self):
        self.slide("lotus", "The law of the unconscious statistician",
                   book_section="s-expectation-for-a-continuous-random-variable")
        f = kit.formula(r"\mathbb{E}[g(X)] = \int_{-\infty}^{\infty} g(x)\, f(x)\, dx", size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 1.1, 0.25], [0, 1.3, 0.25], width=7.5, height=2.6, show_y_axis=False,
                      x_numbers=[0, 0.5, 1], decimals=1)
        flat = Rectangle(width=ax.c2p(1, 0)[0] - ax.c2p(0, 0)[0],
                         height=ax.c2p(0, 1)[1] - ax.c2p(0, 0)[1],
                         fill_color=self.color, fill_opacity=0.25, stroke_color=self.color,
                         stroke_width=th.STROKE_CURVE)
        flat.move_to(ax.c2p(0, 0), aligned_edge=DL)
        fl = kit.math_label(r"f_X=1", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(0.5, 1), UP, 0.1)
        plot = VGroup(ax, flat, fl)
        note = kit.prose(
            r"$X\sim\mathrm{Uniform}(0,1)$, $g(x)=x^2$. Weight $g(x)$ with $f$ directly: "
            r"$\mathbb{E}[X^2]=\int_0^1 x^2\,dx = 1/3$. No need to derive the law of $X^2$ first.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.0,
        )
        result = kit.formula(r"\mathbb{E}[X^2] = \tfrac13", size=th.SIZE_MATH_SMALL, color=self.color)
        col = VGroup(f, plot, VGroup(note, result).arrange(RIGHT, buff=0.6)).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "You rarely want the expectation of X alone. More often you want the expectation of a function of X. "
            "The law of the unconscious statistician says you can weight g of x with the density of X directly, "
            "without first finding the distribution of g of X. "
            "Take X uniform on 0 to 1, and g of x equal to x squared. "
            "Integrating x squared against the flat density from 0 to 1 gives 1 over 3. "
            "That is E of X squared, with no detour through the density of X squared."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("Take X uniform")
            self.play(Create(ax), FadeIn(flat), FadeIn(fl), run_time=0.9)
            t.wait_until("Integrating x squared")
            self.play(FadeIn(note), run_time=0.8)
            t.wait_until("That is E of X squared")
            self.play(Write(result), run_time=0.9)

    def moments(self):
        self.slide("moments", "Moments and central moments", book_section="s-moments-and-central-moments")
        defs = kit.bullets(
            [
                r"$k$th moment: $\mathbb{E}[X^k]$.",
                r"$k$th central moment: $\mathbb{E}[(X-\mu)^k]$.",
                r"Variance is the second central moment.",
                r"Skewness is the third, standardised by $\sigma^3$; kurtosis the fourth by $\sigma^4$.",
            ],
            size=th.SIZE_SMALL,
            width=6.0,
            buff=0.28,
        )
        ax = kit.axes([-1, 6, 1], [0, 1.05, 0.25], width=6.0, height=3.0, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4, 5])
        dens = kit.density(ax, lambda x: np.exp(-x) if x > 0 else 0.0, x_range=[0.001, 6],
                           color=self.color, fill_opacity=0.18)
        # Normal overlay for comparison of tails
        norm = kit.density(ax, lambda x: stats.norm.pdf(x, 1, 1), x_range=[-1, 6],
                           color=th.INK_4, fill_opacity=0)
        key = kit.legend([(r"Exp(1)", self.color), (r"N(1,1)", th.INK_4)])
        key.next_to(ax.c2p(5.2, 0.9), DL, buff=0.05)
        facts = kit.prose(r"Exponential(1): skewness $2$, kurtosis $9$. A normal has skewness $0$ and "
                          r"kurtosis $3$.", size=th.SIZE_SMALL, color=th.INK_2, width=6.0)
        left = VGroup(defs, facts).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(left, VGroup(ax, dens, norm, key)).arrange(RIGHT, buff=0.55)
        self.place(row)
        with self.narrate(
            "The k-th moment of X is the expectation of X to the k. "
            "The k-th central moment centres on the mean first. "
            "Variance is the second central moment. "
            "Skewness, the third standardised by sigma cubed, is zero for a symmetric distribution. "
            "Kurtosis, the fourth standardised by sigma to the four, measures how heavy the tails are. "
            "An exponential with rate 1 has skewness 2 and kurtosis 9. "
            "A normal has skewness 0 and kurtosis 3."
        ) as t:
            self.play(FadeIn(defs[0]), FadeIn(defs[1]), run_time=0.9)
            t.wait_until("Variance is")
            self.play(FadeIn(defs[2]), run_time=0.5)
            t.wait_until("Skewness")
            self.play(FadeIn(defs[3]), run_time=0.7)
            t.wait_until("An exponential")
            self.play(Create(ax), FadeIn(dens), Create(norm.curve), FadeIn(key), FadeIn(facts), run_time=1.4)

    def mgf(self):
        self.slide("mgf", "One function that packages every moment",
                   book_section="s-moment-generating-functions")
        f = kit.formula(r"M_X(t) = \mathbb{E}\!\left[e^{tX}\right]", size=th.SIZE_MATH)
        d = kit.Derivation(
            [
                r"M_X'(0) &= \mathbb{E}[X]",
                r"M_X''(0) &= \mathbb{E}[X^2]",
                r"M_X^{(k)}(0) &= \mathbb{E}[X^k]",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        uniq = kit.callout(
            "theorem",
            r"If $M_X$ exists on an open interval around $0$ and $M_X = M_Y$ there, then $X$ and $Y$ "
            r"have the same distribution.",
            self.tier,
            title="Uniqueness",
            width=11.5,
            size=th.SIZE_SMALL,
        )
        col = VGroup(f, d, uniq).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Define the moment generating function of X as the expectation of e to the t X, whenever that is "
            "finite in an open interval around zero. "
            "Differentiate under the expectation and set t to 0, and you recover the moments. "
            "The first derivative at 0 is E of X. "
            "The second is E of X squared. "
            "The k-th is E of X to the k. "
            "And if two moment generating functions agree near zero, the two distributions are the same."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("The first derivative")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("The second")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("The k-th")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("And if two")
            self.play(FadeIn(uniq, shift=UP * 0.1), run_time=0.9)

    def mgf_sums(self):
        self.slide("mgf-sums", "Independent sums become products",
                   book_section="s-moment-generating-functions")
        f = kit.formula(r"M_{X+Y}(t) = M_X(t)\, M_Y(t)", size=th.SIZE_MATH_SMALL)
        need = kit.prose(r"Needs independence: $\mathbb{E}[e^{tX}e^{tY}] = \mathbb{E}[e^{tX}]\,\mathbb{E}[e^{tY}]$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=None)
        po = kit.callout(
            "example",
            kit.formula(r"M_{\mathrm{Pois}(\lambda)}(t)=\exp\!\big(\lambda(e^t-1)\big)",
                        size=th.SIZE_MATH_SMALL),
            self.tier, title="Poisson", width=6.0,
        )
        no = kit.callout(
            "example",
            kit.formula(r"M_{N(\mu,\sigma^2)}(t)=\exp\!\big(\mu t+\sigma^2 t^2/2\big)",
                        size=th.SIZE_MATH_SMALL),
            self.tier, title="Normal", width=6.0,
        )
        cards = VGroup(po, no).arrange(RIGHT, buff=0.4)
        cons = kit.prose(
            r"So $\mathrm{Pois}(3)+\mathrm{Pois}(2)=\mathrm{Pois}(5)$, and a sum of independent normals "
            r"is normal with means and variances adding.",
            size=th.SIZE_SMALL, color=self.color, width=12.0,
        )
        col = VGroup(f, need, cards, cons).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "For independent X and Y, the moment generating function of the sum is the product of the two "
            "functions. "
            "Independence splits the expectation of the product into a product of expectations. "
            "For a Poisson with mean lambda, the moment generating function is exp of lambda times e to the t "
            "minus 1. "
            "Multiply the generating functions of independent Poissons with means 3 and 2, and you get the "
            "function of a Poisson with mean 5: their sum is Poisson with mean 5. "
            "For a normal, the same multiplication shows that a sum of independent normals is normal, with "
            "means and variances adding."
        ) as t:
            self.play(Write(f), FadeIn(need), run_time=1.4)
            t.wait_until("For a Poisson")
            self.play(FadeIn(po, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Multiply the generating")
            self.play(FadeIn(cons), run_time=0.8)
            t.wait_until("For a normal")
            self.play(FadeIn(no, shift=UP * 0.1), run_time=0.8)

    def markov(self):
        self.slide("markov", "Markov's inequality",
                   book_section="s-bounding-a-tail-without-knowing-the-distribution")
        f = kit.formula(r"P(Y \ge a) \le \frac{\mathbb{E}[Y]}{a}", size=th.SIZE_MATH)
        need = kit.prose(r"For a non-negative $Y$ and $a > 0$.", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        ax = kit.axes([0, 6, 1], [0, 3.2, 1], width=7.0, height=2.8, x_numbers=[0, 1, 2, 3, 4, 5, 6],
                      y_numbers=[0, 1, 2, 3])
        # Visual: Y above a*1_{Y>=a}
        a = 2.5
        x0 = (a - 0.2) / 0.5  # 4.6: where Y = 0.5x + 0.2 reaches a, so the step never rises above Y
        y_line = ax.plot(lambda x: 0.5 * x + 0.2, x_range=[0, 6], color=self.color, stroke_width=th.STROKE_CURVE)
        step = VGroup(
            Line(ax.c2p(0, 0), ax.c2p(x0, 0), color=self.colors[1], stroke_width=4),
            Line(ax.c2p(x0, 0), ax.c2p(x0, a), color=self.colors[1], stroke_width=4),
            Line(ax.c2p(x0, a), ax.c2p(6, a), color=self.colors[1], stroke_width=4),
        )
        yl = kit.math_label(r"Y", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(3, 1.7), UL, 0.1)
        al = kit.math_label(r"a\,\mathbf{1}\{Y\ge a\}", size=th.SIZE_LABEL, color=self.colors[1])
        al.next_to(ax.c2p(x0, a), DR, buff=0.12)
        proof = kit.prose(r"$Y \ge a\cdot\mathbf{1}\{Y\ge a\}$ pointwise. Take expectations and divide by $a$.",
                          size=th.SIZE_SMALL, color=th.INK_2, width=12.0)
        col = VGroup(VGroup(f, need).arrange(DOWN, buff=0.25), VGroup(ax, y_line, step, yl, al), proof).arrange(
            DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Sometimes you know a mean and nothing else. "
            "Markov's inequality says that for a non-negative Y and a positive a, the chance that Y is at least "
            "a is at most E of Y over a. "
            "The argument is short. Y is always at least a times the indicator that Y is at least a. "
            "Take expectations of both sides, and divide by a."
        ) as t:
            self.play(Write(f), FadeIn(need), run_time=1.2)
            t.wait_until("The argument is short")
            self.play(Create(ax), Create(y_line), FadeIn(yl), run_time=1.0)
            self.play(Create(step), FadeIn(al), run_time=1.0)
            t.wait_until("Take expectations")
            self.play(FadeIn(proof), run_time=0.8)

    def chebyshev(self):
        self.slide("chebyshev", "Chebyshev: how far from the mean",
                   book_section="s-bounding-a-tail-without-knowing-the-distribution")
        d = kit.Derivation(
            [
                r"P\!\big((X-\mu)^2 \ge k^2\sigma^2\big) &\le \frac{\mathbb{E}[(X-\mu)^2]}{k^2\sigma^2}",
                r"&= \frac{1}{k^2}",
                r"P(|X-\mu| \ge k\sigma) &\le \frac{1}{k^2}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([-4, 4, 1], [0, 0.45, 0.1], width=6.2, height=2.6, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3])
        dens = kit.density(ax, stats.norm.pdf, color=self.color, fill_opacity=0.12)
        tails = VGroup(
            kit.tail(ax, dens.curve, 2, 4, color=th.BAD, opacity=0.45),
            kit.tail(ax, dens.curve, -4, -2, color=th.BAD, opacity=0.45),
        )
        tab = kit.table(
            [["$2$", "$0.25$", "$0.0455$"], ["$3$", "$0.111$", "$0.0027$"]],
            header=["$k$", r"$1/k^2$", r"$P(|Z|\ge k)$"],
            align=["c", "c", "c"],
        )
        note = kit.prose(r"For a standard normal the bound is loose, but it asks for nothing beyond a variance.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=5.5)
        right = VGroup(tab, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(VGroup(d, VGroup(ax, dens, tails)).arrange(DOWN, buff=0.4), right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Apply Markov to the non-negative variable X minus mu, squared, with threshold k squared sigma "
            "squared. "
            "You get Chebyshev's inequality: the chance of landing k or more standard deviations from the mean "
            "is at most 1 over k squared. "
            "For a standard normal, the chance of being 2 or more away is about 0.0455. "
            "Chebyshev only promises 0.25. "
            "The bound is loose for a normal, but it holds for every distribution with a finite variance."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("You get Chebyshev")
            self.play(d.show(1), d.show(2), run_time=1.2)
            t.wait_until("For a standard normal")
            self.play(Create(ax), FadeIn(dens), FadeIn(tails), run_time=1.0)
            self.play(FadeIn(tab), FadeIn(note), run_time=1.0)

    def jensen(self):
        self.slide("jensen", "Jensen: a convex cost is expensive on average",
                   book_section="s-bounding-a-tail-without-knowing-the-distribution")
        f = kit.formula(r"\mathbb{E}[g(X)] \ge g(\mathbb{E}[X])", size=th.SIZE_MATH)
        # x numbers skip ±1 so the g(E[X]) label below the axis has room right of the origin
        ax = kit.axes([-2.5, 2.5, 1], [-0.5, 4.5, 1], width=6.5, height=3.2, x_numbers=[-2, 0, 2],
                      y_numbers=[0, 1, 2, 3, 4])
        curve = ax.plot(lambda x: x * x, x_range=[-2.2, 2.2], color=self.color, stroke_width=th.STROKE_CURVE)
        # tangent at 0: y = 0
        tang = DashedLine(ax.c2p(-2.2, 0), ax.c2p(2.2, 0), color=th.INK_4, stroke_width=2)
        # points at ±1.5 with chords
        pts = VGroup(*[Dot(ax.c2p(x, x * x), radius=0.07, color=self.colors[1]) for x in (-1.5, 1.5)])
        chord = Line(ax.c2p(-1.5, 2.25), ax.c2p(1.5, 2.25), color=self.colors[1], stroke_width=3)
        mid = Dot(ax.c2p(0, 2.25), radius=0.07, color=self.colors[1])
        gmu = Dot(ax.c2p(0, 0), radius=0.08, color=th.BAD)
        labels = VGroup(
            kit.math_label(r"g(x)=x^2", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(2.0, 4.0), RIGHT),
            kit.math_label(r"\mathbb{E}[g(X)]=2.25", size=th.SIZE_LABEL, color=self.colors[1])
            .next_to(ax.c2p(1.5, 2.25), RIGHT),
            kit.math_label(r"g(\mathbb{E}[X])=0", size=th.SIZE_LABEL, color=th.BAD).next_to(gmu, DR, buff=0.25),
        )
        note = kit.prose(r"Two-point law on $\pm 1.5$: $\mathbb{E}[g(X)]=2.25 > 0 = g(\mathbb{E}[X])$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=5.2)
        right = VGroup(f, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, curve, tang, pts, chord, mid, gmu, labels), right).arrange(RIGHT, buff=0.55)
        self.place(row)
        with self.narrate(
            "Jensen's inequality says that for a convex function g, the expectation of g of X is at least g of "
            "the expectation of X. "
            "A convex curve lies above every tangent. "
            "Take expectations, and the linear term vanishes, leaving the inequality. "
            "Take the two-point law on plus or minus 1.5. E of g of X is 2.25, and g of the mean is 0. "
            "Any variability feeding a convex cost is expensive on average, even when the error itself averages "
            "to zero."
        ) as t:
            self.play(Create(ax), Create(curve), FadeIn(labels[0]), run_time=1.0)
            t.wait_until("A convex curve")
            self.play(Create(tang), FadeIn(gmu), FadeIn(labels[2]), run_time=0.9)
            t.wait_until("Take expectations")
            self.play(FadeIn(pts), Create(chord), FadeIn(mid), FadeIn(labels[1]), run_time=1.0)
            t.wait_until("Take the two-point")
            self.play(Write(f), FadeIn(note), run_time=1.2)

    def cauchy(self):
        self.slide("cauchy", "When the mean does not exist", book_section="s-when-the-mean-does-not-exist")
        ax = kit.axes([-8, 8, 2], [0, 0.35, 0.1], width=7.2, height=2.8, show_y_axis=False,
                      x_numbers=[-6, -3, 0, 3, 6])
        dens = kit.density(ax, lambda x: 1 / (np.pi * (1 + x * x)), color=self.color, fill_opacity=0.15)
        # |x|f(x) ~ 1/(pi|x|)
        absf = ax.plot(lambda x: abs(x) / (np.pi * (1 + x * x)), x_range=[-8, 8, 0.05],
                       color=self.colors[1], stroke_width=th.STROKE_CURVE)
        key = kit.legend([(r"f(x)", self.color), (r"|x|f(x)", self.colors[1])])
        key.next_to(ax.c2p(6.5, 0.3), DL, buff=0.05)
        f = kit.formula(r"\int_{-\infty}^{\infty}\frac{|x|}{\pi(1+x^2)}\,dx = \infty", size=th.SIZE_MATH_SMALL)
        n = kit.prose(r"Symmetry about zero is not enough. The absolute integral diverges like $1/(\pi|x|)$, "
                      r"so $\mathbb{E}|X|=\infty$ and the mean does not exist.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=5.0)
        warn = kit.callout("warning",
                           r"Every inequality that needs a finite mean or variance is silent on the Cauchy.",
                           self.tier, width=5.0, size=th.SIZE_SMALL)
        right = VGroup(f, n, warn).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, dens, absf, key), right).arrange(RIGHT, buff=0.55)
        self.place(row)
        with self.narrate(
            "The Cauchy density is symmetric about zero and looks well behaved. "
            "Its mean is not zero. It does not exist. "
            "The integrand absolute x times f of x behaves like 1 over pi absolute x for large x, and that "
            "integral diverges. "
            "So the condition E of absolute X finite fails outright. "
            "Every inequality that needs a finite mean or variance is silent on the Cauchy."
        ) as t:
            self.play(Create(ax), FadeIn(dens), FadeIn(key), run_time=1.0)
            t.wait_until("Its mean is not")
            self.play(Create(absf), Write(f), run_time=1.4)
            t.wait_until("So the condition")
            self.play(FadeIn(n), run_time=0.8)
            t.wait_until("Every inequality")
            self.play(FadeIn(warn), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail",
                   book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"$\mathbb{E}|X|<\infty$ for a mean. The Cauchy fails; averaging more observations does not help.",
                r"A finite variance for Chebyshev. Without it the bound $1/k^2$ is vacuous.",
                r"An open interval around 0 for the MGF. Some distributions have every moment yet no MGF.",
                r"Independence for $M_{X+Y}=M_X M_Y$. Dependence leaves cross terms that do not factor.",
                r"Convexity on the range of $X$ for Jensen. Mixed convexity gives no guaranteed direction.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five places the conditions bite. "
            "First, a mean needs the absolute expectation finite. The Cauchy fails, and larger samples do not "
            "recover a mean the model never had. "
            "Second, Chebyshev needs a finite variance. "
            "Third, the moment generating function needs an open interval around zero. Some distributions have "
            "every moment and still no moment generating function. "
            "Fourth, the product rule for sums needs independence. "
            "Fifth, Jensen needs convexity on the range where X actually lives."
        ) as t:
            for i, cue in enumerate(["First", "Second", "Third", "Fourth", "Fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.55)

    def worked_example(self):
        self.slide("worked-example", "A Poisson check on error counts", book_section="s-a-worked-example")
        setup = kit.prose(
            r"Errors per hour over ten hours: $2,4,1,3,5,2,3,4,2,3$. Under a Poisson model, "
            r"$\mathbb{E}[X]=\operatorname{Var}(X)=\lambda$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.2,
        )
        d = kit.Derivation(
            [
                r"\hat\lambda &= \bar x = 2.9",
                r"s^2 &= \frac{1}{9}\sum_i (x_i-\bar x)^2 = 1.433",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([0.5, 5.5, 1], [0, 4.5, 1], width=6.5, height=2.4, x_numbers=[1, 2, 3, 4, 5],
                      y_numbers=[0, 1, 2, 3, 4], x_label=r"\text{errors}")
        # Dot plot of counts
        from collections import Counter
        counts = Counter(DATA.tolist())
        dots = VGroup()
        for val, k in sorted(counts.items()):
            for j in range(k):
                dots.add(Dot(ax.c2p(val, j + 0.35), radius=0.1, color=self.color))
        mean_line = kit.vline(ax, MEAN, 4.2, color=self.colors[1])
        ml = kit.math_label(r"\bar x = 2.9", size=th.SIZE_LABEL, color=self.colors[1])
        ml.next_to(ax.c2p(MEAN, 4.2), UP, 0.08)
        note = VGroup(
            kit.prose(r"Same neighbourhood: some gap is expected from ten counts.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=6.0),
            kit.prose(r"A variance well above the mean would point to overdispersion a Poisson cannot capture.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=6.0),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        right = VGroup(d, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, dots, mean_line, ml), right).arrange(RIGHT, buff=0.55)
        col = VGroup(setup, row).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "A website logs errors per hour over ten hours. "
            "A Poisson model is a natural first guess, and under it the mean and variance share the same "
            "parameter lambda. "
            "The sample mean is 2.9. "
            "The unbiased sample variance is 1.433. "
            "They sit in the same neighbourhood. "
            "Some gap is expected from only ten observations. "
            "A much larger variance than the mean would point to overdispersion that a Poisson cannot capture."
        ) as t:
            self.play(FadeIn(setup), run_time=0.7)
            t.wait_until("The sample mean")
            self.play(Create(ax), FadeIn(dots), Create(mean_line), FadeIn(ml), run_time=1.2)
            self.play(d.show(0), run_time=0.8)
            t.wait_until("The unbiased")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("They sit")
            self.play(FadeIn(note[0]), run_time=0.8)
            t.wait_until("A much larger")
            self.play(FadeIn(note[1]), run_time=0.8)
