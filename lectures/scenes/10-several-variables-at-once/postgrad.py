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
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


class Lecture(kit.Lecture):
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
        self.sum_of_squares()
        self.mean_var_indep()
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
        col = VGroup(known, VGroup(head, gaps).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.5, aligned_edge=LEFT)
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
        ax = kit.axes([-2.4, 2.4, 1], [-2.4, 2.4, 1], width=4.4, height=3.6, show_y_axis=True,
                      x_numbers=[-2, 0, 2], y_numbers=[-2, 0, 2])
        line = ax.plot(lambda x: 0.5 * x, x_range=[-2.1, 2.1], color=self.color, stroke_width=4)
        tag = kit.prose(r"All the mass on a line.", size=th.SIZE_SMALL, color=self.color, width=None)
        tag.next_to(ax, DOWN, buff=0.2)
        plot = VGroup(ax, line, tag)
        text = kit.bullets(
            [
                r"If $A$ is not full rank, $\mathbf{X}=\mu+A\mathbf{Z}$ lives on a lower-dimensional affine subspace.",
                r"$|\Sigma|^{-1/2}$ and $\Sigma^{-1}$ do not exist. The density formula is not the definition.",
                r"The affine definition, and the characteristic function, still describe the law.",
            ],
            width=7.2, size=th.SIZE_SMALL,
        )
        row = VGroup(plot, text).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "When the covariance is singular, the vector does not spread over the whole space. "
            "It places all its mass on a lower-dimensional affine subspace, a line in the picture. "
            "There is no density with respect to area on the plane, so the usual formula with the inverse "
            "square root of the determinant does not exist. "
            "That is not a numerical inconvenience. The quantities are undefined. "
            "The affine definition, and the characteristic function, are what still describe the distribution."
        ) as t:
            self.play(Create(ax), Create(line), FadeIn(tag), run_time=1.2)
            t.wait_until("There is no density")
            self.play(FadeIn(text[0]), FadeIn(text[1]), run_time=0.8)
            t.wait_until("The affine definition")
            self.play(FadeIn(text[2]), run_time=0.6)

    def affine(self):
        self.slide("affine", "Affine images stay normal",
                   book_section="s-the-multivariate-normal")
        thm = kit.formula(
            r"\mathbf{X}\sim N(\mu,\Sigma)\ \Rightarrow\ "
            r"B\mathbf{X}+c\sim N(B\mu+c,\ B\Sigma B^{\top})"
        )
        proof = kit.prose(
            r"One line: $B\mathbf{X}+c=(B\mu+c)+(BA)\mathbf{Z}$ is again an affine image of "
            r"$\mathbf{Z}$. Marginals are normal because selecting coordinates is an affine map.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.2,
        )
        col = VGroup(thm, proof).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Affine images of a normal vector stay normal. "
            "If X is normal with mean μ and covariance Σ, then B X plus c is normal with mean B μ plus "
            "c and covariance B Σ B transpose. "
            "The proof is one line from the affine definition: B X plus c is itself an affine image of "
            "Z. "
            "Marginals are normal because selecting a subset of coordinates is an affine map."
        ) as t:
            self.play(Write(thm), run_time=1.4)
            t.wait_until("The proof is")
            self.play(FadeIn(proof), run_time=0.9)

    def zero_cov(self):
        self.slide("zero-cov", "Zero covariance is independence — only jointly",
                   book_section="s-the-multivariate-normal")
        thm = kit.callout(
            "theorem",
            r"If $\mathbf{X}\sim N(\mu,\Sigma)$ and $\Sigma$ is block-diagonal, the blocks are "
            r"independent: the characteristic function factors.",
            self.tier, width=12.2, size=th.SIZE_SMALL,
        )
        counter = kit.callout(
            "warning",
            r"Counterexample: $X\sim N(0,1)$, $W=\pm 1$ independent equiprobable, $Y=WX$. "
            r"Then $Y\sim N(0,1)$ and $\operatorname{Cov}(X,Y)=0$, yet $(X,Y)$ is not jointly normal — "
            r"mass lies on two lines.",
            self.tier, width=12.2, size=th.SIZE_SMALL,
        )
        # Sketch two lines y=x and y=-x
        ax = kit.axes([-2.5, 2.5, 1], [-2.5, 2.5, 1], width=4.2, height=3.2, show_y_axis=True,
                      x_numbers=[-2, 0, 2], y_numbers=[-2, 0, 2])
        l1 = ax.plot(lambda x: x, x_range=[-2.2, 2.2], color=self.color, stroke_width=3)
        l2 = ax.plot(lambda x: -x, x_range=[-2.2, 2.2], color=self.colors[1], stroke_width=3)
        lab = kit.label("mass on two lines", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, DOWN, 0.15)
        plot = VGroup(ax, l1, l2, lab)
        left = VGroup(thm, counter).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "If a jointly normal vector has a block-diagonal covariance, the blocks are independent, "
            "because the characteristic function factors. "
            "That is stronger than zero covariance implying independence in general, which is false. "
            "Let X be standard normal and Y equal W times X for an independent random sign. "
            "Then Y is also standard normal and the covariance is zero, yet the pair is strongly "
            "dependent: its mass lies on two lines, not spread over the plane."
        ) as t:
            self.play(FadeIn(thm), run_time=1.0)
            t.wait_until("Let X be")
            self.play(FadeIn(counter), Create(ax), Create(l1), Create(l2), FadeIn(lab),
                      run_time=1.6)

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
        note = kit.prose(
            r"The conditional covariance does not depend on $x$. Linearity of the mean follows because "
            r"conditioning can be realised as an affine map of a jointly normal vector.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.2,
        )
        col = VGroup(d, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Partition a jointly normal vector into X and Y, with the covariance of X invertible. "
            "Then Y given X equals x is normal, with mean equal to μ Y plus Σ Y X times Σ X X inverse "
            "times x minus μ X. "
            "The conditional covariance is the Schur complement, Σ Y Y minus Σ Y X times Σ X X inverse times "
            "Σ X Y, and it does not depend on x. "
            "The mean is linear in x because conditioning here can be realised as an affine "
            "transformation of the jointly normal vector."
        ) as t:
            self.play(d.show(0), run_time=1.3)
            t.wait_until("The conditional covariance")
            self.play(d.show(1), run_time=1.1)
            t.wait_until("The mean is linear")
            self.play(FadeIn(note), run_time=0.8)

    def whitening(self):
        self.slide("whitening", "Whitening and a Jacobian in two dimensions",
                   book_section="s-spectral-decomposition-whitening-and-a-jacobian-in-two-dimensions")
        white = kit.formula(
            r"\mathbf{Z}=\Sigma^{-1/2}(\mathbf{X}-\mu)\sim N(0,I)"
        )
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
        note = kit.prose(
            r"Reading the map backward is Box–Muller: two uniforms $\to$ two independent normals.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(white, polar, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Every covariance admits a spectral decomposition, and when it is invertible the whitening "
            "transform turns any normal vector into a standard one. "
            "For two independent standards, switch to polar coordinates. "
            "The Jacobian contributes a factor of r, and the joint density factors: R and theta are "
            "independent, theta is uniform on 0 to 2 pi, and R squared is chi-square with 2 degrees of "
            "freedom. "
            "Reading the transformation backward is the Box Muller method for generating normals from "
            "uniforms."
        ) as t:
            self.play(Write(white), run_time=1.1)
            t.wait_until("For two independent")
            self.play(polar.show(0), run_time=1.0)
            t.wait_until("The Jacobian")
            self.play(polar.show(1), polar.show(2), FadeIn(note), run_time=1.4)

    def sum_of_squares(self):
        self.slide("sum-of-squares", "The identity that isolates S²",
                   book_section="s-independence-of-the-sample-mean-and-sample-variance")
        setup = kit.prose(
            r"$Z_{i}=(X_{i}-\mu)/\sigma$. Orthogonal $O$ has first row $(1/\sqrt{n},\ldots,1/\sqrt{n})$. "
            r"Set $\mathbf{Y}=O\mathbf{Z}$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.2,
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
            r"Because $O$ preserves length, $\sum Y_i^2=\sum Z_i^2$. The leftover sum, from $i=2$ to $n$, "
            r"is exactly the scaled sample variance.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.2,
        )
        col = VGroup(setup, d, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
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
        self.slide("mean-var-indep", "Why x̄ and S² are independent",
                   book_section="s-independence-of-the-sample-mean-and-sample-variance")
        setup = kit.prose(
            r"$Z_{i}=(X_{i}-\mu)/\sigma$; choose orthogonal $O$ with first row "
            r"$(1/\sqrt n,\ldots,1/\sqrt n)$; set $\mathbf{Y}=O\mathbf{Z}$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.2,
        )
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
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.callout(
            "note",
            r"Orthogonality does two jobs: diagonalises the covariance (independence) and preserves "
            r"length (the algebraic identity). No counterpart for a non-normal population.",
            self.tier, width=12.2, size=th.SIZE_SMALL,
        )
        col = VGroup(setup, d, note).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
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
            self.play(FadeIn(setup), run_time=0.8)
            t.wait_until("Orthogonality makes")
            self.play(d.show(0), run_time=1.1)
            t.wait_until("The same orthogonality")
            self.play(d.show(1), d.show(2), run_time=1.4)
            t.wait_until("The sample mean")
            self.play(d.show(3), FadeIn(note), run_time=1.2)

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
            "equals μ three over n, so the exact t and chi-square sampling distributions fail. "
            "Even a zero third moment only makes them uncorrelated. Dependence can remain."
        ) as t:
            for i, cue in enumerate(["Jointly normal is stronger", "Fubini needs",
                                     "Writing the density", "And outside the normal"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.12), run_time=0.55)
