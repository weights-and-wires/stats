"""Chapter 10, undergrad tier: joint densities, covariance, functions of several RVs.

Teaches from content/chapters/10-several-variables-at-once/undergrad.md.
Numbers (checked with scipy / algebra):

- Running example f(x,y)=2 on 0 < x < y < 1: integrates to 1;
  f_X(x)=2(1-x), f_Y(y)=2y; E[X]=1/3, E[Y]=2/3;
  E[Y|X=x]=(1+x)/2; E[E[Y|X]]=(1+1/3)/2=2/3.
- Law of total variance on the same example: Var(Y)=1/18;
  E[Var(Y|X)]=1/24, Var(E[Y|X])=1/72, and 1/24+1/72=1/18.
- Cov(X, X²)=0 for X ~ N(0,1) (odd moment), yet dependent.
- Min of two i.i.d. Exp(1): Z ~ Exp(2), E[Z]=0.5; P(Z>1)=e^{-2}≈0.1353.
- Simulated mean of min ≈ 0.50 (200_000 samples, seed 42).
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Several variables at once, continuously. What happens when the quantities you care "
                "about are tangled together?"
            )
        )
        self.beyond_tables()
        self.joint_triangle()
        self.marginals()
        self.conditional()
        self.total_expectation()
        self.total_variance()
        self.independence_support()
        self.covariance()
        self.functions()
        self.order_stats()
        self.assumptions()
        self.worked()
        self.closing_slide(
            [
                r"Joint density; marginals by integrating out; conditionals by rescaling a slice.",
                r"Independence needs a rectangular support and a factorising density.",
                r"$\operatorname{Cov}$ captures linear dependence; $\operatorname{Var}(X+Y)$ picks it up.",
                r"Order statistics and MGFs recover laws of functions of several variables.",
            ],
            narration=(
                "Here is what to keep. A joint density generalises the school table; integrate out for "
                "marginals, and rescale a slice for conditionals. "
                "Independence needs a rectangular support and a density that factors. "
                "Covariance measures only the linear part of a relationship, and the variance of a sum "
                "picks it up. "
                "Cdf methods, Jacobians, and MGFs recover the law of a function of several variables. "
                "The next chapter is Sampling distributions."
            ),
            stepping_up=(
                "The postgraduate lecture proves product measures and Fubini, develops the multivariate "
                "normal, and shows why x̄ and S² are independent for normal samples."
            ),
            book_section="s-stepping-up",
        )

    def beyond_tables(self):
        self.slide("beyond-tables", "Beyond a two-by-two table",
                   book_section="s-what-you-already-know")
        note = kit.callout(
            "note",
            r"School handled two binary variables as a table. Continuous pairs need a joint density: "
            r"probability lives on regions, not cells.",
            self.tier, width=12.2, size=th.SIZE_SMALL,
        )
        tools = kit.bullets(
            [
                r"Linearity of expectation, with no assumption on dependence.",
                r"Independence: $\operatorname{Var}(X+Y)=\operatorname{Var}(X)+\operatorname{Var}(Y)$.",
                r"An MGF, when it exists, determines a distribution uniquely.",
            ],
            width=12.0, size=th.SIZE_SMALL,
        )
        col = VGroup(note, tools).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The school lecture handled two variables that each took two values, small enough to write "
            "as a table. "
            "Real pairs rarely cooperate that way: one or both are continuous, and a table with "
            "infinitely many rows is not a table any more. "
            "This lecture rebuilds joint, marginal, and conditional distributions for that general case, "
            "and adds the tool for finding the distribution of a function of several variables."
        ) as t:
            self.play(FadeIn(note), run_time=1.0)
            t.wait_until("This lecture rebuilds")
            for row in tools:
                self.play(FadeIn(row, shift=RIGHT * 0.1), run_time=0.5)

    def joint_triangle(self):
        self.slide("joint-triangle", "A joint density on a triangle",
                   book_section="s-joint-and-marginal-distributions")
        form = kit.formula(r"f(x,y)=2\quad\text{for }0<x<y<1,\quad\text{and }0\text{ elsewhere}")
        ax = kit.axes([0, 1.15, 0.25], [0, 1.15, 0.25], width=4.8, height=4.0,
                      x_numbers=[0, 0.5, 1], y_numbers=[0, 0.5, 1], decimals=1)
        # Region 0 < x < y < 1: above the diagonal, under y = 1.
        tri = Polygon(ax.c2p(0, 0), ax.c2p(0, 1), ax.c2p(1, 1),
                      fill_color=self.color, fill_opacity=0.3, stroke_color=self.color,
                      stroke_width=2.5)
        diag = DashedLine(ax.c2p(0, 0), ax.c2p(1, 1), color=th.INK_4, stroke_width=2)
        xlab = kit.math_label("x", size=th.SIZE_LABEL).next_to(ax.x_axis.get_right(), RIGHT, 0.12)
        ylab = kit.math_label("y", size=th.SIZE_LABEL).next_to(ax.y_axis.get_top(), UP, 0.08)
        tag = kit.math_label(r"f=2", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(0.25, 0.7))
        plot = VGroup(ax, tri, diag, xlab, ylab, tag)
        check = kit.formula(r"\int_{0}^{1}\int_{x}^{1}2\,dy\,dx=\int_{0}^{1}2(1-x)\,dx=1",
                            size=th.SIZE_MATH_SMALL)
        left = VGroup(form, check).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.55)
        self.place(row)
        with self.narrate(
            "A joint density assigns probability to regions in the plane. "
            "The running example of this lecture is f of x y equal to 2 on the triangle where 0 is less "
            "than x is less than y is less than 1. "
            "It integrates to 1: integrate y from x to 1, then x from 0 to 1. "
            "The shaded region is that triangle, above the diagonal."
        ) as t:
            self.play(Write(form), run_time=1.1)
            t.wait_until("The running example")
            self.play(Create(ax), FadeIn(xlab), FadeIn(ylab), run_time=0.8)
            self.play(FadeIn(tri), Create(diag), FadeIn(tag), run_time=1.0)
            t.wait_until("It integrates")
            self.play(Write(check), run_time=1.2)

    def marginals(self):
        self.slide("marginals", "Integrate out to recover the marginals",
                   book_section="s-joint-and-marginal-distributions")
        d = kit.Derivation(
            [
                r"f_{X}(x)&=\int_{x}^{1}2\,dy=2(1-x),\quad 0<x<1",
                r"f_{Y}(y)&=\int_{0}^{y}2\,dx=2y,\quad 0<y<1",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([0, 1.1, 0.25], [0, 2.2, 0.5], width=5.2, height=3.2,
                      x_numbers=[0, 0.5, 1], decimals=1)
        fx = kit.density(ax, lambda x: 2 * (1 - x) if 0 <= x <= 1 else 0, color=self.color,
                         x_range=[0, 1])
        fy = kit.density(ax, lambda y: 2 * y if 0 <= y <= 1 else 0, color=self.colors[1],
                         x_range=[0, 1], fill_opacity=0)
        key = kit.legend([(r"f_X(x)=2(1-x)", self.color), (r"f_Y(y)=2y", self.colors[1])])
        key.next_to(ax, UP, buff=0.12).align_to(ax, RIGHT)
        plot = VGroup(ax, fx, fy, key)
        row = VGroup(d, plot).arrange(RIGHT, buff=0.55)
        self.place(row)
        with self.narrate(
            "The marginal density of X recovers what X would look like on its own, by integrating Y out. "
            "Here that integral is 2 times 1 minus x, for x between 0 and 1. "
            "The marginal of Y is 2 y. "
            "These are skewed in opposite directions: X tends to be smaller, Y tends to be larger, "
            "because Y must sit above X in the triangle."
        ) as t:
            self.play(d.show(0), Create(ax), FadeIn(fx), FadeIn(key[0]), run_time=1.3)
            t.wait_until("The marginal of Y")
            self.play(d.show(1), Create(fy.curve), FadeIn(key[1]), run_time=1.2)

    def conditional(self):
        self.slide("conditional", "A slice of the joint, rescaled",
                   book_section="s-conditional-distributions-and-conditional-expectation")
        d = kit.Derivation(
            [
                r"f_{Y\mid X}(y\mid x)&=\frac{f(x,y)}{f_{X}(x)}=\frac{2}{2(1-x)}=\frac{1}{1-x},"
                r"\quad x<y<1",
                r"\mathbb{E}[Y\mid X=x]&=\frac{1+x}{2}\quad\text{(midpoint of }(x,1))",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(
            r"Once $X=x$ is known, $Y$ is uniform on $(x,1)$.",
            size=th.SIZE_SMALL, color=self.color, width=12.0,
        )
        col = VGroup(d, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The conditional density of Y given X equals x rescales a slice of the joint so it integrates "
            "to 1 on its own. "
            "Divide 2 by 2 times 1 minus x, and you get 1 over 1 minus x, for y between x and 1. "
            "That is a uniform density on the interval from x to 1. "
            "Its mean, the conditional expectation, is the midpoint: 1 plus x, over 2."
        ) as t:
            self.play(d.show(0), run_time=1.3)
            t.wait_until("That is a uniform")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("Its mean")
            self.play(d.show(1), run_time=1.0)

    def total_expectation(self):
        self.slide("total-expectation", "Law of total expectation",
                   book_section="s-conditional-distributions-and-conditional-expectation")
        law = kit.formula(r"\mathbb{E}[Y]=\mathbb{E}\bigl[\mathbb{E}[Y\mid X]\bigr]")
        d = kit.Derivation(
            [
                r"\mathbb{E}[X]&=\int_{0}^{1}x\cdot 2(1-x)\,dx=\tfrac13",
                r"\mathbb{E}[Y]&=\mathbb{E}\bigl[(1+X)/2\bigr]=(1+\tfrac13)/2=\tfrac23",
                r"\text{Check: }\int_{0}^{1}y\cdot 2y\,dy=\tfrac23",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        col = VGroup(law, d).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Averaging the conditional mean over the distribution of X recovers the ordinary mean of Y: "
            "the law of total expectation. "
            "Here the mean of X is 1 over 3. "
            "So the mean of Y is 1 plus 1 over 3, all over 2, which is 2 over 3. "
            "Checking directly against the marginal of Y gives the same 2 over 3. "
            "Two routes, one joint distribution."
        ) as t:
            self.play(Write(law), run_time=1.0)
            t.wait_until("Here the mean")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("So the mean of Y")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Checking directly")
            self.play(d.show(2), run_time=0.9)

    def total_variance(self):
        self.slide("total-variance", "The same split for the variance",
                   book_section="s-conditional-distributions-and-conditional-expectation")
        law = kit.formula(
            r"\operatorname{Var}(Y)=\mathbb{E}[\operatorname{Var}(Y\mid X)]+\operatorname{Var}(\mathbb{E}[Y\mid X])"
        )
        d = kit.Derivation(
            [
                r"\operatorname{Var}(Y\mid X=x)&=\frac{(1-x)^{2}}{12}",
                r"\mathbb{E}[\operatorname{Var}(Y\mid X)]&=\tfrac{1}{24},\quad "
                r"\operatorname{Var}(\mathbb{E}[Y\mid X])=\tfrac{1}{72}",
                r"\tfrac{1}{24}+\tfrac{1}{72}&=\tfrac{1}{18}=\operatorname{Var}(Y)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(
            r"The chapter states this identity without deriving it. On the triangle, both routes agree.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(law, d, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "There is a parallel identity for variance, the law of total variance. "
            "The variance of Y equals the average of the conditional variance, plus the variance of the "
            "conditional mean. "
            "On the triangle, Y given X equals x is uniform on x to 1, so its variance is the square of "
            "1 minus x, over 12. "
            "Average that over X and you get 1 over 24. "
            "The conditional mean is one plus X, all over 2, and its variance is 1 over 72. "
            "Add them: 1 over 18, which is also the variance read from the marginal of Y."
        ) as t:
            self.play(Write(law), run_time=1.2)
            t.wait_until("On the triangle")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Average that")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Add them")
            self.play(d.show(2), FadeIn(note), run_time=1.0)

    def independence_support(self):
        self.slide("independence-support", "Independence needs a rectangular support",
                   book_section="s-independence-and-covariance")
        test = kit.formula(
            r"X\text{ and }Y\text{ are independent}\iff f(x,y)=f_{X}(x)\,f_{Y}(y)"
            r"\ \text{for every }(x,y)"
        )
        warn = kit.callout(
            "warning",
            r"The triangle $0<x<y<1$ is not a rectangle: once $x$ is fixed, $y$ is restricted to $(x,1)$. "
            r"No algebraic rearrangement of $f=2$ can undo that. Check the support first.",
            self.tier, width=12.2, size=th.SIZE_SMALL,
        )
        # Side by side: triangle vs rectangle
        ax1 = kit.axes([0, 1.1, 0.5], [0, 1.1, 0.5], width=3.6, height=3.0,
                       x_numbers=[0, 1], y_numbers=[0, 1])
        tri = Polygon(ax1.c2p(0, 0), ax1.c2p(0, 1), ax1.c2p(1, 1),
                      fill_color=th.BAD, fill_opacity=0.3, stroke_color=th.BAD, stroke_width=2)
        t1 = kit.label("not a rectangle", size=th.SIZE_LABEL, color=th.BAD).next_to(ax1, DOWN, 0.2)
        ax2 = kit.axes([0, 1.1, 0.5], [0, 1.1, 0.5], width=3.6, height=3.0,
                       x_numbers=[0, 1], y_numbers=[0, 1])
        rect = Polygon(ax2.c2p(0, 0), ax2.c2p(0, 1), ax2.c2p(1, 1), ax2.c2p(1, 0),
                       fill_color=self.color, fill_opacity=0.25, stroke_color=self.color,
                       stroke_width=2)
        t2 = kit.label("rectangle: OK", size=th.SIZE_LABEL, color=self.color).next_to(ax2, DOWN, 0.2)
        plots = VGroup(VGroup(ax1, tri, t1), VGroup(ax2, rect, t2)).arrange(RIGHT, buff=0.8)
        col = VGroup(test, warn, plots).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "X and Y are independent when the joint density factors into the product of the marginals "
            "for every pair. "
            "That factorisation forces the support to be a rectangle. "
            "The running example fails immediately: its support is a triangle, so Y's range depends on "
            "X. "
            "Checking the support first saves you from a wasted integral."
        ) as t:
            self.play(Write(test), run_time=1.1)
            t.wait_until("That factorisation")
            self.play(FadeIn(warn), run_time=0.8)
            t.wait_until("The running example")
            self.play(Create(ax1), FadeIn(tri), FadeIn(t1), Create(ax2), FadeIn(rect), FadeIn(t2),
                      run_time=1.4)

    def covariance(self):
        self.slide("covariance", "Covariance measures linear dependence only",
                   book_section="s-independence-and-covariance")
        d = kit.Derivation(
            [
                r"\operatorname{Cov}(X,Y)&=\mathbb{E}[XY]-\mathbb{E}[X]\mathbb{E}[Y]",
                r"\text{independence}&\Rightarrow\operatorname{Cov}(X,Y)=0",
                r"\operatorname{Var}(X+Y)&=\operatorname{Var}(X)+\operatorname{Var}(Y)+2\operatorname{Cov}(X,Y)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        counter = kit.callout(
            "warning",
            r"Counterexample: $X\sim N(0,1)$, $Y=X^{2}$. Then $\operatorname{Cov}(X,Y)=\mathbb{E}[X^{3}]=0$ "
            r"by symmetry, yet $Y$ is a deterministic function of $X$.",
            self.tier, width=12.2, size=th.SIZE_SMALL,
        )
        col = VGroup(d, counter).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Under independence, the double integral for the expectation of X Y splits, so that "
            "expectation equals the product of the means. "
            "Subtracting the product defines the covariance. "
            "Independence forces covariance to zero, but the reverse is false. "
            "A standard normal X and Y equal to X squared have covariance zero by symmetry, yet Y is "
            "determined by X. "
            "Covariance measures only the linear part of a relationship, and the variance of a sum "
            "picks it up."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Independence forces")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("A standard normal")
            self.play(FadeIn(counter), run_time=0.9)
            t.wait_until("Covariance measures")
            self.play(d.show(2), run_time=1.0)

    def functions(self):
        self.slide("functions", "Three routes to the law of a function",
                   book_section="s-functions-of-several-random-variables")
        cards = VGroup(
            kit.callout("result",
                        r"Cdf method: $F_{Z}(z)=P(g(X,Y)\le z)$, then differentiate.",
                        self.tier, title="Cdf", width=12.0, size=th.SIZE_SMALL),
            kit.callout("result",
                        r"Change of variables: $f_{U,V}(u,v)=f_{X,Y}(x,y)\,|J|$ for a one-to-one map.",
                        self.tier, title="Jacobian", width=12.0, size=th.SIZE_SMALL),
            kit.callout("result",
                        r"MGF: if independent, $M_{X+Y}=M_{X}M_{Y}$. "
                        r"Poisson$(\lambda_{1})+$Poisson$(\lambda_{2})=$Poisson$(\lambda_{1}+\lambda_{2})$.",
                        self.tier, title="MGF of a sum", width=12.0, size=th.SIZE_SMALL),
        ).arrange(DOWN, buff=0.35)
        self.place(cards, "top")
        with self.narrate(
            "A function of several random variables is itself a random variable, and three techniques "
            "recover its distribution. "
            "The cdf method integrates the joint over the region where g is at most z, then "
            "differentiates. "
            "The change-of-variables formula multiplies by the absolute Jacobian of a one-to-one map. "
            "And for a sum of independent variables, the MGF multiplies: the sum of two independent "
            "Poissons is Poisson with the summed means."
        ) as t:
            for i, cue in enumerate(["The cdf method", "The change-of-variables",
                                     "And for a sum"]):
                t.wait_until(cue)
                self.play(FadeIn(cards[i], shift=UP * 0.08), run_time=0.7)

    def order_stats(self):
        self.slide("order-stats", "Order statistics: max and min",
                   book_section="s-order-statistics")
        d = kit.Derivation(
            [
                r"F_{X_{(n)}}(x)&=F(x)^{n}",
                r"f_{X_{(n)}}(x)&=n F(x)^{n-1}f(x)",
                r"f_{X_{(1)}}(x)&=n\bigl[1-F(x)\bigr]^{n-1}f(x)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(
            r"The maximum is at most $x$ exactly when every $X_{i}$ is. Independence turns that into a "
            r"product.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(d, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Given an independent sample from a continuous distribution, sort the values to get the "
            "order statistics. "
            "The maximum is at most x exactly when every observation is, so the cdf is F of x to the n. "
            "Differentiate: the density is n times F to the n minus 1, times f. "
            "The minimum has the twin formula with one minus F."
        ) as t:
            self.play(d.show(0), FadeIn(note), run_time=1.2)
            t.wait_until("Differentiate")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The minimum")
            self.play(d.show(2), run_time=1.0)

    def assumptions(self):
        self.slide("assumptions", "When the assumptions fail",
                   book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"Dependent observations: order-statistic formulas that use $F^{n}$ no longer apply.",
                r"Non-rectangular support: independence is ruled out before you compute.",
                r"A map that is not one-to-one, such as $Z=X^{2}$, needs the region split first.",
                r"No MGF (Cauchy): the MGF method offers nothing.",
                r"Zero covariance never licenses an independence claim.",
            ],
            width=12.2, size=th.SIZE_SMALL, marker_color=th.BAD, buff=0.28,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five places the assumptions bite. "
            "Dependent observations break the power formulas for maxima and minima. "
            "A non-rectangular support rules out independence before you compute. "
            "A transformation that is not one to one needs the region split first. "
            "Distributions with no moment generating function, such as the Cauchy, cannot use the MGF "
            "route. "
            "And a zero covariance never licenses an independence claim."
        ) as t:
            for i, cue in enumerate(["Dependent observations", "A non-rectangular",
                                     "A transformation", "Distributions with no",
                                     "And a zero"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.12), run_time=0.5)

    def worked(self):
        self.slide("worked", "Machine lifetime: the first component to fail",
                   book_section="s-a-worked-example")
        setup = kit.prose(
            r"Independent $X,Y\sim\mathrm{Exponential}(\lambda=1)$. Machine lifetime $Z=\min(X,Y)$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.0,
        )
        d = kit.Derivation(
            [
                r"P(Z>z)&=P(X>z)P(Y>z)=e^{-z}e^{-z}=e^{-2z}",
                r"Z&\sim\mathrm{Exponential}(\lambda=2),\quad\mathbb{E}[Z]=\tfrac12",
                r"P(Z>1)&=e^{-2}\approx 0.1353",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([0, 4, 1], [0, 2.2, 0.5], width=5.0, height=2.8, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4], x_label=r"z")
        zcurve = kit.density(ax, lambda z: stats.expon.pdf(z, scale=0.5), color=self.color)
        shade = kit.tail(ax, zcurve.curve, 1, 4, color=th.BAD, opacity=0.4)
        tag = kit.math_label(r"0.135", size=th.SIZE_LABEL, color=th.BAD).move_to(ax.c2p(2.2, 0.55))
        plot = VGroup(ax, zcurve, shade, tag)
        left = VGroup(setup, d).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Two components have independent exponential lifetimes with rate 1. "
            "The machine fails when the first component does, so its lifetime is the minimum. "
            "The chance that both survive past z is e to the minus z, squared, which is e to the minus "
            "2 z. "
            "So the minimum is exponential with rate 2, and its mean is one half. "
            "The chance it lasts more than a year is about 0.135. "
            "A simulation of two hundred thousand pairs lands on the same mean, one half."
        ) as t:
            self.play(FadeIn(setup), run_time=0.7)
            t.wait_until("The chance that both")
            self.play(d.show(0), run_time=1.1)
            t.wait_until("So the minimum")
            self.play(d.show(1), Create(ax), FadeIn(zcurve), run_time=1.2)
            t.wait_until("The chance it lasts")
            self.play(d.show(2), FadeIn(shade), FadeIn(tag), run_time=1.0)
