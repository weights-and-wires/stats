"""Chapter 3, postgraduate tier: correlation as geometry and dependence.

Teaches from content/chapters/03-correlation/postgrad.md. Numbers (checked
with numpy and scipy):

- Inner-product illustration: standardised U, V with E[UV] = 0.6 give
  cos theta = 0.6, so theta = arccos(0.6) ≈ 0.927 rad ≈ 53.1°.
- Covariance matrix Sigma = [[1, 0.6], [0.6, 1]] has eigenvalues 1.6 and
  0.4 (both positive); a = (1, -1) gives a^T Sigma a = 0.8 > 0.
- Partial correlation: with rho_XY = 0.7, rho_XZ = 0.8, rho_YZ = 0.6,
  rho_{XY·Z} = (0.7 - 0.48)/sqrt(0.36 * 0.64) = 0.22/0.48 = 0.4583.
- Copula slide: one Gaussian-copula sample (orthonormal seed 3383, n = 100,
  rho = 0.75, sample r = 0.7500 by construction), shown with normal margins
  and with lognormal margins exp(1.5 z). Population correlations: 0.75
  (normal) and (e^{0.75 * 2.25} - 1)/(e^{2.25} - 1) = 4.406/8.488 = 0.519
  (lognormal, sigma = 1.5). The seeded lognormal sample gives r = 0.514.
  Data ranges: z in (-2.06, 2.40); lognormal x up to 31.8, y up to 36.4.
- For the X, X^2 counterexample on mirrored standard-normal halves,
  sample Cov(X, X^2) is exactly 0 by construction.
"""

from manim import *

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

EXTRA_SAY = [
    ("ρ", "rho"),
    ("Ω", "omega"),
    ("Σ", "sigma"),
    ("Sklar", "Sklar"),
    ("copula", "copula"),
]


def voiced(text: str) -> str:
    out = []
    for sentence in split_sentences(text):
        for a, b in EXTRA_SAY:
            sentence = sentence.replace(a, b)
        v = spoken(sentence)
        out.append(v[:1].upper() + v[1:])
    return " ".join(out)


def orthonormal(seed: int, n: int, k: int):
    r = kit.rng(seed)
    out = []
    for _ in range(k):
        v = r.normal(size=n)
        v = v - v.mean()
        for u in out:
            v = v - (v @ u) / (u @ u) * u
        out.append(v / v.std())
    return out


