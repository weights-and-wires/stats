"""Chapter 4, postgraduate tier: least squares as projection and Gauss-Markov.

Teaches from content/chapters/04-fitting-a-line/postgrad.md. Numbers
(checked with numpy): for the school eight-student data, H = X(X'X)^{-1}X'
has leverages h_ii = 1/8 + (x_i - 5.5)^2/42, so the endpoints x = 2 and
x = 9 have h = 5/12 ≈ 0.417. Attenuation: if U has mean zero, variance
sigma_X^2, and is independent of X and of epsilon, the probability limit
of the slope is beta_1 / 2. The illustration (seed 4301, n = 50) standardises
X, then centres U, removes its projection on X, and rescales it to standard
deviation 1, so the sample corr(X, U) = 0 and var(W) = 2 exactly. W = X + U
ranges from about -2.79 to 3.87 and Y from about -2.70 to 2.42; the axes
[-3.2, 4.3] x [-3.1, 2.9] include a margin of at least 0.4 around that cloud.
The sample slope of Y on W is 0.453 against 0.952 on X (theory: 0.45, 0.9). R² equals the squared cosine
of the angle between centred y and centred fitted values (exactly r² ≈
0.988).
"""

from manim import *

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

EXTRA_SAY = [
    ("β", "beta"),
    ("σ", "sigma"),
    ("Gauss-Markov", "Gauss Markov"),
]


def voiced(text: str) -> str:
    out = []
    for sentence in split_sentences(text):
        for a, b in EXTRA_SAY:
            sentence = sentence.replace(a, b)
        v = spoken(sentence)
        out.append(v[:1].upper() + v[1:])
    return " ".join(out)


