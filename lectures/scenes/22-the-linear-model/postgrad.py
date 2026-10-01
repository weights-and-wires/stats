"""Chapter 22, postgraduate tier: least squares as projection, and its distribution theory.

Teaches from content/chapters/22-the-linear-model/postgrad.md. Numbers
(checked with numpy/scipy), using the fertiliser design from the school and
undergraduate tiers (n = 12, three groups of four, A as baseline, p = 3):
H is symmetric and idempotent, tr H = 3, every h_ii = 0.25, rank(I - H) = 9,
max |H(I - H)| < 1e-16. For y = (10, 12, 11, 13, 14, 16, 15, 15, 9, 11, 10, 8):
with C picking out the two indicator coefficients, (C b)'[C (X'X)^{-1} C']^{-1}
(C b) = 62, so F = (62/2)/(12/9) = 23.25, matching RSS_reduced - RSS_full =
74 - 12 = 62. Full-indicator parameterisation (intercept plus three
indicators): rank 3 of 4 columns. Three solutions of the normal equations:
Moore-Penrose (9, 2.5, 6, 0.5); beta_0 = 0 gives (0, 11.5, 15, 9.5);
alpha_A = 0 gives (11.5, 0, 3.5, -2). All give group means 11.5, 15, 9.5
and alpha_B - alpha_A = 3.5.

Simulations:
- seed 2211: beta = (11.5, 3.5, -2), sigma = 1.2, 20 000 fits. RSS/sigma^2
  has mean 9.07 and variance 17.95 (chi^2_9: 9 and 18). corr(beta-hat_1,
  RSS) = -0.003; sd(beta-hat_1) = 0.844 (theory 1.2 sqrt(0.5) = 0.849).
- seed 2213 (GLS): x = 1..20, sd(eps_i) = 0.5 x_i, V = diag(x^2), 20 000
  fits. Slope sd: OLS 0.251 (theory 0.253), GLS 0.145 (theory 0.145); both
  means 1.00.
- seed 2214 (cost of linearity): intercept-only model, n = 25, standard
  Laplace errors (variance 2), 20 000 samples. Mean (OLS) sd 0.282 (theory
  sqrt(2/25) = 0.283); median (the Laplace MLE, nonlinear) sd 0.234. Under
  normal errors with the same variance: mean sd 0.284, median sd 0.353.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

G = np.repeat([0, 1, 2], 4)
X_F = np.column_stack([np.ones(12), (G == 1) * 1.0, (G == 2) * 1.0])
BETA_F = np.array([11.5, 3.5, -2.0])


def plane_picture(origin, u, v, color, opacity=0.1):
    """A parallelogram standing for a subspace, drawn in screen coordinates."""
    corners = [origin, origin + u, origin + u + v, origin + v]
    return Polygon(*corners, fill_color=color, fill_opacity=opacity, stroke_color=color, stroke_width=2)


def right_angle(corner, up, along, size=0.22, color=th.INK_3):
    a = up / np.linalg.norm(up) * size
    b = along / np.linalg.norm(along) * size
    return VMobject(color=color, stroke_width=2).set_points_as_corners([corner + a, corner + a + b, corner + b])


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "The linear model, as geometry. How do you fit and test a relationship with many inputs at once?"
            )
        )
        self.three_questions()
        self.projection()
        self.hat_matrix()
        self.distribution()
        self.cochran()
        self.independence()
        self.general_hypothesis()
        self.estimability()
        self.gls()
        self.gauss_markov()
        self.cost_of_linear()
        self.conditions()
        self.closing_slide(
            [
                r"$\hat{\mathbf y} = H\mathbf y$: an orthogonal projection onto $\operatorname{col}(X)$.",
                r"$\hat{\boldsymbol\beta}$ is normal, $\operatorname{RSS}/\sigma^2 \sim \chi^2_{n-p}$, and the "
                r"two are independent.",
                r"Only estimable $c^\top\boldsymbol\beta$ survive rank deficiency.",
                r"Gauss-Markov is optimal within linear unbiased estimators only.",
            ],
            narration=(
                "Here is what to keep. Least squares is an orthogonal projection, and the hat matrix is that "
                "projection. "
                "Normal errors make beta hat normal and the residual sum of squares chi-square, and the "
                "orthogonal split of the data makes them independent, so t and F are exact. "
                "When X loses rank, only estimable combinations have a meaning. "
                "And Gauss-Markov is a real optimality result, inside the class of linear unbiased estimators. "
                "The next chapter keeps the linear predictor and lets the response be a count, or a yes or a no."
            ),
            stepping_up=(
                r"The research lecture lets $p$ grow with $n$, where least squares can interpolate and the "
                r"classical variance formula stops describing anything useful."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def three_questions(self):
        self.slide("three-questions", "Three questions, one idea", book_section="s-what-you-already-know")
        qs = kit.bullets(
            [
                r"Why is $\hat{\boldsymbol\beta}$ normal?",
                r"Why are the $t$ and $F$ statistics exact at every sample size, not only in the limit?",
                r"What happens when the columns of $X$ are linearly dependent?",
            ],
            size=th.SIZE_BODY,
            width=11.5,
            marker_color=self.color,
            buff=0.4,
        )
        answer = kit.callout("result", r"Least squares is a \textbf{projection}. All three answers follow from it.",
                             self.tier, title="One geometric idea", width=11.5)
        col = VGroup(qs, answer).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The undergraduate lecture fitted y equals X beta plus epsilon and stated the mean and variance of "
            "the estimator. "
            "It left three questions open. "
            "Why is beta hat normally distributed? "
            "Why do the t and F statistics have exact distributions at every sample size? "
            "And what happens when the columns of X are not linearly independent? "
            "One geometric idea answers all three: least squares is a projection."
        ) as t:
            for i, cue in enumerate(["Why is beta hat", "Why do the t", "And what happens"]):
                t.wait_until(cue)
                self.play(FadeIn(qs[i], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("One geometric idea")
            self.play(FadeIn(answer, shift=UP * 0.1), run_time=0.9)

    def projection(self):
        self.slide("projection", "Least squares as projection", book_section="s-least-squares-as-projection")
        o = np.array([-5.6, -2.3, 0])
        u = np.array([5.2, -0.7, 0])
        v = np.array([1.9, 1.5, 0])
        plane = plane_picture(o, u, v, self.color)
        foot = o + 0.62 * u + 0.55 * v
        tip = foot + np.array([0, 2.6, 0])
        origin_dot = Dot(o, radius=0.06, color=th.INK_3)
        y_vec = Arrow(o, tip, buff=0, color=th.INK, stroke_width=5, max_tip_length_to_length_ratio=0.06)
        fit = Arrow(o, foot, buff=0, color=self.color, stroke_width=5, max_tip_length_to_length_ratio=0.08)
        res = Arrow(foot, tip, buff=0, color=th.BAD, stroke_width=5, max_tip_length_to_length_ratio=0.12)
        corner = right_angle(foot, UP, -(foot - o))
        l_plane = kit.math_label(r"\operatorname{col}(X)", size=th.SIZE_BODY, color=self.color).move_to(
            o + 0.9 * u + 0.25 * v)
        l_y = kit.math_label(r"\mathbf y", size=th.SIZE_BODY, color=th.INK).next_to(tip, UP, buff=0.1)
        l_fit = kit.math_label(r"\hat{\mathbf y} = H\mathbf y", size=th.SIZE_SMALL, color=self.color).next_to(
            fit.get_center(), DOWN, buff=0.25)
        l_res = kit.math_label(r"\mathbf e = (I-H)\mathbf y", size=th.SIZE_SMALL, color=th.BAD).next_to(
            res, RIGHT, buff=0.15)
        pic = VGroup(plane, origin_dot, y_vec, fit, res, corner, l_plane, l_y, l_fit, l_res)
        text = VGroup(
            kit.formula(r"\min_{\boldsymbol\beta}\ \lVert \mathbf y - X\boldsymbol\beta\rVert^2",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"$X\boldsymbol\beta$ ranges over exactly $\operatorname{col}(X)$, a subspace of "
                      r"dimension $p$. So the fit is the point of that subspace closest to $\mathbf y$.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(pic, text).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Think of the data vector y as a point in n-dimensional space. "
            "As beta ranges over all of p-dimensional space, X beta ranges over exactly the column space of X, "
            "a subspace of dimension p. "
            "So minimising the distance from y to X beta means finding the point of that subspace closest to y. "
            "That point is the fitted vector, y hat. "
            "The residual runs from y hat up to y, and it meets the subspace at a right angle. "
            "The fitted values and the residuals are orthogonal."
        ) as t:
            self.play(FadeIn(origin_dot), GrowArrow(y_vec), FadeIn(l_y), run_time=1.0)
            t.wait_until("As beta ranges")
            self.play(FadeIn(plane), FadeIn(l_plane), FadeIn(text[0]), run_time=1.2)
            t.wait_until("So minimising")
            self.play(FadeIn(text[1]), run_time=0.8)
            t.wait_until("That point is")
            self.play(GrowArrow(fit), FadeIn(l_fit), run_time=1.0)
            t.wait_until("The residual runs")
            self.play(GrowArrow(res), FadeIn(l_res), Create(corner), run_time=1.2)

    def hat_matrix(self):
        self.slide("hat-matrix", "The hat matrix is an orthogonal projection",
                   book_section="s-least-squares-as-projection")
        d = kit.Derivation(
            [
                r"H &= X(X^\top X)^{-1}X^\top",
                r"H^\top &= H, \qquad H^2 = H",
                r"(I-H)^2 &= I-H, \qquad H(I-H) = 0",
                r"\operatorname{tr} H &= \operatorname{rank}(X) = p",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
            dim=False,
        )
        notes = VGroup(*[kit.prose(n, size=th.SIZE_LABEL, color=self.color, width=3.7) for n in [
            r"hat matrix: $\hat{\mathbf y}=H\mathbf y$",
            r"symmetric and idempotent",
            r"residuals use $I-H$",
            r"$p$ dimensions used in the fit",
        ]])
        for n, line in zip(notes, d.lines):
            n.next_to(line, RIGHT, buff=0.45)
        check = kit.prose(r"Fertiliser design, $n = 12$, $p = 3$: $\operatorname{tr} H = 3$, and every "
                          r"$h_{ii} = 0.25$.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        check.next_to(d, DOWN, buff=0.5).align_to(d, LEFT)
        self.place(VGroup(d, notes, check))
        with self.narrate(
            "The fitted vector is H times y, where H is X, times X transpose X inverse, times X transpose: the "
            "hat matrix. "
            "H is symmetric, and H squared is H. "
            "That pair of facts is exactly what makes it an orthogonal projection: applying it twice does nothing "
            "new. "
            "The residuals come from I minus H, which is also symmetric and idempotent, and H times I minus H is "
            "zero. "
            "The trace of H equals the rank of X, which is p. "
            "So p degrees of freedom used up in fitting is a literal count of dimensions. "
            "For the fertiliser design, the trace is 3, and every plant has leverage one quarter."
        ) as t:
            self.play(d.show(0), FadeIn(notes[0]), run_time=1.2)
            t.wait_until("H is symmetric")
            self.play(d.show(1), FadeIn(notes[1]), run_time=1.0)
            t.wait_until("The residuals come")
            self.play(d.show(2), FadeIn(notes[2]), run_time=1.0)
            t.wait_until("The trace of H")
            self.play(d.show(3), FadeIn(notes[3]), run_time=1.0)
            t.wait_until("For the fertiliser")
            self.play(FadeIn(check), run_time=0.8)

    def distribution(self):
        self.slide("distribution", "Normal coefficients, chi-square residuals",
                   book_section="s-distribution-theory-cochran-s-theorem")
        d = kit.Derivation(
            [
                r"\hat{\boldsymbol\beta} &\sim N\big(\boldsymbol\beta,\ \sigma^2(X^\top X)^{-1}\big)",
                r"\operatorname{RSS} &= \mathbf y^\top(I-H)\mathbf y = \boldsymbol\varepsilon^\top(I-H)"
                r"\boldsymbol\varepsilon",
                r"\operatorname{RSS}/\sigma^2 &\sim \chi^2_{n-p}",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.5,
        )
        why = kit.prose(r"$(I-H)X = 0$ removes $X\boldsymbol\beta$; $I-H$ is idempotent of rank $n-p$.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=5.6)
        left = VGroup(d, why).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        r = kit.rng(2211)
        sigma, reps = 1.2, 20000
        Ys = BETA_F @ X_F.T + r.normal(0, sigma, size=(reps, 12))
        B = Ys @ X_F @ np.linalg.inv(X_F.T @ X_F)
        q = ((Ys - B @ X_F.T) ** 2).sum(axis=1) / sigma ** 2
        edges = np.arange(0, 30.01, 1.0)
        ax = kit.axes([0, 30, 5], [0, 0.12, 0.04], width=5.6, height=3.0, show_y_axis=False,
                      x_numbers=[0, 5, 10, 15, 20, 25, 30], x_label=r"\operatorname{RSS}/\sigma^2")
        hist = kit.bars(ax, edges, np.histogram(q, bins=edges)[0] / (reps * 1.0), color=self.color, fill_opacity=0.3)
        chi = kit.density(ax, lambda x: stats.chi2.pdf(x, 9), x_range=[0.01, 30], color=self.color, fill_opacity=0)
        tag = kit.math_label(r"\chi^2_9", size=th.SIZE_SMALL, color=self.color).move_to(ax.c2p(15, 0.08))
        cap = kit.prose(r"Fertiliser design, 20{,}000 simulated fits: $n - p = 9$.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=5.6)
        right = VGroup(cap, VGroup(ax, hist, chi, tag)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Now add normal errors, so y is normal with mean X beta and variance σ² times the identity. "
            "Beta hat is a linear function of y, so it is normal, with mean beta and variance σ² times X "
            "transpose X inverse. "
            "For the residual sum of squares, I minus H kills X beta, leaving a quadratic form in the errors "
            "alone. "
            "I minus H is idempotent with rank n minus p, and a standard result on normal quadratic forms "
            "makes RSS over σ² chi-square with n minus p degrees of freedom. "
            "Simulate the fertiliser design twenty thousand times: the histogram sits on chi-square with 9."
        ) as t:
            t.wait_until("Beta hat is a linear")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("For the residual")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("I minus H is idempotent")
            self.play(d.show(2), FadeIn(why), run_time=1.2)
            t.wait_until("Simulate the fertiliser")
            self.play(FadeIn(cap), Create(ax), run_time=0.7)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.4)
            self.play(Create(chi.curve), FadeIn(tag), run_time=0.9)

    def cochran(self):
        self.slide("cochran", "Cochran's theorem", book_section="s-distribution-theory-cochran-s-theorem")
        thm = kit.callout(
            "theorem",
            r"If $\mathbf z \sim N(\mathbf 0, I_n)$ and $I = P_1 + \dots + P_m$ with each $P_i$ symmetric and "
            r"idempotent and $P_iP_j = 0$ for $i \ne j$, then the $\mathbf z^\top P_i\mathbf z$ are independent, "
            r"with $\mathbf z^\top P_i \mathbf z \sim \chi^2_{\operatorname{rank}(P_i)}$.",
            self.tier,
            title="Cochran's theorem",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        n, p = 12, 3
        boxes = VGroup(*[Square(side_length=0.62, stroke_color=th.INK_3, stroke_width=2, fill_color=th.CANVAS,
                                fill_opacity=1) for _ in range(n)]).arrange(RIGHT, buff=0.08)
        names = VGroup(*[kit.math_label(rf"w_{{{i + 1}}}", size=th.SIZE_LABEL - 2, color=th.INK_2).move_to(b)
                         for i, b in enumerate(boxes)])
        strip = VGroup(boxes, names)
        b1 = Brace(boxes[:p], DOWN, color=self.color)
        b2 = Brace(boxes[p:], DOWN, color=self.colors[1])
        t1 = kit.math_label(r"\mathbf z^\top H\mathbf z = \textstyle\sum_{1}^{p} w_i^2 \sim \chi^2_p",
                            size=th.SIZE_LABEL, color=self.color).next_to(b1, DOWN, buff=0.12)
        t2 = kit.math_label(r"\mathbf z^\top (I-H)\mathbf z = \textstyle\sum_{p+1}^{n} w_i^2 \sim \chi^2_{n-p}",
                            size=th.SIZE_LABEL, color=self.colors[1]).next_to(b2, DOWN, buff=0.12)
        rot = kit.prose(r"In an orthonormal basis that diagonalises $H$ and $I-H$ together, "
                        r"$\mathbf w = Q^\top\mathbf z$ is still $N(\mathbf 0, I_n)$.", size=th.SIZE_SMALL,
                        color=th.INK_2, width=None)
        pic = VGroup(rot, VGroup(strip, b1, b2, t1, t2)).arrange(DOWN, buff=0.35)
        col = VGroup(thm, pic).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Cochran's theorem supplies those chi-square laws. "
            "Split the identity into symmetric idempotent pieces that multiply to zero in pairs. "
            "For a standard normal vector z, the quadratic forms are then independent chi-squares, each with the "
            "rank of its piece as degrees of freedom. "
            "The one step that carries the proof: complementary projections are diagonalised by the same "
            "orthonormal basis. "
            "Rotate z into that basis, and it is still standard normal. "
            "The quadratic form for H is a sum of squares over the first p coordinates, and the form for I minus "
            "H is a sum over the other n minus p. "
            "Disjoint blocks of independent coordinates are independent. "
            "With H and I minus H, this gives RSS over σ² as chi-square with n minus p."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)
            t.wait_until("The one step")
            self.play(FadeIn(strip), run_time=0.8)
            t.wait_until("Rotate z")
            self.play(FadeIn(rot), run_time=0.7)
            t.wait_until("The quadratic form for H")
            self.play(boxes[:p].animate.set_fill(th.tint(self.color, 0.25)), GrowFromCenter(b1), FadeIn(t1),
                      run_time=1.0)
            self.play(boxes[p:].animate.set_fill(th.tint(self.colors[1], 0.25)), GrowFromCenter(b2), FadeIn(t2),
                      run_time=1.0)

    def independence(self):
        self.slide("independence", "Why the estimate and the residuals are independent",
                   book_section="s-distribution-theory-cochran-s-theorem")
        d = kit.Derivation(
            [
                r"\operatorname{Cov}(H\mathbf y, (I-H)\mathbf y) &= \sigma^2 H(I-H) = 0",
                r"\hat{\boldsymbol\beta} &= (X^\top X)^{-1}X^\top H\mathbf y",
                r"\operatorname{RSS} &= \lVert (I-H)\mathbf y \rVert^2",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.5,
        )
        tags = VGroup(
            kit.prose(r"Jointly normal and uncorrelated, so independent.", size=th.SIZE_SMALL, color=self.color,
                      width=6.2),
            kit.prose(r"$\hat{\boldsymbol\beta}$ uses only $H\mathbf y$.", size=th.SIZE_SMALL, color=self.color,
                      width=6.2),
            kit.prose(r"RSS uses only $(I-H)\mathbf y$.", size=th.SIZE_SMALL, color=self.color, width=6.2),
        )
        left = VGroup(d, tags.arrange(DOWN, buff=0.2, aligned_edge=LEFT)).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        r = kit.rng(2211)
        sigma, reps = 1.2, 20000
        Ys = BETA_F @ X_F.T + r.normal(0, sigma, size=(reps, 12))
        B = Ys @ X_F @ np.linalg.inv(X_F.T @ X_F)
        rss = ((Ys - B @ X_F.T) ** 2).sum(axis=1)
        idx = np.arange(600)
        ax = kit.axes([0, 7, 1], [0, 40, 10], width=4.0, height=3.2, x_numbers=[1, 3, 5],
                      y_numbers=[0, 20, 40], x_label=r"\hat\beta_1", y_label=r"\operatorname{RSS}")
        cloud = kit.scatter(ax, np.clip(B[idx, 1], 0.05, 6.95), np.clip(rss[idx], 0.2, 39.8), color=self.color,
                            radius=0.035, opacity=0.6)
        corr = float(np.corrcoef(B[:, 1], rss)[0, 1])
        cap = kit.prose(rf"Correlation over 20{{,}}000 fits: ${corr:.3f}$.", size=th.SIZE_LABEL, color=th.INK_3,
                        width=None)
        right = VGroup(VGroup(ax, cloud), cap).arrange(DOWN, buff=0.3)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "The independence of beta hat and the residual sum of squares comes from the same orthogonal split. "
            "H y and I minus H y are jointly normal, with cross-covariance σ² times H times I minus H, which is "
            "zero. "
            "Jointly normal and uncorrelated means independent. "
            "Beta hat is a function of the first piece only. "
            "The residual sum of squares is a function of the second only. "
            "Plot six hundred simulated fits: the spread of the residual sum of squares does not depend on the "
            "estimate at all. "
            "That independence is what lets an estimate of σ² sit in the denominator of t and F with an exact "
            "distribution."
        ) as t:
            t.wait_until("H y and I minus")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Jointly normal and")
            self.play(FadeIn(tags[0]), run_time=0.6)
            t.wait_until("Beta hat is a function")
            self.play(d.show(1), FadeIn(tags[1]), run_time=1.0)
            t.wait_until("The residual sum of squares is")
            self.play(d.show(2), FadeIn(tags[2]), run_time=1.0)
            t.wait_until("Plot six hundred")
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(c) for c in cloud], lag_ratio=0.003), FadeIn(cap), run_time=1.6)

    def general_hypothesis(self):
        self.slide("general-hypothesis", "The general linear hypothesis", book_section="s-the-general-linear-hypothesis")
        f = kit.formula(r"F = \frac{(C\hat{\boldsymbol\beta} - \mathbf d)^\top \big[C(X^\top X)^{-1}C^\top\big]^{-1}"
                        r"(C\hat{\boldsymbol\beta} - \mathbf d)/q}{\operatorname{RSS}/(n-p)} \sim F_{q,\,n-p}",
                        size=th.SIZE_MATH_SMALL - 2)
        o = np.array([-5.4, -2.2, 0])
        u = np.array([5.0, -0.6, 0])
        v = np.array([1.6, 1.3, 0])
        plane = plane_picture(o, u, v, self.color)
        sub_dir = u / np.linalg.norm(u)
        sub = Line(o - 0.2 * sub_dir, o + 1.08 * u, color=self.colors[1], stroke_width=4)
        foot = o + 0.6 * u + 0.62 * v
        foot0 = o + 0.6 * u
        tip = foot + np.array([0, 2.2, 0])
        y_vec = Arrow(o, tip, buff=0, color=th.INK, stroke_width=4, max_tip_length_to_length_ratio=0.06)
        fit = Arrow(o, foot, buff=0, color=self.color, stroke_width=4, max_tip_length_to_length_ratio=0.08)
        fit0 = Arrow(o, foot0, buff=0, color=self.colors[1], stroke_width=4, max_tip_length_to_length_ratio=0.08)
        res = DashedLine(foot, tip, color=th.BAD, stroke_width=3)
        gap = Line(foot0, foot, color=th.INK, stroke_width=6)
        l_y = kit.math_label(r"\mathbf y", size=th.SIZE_SMALL, color=th.INK).next_to(tip, UP, buff=0.08)
        l_full = kit.prose(r"$\operatorname{col}(X)$: dimension $p$", size=th.SIZE_LABEL, color=self.color,
                           width=None).move_to(o + 0.3 * u + 0.75 * v)
        l_red = kit.prose(r"reduced: dimension $p - q$", size=th.SIZE_LABEL, color=self.colors[1],
                          width=None).next_to(o + 1.08 * u, DOWN, buff=0.12).shift(LEFT * 0.6)
        l_gap = kit.math_label(r"\operatorname{RSS}_{\text{red}} - \operatorname{RSS}_{\text{full}} = \lVert"
                               r"\hat{\mathbf y} - \hat{\mathbf y}_0\rVert^2", size=th.SIZE_LABEL, color=th.INK)
        l_gap.move_to([(o + u + v)[0] + 0.4 + l_gap.width / 2, gap.get_center()[1], 0])
        leader = Line(gap.get_center() + RIGHT * 0.1, l_gap.get_left() + LEFT * 0.1, color=th.INK_4,
                      stroke_width=1.5)
        l_gap = VGroup(leader, l_gap)
        pic = VGroup(plane, sub, y_vec, fit0, fit, res, gap, l_y, l_full, l_red, l_gap)
        check = kit.prose(r"Fertiliser, $C$ picks out both indicators: numerator $62/2$, "
                          r"$F = 23.25$ as before.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(f, pic, check).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "The general linear hypothesis, C beta equals d with q constraints, covers one coefficient, a block "
            "of coefficients, and equal ANOVA group effects in one statement. "
            "Its F statistic measures how far C beta hat sits from d, scaled by its own covariance, against the "
            "residual noise. "
            "Geometrically, the constrained model's column space is a subspace of dimension p minus q, nested "
            "inside the column space of X. "
            "Project y onto both. "
            "The difference of the two residual sums of squares is the squared length of the segment between "
            "the two fits. "
            "That segment lives in a q-dimensional piece orthogonal to the residuals, so Cochran's theorem again "
            "makes the numerator and denominator exact and independent. "
            "For the fertilisers, the numerator is 62 over 2, and F is 23.25, the same as before."
        ) as t:
            self.play(Write(f), run_time=1.6)
            t.wait_until("Geometrically")
            self.play(FadeIn(plane), FadeIn(l_full), Create(sub), FadeIn(l_red), run_time=1.2)
            t.wait_until("Project y")
            self.play(GrowArrow(y_vec), FadeIn(l_y), run_time=0.7)
            self.play(GrowArrow(fit), Create(res), GrowArrow(fit0), run_time=1.0)
            t.wait_until("The difference of")
            self.play(Create(gap), FadeIn(l_gap), run_time=1.0)
            t.wait_until("For the fertilisers")
            self.play(FadeIn(check), run_time=0.8)

    def estimability(self):
        self.slide("estimability", "Rank deficiency and estimability",
                   book_section="s-rank-deficiency-generalised-inverses-and-estimability")
        setup = kit.prose(r"Intercept plus one indicator per group: 4 columns, but the indicators sum to the "
                          r"intercept, so $\operatorname{rank}(X) = 3$.", size=th.SIZE_SMALL, color=th.INK_2,
                          width=12.0)
        rows = [
            [r"$\beta_0$", "$9$", "$0$", "$11.5$"],
            [r"$\alpha_A$", "$2.5$", "$11.5$", "$0$"],
            [r"$\alpha_B$", "$6$", "$15$", "$3.5$"],
            [r"$\alpha_C$", "$0.5$", "$9.5$", "$-2$"],
            [r"$\beta_0 + \alpha_A$", "$11.5$", "$11.5$", "$11.5$"],
            [r"$\beta_0 + \alpha_B$", "$15$", "$15$", "$15$"],
            [r"$\alpha_B - \alpha_A$", "$3.5$", "$3.5$", "$3.5$"],
        ]
        tab = kit.table(rows, header=["", "Moore-Penrose", r"$\beta_0 = 0$", r"$\alpha_A = 0$"],
                        align=["l", "r", "r", "r"], size=th.SIZE_SMALL, row_gap=0.2, col_gap=0.8)
        top_band = Rectangle(width=tab.rules.width, height=tab.cells[4][0].get_bottom()[1] * 0 + 1,
                             fill_color=th.tint(th.BAD, 0.1), fill_opacity=1, stroke_width=0)
        y_top = (tab.cells[1][0].get_top()[1] + tab.cells[0][0].get_bottom()[1]) / 2
        y_mid = (tab.cells[4][0].get_bottom()[1] + tab.cells[5][0].get_top()[1]) / 2
        y_bot = tab.cells[7][0].get_bottom()[1] - 0.12
        top_band.stretch_to_fit_height(y_top - y_mid).move_to([tab.get_center()[0], (y_top + y_mid) / 2, 0])
        low_band = Rectangle(width=tab.rules.width, height=y_mid - y_bot, fill_color=th.tint(self.color, 0.14),
                             fill_opacity=1, stroke_width=0).move_to([tab.get_center()[0], (y_mid + y_bot) / 2, 0])
        top_band.set_z_index(-2)
        low_band.set_z_index(-2)
        tab_group = VGroup(top_band, low_band, tab)
        side = VGroup(
            kit.prose(r"Different generalised inverses, different $\hat{\boldsymbol\beta}$.", size=th.SIZE_SMALL,
                      color=th.BAD, width=3.8),
            kit.prose(r"$c^\top\boldsymbol\beta$ is \textbf{estimable} when $c$ lies in the row space of $X$: then "
                      r"every solution agrees.", size=th.SIZE_SMALL, color=self.color, width=3.8),
        ).arrange(DOWN, buff=1.0, aligned_edge=LEFT)
        row = VGroup(tab_group, side).arrange(RIGHT, buff=0.6)
        col = VGroup(setup, row).arrange(DOWN, buff=0.4)
        self.place(col)
        side[0].match_y(top_band)
        side[1].match_y(low_band)
        with self.narrate(
            "Now let X lose rank. "
            "Parameterise the fertiliser ANOVA with an intercept and one indicator per group. "
            "The three indicators sum to the intercept column, so X has four columns but rank three, and X "
            "transpose X is singular. "
            "The normal equations have infinitely many solutions, and each generalised inverse picks one. "
            "Here are three, and they disagree about every individual parameter. "
            "Yet every one gives the same group means, 11.5 and 15, and the same difference, 3.5. "
            "A combination c transpose beta is estimable when c lies in the row space of X, and then every "
            "solution agrees. "
            "The fitted values never change, because H still projects onto the same column space."
        ) as t:
            self.play(FadeIn(setup), run_time=0.8)
            t.wait_until("Here are three")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            self.play(FadeIn(top_band), *[FadeIn(VGroup(*tab.cells[r])) for r in range(1, 5)], FadeIn(side[0]),
                      run_time=1.2)
            t.wait_until("Yet every one")
            self.play(FadeIn(low_band), *[FadeIn(VGroup(*tab.cells[r])) for r in range(5, 8)], run_time=1.2)
            t.wait_until("A combination c")
            self.play(FadeIn(side[1]), run_time=0.8)

    def gls(self):
        self.slide("gls", "Generalised least squares", book_section="s-generalised-least-squares")
        d = kit.Derivation(
            [
                r"\operatorname{Var}(\boldsymbol\varepsilon) &= \sigma^2 V, \qquad V \ne I \text{ known}",
                r"V^{-1/2}\mathbf y &= V^{-1/2}X\boldsymbol\beta + V^{-1/2}\boldsymbol\varepsilon",
                r"\hat{\boldsymbol\beta}_{\text{GLS}} &= (X^\top V^{-1}X)^{-1}X^\top V^{-1}\mathbf y",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.45,
        )
        aitken = kit.prose(r"\textbf{Aitken}: $\hat{\boldsymbol\beta}_{\text{GLS}}$ is BLUE when $V$ is known, "
                           r"and it is OLS when $V = I$.", size=th.SIZE_SMALL, color=th.INK_2, width=5.6)
        left = VGroup(d, aitken).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        r = kit.rng(2213)
        xs = np.arange(1, 21, dtype=float)
        Xg = np.column_stack([np.ones(20), xs])
        reps = 20000
        Ys = 2 + xs + r.normal(0, 1, size=(reps, 20)) * 0.5 * xs
        Vi = np.diag(1 / xs ** 2)
        ols = (Ys @ Xg @ np.linalg.inv(Xg.T @ Xg))[:, 1]
        gls = (Ys @ Vi @ Xg @ np.linalg.inv(Xg.T @ Vi @ Xg))[:, 1]
        edges = np.arange(0.2, 1.8001, 0.04)
        ax = kit.axes([0.2, 1.8, 0.2], [0, 3.0, 1], width=5.4, height=3.0, show_y_axis=False,
                      x_numbers=[0.2, 0.6, 1.0, 1.4, 1.8], decimals=1)
        h_ols = kit.bars(ax, edges, np.histogram(ols, bins=edges)[0] / (reps * 0.04), color=self.colors[1],
                         fill_opacity=0.25)
        h_gls = kit.bars(ax, edges, np.histogram(gls, bins=edges)[0] / (reps * 0.04), color=self.color,
                         fill_opacity=0.35)
        key = kit.legend([(r"\text{OLS}", self.colors[1]), (r"\text{GLS}", self.color)])
        key.move_to(ax.c2p(1.55, 2.4))
        cap = kit.prose(r"Slope estimates when $\operatorname{sd}(\varepsilon_i) \propto x_i$: both unbiased, GLS "
                        r"narrower.", size=th.SIZE_LABEL, color=th.INK_3, width=5.4)
        right = VGroup(VGroup(ax, h_ols, h_gls, key), cap).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Suppose the errors have covariance σ² times a known positive-definite matrix V that is not the "
            "identity. "
            "Ordinary least squares stays unbiased, but it is no longer minimum variance. "
            "Multiply the model through by V to the minus one half, and the errors have covariance σ² times the "
            "identity again. "
            "Least squares on the transformed model is generalised least squares. "
            "The Aitken theorem extends Gauss-Markov: with V known, this is the best linear unbiased estimator, "
            "and it is ordinary least squares exactly when V is the identity. "
            "Here the error spread grows with x. Both slope estimates centre on the truth, and generalised least "
            "squares is far tighter."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Multiply the model")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Least squares on")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("The Aitken theorem")
            self.play(FadeIn(aitken), run_time=0.8)
            t.wait_until("Here the error")
            self.play(Create(ax), FadeIn(key), FadeIn(cap), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in h_ols], lag_ratio=0.02), run_time=1.2)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in h_gls], lag_ratio=0.02), run_time=1.2)

    def gauss_markov(self):
        self.slide("gauss-markov", "Gauss-Markov, proved", book_section="s-gauss-markov-proved-and-its-cost")
        d = kit.Derivation(
            [
                r"\tilde{\boldsymbol\beta} &= A\mathbf y, \qquad \mathbb E[\tilde{\boldsymbol\beta}] = "
                r"\boldsymbol\beta \ \text{for all } \boldsymbol\beta \iff AX = I",
                r"A &= (X^\top X)^{-1}X^\top + D \implies DX = 0",
                r"\operatorname{Var}(\tilde{\boldsymbol\beta}) &= \sigma^2 AA^\top = \sigma^2(X^\top X)^{-1} + "
                r"\sigma^2 DD^\top",
                r"\operatorname{Var}(\tilde{\boldsymbol\beta}) - \operatorname{Var}(\hat{\boldsymbol\beta}) &= "
                r"\sigma^2 DD^\top \succeq 0",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.45,
        )
        note = kit.prose(r"The cross terms vanish because $DX = 0$. No assumption on the shape of the errors "
                         r"entered.", size=th.SIZE_SMALL, color=th.INK_3, width=11.5)
        col = VGroup(d, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Here is the proof of Gauss-Markov. "
            "Take any linear estimator A y. "
            "For it to be unbiased whatever beta is, A times X must be the identity. "
            "Write A as the least-squares matrix plus some D. Then the constraint forces D X to be zero. "
            "Its variance is σ² A A transpose. "
            "Expand, and the cross terms vanish because D X is zero, leaving the least-squares variance plus σ² "
            "D D transpose. "
            "D D transpose is positive semidefinite, for every D. "
            "That is the theorem, and no assumption about the shape of the error distribution entered anywhere."
        ) as t:
            t.wait_until("Take any linear")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Write A as")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Its variance is")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("D D transpose is")
            self.play(d.show(3), run_time=1.2)
            t.wait_until("That is the theorem")
            self.play(FadeIn(note), run_time=0.8)

    def cost_of_linear(self):
        self.slide("cost-of-linear", "What the word linear costs", book_section="s-gauss-markov-proved-and-its-cost")
        r = kit.rng(2214)
        n, reps = 25, 20000
        Ys = 10 + r.laplace(0, 1, size=(reps, n))
        means, medians = Ys.mean(axis=1), np.median(Ys, axis=1)
        Zs = 10 + r.normal(0, np.sqrt(2), size=(reps, n))
        n_mean_sd, n_med_sd = Zs.mean(axis=1).std(), np.median(Zs, axis=1).std()
        edges = np.arange(9.0, 11.0001, 0.05)
        ax = kit.axes([9, 11, 0.5], [0, 2.0, 0.5], width=6.2, height=3.4, show_y_axis=False,
                      x_numbers=[9.0, 9.5, 10.0, 10.5, 11.0], decimals=1)
        h_mean = kit.bars(ax, edges, np.histogram(means, bins=edges)[0] / (reps * 0.05), color=self.colors[1],
                          fill_opacity=0.25)
        h_med = kit.bars(ax, edges, np.histogram(medians, bins=edges)[0] / (reps * 0.05), color=self.color,
                         fill_opacity=0.35)
        key = kit.legend([(r"\text{least squares: the mean}", self.colors[1]),
                          (r"\text{Laplace MLE: the median}", self.color)])
        key.next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        plot = VGroup(ax, h_mean, h_med, key)
        rows = [
            ["Laplace", f"${means.std():.3f}$", f"${medians.std():.3f}$"],
            ["Normal", f"${n_mean_sd:.3f}$", f"${n_med_sd:.3f}$"],
        ]
        tab = kit.table(rows, header=["Errors", "sd of mean", "sd of median"], align=["l", "r", "r"],
                        size=th.SIZE_SMALL, row_gap=0.25)
        cap = kit.prose(r"$y_i = \beta_0 + \varepsilon_i$, $n = 25$, error variance 2.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None)
        side = VGroup(cap, tab).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The cost is in the word linear. "
            "Under normal errors, least squares is the maximum likelihood estimator and is efficient among all "
            "unbiased estimators, not only linear ones. "
            "Under heavy-tailed errors, the maximum likelihood estimator is typically nonlinear in y, and it can "
            "do much better. "
            "Take the simplest linear model, an intercept alone, with Laplace errors. "
            "Least squares gives the sample mean. The Laplace maximum likelihood estimator is the median, which "
            "is not linear in y. "
            "With twenty-five observations, the median's spread is visibly smaller. "
            "With normal errors of the same variance, the order reverses. "
            "Gauss-Markov is a real optimality result, restricted to a class, and the restriction is not free."
        ) as t:
            t.wait_until("Take the simplest")
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            t.wait_until("Least squares gives")
            self.play(FadeIn(key[0]), LaggedStart(*[GrowFromEdge(b, DOWN) for b in h_mean], lag_ratio=0.02),
                      run_time=1.4)
            t.wait_until("With twenty-five")
            self.play(FadeIn(key[1]), LaggedStart(*[GrowFromEdge(b, DOWN) for b in h_med], lag_ratio=0.02),
                      FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=1.4)
            t.wait_until("With normal errors")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Non-normal errors.} $\hat{\boldsymbol\beta}$ keeps its mean and variance; $t$ and $F$ "
                r"become approximate, through a central limit argument rather than Cochran.",
                r"\textbf{Heteroskedasticity.} OLS stays unbiased and consistent, but $\sigma^2(X^\top X)^{-1}$ is "
                r"wrong; use sandwich standard errors.",
                r"\textbf{Near collinearity.} Everything stays estimable, but the diagonal of $(X^\top X)^{-1}$ "
                r"inflates; $H\mathbf y$ stays well behaved.",
                r"\textbf{Random $X$.} The theory is conditional on $X$. Feedback or measurement error in a "
                r"predictor biases $\hat{\boldsymbol\beta}$ even as $n \to \infty$.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.35,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four conditions bite in practice. "
            "Without normal errors, beta hat keeps its mean and variance, but t and F are only approximate, "
            "improving with n through a central limit argument rather than Cochran's theorem. "
            "With unequal variances, least squares stays unbiased and consistent, but the variance formula is "
            "wrong, and sandwich standard errors are the repair. "
            "Near collinearity leaves everything estimable but inflates the diagonal of X transpose X inverse, "
            "so individual coefficients wobble while the fitted values stay well behaved. "
            "And the whole theory conditions on X. "
            "Feedback from the response to a predictor, or measurement error in one, biases beta hat even as n "
            "grows, and no amount of data corrects it."
        ) as t:
            for i, cue in enumerate(["Without normal errors", "With unequal variances", "Near collinearity",
                                     "And the whole theory"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
