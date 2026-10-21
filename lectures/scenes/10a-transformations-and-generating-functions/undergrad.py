"""Chapter 10a, undergraduate tier: transformations and generating functions.

Teaches from content/chapters/10a-transformations-and-generating-functions/undergrad.md.
Numbers (checked with scipy and numpy):
- Y = -2 ln U: F_Y(y) = 1 - e^{-y/2}, f_Y(y) = (1/2)e^{-y/2}; exponential, mean 2.
- Z^2: two preimages +-sqrt(y), |g'| = 2 sqrt(y); density equals chi-square_1.
  Uniform(-1, 2), Y = X^2: two preimages on (0, 1), one on (1, 4).
- Ratio of independent standard normals: f_Z(z) = 1 / (pi (1 + z^2)).
- Box-Muller: Jacobian 1/2; S exponential with mean 2, Theta uniform on (0, 2 pi).
- Two uniforms: f(z) = z on (0, 1), 2 - z on (1, 2).
- Random sum: E[S] = 4 x 2 = 8, Var(S) = 4 x 4 + 4 x 2^2 = 32, SD = sqrt(32) = 5.66;
  P(S = 0) = e^-4 = 0.0183; P(S > 15) = 0.1156 exactly (Poisson-weighted gamma
  tails); normal approximation P(Z > (15 - 8)/5.66 = 1.237) = 0.108.
- Standard Cauchy: characteristic function e^{-|t|}; the mean of n copies has
  phi(t/n)^n = e^{-|t|}.
Simulations use kit.rng with seeds 1001 to 1005 and 2.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Transformations and generating functions. "
                "You know how X and Y are distributed. How is X plus Y, or X over Y, or a random number of copies "
                "of X, distributed?"
            )
        )
        self.cdf_method()
        self.change_of_variable()
        self.not_one_to_one()
        self.auxiliary_variable()
        self.beta_from_gammas()
        self.box_muller()
        self.convolution()
        self.pgf()
        self.random_sums()
        self.mgf_identifiers()
        self.cauchy_average()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"The cdf method always works; the Jacobian needs an auxiliary variable.",
                r"Sums: convolve, or multiply pgfs and mgfs.",
                r"Random sums: $G_S(s) = G_N(G_X(s))$.",
                r"Heavy tails need the characteristic function.",
            ],
            narration=(
                "Here is what to keep. "
                "The cdf method always works, and the change of variable formula is its shortcut for monotone maps. "
                "For two variables, add an auxiliary variable and integrate it out. "
                "For sums, convolve, or multiply transforms. "
                "For a random sum, put the pgf of the terms inside the pgf of the count. "
                "And when the tails are heavy, use the characteristic function. "
                "The next chapter turns to samples, where these tools give a statistic its exact distribution."
            ),
            stepping_up=(
                "The postgraduate tiers state the uniqueness and differentiation facts as theorems, and use "
                "Lévy's continuity theorem to prove the central limit theorem."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def cdf_method(self):
        self.slide("cdf-method", "The cdf method always works",
                   book_section="s-the-cdf-method-and-the-change-of-variable-formula")
        d = kit.Derivation(
            [
                r"Y \le y \;&\Longleftrightarrow\; U \ge e^{-y/2}",
                r"F_Y(y) &= P\big(U \ge e^{-y/2}\big) = 1 - e^{-y/2}",
                r"f_Y(y) &= \tfrac12 e^{-y/2}, \quad y > 0",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        setup = kit.prose(r"$U \sim \text{Uniform}(0,1)$ and $Y = -2\ln U$.", size=th.SIZE_BODY, width=None)
        result = kit.prose(r"Exponential with mean 2: Gamma$(1, \tfrac12)$, which is $\chi^2_2$.",
                           size=th.SIZE_SMALL, color=self.color, width=None)
        left = VGroup(setup, d, result).arrange(DOWN, buff=0.4, aligned_edge=LEFT)

        r = kit.rng(1001)
        y = -2 * np.log(r.uniform(size=3000))
        edges = np.arange(0, 12.01, 0.5)
        counts, _ = np.histogram(y, bins=edges)
        ax = kit.axes([0, 12, 2], [0, 0.55, 0.1], width=5.2, height=3.2, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12], x_label="y")
        hist = kit.bars(ax, edges, counts / (len(y) * 0.5), color=self.colors[1], fill_opacity=0.3)
        curve = kit.density(ax, lambda v: 0.5 * np.exp(-v / 2), x_range=[0, 12], color=self.color, fill_opacity=0)
        sim = kit.prose(r"3000 simulated values of $Y$.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        plot = VGroup(VGroup(ax, hist, curve), sim).arrange(DOWN, buff=0.3)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Write the event that Y is at most y as an event about X, find its probability, and differentiate. "
            "Take U uniform on 0 to 1, and Y equal to minus 2 times the log of U. "
            "The map is decreasing, so Y is at most y exactly when U is at least e to the minus y over 2. "
            "That probability is 1 minus e to the minus y over 2, and the derivative is a half e to the minus "
            "y over 2. "
            "So Y is exponential with mean 2, which is the same as chi-square with 2 degrees of freedom. "
            "A simulation agrees."
        ) as t:
            self.play(FadeIn(setup), run_time=0.8)
            t.wait_until("The map is decreasing")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("That probability")
            self.play(d.show(1), run_time=1.0)
            self.play(d.show(2), run_time=1.0)
            t.wait_until("So Y is exponential")
            self.play(FadeIn(result), run_time=0.8)
            t.wait_until("A simulation agrees")
            self.play(Create(ax), run_time=0.5)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), FadeIn(sim),
                      run_time=1.4)
            self.play(Create(curve.curve), run_time=1.0)

    def change_of_variable(self):
        self.slide("change-of-variable", "The change-of-variable formula",
                   book_section="s-the-cdf-method-and-the-change-of-variable-formula")
        ax = kit.axes([0, 1, 0.25], [0, 6, 1], width=4.6, height=3.6, x_numbers=[0, 0.5, 1], decimals=1,
                      y_numbers=[2, 4, 6], x_label="x", y_label="y")
        g = ax.plot(lambda v: -2 * np.log(v), x_range=[0.05, 1, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        x0, x1 = 0.3, 0.4
        y0, y1 = -2 * np.log(x1), -2 * np.log(x0)
        xi = Line(ax.c2p(x0, 0), ax.c2p(x1, 0), color=self.colors[1], stroke_width=8)
        yi = Line(ax.c2p(0, y0), ax.c2p(0, y1), color=self.colors[1], stroke_width=8)
        guides = VGroup(
            DashedLine(ax.c2p(x0, 0), ax.c2p(x0, y1), color=th.INK_4, stroke_width=2),
            DashedLine(ax.c2p(x1, 0), ax.c2p(x1, y0), color=th.INK_4, stroke_width=2),
            DashedLine(ax.c2p(x0, y1), ax.c2p(0, y1), color=th.INK_4, stroke_width=2),
            DashedLine(ax.c2p(x1, y0), ax.c2p(0, y0), color=th.INK_4, stroke_width=2),
        )
        same = kit.prose(r"Same probability on both intervals.", size=th.SIZE_LABEL, color=self.colors[1], width=None)
        plot = VGroup(ax, g, guides, xi, yi)
        plot_col = VGroup(plot, same).arrange(DOWN, buff=0.3)
        f = kit.callout(
            "result",
            kit.formula(r"f_Y(y) = f_X\big(g^{-1}(y)\big)\left\lvert \frac{d}{dy}g^{-1}(y)\right\rvert",
                        size=th.SIZE_MATH_SMALL),
            self.tier, title=r"$g$ monotone, differentiable, non-zero derivative", width=8.4,
        )
        lin = kit.formula(r"Y = aX + b \;\Longrightarrow\; f_Y(y) = \frac{1}{\lvert a\rvert}\,f_X\!\left(\frac{y-b}{a}\right)",
                          size=th.SIZE_MATH_SMALL)
        lin_note = kit.prose(r"So a linear function of a normal is normal.", size=th.SIZE_SMALL, color=th.INK_3,
                             width=None)
        right = VGroup(f, lin, lin_note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot_col, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The same steps for a monotone map give a formula. "
            "A small interval of x lands on a small interval of y, and the two carry the same probability. "
            "The density changes by the ratio of their lengths, which is the derivative of the inverse. "
            "For a decreasing map the derivative is negative, and a second minus sign from the cdf cancels it. "
            "A linear map is the common case. "
            "It divides the density by the size of a, so a linear function of a normal is normal."
        ) as t:
            self.play(Create(ax), Create(g), run_time=1.2)
            t.wait_until("A small interval")
            self.play(Create(xi), run_time=0.6)
            self.play(Create(guides), Create(yi), FadeIn(same), run_time=1.2)
            t.wait_until("The density changes")
            self.play(FadeIn(f, shift=UP * 0.1), run_time=0.9)
            t.wait_until("A linear map")
            self.play(FadeIn(lin), run_time=0.9)
            t.wait_until("It divides")
            self.play(FadeIn(lin_note), run_time=0.7)

    def not_one_to_one(self):
        self.slide("not-one-to-one", "When the map is not one-to-one",
                   book_section="s-transformations-that-are-not-one-to-one")
        rule = kit.formula(r"f_Y(y) = \sum_{x_i:\, g(x_i) = y} \frac{f_X(x_i)}{\lvert g'(x_i)\rvert}",
                           size=th.SIZE_MATH_SMALL)
        case = kit.formula(
            r"Y = Z^2:\quad f_Y(y) = 2\cdot\frac{\phi(\sqrt y)}{2\sqrt y} = \frac{y^{-1/2}e^{-y/2}}{\sqrt{2\pi}}",
            size=th.SIZE_MATH_SMALL)
        concl = kit.prose(r"Gamma$(\tfrac12, \tfrac12)$, so $Z^2 \sim \chi^2_1$.", size=th.SIZE_BODY, color=self.color,
                          width=None)
        warn = kit.prose(r"Lopsided support: for Uniform$(-1,2)$ and $Y = X^2$, $(0,1)$ has two preimages and $(1,4)$ has one.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=6.0)
        left = VGroup(rule, case, concl, warn).arrange(DOWN, buff=0.4, aligned_edge=LEFT)

        r = kit.rng(1002)
        zsq = r.normal(size=4000) ** 2
        edges = np.arange(0, 6.01, 0.25)
        counts, _ = np.histogram(zsq, bins=edges)
        ax = kit.axes([0, 6, 1], [0, 2.0, 0.5], width=4.8, height=3.0, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6], x_label="y")
        hist = kit.bars(ax, edges, counts / (len(zsq) * 0.25), color=self.colors[1], fill_opacity=0.3)
        curve = ax.plot(lambda v: stats.chi2.pdf(v, 1), x_range=[0.04, 6, 0.01], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        sim = kit.prose(r"4000 simulated values of $Z^2$.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        plot = VGroup(VGroup(ax, hist, curve), sim).arrange(DOWN, buff=0.3)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "When several values of x reach the same y, the probability at y comes from all of them. "
            "Split the support into monotone pieces, apply the formula on each, and add. "
            "For a standard normal Z, squared, each positive y has two preimages, plus and minus root y. "
            "Each contributes the same amount, and the sum is a gamma density with shape a half and rate a half. "
            "So Z squared is chi-square with 1 degree of freedom, a fact the families chapter asked you to take on trust. "
            "When the support is lopsided, the number of preimages changes with y, so the density has pieces."
        ) as t:
            self.play(FadeIn(rule), run_time=0.9)
            t.wait_until("For a standard normal")
            self.play(FadeIn(case), run_time=1.0)
            self.play(Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03),
                      FadeIn(sim), run_time=1.6)
            t.wait_until("Each contributes")
            self.play(Create(curve), run_time=1.0)
            t.wait_until("So Z squared")
            self.play(FadeIn(concl), run_time=0.8)
            t.wait_until("When the support")
            self.play(FadeIn(warn), run_time=0.8)

    def auxiliary_variable(self):
        self.slide("auxiliary-variable", "Two variables: add an auxiliary variable",
                   book_section="s-two-variables-and-an-auxiliary-variable")
        steps = kit.bullets(
            [
                r"Choose $V$ so that $(x, y) \mapsto (u, v)$ is one-to-one.",
                r"Solve for $x(u,v)$, $y(u,v)$ and find $J = \partial(x,y)/\partial(u,v)$.",
                r"$f_{U,V} = f_{X,Y}\big(x(u,v), y(u,v)\big)\,\lvert J\rvert$ on the image of the support.",
                r"Integrate $v$ out to get $f_U$.",
            ],
            size=th.SIZE_SMALL, width=6.4,
        )
        ratio = kit.Derivation(
            [
                r"Z = X/Y,\; W = Y:\quad x = zw,\; y = w,\; J = w",
                r"f_Z(z) &= \int_{-\infty}^{\infty} \lvert w\rvert\, f_{X,Y}(zw, w)\,dw",
                r"&= \int \frac{\lvert w\rvert}{2\pi}\, e^{-w^2(1+z^2)/2}\,dw",
                r"&= \frac{1}{\pi(1+z^2)}",
            ],
            size=th.SIZE_MATH_SMALL - 4, buff=0.3,
        )
        cap = kit.prose(r"$X, Y$ independent $N(0,1)$: the ratio is standard Cauchy, and has no mean.",
                        size=th.SIZE_LABEL, color=self.color, width=6.4)
        right = VGroup(ratio, cap).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(steps, right).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "To find the density of one function of two variables, add a second function. "
            "Choose it so the pair is one-to-one. "
            "Solve for x and y, and compute the Jacobian. "
            "The joint density of the pair is the old one times the absolute Jacobian, on the image of the support. "
            "Then integrate the auxiliary variable out. "
            "For a ratio, take the auxiliary variable to be Y. "
            "The Jacobian is w, and for two independent standard normals the integral evaluates to 1 over pi times 1 plus z squared. "
            "That is the standard Cauchy density, which has no mean."
        ) as t:
            self.play(FadeIn(steps[0]), run_time=0.8)
            t.wait_until("Solve for x")
            self.play(FadeIn(steps[1]), run_time=0.8)
            t.wait_until("The joint density")
            self.play(FadeIn(steps[2]), run_time=0.8)
            t.wait_until("Then integrate")
            self.play(FadeIn(steps[3]), run_time=0.8)
            t.wait_until("For a ratio")
            self.play(ratio.show(0), run_time=0.9)
            t.wait_until("The Jacobian is w")
            self.play(ratio.show(1), run_time=0.8)
            self.play(ratio.show(2), run_time=0.8)
            self.play(ratio.show(3), run_time=0.9)
            t.wait_until("That is the standard")
            self.play(FadeIn(cap), run_time=0.8)

    def beta_from_gammas(self):
        self.slide("beta-from-gammas", "Beta from two gammas",
                   book_section="s-two-variables-and-an-auxiliary-variable")
        setup = kit.prose(
            r"$X \sim \text{Gamma}(\alpha, \lambda)$, $Y \sim \text{Gamma}(\beta, \lambda)$ independent. "
            r"$U = X/(X+Y)$, $V = X+Y$.", size=th.SIZE_SMALL, width=11.0)
        inv = kit.formula(r"x = uv,\quad y = (1-u)v,\quad J = v", size=th.SIZE_MATH_SMALL)
        joint = kit.formula(
            r"f_{U,V}(u,v) =", r"\underbrace{\frac{u^{\alpha-1}(1-u)^{\beta-1}}{B(\alpha,\beta)}}_{\text{Beta}(\alpha,\beta)}",
            r"\cdot", r"\underbrace{\frac{\lambda^{\alpha+\beta}v^{\alpha+\beta-1}e^{-\lambda v}}{\Gamma(\alpha+\beta)}}_{\text{Gamma}(\alpha+\beta,\,\lambda)}",
            size=th.SIZE_MATH_SMALL - 4)
        joint[1].set_color(self.color)
        joint[3].set_color(self.colors[1])
        supp = kit.prose(r"$0 < u < 1$ and $v > 0$: a rectangle.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        concl = kit.prose(r"$U \sim \text{Beta}(\alpha,\beta)$, $V \sim \text{Gamma}(\alpha+\beta,\lambda)$, independent. "
                          r"The rate $\lambda$ drops out.", size=th.SIZE_BODY, width=11.0)
        col = VGroup(setup, inv, joint, supp, concl).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Here is the recipe at work. "
            "Take two independent gammas with the same rate, and let U be the proportion X over X plus Y, with V their total. "
            "The inverse is x equals u v and y equals 1 minus u, times v. "
            "The Jacobian is v. "
            "Substituting, the joint density splits into a beta density in u times a gamma density in v. "
            "The support is a rectangle, so the two factors are independent marginals. "
            "The proportion is beta, the total is gamma, and the common rate drops out of the proportion entirely."
        ) as t:
            self.play(FadeIn(setup), run_time=0.9)
            t.wait_until("The inverse is")
            self.play(FadeIn(inv), run_time=0.9)
            t.wait_until("Substituting")
            self.play(FadeIn(joint[0]), run_time=0.7)
            self.play(FadeIn(joint[1]), FadeIn(joint[2]), run_time=0.9)
            self.play(FadeIn(joint[3]), run_time=0.9)
            t.wait_until("The support is a rectangle")
            self.play(FadeIn(supp), run_time=0.7)
            t.wait_until("The proportion is beta")
            self.play(FadeIn(concl), run_time=0.9)

    def box_muller(self):
        self.slide("box-muller", "Box–Muller: run the map backwards",
                   book_section="s-two-variables-and-an-auxiliary-variable")
        r = kit.rng(1003)
        u1, u2 = r.uniform(size=260), r.uniform(size=260)
        s = -2 * np.log(u1)
        theta = 2 * np.pi * u2
        zx, zy = np.sqrt(s) * np.cos(theta), np.sqrt(s) * np.sin(theta)
        sq = kit.axes([0, 1, 0.5], [0, 1, 0.5], width=3.4, height=3.4, x_numbers=[0, 1], y_numbers=[0, 1])
        pl = kit.axes([-3, 3, 1], [-3, 3, 1], width=3.4, height=3.4, x_numbers=[-3, 0, 3], y_numbers=[-3, 0, 3])
        sq_lab = kit.math_label(r"(U_1, U_2)\ \text{uniform}", size=th.SIZE_LABEL, color=self.colors[1])
        pl_lab = kit.math_label(r"(X, Y)\ \text{standard normal}", size=th.SIZE_LABEL, color=self.color)
        left = VGroup(sq, sq_lab).arrange(DOWN, buff=0.3)
        right = VGroup(pl, pl_lab).arrange(DOWN, buff=0.3)
        mid = VGroup(
            kit.formula(r"S = -2\ln U_1", size=th.SIZE_MATH_SMALL - 4),
            kit.formula(r"\Theta = 2\pi U_2", size=th.SIZE_MATH_SMALL - 4),
            kit.formula(r"X = \sqrt S\cos\Theta", size=th.SIZE_MATH_SMALL - 4),
            kit.formula(r"Y = \sqrt S\sin\Theta", size=th.SIZE_MATH_SMALL - 4),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        row = VGroup(left, mid, right).arrange(RIGHT, buff=0.55)
        facts = kit.prose(r"Forwards: $S$ exponential (mean 2), $\Theta$ uniform, independent; Jacobian $\tfrac12$.",
                          size=th.SIZE_LABEL, color=th.INK_3, width=None)
        col = VGroup(row, facts).arrange(DOWN, buff=0.4)
        self.place(col)
        src = kit.scatter(sq, u1, u2, color=self.colors[1], radius=0.04)
        keep = (np.abs(zx) <= 3) & (np.abs(zy) <= 3)  # points beyond the axes would sit outside the frame
        dst = kit.scatter(pl, zx[keep], zy[keep], color=self.color, radius=0.04)
        with self.narrate(
            "The same idea gives a way to simulate normals. "
            "Take two independent standard normals and change to S, the sum of their squares, and the angle theta. "
            "The Jacobian is a half, and the joint density factors. "
            "S is exponential with mean 2, theta is uniform, and they are independent. "
            "Run the map backwards. "
            "Draw two uniforms. "
            "Set S to minus 2 log U one, and theta to 2 pi U two. "
            "Then root S cosine theta, and root S sine theta, are two independent standard normals."
        ) as t:
            self.play(Create(sq), FadeIn(sq_lab), run_time=0.8)
            t.wait_until("The Jacobian is a half")
            self.play(FadeIn(facts), run_time=0.8)
            t.wait_until("Run the map backwards")
            self.play(LaggedStart(*[FadeIn(d) for d in src], lag_ratio=0.01), run_time=1.0)
            t.wait_until("Set S to")
            self.play(FadeIn(mid[0]), FadeIn(mid[1]), run_time=0.9)
            t.wait_until("Then root S")
            self.play(FadeIn(mid[2]), FadeIn(mid[3]), Create(pl), FadeIn(pl_lab), run_time=0.9)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dst], lag_ratio=0.01), run_time=1.6)

    def convolution(self):
        self.slide("convolution", "Convolution for sums", book_section="s-convolution-for-sums")
        f = kit.callout(
            "result",
            kit.formula(r"f_Z(z) = \int_{-\infty}^{\infty} f_X(x)\,f_Y(z-x)\,dx", size=th.SIZE_MATH_SMALL),
            self.tier, title=r"Independent $X$ and $Y$, $Z = X + Y$", width=7.2,
        )
        disc = kit.formula(r"p_Z(z) = \sum_k p_X(k)\,p_Y(z-k)", size=th.SIZE_MATH_SMALL)
        ex = kit.formula(r"\text{Exp}(\lambda) * \text{Exp}(\lambda):\quad f_Z(z) = \lambda^2 z e^{-\lambda z}",
                         size=th.SIZE_MATH_SMALL - 4, color=th.INK_2)
        ex2 = kit.prose(r"That is Gamma$(2,\lambda)$. Two Poisson pmfs give Poisson$(\lambda_1+\lambda_2)$.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=7.0)
        text = VGroup(f, disc, ex, ex2).arrange(DOWN, buff=0.35, aligned_edge=LEFT)

        r = kit.rng(1004)
        z = r.uniform(size=4000) + r.uniform(size=4000)
        edges = np.arange(0, 2.001, 0.1)
        counts, _ = np.histogram(z, bins=edges)
        ax = kit.axes([0, 2, 0.5], [0, 1.2, 0.5], width=4.4, height=3.0, show_y_axis=False,
                      x_numbers=[0, 1, 2], x_label="z")
        hist = kit.bars(ax, edges, counts / (len(z) * 0.1), color=self.colors[1], fill_opacity=0.3)
        tri = ax.plot(lambda v: v if v <= 1 else 2 - v, x_range=[0, 2, 0.01], color=self.color,
                      stroke_width=th.STROKE_CURVE)
        lab = kit.prose(r"$z$ on $(0,1)$, $2 - z$ on $(1,2)$", size=th.SIZE_LABEL, color=self.color, width=None)
        cap = kit.prose(r"Two Uniform$(0,1)$ variables.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        plot = VGroup(VGroup(ax, hist, tri), lab, cap).arrange(DOWN, buff=0.25)
        row = VGroup(text, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "For a sum, take the auxiliary variable to be X. "
            "The Jacobian is 1, and for independent variables the integral is a convolution. "
            "In the discrete case it is a sum over k. "
            "For two uniforms on 0 to 1, the integrand is 1 on a window that grows and then shrinks. "
            "The result is z on the first piece and 2 minus z on the second: a triangle. "
            "For two exponentials, the integral is lambda squared times z times e to the minus lambda z, a gamma with shape 2. "
            "Convolution always works."
        ) as t:
            self.play(FadeIn(f, shift=UP * 0.1), run_time=0.9)
            t.wait_until("In the discrete case")
            self.play(FadeIn(disc), run_time=0.8)
            t.wait_until("For two uniforms")
            self.play(Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.04),
                      FadeIn(cap), run_time=1.4)
            t.wait_until("The result is z")
            self.play(Create(tri), FadeIn(lab), run_time=1.2)
            t.wait_until("For two exponentials")
            self.play(FadeIn(ex), FadeIn(ex2), run_time=1.0)

    def pgf(self):
        self.slide("pgf", "Probability generating functions",
                   book_section="s-probability-generating-functions")
        defn = kit.callout(
            "definition",
            kit.formula(r"G_X(s) = \mathbb{E}[s^X] = \sum_{k=0}^{\infty} p_X(k)\,s^k, \quad \lvert s\rvert \le 1",
                        size=th.SIZE_MATH_SMALL),
            self.tier, title=r"pgf of $X$ on $\{0, 1, 2, \dots\}$", width=11.5,
        )
        facts = VGroup(
            kit.formula(r"G_X'(1) = \mathbb{E}[X]", size=th.SIZE_MATH_SMALL - 4),
            kit.formula(r"G_X''(1) = \mathbb{E}[X(X-1)]", size=th.SIZE_MATH_SMALL - 4),
            kit.formula(r"G_{X+Y}(s) = G_X(s)\,G_Y(s)", size=th.SIZE_MATH_SMALL - 4),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        tab = kit.table(
            [
                ["Bernoulli$(p)$", r"$1 - p + ps$"],
                ["Binomial$(n,p)$", r"$(1 - p + ps)^n$"],
                ["Poisson$(\\lambda)$", r"$e^{\lambda(s-1)}$"],
                ["Geometric$(p)$ on $\\{1,2,\\dots\\}$", r"$ps/[1-(1-p)s]$"],
            ],
            header=["Distribution", r"pgf $G_X(s)$"], size=th.SIZE_LABEL + 2, col_gap=0.5,
        )
        lower = VGroup(facts, tab).arrange(RIGHT, buff=0.7)
        col = VGroup(defn, lower).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "For a count taking values 0, 1, 2 and so on, the probability generating function stores the pmf as coefficients. "
            "Its first derivative at 1 is the mean, and its second is the mean of X times X minus 1. "
            "For independent X and Y, the pgf of the sum is the product of the pgfs. "
            "The counting families have short pgfs. "
            "A binomial is a sum of n Bernoulli trials because its pgf is the nth power of theirs."
        ) as t:
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Its first derivative")
            self.play(FadeIn(facts[0]), run_time=0.7)
            self.play(FadeIn(facts[1]), run_time=0.7)
            t.wait_until("For independent X and Y")
            self.play(FadeIn(facts[2]), run_time=0.8)
            t.wait_until("The counting families")
            self.play(FadeIn(tab), run_time=1.0)
            t.wait_until("A binomial is")
            self.play(Circumscribe(tab.cells[2][1], color=self.color, buff=0.1), run_time=1.0)

    def random_sums(self):
        self.slide("random-sums", "Random sums and thinning", book_section="s-random-sums")
        setup = kit.prose(r"$S = X_1 + \dots + X_N$, with $X_i$ i.i.d., $N$ a count independent of them, and $S = 0$ when $N = 0$.",
                          size=th.SIZE_SMALL, width=11.0)
        comp = kit.formula(r"G_S(s) = G_N\big(G_X(s)\big), \qquad M_S(t) = G_N\big(M_X(t)\big)",
                           size=th.SIZE_MATH_SMALL)
        mom = kit.formula(
            r"\mathbb{E}[S] = \mathbb{E}[N]\,\mathbb{E}[X], \qquad \operatorname{Var}(S) = \mathbb{E}[N]\operatorname{Var}(X) + \operatorname{Var}(N)\,\mathbb{E}[X]^2",
            size=th.SIZE_MATH_SMALL - 6)
        thin = kit.formula(r"N \sim \text{Poisson}(\lambda),\ X_i \sim \text{Bernoulli}(p):\quad e^{\lambda(1-p+ps-1)} = e^{\lambda p(s-1)}",
                           size=th.SIZE_MATH_SMALL - 6, color=self.color)
        thin_note = kit.prose(r"Thinning: $S \sim \text{Poisson}(\lambda p)$.", size=th.SIZE_BODY, color=self.color,
                              width=None)
        col = VGroup(setup, comp, mom, thin, thin_note).arrange(DOWN, buff=0.38)
        self.place(col)
        with self.narrate(
            "Next, take a sum with a random number of terms. "
            "Condition on the count. "
            "Given n terms, the pgf is the pgf of one term, to the power n. "
            "Averaging over n puts the pgf of the terms inside the pgf of the count. "
            "The mean is the mean count times the mean term. "
            "The variance adds the spread of each term to the spread in how many terms there are. "
            "Let the count be Poisson lambda, and each term a Bernoulli trial. "
            "The composition is e to the lambda p times s minus 1, so S is Poisson with mean lambda p. "
            "That is thinning: keep each arrival with probability p, and the kept arrivals are still Poisson."
        ) as t:
            self.play(FadeIn(setup), run_time=0.9)
            t.wait_until("Condition on the count")
            self.play(Write(comp), run_time=1.6)
            t.wait_until("The mean is the mean")
            self.play(FadeIn(mom), run_time=1.2)
            t.wait_until("Let the count be")
            self.play(FadeIn(thin), run_time=1.2)
            t.wait_until("That is thinning")
            self.play(FadeIn(thin_note), run_time=0.8)

    def mgf_identifiers(self):
        self.slide("mgf-identifiers", "The mgf as an identifier",
                   book_section="s-moment-generating-functions-as-identifiers")
        how = kit.prose(r"Multiply the mgfs, then recognise the product. Uniqueness does the rest.",
                        size=th.SIZE_SMALL, width=None)
        tab = kit.table(
            [
                [r"Binomial$(n_i, p)$, common $p$", r"Binomial$(\sum n_i, p)$"],
                [r"Poisson$(\lambda_i)$", r"Poisson$(\sum\lambda_i)$"],
                [r"$N(\mu_i, \sigma_i^2)$, weights $a_i$", r"$N(\sum a_i\mu_i, \sum a_i^2\sigma_i^2)$"],
                [r"Gamma$(\alpha_i, \lambda)$, common $\lambda$", r"Gamma$(\sum\alpha_i, \lambda)$"],
                [r"$\chi^2_{k_i}$", r"$\chi^2_{\sum k_i}$"],
            ],
            header=["Independent terms", "Sum"], size=th.SIZE_LABEL + 2, col_gap=0.8,
        )
        scale = kit.formula(r"M_{cX}(t) = M_X(ct) \;\Rightarrow\; X \sim \text{Gamma}(\alpha,\lambda):\ 2\lambda X \sim \chi^2_{2\alpha}",
                            size=th.SIZE_MATH_SMALL - 6, color=self.color)
        col = VGroup(how, tab, scale).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "The mgf method has two steps. "
            "Multiply the mgfs of the independent terms, then recognise the product as the mgf of a named family. "
            "These families are closed under independent sums. "
            "The condition matters: the mgf is a product of the right shape only when the rate, or the success probability, is shared. "
            "The mgf also handles a change of scale. "
            "It shows that 2 lambda times a gamma variable is chi-square with 2 alpha degrees of freedom, "
            "which turns a total of exponential waiting times into a pivot for exact intervals."
        ) as t:
            self.play(FadeIn(how), run_time=0.8)
            t.wait_until("These families")
            self.play(FadeIn(tab.rules), FadeIn(tab.cells[0][0]), FadeIn(tab.cells[0][1]), run_time=0.8)
            for i in range(1, 6):
                self.play(FadeIn(tab.cells[i][0]), FadeIn(tab.cells[i][1]), run_time=0.45)
            t.wait_until("The condition matters")
            self.play(Circumscribe(tab.cells[4][0], color=self.color, buff=0.1), run_time=1.0)
            t.wait_until("The mgf also handles")
            self.play(FadeIn(scale), run_time=1.0)

    def cauchy_average(self):
        self.slide("cauchy-average", "When averaging buys nothing",
                   book_section="s-moment-generating-functions-as-identifiers")
        cf = kit.formula(r"\varphi_X(t) = \mathbb{E}\big[e^{itX}\big]", r"\;\;\text{exists for every distribution}",
                         size=th.SIZE_MATH_SMALL - 4)
        cau = kit.formula(r"\varphi(t/n)^n = \big(e^{-\lvert t\rvert/n}\big)^n = e^{-\lvert t\rvert}",
                          size=th.SIZE_MATH_SMALL, color=self.color)
        r1 = kit.rng(2)
        cauchy = np.cumsum(r1.standard_cauchy(2000)) / np.arange(1, 2001)
        r2 = kit.rng(1005)
        normal = np.cumsum(r2.normal(size=2000)) / np.arange(1, 2001)
        ax = kit.axes([0, 2000, 500], [-5, 5, 5], width=6.6, height=3.4, x_numbers=[0, 1000, 2000],
                      y_numbers=[-5, 0, 5], x_label="n")
        idx = np.unique(np.round(np.geomspace(1, 2000, 400)).astype(int))
        cpath = VMobject(color=self.color, stroke_width=3)
        cpath.set_points_as_corners([ax.c2p(i, cauchy[i - 1]) for i in idx])
        npath = VMobject(color=self.colors[1], stroke_width=3)
        npath.set_points_as_corners([ax.c2p(i, normal[i - 1]) for i in idx])
        key = kit.legend([(r"\text{Cauchy running mean}", self.color), (r"\text{Normal running mean}", self.colors[1])],
                         size=th.SIZE_LABEL - 2)
        key.move_to(ax.c2p(1250, 3.9))
        plot = VGroup(ax, cpath, npath, key)
        left = VGroup(cf, cau).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        concl = kit.prose(r"The mean of $n$ standard Cauchy variables is standard Cauchy.", size=th.SIZE_SMALL,
                          color=th.INK_2, width=4.6)
        left = VGroup(left, concl).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The mgf fails for heavy tails, because the expectation can be infinite for every t other than 0. "
            "The characteristic function repairs this. "
            "It exists for every distribution, it determines the distribution, and it multiplies over independent sums. "
            "The standard Cauchy has characteristic function e to the minus the size of t. "
            "The mean of n copies has this function with t over n, raised to the power n. "
            "So the average of Cauchy observations is exactly as spread out as one observation. "
            "The Cauchy running mean lurches whenever a huge value arrives, while the normal running mean settles at 0."
        ) as t:
            self.play(FadeIn(cf), run_time=1.0)
            t.wait_until("The standard Cauchy has")
            self.play(Write(cau), run_time=1.4)
            t.wait_until("So the average")
            self.play(FadeIn(concl), run_time=0.8)
            t.wait_until("The Cauchy running mean")
            self.play(Create(ax), FadeIn(key), run_time=0.8)
            self.play(Create(cpath), Create(npath), run_time=2.4, rate_func=linear)

    def assumptions(self):
        self.slide("assumptions", "Assumptions and when they fail", book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets(
            [
                r"\textbf{Monotone, non-zero derivative.} Otherwise use the cdf method or the sum over preimages.",
                r"\textbf{Support of the image.} Transform the support too.",
                r"\textbf{Independence} for convolution and for products of transforms.",
                r"\textbf{Matching parameters.} Gammas: one rate. Binomials: one $p$.",
                r"\textbf{$N$ independent of the terms} in a random sum.",
                r"\textbf{An mgf near 0.} Otherwise use the characteristic function.",
            ],
            size=th.SIZE_SMALL, width=11.2, buff=0.3,
        )
        self.place(rows)
        with self.narrate(
            "Each tool has a condition. "
            "The change of variable formula needs a monotone map with a non-zero derivative. "
            "The Jacobian formula holds only on the image of the support, and forgetting to transform the support is the most common error. "
            "Convolution and products of transforms need independence. "
            "Reproductive families need matching parameters. "
            "A random sum needs the count independent of the terms. "
            "And the mgf needs to exist in an interval around 0."
        ) as t:
            t.wait_until("The change of variable")
            self.play(*kit.build(rows)[:1], run_time=0.7)
            t.wait_until("The Jacobian formula")
            self.play(*kit.build(rows)[1:2], run_time=0.7)
            t.wait_until("Convolution and products")
            self.play(*kit.build(rows)[2:3], run_time=0.7)
            t.wait_until("Reproductive families")
            self.play(*kit.build(rows)[3:4], run_time=0.7)
            t.wait_until("A random sum needs")
            self.play(*kit.build(rows)[4:5], run_time=0.7)
            t.wait_until("And the mgf")
            self.play(*kit.build(rows)[5:6], run_time=0.7)

    def worked_example(self):
        self.slide("insurer-payout", "A worked example: the insurer's payout", book_section="s-a-worked-example")
        setup = kit.prose(
            r"$N \sim \text{Poisson}(4)$ claims a month, each $\text{Exponential}$ with mean 2 (thousand rupees).",
            size=th.SIZE_LABEL + 2, width=5.6)
        mom = kit.formula(r"\mathbb{E}[S] = 4\times 2 = 8", size=th.SIZE_MATH_SMALL - 4)
        var = kit.formula(r"\operatorname{Var}(S) = 4\times 4 + 4\times 2^2 = 32", size=th.SIZE_MATH_SMALL - 4)
        sd = kit.formula(r"\text{SD}(S) = \sqrt{32} \approx 5.66", size=th.SIZE_MATH_SMALL - 4)
        atom = kit.prose(r"Atom: $P(S = 0) = e^{-4} \approx 0.0183$, a point mass", size=th.SIZE_LABEL + 2, color=self.colors[1], width=None)
        tail_txt = kit.prose(r"$P(S > 15) = 0.1156$", size=th.SIZE_LABEL + 2, color=self.color, width=None)
        norm_txt = kit.prose(r"Normal approximation: $0.108$, too small.", size=th.SIZE_LABEL + 2, color=th.INK_3,
                             width=None)
        left = VGroup(setup, mom, var, sd, atom, tail_txt, norm_txt).arrange(DOWN, buff=0.28, aligned_edge=LEFT)

        ks = np.arange(1, 80)

        def exact(x):
            return float(np.sum(stats.poisson.pmf(ks, 4) * stats.gamma.pdf(x, a=ks, scale=2.0)))

        ax = kit.axes([0, 30, 5], [0, 0.1, 0.05], width=6.2, height=3.4, show_y_axis=False,
                      x_numbers=[0, 10, 20, 30], x_label="s")
        dens = kit.density(ax, exact, x_range=[0.05, 30], color=self.color, fill_opacity=0.1)
        shade = kit.tail(ax, dens.curve, 15, 30, color=th.BAD)
        normc = ax.plot(lambda v: stats.norm.pdf(v, 8, 32 ** 0.5), x_range=[0, 30, 0.1], color=th.INK_4,
                        stroke_width=3)
        # The atom is a probability, not a density height: a marker on the axis, never a bar.
        spike = Square(side_length=0.2, color=self.colors[1], fill_opacity=1, stroke_width=0).move_to(ax.c2p(0, 0))
        spike_dot = kit.prose(r"Square at $s=0$: the atom, a probability, not a height.", size=th.SIZE_LABEL - 2,
                              color=self.colors[1], width=3.6).move_to(ax.c2p(21.5, 0.062))
        key = kit.legend([(r"\text{exact density of } S", self.color), (r"\text{normal, same mean and sd}", th.INK_4)],
                         size=th.SIZE_LABEL - 2)
        key.move_to(ax.c2p(21, 0.088))
        plot = VGroup(ax, dens, shade, normc, spike, spike_dot, key)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "An insurer receives a Poisson number of claims a month, with mean 4. "
            "Each claim is exponential with mean 2, in thousands of rupees. "
            "The random sum formulas give a mean payout of 8. "
            "The variance is 4 times 4, plus 4 times 2 squared, which is 32. "
            "The standard deviation is about 5.66. "
            "It has an atom at 0: a point mass of probability e to the minus 4, about 0.0183, which is a probability and not a density height. Elsewhere it has a density. "
            "For the tail, condition on the number of claims. "
            "Weighting those tails by the Poisson probabilities gives 0.1156 for the chance of paying out more than 15. "
            "A normal approximation gives 0.108, which understates the risk. "
            "The payout is skewed to the right, so reserves set from the normal curve are too small."
        ) as t:
            self.play(FadeIn(setup), run_time=0.8)
            t.wait_until("The random sum formulas")
            self.play(FadeIn(mom), run_time=0.7)
            t.wait_until("The variance is")
            self.play(FadeIn(var), run_time=0.8)
            t.wait_until("The standard deviation")
            self.play(FadeIn(sd), run_time=0.7)
            t.wait_until("It has an atom")
            self.play(Create(ax), FadeIn(spike), FadeIn(spike_dot), FadeIn(atom), run_time=1.0)
            self.play(Create(dens.curve), FadeIn(dens.area), run_time=1.4)
            t.wait_until("For the tail")
            self.play(FadeIn(shade), run_time=0.8)
            t.wait_until("Weighting those tails")
            self.play(FadeIn(tail_txt), run_time=0.8)
            t.wait_until("A normal approximation")
            self.play(Create(normc), FadeIn(key), FadeIn(norm_txt), run_time=1.2)