HOURS = np.array([2, 3, 4, 5, 6, 7, 8, 9], dtype=float)
MARKS = np.array([50, 55, 59, 64, 66, 70, 72, 78], dtype=float)
XB = float(HOURS.mean())
SXX = float(((HOURS - XB) ** 2).sum())
H_DIAG = 1 / len(HOURS) + (HOURS - XB) ** 2 / SXX
R2 = float(np.corrcoef(HOURS, MARKS)[0, 1] ** 2)


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in EXTRA_SAY):
            say = voiced(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Fitting a line, as geometry. Given one measurement, what is your best guess at the other?"
            )
        )
        self.known()
        self.projection()
        self.hat_matrix()
        self.pythagoras()
        self.gauss_markov()
        self.conditional()
        self.r2_cosine()
        self.leverage()
        self.attenuation()
        self.conditions()
        self.closing_slide(
            [
                r"$\hat y = Hy$ is orthogonal projection onto $\operatorname{col}(X)$.",
                r"$e\perp\operatorname{col}(X)$ gives $\mathrm{SST}=\mathrm{SSR}+\mathrm{SSE}$ by Pythagoras.",
                r"Gauss-Markov: OLS is BLUE under $\mathbb{E}[\varepsilon]=0$, $\operatorname{Cov}=\sigma^2 I$.",
                r"$R^2=\cos^2\theta$; measurement error in $x$ attenuates the slope.",
            ],
            narration=(
                "Here is what to keep. Least squares is orthogonal projection of y onto the column space of X. "
                "The residual is perpendicular to that space, so the variance decomposition is Pythagoras. "
                "Gauss-Markov says ordinary least squares is the best linear unbiased estimator under mean-zero, "
                "spherical errors. "
                "R squared is a squared cosine, and measurement error in x attenuates the slope towards zero. "
                "Keep the projection view: it is what extends, unchanged, past two columns of X. "
                "The next chapter is probability as a measure. A fitted line is a guess, and calling a guess good "
                "means saying how it would behave on data you have not seen, which needs a language for uncertainty. "
                "Stepping up, the research lecture asks what remains when the number of predictors meets or exceeds n."
            ),
            stepping_up=(
                r"The research lecture asks what remains when $p$ meets or exceeds $n$: interpolation, "
                r"double descent, and benign overfitting."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def known(self):
        self.slide("known", "Where the scalar derivation stops", book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"Unbiased $\hat\beta_1$ with variance $\sigma^2/S_{xx}$; $\mathrm{SST}=\mathrm{SSR}+\mathrm{SSE}$; "
            r"$\hat z_y = r z_x$. All proved one sum at a time.",
            self.tier,
            title="Already derived",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        gaps = kit.bullets(
            [
                r"What is the residual geometrically?",
                r"What is the best linear unbiased estimator, in one line?",
                r"How does the argument extend to many predictors unchanged?",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
            marker_color=self.color,
        )
        head = kit.label("What geometry answers at once", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        col = VGroup(known, VGroup(head, gaps).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The undergraduate lecture derived the slope one sum at a time: unbiasedness, variance, and the "
            "partition of squares. "
            "That machinery re-derives from nothing when you add a second predictor. "
            "Three questions sit open. "
            "What is the residual geometrically? "
            "What is the best linear unbiased estimator, stated in one line? "
            "And how does the argument extend to many predictors without rewriting every sum? "
            "This lecture answers all three by projection. "
            "The same geometry will also give Gauss-Markov and a reading of R squared as a cosine."
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Three questions")
            self.play(FadeIn(head), run_time=0.4)
            for row, cue in zip(gaps, ["What is the residual", "What is the best", "And how does"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.55)

    def projection(self):
        self.slide("projection", "Least squares as orthogonal projection",
                   book_section="s-least-squares-as-projection")
        model = kit.formula(r"Y = X\beta + \varepsilon,\qquad \mathbb{E}[\varepsilon]=0,\ \operatorname{Cov}(\varepsilon)=\sigma^2 I",
                            size=th.SIZE_MATH_SMALL)
        design = kit.prose(
            r"$X$ is $n\times 2$: a column of ones and the column of $x_i$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=None,
        )
        normal = kit.formula(r"X^\top X\,\hat\beta = X^\top y \quad\Longrightarrow\quad "
                             r"\hat\beta=(X^\top X)^{-1}X^\top y", size=th.SIZE_MATH_SMALL)
        geo = kit.callout(
            "result",
            r"$\hat y = X\hat\beta$ is the point in $\operatorname{col}(X)$ closest to $y$: orthogonal projection.",
            self.tier,
            width=12.0,
            size=th.SIZE_SMALL,
        )
        col = VGroup(model, design, normal, geo).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Stack the observations into a vector y, and let X be the design matrix: a column of ones and a "
            "column of the x values. "
            "The model is Y equals X beta plus epsilon, with mean-zero errors and covariance σ squared times "
            "the identity. "
            "Least squares minimises the Euclidean distance from y to X beta. "
            "Setting the gradient to zero gives the normal equations, now as one matrix equation. "
            "When X has full column rank, the solution is X transpose X inverse, times X transpose y. "
            "Geometrically, the fitted vector is the point in the column space of X closest to y: orthogonal "
            "projection. "
            "Nothing about that statement depends on X having two columns rather than fifty."
        ) as t:
            self.play(Write(model), FadeIn(design), run_time=1.4)
            t.wait_until("Least squares minimises")
            self.play(Write(normal), run_time=1.3)
            t.wait_until("Geometrically")
            self.play(FadeIn(geo, shift=UP * 0.1), run_time=0.9)

    def hat_matrix(self):
        self.slide("hat-matrix", "The hat matrix and the residual",
                   book_section="s-the-hat-matrix-and-the-geometry-of-residuals")
        h = kit.formula(r"H = X(X^\top X)^{-1}X^\top,\qquad \hat y = Hy,\qquad e=(I-H)y")
        props = kit.bullets(
            [
                r"$H$ is symmetric and idempotent: $H^\top=H$ and $H^2=H$.",
                r"$H$ projects onto $\operatorname{col}(X)$; $I-H$ onto its orthogonal complement.",
                r"Normal equations: $X^\top e = 0$, so $e\perp\operatorname{col}(X)$.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
        )
        col = VGroup(h, props).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Define the hat matrix H as X times X transpose X inverse times X transpose. "
            "Then y hat equals H y, and the residual e equals I minus H, times y. "
            "H is symmetric and idempotent: the algebraic signature of an orthogonal projection. "
            "H projects onto the column space; I minus H projects onto the orthogonal complement. "
            "The normal equations say X transpose e is zero, so the residual is perpendicular to every column "
            "of X. "
            "Everything that follows about residuals and R squared is a consequence of that one fact."
        ) as t:
            self.play(Write(h), run_time=1.4)
            t.wait_until("H is symmetric")
            self.play(FadeIn(props[0], shift=RIGHT * 0.12), run_time=0.6)
            t.wait_until("H projects onto")
            self.play(FadeIn(props[1], shift=RIGHT * 0.12), run_time=0.6)
            t.wait_until("The normal equations")
            self.play(FadeIn(props[2], shift=RIGHT * 0.12), run_time=0.6)

    def pythagoras(self):
        self.slide("pythagoras", "SST = SSR + SSE is Pythagoras",
                   book_section="s-the-hat-matrix-and-the-geometry-of-residuals")
        # Right triangle: fitted leg, residual leg, centred-y hypotenuse.
        adj_len = 4.8 * np.sqrt(R2)
        opp_len = 4.8 * np.sqrt(1 - R2)
        leg_fit = Line(ORIGIN, RIGHT * adj_len, color=self.color, stroke_width=5)
        leg_res = Line(RIGHT * adj_len, RIGHT * adj_len + UP * opp_len, color=th.BAD, stroke_width=5)
        hyp = Line(ORIGIN, RIGHT * adj_len + UP * opp_len, color=th.INK, stroke_width=4)
        square = Square(side_length=0.25, color=th.INK_3, stroke_width=2).move_to(
            RIGHT * adj_len + UP * 0.125 + LEFT * 0.125)
        labs = VGroup(
            kit.math_label(r"\hat y-\bar y\mathbf{1}", size=th.SIZE_LABEL, color=self.color).next_to(
                leg_fit, DOWN, 0.2),
            kit.math_label(r"e", size=th.SIZE_LABEL, color=th.BAD).next_to(leg_res, RIGHT, 0.15),
            kit.math_label(r"y-\bar y\mathbf{1}", size=th.SIZE_LABEL, color=th.INK).next_to(
                hyp.get_center(), UL, 0.15),
        )
        tri = VGroup(leg_fit, leg_res, hyp, square, labs)
        f = kit.formula(r"\lVert y-\bar y\mathbf{1}\rVert^2 = \lVert\hat y-\bar y\mathbf{1}\rVert^2 + \lVert e\rVert^2",
                        size=th.SIZE_MATH_SMALL)
        note = kit.prose(
            r"One orthogonality fact, any $n$, any number of predictors. No expanding of squares.",
            size=th.SIZE_SMALL, color=th.INK_3, width=11.5,
        )
        col = VGroup(f, tri, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Because the intercept column sits in the column space, the residual is also orthogonal to the "
            "centred fitted vector. "
            "Decompose the centred response into fitted deviation plus residual. "
            "Those two pieces are orthogonal legs of a right triangle. "
            "Pythagoras in n dimensions is exactly SST equals SSR plus SSE. "
            "One orthogonality fact, for any n and any number of predictors. "
            "That is why SST equals SSR plus SSE was never an algebraic coincidence."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("Decompose the centred")
            self.play(Create(leg_fit), Create(leg_res), FadeIn(labs[0]), FadeIn(labs[1]), FadeIn(square),
                      run_time=1.4)
            t.wait_until("Those two pieces")
            self.play(Create(hyp), FadeIn(labs[2]), run_time=1.0)
            t.wait_until("One orthogonality")
            self.play(FadeIn(note), run_time=0.7)

    def gauss_markov(self):
        self.slide("gauss-markov", "Gauss-Markov: OLS is BLUE",
                   book_section="s-the-hat-matrix-and-the-geometry-of-residuals")
        thm = kit.callout(
            "theorem",
            r"Under $\mathbb{E}[\varepsilon]=0$, $\operatorname{Cov}(\varepsilon)=\sigma^2 I$, and $X$ full "
            r"column rank, $\hat\beta$ has the smallest variance, in the positive semidefinite ordering, among "
            r"all linear unbiased estimators of $\beta$.",
            self.tier,
            title="Gauss-Markov",
            width=12.2,
            size=th.SIZE_SMALL,
        )
        needs = kit.bullets(
            [
                r"Needs: mean zero, spherical covariance, full rank. Not normality.",
                r"Competitor $\tilde\beta=Cy$ must satisfy $CX=I$ to stay unbiased.",
                r"Then $\operatorname{Cov}(\tilde\beta)-\operatorname{Cov}(\hat\beta)$ is positive semidefinite.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
        )
        col = VGroup(thm, needs).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Gauss-Markov states what best means. "
            "Under mean-zero errors with covariance σ squared times the identity, and a full-rank design, "
            "ordinary least squares has the smallest variance among every estimator that is linear in y and "
            "unbiased for beta. "
            "Normality is not a condition of the theorem. "
            "Any linear competitor must satisfy C X equals I to stay unbiased, and once it does, the difference "
            "of the two covariance matrices is positive semidefinite. "
            "That is the precise sense in which ordinary least squares is best among linear unbiased estimators."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.2)
            t.wait_until("Normality is not")
            self.play(FadeIn(needs[0], shift=RIGHT * 0.12), run_time=0.6)
            t.wait_until("Any linear competitor")
            self.play(FadeIn(needs[1], shift=RIGHT * 0.12), run_time=0.6)
            t.wait_until("and once it does")
            self.play(FadeIn(needs[2], shift=RIGHT * 0.12), run_time=0.6)

    def conditional(self):
        self.slide("conditional", "Conditional expectation is the unrestricted target",
                   book_section="s-conditional-expectation-as-the-target")
        f = kit.formula(r"g^\star(x)=\mathbb{E}[Y\mid X=x]=\arg\min_g\,\mathbb{E}[(Y-g(X))^2]")
        # Curve vs best line
        ax = kit.axes([0, 4, 1], [-1, 5, 1], width=6.0, height=3.6, x_numbers=[0, 1, 2, 3, 4],
                      y_numbers=[0, 2, 4])
        curve = ax.plot(lambda v: 0.4 * v * v, x_range=[0, 3.5], color=th.WARN, stroke_width=th.STROKE_CURVE)
        # Best linear approx visually: rough least squares to the curve on a grid
        xs = np.linspace(0.2, 3.6, 40)
        ys = 0.4 * xs * xs
        xb, yb = xs.mean(), ys.mean()
        b = ((xs - xb) * (ys - yb)).sum() / ((xs - xb) ** 2).sum()
        a = yb - b * xb
        line = ax.plot(lambda v: a + b * v, x_range=[0.2, 3.6], color=self.color, stroke_width=th.STROKE_CURVE)
        key = kit.legend([(r"\mathbb{E}[Y\mid X=x]", th.WARN), (r"\text{best line}", self.color)])
        key.next_to(ax, RIGHT, buff=0.4)
        plot = VGroup(ax, curve, line, key)
        note = kit.prose(
            r"The least squares line equals $\mathbb{E}[Y\mid X]$ exactly when that conditional mean is linear, "
            r"for instance under the bivariate normal. Otherwise it is the best linear approximation only.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(f, plot, note).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Among every measurable function of X, the one that minimises mean squared error is the conditional "
            "expectation of Y given X. "
            "The least squares line minimises the same criterion, but only over linear functions. "
            "When the conditional mean curves, as here, the fitted line is still the best linear approximation, "
            "but it is no longer the best predictor available if you leave the linear class. "
            "The two coincide when the conditional mean is itself linear, as under the bivariate normal. "
            "Outside that case the line is still useful, but it is no longer the unrestricted optimum."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("When the conditional mean curves")
            self.play(Create(ax), Create(curve), FadeIn(key), run_time=1.2)
            self.play(Create(line), run_time=1.0)
            t.wait_until("The two coincide")
            self.play(FadeIn(note), run_time=0.7)

    def r2_cosine(self):
        self.slide("r2-cosine", "R² is a squared cosine",
                   book_section="s-best-linear-prediction-and-r-as-a-squared-cosine")
        f = kit.formula(r"R^2 = \cos^2\theta = \frac{\lVert\hat y-\bar y\mathbf{1}\rVert^2}"
                        r"{\lVert y-\bar y\mathbf{1}\rVert^2}", color=self.color)
        reads = kit.bullets(
            [
                r"$R^2=1$: centred $y$ parallel to fitted values; every point on the line.",
                r"$R^2=0$: centred $y$ orthogonal to the fit.",
                rf"For the eight students, $R^2\approx{R2:.3f}=r^2$: never a coincidence.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
        )
        col = VGroup(f, reads).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Because the centred fitted vector and the residual are orthogonal legs, the angle theta between "
            "the centred response and its projection satisfies cos squared theta equals SSR over SST. "
            "That is R squared. "
            "It equals 1 exactly when the two vectors are parallel: every point on the line. "
            "It equals 0 when they are orthogonal. "
            "And it equals r squared, which was never a coincidence in the earlier tiers. "
            "A squared cosine is exactly the right language for a fraction of explained variation."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("It equals 1")
            self.play(FadeIn(reads[0], shift=RIGHT * 0.12), run_time=0.6)
            t.wait_until("It equals 0")
            self.play(FadeIn(reads[1], shift=RIGHT * 0.12), run_time=0.6)
            t.wait_until("And it equals r")
            self.play(FadeIn(reads[2], shift=RIGHT * 0.12), run_time=0.6)

    def leverage(self):
        self.slide("leverage", "Leverage: how hard a point pulls",
                   book_section="s-best-linear-prediction-and-r-as-a-squared-cosine")
        f = kit.formula(r"h_{ii} = \tfrac{1}{n} + \frac{(x_i-\bar x)^2}{S_{xx}}", size=th.SIZE_MATH_SMALL)
        ax = kit.axes([1, 10, 1], [40, 85, 5], width=6.2, height=3.8,
                      x_numbers=[2, 4, 6, 8, 10], y_numbers=[40, 50, 60, 70, 80])
        # Size dots by leverage
        dots = VGroup()
        for x, y, h in zip(HOURS, MARKS, H_DIAG):
            dots.add(Dot(ax.c2p(x, y), radius=0.05 + 0.2 * h, color=self.color, fill_opacity=0.9, stroke_width=0))
        line = ax.plot(lambda v: 43.56 + 3.76 * v, x_range=[1.5, 9.5], color=th.INK_3, stroke_width=2)
        # highlight endpoints
        tags = VGroup(
            kit.math_label(rf"h={H_DIAG[0]:.2f}", size=th.SIZE_LABEL, color=th.WARN).next_to(
                dots[0], DR, 0.08),
            kit.math_label(rf"h={H_DIAG[-1]:.2f}", size=th.SIZE_LABEL, color=th.WARN).next_to(
                dots[-1], UP, 0.15),
        )
        plot = VGroup(ax, line, dots, tags)
        note = kit.prose(
            r"Endpoints ($x=2$ and $x=9$) have $h_{ii}=5/12\approx 0.42$. High leverage plus a large residual "
            r"can flip $\hat\beta_1$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=5.4,
        )
        right = VGroup(f, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.55)
        self.place(row)
        with self.narrate(
            "The diagonal entries of H are the leverages. "
            "For simple regression, h i i is 1 over n plus the squared distance of x i from x bar, over S x x. "
            "A point far from the mean of x pulls the fitted line towards itself more than a central point does. "
            "For these eight students, the endpoints have leverage about 0.42. "
            "Influence combines that leverage with the size of the residual: high leverage and a large residual "
            "can move the whole fit."
        ) as t:
            self.play(Create(ax), Create(line), Write(f), run_time=1.2)
            t.wait_until("A point far")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.1), run_time=1.4)
            t.wait_until("For these eight")
            self.play(FadeIn(tags), FadeIn(note), run_time=0.9)

    def attenuation(self):
        self.slide("attenuation", "Measurement error attenuates the slope",
                   book_section="s-where-the-conditions-bite")
        d = kit.Derivation(
            [
                r"Y &= \beta_0 + \beta_1 X + \varepsilon,\quad W = X + U",
                r"\operatorname{plim}\hat\beta_1^{(W)} &= \beta_1\cdot\frac{\sigma_X^2}{\sigma_X^2+\sigma_U^2}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        cond = kit.prose(
            r"$U$ has mean $0$ and is independent of both $X$ and $\varepsilon$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=5.6,
        )
        # Limits from the seed-4301 cloud, plus a margin, so every point sits inside.
        ax = kit.axes([-3.2, 4.3, 2], [-3.1, 2.9, 2], width=5.2, height=4.0,
                      x_numbers=[-2, 0, 2, 4], y_numbers=[-2, 0, 2])
        ax.x_axis.set_opacity(0)
        ax.y_axis.set_opacity(0)
        box = Rectangle(width=5.2, height=4.0, color=th.RULE_STRONG,
                        stroke_width=th.STROKE_HAIRLINE).move_to(ax.c2p(0.55, -0.1))
        r = kit.rng(4301)
        n = 50
        x = r.normal(size=n)
        x = (x - x.mean()) / x.std()
        y = 0.9 * x + 0.3 * r.normal(size=n)
        u = r.normal(size=n)
        u = u - u.mean()
        u = u - (u @ x) / (x @ x) * x
        u = u / u.std()
        true_pts = kit.scatter(ax, x, y, color=self.colors[1], radius=0.045, opacity=0.5)
        noisy = kit.scatter(ax, x + u, y, color=self.color, radius=0.05, opacity=0.85)
        true_line = ax.plot(lambda v: 0.9 * v, x_range=[-2.4, 2.3], color=self.colors[1], stroke_width=3)
        att_line = ax.plot(lambda v: 0.45 * v, x_range=[-2.8, 3.9], color=self.color, stroke_width=th.STROKE_CURVE)
        key = kit.legend([(r"\text{true }X", self.colors[1]), (r"\text{noisy }W", self.color)])
        plot = VGroup(ax, box, true_pts, noisy, true_line, att_line, key)
        key.next_to(box, DOWN, buff=0.2)
        ex = kit.prose(r"If $\sigma_U^2=\sigma_X^2$, the slope converges to $\beta_1/2$, not to $\beta_1$.",
                       size=th.SIZE_SMALL, color=th.INK_3, width=5.6)
        right = VGroup(d, cond, ex).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.55)
        self.place(row)
        with self.narrate(
            "Suppose the true predictor is X, but you observe W equals X plus an error U. "
            "U has mean zero, and it is independent of both X and the regression error. "
            "Regressing Y on W does not converge to beta 1. "
            "It converges to beta 1 times σ X squared over σ X squared plus σ U squared. "
            "Watch the points smear sideways: the fitted slope flattens. "
            "When the error variance equals the variance of X, the slope converges to half of beta 1. "
            "That bias is a probability limit. More data does not remove it. "
            "Measurement error in a predictor does not add noise around the right answer: it moves the answer."
        ) as t:
            self.play(Create(box), FadeIn(true_pts), Create(true_line), d.show(0), FadeIn(cond), run_time=1.4)
            t.wait_until("It converges to")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Watch the points")
            self.play(ReplacementTransform(true_pts.copy(), noisy), Create(att_line), FadeIn(key), run_time=1.6)
            t.wait_until("When the error variance")
            self.play(FadeIn(ex), run_time=0.7)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Measurement error in $x$} biases the slope towards zero; more $n$ does not fix it.",
                r"\textbf{Heteroscedasticity} keeps OLS unbiased, but it loses Gauss-Markov optimality, "
                r"$\sigma^2/S_{xx}$ is then the wrong variance, and weighted least squares restores optimality.",
                r"\textbf{High leverage plus large residual} can dominate $\hat\beta_1$.",
                r"\textbf{Normality} is not needed for estimation or Gauss-Markov; exact $t$/$F$ inference needs it.",
            ],
            size=th.SIZE_SMALL,
            width=12.3,
            buff=0.36,
            marker_color=th.BAD,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four places the conditions bite. "
            "Measurement error in x biases the slope towards zero, and more data does not fix a probability-limit "
            "bias. "
            "Heteroscedasticity keeps ordinary least squares unbiased, but it loses Gauss-Markov optimality. "
            "The formula σ squared over S x x is then the wrong variance, and weighted least squares restores "
            "that optimality. "
            "A single high-leverage point with a large residual can dominate the slope. "
            "And normality is not required for estimation or Gauss-Markov; exact t and F inference needs it, "
            "or a large enough n for the central limit theorem to stand in. "
            "Estimation and exact sampling theory ask for different assumptions."
        ) as t:
            for row, cue in zip(items, ["Measurement error in", "Heteroscedasticity", "A single high-leverage",
                                        "And normality is not"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.55)
