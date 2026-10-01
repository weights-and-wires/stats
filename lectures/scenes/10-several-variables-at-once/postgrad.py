"""Chapter 10, postgraduate tier: product measures, MVN, independence of mean and variance.

Teaches from content/chapters/10-several-variables-at-once/postgrad.md.
Numbers / identities (checked):

- χ²_2 has mean 2 (equals Exp(rate 1/2) after s = r²).
- Box–Muller / polar: joint of (R, Θ) factors; Θ ~ Uniform[0, 2π).
- For X ~ N(0,1), Y = W X with W = ±1 independent equiprobable:
  Cov(X,Y) = E[W] E[X²] = 0, yet dependent; both marginally N(0,1).
- Orthogonal O: Cov(OZ) = I; ∑ Y_i² = ∑ Z_i²; Y_1 = √n (X̄−μ)/σ;
  ∑_{i=2}^n Y_i² = (n−1)S²/σ².
- Non-normal: Cov(X̄, S²) = μ₃/n.
- Pictures use Sigma = A A^T with A = [[1, 0], [0.8, 0.6]], so Sigma = [[1, 0.8], [0.8, 1]];
  Sigma^{-1/2} = [[1.4907, -0.7454], [-0.7454, 1.4907]], and Sigma^{-1/2} A =
  [[0.8944, -0.4472], [0.4472, 0.8944]] is orthogonal, so the whitened cloud is a rotated Z cloud.
  Affine stage B = [[0, 1.2], [-0.8, 0]], c = (0.5, 0.3); B Sigma B^T = [[1.44, -0.768], [-0.768, 0.64]].
  Clouds: 300 N(0, I) pairs inside radius 2.5, kit.rng(1010); contours are images of the radius-2 circle.
- Singular slide: A = [[1, 0], [0.5, eps]], |Sigma| = eps², eps animated from 0.8 (|Sigma| = 0.64) to 0.
- Random-sign scatter: 300 draws of (X, WX) with |X| < 2.8, kit.rng(1011).
- Conditionals picture: unit variances, rho = 0.7, kit.rng(1012); mean line 0.7x,
  conditional sd sqrt(1 - 0.49) = sqrt(0.51) = 0.7141, so ±2 sd = ±1.428 (shown as ±1.43).
- Polar slide: 4,000 N(0, I) pairs, kit.rng(1015); mean of R² is 2.04 (theory 2).
- Mean against variance, n = 5, 1,500 samples each: normal kit.rng(1013), sample corr 0.014,
  sample cov 0.004 (theory 0); Exp(1) kit.rng(1014), sample corr 0.71, sample cov 0.428
  (theory mu_3/n = 2/5 = 0.4). Off the axes: 1 normal sample (|x̄| > 1.5), 11 exponential (S² > 8 or x̄ > 3).
"""

import numpy as np
from manim import *
from scipy import stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken


# The kit reads Σ as "the sum of". Here Σ is always a covariance matrix, so the voice
# says "capital sigma" (lower-case σ stays "sigma"). The kit has no rule for ε or Λ.
EXTRA_SAY = [("Σ", "capital sigma"), ("ε", "epsilon"), ("Λ", "capital lambda")]


def voiced(text: str) -> str:
    out = []
    for sentence in split_sentences(text):
        for a, b in EXTRA_SAY:
            sentence = sentence.replace(a, b)
        v = spoken(sentence)
        out.append(v[:1].upper() + v[1:])
    return " ".join(out)


# Shared pictures: one cloud of standard normal pairs, and the matrix A with
# Sigma = A A^T = [[1, 0.8], [0.8, 1]].
A_MAT = np.array([[1.0, 0.0], [0.8, 0.6]])
B_MAT = np.array([[0.0, 1.2], [-0.8, 0.0]])
C_VEC = np.array([0.5, 0.3])


def normal_cloud(seed: int, n: int = 300, radius: float = 2.5) -> np.ndarray:
    """n standard normal pairs inside a disc, so every image stays on the axes."""
    z = kit.rng(seed).normal(size=(4 * n, 2))
    return z[np.hypot(z[:, 0], z[:, 1]) < radius][:n]


def plane(lim: float = 3.5, size: float = 3.4):
    return kit.axes([-lim, lim, 1], [-lim, lim, 1], width=size, height=size,
                    x_numbers=[-2, 0, 2], y_numbers=[-2, 0, 2])


def cloud_dots(ax, pts, color, radius=0.035, opacity=0.6):
    return kit.scatter(ax, pts[:, 0], pts[:, 1], color=color, radius=radius, opacity=opacity)


