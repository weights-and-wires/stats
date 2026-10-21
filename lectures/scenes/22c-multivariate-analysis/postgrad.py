"""Chapter 22c, postgraduate tier: Wishart, Hotelling's T^2, MANOVA, components, factors.

Teaches from content/chapters/22c-multivariate-analysis/postgrad.md.
Checked with numpy and scipy (suppliers: n1 = 12, n2 = 10, d = (0.7, -0.5),
S_p = [[1, 0.4], [0.4, 0.5]]): |S_p| = 0.34; pooled t = 1.635 and -1.651 on
20 df, two-sided p = 0.118 and 0.114; squared Mahalanobis distance 2.279;
T^2 = (120/22)(2.279) = 12.43; F = (19/40)(12.43) = 5.91 on (2, 19), 5%
critical value 3.52, p = 0.0101; Wilks' lambda = 1/(1 + T^2/20) = 0.617.
Squared t along direction a: 2.673 on the thickness axis, 2.727 on the
strength axis, maximum 12.43 at a proportional to S_p^{-1} d = (1.62, -2.29),
an angle of -54.8 degrees (125.2 degrees). Eigenvalues of S_p: 1.222 and
0.278, first share 0.814; PC1 direction (0.875, 0.485) at 29.0 degrees; of
2.279, the second component contributes 2.167 and the first 0.112.
Discriminant: Delta = sqrt(2.279) = 1.510, error rate Phi(-0.755) = 0.225.
Heywood: 0.9 * 0.7 / 0.5 = 1.26, so psi_1 = -0.26. Identifiability count for
p = 3, m = 1: s = (1/2)[(3 - 1)^2 - (3 + 1)] = 0. Simulation (Sigma = I,
p = 20): n = 25 gives eigenvalues of S from 0.033 to 2.64 (seed 2201); n = 500
gives 0.65 to 1.40 (seed 2202). Rotation check: for a random 3 x 2 L and an
orthogonal 2 x 2 T, L T T' L' = L L' to machine precision.
"""

from manim import *
from scipy import stats
import numpy as np

import kit
from kit import theme as th

N1, N2 = 12, 10
DVEC = np.array([0.7, -0.5])
SP = np.array([[1.0, 0.4], [0.4, 0.5]])
SP_INV = np.linalg.inv(SP)
MEAN1 = np.array([10.2, 5.1])
MEAN2 = np.array([9.5, 5.6])


def cov_ellipse(ax, mean, cov, radius, color, fill=0.12):
    """A level curve of a bivariate normal, in axis coordinates."""
    vals, vecs = np.linalg.eigh(cov)
    root = vecs @ np.diag(np.sqrt(vals))
    ts = np.linspace(0, 2 * np.pi, 121)
    pts = [ax.c2p(*(mean + radius * root @ np.array([np.cos(t), np.sin(t)]))) for t in ts]
    m = VMobject()
    m.set_points_as_corners(pts)
    m.set_stroke(color, th.STROKE_CURVE)
    m.set_fill(color, fill)
    return m


