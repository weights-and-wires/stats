"""Chapter 11, postgraduate tier: Cochran's theorem, densities, power, limits.

Teaches from content/chapters/11-sampling-distributions/postgrad.md.
Checked with scipy: the t density integral matches the closed form; the F
density formula matches scipy; chi2_4(3) has mean 7 and variance 20; the
one-sided t-test with n = 16, delta/sigma = 0.5 (noncentrality 2) at
alpha = 0.05 has critical value 1.753 and power 0.604; for Exponential(1)
samples of n = 10, P(T < -t_{9,0.05}) = 0.133 and P(T > t_{9,0.05}) =
0.014 (4e6 simulated samples).
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Sampling distributions, as theorems. If a statistic is computed from random data, "
                "what is the statistic's own distribution?"
            )
        )
        self.where_it_stops()
        self.cochran()
        self.cochran_proof()
        self.cochran_applied()
        self.t_density()
        self.f_density()
        self.noncentral()
        self.power()
        self.order_statistics()
        self.exponential()
        self.special_to_normal()
        self.closing_slide(
            [
                r"Cochran: ranks that sum to $n$ give independent chi-squares.",
                r"$t$ and $F$ densities: change variables, integrate out $V$.",
                r"Power is a noncentral tail probability, computed exactly.",
                r"None of it survives a non-normal population.",
            ],
            narration=(
                "Here is what to keep. Cochran's theorem turns a sum of squares with ranks adding to n into "
                "independent chi-squares, and that is where n minus 1 comes from. "
                "The t and F densities follow from one change of variables and a Gamma integral. "
                "Power against a fixed alternative is an exact noncentral tail probability. "
                "And all of it is special to the normal family. "
                "The next chapter asks what survives, approximately, when the sample is large."
            ),
            stepping_up=(
                "The research lecture asks what to do when no exact answer exists: asymptotics, the bootstrap, "
                "Edgeworth corrections, and growing dimension."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def where_it_stops(self):
        self.slide("where-it-stops", "Where the undergraduate argument stops", book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"For i.i.d.\ $N(\mu,\sigma^2)$: $\bar X \sim N(\mu,\sigma^2/n)$, and $(n-1)S^2/\sigma^2 \sim "
            r"\chi^2_{n-1}$ independent of $\bar X$, reached by an MGF argument and one asserted independence.",
            self.tier,
            title="Already derived",
            width=12.6,
            size=th.SIZE_SMALL,
        )
        gaps = kit.bullets(
            [
                r"Where do the degrees of freedom actually come from?",
                r"What is the recipe for a more complicated sum of squares?",
                r"What is the exact distribution under an alternative, for power?",
            ],
            size=th.SIZE_BODY,
            width=12.0,
            marker_color=self.color,
        )
        head = kit.label("What it leaves open", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        col = VGroup(known, VGroup(head, gaps).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The undergraduate lecture reached the chi-square, t, and F results through a moment generating "
            "function argument and one asserted fact: that x̄ and S² are independent. "
            "That reaches the right formulas, but it leaves three questions open. "
            "Where do the degrees of freedom really come from? "
            "What is the recipe for a more complicated sum of squares, such as the ones in a linear model? "
            "And what is the exact distribution of a test statistic under an alternative, which a power "
            "calculation needs? "
            "This lecture answers all three."
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=1.0)
            t.wait_until("That reaches")
            self.play(FadeIn(head), run_time=0.5)
            for i, cue in enumerate(["Where do the degrees", "What is the recipe", "And what is the exact"]):
                t.wait_until(cue)
                self.play(FadeIn(gaps[i], shift=RIGHT * 0.15), run_time=0.6)

    def cochran(self):
        self.slide("cochran", "Cochran's theorem", book_section="s-cochran-s-theorem")
        body = VGroup(
            kit.prose(r"Let $\mathbf Z = (Z_1,\dots,Z_n) \sim N(0, I_n)$ and write", size=th.SIZE_SMALL, width=None),
            kit.formula(r"\lVert \mathbf Z \rVert^2 = \sum_{j=1}^{k} Q_j, \qquad Q_j = \mathbf Z^\top A_j \mathbf Z,",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"each $A_j$ symmetric with rank $r_j$. If $\sum_j r_j = n$, then", size=th.SIZE_SMALL,
                      width=None),
            kit.formula(r"Q_j \sim \chi^2_{r_j} \text{ for each } j, \quad Q_1,\dots,Q_k \text{ mutually independent.}",
                        size=th.SIZE_MATH_SMALL, color=self.color),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        body[1].shift(RIGHT * 0.5)
        body[3].shift(RIGHT * 0.5)
        box = kit.callout("theorem", body, self.tier, title="Theorem (Cochran)", width=12.0)
        self.place(box)
        with self.narrate(
            "Here is the statement that generates the whole chapter. "
            "Take a vector of n independent standard normals, and split its squared length into k quadratic "
            "forms, each built from a symmetric matrix. "
            "Suppose the ranks of those matrices add up to exactly n. "
            "Then each quadratic form is chi-square, with degrees of freedom equal to its rank, "
            "and the forms are mutually independent. "
            "Degrees of freedom are ranks. Independence comes free."
        ) as t:
            self.play(FadeIn(box.panel), FadeIn(box[1]), FadeIn(box.tag), run_time=0.8)
            t.wait_until("Take a vector")
            self.play(FadeIn(body[0]), Write(body[1]), run_time=1.4)
            t.wait_until("Suppose the ranks")
            self.play(FadeIn(body[2]), run_time=0.8)
            t.wait_until("Then each quadratic")
            self.play(Write(body[3]), run_time=1.4)

    def cochran_proof(self):
        self.slide("cochran-proof", "The step that carries the proof", book_section="s-cochran-s-theorem")
        r = kit.rng(1201)
        pts = r.normal(0, 1, size=(500, 2))
        ax = kit.axes([-3.2, 3.2, 1], [-3.2, 3.2, 1], width=4.6, height=4.6)
        cloud = kit.scatter(ax, pts[:, 0], pts[:, 1], color=self.color, radius=0.035, opacity=0.55)
        circle = Circle(radius=ax.x_axis.get_unit_size() * 2, color=th.INK_4, stroke_width=2).move_to(ax.c2p(0, 0))
        e1 = Arrow(ax.c2p(0, 0), ax.c2p(2.2, 0), buff=0, color=self.colors[1], stroke_width=5)
        e2 = Arrow(ax.c2p(0, 0), ax.c2p(0, 2.2), buff=0, color=self.colors[1], stroke_width=5)
        frame = VGroup(e1, e2)
        cap = kit.prose(r"$N(0, I)$ looks the same in every orthonormal basis.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=4.8)
        plot = VGroup(ax, cloud, circle, frame)
        left = VGroup(plot, cap).arrange(DOWN, buff=0.25)
        steps = kit.bullets(
            [
                r"The rank condition forces each $A_j$ to be a projection: $A_j^2 = A_j$, eigenvalues in $\{0,1\}$, "
                r"onto mutually orthogonal subspaces.",
                r"Rotate to a basis adapted to those subspaces: $Q_j$ becomes a sum of $r_j$ squared coordinates.",
                r"Rotated coordinates of $N(0,I_n)$ are again i.i.d.\ $N(0,1)$, so $Q_j \sim \chi^2_{r_j}$.",
                r"Coordinates on orthogonal subspaces are independent, so the $Q_j$ are too.",
            ],
            size=th.SIZE_SMALL,
            width=7.4,
            buff=0.3,
        )
        row = VGroup(left, steps).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "One idea carries the proof. "
            "When the ranks add up to n, each matrix must be an orthogonal projection: it is idempotent, its "
            "eigenvalues are zero or one, and the subspaces the matrices project onto are mutually orthogonal. "
            "Rotate to an orthonormal basis adapted to those subspaces, and each quadratic form becomes a sum of "
            "r j squared coordinates. "
            "Now the key property of the normal: the standard normal vector is invariant under rotation. "
            "Its rotated coordinates are again independent standard normals, so each form is chi-square. "
            "Coordinates on orthogonal subspaces are independent, which gives the independence. "
            "Casella and Berger, section 5.3, writes out the full argument."
        ) as t:
            self.play(Create(ax), FadeIn(cloud), run_time=1.2)
            t.wait_until("When the ranks")
            self.play(FadeIn(steps[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Rotate to an orthonormal")
            self.play(GrowArrow(e1), GrowArrow(e2), FadeIn(steps[1], shift=RIGHT * 0.15), run_time=0.9)
            t.wait_until("Now the key property")
            self.play(Create(circle), run_time=0.6)
            self.play(Rotate(cloud, angle=PI / 3, about_point=ax.c2p(0, 0)),
                      Rotate(frame, angle=PI / 3, about_point=ax.c2p(0, 0)), run_time=2.4)
            self.play(FadeIn(cap), run_time=0.5)
            t.wait_until("Its rotated coordinates")
            self.play(FadeIn(steps[2], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Coordinates on orthogonal")
            self.play(FadeIn(steps[3], shift=RIGHT * 0.15), run_time=0.7)

    def cochran_applied(self):
        self.slide("sample-variance", "The sample variance, in one statement", book_section="s-cochran-s-theorem")
        setup = kit.prose(r"With $Z_i = (X_i - \mu)/\sigma$ and $J$ the all-ones matrix:", size=th.SIZE_SMALL,
                          width=None)
        split = kit.formula(
            r"\lVert \mathbf Z \rVert^2", r"=", r"\mathbf Z^\top\!\left(I - \tfrac{1}{n}J\right)\mathbf Z", r"+",
            r"\mathbf Z^\top\!\left(\tfrac{1}{n}J\right)\mathbf Z",
            size=th.SIZE_MATH_SMALL,
        )
        b1 = Brace(split[2], DOWN, color=self.color)
        b2 = Brace(split[4], DOWN, color=self.colors[1])
        t1 = kit.prose(r"$\dfrac{\sum_i (X_i - \bar X)^2}{\sigma^2}$, rank $n-1$", size=th.SIZE_SMALL,
                       color=self.color, width=None).next_to(b1, DOWN, buff=0.15)
        t2 = kit.prose(r"$\dfrac{n(\bar X - \mu)^2}{\sigma^2}$, rank $1$", size=th.SIZE_SMALL,
                       color=self.colors[1], width=None).next_to(b2, DOWN, buff=0.15)
        if t1.get_right()[0] > t2.get_left()[0] - 0.3:
            t2.shift(RIGHT * (t1.get_right()[0] - t2.get_left()[0] + 0.3))
        eq = VGroup(split, b1, b2, t1, t2)
        res = kit.formula(r"\frac{(n-1)S^2}{\sigma^2} \sim \chi^2_{n-1} \ \perp\ \frac{n(\bar X - \mu)^2}{\sigma^2} "
                          r"\sim \chi^2_1", size=th.SIZE_MATH_SMALL, color=th.INK)
        note = kit.prose(r"$I - J/n$ projects onto the hyperplane orthogonal to $(1,\dots,1)$; $J/n$ projects onto "
                         r"that direction. The $n - 1$ is the dimension of the constraint $\sum_i (X_i - \bar X) = 0$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=12.2)
        col = VGroup(setup, eq, res, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Apply the theorem to the sample variance. "
            "Standardise each observation and split the squared length with two matrices. "
            "The identity minus J over n projects onto the hyperplane orthogonal to the all-ones direction, and "
            "has rank n minus 1. Its quadratic form is the sum of squared deviations over σ². "
            "J over n projects onto the all-ones direction itself, with rank 1. "
            "The ranks sum to n, so the theorem hands back both results at once: the scaled sample variance is "
            "chi-square with n minus 1, independent of the squared standardised mean. "
            "The n minus 1 is nothing more mysterious than the dimension of that hyperplane."
        ) as t:
            self.play(FadeIn(setup), run_time=0.6)
            t.wait_until("Standardise each")
            self.play(Write(split), run_time=1.6)
            t.wait_until("The identity minus")
            self.play(GrowFromCenter(b1), FadeIn(t1), run_time=0.9)
            t.wait_until("J over n projects onto the all-ones direction itself")
            self.play(GrowFromCenter(b2), FadeIn(t2), run_time=0.9)
            t.wait_until("The ranks sum")
            self.play(Write(res), run_time=1.4)
            t.wait_until("The n minus 1 is")
            self.play(FadeIn(note), run_time=0.8)

    def t_density(self):
        self.slide("t-density", "The t density, by a change of variables",
                   book_section="s-densities-of-t-and-f-by-transformation")
        top = kit.prose(r"$T = Z/\sqrt{V/\nu}$ with $Z \sim N(0,1)$, $V \sim \chi^2_\nu$ independent. "
                        r"Map $(Z, V) \mapsto (T, V)$: $z = t\sqrt{v/\nu}$, Jacobian $\sqrt{v/\nu}$.",
                        size=th.SIZE_SMALL, width=12.6)
        d = kit.Derivation(
            [
                r"f_T(t) &= \int_0^\infty \phi\!\left(t\sqrt{v/\nu}\right) f_V(v)\,\sqrt{v/\nu}\;dv",
                r"&= \frac{1}{\sqrt{2\pi\nu}\;2^{\nu/2}\,\Gamma(\nu/2)} \int_0^\infty "
                r"v^{\frac{\nu+1}{2}-1} e^{-\frac{v}{2}\left(1+\frac{t^2}{\nu}\right)}\,dv",
                r"&= \frac{\Gamma\!\left(\frac{\nu+1}{2}\right)}{\sqrt{\nu\pi}\;\Gamma\!\left(\frac{\nu}{2}\right)}"
                r"\left(1+\frac{t^2}{\nu}\right)^{-\frac{\nu+1}{2}}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        col = VGroup(top, d).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        tag = kit.prose("a Gamma integral", size=th.SIZE_LABEL, color=self.color, width=None)
        tag.next_to(d.lines[1], DOWN, buff=0.12).align_to(d.lines[1], RIGHT)
        with self.narrate(
            "The densities of t and F come from one change of variables. "
            "Start from the independent pair Z and V, and map it to T and V. "
            "Since z equals t times the root of v over ν, the Jacobian is the root of v over ν. "
            "Multiply the two densities and the Jacobian, and integrate the nuisance variable V out. "
            "Because a chi-square density is a Gamma density in disguise, the integrand is a Gamma kernel in v. "
            "The integral has a closed form, and what is left is the t density: a power of one plus t² over ν. "
            "Nothing is approximated anywhere."
        ) as t:
            t.wait_until("Start from")
            self.play(FadeIn(top), run_time=0.8)
            t.wait_until("Multiply the two")
            self.play(d.show(0), run_time=1.4)
            t.wait_until("Because a chi-square")
            self.play(d.show(1), FadeIn(tag), run_time=1.4)
            t.wait_until("The integral has")
            self.play(d.show(2), run_time=1.4)

    def f_density(self):
        self.slide("f-density", "The F density, and the normal limit of t",
                   book_section="s-densities-of-t-and-f-by-transformation")
        f = kit.formula(
            r"f_F(x) = \frac{\Gamma\!\left(\frac{d_1+d_2}{2}\right)}{\Gamma\!\left(\frac{d_1}{2}\right)"
            r"\Gamma\!\left(\frac{d_2}{2}\right)} \left(\frac{d_1}{d_2}\right)^{d_1/2} x^{\frac{d_1}{2}-1}"
            r"\left(1+\frac{d_1}{d_2}x\right)^{-\frac{d_1+d_2}{2}}, \quad x > 0",
            size=th.SIZE_MATH_SMALL - 2,
        )
        same = kit.prose(r"Same step: map $(U, V) \mapsto (F, V)$, integrate $V$ out against its $\chi^2_{d_2}$ "
                         r"density. Marden \S7.4--7.5 writes out both Jacobians.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        ax = kit.axes([-4, 4, 1], [0, 0.42, 0.1], width=6.2, height=2.6, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4])
        normal = kit.density(ax, stats.norm.pdf, color=th.INK_4, fill_opacity=0)
        nu = ValueTracker(1)
        live = always_redraw(lambda: kit.density(ax, lambda x: stats.t.pdf(x, nu.get_value()), color=self.color,
                                                 fill_opacity=0.12))
        lab = always_redraw(lambda: kit.math_label(rf"t_{{{int(round(nu.get_value()))}}}", size=th.SIZE_LABEL,
                                                   color=self.color).move_to(ax.c2p(2.9, 0.3)))
        slutsky = kit.prose(r"$V/\nu \xrightarrow{p} 1$ by the law of large numbers, so Slutsky's theorem gives "
                            r"$T = Z/\sqrt{V/\nu} \xrightarrow{d} N(0,1)$.", size=th.SIZE_SMALL, color=th.INK_2,
                            width=5.6)
        low = VGroup(VGroup(ax, normal), slutsky).arrange(RIGHT, buff=0.6)
        col = VGroup(f, same, low).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "The F density comes out the same way. "
            "Map U and V to F and V, integrate V out against its chi-square density, and a Gamma integral again "
            "leaves a closed form. "
            "The t densities, meanwhile, approach the normal as ν grows. "
            "V over ν is an average of ν independent chi-square ones, so it converges in probability to 1. "
            "Slutsky's theorem then sends T to a standard normal in distribution."
        ) as t:
            self.play(Write(f), run_time=1.8)
            t.wait_until("Map U and V")
            self.play(FadeIn(same), run_time=0.8)
            t.wait_until("The t densities")
            self.play(Create(ax), Create(normal.curve), run_time=0.8)
            self.add(live, lab)
            self.play(FadeIn(live), run_time=0.4)
            self.play(nu.animate.set_value(30), run_time=3.0)
            t.wait_until("Slutsky's theorem")
            self.play(FadeIn(slutsky), run_time=0.8)

    def noncentral(self):
        self.slide("noncentral", "Off the null: noncentral chi-square",
                   book_section="s-noncentral-distributions-and-statistical-power")
        defn = kit.callout(
            "definition",
            r"If $Z_i \sim N(\mu_i, 1)$ independently, $i = 1,\dots,\nu$, then $\sum_i Z_i^2 \sim \chi^2_\nu(\lambda)$ "
            r"with $\lambda = \sum_i \mu_i^2$. Mean $\nu + \lambda$, variance $2\nu + 4\lambda$.",
            self.tier,
            width=12.4,
            size=th.SIZE_SMALL,
        )
        ax = kit.axes([0, 24, 4], [0, 0.2, 0.05], width=8.0, height=2.8, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16, 20, 24])
        central = kit.density(ax, lambda x: stats.chi2.pdf(x, 4), x_range=[0.01, 24], color=th.INK_4,
                              fill_opacity=0.08)
        shifted = kit.density(ax, lambda x: stats.ncx2.pdf(x, 4, 3), x_range=[0.01, 24], color=self.color,
                              fill_opacity=0.15)
        key = kit.legend([(r"\chi^2_4:\ \text{mean } 4,\ \text{var } 8", th.INK_4),
                          (r"\chi^2_4(3):\ \text{mean } 7,\ \text{var } 20", self.color)])
        key.next_to(ax, RIGHT, buff=0.4)
        more = kit.prose(r"Noncentral $t$ and $F$: replace the central $Z$ in the construction by $N(\delta, 1)$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        col = VGroup(defn, VGroup(ax, central, shifted, key), more).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Every result so far assumed the mean sits where the null hypothesis says. "
            "Under an alternative, the same statistics follow noncentral versions of the same families. "
            "If the normals have means μ i, the sum of squares is noncentral chi-square, with noncentrality "
            "λ equal to the sum of the squared means. "
            "Its mean is ν plus λ and its variance is 2 ν plus 4 λ. "
            "With 4 degrees of freedom and λ equal to 3, the mean moves from 4 to 7. "
            "Noncentral t and F come from the same constructions, with the central normal replaced by a shifted one."
        ) as t:
            t.wait_until("If the normals")
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=1.0)
            t.wait_until("With 4 degrees")
            self.play(Create(ax), FadeIn(central), run_time=0.8)
            self.play(TransformFromCopy(central, shifted), FadeIn(key), run_time=1.4)
            t.wait_until("Noncentral t and F")
            self.play(FadeIn(more), run_time=0.8)

    def power(self):
        self.slide("power", "Power of the one-sample t-test",
                   book_section="s-noncentral-distributions-and-statistical-power")
        crit = stats.t.isf(0.05, 15)
        ax = kit.axes([-4, 7, 1], [0, 0.42, 0.1], width=8.2, height=3.4, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4, 6])
        null = kit.density(ax, lambda x: stats.t.pdf(x, 15), color=th.INK_4, fill_opacity=0.0)
        alt = kit.density(ax, lambda x: stats.nct.pdf(x, 15, 2.0), color=self.color, fill_opacity=0.0)
        alpha = kit.tail(ax, null.curve, crit, 7, color=th.BAD, opacity=0.45)
        power = kit.tail(ax, alt.curve, crit, 7, color=self.color, opacity=0.3)
        cut = kit.vline(ax, crit, 0.4, color=th.INK_3)
        cut_tag = kit.math_label(r"t_{15,\,0.05} = 1.753", size=th.SIZE_LABEL, color=th.INK_3)
        cut_tag.next_to(cut, UP, buff=0.08)
        l0 = kit.math_label(r"H_0:\ t_{15}", size=th.SIZE_LABEL, color=th.INK_3).move_to(ax.c2p(-2.3, 0.3))
        l1 = kit.math_label(r"H_1:\ t_{15}(2)", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(4.8, 0.3))
        plot = VGroup(ax, power, alpha, null, alt, cut, cut_tag, l0, l1)
        side = VGroup(
            kit.prose(r"$H_1: \mu = \mu_0 + \delta$, with $n = 16$ and $\delta/\sigma = 0.5$.", size=th.SIZE_SMALL,
                      width=4.2),
            kit.formula(r"\text{noncentrality} = \frac{\delta\sqrt n}{\sigma} = 2", size=th.SIZE_MATH_SMALL - 4),
            kit.prose(r"Power $= P\big(t_{15}(2) > 1.753\big)$", size=th.SIZE_SMALL, color=self.color, width=None),
            kit.formula(r"\approx 0.604", size=th.SIZE_MATH_SMALL, color=self.color),
            kit.prose("Exact, not a large-sample approximation.", size=th.SIZE_LABEL, color=th.INK_3, width=4.2),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Here is the payoff: an exact power calculation. "
            "Test μ equals μ nought against the one-sided alternative μ nought plus δ, with 16 observations and "
            "δ equal to half of σ. "
            "Under the null, the t statistic follows t with 15 degrees of freedom, and the 5 percent critical "
            "value is 1.753. "
            "Under the alternative it follows a noncentral t with 15 degrees of freedom and noncentrality δ root n "
            "over σ, which is 2. "
            "The power is the probability that this noncentral t exceeds 1.753: about 0.604. "
            "Software that reports power for a t-test is evaluating exactly this tail."
        ) as t:
            t.wait_until("Test μ equals")
            self.play(FadeIn(side[0]), Create(ax), run_time=0.8)
            t.wait_until("Under the null")
            self.play(Create(null.curve), FadeIn(l0), run_time=0.8)
            self.play(Create(cut), FadeIn(cut_tag), FadeIn(alpha), run_time=0.8)
            t.wait_until("Under the alternative")
            self.play(Create(alt.curve), FadeIn(l1), FadeIn(side[1]), run_time=1.0)
            t.wait_until("The power is")
            self.play(FadeIn(power), FadeIn(side[2]), FadeIn(side[3]), run_time=1.0)
            t.wait_until("Software that")
            self.play(FadeIn(side[4]), run_time=0.6)

    def order_statistics(self):
        self.slide("order-statistics", "Order statistics need no normality",
                   book_section="s-the-sampling-distribution-of-order-statistics")
        f = kit.formula(r"f_{X_{(k)}}(x) = \frac{n!}{(k-1)!\,(n-k)!}\,F(x)^{k-1}\,\bigl[1-F(x)\bigr]^{n-k} f(x)",
                        size=th.SIZE_MATH_SMALL)
        line = NumberLine(x_range=[0, 1, 0.1], length=6.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_ticks=False)
        xk = 0.45
        below = VGroup(*[Dot(line.n2p(v), radius=0.08, color=th.INK_4) for v in (0.08, 0.2, 0.33)])
        at = Dot(line.n2p(xk), radius=0.11, color=self.color)
        above = VGroup(*[Dot(line.n2p(v), radius=0.08, color=th.INK_4) for v in (0.62, 0.8)])
        lb = kit.math_label(r"k-1 \text{ below}", size=th.SIZE_LABEL, color=th.INK_3).next_to(below, DOWN, 0.25)
        la = kit.math_label(r"x", size=th.SIZE_LABEL, color=self.color).next_to(at, DOWN, 0.25)
        lu = kit.math_label(r"n-k \text{ above}", size=th.SIZE_LABEL, color=th.INK_3).next_to(above, DOWN, 0.25)
        picture = VGroup(line, below, at, above, lb, la, lu)
        ax = kit.axes([0, 1, 0.2], [0, 5, 1], width=5.2, height=2.6, show_y_axis=False,
                      x_numbers=[0, 0.5, 1], decimals=1)
        curves = VGroup(*[
            kit.density(ax, lambda x, k=k: stats.beta.pdf(x, k, 6 - k), x_range=[0.001, 0.999], color=c,
                        fill_opacity=0.05)
            for k, c in zip(range(1, 6), [self.colors[0], self.colors[1], self.colors[2], self.colors[3], th.INK_3])
        ])
        cap = kit.prose(r"Uniform$(0,1)$, $n = 5$: $X_{(k)} \sim \mathrm{Beta}(k,\, 6-k)$ for $k = 1,\dots,5$.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=5.4)
        right = VGroup(VGroup(ax, curves), cap).arrange(DOWN, buff=0.25)
        low = VGroup(picture, right).arrange(RIGHT, buff=0.7)
        note = kit.prose(r"For a normal sample $F = \Phi$ has no closed form, so its order-statistic quantiles are "
                         r"computed numerically.", size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        col = VGroup(f, low, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "One exact sampling distribution needs no normality at all. "
            "For an i.i.d. sample from any continuous population, the k-th smallest value has this density. "
            "The combinatorial factor counts the ways to place k minus 1 observations below x, one at x, and n "
            "minus k above it. "
            "For a uniform population the order statistics are Beta distributed, as here for a sample of 5. "
            "For a normal population, F is Φ, which has no closed form, so normal order-statistic quantiles are "
            "computed numerically, unlike those of x̄ and S²."
        ) as t:
            t.wait_until("For an i.i.d.")
            self.play(Write(f), run_time=1.6)
            t.wait_until("The combinatorial")
            self.play(Create(line), run_time=0.5)
            self.play(FadeIn(below), FadeIn(lb), run_time=0.6)
            self.play(FadeIn(at, scale=0.5), FadeIn(la), run_time=0.5)
            self.play(FadeIn(above), FadeIn(lu), run_time=0.6)
            t.wait_until("For a uniform")
            self.play(Create(ax), LaggedStart(*[Create(c.curve) for c in curves], lag_ratio=0.2), FadeIn(cap),
                      run_time=1.8)
            t.wait_until("For a normal population")
            self.play(FadeIn(note), run_time=0.8)

    def exponential(self):
        self.slide("exponential", "Where the conditions bite: a skewed population",
                   book_section="s-where-the-conditions-bite")
        n = 10
        r = kit.rng(1105)
        x = r.exponential(1.0, size=(20000, n))
        tstat = (x.mean(axis=1) - 1.0) / (x.std(axis=1, ddof=1) / np.sqrt(n))
        edges = np.arange(-6, 4.01, 0.25)
        counts, _ = np.histogram(tstat, bins=edges)
        ax = kit.axes([-6, 4, 1], [0, 0.5, 0.1], width=7.6, height=3.3, show_y_axis=False,
                      x_numbers=[-6, -4, -2, 0, 2, 4])
        hist = kit.bars(ax, edges, counts / (len(tstat) * 0.25), color=self.colors[1], fill_opacity=0.3)
        tcurve = kit.density(ax, lambda v: stats.t.pdf(v, n - 1), color=self.color, fill_opacity=0)
        key = kit.legend([(r"\text{simulated } T", self.colors[1]), (r"t_9", self.color)])
        key.move_to(ax.c2p(-4.3, 0.38))
        plot = VGroup(ax, hist, tcurve, key)
        side = VGroup(
            kit.prose(r"$X_i$ i.i.d.\ Exponential(1): $\sum_i X_i \sim \mathrm{Gamma}(n, 1)$ exactly, so $\bar X$ is "
                      r"never normal.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"With $n = 10$ and the $t_9$ 5\% cut-off $1.833$:", size=th.SIZE_SMALL, width=4.6),
            kit.table([[r"$P(T < -1.833)$", "$0.133$"], [r"$P(T > 1.833)$", "$0.014$"]],
                      header=["", "true"], align=["l", "r"], size=th.SIZE_SMALL),
            kit.prose("Both should be 0.05.", size=th.SIZE_SMALL, color=th.BAD, width=4.6),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Without normality you get a different exact distribution, not an approximate one. "
            "For an exponential population the sum is exactly Gamma, so x̄ is Gamma distributed for every n, "
            "and never normal. "
            "Compute the t statistic for samples of 10 anyway, and compare it with t on 9 degrees of freedom. "
            "The simulated distribution is skewed to the left. "
            "It falls below minus 1.833 about 13 percent of the time and above plus 1.833 only about 1.4 percent "
            "of the time, where t promises 5 percent each. "
            "Using the t formula here computes the wrong probability, not an approximately right one."
        ) as t:
            t.wait_until("For an exponential")
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("Compute the t")
            self.play(Create(ax), Create(tcurve.curve), FadeIn(key), run_time=1.0)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.02), run_time=1.6)
            t.wait_until("It falls below")
            self.play(FadeIn(side[1]), FadeIn(side[2]), run_time=0.9)
            t.wait_until("Using the t formula")
            self.play(FadeIn(side[3]), run_time=0.6)

    def special_to_normal(self):
        self.slide("special-to-normal", "Two more conditions people forget", book_section="s-where-the-conditions-bite")
        a = kit.callout(
            "warning",
            r"Independence of $\bar X$ and $S^2$ for every sample size forces the population to be normal: a "
            r"classical characterisation. The $t$-distribution is not a robust recipe waiting to be extended to "
            r"other populations.",
            self.tier,
            title="Independence is special to the normal",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        b = kit.callout(
            "warning",
            r"The rank argument assumes the matrices $A_j$ do not depend on the data. With estimated or unequal "
            r"error variances, a residual sum of squares no longer splits into independent chi-squares, and the "
            r"exact $F$-tests of regression software rely on the homoscedastic, fixed-design case.",
            self.tier,
            title="Cochran needs quadratic forms fixed in advance",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        col = VGroup(a, b).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Two more conditions bite. "
            "First, the independence of x̄ and S² is special to the normal family. "
            "It is a classical characterisation that independence across sample sizes forces normality, so "
            "there is no repair: a non-normal population needs a different exact argument or a large-sample one. "
            "Second, Cochran's theorem needs the quadratic forms fixed in advance. "
            "When the matrices depend on the data, as with estimated or unequal error variances in a linear "
            "model, the clean split into independent chi-squares is lost, and the exact F-tests rely on the "
            "homoscedastic, fixed-design case the theorem covers."
        ) as t:
            t.wait_until("First, the independence")
            self.play(FadeIn(a, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Second, Cochran")
            self.play(FadeIn(b, shift=UP * 0.1), run_time=0.9)
