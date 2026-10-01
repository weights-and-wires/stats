"""Chapter 1, postgraduate tier: statistical models, identifiability, exchangeability.

Teaches from content/chapters/01-what-statistics-answers/postgrad.md.

The tier has no worked numbers. The illustrations are computed here:

- Mixture: 0.5 N(-1, 1) + 0.5 N(2, 1) and 0.5 N(2, 1) + 0.5 N(-1, 1) are the
  same density at every x (checked to 1e-15).
- De Finetti picture: theta ~ Beta(2, 2), then 500 i.i.d. Bernoulli(theta)
  draws (seed 1202). Running frequencies settle on their own theta; over
  3000 sequences the correlation between theta and the final frequency is
  0.996, and their histogram matches the Beta(2, 2) density.
- Horvitz-Thompson: ten fixed units with y = 3, 5, 8, 2, 12, 7, 4, 9, 6, 10
  (T = 66) and Poisson sampling with pi = 0.3, 0.4, 0.6, 0.2, 0.8, 0.5, 0.3,
  0.7, 0.4, 0.7 (seed 1203). Over 6,000 designs the estimates average 66.1
  with sd 19.4 (exact sd 19.3).
- Misspecification: P = Gamma(2, scale 1.5), mean 3, variance 4.5, entropy
  1.983; the model N(theta, 1) has KL(P || P_theta) = 1.186 + (3 - theta)^2/2,
  minimised at theta* = 3.
- The trend series for the exchangeability condition is 0.08 t plus N(0, 0.5)
  noise, t = 1..30 (seed 1204); a shuffle (seed 1205) destroys the trend.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "What statistics answers, as measure theory. What can you learn about a whole population from a "
                "handful of it?"
            )
        )
        self.statistical_model()
        self.product_measure()
        self.model_kinds()
        self.identifiability()
        self.mixture()
        self.exchangeability()
        self.de_finetti()
        self.design_based()
        self.two_views()
        self.misspecification()
        self.conditions()
        self.closing_slide(
            [
                r"A model is $\mathcal{P} = \{P_\theta : \theta \in \Theta\}$; i.i.d. is $P_\theta = F_\theta^{\otimes n}$.",
                r"Identifiability, $\theta \mapsto P_\theta$ injective, comes before every other question.",
                r"De Finetti: exchangeability of an infinite sequence means i.i.d. given a mixing $\theta$.",
                r"Design-based inference rests on randomisation; model-based on the model.",
            ],
            narration=(
                "Here is what to keep. A statistical model is a family of probability measures, and the i.i.d. "
                "assumption is a product measure. "
                "Identifiability comes first: if two parameter values give the same law, no data can separate them. "
                "De Finetti's theorem says that an infinite exchangeable binary sequence is i.i.d. given a "
                "mixing parameter, so the i.i.d. model with a prior follows from a symmetry. "
                "And a finite population can be read two ways: design-based, licensed by your randomisation, or "
                "model-based, licensed by the model. "
                "The next chapter turns to the practical side: which few numbers are worth keeping from a sample."
            ),
            stepping_up=(
                r"The research lecture asks what inference means when the sample is not a probability sample at "
                r"all, and why a huge biased dataset can be worth less than a small careful one."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def statistical_model(self):
        self.slide("statistical-model", "A model is a family of measures", book_section="s-the-statistical-model")
        f = kit.formula(r"\mathcal{P} = \{P_\theta : \theta \in \Theta\}")
        where = kit.prose(r"on a measurable space $(\mathcal{X}, \mathcal{A})$ where the data live.",
                          size=th.SIZE_SMALL, color=th.INK_3, width=None)
        line = NumberLine(x_range=[-2, 2, 1], length=3.6, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False)
        theta_name = kit.math_label(r"\Theta", size=th.SIZE_BODY, color=th.INK_2).next_to(line, LEFT, buff=0.25)
        ax = kit.axes([-5, 5, 1], [0, 0.45, 0.1], width=6.2, height=2.6, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4])
        arrow = Arrow(LEFT, RIGHT, buff=0, color=th.INK_4, stroke_width=3)
        maps = kit.math_label(r"\theta \mapsto P_\theta", size=th.SIZE_LABEL, color=th.INK_3)
        pic = VGroup(VGroup(theta_name, line), VGroup(arrow, maps), ax).arrange(RIGHT, buff=0.5)
        maps.next_to(arrow, UP, buff=0.1)
        words = kit.prose(r"The data $X$ has some law in $\mathcal{P}$. Inference: say which.", size=th.SIZE_SMALL,
                          color=self.color, width=None)
        col = VGroup(VGroup(f, where).arrange(DOWN, buff=0.25), pic, words).arrange(DOWN, buff=0.6)
        self.place(col)
        theta = ValueTracker(-1.2)
        dot = always_redraw(lambda: Dot(line.n2p(theta.get_value()), radius=0.1, color=self.color))
        dot_tag = always_redraw(lambda: kit.math_label(r"\theta", size=th.SIZE_LABEL, color=self.color)
                                .next_to(line.n2p(theta.get_value()), UP, buff=0.2))
        curve = always_redraw(lambda: kit.density(ax, lambda x: stats.norm.pdf(x, theta.get_value() * 1.5, 1),
                                                  color=self.color, fill_opacity=0.15))
        with self.narrate(
            "The undergraduate tier treated the population as a distribution and a parameter as a feature of it. "
            "That picture cannot ask whether an inference problem is well posed at all. "
            "Here is the formal one. "
            "Fix a measurable space in which the data live. "
            "A statistical model is a family of probability measures on it, indexed by a parameter θ in a "
            "parameter space Θ. "
            "Each θ picks out one law. "
            "The data is a random element whose law is some member of the family, and inference means saying which."
        ) as t:
            t.wait_until("Fix a measurable")
            self.play(FadeIn(where), run_time=0.7)
            t.wait_until("A statistical model is")
            self.play(Write(f), run_time=1.2)
            self.play(Create(line), FadeIn(theta_name), Create(ax), GrowArrow(arrow), FadeIn(maps), run_time=1.0)
            t.wait_until("Each θ picks")
            self.add(dot, dot_tag, curve)
            self.play(theta.animate.set_value(1.3), run_time=2.4, rate_func=there_and_back_with_pause)
            self.play(theta.animate.set_value(0.8), run_time=1.0)
            t.wait_until("The data is a random")
            self.play(FadeIn(words), run_time=0.8)

    def product_measure(self):
        self.slide("product-measure", "Independence is a product measure", book_section="s-the-statistical-model")
        f = kit.formula(r"\mathcal{X} = \mathbb{R}^n, \qquad P_\theta = F_\theta^{\otimes n}")
        lo, hi, k = 0.0, 8.0, 34
        size = 3.6
        cell = size / k
        heat = VGroup()
        g = lambda x: stats.gamma.pdf(x, 2, scale=1.0)
        peak = g(1.0) ** 2
        for i in range(k):
            for j in range(k):
                x1 = lo + (i + 0.5) * (hi - lo) / k
                x2 = lo + (j + 0.5) * (hi - lo) / k
                v = g(x1) * g(x2) / peak
                heat.add(Square(side_length=cell, stroke_width=0, fill_color=self.color,
                                fill_opacity=0.9 * v).move_to([i * cell, j * cell, 0]))
        frame = Square(side_length=size, stroke_color=th.INK_3, stroke_width=2).move_to(heat)
        top_ax = kit.axes([lo, hi, 2], [0, 0.4, 0.1], width=size, height=0.9, show_y_axis=False)
        top = kit.density(top_ax, g, color=self.colors[1], fill_opacity=0.15, stroke=3)
        side_ax = kit.axes([lo, hi, 2], [0, 0.4, 0.1], width=size, height=0.9, show_y_axis=False)
        side = kit.density(side_ax, g, color=self.colors[1], fill_opacity=0.15, stroke=3)
        side_g = VGroup(side_ax, side).rotate(PI / 2).flip(UP)
        top_g = VGroup(top_ax, top)
        top_g.next_to(frame, UP, buff=0.08)
        side_g.next_to(frame, RIGHT, buff=0.08)
        x1 = kit.math_label("x_1", size=th.SIZE_LABEL, color=th.INK_3).next_to(frame, DOWN, buff=0.12)
        x2 = kit.math_label("x_2", size=th.SIZE_LABEL, color=th.INK_3).next_to(frame, LEFT, buff=0.12)
        m1 = kit.math_label(r"F_\theta", size=th.SIZE_LABEL, color=self.colors[1]).next_to(top_g, LEFT, buff=0.15)
        pic = VGroup(heat, frame, top_g, side_g, x1, x2, m1)
        text = VGroup(
            kit.prose(r"For $n = 2$: the joint density is $f_\theta(x_1)\,f_\theta(x_2)$ at every point.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=5.0),
            kit.prose(r"The product structure \textit{is} the independence assumption, stated as a property of "
                      r"the measure.", size=th.SIZE_SMALL, color=self.color, width=5.0),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        right = VGroup(f, text).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        row = VGroup(pic, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "For an i.i.d. sample of size n, the data space is R to the n. "
            "The law of the whole sample is the n-fold product of the one-observation law. "
            "Picture the case n equals 2. "
            "Each coordinate has the same marginal law. "
            "The joint law is their product: its density at every point is the product of the two marginal "
            "densities. "
            "That product structure is the independence assumption, stated as a property of the measure rather "
            "than as a sentence about observations."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("Picture the case")
            self.play(Create(frame), FadeIn(x1), FadeIn(x2), run_time=0.8)
            t.wait_until("Each coordinate")
            self.play(Create(top_ax), FadeIn(top), Create(side_ax), FadeIn(side), FadeIn(m1), run_time=1.2)
            t.wait_until("The joint law")
            self.play(FadeIn(heat, lag_ratio=0.002), FadeIn(text[0]), run_time=1.8)
            t.wait_until("That product structure")
            self.play(FadeIn(text[1]), run_time=0.8)

    def model_kinds(self):
        self.slide("model-kinds", "Parametric, nonparametric, semiparametric", book_section="s-the-statistical-model")
        names = ["Parametric", "Nonparametric", "Semiparametric"]
        descs = [
            r"$\Theta \subseteq \mathbb{R}^k$, $k$ finite. Here: $N(\theta, 1)$.",
            r"$\Theta$ infinite-dimensional: all laws with $\mathbb{E}X^2 < \infty$, say.",
            r"$\theta = (\beta, \eta)$: a finite $\beta$ of interest, a nuisance $\eta$.",
        ]
        shape = lambda x: 0.6 * stats.norm.pdf(x, -0.6, 0.7) + 0.4 * stats.norm.pdf(x, 1.0, 0.9)
        families = [
            [lambda x, m=m: stats.norm.pdf(x, m, 1) for m in (-1.2, 0, 1.2)],
            [lambda x: 0.5 * stats.norm.pdf(x, -1.3, 0.5) + 0.5 * stats.norm.pdf(x, 1.0, 0.8),
             lambda x: stats.gamma.pdf(x + 2.5, 2.5, scale=0.9), lambda x: stats.t.pdf(x, 5)],
            [lambda x, b=b: shape(x - b) for b in (-1.2, 0, 1.2)],
        ]
        panels = VGroup()
        for i in range(3):
            ax = kit.axes([-4, 4, 1], [0, 0.55, 0.1], width=3.6, height=1.6, show_y_axis=False)
            curves = VGroup(*[kit.density(ax, fn, color=c, fill_opacity=0.06, stroke=3)
                              for fn, c in zip(families[i], self.colors)])
            name = kit.label(names[i], size=th.SIZE_LABEL + 2, color=th.INK, weight=SEMIBOLD)
            desc = kit.prose(descs[i], size=th.SIZE_LABEL, color=th.INK_3, width=3.6)
            panel = VGroup(name, VGroup(ax, curves), desc).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
            panel.curves = curves
            panels.add(panel)
        panels.arrange(RIGHT, buff=0.6, aligned_edge=UP)
        est = kit.callout(
            "definition",
            r"An \textbf{estimator} of $g(\theta)$ is a measurable map $\hat\theta : \mathcal{X} \to \mathbb{R}^d$ "
            r"that does not depend on $\theta$. Measurability makes $\hat\theta(X)$ a random variable with a law "
            r"under each $P_\theta$.",
            self.tier, width=12.4, size=th.SIZE_SMALL,
        )
        col = VGroup(panels, est).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Models come in three sizes. "
            "A parametric model has a parameter space inside R to the k, for finite k, such as the normal "
            "location family. "
            "A nonparametric model has an infinite-dimensional parameter, such as every distribution with a "
            "finite second moment. "
            "A semiparametric model splits θ into a finite-dimensional part you care about, here a location, and "
            "an infinite-dimensional nuisance, here the shape. "
            "In every case, an estimator is a measurable map from the data space that does not depend on θ. "
            "Measurability is what makes the estimate a random variable with a law under each P θ, and that law "
            "is what every later claim is about."
        ) as t:
            for i, cue in enumerate(["A parametric model", "A nonparametric model", "A semiparametric model"]):
                t.wait_until(cue)
                p = panels[i]
                self.play(FadeIn(p[0]), Create(p[1][0]), run_time=0.6)
                self.play(LaggedStart(*[FadeIn(c) for c in p.curves], lag_ratio=0.3), FadeIn(p[2]), run_time=1.2)
            t.wait_until("In every case")
            self.play(FadeIn(est, shift=UP * 0.1), run_time=0.9)

    def identifiability(self):
        self.slide("identifiability", "Identifiability comes first", book_section="s-the-statistical-model")
        defn = kit.formula(r"\theta_1 \neq \theta_2 \implies P_{\theta_1} \neq P_{\theta_2}", size=th.SIZE_MATH_SMALL)
        left = Ellipse(width=2.4, height=3.2, color=th.INK_3, stroke_width=2)
        right = Ellipse(width=2.4, height=3.2, color=th.INK_3, stroke_width=2)
        VGroup(left, right).arrange(RIGHT, buff=2.6)
        l_name = kit.math_label(r"\Theta", size=th.SIZE_BODY, color=th.INK_2).next_to(left, UP, buff=0.12)
        r_name = kit.math_label(r"\mathcal{P}", size=th.SIZE_BODY, color=th.INK_2).next_to(right, UP, buff=0.12)
        ths = [left.get_center() + UP * 0.9, left.get_center(), left.get_center() + DOWN * 0.9]
        ps = [right.get_center() + UP * 0.9, right.get_center(), right.get_center() + DOWN * 0.9]
        th_dots = VGroup(*[Dot(p, radius=0.08, color=self.color) for p in ths])
        p_dots = VGroup(*[Dot(p, radius=0.08, color=self.colors[1]) for p in ps])
        th_tags = VGroup(*[kit.math_label(rf"\theta_{i + 1}", size=th.SIZE_LABEL, color=self.color)
                           .next_to(d, LEFT, buff=0.12) for i, d in enumerate(th_dots)])
        arrows = VGroup(*[Arrow(a, b, buff=0.15, color=th.INK_4, stroke_width=3, max_tip_length_to_length_ratio=0.06)
                          for a, b in zip(ths, ps)])
        bad = Arrow(ths[2], ps[1], buff=0.15, color=th.BAD, stroke_width=4, max_tip_length_to_length_ratio=0.06)
        pic = VGroup(left, right, l_name, r_name, th_dots, p_dots, th_tags, arrows, bad)
        argument = kit.Derivation(
            [
                r"P_{\theta_2} &= P_{\theta_3}",
                r"\Rightarrow\ P_{\theta_2}(\hat\theta \in A) &= P_{\theta_3}(\hat\theta \in A)",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.35,
        )
        words = kit.prose(r"for every estimator, every event $A$, and every sample size. No data repairs it.",
                          size=th.SIZE_SMALL, color=th.BAD, width=4.8)
        right_col = VGroup(defn, argument, words).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(pic, right_col).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "The model is identifiable when the map from θ to P θ is injective: distinct parameters give "
            "distinct laws. "
            "This comes before every question about how good an estimator is. "
            "Suppose two distinct parameter values induce the same law. "
            "Then, for any estimator and any event, the probabilities under the two are equal, because the two "
            "measures are the same measure. "
            "No procedure can behave differently under them, at any sample size. "
            "Unidentifiability is a defect of the model, and no amount of data repairs it."
        ) as t:
            self.play(Create(left), Create(right), FadeIn(l_name), FadeIn(r_name), run_time=0.8)
            self.play(FadeIn(th_dots[:2]), FadeIn(th_tags[:2]), FadeIn(p_dots), run_time=0.6)
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows[:2]], lag_ratio=0.3), Write(defn), run_time=1.2)
            t.wait_until("Suppose two distinct")
            self.play(FadeIn(th_dots[2]), FadeIn(th_tags[2]), GrowArrow(bad), p_dots[1].animate.set_color(th.BAD),
                      run_time=1.0)
            self.play(argument.show(0), run_time=0.8)
            t.wait_until("Then, for any")
            self.play(argument.show(1), run_time=1.0)
            t.wait_until("No procedure")
            self.play(FadeIn(words), run_time=0.8)

    def mixture(self):
        self.slide("mixture", "A mixture that cannot tell its labels apart", book_section="s-the-statistical-model")
        f = kit.formula(r"\tfrac12 N(\mu_1, 1) + \tfrac12 N(\mu_2, 1)", size=th.SIZE_MATH_SMALL)
        plane = kit.axes([-3, 3, 1], [-3, 3, 1], width=3.6, height=3.6, x_label=r"\mu_1", y_label=r"\mu_2")
        diag = DashedLine(plane.c2p(-3, -3), plane.c2p(3, 3), color=th.INK_4, stroke_width=2)
        half = Polygon(plane.c2p(-3, -3), plane.c2p(3, 3), plane.c2p(-3, 3), stroke_width=0,
                       fill_color=self.color, fill_opacity=0.12)
        pa = Dot(plane.c2p(-1, 2), radius=0.09, color=self.color)
        pb = Dot(plane.c2p(2, -1), radius=0.09, color=self.colors[1])
        ta = kit.math_label(r"(-1, 2)", size=th.SIZE_LABEL, color=self.color).next_to(pa, UL, buff=0.06)
        tb = kit.math_label(r"(2, -1)", size=th.SIZE_LABEL, color=self.colors[1]).next_to(pb, UR, buff=0.08)
        ax = kit.axes([-5, 6, 1], [0, 0.3, 0.1], width=6.0, height=2.6, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4])
        total = kit.density(ax, lambda x: 0.5 * stats.norm.pdf(x, -1, 1) + 0.5 * stats.norm.pdf(x, 2, 1),
                            color=th.INK, fill_opacity=0.06)

        def comps(m1, m2):
            c1 = ax.plot(lambda x: 0.5 * stats.norm.pdf(x, m1, 1), x_range=[-5, 6, 0.03], color=self.color,
                         stroke_width=3)
            c2 = ax.plot(lambda x: 0.5 * stats.norm.pdf(x, m2, 1), x_range=[-5, 6, 0.03], color=self.colors[1],
                         stroke_width=3)
            l1 = kit.math_label(r"\mu_1", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(m1, 0.2), UP, 0.08)
            l2 = kit.math_label(r"\mu_2", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax.c2p(m2, 0.2), UP, 0.08)
            return VGroup(c1, c2, l1, l2)

        same = kit.prose(r"Same density at every $x$: $P_{(-1,2)} = P_{(2,-1)}$.", size=th.SIZE_SMALL,
                         color=th.INK_2, width=None)
        fix = kit.prose(r"Restrict to $\mu_1 \le \mu_2$: a relabelling, not new information.", size=th.SIZE_SMALL,
                        color=self.color, width=None)
        right = VGroup(f, VGroup(ax, total), same, fix).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        pic = VGroup(plane, diag, half, pa, pb, ta, tb)
        row = VGroup(pic, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        parts = comps(-1, 2)
        swapped = comps(2, -1)
        with self.narrate(
            "The standard example is a two-component normal mixture with equal weights. "
            "Take μ1 equal to minus 1 and μ2 equal to 2. "
            "Now swap them. "
            "The components trade places, and the mixture density does not change at all. "
            "Two distinct points in the parameter plane, mirror images across the diagonal, give the same law. "
            "The model becomes identifiable once you restrict to μ1 at most μ2. "
            "That is a relabelling, not new information."
        ) as t:
            self.play(Write(f), Create(ax), Create(plane), Create(diag), run_time=1.2)
            t.wait_until("Take μ1")
            self.play(Create(total.curve), FadeIn(total.area), Create(parts[:2]), FadeIn(parts[2:]),
                      FadeIn(pa, scale=0.5), FadeIn(ta), run_time=1.4)
            t.wait_until("Now swap")
            self.play(Transform(parts, swapped), FadeIn(pb, scale=0.5), FadeIn(tb), run_time=1.6)
            t.wait_until("The components trade")
            self.play(Indicate(total.curve, color=th.INK, scale_factor=1.0), FadeIn(same), run_time=1.2)
            t.wait_until("The model becomes")
            self.play(FadeIn(half), FadeIn(fix), pb.animate.set_opacity(0.3), tb.animate.set_opacity(0.3),
                      run_time=1.0)

    def exchangeability(self):
        self.slide("exchangeability", "Exchangeability: the labels carry no information",
                   book_section="s-exchangeability-and-what-i-i-d-is-standing-in-for")
        f = kit.formula(r"(X_1,\dots,X_n) \stackrel{d}{=} (X_{\pi(1)},\dots,X_{\pi(n)}) \quad \text{for every } "
                        r"n \text{ and every permutation } \pi", size=th.SIZE_MATH_SMALL)
        bits = [1, 1, 0, 1, 0, 0]
        tokens = VGroup()
        for b in bits:
            c = Circle(radius=0.36, stroke_width=0, fill_color=self.color if b else th.SUNK, fill_opacity=1)
            s = kit.math_label(str(b), size=th.SIZE_BODY, color=th.CANVAS if b else th.INK_2).move_to(c)
            tokens.add(VGroup(c, s))
        tokens.arrange(RIGHT, buff=0.3)
        slots = [t.get_center().copy() for t in tokens]
        prob = kit.formula(r"P(X_1 = x_1, \dots, X_6 = x_6)", r"\text{ depends only on } s = \textstyle\sum_i x_i = 3",
                           size=th.SIZE_MATH_SMALL)
        prob[1].set_color(self.color)
        weaker = kit.prose(r"Far weaker than independence, and far easier to defend for people drawn from a list.",
                           size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(f, tokens, prob, weaker).arrange(DOWN, buff=0.6)
        self.place(col)
        slots = [t.get_center().copy() for t in tokens]
        perms = [[2, 0, 5, 1, 3, 4], [4, 3, 1, 0, 5, 2], [0, 1, 2, 3, 4, 5]]
        with self.narrate(
            "Independence is a strong assumption to make about people you selected from a list. "
            "A weaker one is available. "
            "A sequence is exchangeable when its joint law is unchanged by every permutation of the indices. "
            "Shuffle the positions, and the probability of what you see stays the same. "
            "For zeros and ones, that means the probability of a sequence depends only on how many ones it has. "
            "The labels carry no information: if you cannot tell which observation is which except by its value, "
            "your beliefs about them must be permutation-invariant."
        ) as t:
            self.play(Write(f), run_time=1.4)
            self.play(LaggedStart(*[FadeIn(tk, scale=0.6) for tk in tokens], lag_ratio=0.1), run_time=1.0)
            t.wait_until("Shuffle the positions")
            for perm in perms:
                self.play(*[tokens[i].animate.move_to(slots[perm[i]]) for i in range(6)], run_time=0.9,
                          path_arc=PI / 3)
            t.wait_until("For zeros and ones")
            self.play(Write(prob), run_time=1.4)
            t.wait_until("The labels carry")
            self.play(FadeIn(weaker), run_time=0.8)

    def de_finetti(self):
        self.slide("de-finetti", "De Finetti: exchangeable means mixed i.i.d.",
                   book_section="s-exchangeability-and-what-i-i-d-is-standing-in-for")
        f = kit.formula(r"P(X_1 = x_1,\dots,X_n = x_n) = \int_0^1 \theta^{s}(1-\theta)^{n-s}\,\pi(d\theta)",
                        size=th.SIZE_MATH_SMALL)
        r = kit.rng(1202)
        thetas = r.beta(2, 2, 3000)
        seqs = r.random((3000, 500)) < thetas[:, None]
        steps = np.arange(1, 501)
        run = np.cumsum(seqs[:20], axis=1) / steps
        final = seqs.mean(axis=1)
        ax = kit.axes([0, 500, 100], [0, 1, 0.25], width=6.4, height=3.2, x_numbers=[0, 250, 500],
                      y_numbers=[0, 1], x_label="n", y_label=r"\bar X_n")
        paths = VGroup()
        for row in run:
            pts = [ax.c2p(i + 1, v) for i, v in enumerate(row) if i % 2 == 0 or i == 499]
            paths.add(VMobject(color=self.color, stroke_width=2, stroke_opacity=0.65).set_points_as_corners(pts))
        edges = np.linspace(0, 1, 21)
        counts, _ = np.histogram(final, bins=edges)
        slot = Rectangle(width=2.2, height=3.2, stroke_width=0, fill_opacity=0)
        row = VGroup(VGroup(ax, paths), slot).arrange(RIGHT, buff=0.15)
        foot = kit.prose(r"Infinite sequences only. A finite exchangeable sequence need not be a mixture of "
                         r"i.i.d. laws; if a binary one extends to length $N$, its first $n$ terms are within "
                         r"$O(n/N)$ of one in total variation. Hewitt and Savage go beyond $\{0,1\}$.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=12.4)
        col = VGroup(f, row, foot).arrange(DOWN, buff=0.4)
        self.place(col)
        y0 = ax.c2p(0, 0)[1]
        y1 = ax.c2p(0, 1)[1]
        x_base = slot.get_left()[0]
        scale_x = 0.85
        base_line = Line([x_base, y0, 0], [x_base, y1, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
        hbars = VGroup()
        dens = counts / (len(final) * np.diff(edges))
        for lo, hi, h in zip(edges[:-1], edges[1:], dens):
            ya, yb = y0 + (y1 - y0) * lo, y0 + (y1 - y0) * hi
            w = max(h * scale_x, 1e-3)
            hbars.add(Rectangle(width=w, height=yb - ya, fill_color=self.colors[1], fill_opacity=0.3,
                                stroke_color=self.colors[1], stroke_width=1).move_to([x_base + w / 2, (ya + yb) / 2, 0]))
        ys = np.linspace(0.002, 0.998, 120)
        beta_curve = VMobject(color=self.colors[1], stroke_width=3).set_points_smoothly(
            [[x_base + stats.beta.pdf(v, 2, 2) * scale_x, y0 + (y1 - y0) * v, 0] for v in ys])
        pi_tag = kit.math_label(r"\pi", size=th.SIZE_BODY, color=self.colors[1]).next_to(
            [x_base + 1.5 * scale_x, y0 + (y1 - y0) * 0.5, 0], RIGHT, buff=0.15)
        with self.narrate(
            "De Finetti's theorem makes that symmetry pay. "
            "If an infinite sequence of zeros and ones is exchangeable, there is a unique mixing distribution, pi, "
            "on the unit interval, and the probability of any finite pattern is this integral. "
            "In words: the sequence is i.i.d. Bernoulli, conditional on a θ drawn from pi. "
            "The proof idea shows up in simulation. "
            "Each running frequency settles on a limit of its own. "
            "That limit is the mixing variable θ, and across many sequences the limits are distributed as pi. "
            "So an i.i.d. model with a prior is not an extra assumption on top of exchangeability. "
            "For an infinite sequence, it is what exchangeability means."
        ) as t:
            t.wait_until("If an infinite")
            self.play(Write(f), run_time=1.6)
            t.wait_until("The proof idea")
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Each running frequency")
            self.play(LaggedStart(*[Create(p) for p in paths], lag_ratio=0.08), run_time=3.0)
            t.wait_until("That limit is")
            self.play(Create(base_line), LaggedStart(*[GrowFromEdge(b, LEFT) for b in hbars], lag_ratio=0.04),
                      run_time=1.4)
            self.play(Create(beta_curve), FadeIn(pi_tag), run_time=1.0)
            t.wait_until("For an infinite")
            self.play(FadeIn(foot), run_time=0.8)

    def design_based(self):
        self.slide("design-based", "Design-based: the randomness is yours",
                   book_section="s-two-views-of-a-finite-population")
        y = np.array([3, 5, 8, 2, 12, 7, 4, 9, 6, 10], dtype=float)
        pi = np.array([0.3, 0.4, 0.6, 0.2, 0.8, 0.5, 0.3, 0.7, 0.4, 0.7])
        f = kit.formula(r"\hat{T} = \sum_{i=1}^{N} \frac{I_i\, y_i}{\pi_i}, \qquad \pi_i = P(I_i = 1)",
                        size=th.SIZE_MATH_SMALL)
        unb = kit.formula(r"\mathbb{E}[\hat{T}] = \sum_{i=1}^{N} \frac{\pi_i\, y_i}{\pi_i} = T",
                          size=th.SIZE_MATH_SMALL, color=self.color)
        # The fixed population: bars of y_i, with pi_i as a label.
        pop_ax = kit.axes([0, 10, 1], [0, 12, 4], width=5.4, height=2.0, show_y_axis=False)
        ybars = VGroup()
        for i, v in enumerate(y):
            p0, p1 = pop_ax.c2p(i + 0.12, 0), pop_ax.c2p(i + 0.88, v)
            ybars.add(Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=th.INK_4, fill_opacity=0.3,
                                stroke_color=th.INK_4, stroke_width=1.5).move_to([(p0[0] + p1[0]) / 2,
                                                                                  (p0[1] + p1[1]) / 2, 0]))
        pis = VGroup(*[kit.math_label(f"{p:g}", size=th.SIZE_LABEL - 4, color=th.INK_3)
                       .next_to(ybars[i], DOWN, buff=0.1) for i, p in enumerate(pi)])
        pop_name = kit.prose(r"Fixed $y_1,\dots,y_{10}$ ($T = 66$), with $\pi_i$ below", size=th.SIZE_LABEL,
                             color=th.INK_3, width=None)
        est_ax = kit.axes([0, 140, 20], [0, 0.028, 0.01], width=5.4, height=2.0, show_y_axis=False,
                          x_numbers=[0, 33, 66, 99, 132])
        est_name = kit.prose(r"$\hat T$ over repeated designs", size=th.SIZE_LABEL, color=self.color, width=None)
        left = VGroup(pop_name, VGroup(pop_ax, ybars, pis), est_name, est_ax).arrange(DOWN, buff=0.25,
                                                                                  aligned_edge=LEFT)
        right = VGroup(f, unb,
                       kit.prose(r"No assumption at all about the $y_i$: the inference rests on the randomisation "
                                 r"you performed.", size=th.SIZE_SMALL, color=th.INK_2, width=5.2)).arrange(
            DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        t_line = kit.vline(est_ax, 66, 0.027, color=th.INK_3)
        r = kit.rng(1203)
        draws = r.random((6000, 10)) < pi
        hts = (draws * y / pi).sum(axis=1)
        with self.narrate(
            "Survey sampling carries a tension that the i.i.d. model hides. "
            "In the design-based view, the population values are fixed, unknown constants. "
            "All the randomness lives in the inclusion indicators your design produces. "
            "Each unit enters the sample with its own probability, pi i, and the Horvitz-Thompson estimator "
            "weights each included value by one over pi i. "
            "Run the design again and again, and the estimates scatter around the true total. "
            "By linearity, the expectation of each indicator is pi i, so the estimator is unbiased for the total, "
            "with no assumption whatsoever about the values."
        ) as t:
            self.play(FadeIn(pop_name), Create(pop_ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in ybars],
                                                                      lag_ratio=0.05), run_time=1.2)
            t.wait_until("All the randomness")
            self.play(FadeIn(pis), run_time=0.6)
            t.wait_until("Each unit enters")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Run the design")
            self.play(FadeIn(est_name), Create(est_ax), Create(t_line), run_time=0.6)
            marks = VGroup()
            for k in range(5):
                inc = draws[k]
                self.play(*[ybars[i].animate.set_fill(self.color if inc[i] else th.INK_4, 0.55 if inc[i] else 0.2)
                            for i in range(10)], run_time=0.35)
                d = Dot(est_ax.c2p(min(hts[k], 139), 0.003 + 0.004 * k), radius=0.07, color=self.color)
                self.play(FadeIn(d, scale=0.5), run_time=0.3)
                marks.add(d)
            edges = np.arange(0, 140.01, 7)
            counts, _ = np.histogram(np.clip(hts, 0, 139.9), bins=edges)
            hist = kit.bars(est_ax, edges, counts / (len(hts) * 7), color=self.color, fill_opacity=0.3)
            self.play(FadeOut(marks), FadeIn(hist),
                      *[b.animate.set_fill(th.INK_4, 0.3) for b in ybars], run_time=1.0)
            t.wait_until("By linearity")
            self.play(Write(unb), run_time=1.2)
            self.play(FadeIn(right[2]), run_time=0.7)

    def two_views(self):
        self.slide("two-views", "Two views, and where they part", book_section="s-two-views-of-a-finite-population")
        tab = kit.table(
            [
                [r"$y_1,\dots,y_N$", "fixed constants", r"draws from a superpopulation $F$"],
                ["randomness from", "the inclusion indicators", "the values themselves"],
                ["target", r"$T = \sum_i y_i$", r"a functional of $F$"],
                ["licence", "the randomisation", "the model"],
            ],
            header=["", "Design-based", "Model-based"],
            align=["l", "l", "l"],
            col_gap=0.8,
        )
        part = kit.bullets(
            [
                r"They agree for a simple random sample from a large frame.",
                r"They part when the design is \textbf{informative}: inclusion depends on the response, even "
                r"given the covariates.",
                r"And for units \textbf{outside the frame}: only the model will say anything, on the model's "
                r"licence.",
            ],
            size=th.SIZE_SMALL, width=12.0, buff=0.25,
        )
        col = VGroup(tab, part).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "In the model-based view, the values themselves are realisations from a superpopulation, and the "
            "target is a feature of that distribution rather than of the particular N units. "
            "Set the two side by side. "
            "One gets its randomness from the design, the other from the values, and each is licensed by "
            "something different. "
            "They agree under simple random sampling from a large frame. "
            "They part company when the design is informative, meaning inclusion depends on the response even "
            "after conditioning on the covariates in your model. "
            "And they part when the question is about units outside the frame. "
            "Design-based inference has nothing to say about a population you did not enumerate. Model-based "
            "inference will say something, and its licence is the model."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      run_time=1.0)
            t.wait_until("Set the two")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("One gets its")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.6)
            t.wait_until("They agree under")
            self.play(FadeIn(part[0], shift=RIGHT * 0.1), run_time=0.6)
            t.wait_until("They part company")
            self.play(FadeIn(part[1], shift=RIGHT * 0.1), run_time=0.6)
            t.wait_until("And they part")
            self.play(FadeIn(part[2], shift=RIGHT * 0.1), run_time=0.6)

    def misspecification(self):
        self.slide("misspecification", "When the model does not contain the truth",
                   book_section="s-where-the-conditions-bite")
        P = stats.gamma(2, scale=1.5)
        ax = kit.axes([-2, 10, 1], [0, 0.42, 0.1], width=6.6, height=3.0, show_y_axis=False,
                      x_numbers=[-2, 0, 2, 4, 6, 8, 10])
        truth = kit.density(ax, P.pdf, x_range=[0.001, 10], color=th.INK_3, fill_opacity=0.08)
        truth_tag = kit.math_label("P", size=th.SIZE_BODY, color=th.INK_3).move_to(ax.c2p(7.0, 0.1))
        kl_ax = kit.axes([0, 6, 1], [0, 3.5, 1], width=4.2, height=2.4, x_numbers=[0, 3, 6], y_numbers=[0, 1, 2, 3],
                         x_label=r"\theta", y_label=r"\operatorname{KL}(P \,\|\, P_\theta)")
        const = -P.entropy() + 0.5 * np.log(2 * np.pi) + 0.5 * P.var()
        kl = lambda th_: const + 0.5 * (P.mean() - th_) ** 2
        kl_curve = kl_ax.plot(kl, x_range=[1.0, 5.0, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        star = Dot(kl_ax.c2p(3, kl(3)), radius=0.08, color=self.color)
        star_tag = kit.math_label(r"\theta^\star", size=th.SIZE_LABEL, color=self.color).next_to(star, UP, buff=0.12)
        model = kit.math_label(r"\text{model: } N(\theta, 1)", size=th.SIZE_LABEL, color=self.color)
        pic = VGroup(ax, truth, truth_tag)
        model.next_to(ax, UP, buff=0.1).align_to(ax, LEFT)
        pic.add(model)
        text = kit.prose(r"The MLE converges to $\theta^\star$, which minimises $\operatorname{KL}(P \,\|\, "
                         r"P_\theta)$: a well-defined limit, not the parameter you named. Fisher-information standard "
                         r"errors are wrong in both directions; the sandwich estimator repairs them.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=12.4)
        row = VGroup(pic, VGroup(kl_ax, kl_curve, star, star_tag)).arrange(RIGHT, buff=0.8)
        col = VGroup(row, text).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        th_v = ValueTracker(1.2)
        member = always_redraw(lambda: kit.density(ax, lambda x: stats.norm.pdf(x, th_v.get_value(), 1),
                                                   color=self.color, fill_opacity=0.12))
        mover = always_redraw(lambda: Dot(kl_ax.c2p(th_v.get_value(), kl(th_v.get_value())), radius=0.07,
                                          color=self.color))
        with self.narrate(
            "The formal apparatus makes the failures precise rather than removing them. "
            "Everything so far assumed the true law is in the model. "
            "Suppose it is not: the data are skewed, and the model is a normal location family. "
            "Each member sits at some Kullback-Leibler divergence from the truth. "
            "Under misspecification, the maximum likelihood estimator converges to θ star, the member that "
            "minimises that divergence. "
            "It is a well-defined limit, and it is not the parameter you named. "
            "Standard errors from the model's Fisher information are then wrong in both directions, and the "
            "sandwich estimator is the repair. "
            "A correct calculation inside a wrong model is still wrong."
        ) as t:
            t.wait_until("Everything so far")
            self.play(Create(ax), FadeIn(truth), FadeIn(truth_tag), run_time=1.0)
            t.wait_until("Suppose it is not")
            self.play(FadeIn(model), run_time=0.6)
            self.add(member)
            self.play(FadeIn(member), run_time=0.6)
            t.wait_until("Each member sits")
            self.play(Create(kl_ax), Create(kl_curve), run_time=1.0)
            self.add(mover)
            self.play(th_v.animate.set_value(4.8), run_time=2.0)
            t.wait_until("Under misspecification")
            self.play(th_v.animate.set_value(3.0), run_time=1.6)
            self.play(FadeIn(star), FadeIn(star_tag), run_time=0.6)
            t.wait_until("Standard errors from")
            self.play(FadeIn(text), run_time=0.8)

    def conditions(self):
        self.slide("conditions", "Three more conditions that bite", book_section="s-where-the-conditions-bite")
        r = kit.rng(1204)
        tt = np.arange(1, 31)
        series = 0.08 * tt + r.normal(0, 0.5, 30)
        order = kit.rng(1205).permutation(30)
        # Plot above the bullets so shuffled dots and axis labels never sit on the text.
        ax = kit.axes([0, 31, 5], [-1.2, 3.6, 1], width=11.0, height=2.4, show_y_axis=False,
                      x_numbers=[0, 10, 20, 30], x_label="t")
        dots = VGroup(*[Dot(ax.c2p(float(t_), float(v)), radius=0.055, color=self.color)
                        for t_, v in zip(tt, series)])
        cap = kit.prose(r"Shuffle a time series and the trend vanishes: the order was information.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=11.0)
        pic = VGroup(VGroup(ax, dots), cap).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        items = kit.bullets(
            [
                r"\textbf{Exchangeability is a belief.} Time, space, or network structure breaks it, and that "
                r"symmetry is usually the thing in doubt.",
                r"\textbf{Nonparametric is not assumption-free.} Finite variance fails for heavy tails; "
                r"continuity fails for rounded data.",
                r"\textbf{Measurability can bite.} A supremum over an uncountable family need not be measurable; "
                r"hence outer expectations.",
            ],
            size=th.SIZE_SMALL, width=12.0, buff=0.32,
        )
        col = VGroup(pic, items).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        # Targets after place(), so the settled shuffle stays inside the moved axes.
        shuffled = VGroup(*[
            Dot(ax.c2p(float(order[i]) + 1, float(v)), radius=0.055, color=self.color)
            for i, v in enumerate(series)
        ])
        with self.narrate(
            "Three more conditions bite. "
            "First, exchangeability is an assumption about your beliefs, not a fact. "
            "Data with a time index is not exchangeable. Shuffle this series, and its trend disappears, so the "
            "order carried information. "
            "Invoking de Finetti requires the symmetry, and the symmetry is usually the thing in doubt. "
            "Second, nonparametric is not assumption-free. A finite variance fails for heavy-tailed data, and "
            "continuity fails for rounded measurements. "
            "Third, measurability is occasionally a real obstruction. The supremum of an uncountable family of "
            "measurable functions need not be measurable, which is why empirical process theory works with outer "
            "expectations."
        ) as t:
            t.wait_until("First, exchangeability")
            self.play(FadeIn(items[0], shift=UP * 0.05), Create(ax), FadeIn(dots), run_time=1.0)
            t.wait_until("Data with a time")
            self.play(Transform(dots, shuffled), run_time=1.6, path_arc=PI / 6)
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("Second, nonparametric")
            self.play(FadeIn(items[1], shift=UP * 0.05), run_time=0.6)
            t.wait_until("Third, measurability")
            self.play(FadeIn(items[2], shift=UP * 0.05), run_time=0.6)