def t_squared(deg):
    a = np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg))])
    return (N1 * N2 / (N1 + N2)) * (a @ DVEC) ** 2 / (a @ SP @ a)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Multivariate analysis, as theorems. If every observation is a list of measurements, "
                "how do you test and summarise the data without throwing away how the measurements move together?"
            )
        )
        self.blind_spot()
        self.wishart()
        self.hotelling()
        self.union_intersection()
        self.suppliers()
        self.manova()
        self.components()
        self.factors()
        self.discriminant()
        self.canonical()
        self.one_calculation()
        self.high_dimension()
        self.conditions()
        self.closing_slide(
            [
                r"$T^2$ is the matrix $t$ statistic, with an exact $F$ law from the Wishart.",
                r"Wilks' $\Lambda$ extends it to many groups through $W^{-1}B$.",
                r"Components, factors, discriminants, and canonical pairs are eigenproblems.",
                r"Every one of them rests on its conditions.",
            ],
            narration=(
                "Here is what to keep. Hotelling's T squared is the t statistic with a matrix variance, "
                "and the Wishart law gives it an exact F distribution. "
                "Wilks' lambda carries the idea to many groups, through the eigenvalues of W inverse B. "
                "Components, factors, discriminants, and canonical pairs are eigenvalue problems. "
                "And each one stands on conditions: n larger than p, distinct eigenvalues, a common covariance matrix."
            ),
            stepping_up=(
                "The research lecture lets p grow with n: the Marchenko-Pastur law, the BBP phase transition, "
                "and tests built for p larger than n."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def blind_spot(self):
        self.slide("blind-spot", "Two suppliers, one blind spot", book_section="s-what-you-already-know")
        ax = kit.axes([7.5, 12.5, 1], [3.5, 7.5, 1], width=6.0, height=4.2,
                      x_label=r"\text{thickness}", y_label=r"\text{strength}",
                      x_numbers=[8, 10, 12], y_numbers=[4, 5, 6, 7])
        e1 = cov_ellipse(ax, MEAN1, SP, 1.5, self.color)
        e2 = cov_ellipse(ax, MEAN2, SP, 1.5, self.colors[1])
        l1 = kit.math_label(r"\text{supplier 1}", color=self.color).move_to(ax.c2p(11.2, 4.2))
        l2 = kit.math_label(r"\text{supplier 2}", color=self.colors[1]).move_to(ax.c2p(8.6, 6.8))
        plot = VGroup(ax, e1, e2, l1, l2)
        tab = kit.table(
            [[r"thickness", r"$1.63$", r"$0.118$"], [r"strength", r"$-1.65$", r"$0.114$"]],
            header=["", r"$t$", r"$p$"], align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        verdict = kit.prose(r"Neither response differs significantly, on its own.", size=th.SIZE_SMALL,
                            color=th.INK_2, width=5.2)
        right = VGroup(tab, verdict).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "A lab measures the thickness and the tensile strength of steel sheet from two suppliers. "
            "The two measurements move together, so each supplier's sheets form a tilted cloud. "
            "Test thickness alone, and the t statistic is 1.63, with p equal to 0.118. "
            "Test strength alone, and it is minus 1.65, with p equal to 0.114. "
            "Neither is significant. "
            "Yet the clouds sit in different places along the cross direction. "
            "Running one t test per response ignores the correlation, and it inflates the false alarm rate."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            self.play(FadeIn(e1), FadeIn(l1), run_time=0.8)
            self.play(FadeIn(e2), FadeIn(l2), run_time=0.8)
            t.wait_until("Test thickness alone")
            self.play(FadeIn(tab), run_time=1.2)
            t.wait_until("Neither is significant")
            self.play(FadeIn(verdict), run_time=0.7)
            t.wait_until("Yet the clouds")
            self.play(Indicate(VGroup(e1, e2), color=th.INK_2, scale_factor=1.03), run_time=1.0)

    def wishart(self):
        self.slide("wishart", "The Wishart law of the sample covariance",
                   book_section="s-the-sample-mean-the-sample-covariance-and-the-wishart-law")
        setup = kit.formula(
            r"A = \sum_{i=1}^{n} (\mathbf X_i - \bar{\mathbf X})(\mathbf X_i - \bar{\mathbf X})^\top, \qquad S = \frac{A}{n-1}",
            size=th.SIZE_MATH_SMALL,
        )
        defn = kit.callout(
            "definition",
            r"If $\mathbf Z_1,\dots,\mathbf Z_m$ are independent $N_p(0,\Sigma)$, then $W = \sum_{i=1}^{m}\mathbf Z_i"
            r"\mathbf Z_i^\top \sim W_p(m,\Sigma)$. For $p=1$ this is $\sigma^2\chi^2_m$.",
            self.tier, title="Wishart distribution", width=12.4, size=th.SIZE_SMALL,
        )
        result = kit.formula(r"A \sim W_p(n-1,\Sigma), \quad \text{independent of } \bar{\mathbf X}",
                             size=th.SIZE_MATH_SMALL, color=self.color)
        mle = kit.prose(r"For $n > p$ the maximum likelihood estimates are $\hat\mu = \bar{\mathbf X}$ and "
                        r"$\hat\Sigma = A/n$.", size=th.SIZE_SMALL, color=th.INK_3, width=12.2)
        col = VGroup(setup, defn, result, mle).arrange(DOWN, buff=0.42)
        self.place(col)
        with self.narrate(
            "Take n independent multivariate normal vectors, with the same mean and a positive definite covariance matrix sigma. "
            "Sum the outer products of the centred observations, and call the result A. "
            "The sample covariance S is A over n minus 1. "
            "A sum of outer products of normal vectors has a name: the Wishart distribution. "
            "For one variable it is sigma squared times a chi-square. "
            "The same rotation that proved x bar independent of S squared shows that A is Wishart with n minus 1 "
            "degrees of freedom, and independent of the mean vector. "
            "When n exceeds p, the maximum likelihood estimates are the sample mean and A over n."
        ) as t:
            self.play(Write(setup), run_time=1.6)
            t.wait_until("A sum of outer")
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=1.0)
            t.wait_until("The same rotation")
            self.play(Write(result), run_time=1.4)
            t.wait_until("When n exceeds")
            self.play(FadeIn(mle), run_time=0.8)

    def hotelling(self):
        self.slide("hotelling", "Hotelling's T², and why it is F",
                   book_section="s-hotelling-s-t-2")
        stat = kit.formula(
            r"T^2 = n(\bar{\mathbf X}-\mu_0)^\top S^{-1}(\bar{\mathbf X}-\mu_0), \qquad "
            r"\frac{n-p}{p(n-1)}\,T^2 \sim F_{p,\,n-p}",
            size=th.SIZE_MATH_SMALL,
        )
        steps = kit.bullets(
            [
                r"Condition on $\mathbf d = \bar{\mathbf X}-\mu_0$, which is independent of $A$. "
                r"Then $T^2/(n-1) = n\,\mathbf d^\top A^{-1}\mathbf d$.",
                r"A Wishart fact: $\mathbf d^\top\Sigma^{-1}\mathbf d \,/\, \mathbf d^\top A^{-1}\mathbf d "
                r"\sim \chi^2_{n-p}$, whatever $\mathbf d$ is.",
                r"The numerator, $n\,\mathbf d^\top\Sigma^{-1}\mathbf d$, is $\chi^2_p$ and independent: a ratio of chi-squares.",
                r"Needs normal data and $n > p$, so $S$ inverts.",
            ],
            size=th.SIZE_SMALL, width=12.4, marker_color=self.color, buff=0.32,
        )
        col = VGroup(stat, steps).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Replace the t statistic's variance with the matrix S, and you get Hotelling's T squared. "
            "Rescaled, it is F with p and n minus p degrees of freedom. "
            "Fix the mean difference d, which is independent of A. Then T squared over n minus 1 is n times d prime A inverse d. "
            "A Wishart fact says that d prime sigma inverse d, divided by d prime A inverse d, is chi-square with n minus p "
            "degrees of freedom, whatever d is. "
            "The numerator is chi-square with p degrees of freedom, and independent of it. "
            "So T squared is a ratio of independent chi-squares. "
            "That needs the data to be multivariate normal, and S to be invertible, so n must exceed p."
        ) as t:
            self.play(Write(stat), run_time=2.0)
            t.wait_until("Fix the mean difference")
            self.play(FadeIn(steps[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("A Wishart fact")
            self.play(FadeIn(steps[1], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("The numerator is")
            self.play(FadeIn(steps[2], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("That needs")
            self.play(FadeIn(steps[3], shift=RIGHT * 0.15), run_time=0.8)

    def union_intersection(self):
        self.slide("every-direction", "T² tests every direction at once",
                   book_section="s-hotelling-s-t-2")
        ax = kit.axes([0, 180, 45], [0, 14, 2], width=6.6, height=4.0,
                      x_label=r"\text{direction } \mathbf a \ (\text{degrees})", y_label=r"t^2_{\mathbf a}",
                      x_numbers=[0, 90, 180], y_numbers=[0, 4, 8, 12])
        curve = ax.plot(t_squared, x_range=[0, 180, 0.5], color=self.color, stroke_width=th.STROKE_CURVE)
        best = np.degrees(np.arctan2(*(SP_INV @ DVEC)[::-1])) % 180
        pts = [(0, th.INK_3, r"2.67"), (90, th.INK_3, r"2.73"), (best, th.BAD, r"12.43")]
        dots, labs = VGroup(), VGroup()
        for deg, col, txt in pts:
            d = Dot(ax.c2p(deg, t_squared(deg)), radius=0.1, color=col)
            lab = kit.math_label(txt, color=col).next_to(d, UR if deg == 0 else (UL if deg == 90 else UP), buff=0.1)
            dots.add(d)
            labs.add(lab)
        plot = VGroup(ax, curve, dots, labs)
        right = VGroup(
            kit.prose(r"For each $\mathbf a$, the squared $t$ for $\mathbf a^\top\mu_1 = \mathbf a^\top\mu_2$:",
                      size=th.SIZE_SMALL, width=5.0),
            kit.formula(r"t_{\mathbf a}^2 = \frac{n_1 n_2}{n_1+n_2}\frac{(\mathbf a^\top\mathbf d)^2}{\mathbf a^\top S_p\mathbf a}",
                        size=th.SIZE_MATH_SMALL - 4),
            kit.formula(r"\max_{\mathbf a}\, t_{\mathbf a}^2 = T^2, \quad \mathbf a \propto S_p^{-1}\mathbf d",
                        size=th.SIZE_MATH_SMALL - 4, color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "There is a second way to see T squared. "
            "For any direction a, project every sheet onto a and run an ordinary t test. "
                        "Along the thickness axis it is 2.67, and along the strength axis it is 2.73. "
            "By the Cauchy-Schwarz inequality, the maximum over all directions is exactly T squared, "
            "reached when a is proportional to S inverse times d. "
            "For the suppliers it is 12.43. "
            "So T squared tests every linear combination at once, and the supplier difference hides in a combination "
            "that the coordinate axes miss."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            self.play(Create(curve), run_time=2.0)
            t.wait_until("Along the thickness")
            self.play(FadeIn(dots[0]), FadeIn(labs[0]), run_time=0.5)
            self.play(FadeIn(dots[1]), FadeIn(labs[1]), run_time=0.5)
            t.wait_until("By the Cauchy-Schwarz")
            self.play(FadeIn(right[0]), FadeIn(right[1]), run_time=1.0)
            self.play(Write(right[2]), run_time=1.2)
            t.wait_until("For the suppliers")
            self.play(FadeIn(dots[2], scale=1.6), FadeIn(labs[2]), run_time=0.8)

    def suppliers(self):
        self.slide("suppliers-t2", "The suppliers' test", book_section="s-hotelling-s-t-2")
        given = kit.formula(
            r"\mathbf d = \begin{bmatrix} 0.7 \\ -0.5 \end{bmatrix}, \quad "
            r"S_p = \begin{bmatrix} 1.0 & 0.4 \\ 0.4 & 0.5 \end{bmatrix}, \quad |S_p| = 0.34",
            size=th.SIZE_MATH_SMALL,
        )
        d = kit.Derivation(
            [
                r"\mathbf d^\top S_p^{-1}\mathbf d &= \frac{0.5(0.49) + 2(0.4)(0.35) + 1.0(0.25)}{0.34} = 2.279",
                r"T^2 &= \frac{120}{22}\,(2.279) = 12.43",
                r"F &= \frac{19}{40}\,(12.43) = 5.91 \quad \text{on } (2,19) \text{ degrees of freedom}",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.4,
        )
        verdict = kit.callout(
            "result",
            r"The 5\% critical value is $3.52$, and $p = 0.010$. Supplier 1 is thicker but weaker, a pairing "
            r"the positive correlation makes rare. This assumes multivariate normal sheets with a common $\Sigma$.",
            self.tier, width=12.2, size=th.SIZE_SMALL,
        )
        col = VGroup(given, d, verdict).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The mean difference is 0.7 and minus 0.5, and the determinant of the pooled covariance is 0.34. "
            "The squared distance between the means, measured in the covariance metric, is 2.279, much larger than either squared coordinate difference. "
            "Multiply by 120 over 22, and T squared is 12.43. "
            "Rescaled, that is F equals 5.91, on 2 and 19 degrees of freedom. "
            "The five percent critical value is 3.52, so the test rejects, with p equal to 0.010. "
            "Supplier 1 is thicker but weaker, and the positive correlation makes that pairing rare. "
            "All of this assumes multivariate normal sheets, with the same covariance matrix for both suppliers."
        ) as t:
            self.play(Write(given), run_time=1.8)
            t.wait_until("The squared distance")
            self.play(d.show(0), run_time=1.4)
            t.wait_until("Multiply by")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Rescaled, that is")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("The five percent")
            self.play(FadeIn(verdict, shift=UP * 0.1), run_time=1.0)

    def manova(self):
        self.slide("manova", "Many groups: Wilks' lambda", book_section="s-manova-and-wilks-lambda")
        split = kit.formula(
            r"B = \sum_{k} n_k(\bar{\mathbf x}_k - \bar{\mathbf x})(\bar{\mathbf x}_k - \bar{\mathbf x})^\top",
            size=th.SIZE_MATH_SMALL,
        )
        laws = kit.formula(
            r"W \sim W_p(n-g,\Sigma), \qquad B \sim W_p(g-1,\Sigma) \text{ under equal means, independent of } W",
            size=th.SIZE_MATH_SMALL - 4,
        )
        wilks = kit.formula(
            r"\Lambda = \frac{|W|}{|W+B|} = \prod_i \frac{1}{1+\theta_i}, \qquad \theta_i \text{ eigenvalues of } W^{-1}B",
            size=th.SIZE_MATH_SMALL, color=self.color,
        )
        others = kit.prose(
            r"Bartlett: $-\big(n-1-\tfrac{p+g}{2}\big)\log\Lambda \approx \chi^2_{p(g-1)}$. Pillai, Lawley-Hotelling, "
            r"and Roy summarise the same $\theta_i$; none is uniformly most powerful. With $g=2$, "
            r"$\Lambda = (1+T^2/(n-2))^{-1} = 0.617$ for the suppliers.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.4,
        )
        col = VGroup(split, laws, wilks, others).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "With several groups, split the total cross-product matrix in two. "
            "W measures the variation within groups, and B the variation between group means. "
            "Under normality and a common covariance, W is Wishart with n minus g degrees of freedom, and under equal means B "
            "is Wishart too, independent of W. "
            "The likelihood ratio test gives Wilks' lambda: the determinant of W over the determinant of W plus B. "
            "It equals the product of one over one plus theta, over the eigenvalues of W inverse B. "
            "Three other traces summarise the same eigenvalues, and none is uniformly most powerful. "
            "With two groups, lambda is 0.617 for the suppliers."
        ) as t:
            self.play(Write(split), run_time=1.6)
            t.wait_until("Under normality")
            self.play(Write(laws), run_time=1.6)
            t.wait_until("The likelihood ratio test")
            self.play(Write(wilks), run_time=1.8)
            t.wait_until("Three other traces")
            self.play(FadeIn(others), run_time=1.0)

    def components(self):
        self.slide("components", "Most spread is not most separation", book_section="s-principal-components")
        ax = kit.axes([-2, 2, 1], [-2, 2, 1], width=4.8, height=4.8)
        ell = cov_ellipse(ax, np.zeros(2), SP, 1.0, th.INK_4, fill=0.08)
        vals, vecs = np.linalg.eigh(SP)
        g1 = vecs[:, 1] * np.sign(vecs[0, 1])
        g2 = vecs[:, 0] * np.sign(vecs[1, 0])
        a1 = Arrow(ax.c2p(0, 0), ax.c2p(*(g1 * np.sqrt(vals[1]))), buff=0, color=self.color, stroke_width=6)
        a2 = Arrow(ax.c2p(0, 0), ax.c2p(*(g2 * np.sqrt(vals[0]))), buff=0, color=self.colors[1], stroke_width=6)
        ad = Arrow(ax.c2p(0, 0), ax.c2p(*DVEC), buff=0, color=th.BAD, stroke_width=6)
        l1 = kit.math_label(r"\mathbf g_1", color=self.color).next_to(a1.get_end(), RIGHT, buff=0.1)
        l2 = kit.math_label(r"\mathbf g_2", color=self.colors[1]).next_to(a2.get_end(), UP, buff=0.1)
        ld = kit.math_label(r"\mathbf d", color=th.BAD).next_to(ad.get_end(), RIGHT, buff=0.1)
        plot = VGroup(ax, ell, a1, a2, ad, l1, l2, ld)
        right = VGroup(
            kit.prose(r"Eigenvalues of $S_p$: $1.222$ and $0.278$.", size=th.SIZE_SMALL, width=6.6),
            kit.prose(r"$\mathbf g_1$ carries $81\%$ of the variance.", size=th.SIZE_SMALL, color=self.color,
                      width=6.6),
            kit.prose(r"Of $\mathbf d^\top S_p^{-1}\mathbf d = 2.279$, $\mathbf g_2$ contributes $2.167$.",
                      size=th.SIZE_SMALL, color=self.colors[1], width=6.6),
            kit.prose(r"Anderson: $\sqrt n(l_j - \lambda_j) \xrightarrow{d} N(0, 2\lambda_j^2)$, for distinct "
                      r"eigenvalues.", size=th.SIZE_LABEL, color=th.INK_3, width=6.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "The first principal component maximises variance over unit directions. "
            "It is the leading eigenvector of the covariance matrix, and its variance is the top eigenvalue. "
            "For the suppliers' pooled covariance, the eigenvalues are 1.222 and 0.278. "
            "The first component carries 81 percent of the variance. "
            "But the mean difference d lies mostly along the second component. "
            "Of the squared distance 2.279, the second component contributes 2.167. "
            "The direction with the most spread need not be the direction that separates groups. "
            "For distinct eigenvalues, Anderson's theorem makes each sample eigenvalue asymptotically normal."
        ) as t:
            self.play(Create(ax), FadeIn(ell), run_time=1.0)
            t.wait_until("For the suppliers")
            self.play(GrowArrow(a1), FadeIn(l1), GrowArrow(a2), FadeIn(l2), FadeIn(right[0]), run_time=1.2)
            t.wait_until("The first component carries")
            self.play(FadeIn(right[1]), run_time=0.6)
            t.wait_until("But the mean difference")
            self.play(GrowArrow(ad), FadeIn(ld), run_time=0.9)
            t.wait_until("Of the squared distance")
            self.play(FadeIn(right[2]), run_time=0.7)
            t.wait_until("For distinct eigenvalues")
            self.play(FadeIn(right[3]), run_time=0.8)

    def factors(self):
        self.slide("factors", "Factor loadings can be rotated freely", book_section="s-factor-analysis")
        ax = kit.axes([-1.4, 1.4, 1], [-1.4, 1.4, 1], width=4.4, height=4.4)
        L = np.array([[0.9, 0.2], [0.7, 0.5], [0.2, 0.8]])
        theta = np.radians(35)
        T = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
        rows = VGroup()
        for i, (x, y) in enumerate(L):
            rows.add(VGroup(
                Dot(ax.c2p(x, y), radius=0.1, color=self.colors[i % 3]),
                kit.math_label(rf"x_{i + 1}", color=self.colors[i % 3]).move_to(ax.c2p(x + 0.17, y + 0.14)),
            ))
        f1 = Arrow(ax.c2p(-1.3, 0), ax.c2p(1.3, 0), buff=0, color=th.INK_4, stroke_width=3)
        f2 = Arrow(ax.c2p(0, -1.3), ax.c2p(0, 1.3), buff=0, color=th.INK_4, stroke_width=3)
        axes_pair = VGroup(f1, f2)
        plot = VGroup(ax, rows, axes_pair)
        right = VGroup(
            kit.formula(r"\Sigma = LL^\top + \Psi", size=th.SIZE_MATH, color=self.color),
            kit.formula(r"(LT)(LT)^\top = LTT^\top L^\top = LL^\top", size=th.SIZE_MATH_SMALL),
            kit.formula(r"s = \tfrac12\big[(p-m)^2-(p+m)\big] \ge 0", size=th.SIZE_MATH_SMALL),
            kit.prose(r"One factor on three variables: $s = 0$, exactly identified.", size=th.SIZE_SMALL,
                      color=th.INK_2, width=6.4),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        centre = ax.c2p(0, 0)
        with self.narrate(
            "The factor model writes each measurement as loadings times common factors, plus independent error. "
            "It implies that the covariance matrix is L L transpose plus the diagonal matrix psi. "
                        "Next, rotate the factors by any orthogonal matrix T. "
            "The rotated loadings L T give exactly the same product, so the data cannot tell the two apart. "
            "A rotation, such as varimax, is chosen for interpretability, not fitted. "
            "After maximum likelihood fixes a rotation, s degrees of freedom remain, and s must be at least zero. "
            "One factor on three variables has s equal to zero."
        ) as t:
            self.play(Create(ax), FadeIn(axes_pair), run_time=0.8)
            self.play(FadeIn(right[0]), run_time=0.8)
            self.play(FadeIn(rows), run_time=1.0)
            t.wait_until("Next, rotate")
            self.play(Rotate(axes_pair, angle=-theta, about_point=centre), run_time=2.0)
            self.play(FadeIn(right[1]), run_time=1.0)
            t.wait_until("A rotation, such as")
            self.pause(0.2)
            t.wait_until("After maximum likelihood")
            self.play(FadeIn(right[2]), run_time=1.0)
            t.wait_until("One factor on three")
            self.play(FadeIn(right[3]), run_time=0.8)

    def discriminant(self):
        self.slide("discriminant", "Testing is not classifying", book_section="s-discriminant-analysis")
        delta = float(np.sqrt(DVEC @ SP_INV @ DVEC))
        ax = kit.axes([-3.5, 3.5, 1], [0, 0.5, 0.1], width=6.6, height=3.0, show_y_axis=False,
                      x_numbers=[-2, 0, 2])
        c1 = kit.density(ax, lambda x: stats.norm.pdf(x, delta / 2, 1), color=self.color, fill_opacity=0.1)
        c2 = kit.density(ax, lambda x: stats.norm.pdf(x, -delta / 2, 1), color=self.colors[1], fill_opacity=0.1)
        err1 = kit.tail(ax, c1.curve, -3.5, 0, color=th.BAD)
        err2 = kit.tail(ax, c2.curve, 0, 3.5, color=th.BAD)
        cut = kit.vline(ax, 0, 0.45)
        plot = VGroup(ax, c1, c2, err1, err2, cut)
        left = VGroup(
            plot,
            kit.prose(r"Along the discriminant direction, class means sit $\Delta = 1.51$ apart.", size=th.SIZE_LABEL,
                      color=th.INK_3, width=6.6),
        ).arrange(DOWN, buff=0.25)
        rule = kit.formula(
            r"(\mu_1-\mu_2)^\top\Sigma^{-1}\Big(\mathbf x - \tfrac{\mu_1+\mu_2}{2}\Big) > \log\tfrac{\pi_2}{\pi_1}",
            size=th.SIZE_MATH_SMALL - 6,
        )
        right = VGroup(
            kit.prose(r"Equal $\Sigma$: the quadratic terms cancel and the Bayes rule is linear.", size=th.SIZE_SMALL,
                      width=5.6),
            rule,
            kit.prose(r"Fisher: $\mathbf a \propto S_p^{-1}\mathbf d = (1.62, -2.29)^\top$.", size=th.SIZE_SMALL,
                      color=self.color, width=5.6),
            kit.prose(r"Error rate $\Phi(-\Delta/2) = 0.225$.", size=th.SIZE_BODY, color=th.BAD, width=5.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Discriminant analysis classifies one sheet at a time. "
            "With equal covariance matrices in every class, the quadratic terms cancel, and the Bayes rule for two classes is linear. "
            "Fisher reached the same direction without assuming normality. "
            "It is S inverse d, which here is 1.62 and minus 2.29. "
            "Treat the estimates as the truth, and the class means are 1.51 standard deviations apart. "
            "With equal priors, each misclassification probability is the normal tail beyond half that distance. "
            "That is 0.225. "
            "A test can reject strongly, while classifying a single sheet stays poor."
        ) as t:
            self.play(Create(ax), FadeIn(c1), FadeIn(c2), Create(cut), FadeIn(left[1]), run_time=1.4)
            self.play(FadeIn(right[0]), run_time=0.8)
            t.wait_until("Fisher reached")
            self.play(Write(rule), run_time=1.4)
            t.wait_until("It is S inverse d")
            self.play(FadeIn(right[2]), run_time=0.8)
            t.wait_until("With equal priors")
            self.play(FadeIn(err1), FadeIn(err2), run_time=1.0)
            t.wait_until("That is 0.225")
            self.play(FadeIn(right[3]), run_time=0.8)

    def canonical(self):
        self.slide("canonical", "Canonical correlation", book_section="s-canonical-correlation")
        setup = kit.prose(
            r"Split $\mathbf X = (\mathbf X^{(1)}, \mathbf X^{(2)})$. Maximise "
            r"$\operatorname{corr}(\mathbf a^\top\mathbf X^{(1)}, \mathbf b^\top\mathbf X^{(2)})$.",
            size=th.SIZE_SMALL, width=12.4,
        )
        d = kit.Derivation(
            [
                r"\Sigma_{11}^{-1/2}\Sigma_{12}\Sigma_{22}^{-1/2} &\ \text{has singular values } \rho_1 \ge \rho_2 \ge \cdots",
                r"\rho_i^2 &= \text{eigenvalues of } \Sigma_{11}^{-1}\Sigma_{12}\Sigma_{22}^{-1}\Sigma_{21}",
            ],
            size=th.SIZE_MATH_SMALL - 2, buff=0.4,
        )
        test = kit.formula(
            r"-\Big(n-1-\tfrac{p_1+p_2+1}{2}\Big)\sum_i \log(1-r_i^2) \approx \chi^2_{p_1p_2}",
            size=th.SIZE_MATH_SMALL, color=self.color,
        )
        note = kit.prose(r"There are $\min(p_1,p_2)$ canonical pairs. The test is for $\Sigma_{12}=0$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=12.2)
        col = VGroup(setup, d, test, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Canonical correlation compares two blocks of variables. "
            "Find the combination from each block that has the largest correlation. "
            "Whiten both blocks, and the problem becomes a singular value problem for one matrix. "
            "The squared canonical correlations are the eigenvalues of sigma 11 inverse, sigma 12, sigma 22 inverse, sigma 21. "
            "There are as many as the smaller block has variables. "
            "The likelihood ratio test of no association between the blocks uses the sample canonical correlations, "
            "and a chi-square with p 1 times p 2 degrees of freedom."
        ) as t:
            self.play(FadeIn(setup), run_time=1.0)
            t.wait_until("Whiten both")
            self.play(d.show(0), run_time=1.4)
            t.wait_until("The squared canonical")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("There are as many")
            self.play(FadeIn(note), run_time=0.8)
            t.wait_until("The likelihood ratio test")
            self.play(Write(test), run_time=1.8)

    def one_calculation(self):
        self.slide("one-calculation", "Three tools, one eigenproblem",
                   book_section="s-canonical-correlation")
        core = kit.formula(r"W^{-1}B \ \to\ \theta_1 \ge \theta_2 \ge \cdots", size=th.SIZE_MATH, color=self.color)
        cards = []
        texts = [
            ("MANOVA", r"$\Lambda = \prod_i (1+\theta_i)^{-1}$"),
            ("Fisher", r"directions are the eigenvectors; at most $\min(p,g-1)$"),
            ("Canonical", r"$r_i^2 = \theta_i/(1+\theta_i)$, so $\Lambda = \prod_i(1-r_i^2)$"),
        ]
        for name, body in texts:
            head = kit.label(name, size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
            txt = kit.prose(body, size=th.SIZE_SMALL, width=3.5)
            box = VGroup(head, txt).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
            panel = RoundedRectangle(width=3.9, height=box.height + 0.5, corner_radius=0.1,
                                     stroke_color=th.INK_4, stroke_width=2, fill_opacity=0)
            box.move_to(panel)
            cards.append(VGroup(panel, box))
        row = VGroup(*cards).arrange(RIGHT, buff=0.3, aligned_edge=UP)
        note = kit.prose(r"Run against group indicator variables, canonical correlation gives the same $\theta_i$.", size=th.SIZE_LABEL,
                         color=th.INK_3, width=None)
        col = VGroup(core, row, note).arrange(DOWN, buff=0.7)
        self.place(col)
        arrows = VGroup(*[Arrow(core.get_bottom(), c.get_top(), buff=0.15, color=th.INK_4, stroke_width=3,
                                tip_length=0.18, max_tip_length_to_length_ratio=1) for c in cards])
        with self.narrate(
            "The three share the eigenvalues theta of W inverse B, a between variation measured against a within variation. "
            "MANOVA turns them into a test statistic, such as Wilks' lambda. "
            "Fisher's discriminant directions are the eigenvectors of the same matrix, and there are at most the smaller of p and g minus 1. "
            "And if the second block holds group indicator variables, the squared canonical correlations are theta over one plus theta, "
            "so the product of one minus r squared is Wilks' lambda again."
        ) as t:
            self.play(Write(core), run_time=1.4)
            t.wait_until("MANOVA turns")
            self.play(Create(arrows[0]), FadeIn(cards[0]), run_time=1.0)
            t.wait_until("Fisher's discriminant")
            self.play(Create(arrows[1]), FadeIn(cards[1]), run_time=1.0)
            t.wait_until("And if the second")
            self.play(Create(arrows[2]), FadeIn(cards[2]), run_time=1.0)
            self.play(FadeIn(note), run_time=0.6)

    def high_dimension(self):
        self.slide("high-dimension", "When p is close to n", book_section="s-where-the-conditions-bite")
        p = 20
        eig = {}
        for n, seed in ((25, 2201), (500, 2202)):
            X = kit.rng(seed).normal(size=(n, p))
            eig[n] = np.linalg.eigvalsh(np.cov(X.T))
        ax = kit.axes([0, 3.5, 0.5], [0, 2, 1], width=8.0, height=2.6, show_y_axis=False,
                      x_label=r"\text{eigenvalues of } S", x_numbers=[0, 1, 2, 3])
        row_a = kit.dots_on_axis(ax, eig[25], color=self.colors[1], y=1.4, radius=0.09)
        row_b = kit.dots_on_axis(ax, eig[500], color=self.color, y=0.6, radius=0.09)
        la = kit.math_label(r"n=25", color=self.colors[1]).next_to(ax.c2p(0, 1.4), UP, buff=0.2).align_to(ax.c2p(0, 0), LEFT)
        lb = kit.math_label(r"n=500", color=self.color).next_to(ax.c2p(0, 0.6), UP, buff=0.2).align_to(ax.c2p(0, 0), LEFT)
        one = kit.vline(ax, 1, 2.0)
        one_lab = kit.math_label(r"\Sigma = I", color=th.INK_3).next_to(ax.c2p(1, 2.0), UP, buff=0.1)
        plot = VGroup(ax, row_a, row_b, la, lb, one, one_lab)
        lines = kit.bullets(
            [
                r"$p \ge n$: $S$ has rank at most $n-1$, so $T^2$ does not exist.",
                r"Bai and Saranadasa (1996): as $p/n \to 1$, a statistic built on $\lVert\bar{\mathbf X}_1-\bar{\mathbf X}_2\rVert^2$, "
                r"which never inverts $S$, keeps power that $T^2$ loses.",
            ],
            size=th.SIZE_SMALL, width=12.4, marker_color=self.color, buff=0.3,
        )
        col = VGroup(plot, lines).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The first condition that bites is the size of p against n. "
            "Take twenty variables whose true covariance is the identity, so every true eigenvalue is 1. "
            "With 500 observations they stay between about 0.65 and 1.4. "
            "With 25 observations they scatter from nearly zero to about 2.6. "
            "T squared inverts S, so the small eigenvalues amplify noise, and the test is weak. "
            "When p reaches n, S has rank at most n minus 1 and T squared does not exist. "
            "Bai and Saranadasa showed that, as p over n approaches 1, a statistic that never inverts S keeps the power that T squared loses."
        ) as t:
            self.play(Create(ax), Create(one), FadeIn(one_lab), run_time=1.0)
            t.wait_until("With 500 observations")
            self.play(FadeIn(lb), LaggedStart(*[FadeIn(d) for d in row_b], lag_ratio=0.04), run_time=1.2)
            t.wait_until("With 25 observations")
            self.play(FadeIn(la), LaggedStart(*[FadeIn(d) for d in row_a], lag_ratio=0.04), run_time=1.2)
            t.wait_until("T squared inverts")
            self.play(FadeIn(lines[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Bai and Saranadasa")
            self.play(FadeIn(lines[1], shift=RIGHT * 0.15), run_time=0.8)

    def conditions(self):
        self.slide("conditions-bite", "Where else the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Equal eigenvalues.} If $\lambda_1 = \lambda_2$, any rotation of the two eigenvectors is "
                r"valid, and components are not scale invariant.",
                r"\textbf{Heywood cases.} Correlations $0.9$, $0.7$, $0.5$ give $\ell_1^2 = 0.9\cdot0.7/0.5 = 1.26$, "
                r"so $\psi_1 = -0.26$: a valid correlation matrix that no one-factor model produces.",
                r"\textbf{A common $\Sigma$.} With unequal covariances and group sizes, Wilks' $\Lambda$ can have a size "
                r"far from nominal. Pillai's trace is usually the most robust. Box's $M$ is too sensitive to "
                r"non-normality to act as a gatekeeper.",
            ],
            size=th.SIZE_SMALL, width=12.4, marker_color=self.color, buff=0.45,
        )
        self.place(items, "top")
        text = (
            "First, equal eigenvalues. If the top two are equal, any rotation of their eigenvectors is equally valid. "
            "Components are also not scale invariant. "
            "Second, Heywood cases. With correlations 0.9, 0.7, and 0.5, one factor needs a squared loading of 1.26, which leaves a uniqueness of minus 0.26. "
            "Third, MANOVA rests on a common covariance matrix. "
            "When group covariances and sizes differ, Wilks' lambda can have the wrong size, and Pillai's trace is usually the most robust. "
            "Box's M test is too fragile to act as a gatekeeper."
        )
        with self.narrate(text, say=text.replace("Heywood", "Hay-wood")) as t:
            t.wait_until("First, equal")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Second, Heywood")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Third, MANOVA")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.8)