def contour(ax, m, c=(0.0, 0.0), color=th.INK_3):
    """Image of the radius-2 circle under x -> m x + c: a contour of N(c, m m^T)."""
    return ax.plot_parametric_curve(
        lambda t: np.array([*(np.asarray(m) @ np.array([2 * np.cos(t), 2 * np.sin(t)]) + np.asarray(c))]),
        t_range=[0, TAU, TAU / 120], color=color, stroke_width=2.5)


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in EXTRA_SAY):
            say = voiced(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Several variables at once, as theorems. What happens when the quantities you care "
                "about are tangled together?"
            )
        )
        self.left_open()
        self.fubini()
        self.mvn_def()
        self.singular()
        self.affine()
        self.zero_cov()
        self.conditionals()
        self.whitening()
        self.polar()
        self.sum_of_squares()
        self.mean_var_indep()
        self.mean_var_picture()
        self.conditions()
        self.closing_slide(
            [
                r"Product measure + Tonelli/Fubini justify iterated integrals.",
                r"MVN via $\mu+AZ$; affine images stay normal; singular $\Sigma$ allowed.",
                r"Zero covariance $\Rightarrow$ independence only under joint normality.",
                r"Orthogonal transform: $\bar X$ and $S^{2}$ are independent for normal samples.",
            ],
            narration=(
                "Here is what to keep. Product measures and Tonelli or Fubini justify every iterated "
                "integral. "
                "The multivariate normal is an affine image of independent standards, so singular "
                "covariances are allowed and affine images stay normal. "
                "Zero covariance implies independence only when the whole vector is jointly normal. "
                "And an orthogonal transform proves that the sample mean and sample variance are "
                "independent for a normal sample. "
                "The next chapter is Sampling distributions, and it is built on that fact."
            ),
            stepping_up=(
                "The research lecture asks what happens when dimension grows, and when the Gaussian "
                "assumption itself is in doubt."
            ),
            book_section="s-stepping-up",
        )

    def left_open(self):
        self.slide("left-open", "What the undergraduate argument left open",
                   book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"Joint densities, marginals by integrating out, conditionals by rescaling, independence by "
            r"factorisation and rectangular support.",
            self.tier, title="Already in hand", width=12.4, size=th.SIZE_SMALL,
        )
        gaps = kit.bullets(
            [
                r"What licenses swapping the order of a double integral?",
                r"What is a multivariate normal when $\Sigma$ is singular and has no density?",
                r"Why are $\bar X$ and $S^{2}$ independent for a normal sample?",
            ],
            width=12.0, size=th.SIZE_SMALL, marker_color=self.color,
        )
        head = kit.label("Left open", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        col = VGroup(known, VGroup(head, gaps).arrange(DOWN, buff=0.25, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The undergraduate lecture treated a joint density as a given object: write it down, "
            "integrate out, divide, and check the support. "
            "Two things were left unexamined. "
            "Nothing justified the freedom to swap the order of a double integral. "
            "Nothing was said about a multivariate normal whose covariance is too degenerate to have a "
            "density. "
            "This lecture supplies both, and proves that the sample mean and sample variance are "
            "independent for a normal sample."
        ) as t:
            self.play(FadeIn(known), run_time=1.0)
            t.wait_until("Two things")
            self.play(FadeIn(head), run_time=0.4)
            for i, cue in enumerate(["Nothing justified", "Nothing was said",
                                     "This lecture supplies"]):
                t.wait_until(cue)
                self.play(FadeIn(gaps[i], shift=RIGHT * 0.1), run_time=0.55)

    def fubini(self):
        self.slide("fubini", "Product measures and Fubini–Tonelli",
                   book_section="s-product-measures-and-fubini-tonelli")
        product = kit.formula(
            r"(P_{X}\times P_{Y})(A\times B)=P_{X}(A)\,P_{Y}(B)"
        )
        tonelli = kit.callout(
            "theorem",
            r"Tonelli: non-negative integrands — swap freely; no cancellation can hide.",
            self.tier, title="Tonelli", width=6.0, size=th.SIZE_SMALL,
        )
        fubini = kit.callout(
            "theorem",
            r"Fubini: signed integrands — need $\mathbb{E}[|XY|]<\infty$, or the iterated integrals "
            r"can disagree.",
            self.tier, title="Fubini", width=6.0, size=th.SIZE_SMALL,
        )
        note = kit.prose(
            r"Every ``sum out the other variable'' step since undergrad is Tonelli on a non-negative "
            r"density.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.2,
        )
        row = VGroup(tonelli, fubini).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        col = VGroup(product, row, note).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "For independent X and Y, the joint law is the product measure: on rectangles it multiplies, "
            "and it extends uniquely to every measurable set. "
            "That is the formal statement behind writing the joint density as a product. "
            "Tonelli's theorem grants swapping the order for non-negative integrands with no further "
            "condition. "
            "Fubini's theorem grants it for signed integrands, provided the absolute expectation is "
            "finite. "
            "Without that, the two iterated integrals can genuinely disagree. "
            "A signed integrand can cancel in one order and not in the other. "
            "Tonelli does not rescue you once the integrand changes sign. "
            "Every time the undergraduate lecture summed out a non-negative density, it was using Tonelli."
        ) as t:
            self.play(Write(product), run_time=1.2)
            t.wait_until("Tonelli's theorem")
            self.play(FadeIn(tonelli), run_time=0.8)
            t.wait_until("Fubini's theorem")
            self.play(FadeIn(fubini), FadeIn(note), run_time=1.0)

    def mvn_def(self):
        self.slide("mvn-def", "Multivariate normal: an affine definition",
                   book_section="s-the-multivariate-normal")
        form = kit.formula(
            r"\mathbf{X}=\mu+A\mathbf{Z},\quad Z_{i}\ \text{i.i.d.\ }N(0,1),\quad AA^{\top}=\Sigma"
        )
        alt = kit.prose(
            r"Equivalently, characteristic function "
            r"$\varphi(t)=\exp\!\bigl(it^{\top}\mu-\tfrac12 t^{\top}\Sigma t\bigr)$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.2,
        )
        points = kit.bullets(
            [
                r"Covers singular $\Sigma$: mass on a lower-dimensional affine subspace; no Lebesgue "
                r"density on $\mathbb{R}^{k}$.",
                r"The familiar density with $|\Sigma|^{-1/2}$ is only the invertible special case.",
            ],
            width=12.0, size=th.SIZE_SMALL,
        )
        col = VGroup(form, alt, points).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Define a random vector to be multivariate normal when it is an affine image of independent "
            "standard normals: μ plus A Z, with A A transpose equal to Σ. "
            "The characteristic function definition is equivalent, and both cover the case where Σ is "
            "singular. "
            "Then the vector places all its mass on a lower-dimensional subspace and has no ordinary "
            "density. "
            "The familiar density formula is only the special case where Σ is invertible."
        ) as t:
            self.play(Write(form), run_time=1.3)
            t.wait_until("The characteristic")
            self.play(FadeIn(alt), run_time=0.8)
            t.wait_until("Then the vector")
            self.play(FadeIn(points[0]), run_time=0.6)
            t.wait_until("The familiar density")
            self.play(FadeIn(points[1]), run_time=0.6)

    def singular(self):
        self.slide("singular", "A singular covariance has no density",
                   book_section="s-the-multivariate-normal")
        ax = plane(lim=3.5, size=3.6)
        z = normal_cloud(1010)
        eps = ValueTracker(0.8)
        dots = always_redraw(lambda: kit.scatter(ax, z[:, 0], 0.5 * z[:, 0] + eps.get_value() * z[:, 1],
                                                 color=self.color, radius=0.035, opacity=0.6))
        line = ax.plot(lambda x: 0.5 * x, x_range=[-3.2, 3.2], color=th.BAD, stroke_width=3)
        eq = kit.math_label(r"A=\begin{pmatrix}1&0\\0.5&\varepsilon\end{pmatrix},\ \ |\Sigma|=\varepsilon^{2}",
                            size=th.SIZE_LABEL, color=th.INK_2)
        eq.next_to(ax, DOWN, 0.2)
        det_val = DecimalNumber(0.64, num_decimal_places=2, font_size=th.SIZE_LABEL * th.TEX_SCALE, color=th.BAD)
        det_lab = VGroup(kit.math_label(r"|\Sigma|=", size=th.SIZE_LABEL, color=th.BAD), det_val)
        det_lab.arrange(RIGHT, buff=0.08).next_to(ax.c2p(-3.5, 3.5), RIGHT, 0.25).shift(DOWN * 0.15)
        det_val.add_updater(lambda m: m.set_value(eps.get_value() ** 2))
        plot = VGroup(ax, line, eq, det_lab)
        text = kit.bullets(
            [
                r"If $A$ is not full rank, $\mathbf{X}=\mu+A\mathbf{Z}$ lives on a lower-dimensional affine subspace.",
                r"$|\Sigma|^{-1/2}$ and $\Sigma^{-1}$ do not exist. The density formula is not the definition.",
                r"The affine definition, and the characteristic function, still describe the law.",
            ],
            width=7.4, size=th.SIZE_SMALL,
        )
        row = VGroup(plot, text).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "When the covariance is singular, the vector does not spread over the whole space. "
            "Take A with a second row of 0.5 and ε, and shrink ε to zero. "
            "The cloud flattens, the determinant ε squared falls to zero, and all the mass lands on a line. "
            "There is no density with respect to area on the plane, so the usual formula with the inverse "
            "square root of the determinant does not exist. "
            "That is not a numerical inconvenience. The quantities are undefined. "
            "The affine definition, and the characteristic function, are what still describe the distribution."
        ) as t:
            self.play(Create(ax), FadeIn(eq), run_time=0.9)
            self.play(FadeIn(dots), FadeIn(det_lab), run_time=0.8)
            t.wait_until("The cloud flattens")
            self.play(eps.animate.set_value(0.0), run_time=3.0)
            self.play(Create(line), run_time=0.6)
            t.wait_until("There is no density")
            self.play(FadeIn(text[0]), FadeIn(text[1]), run_time=0.8)
            t.wait_until("The affine definition")
            self.play(FadeIn(text[2]), run_time=0.6)

    def affine(self):
        self.slide("affine", "Affine images stay normal",
                   book_section="s-the-multivariate-normal")
        thm = VGroup(
            kit.formula(r"\mathbf{X}\sim N(\mu,\Sigma)\ \Rightarrow", size=th.SIZE_MATH_SMALL),
            kit.formula(r"B\mathbf{X}+c\sim N(B\mu+c,\ B\Sigma B^{\top})", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        proof = kit.prose(
            r"One line: $B\mathbf{X}+c=(B\mu+c)+(BA)\mathbf{Z}$ is again an affine image of "
            r"$\mathbf{Z}$. Marginals are normal because selecting coordinates is an affine map.",
            size=th.SIZE_SMALL, color=th.INK_2, width=6.6,
        )
        left = VGroup(thm, proof).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        ax = plane(lim=3.5, size=3.8)
        z = normal_cloud(1010)
        stages = [z, z @ A_MAT.T, z @ (B_MAT @ A_MAT).T + C_VEC]
        dots = cloud_dots(ax, stages[0], self.color)
        targets = [cloud_dots(ax, p, self.color) for p in stages[1:]]
        rings = [contour(ax, np.eye(2)), contour(ax, A_MAT), contour(ax, B_MAT @ A_MAT, C_VEC)]
        names = [kit.math_label(tex, size=th.SIZE_LABEL, color=th.INK_2).next_to(ax, DOWN, 0.2)
                 for tex in (r"\mathbf{Z}\sim N(0,I)", r"\mathbf{X}=A\mathbf{Z}",
                             r"B\mathbf{X}+c")]
        plot = VGroup(ax, dots, rings[0], names[0])
        row = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        self.place(row)
        # Built after placing, so the later stages land on the placed axes.
        targets = [cloud_dots(ax, p, self.color) for p in stages[1:]]
        rings = [rings[0], contour(ax, A_MAT), contour(ax, B_MAT @ A_MAT, C_VEC)]
        for n in names[1:]:
            n.move_to(names[0])
        with self.narrate(
            "Affine images of a normal vector stay normal. "
            "If X is normal with mean μ and covariance Σ, then B X plus c is normal with mean B μ plus "
            "c and covariance B Σ B transpose. "
            "In the picture, a cloud of standard normal pairs is stretched by A into an ellipse, then "
            "turned and shifted by B and c: the contour stays an ellipse at every step. "
            "The proof is one line from the affine definition: B X plus c is itself an affine image of "
            "Z. "
            "Marginals are normal because selecting a subset of coordinates is an affine map."
        ) as t:
            self.play(Write(thm), Create(ax), FadeIn(dots), Create(rings[0]), FadeIn(names[0]), run_time=1.4)
            t.wait_until("In the picture")
            self.play(Transform(dots, targets[0]), Transform(rings[0], rings[1]),
                      Transform(names[0], names[1]), run_time=1.8)
            self.play(Transform(dots, targets[1]), Transform(rings[0], rings[2]),
                      Transform(names[0], names[2]), run_time=1.8)
            t.wait_until("The proof is")
            self.play(FadeIn(proof), run_time=0.9)

    def zero_cov(self):
        self.slide("zero-cov", "Zero covariance is independence — only jointly",
                   book_section="s-the-multivariate-normal")
        counter = kit.callout(
            "warning",
            r"$X\sim N(0,1)$, $W=\pm 1$ independent and equiprobable, $Y=WX$. "
            r"Then $Y\sim N(0,1)$ and $\operatorname{Cov}(X,Y)=0$, yet $(X,Y)$ is not jointly normal: "
            r"its mass lies on two lines.",
            self.tier, title="Counterexample", width=7.0, size=th.SIZE_SMALL,
        )
        ax = plane(lim=3.0, size=3.8)
        r = kit.rng(1011)
        x = r.normal(size=600)
        x = x[np.abs(x) < 2.8][:300]
        w = r.choice([-1.0, 1.0], size=x.size)
        l1 = ax.plot(lambda v: v, x_range=[-2.9, 2.9], color=th.RULE_STRONG, stroke_width=2)
        l2 = ax.plot(lambda v: -v, x_range=[-2.9, 2.9], color=th.RULE_STRONG, stroke_width=2)
        dots = kit.scatter(ax, x, w * x, color=self.color, radius=0.04, opacity=0.7)
        lab = kit.label("300 draws of (X, WX)", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, DOWN, 0.15)
        plot = VGroup(ax, l1, l2, dots, lab)
        row = VGroup(counter, plot).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "If a jointly normal vector has a block-diagonal covariance, the blocks are independent, "
            "because the characteristic function factors. "
            "That is stronger than zero covariance implying independence in general, which is false. "
            "Let X be standard normal and Y equal W times X for an independent random sign. "
            "Then Y is also standard normal and the covariance is zero, yet the pair is strongly "
            "dependent: its mass lies on two lines, not spread over the plane."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Let X be")
            self.play(FadeIn(counter), Create(l1), Create(l2), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.01), FadeIn(lab),
                      run_time=2.2)

    def conditionals(self):
        self.slide("conditionals", "Conditionals are normal with a linear mean",
                   book_section="s-the-multivariate-normal")
        d = kit.Derivation(
            [
                r"\mathbb{E}[Y\mid X=x]&=\mu_{Y}+\Sigma_{YX}\Sigma_{XX}^{-1}(x-\mu_{X})",
                r"\operatorname{Cov}(Y\mid X=x)&=\Sigma_{YY}-\Sigma_{YX}\Sigma_{XX}^{-1}\Sigma_{XY}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        # Unit variances, correlation 0.7: mean line 0.7x, conditional sd sqrt(0.51) at every x.
        ax = plane(lim=3.0, size=3.3)
        z = normal_cloud(1012, radius=2.6)
        pts = np.column_stack([z[:, 0], 0.7 * z[:, 0] + np.sqrt(0.51) * z[:, 1]])
        dots = cloud_dots(ax, pts, th.INK_4, opacity=0.5)
        mean_line = ax.plot(lambda v: 0.7 * v, x_range=[-2.9, 2.9], color=self.color, stroke_width=3.5)
        sd = 2 * np.sqrt(0.51)
        bands = VGroup(*[Line(ax.c2p(x0, 0.7 * x0 - sd), ax.c2p(x0, 0.7 * x0 + sd), color=th.BAD,
                              stroke_width=5) for x0 in (-1.5, 0.0, 1.5)])
        plot = VGroup(ax, dots, mean_line, bands)
        note = kit.prose(
            r"With unit variances and correlation 0.7: the mean is the line $0.7x$, and $\pm 2$ "
            r"conditional standard deviations, $\pm 2\sqrt{0.51}\approx\pm1.43$, give bars of one "
            r"length at every $x$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=7.4,
        )
        bottom = VGroup(plot, note).arrange(RIGHT, buff=0.7)
        col = VGroup(d, bottom).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        bottom.set_x(0)
        self.place(col, "top")
        with self.narrate(
            "Partition a jointly normal vector into X and Y, with the covariance of X invertible. "
            "Then Y given X equals x is normal, with mean equal to μ Y plus Σ Y X times Σ X X inverse "
            "times x minus μ X. "
            "The conditional covariance is the Schur complement, Σ Y Y minus Σ Y X times Σ X X inverse times "
            "Σ X Y, and it does not depend on x. "
            "In two dimensions with correlation 0.7, the conditional mean is the line 0.7 x, and the "
            "spread around it is the same wherever you slice. "
            "The mean is linear in x because conditioning here can be realised as an affine "
            "transformation of the jointly normal vector."
        ) as t:
            self.play(d.show(0), Create(ax), FadeIn(dots), run_time=1.3)
            t.wait_until("The conditional covariance")
            self.play(d.show(1), run_time=1.1)
            t.wait_until("In two dimensions")
            self.play(Create(mean_line), run_time=0.9)
            self.play(LaggedStart(*[GrowFromCenter(b) for b in bands], lag_ratio=0.3), FadeIn(note),
                      run_time=1.4)

    def whitening(self):
        self.slide("whitening", "Whitening turns an ellipse into a circle",
                   book_section="s-spectral-decomposition-whitening-and-a-jacobian-in-two-dimensions")
        spec = kit.formula(r"\Sigma=Q\Lambda Q^{\top},\quad \Sigma^{-1/2}=Q\Lambda^{-1/2}Q^{\top}",
                           size=th.SIZE_MATH_SMALL)
        white = kit.formula(r"\mathbf{Z}=\Sigma^{-1/2}(\mathbf{X}-\mu)\sim N(0,I)", size=th.SIZE_MATH_SMALL)
        note = kit.prose(
            r"Here $\Sigma=\begin{pmatrix}1&0.8\\0.8&1\end{pmatrix}$. The whitened cloud is round: "
            r"$\operatorname{Cov}(\mathbf{Z})=I$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=6.4,
        )
        left = VGroup(spec, white, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = plane(lim=3.5, size=3.8)
        z = normal_cloud(1010)
        x = z @ A_MAT.T
        dots = cloud_dots(ax, x, self.color)
        ring = contour(ax, A_MAT)
        plot = VGroup(ax, dots, ring)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        self.place(row)
        o = np.array([[0.8944, -0.4472], [0.4472, 0.8944]])  # Sigma^{-1/2} A, an orthogonal matrix
        white_dots = cloud_dots(ax, x @ np.linalg.inv(A_MAT).T @ o.T, self.color)
        white_ring = contour(ax, np.eye(2))
        with self.narrate(
            "Every covariance admits a spectral decomposition, Q Λ Q transpose, with Q orthogonal and "
            "Λ diagonal and non-negative. "
            "When Σ is invertible, Σ to the minus one half defines the whitening transform. "
            "It turns any normal vector into a standard one. "
            "Apply it to a cloud with correlation 0.8, and the ellipse becomes a circle."
        ) as t:
            self.play(Write(spec), Create(ax), FadeIn(dots), Create(ring), run_time=1.3)
            t.wait_until("When Σ is invertible")
            self.play(Write(white), run_time=1.0)
            t.wait_until("Apply it")
            self.play(Transform(dots, white_dots), Transform(ring, white_ring), run_time=2.2)
            self.play(FadeIn(note), run_time=0.6)

    def polar(self):
        self.slide("polar", "A Jacobian in two dimensions: polar coordinates",
                   book_section="s-spectral-decomposition-whitening-and-a-jacobian-in-two-dimensions")
        polar = kit.Derivation(
            [
                r"Z_{1},Z_{2}\ \text{i.i.d.\ }N(0,1):\quad "
                r"dz_{1}\,dz_{2}=r\,dr\,d\theta",
                r"f(r,\theta)&=\tfrac{1}{2\pi}e^{-r^{2}/2}\cdot r",
                r"R^{2}&\sim\chi^{2}_{2}=\mathrm{Exp}(\mathrm{rate}\ \tfrac12),\quad "
                r"\Theta\sim\mathrm{Uniform}[0,2\pi)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        # 4,000 simulated pairs: the histogram of R^2 against the density e^{-s/2}/2.
        r2 = (kit.rng(1015).normal(size=(4000, 2)) ** 2).sum(axis=1)
        ax = kit.axes([0, 10, 2], [0, 0.5, 0.25], width=4.8, height=2.2, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8, 10], x_label=r"r^{2}")
        hist = kit.RunningHistogram(ax, np.linspace(0, 10, 21), color=self.colors[1], fill_opacity=0.35)
        curve = ax.plot(lambda v: 0.5 * np.exp(-v / 2), x_range=[0, 10], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        key = kit.legend([(r"\text{simulated }R^{2}", self.colors[1]), (r"\tfrac12 e^{-s/2}", self.color)])
        key.next_to(ax.c2p(10, 0.5), LEFT, 0.0).align_to(ax.c2p(10, 0.5), UP)
        plot = VGroup(ax, hist.bars, curve, key)
        note = kit.prose(
            r"Reading the map backward is Box–Muller: two uniforms $\to$ two independent normals.",
            size=th.SIZE_SMALL, color=th.INK_3, width=6.4,
        )
        bottom = VGroup(plot, note).arrange(RIGHT, buff=0.7)
        col = VGroup(polar, bottom).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        bottom.set_x(0)
        self.place(col, "top")
        with self.narrate(
            "For two independent standards, switch to polar coordinates. "
            "The Jacobian contributes a factor of r, and the joint density factors: R and theta are "
            "independent, theta is uniform on 0 to 2 pi, and R squared is chi-square with 2 degrees of "
            "freedom. "
            "Four thousand simulated pairs give a histogram of R squared that matches the exponential "
            "density with rate one half. "
            "Reading the transformation backward is the Box Muller method for generating normals from "
            "uniforms."
        ) as t:
            self.play(polar.show(0), run_time=1.0)
            t.wait_until("The Jacobian")
            self.play(polar.show(1), run_time=1.0)
            self.play(polar.show(2), run_time=1.0)
            t.wait_until("Four thousand")
            self.play(Create(ax), Create(curve), FadeIn(key), run_time=0.9)
            self.add(hist.bars)
            for k in (100, 1000, 4000):
                hist.values = r2[:k].tolist()
                self.play(hist.update(), run_time=0.8)
            t.wait_until("Reading the transformation")
            self.play(FadeIn(note), run_time=0.7)

    def sum_of_squares(self):
        self.slide("sum-of-squares", "The identity that isolates S²",
                   book_section="s-independence-of-the-sample-mean-and-sample-variance")
        setup = kit.prose(
            r"$Z_{i}=(X_{i}-\mu)/\sigma$; orthogonal $O$ with first row $(1/\sqrt{n},\ldots,1/\sqrt{n})$; "
            r"$\mathbf{Y}=O\mathbf{Z}$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=None,
        )
        d = kit.Derivation(
            [
                r"\sum_{i=1}^{n}(X_{i}-\mu)^{2}"
                r"&=\sum_{i=1}^{n}(X_{i}-\bar X)^{2}+n(\bar X-\mu)^{2}",
                r"\sum_{i=1}^{n}Z_{i}^{2}-Y_{1}^{2}"
                r"&=\frac{1}{\sigma^{2}}\sum_{i}(X_{i}-\mu)^{2}-n\Bigl(\frac{\bar X-\mu}{\sigma}\Bigr)^{2}",
                r"&=\frac{(n-1)S^{2}}{\sigma^{2}}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(
            r"$O$ preserves length, so the leftover is $\sum_{i=2}^{n}Y_i^2$: the scaled sample variance.",
            size=th.SIZE_SMALL, color=th.INK_2, width=None,
        )
        col = VGroup(setup, d, note).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Write Z i for X i minus μ, over σ. "
            "Let O be an orthogonal matrix whose first row is the constant vector 1 over root n, and set Y equal to O Z. "
            "Expand the sum of squared deviations from μ, and it splits into the sum of squared deviations "
            "from the sample mean, plus n times the squared distance of the mean from μ. "
            "Standardise, and subtract Y 1 squared, which is n times the squared standardised mean. "
            "What remains is n minus 1 times S squared, over σ squared. "
            "That leftover sum uses only the coordinates Y 2 through Y n. "
            "The sample mean uses only Y 1. Separating them is what independence will turn on."
        ) as t:
            self.play(FadeIn(setup), d.show(0), run_time=1.2)
            t.wait_until("Standardise")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("What remains")
            self.play(d.show(2), FadeIn(note), run_time=1.0)

    def mean_var_indep(self):
        self.slide("mean-var-indep", "Why X̄ and S² are independent",
                   book_section="s-independence-of-the-sample-mean-and-sample-variance")
        d = kit.Derivation(
            [
                r"\operatorname{Cov}(\mathbf{Y})=OIO^{\top}=I"
                r"\ \Rightarrow\ Y_{1},\ldots,Y_{n}\ \text{independent}",
                r"\sum Y_{i}^{2}=\sum Z_{i}^{2},\quad "
                r"Y_{1}=\sqrt n\,(\bar X-\mu)/\sigma",
                r"\sum_{i=2}^{n}Y_{i}^{2}=\frac{(n-1)S^{2}}{\sigma^{2}}",
                r"\bar X=g(Y_{1}),\ S^{2}=h(Y_{2},\ldots,Y_{n})"
                r"\Rightarrow\ \bar X\text{ and }S^{2}\text{ are independent}",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.26,
        )
        note = kit.prose(
            r"Orthogonality does two jobs: it diagonalises the covariance and preserves length.",
            size=th.SIZE_SMALL, color=self.color, width=None,
        )
        col = VGroup(d, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "For a normal sample, standardise and apply an orthogonal matrix whose first row is the "
            "constant vector 1 over root n. "
            "Orthogonality makes the transformed coordinates uncorrelated, hence independent under "
            "joint normality. "
            "The same orthogonality preserves total squared length, so the sum of Y i squared from 2 "
            "to n equals n minus 1 times S squared over σ squared. "
            "The sample mean is a function of Y 1 alone, and S squared is a function of the rest. "
            "Independence of the mean and the variance follows — a fact with no counterpart outside "
            "the normal family."
        ) as t:
            t.wait_until("Orthogonality makes")
            self.play(d.show(0), run_time=1.1)
            t.wait_until("The same orthogonality")
            self.play(d.show(1), d.show(2), run_time=1.4)
            t.wait_until("The sample mean")
            self.play(d.show(3), FadeIn(note), run_time=1.2)

    def mean_var_picture(self):
        self.slide("mean-var-picture", "Normal samples against exponential samples",
                   book_section="s-where-the-conditions-bite")
        n_rep = 1500
        normal = kit.rng(1013).normal(size=(n_rep, 5))
        expo = kit.rng(1014).exponential(size=(n_rep, 5))
        panels = VGroup()
        clouds = []
        for data, lo, hi, nums, name, color in [
            (normal, -1.5, 1.5, [-1, 0, 1], r"N(0,1):\ \operatorname{Cov}(\bar X,S^{2})=0", self.color),
            (expo, 0.0, 3.0, [0, 1, 2, 3], r"\mathrm{Exp}(1):\ \operatorname{Cov}(\bar X,S^{2})=\mu_{3}/n=0.4",
             self.colors[1]),
        ]:
            m, s2 = data.mean(axis=1), data.var(axis=1, ddof=1)
            keep = (m > lo) & (m < hi) & (s2 < 8)
            ax = kit.axes([lo, hi, 0.5], [0, 8, 2], width=4.6, height=2.25, x_numbers=nums,
                          y_numbers=[0, 2, 4, 6, 8], x_label=r"\bar x", y_label=r"s^{2}")
            dots = kit.scatter(ax, m[keep], s2[keep], color=color, radius=0.025, opacity=0.45)
            cap = kit.math_label(name, size=th.SIZE_LABEL, color=th.INK_2).next_to(ax, DOWN, 0.5)
            panels.add(VGroup(ax, dots, cap))
            clouds.append(dots)
        panels.arrange(RIGHT, buff=1.0)
        note = kit.prose(
            r"1{,}500 samples of size $n=5$. Normal: no tilt. Exponential: larger means, larger variances.",
            size=th.SIZE_SMALL, color=th.INK_3, width=None,
        )
        col = VGroup(panels, note).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Here is what the theorem looks like, and what happens without it. "
            "Draw fifteen hundred normal samples of size 5, and plot each sample's mean against its "
            "variance. "
            "The cloud has no tilt: the mean and the variance are independent. "
            "Do the same with exponential samples, and the cloud tilts upward. "
            "The covariance is μ three over n, here 2 over 5, so a large mean tends to come with a large "
            "variance."
        ) as t:
            self.play(Create(panels[0][0]), Create(panels[1][0]), run_time=0.9)
            t.wait_until("Draw fifteen")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in clouds[0]], lag_ratio=0.002),
                      run_time=2.0)
            t.wait_until("The cloud has")
            self.play(FadeIn(panels[0][2]), run_time=0.6)
            t.wait_until("Do the same")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in clouds[1]], lag_ratio=0.002),
                      run_time=2.0)
            t.wait_until("The covariance is")
            self.play(FadeIn(panels[1][2]), FadeIn(note), run_time=0.8)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite",
                   book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"Jointly normal is stronger than marginally normal (the random-sign example).",
                r"Fubini needs integrability; a signed double integral can disagree by order.",
                r"Singular $\Sigma$: $|\Sigma|^{-1/2}$ and $\Sigma^{-1}$ do not exist.",
                r"Outside normality, $\operatorname{Cov}(\bar X,S^{2})=\mu_{3}/n$; exact $t$ and "
                r"$\chi^{2}$ laws fail.",
            ],
            width=12.2, size=th.SIZE_SMALL, marker_color=th.BAD, buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four places the conditions bite. "
            "Jointly normal is stronger than each coordinate merely being normal. "
            "Fubini needs absolute integrability; without it, a signed double integral can give "
            "different answers by order. "
            "Writing the density formula for a singular covariance is not a computational inconvenience: "
            "the quantities do not exist. "
            "And outside the normal family, the covariance of the sample mean and sample variance "
            "equals μ three over n, and outside the normal family the exact t and chi-square sampling "
            "distributions fail. "
            "Even a zero third moment only makes them uncorrelated. Dependence can remain."
        ) as t:
            for i, cue in enumerate(["Jointly normal is stronger", "Fubini needs",
                                     "Writing the density", "And outside the normal"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.12), run_time=0.55)