def with_r(x, w, rho):
    return rho * x + np.sqrt(max(0.0, 1 - rho**2)) * w


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in EXTRA_SAY):
            say = voiced(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Correlation, as geometry. How do you measure whether two things move together?"
            )
        )
        self.known()
        self.inner_product()
        self.as_cosine()
        self.cov_matrix()
        self.bivariate_normal()
        self.beyond()
        self.copula()
        self.partial()
        self.precision()
        self.conditions()
        self.closing_slide(
            [
                r"Covariance is an inner product on $L^2_0$; $\rho$ is a cosine.",
                r"For the bivariate normal, $\rho = 0$ if and only if independence.",
                r"A copula separates dependence from the marginals; $\rho$ conflates them.",
                r"Partial correlation and $\Omega = \Sigma^{-1}$ describe direct dependence.",
            ],
            narration=(
                "Here is what to keep. Covariance is an inner product on mean-zero square-integrable variables, "
                "and ρ is the cosine of an angle. "
                "For the bivariate normal, zero correlation upgrades to independence; outside that family it does not. "
                "A copula separates dependence from the marginal shapes, and a single ρ conflates the two. "
                "Partial correlation and the precision matrix describe direct dependence with everything else held fixed. "
                "Keep the geometry, and keep the places it stops. "
                "The next chapter turns a correlation into a line for prediction."
            ),
            stepping_up=(
                r"The research lecture asks how to test independence in high dimension, estimate $\Sigma$ when "
                r"$p$ rivals $n$, and why nonparametric conditional-independence testing is hard."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def known(self):
        self.slide("known", "What the undergraduate tier left open", book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"$|\rho|\le 1$ from a quadratic's discriminant; $Y=X^2$ shows $\rho=0$ need not mean independence. "
            r"Neither fact had a home.",
            self.tier,
            title="Already proved, not explained",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        head = kit.label("This lecture's framework", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        facts = kit.bullets(
            [
                r"Covariance is an inner product; $\rho$ is a cosine.",
                r"Under the bivariate normal, $\rho = 0$ upgrades to independence.",
                r"Mutual information, distance correlation, and the MIC catch curves such as $Y=X^2$. "
                r"Partial correlation is the linear summary used for conditional independence.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
            marker_color=self.color,
        )
        col = VGroup(known, VGroup(head, facts).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The undergraduate lecture proved that ρ cannot exceed 1 in size, from the discriminant of a quadratic. "
            "It also showed that Y equal to X squared can have ρ equal to zero while being fully determined by X. "
            "Neither fact had a home: why a discriminant, and why that counterexample keeps recurring. "
            "This lecture supplies the framework. "
            "Covariance is an inner product, and ρ is a cosine. "
            "Under the bivariate normal, zero correlation upgrades to independence. "
            "And mutual information, distance correlation, and the maximal information coefficient catch curves "
            "such as Y equal to X squared. "
            "Partial correlation stays a correlation of linear residuals, and it is the summary used for "
            "conditional independence. "
            "That geometry is what the rest of this lecture develops."
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=1.0)
            t.wait_until("This lecture supplies")
            self.play(FadeIn(head), run_time=0.4)
            for row, cue in zip(facts, ["Covariance is an", "Under the bivariate", "And mutual information"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def inner_product(self):
        self.slide("inner-product", "Covariance as an inner product",
                   book_section="s-covariance-as-an-inner-product")
        space = kit.formula(r"L^2_0 = \{U : \mathbb{E}[U]=0,\ \mathbb{E}[U^2]<\infty\}",
                            size=th.SIZE_MATH_SMALL)
        ip = kit.formula(r"\langle U, V \rangle = \mathbb{E}[UV]", color=self.color)
        axioms = kit.bullets(
            [
                r"Bilinear and symmetric, by linearity of expectation.",
                r"$\langle U,U\rangle = \operatorname{Var}(U)\ge 0$, with equality only for $U=0$ a.s.",
                r"Norm: $\lVert U\rVert = \sqrt{\operatorname{Var}(U)}$.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
        )
        col = VGroup(space, ip, axioms).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Fix a probability space, and let L 2 zero be the mean-zero, finite-variance random variables on it, "
            "up to almost-sure equality. "
            "That set is a vector space. "
            "Define the pairing of U and V to be the expectation of their product. "
            "Linearity of expectation makes it bilinear and symmetric. "
            "The pairing of U with itself is the variance, which is never negative, and is zero only when U is "
            "zero almost surely. "
            "Those are the axioms of an inner product, and the square root of the variance is the norm it induces."
        ) as t:
            self.play(Write(space), run_time=1.2)
            t.wait_until("Define the pairing")
            self.play(Write(ip), run_time=1.0)
            t.wait_until("Linearity of expectation")
            self.play(FadeIn(axioms[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The pairing of U with itself")
            self.play(FadeIn(axioms[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Those are the axioms")
            self.play(FadeIn(axioms[2], shift=RIGHT * 0.15), run_time=0.6)

    def as_cosine(self):
        self.slide("as-cosine", "Correlation is a cosine",
                   book_section="s-covariance-as-an-inner-product")
        x, w = orthonormal(3301, 60, 2)
        y = with_r(x, w, 0.6)
        ax = kit.axes([-3.2, 3.2, 1], [-3.2, 3.2, 1], width=4.2, height=4.2)
        ax.x_axis.set_opacity(0)
        ax.y_axis.set_opacity(0)
        box = Square(side_length=4.2, color=th.RULE_STRONG, stroke_width=th.STROKE_HAIRLINE).move_to(ax)
        pts = kit.scatter(ax, x, y, color=self.color, radius=0.05, opacity=0.85)
        # Angle sketch on the right.
        ang = kit.axes([-1.2, 1.2, 1], [-1.2, 1.2, 1], width=2.6, height=2.6, show_y_axis=True)
        u_arr = Arrow(ang.c2p(0, 0), ang.c2p(1.0, 0), color=self.colors[1], stroke_width=5, buff=0)
        v_arr = Arrow(ang.c2p(0, 0), ang.c2p(0.6, np.sqrt(1 - 0.36)), color=self.color, stroke_width=5, buff=0)
        arc = Arc(radius=0.4, start_angle=0, angle=np.arccos(0.6), color=th.WARN,
                  arc_center=ang.c2p(0, 0), stroke_width=3)
        theta_lab = kit.math_label(r"\theta", size=th.SIZE_LABEL, color=th.WARN).move_to(
            ang.c2p(0.45, 0.22))
        u_lab = kit.math_label(r"U", size=th.SIZE_LABEL, color=self.colors[1]).next_to(u_arr.get_end(), DOWN, 0.12)
        v_lab = kit.math_label(r"V", size=th.SIZE_LABEL, color=self.color).next_to(v_arr.get_end(), UR, 0.08)
        angle_plot = VGroup(ang, u_arr, v_arr, arc, theta_lab, u_lab, v_lab)
        f = kit.formula(r"\rho = \frac{\langle U,V\rangle}{\lVert U\rVert\lVert V\rVert} = \cos\theta",
                        size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"Cauchy-Schwarz is the geometric fact that a cosine cannot exceed 1.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=4.6)
        read = kit.prose(r"Example: $\rho = 0.6$ gives $\theta \approx 53^\circ$.",
                         size=th.SIZE_SMALL, color=self.color, width=None)
        right = VGroup(f, note, read).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, box, pts), angle_plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Centre X and Y as U and V, both living in L 2 zero. "
            "Their inner product is the covariance, and ρ is that inner product over the product of the norms. "
            "In any inner product space, that ratio is the cosine of the angle between the two vectors. "
            "So Cauchy-Schwarz is not a special fact about random variables. "
            "It is the geometric fact that a cosine cannot exceed 1. "
            "With ρ equal to 0.6, the angle is about 53 degrees. "
            "Equality holds exactly when U and V are parallel: Y is an affine function of X."
        ) as t:
            self.play(Create(box), LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.015),
                      run_time=1.4)
            t.wait_until("Their inner product")
            self.play(Write(f), run_time=1.2)
            t.wait_until("In any inner product")
            self.play(Create(ang), GrowArrow(u_arr), GrowArrow(v_arr), FadeIn(u_lab), FadeIn(v_lab), run_time=1.2)
            t.wait_until("So Cauchy-Schwarz")
            self.play(Create(arc), FadeIn(theta_lab), FadeIn(note), run_time=1.0)
            t.wait_until("With ρ equal")
            self.play(FadeIn(read), run_time=0.6)

    def cov_matrix(self):
        self.slide("cov-matrix", "The covariance matrix as an operator",
                   book_section="s-the-covariance-matrix-as-an-operator")
        sigma = kit.formula(r"\Sigma = \mathbb{E}\big[(\mathbf{X}-\boldsymbol{\mu})(\mathbf{X}-\boldsymbol{\mu})^\top\big]",
                            size=th.SIZE_MATH_SMALL)
        psd = kit.formula(r"\mathbf{a}^\top\Sigma\mathbf{a} = \operatorname{Var}(\mathbf{a}^\top\mathbf{X})\ge 0",
                          color=self.color)
        ex = kit.callout(
            "example",
            r"$\Sigma = \begin{pmatrix}1&0.6\\0.6&1\end{pmatrix}$ has eigenvalues $1.6$ and $0.4$. "
            r"Both positive: $\Sigma$ is positive definite.",
            self.tier,
            width=11.5,
            size=th.SIZE_SMALL,
        )
        note = kit.prose(
            r"Every pairwise $\rho_{ij}$ is one rescaled entry. Non-negative eigenvalues are the multivariate "
            r"form of $|\rho|\le 1$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=11.5,
        )
        col = VGroup(sigma, psd, ex, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "For a random vector, stack every pairwise covariance into a matrix Σ. "
            "It is symmetric by construction. "
            "For any coefficient vector a, a transpose Σ a equals the variance of a linear combination of the "
            "coordinates, which cannot be negative. "
            "So Σ is positive semi-definite. "
            "Take the two-by-two matrix with ones on the diagonal and 0.6 off it. "
            "Its eigenvalues are 1.6 and 0.4, both positive. "
            "Non-negative eigenvalues are the multivariate form of the bound on ρ."
        ) as t:
            self.play(Write(sigma), run_time=1.2)
            t.wait_until("For any coefficient")
            self.play(Write(psd), run_time=1.2)
            t.wait_until("Take the two-by-two")
            self.play(FadeIn(ex, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Non-negative eigenvalues")
            self.play(FadeIn(note), run_time=0.7)

    def bivariate_normal(self):
        self.slide("bivariate-normal", "When zero correlation means independence",
                   book_section="s-correlation-under-the-bivariate-normal")
        thm = kit.callout(
            "theorem",
            r"If $(X,Y)$ is bivariate normal, then $X\perp Y$ if and only if $\rho = 0$.",
            self.tier,
            width=12.0,
            size=th.SIZE_SMALL,
        )
        why = kit.Derivation(
            [
                r"f(x,y) &\propto \exp\!\Big(-\tfrac{1}{2(1-\rho^2)}\big[u^2 - 2\rho uv + v^2\big]\Big)",
                r"\rho = 0 &\Longrightarrow f(x,y) = f_X(x)\,f_Y(y)",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        warn = kit.prose(
            r"The factorisation uses the Gaussian exponential-quadratic form. "
            r"$X\sim N(0,1)$, $Y=X^2$ is not jointly normal, so there is no contradiction.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(thm, why, warn).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Here is the one place where zero correlation upgrades to independence. "
            "If the pair is bivariate normal, then X and Y are independent if and only if ρ is zero. "
            "The joint density has an exponent that is a quadratic form, and the cross term is proportional to ρ. "
            "When ρ vanishes, the exponent splits into a term in x alone and a term in y alone, so the density "
            "factors. "
            "That algebra is special to the Gaussian. "
            "The standing counterexample, Y equal to X squared, is not jointly normal with X, so the theorem's "
            "hypothesis fails and there is no contradiction. "
            "Treat zero correlation as independence only when normality is independently justified."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)
            t.wait_until("The joint density")
            self.play(why.show(0), run_time=1.2)
            t.wait_until("When ρ vanishes")
            self.play(why.show(1), run_time=1.0)
            t.wait_until("That algebra is")
            self.play(FadeIn(warn), run_time=0.8)

    def beyond(self):
        self.slide("beyond", "Dependence beyond linearity",
                   book_section="s-dependence-beyond-linearity")
        specs = [
            ("Mutual information",
             r"$I(X;Y)=0$ exactly under independence.",
             r"Invariant under invertible transforms; hard to estimate."),
            ("Distance correlation",
             r"$\operatorname{dCor}=0$ exactly under independence.",
             r"Any dimension, any dependence; costs $O(n^2)$."),
            ("Maximal information\ncoefficient",
             r"MIC lives in $[0,1]$.",
             r"A heuristic. Later work has questioned its power."),
        ]
        panels = VGroup()
        for title, body_tex, cost in specs:
            head = kit.label(title.split("\n")[0], size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
            if "\n" in title:
                head2 = kit.label(title.split("\n")[1], size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
                head = VGroup(head, head2).arrange(DOWN, buff=0.05)
            body = kit.prose(body_tex, size=th.SIZE_SMALL, color=th.INK, width=3.5)
            note = kit.prose(cost, size=th.SIZE_LABEL, color=th.INK_3, width=3.5)
            box = RoundedRectangle(width=3.9, height=3.9, corner_radius=0.12,
                                   fill_color=th.tint(self.color, 0.08), fill_opacity=1,
                                   stroke_color=self.color, stroke_width=1.5)
            inner = VGroup(head, body, note).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
            inner.move_to(box)
            panels.add(VGroup(box, inner))
        panels.arrange(RIGHT, buff=0.35)
        foot = kit.prose(r"Each catches $Y=X^2$. Each pays a price $\rho$ never asked for.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        col = VGroup(panels, foot).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Correlation describes only the linear part of a relationship. "
            "Three measures are built to see further. "
            "Mutual information is zero exactly when X and Y are independent, and it is invariant under any "
            "invertible transform, but it is a functional of the joint density and hard to estimate. "
            "Distance correlation is also zero exactly under independence, in any dimension, at a computational "
            "cost of order n squared. "
            "The maximal information coefficient searches over grids for a clean functional pattern and normalises "
            "to the unit interval, as a heuristic rather than a population quantity. "
            "Later work has questioned its power. "
            "Each catches Y equal to X squared. Each pays a price that ρ never asked for."
        ) as t:
            t.wait_until("Mutual information")
            self.play(FadeIn(panels[0], shift=UP * 0.1), run_time=0.8)
            t.wait_until("Distance correlation")
            self.play(FadeIn(panels[1], shift=UP * 0.1), run_time=0.8)
            t.wait_until("The maximal information")
            self.play(FadeIn(panels[2], shift=UP * 0.1), run_time=0.8)
            t.wait_until("Each catches")
            self.play(FadeIn(foot), run_time=0.6)

    def copula(self):
        self.slide("copula", "Copulas separate dependence from shape",
                   book_section="s-copulas-and-sklar-s-theorem")
        thm = kit.prose(r"Sklar: $H(x,y) = C\big(F_X(x), F_Y(y)\big)$, with $C$ unique for continuous marginals.",
                        size=th.SIZE_LABEL + 2, width=None)
        # One Gaussian-copula sample (population rho = 0.75), shown twice: once with normal
        # margins, once with lognormal margins exp(1.5 z). The ranks, hence the copula, are identical.
        u, w = orthonormal(3383, 100, 2)
        x1, y1 = u, with_r(u, w, 0.75)
        x2, y2 = np.exp(1.5 * x1), np.exp(1.5 * y1)
        ax1 = kit.axes([-3, 3, 1], [-3, 3, 1], width=4.6, height=4.0, x_numbers=[-2, 0, 2],
                       y_numbers=[-2, 0, 2])
        ax1.x_axis.set_opacity(0)
        ax1.y_axis.set_opacity(0)
        box1 = Rectangle(width=4.6, height=4.0, color=th.RULE_STRONG,
                         stroke_width=th.STROKE_HAIRLINE).move_to(ax1.c2p(0, 0))
        ax2 = kit.axes([0, 40, 5], [0, 40, 10], width=4.6, height=4.0, x_numbers=[0, 10, 20, 30, 40],
                       y_numbers=[0, 10, 20, 30, 40])
        p1 = kit.scatter(ax1, x1, y1, color=self.color, radius=0.05, opacity=0.85)
        p2 = kit.scatter(ax2, x2, y2, color=self.colors[2], radius=0.05, opacity=0.85)
        h1 = VGroup(kit.label("Normal margins", size=th.SIZE_LABEL, color=self.color),
                    kit.math_label(r"\rho = 0.75", size=th.SIZE_LABEL, color=self.color)
                    ).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        h1.align_to(box1, UL).shift(RIGHT * 0.15 + DOWN * 0.15)
        h2 = VGroup(kit.label("Lognormal margins", size=th.SIZE_LABEL, color=self.colors[2]),
                    kit.math_label(r"\rho \approx 0.52", size=th.SIZE_LABEL, color=self.colors[2])
                    ).arrange(DOWN, buff=0.12, aligned_edge=RIGHT)
        # The open strip right of x = 12.5 and between y = 8 and 19 holds no points.
        h2.move_to(ax2.c2p(40, 18.5), aligned_edge=UR).shift(LEFT * 0.15)
        panel1 = VGroup(ax1, box1, p1, h1)
        panel2 = VGroup(ax2, p2, h2)
        plots = VGroup(panel1, panel2).arrange(RIGHT, buff=1.2)
        foot = kit.prose(r"Same ranks, same copula, different marginals, different population $\rho$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(thm, plots, foot).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Sklar's theorem separates two things a single correlation coefficient conflates. "
            "Any joint distribution with continuous marginals factors as a copula applied to the two marginal "
            "cumulative distribution functions. "
            "The copula carries the dependence; the marginals carry each variable's own shape. "
            "Here are two clouds that share the same ranks, hence the same copula. "
            "One has normal margins, the other lognormal margins with a long right tail. "
            "In the population, ρ is 0.75 for the normal pair and about 0.52 for the lognormal pair. "
            "A value of ρ alone does not identify the dependence structure."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Here are two")
            self.play(Create(box1), FadeIn(ax1.number_labels),
                      LaggedStart(*[FadeIn(p, scale=0.5) for p in p1], lag_ratio=0.01), FadeIn(h1[0]),
                      run_time=1.4)
            t.wait_until("One has normal")
            self.play(Create(ax2), LaggedStart(*[FadeIn(p, scale=0.5) for p in p2], lag_ratio=0.01),
                      FadeIn(h2[0]), run_time=1.4)
            t.wait_until("In the population")
            self.play(FadeIn(h1[1]), FadeIn(h2[1]), run_time=0.8)
            t.wait_until("A value of ρ")
            self.play(FadeIn(foot), run_time=0.7)

    def partial(self):
        self.slide("partial", "Partial correlation holds the rest fixed",
                   book_section="s-partial-correlation-and-conditional-independence")
        f = kit.formula(
            r"\rho_{XY\cdot Z} = \frac{\rho_{XY}-\rho_{XZ}\rho_{YZ}}"
            r"{\sqrt{(1-\rho_{XZ}^2)(1-\rho_{YZ}^2)}}",
            size=th.SIZE_MATH_SMALL,
        )
        meaning = kit.prose(
            r"Correlation between the residuals after linearly regressing $X$ on $Z$ and $Y$ on $Z$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        # Numeric example
        rho_xy, rho_xz, rho_yz = 0.7, 0.8, 0.6
        num = rho_xy - rho_xz * rho_yz
        den = np.sqrt((1 - rho_xz**2) * (1 - rho_yz**2))
        partial = num / den
        ex = kit.callout(
            "example",
            rf"$\rho_{{XY}}=0.7$, $\rho_{{XZ}}=0.8$, $\rho_{{YZ}}=0.6$ "
            rf"$\Rightarrow$ $\rho_{{XY\cdot Z}} = {partial:.2f}$.",
            self.tier,
            width=11.5,
            size=th.SIZE_SMALL,
        )
        note = kit.prose(
            r"A strong marginal $\rho_{XY}$ can shrink once a common driver $Z$ is held fixed.",
            size=th.SIZE_SMALL, color=th.INK_3, width=11.5,
        )
        col = VGroup(f, meaning, ex, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Partial correlation asks a sharper question: how do X and Y move together after Z is held fixed. "
            "It is the correlation between the residuals left after linearly regressing each of them on Z. "
            "For three variables the closed form is ρ of X Y, minus the product of the other two, over a "
            "normalising square root. "
            "With ρ of X Y equal to 0.7, and Z correlated 0.8 and 0.6 with each, the partial correlation falls "
            "to about 0.46. "
            "A strong marginal association can shrink once a common driver is held fixed."
        ) as t:
            self.play(Write(f), FadeIn(meaning), run_time=1.6)
            t.wait_until("With ρ of X Y")
            self.play(FadeIn(ex, shift=UP * 0.1), run_time=0.9)
            t.wait_until("A strong marginal")
            self.play(FadeIn(note), run_time=0.7)

    def precision(self):
        self.slide("precision", "Zeros in the precision matrix",
                   book_section="s-partial-correlation-and-conditional-independence")
        f = kit.formula(r"\Omega = \Sigma^{-1}", color=self.color)
        fact = kit.prose(
            r"For jointly Gaussian $\mathbf{X}$: $\Omega_{ij}=0$ iff "
            r"$X_i \perp X_j \mid \mathbf{X}_{-\{i,j\}}$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.0,
        )
        # Tiny graph: three nodes, missing edge X—Y
        def node(text, pos):
            word = kit.label(text, size=th.SIZE_SMALL, color=th.INK, weight=MEDIUM)
            box = RoundedRectangle(width=word.width + 0.55, height=word.height + 0.45, corner_radius=0.1,
                                   fill_color=th.tint(self.color, 0.12), fill_opacity=1,
                                   stroke_color=self.color, stroke_width=2)
            word.move_to(box)
            g = VGroup(box, word)
            g.move_to(pos)
            return g

        nx = node("X", LEFT * 3.2 + DOWN * 0.8)
        ny = node("Y", RIGHT * 3.2 + DOWN * 0.8)
        nz = node("Z", UP * 1.4)
        e_xz = Line(nx.get_top(), nz.get_bottom(), color=th.INK_3, stroke_width=3, buff=0.12)
        e_yz = Line(ny.get_top(), nz.get_bottom(), color=th.INK_3, stroke_width=3, buff=0.12)
        miss = DashedLine(nx.get_right(), ny.get_left(), color=th.BAD, stroke_width=3, buff=0.15)
        cross = VGroup(Line(UL, DR), Line(UR, DL)).set_stroke(th.BAD, 5).scale(0.22).move_to(miss)
        tag = kit.math_label(r"\text{no edge: } \Omega_{XY} = 0", size=th.SIZE_LABEL, color=th.BAD)
        tag.next_to(miss, DOWN, buff=0.35)
        graph = VGroup(nx, ny, nz, e_xz, e_yz, miss, cross, tag)
        foot = kit.prose(
            r"A Gaussian graphical model draws an edge exactly when $\Omega_{ij}\ne 0$: direct dependence only.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(f, fact, graph, foot).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "For a jointly Gaussian vector, partial correlation has an exact probabilistic meaning. "
            "The precision matrix Ω is the inverse of Σ. "
            "Its i j entry is zero exactly when X i and X j are conditionally independent given every other "
            "coordinate. "
            "That is a stronger statement than a zero marginal correlation, which ignores the rest of the vector. "
            "A Gaussian graphical model draws an edge exactly when that entry is nonzero: a picture of direct "
            "dependence only."
        ) as t:
            self.play(Write(f), FadeIn(fact), run_time=1.4)
            t.wait_until("Its i j entry")
            self.play(FadeIn(nx), FadeIn(ny), FadeIn(nz), Create(e_xz), Create(e_yz), run_time=1.2)
            t.wait_until("That is a stronger")
            self.play(Create(miss), Create(cross), FadeIn(tag), run_time=0.9)
            t.wait_until("A Gaussian graphical")
            self.play(FadeIn(foot), run_time=0.7)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Uncorrelated $\neq$ independent} outside the Gaussian family.",
                r"\textbf{Sklar's uniqueness} needs continuous marginals; discrete variables lose it.",
                r"\textbf{Mutual information and dCor} need estimable densities or finite moments.",
                r"\textbf{Zero partial correlation} implies conditional independence only under joint normality.",
            ],
            size=th.SIZE_SMALL,
            width=12.3,
            buff=0.4,
            marker_color=th.BAD,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four places the conditions bite. "
            "Uncorrelated is not independent outside the Gaussian family. "
            "Sklar's uniqueness needs continuous marginals; for discrete variables the separation is only partial. "
            "Mutual information and distance correlation need densities or moments that exist and can be estimated. "
            "And zero partial correlation implies conditional independence only under joint normality: otherwise "
            "a non-linear channel can remain."
        ) as t:
            for row, cue in zip(items, ["Uncorrelated is not", "Sklar's uniqueness", "Mutual information and",
                                        "And zero partial"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
