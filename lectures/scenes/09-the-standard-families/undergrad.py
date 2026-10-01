"""Chapter 9, undergrad tier: families built from their experiments.

Teaches from content/chapters/09-the-standard-families/undergrad.md.
Numbers (checked with scipy):

- Binomial n = 200, p = 0.02, k = 3: pmf 0.1963; Poisson(4) pmf 0.1954.
- Exponential(lambda = 0.5): P(X > s+t | X > s) = P(X > t) = e^{-0.5*1.5}
  = 0.4724 for s = 2, t = 1.5.
- Geometric(p = 0.2): E[X] = 5; NegBin(r = 3, p = 0.2): E[X] = 15.
- Hypergeometric N = 20, K = 8, n = 5: E[X] = 2.
- Gamma(alpha = 3, rate = 2): mean 1.5, variance 0.75.
- Beta(2, 5): mean 2/7 ≈ 0.286.
- Uniform[a, b]: density 1/(b − a), mean (a + b)/2, variance (b − a)²/12.
  Checked: a = 2, b = 8 gives variance 3, matching scipy.stats.uniform(loc=2, scale=6).var().
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


def pmf_bars(ax, ks, probs, color, width=0.62, opacity=0.35, stroke=1.5):
    group = VGroup()
    for k, p in zip(ks, probs):
        p0, p1 = ax.c2p(k - width / 2, 0), ax.c2p(k + width / 2, max(p, 0))
        h = max(p1[1] - p0[1], 1e-3)
        r = Rectangle(width=p1[0] - p0[0], height=h, fill_color=color, fill_opacity=opacity,
                      stroke_color=color, stroke_width=stroke if p > 0 else 0)
        r.move_to([(p0[0] + p1[0]) / 2, p0[1] + h / 2, 0])
        group.add(r)
    return group


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "The standard families, rebuilt. Which distributions keep appearing, and why those?"
            )
        )
        self.from_experiments()
        self.bernoulli_binomial()
        self.geometric_nb()
        self.hypergeometric()
        self.poisson_limit()
        self.exponential()
        self.gamma_beta()
        self.normal_sums()
        self.how_relate()
        self.assumptions()
        self.worked()
        self.closing_slide(
            [
                r"Each family is the law of a named experiment, not a formula to memorise.",
                r"Binomial $\to$ Poisson as $n\to\infty$, $p\to 0$, $np=\lambda$.",
                r"Exponential is memoryless; gamma is a sum of exponentials.",
                r"Sums of independent normals stay normal.",
            ],
            narration=(
                "Here is what to keep. Each named family is the law of a named experiment. "
                "Push a binomial to large n and small p with n p fixed, and you get the Poisson. "
                "The exponential is the only continuous waiting time with no memory, and a gamma is a sum of "
                "those waits. "
                "Independent normals add to a normal. "
                "The next chapter is Several variables at once: these families each describe one quantity, "
                "and the questions worth asking involve several."
            ),
            stepping_up=(
                "The postgraduate lecture unifies these families as exponential families, and shows why "
                "Uniform(0, θ) refuses to fit."
            ),
            book_section="s-stepping-up",
        )

    def from_experiments(self):
        self.slide("from-experiments", "Rebuild each family from its experiment",
                   book_section="s-what-you-already-know")
        handed = kit.callout(
            "note",
            r"School gave you binomial, Poisson, and normal as formulas. This lecture rebuilds each from "
            r"the random experiment that produces it.",
            self.tier, title="What changes", width=12.4, size=th.SIZE_SMALL,
        )
        tools = kit.bullets(
            [
                r"Linearity of expectation, with or without independence.",
                r"Independence turns a joint into a product, and an MGF of a sum into a product of MGFs.",
                r"An MGF that exists near 0 determines its distribution uniquely.",
            ],
            width=12.0, size=th.SIZE_SMALL,
        )
        col = VGroup(handed, tools).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The school lecture handed you the binomial, Poisson, and normal as formulas to use. "
            "This lecture rebuilds each family from the random experiment that produces it, so the formula "
            "stops being something you memorise and becomes something you can rebuild. "
            "Three tools do most of the work. "
            "Linearity of expectation, with or without independence. "
            "Independence turns a joint into a product, and an MGF of a sum into a product of MGFs. "
            "An MGF that exists near 0 determines its distribution uniquely."
        ) as t:
            self.play(FadeIn(handed), run_time=1.0)
            t.wait_until("Three tools")
            for i, cue in enumerate(["Linearity of expectation", "Independence turns",
                                     "An MGF that exists"]):
                t.wait_until(cue)
                self.play(FadeIn(tools[i], shift=RIGHT * 0.12), run_time=0.55)

    def bernoulli_binomial(self):
        self.slide("bernoulli-binomial", "Bernoulli trials add to a binomial",
                   book_section="s-bernoulli-trials-binomial-geometric-negative-binomial")
        bern = kit.callout(
            "definition",
            r"$Y$ is Bernoulli($p$): $P(Y=1)=p$, $P(Y=0)=1-p$. "
            r"$M_Y(t)=(1-p)+pe^{t}$.",
            self.tier, title="Bernoulli trial", width=12.2, size=th.SIZE_SMALL,
        )
        d = kit.Derivation(
            [
                r"X &= \sum_{i=1}^{n} Y_i,\quad Y_i \text{ i.i.d.\ Bernoulli}(p)",
                r"P(X=k) &= \binom{n}{k}p^k(1-p)^{n-k}",
                r"\mathbb{E}[X] &= np \quad\text{(linearity; no independence needed)}",
                r"\operatorname{Var}(X) &= np(1-p) \quad\text{(needs independence)}",
                r"M_X(t) &= \bigl[(1-p)+pe^{t}\bigr]^{n}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        col = VGroup(bern, d).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "A Bernoulli trial is a single yes-or-no outcome with chance p of yes. "
            "Its moment generating function is one minus p, plus p e to the t. "
            "Sum n independent copies, and the count of successes is binomial. "
            "Counting which k of the n trials succeed gives the pmf. "
            "Linearity gives the mean n p without needing independence at all. "
            "Independence is what the variance needs, and what turns the MGF of the sum into a product."
        ) as t:
            self.play(FadeIn(bern), run_time=0.9)
            t.wait_until("Sum n independent")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Counting which")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Linearity gives")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("Independence is what")
            self.play(d.show(3), d.show(4), run_time=1.2)

    def geometric_nb(self):
        self.slide("geometric-nb", "Waiting for successes: geometric and negative binomial",
                   book_section="s-bernoulli-trials-binomial-geometric-negative-binomial")
        geo = kit.callout(
            "result",
            VGroup(
                kit.formula(r"P(X=k)=(1-p)^{k-1}p,\quad k=1,2,\dots", size=th.SIZE_MATH_SMALL),
                kit.formula(r"\mathbb{E}[X]=1/p,\quad \operatorname{Var}(X)=(1-p)/p^{2}",
                            size=th.SIZE_MATH_SMALL, color=self.color),
            ).arrange(DOWN, buff=0.25, aligned_edge=LEFT),
            self.tier, title="Geometric: trials until the first success", width=6.0,
        )
        nb = kit.callout(
            "result",
            VGroup(
                kit.formula(r"P(X=k)=\binom{k-1}{r-1}p^{r}(1-p)^{k-r}", size=th.SIZE_MATH_SMALL),
                kit.formula(r"k=r,r+1,\dots", size=th.SIZE_MATH_SMALL),
                kit.formula(r"\mathbb{E}[X]=r/p,\quad \operatorname{Var}(X)=r(1-p)/p^{2}",
                            size=th.SIZE_MATH_SMALL, color=self.color),
            ).arrange(DOWN, buff=0.25, aligned_edge=LEFT),
            self.tier, title="Negative binomial: until the r-th success", width=6.0,
        )
        note = kit.prose(
            r"Negative binomial $=$ sum of $r$ independent geometrics (fresh waits between successes).",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.2,
        )
        row = VGroup(geo, nb).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        col = VGroup(row, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Count the trials up to and including the first success, and you get the geometric. "
            "The first k minus 1 trials fail, and the kth succeeds, so the pmf is one minus p to the "
            "k minus 1, times p. "
            "Its mean is 1 over p. "
            "Count until the r-th success, for k equal to r, r plus 1, and so on, and you get the negative binomial. "
            "By independence, the waits between successive successes are fresh geometric copies, "
            "so the mean and variance are r times the geometric's. "
            "For p equal to 0.2 and r equal to 3, you expect 15 trials."
        ) as t:
            t.wait_until("Count the trials")
            self.play(FadeIn(geo), run_time=1.0)
            t.wait_until("Count until the")
            self.play(FadeIn(nb), run_time=1.0)
            t.wait_until("By independence")
            self.play(FadeIn(note), run_time=0.7)

    def hypergeometric(self):
        self.slide("hypergeometric", "Sampling without replacement: hypergeometric",
                   book_section="s-sampling-without-replacement-the-hypergeometric")
        setup = kit.prose(
            r"Population of $N$ items, $K$ successes. Draw $n$ without replacement; $X$ = number of successes.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.2,
        )
        pmf = kit.formula(r"P(X=k)=\dfrac{\binom{K}{k}\binom{N-K}{n-k}}{\binom{N}{n}}")
        mean = kit.formula(r"\mathbb{E}[X]=n\frac{K}{N}", color=self.color)
        var = kit.formula(
            r"\operatorname{Var}(X)=n\frac{K}{N}\Bigl(1-\frac{K}{N}\Bigr)\frac{N-n}{N-1}",
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(
            r"Draws are dependent, but each draw still has marginal chance $K/N$ by symmetry. "
            r"Linearity gives the mean; the finite-population factor corrects the variance.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.2,
        )
        ex = kit.prose(r"Example: $N=20$, $K=8$, $n=5$ gives $\mathbb{E}[X]=2$.",
                       size=th.SIZE_SMALL, color=self.color, width=12.2)
        col = VGroup(setup, pmf, mean, var, note, ex).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "When you sample without replacement from a finite population, the trials are no longer "
            "independent, and the binomial is the wrong model. "
            "Counting favourable and total ways to draw gives the hypergeometric pmf. "
            "Each individual draw still has chance K over N of success by symmetry, so linearity still "
            "gives mean n K over N. "
            "For twenty items, eight successes, and five draws, the mean is 2. "
            "The variance carries the finite population correction, N minus n over N minus 1."
        ) as t:
            self.play(FadeIn(setup), run_time=0.7)
            t.wait_until("Counting favourable")
            self.play(Write(pmf), run_time=1.2)
            t.wait_until("Each individual")
            self.play(Write(mean), FadeIn(note), run_time=1.2)
            t.wait_until("For twenty")
            self.play(FadeIn(ex), Write(var), run_time=1.0)

    def poisson_limit(self):
        self.slide("poisson-limit", "Poisson as a limit of binomials",
                   book_section="s-a-limit-of-binomials-the-poisson")
        d = kit.Derivation(
            [
                r"n\to\infty,\ p\to 0,\ np=\lambda\text{ fixed}",
                r"P(X=k)&=\frac{n!}{k!(n-k)!}\Bigl(\frac{\lambda}{n}\Bigr)^{k}"
                r"\Bigl(1-\frac{\lambda}{n}\Bigr)^{n-k}",
                r"\frac{n!}{(n-k)!n^{k}}\to 1,\quad "
                r"\Bigl(1-\frac{\lambda}{n}\Bigr)^{n-k}\to e^{-\lambda}",
                r"P(X=k)&\to \frac{\lambda^{k}e^{-\lambda}}{k!}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        ks = np.arange(0, 10)
        ax = kit.axes([-1, 10, 1], [0, 0.25, 0.05], width=5.2, height=3.0,
                      x_numbers=list(range(0, 10, 2)), x_label=r"k")
        bb = pmf_bars(ax, ks - 0.18, stats.binom.pmf(ks, 200, 0.02), color=self.color, width=0.32)
        qq = pmf_bars(ax, ks + 0.18, stats.poisson.pmf(ks, 4), color=self.colors[1], width=0.32)
        key = kit.legend([(r"\mathrm{Bin}(200,0.02)", self.color),
                          (r"\mathrm{Poisson}(4)", self.colors[1])])
        key.move_to(ax.c2p(7.2, 0.2))
        plot = VGroup(ax, bb, qq, key)
        row = VGroup(d, plot).arrange(RIGHT, buff=0.55)
        self.place(row)
        with self.narrate(
            "Hold n p equal to λ, send n to infinity and p to zero, and the binomial pmf becomes the "
            "Poisson. "
            "Substitute p equals λ over n into the binomial formula. "
            "The ratio of factorials over n to the k tends to 1, and one minus λ over n to the n minus k "
            "tends to e to the minus λ. "
            "What survives is λ to the k, e to the minus λ, over k factorial. "
            "With n equal to 200 and p equal to 0.02, the bars are already almost on top of Poisson with "
            "mean 4."
        ) as t:
            self.play(d.show(0), run_time=0.8)
            t.wait_until("Substitute")
            self.play(d.show(1), run_time=1.1)
            t.wait_until("The ratio")
            self.play(d.show(2), run_time=1.1)
            t.wait_until("What survives")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("With n equal")
            self.play(Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bb], lag_ratio=0.06),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in qq], lag_ratio=0.06),
                      FadeIn(key), run_time=1.6)

    def exponential(self):
        self.slide("exponential", "Exponential: the memoryless wait",
                   book_section="s-continuous-families")
        dens = kit.formula(r"f(x)=\lambda e^{-\lambda x},\quad x\ge 0")
        moments = kit.formula(r"\mathbb{E}[X]=1/\lambda,\quad \operatorname{Var}(X)=1/\lambda^{2}",
                              color=self.color)
        d = kit.Derivation(
            [
                r"P(X>x)&=e^{-\lambda x}",
                r"P(X>s+t\mid X>s)&=\frac{P(X>s+t)}{P(X>s)}"
                r"=e^{-\lambda t}=P(X>t)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([0, 8, 1], [0, 0.55, 0.1], width=5.0, height=2.8, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8], x_label=r"x")
        curve = kit.density(ax, lambda x: stats.expon.pdf(x, scale=2), color=self.color)
        tag = kit.math_label(r"\lambda=0.5", size=th.SIZE_LABEL, color=self.color).move_to(
            ax.c2p(5.5, 0.35))
        plot = VGroup(ax, curve, tag)
        left = VGroup(dens, moments, d).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Among continuous lifetimes, the exponential is the one with no memory. "
            "Its density is λ e to the minus λ x for x at least 0, with mean 1 over λ. "
            "The survival function is e to the minus λ x. "
            "Conditioning on having already waited s leaves the same survival for the remaining wait t. "
            "A component with this law is as likely to fail in the next minute whether it is brand new or "
            "has run for a year."
        ) as t:
            self.play(Write(dens), Create(ax), FadeIn(curve), FadeIn(tag), run_time=1.3)
            t.wait_until("Its density")
            self.play(Write(moments), run_time=0.9)
            t.wait_until("The survival")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Conditioning")
            self.play(d.show(1), run_time=1.2)

    def gamma_beta(self):
        self.slide("gamma-beta", "Gamma as a sum; beta on the unit interval",
                   book_section="s-continuous-families")
        gam = kit.callout(
            "result",
            VGroup(
                kit.prose(r"Sum of $\alpha$ i.i.d.\ Exponential($\lambda$):", size=th.SIZE_SMALL,
                          width=5.4),
                kit.formula(r"M(t)=\bigl(\tfrac{\lambda}{\lambda-t}\bigr)^{\alpha}",
                            size=th.SIZE_MATH_SMALL),
                kit.formula(r"\Rightarrow\ \mathrm{Gamma}(\alpha,\lambda)",
                            size=th.SIZE_MATH_SMALL, color=self.color),
                kit.formula(r"\mathbb{E}=\alpha/\lambda,\ \operatorname{Var}=\alpha/\lambda^{2}",
                            size=th.SIZE_MATH_SMALL),
            ).arrange(DOWN, buff=0.22, aligned_edge=LEFT),
            self.tier, title="Gamma", width=6.0,
        )
        beta = kit.callout(
            "result",
            VGroup(
                kit.formula(r"f(x)=\dfrac{x^{\alpha-1}(1-x)^{\beta-1}}{B(\alpha,\beta)}",
                            size=th.SIZE_MATH_SMALL),
                kit.formula(r"\mathbb{E}[X]=\dfrac{\alpha}{\alpha+\beta}",
                            size=th.SIZE_MATH_SMALL, color=self.color),
                kit.prose(r"$\alpha=\beta=1$ recovers Uniform(0,1).", size=th.SIZE_SMALL,
                          color=th.INK_3, width=5.2),
            ).arrange(DOWN, buff=0.22, aligned_edge=LEFT),
            self.tier, title="Beta on (0, 1)", width=6.0,
        )
        uni = kit.callout(
            "result",
            VGroup(
                kit.formula(r"f(x)=\dfrac{1}{b-a}\ \text{on }[a,b]", size=th.SIZE_MATH_SMALL),
                kit.formula(r"\mathbb{E}[X]=\dfrac{a+b}{2},\quad "
                            r"\operatorname{Var}(X)=\dfrac{(b-a)^{2}}{12}",
                            size=th.SIZE_MATH_SMALL, color=self.color),
            ).arrange(DOWN, buff=0.2, aligned_edge=LEFT),
            self.tier, title="Uniform on [a, b]", width=12.2,
        )
        row = VGroup(gam, beta).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        col = VGroup(row, uni).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "The moment generating function of one exponential is λ over λ minus t. "
            "Multiply α independent copies, and you get the MGF of a gamma. "
            "So a gamma is the waiting time to the α-th rare event, with mean α over λ. "
            "On the unit interval, the beta family uses the beta function to normalise. "
            "Its mean is α over α plus β. "
            "Setting both shape parameters to 1 recovers the uniform on 0 to 1. "
            "A uniform spread over an interval from a to b has density 1 over b minus a, mean a plus b over 2, "
            "and variance the square of b minus a, over 12."
        ) as t:
            t.wait_until("The moment")
            self.play(FadeIn(gam), run_time=1.1)
            t.wait_until("On the unit")
            self.play(FadeIn(beta), run_time=1.1)
            t.wait_until("A uniform spread")
            self.play(FadeIn(uni), run_time=0.9)

    def normal_sums(self):
        self.slide("normal-sums", "Independent normals add to a normal",
                   book_section="s-how-the-families-relate")
        d = kit.Derivation(
            [
                r"X\sim N(\mu_{1},\sigma_{1}^{2}),\ Y\sim N(\mu_{2},\sigma_{2}^{2})\ \text{independent}",
                r"M_{aX+bY}(t)&=M_{X}(at)\,M_{Y}(bt)",
                r"&=\exp\!\bigl\{(a\mu_{1}+b\mu_{2})t"
                r"+(a^{2}\sigma_{1}^{2}+b^{2}\sigma_{2}^{2})t^{2}/2\bigr\}",
                r"aX+bY&\sim N(a\mu_{1}+b\mu_{2},\ a^{2}\sigma_{1}^{2}+b^{2}\sigma_{2}^{2})",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        warn = kit.callout(
            "warning",
            r"If $X$ and $Y$ are only dependent normals, the product fails. The sum is normal only when "
            r"the pair is jointly normal — a distinction the next chapter makes precise.",
            self.tier, width=12.2, size=th.SIZE_SMALL,
        )
        col = VGroup(d, warn).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Independence lets the moment generating function of a linear combination factor into a "
            "product. "
            "That product is again the MGF of a normal, so independent normals stay inside the normal "
            "family under addition. "
            "If the variables are dependent, that factoring step fails. "
            "The sum is normal only in the special case that the pair is jointly normal, a distinction "
            "the next chapter makes precise."
        ) as t:
            self.play(d.show(0), run_time=0.8)
            t.wait_until("Independence lets")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("That product")
            self.play(d.show(2), d.show(3), run_time=1.4)
            t.wait_until("If the variables")
            self.play(FadeIn(warn), run_time=0.8)

    def how_relate(self):
        self.slide("how-relate", "How the families relate",
                   book_section="s-how-the-families-relate")
        items = kit.bullets(
            [
                r"Binomial $\to$ Poisson: limit with $np=\lambda$ fixed.",
                r"Independent normals: sum stays normal (MGF product).",
                r"Chi-square with $k$ degrees of freedom is Gamma($k/2$, rate $1/2$).",
                r"Beta$(1,1)$ is Uniform$(0,1)$.",
                r"Geometric is the discrete analogue of exponential: both are memoryless.",
            ],
            width=12.2, size=th.SIZE_SMALL,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five links stitch the catalogue together. "
            "Binomial to Poisson by the limit we derived. "
            "Independent normals add to a normal. "
            "Chi-square with k degrees of freedom is exactly a gamma with shape k over 2 and rate "
            "one half. "
            "Beta with both shapes 1 is uniform on the unit interval. "
            "And the geometric is the discrete memoryless twin of the exponential."
        ) as t:
            cues = ["Binomial to Poisson", "Independent normals", "Chi-square with",
                    "Beta with both", "And the geometric"]
            for i, cue in enumerate(cues):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.12), run_time=0.55)

    def assumptions(self):
        self.slide("assumptions", "When the assumptions fail",
                   book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"Without-replacement sampling with $n/N$ not small: use hypergeometric, not binomial.",
                r"Poisson needs large $n$, small $p$, moderate $np$; clustering causes overdispersion.",
                r"Exponential needs a constant hazard. Wear-out needs something like Weibull.",
                r"A sum of correlated normals is normal only under joint normality.",
            ],
            width=12.2, size=th.SIZE_SMALL, marker_color=th.BAD, buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Each model has a breaking point. "
            "Sampling without replacement from a population where n is a non-negligible fraction of N "
            "breaks the binomial; reach for the hypergeometric. "
            "The Poisson limit needs n large and p small with n p moderate, and real event streams that "
            "cluster inflate the variance above λ. "
            "Exponential and gamma need a constant hazard rate; a component that wears out needs a "
            "different family. "
            "And a sum of merely correlated normals is normal only when the variables are jointly "
            "multivariate normal."
        ) as t:
            for i, cue in enumerate(["Sampling without", "The Poisson limit", "Exponential and gamma",
                                     "And a sum"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.12), run_time=0.55)

    def worked(self):
        self.slide("worked", "Two numerical checks", book_section="s-a-worked-example")
        left = kit.callout(
            "example",
            VGroup(
                kit.prose(r"$\mathrm{Bin}(200,0.02)$ vs $\mathrm{Poisson}(4)$, at $k=3$:",
                          size=th.SIZE_SMALL, width=5.6),
                kit.formula(r"0.1963\ \approx\ 0.1954", size=th.SIZE_MATH_SMALL, color=self.color),
            ).arrange(DOWN, buff=0.3, aligned_edge=LEFT),
            self.tier, title="Poisson approximates binomial", width=6.0,
        )
        right = kit.callout(
            "example",
            VGroup(
                kit.prose(r"Exponential($\lambda=0.5$), $s=2$, $t=1.5$:",
                          size=th.SIZE_SMALL, width=5.6),
                kit.formula(r"P(X>s+t\mid X>s)=P(X>t)=0.4724",
                            size=th.SIZE_MATH_SMALL, color=self.color),
            ).arrange(DOWN, buff=0.3, aligned_edge=LEFT),
            self.tier, title="Memorylessness", width=6.0,
        )
        row = VGroup(left, right).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Two numerical checks close the lecture. "
            "For a binomial with n 200 and p 0.02, the chance of exactly 3 equals about 0.1963. "
            "The Poisson with mean 4 gives 0.1954: nearly identical. "
            "For an exponential with rate 0.5, the conditional survival past 2 plus 1.5 equals the "
            "unconditional survival past 1.5, both 0.4724. "
            "Memorylessness is not a slogan; it is an equality of probabilities."
        ) as t:
            t.wait_until("For a binomial")
            self.play(FadeIn(left), run_time=1.0)
            t.wait_until("For an exponential")
            self.play(FadeIn(right), run_time=1.0)
