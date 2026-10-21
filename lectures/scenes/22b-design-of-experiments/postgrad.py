"""Chapter 22b, postgraduate tier: designs as linear models, the information matrix, and optimal design.

Teaches from content/chapters/22b-design-of-experiments/postgrad.md.
Numbers (checked with numpy and scipy): the path design (blocks {A,B}, {B,C},
{C,D}) has rank C = 3 = v - 1; the split design ({A,B}, {C,D}, each twice) has
rank C = 2. Fano plane (7, 7, 3, 3, 1): bk = vr = 21, lambda(v-1) = r(k-1) = 6,
N N^T = 2I + J, C has diagonal 2 and off-diagonal -1/3, eigenvalues 0 and
7/3 (six times), error df bk - b - v + 1 = 8, E = lambda v/(rk) = 7/9 = 0.778,
Var(tau_i - tau_j) = 6 sigma^2/7 against 2 sigma^2/3 for a complete block
design with r = 3. A 2^5 in four blocks confounding ABC and CDE also confounds
ABC * CDE = ABDE (3 = 2^2 - 1 effects). 2^{6-2} with E = ABC, F = BCD:
ABCE * BCDF = ADEF, resolution IV, 16 runs against 64, AB * ABCE = CE. Split
plot with r = 3, a = 2, b = 4: whole-plot error df (r-1)(a-1) = 2, subplot
error df a(r-1)(b-1) = 12, total df 23 = 2 + 1 + 2 + 3 + 3 + 12. Ignoring
the strata and testing A against a pooled error (blocked factorial, 14 df)
with sigma_delta = sigma: rejection of a true 5% null 0.261 in 200000 simulated
experiments (the whole-plot error test rejects 0.051). Response
surface example y = b0 + x'b + x'Bx with b = (4, 2) and B = [[-3, -0.5],
[-0.5, -2]]: stationary point -B^{-1}b/2 = (0.609, 0.348), eigenvalues of B
-3.207 and -1.793 (a maximum); central composite alpha = F^{1/4} = 1.414
(k = 2, F = 4) and 1.682 (k = 3, F = 8). Quadratic regression on [-1, 1], f =
(1, x, x^2): three-point design has det M = 4/27 = 0.148, d(x) = 3 - 4.5 x^2
(1 - x^2) with maximum 3 = p at -1, 0, 1 and minimum 1.875 at x = +-0.707;
four equally spaced points {-1, -1/3, 1/3, 1} give det M = 0.1097 and
D-efficiency 0.905.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


_RESPELL = [("τ̂", "tau hat"), ("Kiefer", "Keefer"), ("Wolfowitz", "Wolfovitz"), ("Fano", "Fahno")]


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kw):
        """Respells names the voice would misread (Kiefer, Wolfowitz, Fano) and the hatted tau."""
        if say is None:
            from kit.narration import spoken, split_sentences

            fixed = text
            for a, b in _RESPELL:
                fixed = fixed.replace(a, b)
            if fixed != text:
                say = " ".join(spoken(sent) for sent in split_sentences(fixed))
        return super().narrate(text, say, **kw)

    def construct(self):
        self.title_slide(
            narration=(
                "Design of experiments, as linear models. "
                "If you get to choose which plots, patients, or users receive which treatment, how should you choose?"
            )
        )
        self.information_matrix()
        self.connected()
        self.bibd_structure()
        self.bibd_efficiency()
        self.confounding()
        self.defining_relation()
        self.resolution()
        self.split_plot()
        self.response_surface()
        self.criteria()
        self.equivalence()
        self.equivalence_check()
        self.conditions()
        self.closing_slide(
            [
                r"Every design is a linear model; $C$ carries its information.",
                r"Fractions alias effects, and the defining relation says which.",
                r"A split plot has two strata and two error terms.",
                r"Optimal designs maximise a function of $M(\xi)$, and the equivalence theorem checks them.",
            ],
            stepping_up="The research tier lets the design change while data arrive.",
            book_section="s-stepping-up",
            narration=(
                "Here is what to keep. "
                "Every design is a linear model, and the matrix C carries what it can tell you about treatments. "
                "A fraction aliases effects together, and the defining relation says exactly which. "
                "A split plot has two strata, so it has two error terms. "
                "An optimal design maximises a function of the information matrix, "
                "and the Kiefer Wolfowitz theorem lets you check one. "
                "The research tier lets the design change while data arrive."
            ),
        )

    # --------------------------------------------------------------------

    def information_matrix(self):
        self.slide("information-matrix", "The information matrix for treatments",
                   book_section="s-designs-as-linear-models")
        model = kit.formula(r"\mathbf y = \mu\mathbf 1 + X\boldsymbol\tau + Z\boldsymbol\beta + \boldsymbol\varepsilon",
                            size=th.SIZE_MATH_SMALL)
        setup = kit.prose(r"$v$ treatments, $b$ blocks, incidence matrix $N$ with entries $n_{ij}$.",
                          size=th.SIZE_SMALL, color=th.INK_3, width=None)
        d = kit.Derivation(
            [
                r"C\hat{\boldsymbol\tau} &= \mathbf Q",
                r"C &= R - NK^{-1}N^\top",
                r"\mathbf Q &= \mathbf T - NK^{-1}\mathbf B",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.4)
        sym = kit.prose(r"$R = \operatorname{diag}(r_i)$, $K = \operatorname{diag}(k_j)$; $\mathbf T$ and $\mathbf B$ "
                        r"are treatment and block totals.", size=th.SIZE_LABEL, color=th.INK_3, width=5.2)
        note = kit.callout("result", r"Rows of $C$ sum to zero, so $\operatorname{rank} C \le v - 1$.", self.tier,
                           title="Information for treatments", width=5.6, size=th.SIZE_SMALL)
        right = VGroup(sym, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        lower = VGroup(d, right).arrange(RIGHT, buff=0.8)
        col = VGroup(VGroup(model, setup).arrange(DOWN, buff=0.2), lower).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The undergraduate recipes assume every block holds every treatment. "
            "To go beyond them, write the design as a linear model. "
            "The response is a mean, plus treatment effects, plus block effects, plus error. "
            "Eliminate the blocks by projecting onto the orthogonal complement of their column space. "
            "The reduced normal equations are C τ̂ equals Q. "
            "Here C is R minus N K inverse N transpose. "
            "Q subtracts the same adjustment from the treatment totals. "
            "C is the information matrix for treatments. "
            "Its rows sum to zero, so its rank is at most v minus 1."
        ) as t:
            self.play(Write(model), FadeIn(setup), run_time=1.4)
            t.wait_until("Eliminate the blocks")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Here C is")
            self.play(d.show(1), FadeIn(sym), run_time=1.0)
            t.wait_until("Q subtracts")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("C is the information")
            self.play(FadeIn(note), run_time=0.9)

    def connected(self):
        self.slide("connected", "Which contrasts can you estimate?", book_section="s-designs-as-linear-models")
        thm = kit.callout(
            "theorem",
            r"Every treatment contrast is estimable if and only if $\operatorname{rank} C = v - 1$, exactly when the "
            r"design is connected. Then $\boldsymbol\ell^\top C^{-}\mathbf Q$ estimates the contrast, with variance "
            r"$\sigma^2\boldsymbol\ell^\top C^{-}\boldsymbol\ell$, for any generalised inverse $C^{-}$.",
            self.tier, width=6.6, size=th.SIZE_SMALL)

        def graph(blocks, title, color, ok):
            pos = {"A": LEFT * 1.5 + UP * 0.45, "B": LEFT * 0.5 + DOWN * 0.45, "C": RIGHT * 0.5 + UP * 0.45,
                   "D": RIGHT * 1.5 + DOWN * 0.45}
            pos = {"A": np.array([-1.5, 0, 0]), "B": np.array([-0.5, 0, 0]), "C": np.array([0.5, 0, 0]),
                   "D": np.array([1.5, 0, 0])}
            nodes = VGroup()
            for k, p in pos.items():
                nodes.add(VGroup(Circle(radius=0.28, fill_color=th.tint(color, 0.25), fill_opacity=1,
                                        stroke_color=color, stroke_width=3),
                                 kit.label(k, size=th.SIZE_LABEL, color=th.INK, weight=SEMIBOLD)).move_to(p))
            edges = VGroup()
            for (x, y), off in blocks:
                a, b = pos[x], pos[y]
                arc = ArcBetweenPoints(a + UP * 0.28 * 0.7, b + UP * 0.28 * 0.7, angle=-PI / 2.2 if off == 0 else PI / 2.2,
                                       color=color, stroke_width=3)
                edges.add(arc)
            tag = kit.label(title, size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD)
            res = kit.prose(ok, size=th.SIZE_LABEL, color=color, width=None)
            g = VGroup(edges, nodes)
            return VGroup(tag, g, res).arrange(DOWN, buff=0.3), edges, res

        g1, e1, r1 = graph([(("A", "B"), 0), (("B", "C"), 0), (("C", "D"), 0)], "Blocks AB, BC, CD", self.color,
                           r"connected: $\operatorname{rank} C = 3 = v - 1$")
        g2, e2, r2 = graph([(("A", "B"), 0), (("C", "D"), 0)], "Blocks AB, AB, CD, CD", th.BAD,
                           r"split: $\operatorname{rank} C = 2$")
        pics = VGroup(g1, g2).arrange(DOWN, buff=0.5)
        row = VGroup(thm, pics).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "Which treatment contrasts can the design estimate? "
            "Every contrast is estimable if and only if the rank of C is v minus 1. "
            "That happens exactly when the design is connected. "
            "Join two treatments whenever they share a block. "
            "Blocks A B, B C, and C D link all four treatments, and the rank is 3. "
            "Blocks A B and C D, each used twice, split the treatments into two groups, and the rank is only 2. "
            "You cannot compare a treatment in one group with a treatment in the other. "
            "When the design is connected, the estimate is the contrast times a generalised inverse of C, times Q, "
            "with a variance given by the same inverse, and any generalised inverse gives the same answer."
        ) as t:
            self.play(FadeIn(thm), run_time=1.0)
            t.wait_until("Join two treatments")
            self.play(FadeIn(g1[0]), FadeIn(g1[1][1]), run_time=0.8)
            t.wait_until("Blocks A B, B C")
            self.play(Create(e1), run_time=1.2)
            self.play(FadeIn(r1), run_time=0.7)
            t.wait_until("Blocks A B and C D")
            self.play(FadeIn(g2[0]), FadeIn(g2[1][1]), run_time=0.8)
            self.play(Create(e2), run_time=1.0)
            self.play(FadeIn(r2), run_time=0.7)

    def bibd_structure(self):
        self.slide("bibd-structure", "Balanced incomplete blocks", book_section="s-balanced-incomplete-block-designs")
        s = 1.0
        tri = {1: np.array([0, 2.1, 0]), 2: np.array([-2.0, -1.4, 0]), 3: np.array([2.0, -1.4, 0])}
        mid = {4: (tri[1] + tri[2]) / 2, 5: (tri[2] + tri[3]) / 2, 6: (tri[3] + tri[1]) / 2}
        pts = {**tri, **mid, 7: np.array([0, 0, 0]) + (tri[1] + tri[2] + tri[3]) / 3}
        lines_def = [(1, 4, 2), (2, 5, 3), (3, 6, 1), (1, 7, 5), (2, 7, 6), (3, 7, 4)]
        lines = VGroup()
        for a, m, b in lines_def:
            lines.add(Line(pts[a], pts[b], color=self.color, stroke_width=3.5))
        radius = np.linalg.norm(pts[4] - pts[7])
        circ = Circle(radius=radius, color=self.color, stroke_width=3.5).move_to(pts[7])
        dots = VGroup()
        for k, p in pts.items():
            dots.add(VGroup(Dot(p, radius=0.17, color=th.INK),
                            kit.label(str(k), size=th.SIZE_LABEL - 4, color=th.RAISE).move_to(p)))
        dots.set_z_index(5)
        fano = VGroup(lines, circ, dots)
        tag = kit.label("Seven blocks of three: the Fano plane", size=th.SIZE_LABEL, color=th.INK_3)
        pic = VGroup(fano, tag).arrange(DOWN, buff=0.3)
        params = kit.callout("definition",
                             r"$v$ treatments in $b$ blocks of size $k < v$, each treatment $r$ times, each pair "
                             r"together in $\lambda$ blocks.", self.tier, title="BIBD", width=6.2,
                             size=th.SIZE_SMALL)
        rel = kit.formula(r"bk = vr, \qquad \lambda(v-1) = r(k-1)", size=th.SIZE_MATH_SMALL)
        fish = kit.prose(r"Fisher's inequality: $b \ge v$, because $NN^\top = (r-\lambda)I + \lambda J$ has rank $v$.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=6.2)
        ex = kit.math_label(r"(v, b, r, k, \lambda) = (7, 7, 3, 3, 1)", size=th.SIZE_SMALL, color=self.color)
        right = VGroup(params, rel, fish, ex).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(pic, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Sometimes a block cannot hold every treatment. "
            "A balanced incomplete block design puts v treatments in b blocks of size k, smaller than v. "
            "Each treatment appears r times, and each pair of treatments shares exactly lambda blocks. "
            "Counting plots gives b k equals v r. "
            "Counting pairs with a fixed treatment gives lambda times v minus 1 equals r times k minus 1. "
            "Fisher's inequality says there are at least as many blocks as treatments. "
            "The Fano plane is an example: seven treatments, seven blocks, three in each block, and every pair once."
        ) as t:
            self.play(FadeIn(dots), run_time=1.0)
            t.wait_until("A balanced incomplete")
            self.play(FadeIn(params), run_time=0.9)
            t.wait_until("Counting plots")
            self.play(Write(rel), run_time=1.2)
            t.wait_until("Fisher's inequality")
            self.play(FadeIn(fish), run_time=0.8)
            t.wait_until("The Fano plane")
            self.play(LaggedStart(*[Create(l) for l in lines], Create(circ), lag_ratio=0.25), FadeIn(ex),
                      run_time=3.0)

    def bibd_efficiency(self):
        self.slide("bibd-efficiency", "What incomplete blocks cost", book_section="s-balanced-incomplete-block-designs")
        d = kit.Derivation(
            [
                r"C &= \frac{\lambda v}{k}\Big(I - \frac{1}{v}J\Big), \qquad \hat\tau_i = \frac{k}{\lambda v}\,Q_i",
                r"\operatorname{Var}(\hat\tau_i - \hat\tau_j) &= \frac{2k\sigma^2}{\lambda v} \quad\text{against}\quad "
                r"\frac{2\sigma^2}{r}",
                r"E &= \frac{\lambda v}{rk} < 1",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.45)
        fano = kit.prose(r"Fano plane: $E = 7/9 \approx 0.78$; error has $bk - b - v + 1 = 8$ df.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=None)
        kief = kit.callout("theorem", r"Where a BIBD exists, it beats every block design with the same $v$, $b$, and $k$ "
                                      r"on every criterion that is convex, permutation-invariant, and "
                                      r"non-increasing in $C$.", self.tier,
                           title="Kiefer, 1975", width=10.0, size=th.SIZE_SMALL)
        col = VGroup(d, fano, kief).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Because every pair of treatments meets equally often, C is completely symmetric. "
            "It is lambda v over k times the identity minus a share of the all-ones matrix. "
            "Each treatment effect is then k over lambda v times its adjusted total Q. "
            "Every pair of effects has the same variance, 2 k σ² over lambda v. "
            "A complete block design with r replicates gives 2 σ² over r. "
            "The ratio is the efficiency factor, lambda v over r k, which is below 1. "
            "For the Fano plane it is 7 over 9, and error has 8 degrees of freedom. "
            "That loss is the price of blocks that hold only three treatments. "
            "Kiefer proved that, where a balanced design exists, no block design with the same v, b, and k beats it on any criterion that is convex, invariant under permuting treatments, and non-increasing as C grows."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Every pair of effects")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("The ratio is")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("For the Fano")
            self.play(FadeIn(fano), run_time=0.9)
            t.wait_until("Kiefer proved")
            self.play(FadeIn(kief), run_time=0.9)

    def confounding(self):
        self.slide("confounding", "Confounding in blocks", book_section="s-confounding-in-blocks")
        setup = kit.prose(r"A $2^5$ factorial in $2^2 = 4$ blocks of 8 runs. Confound $ABC$ and $CDE$.",
                          size=th.SIZE_BODY, width=None)
        form = kit.formula(r"L = \sum_j \alpha_j x_j \pmod 2, \qquad x_j \in \{0, 1\}", size=th.SIZE_MATH_SMALL)
        d = kit.Derivation(
            [r"ABC \cdot CDE &= ABC^2DE", r"&= ABDE"],
            size=th.SIZE_MATH, buff=0.4)
        lost = VGroup(*[kit.pill(n, self.color) for n in ["ABC", "CDE", "ABDE"]]).arrange(RIGHT, buff=0.3)
        lost_tag = kit.label("lost to blocks", size=th.SIZE_LABEL, color=th.INK_3)
        lost_row = VGroup(lost, lost_tag).arrange(RIGHT, buff=0.5)
        part = kit.callout("note", r"Confound a different effect in each replicate, and each is estimated from the "
                                   r"other $m - 1$ replicates, with relative information $(m-1)/m$.", self.tier,
                           title="Partial confounding", width=9.6, size=th.SIZE_SMALL)
        left = VGroup(setup, form, d, lost_row).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        col = VGroup(left, part).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "A two to the k factorial in two to the p blocks gives up two to the p minus 1 effects. "
            "Treat each effect as a linear form modulo 2. "
            "The principal block holds the runs where every chosen form is zero, and the other blocks are its cosets. "
            "Take a two to the five factorial in four blocks of eight, and confound A B C and C D E. "
            "Their product is A B C squared D E, and squared letters drop out. "
            "So A B D E is confounded too. "
            "Three effects are lost, and every main effect and two-factor interaction stays clear. "
            "Partial confounding uses a different effect in each replicate, so you keep some information on all of them."
        ) as t:
            self.play(FadeIn(form), run_time=1.0)
            t.wait_until("Take a two to the five")
            self.play(FadeIn(setup), run_time=0.9)
            t.wait_until("Their product")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("So A B D E")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Three effects")
            self.play(FadeIn(lost_row), run_time=0.9)
            t.wait_until("Partial confounding")
            self.play(FadeIn(part), run_time=0.9)

    def defining_relation(self):
        self.slide("defining-relation", "A fraction and its defining relation",
                   book_section="s-fractional-factorials-and-resolution")
        setup = kit.prose(r"A $2^{6-2}$ fraction: four basic factors $A, B, C, D$, with $E = ABC$ and $F = BCD$.",
                          size=th.SIZE_BODY, width=11.0)
        d = kit.Derivation(
            [
                r"I &= ABCE",
                r"I &= BCDF",
                r"ABCE \cdot BCDF &= ADEF",
                r"I &= ABCE = BCDF = ADEF",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.4)
        runs = kit.callout("result", r"16 runs, against 64 for the full design.", self.tier, title="Cost",
                           width=5.2, size=th.SIZE_SMALL)
        col = VGroup(setup, VGroup(d, runs).arrange(RIGHT, buff=0.9)).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "A fractional factorial runs only some of the combinations. "
            "Write the full design in the basic factors, and set each extra factor by a generator. "
            "Here E is A B C, and F is B C D. "
            "Each generator gives a word equal to the identity, A B C E and B C D F. "
            "Their product is another word, A D E F. "
            "The three words form the defining relation. "
            "Multiply any effect by every word, and you find its aliases: the fraction estimates only their sum. "
            "The design has 16 runs, against 64 for the full factorial."
        ) as t:
            self.play(FadeIn(setup), run_time=0.9)
            t.wait_until("Each generator gives")
            self.play(d.show(0), run_time=0.9)
            self.play(d.show(1), run_time=0.9)
            t.wait_until("Their product")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The three words")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("The design has 16")
            self.play(FadeIn(runs), run_time=0.9)

    def resolution(self):
        self.slide("resolution", "Resolution says what is aliased",
                   book_section="s-fractional-factorials-and-resolution")
        tab = kit.table(
            [["III", "3", "Main effects with two-factor interactions"],
             ["IV", "4", "Two-factor interactions with one another"],
             ["V", "5", "Main effects and two-factor interactions all clear"]],
            header=["Resolution", "Shortest word", "What is aliased"], size=th.SIZE_SMALL,
            align=["c", "c", "l"], col_gap=0.7, highlight_rows=[1])
        ex = kit.formula(r"I = ABCE = BCDF = ADEF \;\Rightarrow\; \text{resolution IV}, \qquad "
                         r"AB \cdot ABCE = CE,\ \text{so}\ AB = CE", size=th.SIZE_MATH_SMALL)
        mab = kit.prose(r"\textbf{Minimum aberration}: among maximal resolution, the fewest shortest words.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=10.8)
        col = VGroup(tab, ex, mab).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The resolution is the length of the shortest word in the defining relation. "
            "At resolution 3, main effects are clear of one another, but aliased with two-factor interactions. "
            "At resolution 4, main effects are clear of two-factor interactions, which alias with one another. "
            "At resolution 5, main effects and two-factor interactions are all clear of each other. "
            "The shortest word of our design has four letters, so it has resolution 4. "
            "Multiplying A B by A B C E gives C E, so A B is aliased with C E. "
            "Among designs of maximal resolution, minimum aberration picks the one with the fewest shortest words."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("At resolution 3")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("At resolution 4")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("At resolution 5")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.8)
            t.wait_until("The shortest word")
            self.play(FadeIn(tab.bands), FadeIn(ex), run_time=1.2)
            t.wait_until("Among designs")
            self.play(FadeIn(mab), run_time=0.8)

    def split_plot(self):
        self.slide("split-plot", "Split plots have two error terms", book_section="s-split-plot-designs")
        # r = 3 blocks (rows), a = 2 whole plots each, b = 4 subplots per whole plot.
        gen = kit.rng(2202)
        wp = VGroup()
        for r in range(3):
            order = gen.permutation(2)
            row = VGroup()
            for j in range(2):
                col = self.colors[order[j]]
                box = Rectangle(width=2.5, height=0.72, stroke_color=col, stroke_width=3.5, fill_opacity=0)
                subs = VGroup(*[Rectangle(width=0.56, height=0.56, stroke_width=1.5, stroke_color=th.INK_4,
                                          fill_color=th.tint(self.colors[2 + (k % 2)], 0.3 if k % 2 else 0.12),
                                          fill_opacity=1) for k in range(4)]).arrange(RIGHT, buff=0.06)
                subs.move_to(box)
                row.add(VGroup(box, subs))
            row.arrange(RIGHT, buff=0.3)
            wp.add(row)
        wp.arrange(DOWN, buff=0.25)
        blk = VGroup(*[kit.label(f"Block {i + 1}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(row, LEFT, buff=0.2)
                       for i, row in enumerate(wp)])
        key = VGroup(
            VGroup(Square(0.2, stroke_color=self.colors[0], stroke_width=3.5), kit.label("whole plot, A level 1",
                   size=th.SIZE_LABEL - 2)).arrange(RIGHT, buff=0.15),
            VGroup(Square(0.2, stroke_color=self.colors[1], stroke_width=3.5), kit.label("whole plot, A level 2",
                   size=th.SIZE_LABEL - 2)).arrange(RIGHT, buff=0.15),
            VGroup(Square(0.2, fill_color=th.tint(self.colors[3], 0.3), fill_opacity=1, stroke_width=1.5),
                   kit.label("subplots: B levels", size=th.SIZE_LABEL - 2)).arrange(RIGHT, buff=0.15),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        pic = VGroup(VGroup(blk, wp), key).arrange(DOWN, buff=0.35)
        model = kit.formula(r"y_{ijk} = \mu + \rho_i + \alpha_j + \delta_{ij} + \beta_k + (\alpha\beta)_{jk} + "
                            r"\varepsilon_{ijk}", size=th.SIZE_MATH_SMALL - 4)
        tab = kit.table(
            [["Whole-plot error", r"$(r-1)(a-1) = 2$", r"$\sigma^2 + b\sigma_\delta^2$", "A"],
             ["Subplot error", r"$a(r-1)(b-1) = 12$", r"$\sigma^2$", "B, AB"]],
            header=["Stratum", "df", "Expected MS", "Tests"], size=th.SIZE_LABEL + 2, align="l", col_gap=0.4)
        side = kit.prose(r"$r = 3$ blocks, $a = 2$, $b = 4$.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        right = VGroup(model, tab, side).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(pic, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "When one factor is hard to change, such as oven temperature, apply it to whole plots. "
            "Then randomise an easy factor to the subplots inside each whole plot. "
            "The model has a whole-plot error δ as well as the usual error ε. "
            "So the data split into two strata, each with its own variance. "
            "The whole-plot error has r minus 1 times a minus 1 degrees of freedom. "
            "Its expected mean square is σ² plus b σδ², and it tests A. "
            "The subplot error has a times r minus 1 times b minus 1 degrees of freedom. "
            "Its expectation is σ², and it tests B and the interaction."
        ) as t:
            self.play(LaggedStart(*[FadeIn(row_) for row_ in wp], lag_ratio=0.25), FadeIn(blk), FadeIn(key),
                      run_time=1.8)
            t.wait_until("The model has")
            self.play(Write(model), run_time=1.4)
            t.wait_until("So the data split")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(side), run_time=0.8)
            t.wait_until("The whole-plot error has")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.9)
            t.wait_until("The subplot error has")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.9)

    def response_surface(self):
        self.slide("response-surface", "Climbing a response surface", book_section="s-response-surfaces")
        B = np.array([[-3.0, -0.5], [-0.5, -2.0]])
        bvec = np.array([4.0, 2.0])
        xs = -0.5 * np.linalg.solve(B, bvec)
        lam, V = np.linalg.eigh(B)
        ax = kit.axes([-2, 2, 1], [-2, 2, 1], width=5.2, height=5.2, x_numbers=[-2, -1, 0, 1, 2],
                      y_numbers=[-2, -1, 0, 1, 2], x_label=r"x_1", y_label=r"x_2")
        ellipses = VGroup()
        for c in (0.4, 1.2, 2.4):
            def pt(th_, c=c):
                u = np.sqrt(c) * V @ (np.array([np.cos(th_), np.sin(th_)]) / np.sqrt(-lam))
                return ax.c2p(*(xs + u))
            ellipses.add(ParametricFunction(pt, t_range=[0, TAU], color=self.colors[1], stroke_width=2.5))
        al = 2 ** 0.5
        design = [(-1, -1), (-1, 1), (1, -1), (1, 1), (0, 0), (-al, 0), (al, 0), (0, -al), (0, al)]
        pts = VGroup(*[Dot(ax.c2p(x, y), radius=0.09, color=self.color) for x, y in design])
        direction = bvec / np.linalg.norm(bvec)
        path = Arrow(ax.c2p(0, 0), ax.c2p(*(1.5 * direction)), buff=0, color=th.INK_2, stroke_width=4,
                     max_tip_length_to_length_ratio=0.2)
        star = Star(n=5, outer_radius=0.17, inner_radius=0.07, color=th.BAD, fill_opacity=1, stroke_width=0).move_to(
            ax.c2p(*xs))
        plot = VGroup(ax, ellipses, pts, path, star)
        steps = kit.Derivation(
            [
                r"\hat y &= b_0 + \mathbf x^\top\mathbf b + \mathbf x^\top B\mathbf x",
                r"\mathbf x_s &= -\tfrac12 B^{-1}\mathbf b",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.4)
        eig = kit.prose(r"Eigenvalues of $B$ all negative: a maximum. Mixed signs: a saddle.", size=th.SIZE_SMALL,
                        color=th.INK_2, width=5.8)
        ccd = kit.prose(r"Central composite design, rotatable when $\alpha = F^{1/4}$: $1.414$ for $k=2$, $1.682$ "
                        r"for $k=3$.", size=th.SIZE_SMALL, color=th.INK_2, width=5.8)
        right = VGroup(steps, eig, ccd).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "To find the settings that maximise a response, fit a first-order model in coded units. "
            "Then move along the path of steepest ascent, in the direction of the fitted slope vector. "
            "When the first-order fit shows curvature, fit a second-order model. "
            "Its stationary point is minus a half B inverse times b. "
            "The eigenvalues of B classify it. "
            "If all are negative, the point is a maximum, as in this picture. "
            "Mixed signs mean a saddle. "
            "The central composite design supplies the data. "
            "It has factorial points, 2k axial points, and centre points. "
            "Its axial distance is the fourth root of the number of factorial points, which makes it rotatable."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            self.play(GrowArrow(path), run_time=1.0)
            t.wait_until("When the first-order")
            self.play(steps.show(0), run_time=1.0)
            t.wait_until("Its stationary point")
            self.play(steps.show(1), Create(ellipses), FadeIn(star), run_time=1.4)
            t.wait_until("The eigenvalues of B")
            self.play(FadeIn(eig), run_time=0.8)
            t.wait_until("The central composite")
            self.play(LaggedStart(*[FadeIn(p, scale=1.4) for p in pts], lag_ratio=0.1), FadeIn(ccd), run_time=1.8)

    def criteria(self):
        self.slide("criteria", "What makes a design best", book_section="s-optimal-design")
        info = kit.formula(r"M(\xi) = \int f(x)f(x)^\top\,d\xi(x)", size=th.SIZE_MATH_SMALL)
        sub = kit.prose(r"$\xi$: a probability measure on the design region; $p$ parameters.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=5.8)
        items = kit.bullets(
            [r"\textbf{D}: maximise $\det M(\xi)$.",
             r"\textbf{A}: minimise $\operatorname{tr} M(\xi)^{-1}$.",
             r"\textbf{E}: maximise the smallest eigenvalue of $M(\xi)$."],
            size=th.SIZE_SMALL, width=6.0, buff=0.3)
        left = VGroup(info, sub, items).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        # An ellipse with its axes: D is its area, A the squared half-axes, E the longest axis.
        ell = Ellipse(width=3.6, height=1.9, color=self.color, stroke_width=3.5, fill_color=self.color,
                      fill_opacity=0.12)
        ell.rotate(0.35)
        a1 = Line(ell.get_center(), ell.get_center() + np.array([np.cos(0.35), np.sin(0.35), 0]) * 1.8,
                  color=th.BAD, stroke_width=5)
        a2 = Line(ell.get_center(), ell.get_center() + np.array([-np.sin(0.35), np.cos(0.35), 0]) * 0.95,
                  color=self.colors[1], stroke_width=5)
        e_tag = kit.label("confidence ellipsoid", size=th.SIZE_LABEL, color=th.INK_3).next_to(ell, DOWN, buff=0.3)
        key = VGroup(
            kit.label("D: the area", size=th.SIZE_LABEL, color=self.color),
            kit.label("A: both half-axes, averaged", size=th.SIZE_LABEL, color=self.colors[1]),
            kit.label("E: the longest axis", size=th.SIZE_LABEL, color=th.BAD),
        ).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        key.next_to(e_tag, DOWN, buff=0.3)
        pic = VGroup(ell, a1, a2, e_tag, key)
        row = VGroup(left, pic).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "An approximate design is a probability measure on the design region. "
            "Its information matrix averages f f transpose over that measure, for a model with p parameters. "
            "D-optimality maximises the determinant, which shrinks the volume of the confidence ellipsoid. "
            "A-optimality minimises the trace of the inverse, the average variance of the estimates. "
            "E-optimality maximises the smallest eigenvalue, which bounds the worst variance of any normalised combination."
        ) as t:
            self.play(Write(info), FadeIn(sub), run_time=1.4)
            t.wait_until("D-optimality")
            self.play(FadeIn(ell), FadeIn(e_tag), FadeIn(key[0]), FadeIn(items[0]), run_time=1.0)
            t.wait_until("A-optimality")
            self.play(Create(a1), Create(a2), FadeIn(key[1]), FadeIn(items[1]), run_time=1.0)
            t.wait_until("E-optimality")
            self.play(Indicate(a1, color=th.BAD, scale_factor=1.15), FadeIn(key[2]), FadeIn(items[2]), run_time=1.2)

    def equivalence(self):
        self.slide("equivalence", "The Kiefer–Wolfowitz check", book_section="s-optimal-design")
        dform = kit.formula(r"d(x,\xi) = f(x)^\top M(\xi)^{-1} f(x)", size=th.SIZE_MATH_SMALL)
        cond = kit.prose(r"For approximate designs $\xi$ on a compact region, with $M(\xi)$ non-singular.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        thm = kit.callout(
            "theorem",
            r"These are equivalent: $\xi^*$ is D-optimal; $\xi^*$ minimises $\max_x d(x,\xi)$; and "
            r"$\max_x d(x,\xi^*) = p$.",
            self.tier, title="Kiefer and Wolfowitz, 1960", width=8.4, size=th.SIZE_BODY)
        col = VGroup(VGroup(dform, cond).arrange(DOWN, buff=0.25), thm).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The Kiefer Wolfowitz theorem lets you check a D-optimal design. "
            "Take approximate designs on a compact region, whose information matrix is non-singular. "
            "Define d of x as f of x transpose, times the inverse information matrix, times f of x. "
            "It is proportional to the variance of the fitted value at x. "
            "Three statements are then equivalent. "
            "The design is D-optimal. "
            "It minimises the largest value of d. "
            "And the largest value of d equals p. "
            "The proof rests on the log determinant being concave, with slope d of x minus p towards a point mass at x."
        ) as t:
            self.play(Write(dform), run_time=1.2)
            t.wait_until("Take approximate")
            self.play(FadeIn(cond), run_time=0.8)
            t.wait_until("Three statements")
            self.play(FadeIn(thm), run_time=1.2)

    def equivalence_check(self):
        self.slide("equivalence-check", "Checking the three-point design", book_section="s-optimal-design")
        M = np.array([[1, 0, 2 / 3], [0, 2 / 3, 0], [2 / 3, 0, 2 / 3]])
        Minv = np.linalg.inv(M)

        def d(x):
            f = np.array([1, x, x * x])
            return float(f @ Minv @ f)

        ax = kit.axes([-1, 1, 0.5], [0, 3.5, 1], width=5.8, height=3.6, x_numbers=[-1, 0, 1], y_numbers=[1, 2, 3],
                      x_label=r"x", y_label=r"d(x,\xi)", decimals=0)
        curve = ax.plot(d, x_range=[-1, 1, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        line = DashedLine(ax.c2p(-1, 3), ax.c2p(1, 3), color=th.BAD, stroke_width=2.5)
        ptag = kit.math_label(r"p = 3", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(1, 3), UP, buff=0.12)
        support = VGroup(*[Dot(ax.c2p(x, 3), radius=0.11, color=self.color) for x in (-1, 0, 1)])
        plot = VGroup(ax, curve, line, ptag, support)
        facts = kit.prose(r"Quadratic regression on $[-1,1]$: weight $1/3$ at $-1, 0, 1$ gives $\det M = 4/27$ and "
                          r"$d(x,\xi) = 3 - \tfrac92 x^2(1 - x^2)$, with maximum $3 = p$.", size=th.SIZE_SMALL,
                          color=th.INK_2, width=6.0)
        eff = kit.prose(r"Four equally spaced points: D-efficiency $(\det M/\det M^*)^{1/3} = 0.905$.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=6.0)
        right = VGroup(facts, eff).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Try quadratic regression on minus 1 to 1, with weight one third at minus 1, 0, and 1. "
            "The determinant of the information matrix is 4 over 27. "
            "Then d of x is a quartic in x. "
            "Its largest value is 3, reached at the three support points. "
            "That equals p, so the design is D-optimal. "
            "Four equally spaced points do worse. "
            "Their D-efficiency is the ratio of determinants, to the power one over p, which is 0.905."
        ) as t:
            self.play(Create(ax), FadeIn(facts), run_time=1.0)
            t.wait_until("Its largest value")
            self.play(Create(curve), run_time=1.4)
            self.play(Create(line), FadeIn(ptag), FadeIn(support), run_time=1.0)
            t.wait_until("Four equally")
            self.play(FadeIn(eff), run_time=0.8)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Ignored strata.} A pooled error rejects a true 5\% null about 26\% of the time.",
                r"\textbf{Aliasing is exact.} Replication cannot separate $A$ from $BC$. A foldover can.",
                r"\textbf{Optimality is model-relative.} Three points cannot detect a cubic term.",
                r"\textbf{Weaker null.} Randomisation and normal theory can disagree (Neyman, 1935).",
            ],
            size=th.SIZE_BODY - 2, width=11.4, buff=0.4)
        self.place(items, "top")
        with self.narrate(
            "First, ignore the strata and analyse a split plot with one pooled error. "
            "The F ratio for A is then too large. "
            "With 3 blocks, 2 whole-plot levels, 4 subplot levels, and equal variances, a true 5 percent null is rejected about 26 percent of the time in simulation. "
            "Second, aliasing is exact. "
            "No amount of replication separates A from B C, but a foldover, with every sign reversed, frees main effects. "
            "Third, optimality is relative to the model. "
            "The three-point design has no degrees of freedom for lack of fit, so it cannot detect a cubic term. "
            "Fourth, randomisation and normal theory can disagree. "
            "Under the weaker null of zero average effect, with effects that vary across units, "
            "Neyman showed that the expectations of the two mean squares need not agree in a Latin square."
        ) as t:
            t.wait_until("First, ignore")
            self.play(FadeIn(items[0], shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("Second, aliasing")
            self.play(FadeIn(items[1], shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("Third, optimality")
            self.play(FadeIn(items[2], shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("Fourth, randomisation")
            self.play(FadeIn(items[3], shift=RIGHT * 0.1), run_time=0.8)
