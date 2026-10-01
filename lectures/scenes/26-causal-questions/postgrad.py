"""Chapter 26, postgraduate tier: graphs, the do-operator, and identification.

Teaches from content/chapters/26-causal-questions/postgrad.md. The tier has
no worked example, so the scene adds small exact illustrations (computed by
enumeration with numpy; every value below is exact, not simulated):

- Backdoor model: Z ~ Bern(0.5), P(X=1 | Z) = 0.2 + 0.6Z,
  P(Y=1 | X, Z) = 0.2 + 0.2X + 0.4Z. Seeing: P(Y=1 | X=1) = 0.72,
  P(Y=1 | X=0) = 0.28, difference 0.44. Doing: P(Y=1 | do(X=1)) = 0.6,
  P(Y=1 | do(X=0)) = 0.4, difference 0.2; the adjustment formula gives
  0.5(0.4) + 0.5(0.8) = 0.6 and 0.5(0.2) + 0.5(0.6) = 0.4.
- Frontdoor model: U ~ Bern(0.5) unmeasured, P(X=1 | U) = 0.2 + 0.6U,
  P(M=1 | X) = 0.1 + 0.7X, P(Y=1 | M, U) = 0.1 + 0.4M + 0.4U. Naive
  0.74 - 0.22 = 0.52; true 0.62 - 0.34 = 0.28; the frontdoor formula gives
  0.62 and 0.34 exactly.
- Instrument population: compliers 0.5, always-takers 0.2, never-takers 0.3,
  with effects 2, 5, 1 and untreated means 6, 10, 3; Z ~ Bern(0.5).
  E[T | Z=1] - E[T | Z=0] = 0.7 - 0.2 = 0.5, E[Y | Z=1] - E[Y | Z=0] =
  7.9 - 6.9 = 1.0, Wald ratio 2.0 = complier effect; ATE 2.3; naive
  treated-minus-untreated 6.75.
- Difference-in-differences illustration: control 20 to 22, treated 24 to
  29, estimate (29 - 24) - (22 - 20) = 3.
- Regression discontinuity (seed 2631, 400 units): Y = 2 + 1.5R + 1.2
  1{R >= 0} + noise(0.35), R uniform on (-1, 1); local linear fits within
  0.5 of the cutoff (107 and 97 points) estimate the jump at 1.29.
"""

from manim import *

import kit
from kit import theme as th


def var_node(tex, col, radius=0.36, dashed=False):
    """A causal-graph node: a circle with a maths label."""
    circ = Circle(radius=radius, color=col, stroke_width=3, fill_color=th.tint(col, 0.12), fill_opacity=1)
    if dashed:
        circ = DashedVMobject(circ, num_dashes=18)
        circ.set_stroke(col, 3)
    lab = kit.math_label(tex, size=th.SIZE_BODY, color=th.INK)
    lab.move_to(circ)
    g = VGroup(circ, lab)
    g.circ = circ
    return g


def edge(a, b, col=th.INK_3, width=4):
    return Arrow(a.get_center(), b.get_center(), buff=0.42, color=col, stroke_width=width,
                 max_tip_length_to_length_ratio=0.18)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Causal questions, as graphs. When does a fitted relationship tell you what would happen if you "
                "intervened?"
            )
        )
        self.scm()
        self.do_operator()
        self.d_separation()
        self.backdoor()
        self.frontdoor()
        self.instrument()
        self.late()
        self.did()
        self.rd()
        self.two_languages()
        self.where_bite()
        self.closing_slide(
            [
                r"$do(X=x)$ replaces $X$'s equation; seeing only conditions.",
                r"Backdoor: adjust for $Z$ that blocks every path into $X$.",
                r"Frontdoor and instruments work when a confounder is unmeasured.",
                r"Every criterion is only as good as the graph.",
            ],
            narration=(
                "Here is what to keep. Intervening replaces a variable's structural equation, which is a "
                "different operation from conditioning on it. "
                "The backdoor criterion says which variables to adjust for, and gives the adjustment formula. "
                "When a confounder is unmeasured, the frontdoor criterion, an instrument, a difference in "
                "differences, or a discontinuity can still identify an effect, each under its own assumption. "
                "And every one of these criteria is only as good as the graph you drew. "
                "The next chapter drops the assumption that your observations are interchangeable."
            ),
            stepping_up=(
                "The research tier fits the nuisance functions with machine learning, using orthogonal scores "
                "and cross-fitting, and turns to effects that vary from unit to unit."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def _triangle(self, scale=1.0):
        z = var_node("Z", th.WARN)
        x = var_node("X", self.color)
        y = var_node("Y", self.colors[1])
        z.move_to(UP * 1.1 * scale)
        x.move_to(LEFT * 1.7 * scale + DOWN * 0.9 * scale)
        y.move_to(RIGHT * 1.7 * scale + DOWN * 0.9 * scale)
        zx, zy, xy = edge(z, x), edge(z, y), edge(x, y)
        return z, x, y, zx, zy, xy

    def scm(self):
        self.slide("scm", "Structural causal models", book_section="s-structural-causal-models-and-the-do-operator")
        eqs = kit.Derivation(
            [
                r"Z &= f_Z(U_Z)",
                r"X &= f_X(Z, U_X)",
                r"Y &= f_Y(X, Z, U_Y)",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.45, dim=False,
        )
        general = kit.formula(r"V_i = f_i(\operatorname{pa}(V_i), U_i)", size=th.SIZE_MATH_SMALL, color=self.color)
        z, x, y, zx, zy, xy = self._triangle()
        graph = VGroup(z, x, y, zx, zy, xy)
        note = kit.prose(r"An edge from every argument of $f_i$ into $V_i$. Assume the graph is acyclic.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=5.2)
        left = VGroup(general, eqs, note).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        row = VGroup(left, graph).arrange(RIGHT, buff=1.2)
        self.place(row)
        with self.narrate(
            "A structural causal model assigns each endogenous variable as a function of its direct causes, "
            "its parents, and its own exogenous noise. "
            "Here is a small one. "
            "Z depends only on its noise. "
            "X depends on Z. "
            "And Y depends on both X and Z. "
            "Read as a system, the equations induce a directed graph, with an edge from every argument of "
            "each function into the variable it defines. "
            "Assume that graph has no cycles."
        ) as t:
            self.play(Write(general), run_time=1.0)
            t.wait_until("Z depends only")
            self.play(eqs.show(0), FadeIn(z), run_time=0.8)
            t.wait_until("X depends on Z")
            self.play(eqs.show(1), FadeIn(x), GrowArrow(zx), run_time=0.8)
            t.wait_until("And Y depends")
            self.play(eqs.show(2), FadeIn(y), GrowArrow(zy), GrowArrow(xy), run_time=0.9)
            t.wait_until("Read as a system")
            self.play(FadeIn(note), run_time=0.7)

    def do_operator(self):
        self.slide("do-operator", "Seeing is not doing", book_section="s-structural-causal-models-and-the-do-operator")
        z, x, y, zx, zy, xy = self._triangle(scale=0.85)
        graph = VGroup(z, x, y, zx, zy, xy)
        model = kit.prose(r"$Z \sim \text{Bern}(0.5)$, \ $P(X{=}1 \mid Z) = 0.2 + 0.6Z$, \ "
                          r"$P(Y{=}1 \mid X, Z) = 0.2 + 0.2X + 0.4Z$", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        see = kit.formula(r"P(Y{=}1 \mid X{=}1) - P(Y{=}1 \mid X{=}0) = 0.72 - 0.28 = 0.44", size=th.SIZE_MATH_SMALL)
        do = kit.formula(r"P(Y{=}1 \mid do(X{=}1)) - P(Y{=}1 \mid do(X{=}0)) = 0.6 - 0.4 = 0.2",
                         size=th.SIZE_MATH_SMALL, color=self.color)
        set_eq = kit.formula(r"X = x", size=th.SIZE_MATH_SMALL, color=self.color)
        txt = kit.prose(r"Conditioning restricts to units where $X$ happened to be $x$. Intervening sets $X = x$ "
                        r"for everyone and cuts the arrows into $X$.", size=th.SIZE_SMALL, width=6.0)
        right = VGroup(txt, see, do).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(graph, right).arrange(RIGHT, buff=0.9)
        col = VGroup(row, model).arrange(DOWN, buff=0.55)
        self.place(col)
        set_eq.next_to(x, DOWN, buff=0.25)
        overflow = th.SAFE_LEFT + 0.08 - set_eq.get_left()[0]
        if overflow > 0:
            set_eq.shift(RIGHT * overflow)
        cut = Cross(zx, stroke_color=th.BAD, stroke_width=5, scale_factor=0.25)
        with self.narrate(
            "An intervention, written do of X equals x, replaces the structural equation for X with the constant "
            "x, and leaves every other equation alone. "
            "That is not the same as conditioning. "
            "Conditioning restricts attention to the units where X happened to equal x. "
            "Intervening sets X to x for everyone, and severs the arrow from Z. "
            "Give the model numbers. "
            "Among units seen with X equal to 1, Y is 1 with probability 0.72, against 0.28 when X is 0: a "
            "gap of 0.44. "
            "But setting X by intervention moves the probability only from 0.4 to 0.6. "
            "Part of the observed gap came through Z."
        ) as t:
            self.play(*[FadeIn(m) for m in (z, x, y)], *[GrowArrow(a) for a in (zx, zy, xy)], run_time=1.0)
            t.wait_until("Conditioning restricts")
            self.play(FadeIn(txt), run_time=0.8)
            t.wait_until("Intervening sets")
            self.play(Create(cut), zx.animate.set_opacity(0.25), FadeIn(set_eq), run_time=1.0)
            t.wait_until("Give the model")
            self.play(FadeIn(model), run_time=0.8)
            t.wait_until("Among units seen")
            self.play(Write(see), run_time=1.2)
            t.wait_until("But setting X")
            self.play(Write(do), run_time=1.2)

    def d_separation(self):
        self.slide("d-separation", "Chains, forks, and colliders", book_section="s-d-separation-backdoor-and-frontdoor")
        kinds = [("chain", "A", "B", "C", [(0, 1), (1, 2)]), ("fork", "A", "B", "C", [(1, 0), (1, 2)]),
                 ("collider", "A", "B", "C", [(0, 1), (2, 1)])]
        panels = VGroup()
        status_open, status_cond = [], []
        b_nodes = []
        for name, *labels, edges in kinds:
            nodes = VGroup(*[var_node(l, self.color if i != 1 else self.colors[2], radius=0.3)
                             for i, l in enumerate(labels)]).arrange(RIGHT, buff=0.9)
            arrows = VGroup(*[edge(nodes[i], nodes[j]) for i, j in edges])
            title = kit.label(name.capitalize(), size=th.SIZE_SMALL, color=th.INK_2, weight=SEMIBOLD)
            open_ = name != "collider"
            s1 = kit.label("open" if open_ else "blocked", size=th.SIZE_LABEL,
                           color=th.GOOD if open_ else th.BAD)
            s2 = kit.label("blocked" if open_ else "open", size=th.SIZE_LABEL,
                           color=th.BAD if open_ else th.GOOD)
            row1 = VGroup(kit.label("given nothing:", size=th.SIZE_LABEL, color=th.INK_3), s1).arrange(RIGHT, buff=0.15)
            row2 = VGroup(kit.label("given B:", size=th.SIZE_LABEL, color=th.INK_3), s2).arrange(RIGHT, buff=0.15)
            stat = VGroup(row1, row2).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
            panel = VGroup(title, VGroup(nodes, arrows), stat).arrange(DOWN, buff=0.35)
            panels.add(panel)
            status_open.append(row1)
            status_cond.append(row2)
            b_nodes.append(nodes[1])
        panels.arrange(RIGHT, buff=0.8, aligned_edge=UP)
        rule = kit.prose(r"$A$ and $C$ are \textbf{d-separated} given $Z$ when every path between them is blocked. "
                         r"That holds exactly when the model implies $A \perp C \mid Z$.", size=th.SIZE_SMALL,
                         color=th.INK_2, width=12.0)
        col = VGroup(panels, rule).arrange(DOWN, buff=0.7)
        self.place(col)
        shades = VGroup(*[Circle(radius=0.3, fill_color=self.colors[2], fill_opacity=0.55, stroke_width=0)
                          .move_to(b) for b in b_nodes])
        with self.narrate(
            "d-separation reads conditional independence off the graph, one path at a time. "
            "A path through a chain or a fork is open, and carries association. "
            "A path through a collider, where two arrowheads meet, is blocked. "
            "Now condition on the middle node. "
            "The chain and the fork are blocked. "
            "The collider, or any descendant of it, opens. "
            "Two variables are d-separated given a set when every path between them is blocked, and that holds "
            "exactly when the model implies they are conditionally independent."
        ) as t:
            self.play(LaggedStart(*[FadeIn(VGroup(p[0], p[1])) for p in panels], lag_ratio=0.25), run_time=1.4)
            t.wait_until("A path through a chain")
            self.play(FadeIn(status_open[0]), FadeIn(status_open[1]), run_time=0.6)
            t.wait_until("A path through a collider")
            self.play(FadeIn(status_open[2]), run_time=0.6)
            t.wait_until("Now condition")
            self.play(FadeIn(shades), run_time=0.7)
            t.wait_until("The chain and the fork")
            self.play(FadeIn(status_cond[0]), FadeIn(status_cond[1]), run_time=0.6)
            t.wait_until("The collider, or")
            self.play(FadeIn(status_cond[2]), run_time=0.6)
            t.wait_until("Two variables are")
            self.play(FadeIn(rule), run_time=0.8)

    def backdoor(self):
        self.slide("backdoor", "The backdoor criterion", book_section="s-d-separation-backdoor-and-frontdoor")
        crit = kit.callout(
            "theorem",
            r"$Z$ is a valid adjustment set for $X \to Y$ when no member of $Z$ descends from $X$, and $Z$ blocks "
            r"every path between $X$ and $Y$ that starts with an arrow into $X$.",
            self.tier, title="Backdoor criterion", width=12.0, size=th.SIZE_SMALL,
        )
        formula = kit.formula(r"P(Y \mid do(X{=}x)) = \sum_z P(Y \mid X{=}x, Z{=}z)\, P(Z{=}z)",
                              size=th.SIZE_MATH_SMALL)
        check = kit.Derivation(
            [
                r"P(Y{=}1 \mid do(X{=}1)) &= 0.5(0.4) + 0.5(0.8) = 0.6",
                r"P(Y{=}1 \mid do(X{=}0)) &= 0.5(0.2) + 0.5(0.6) = 0.4",
            ],
            size=th.SIZE_MATH_SMALL, dim=False,
        )
        check_note = kit.prose(r"The same model: $Z$ blocks the one backdoor path $X \leftarrow Z \to Y$.",
                               size=th.SIZE_SMALL, color=self.color, width=None)
        po = kit.prose(r"In potential-outcomes language this is ignorability given $Z$, and the formula is the "
                       r"undergraduate stratified estimator.", size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        col = VGroup(crit, formula, VGroup(check_note, check).arrange(DOWN, buff=0.3, aligned_edge=LEFT), po)
        col.arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The backdoor criterion turns the graph into an adjustment rule. "
            "A set Z is valid when no member of it descends from X, and it blocks every path between X and Y "
            "that starts with an arrow into X. "
            "Then the interventional distribution is the observed conditional, averaged over the distribution "
            "of Z. "
            "In the model from the last slide, Z blocks the one backdoor path. "
            "Weighting the two strata equally gives 0.6 under treatment and 0.4 without it, exactly the "
            "interventional answer. "
            "In potential-outcomes language, this is ignorability given Z, and the formula is the stratified "
            "estimator from the undergraduate tier."
        ) as t:
            t.wait_until("A set Z is valid")
            self.play(FadeIn(crit, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Then the interventional")
            self.play(Write(formula), run_time=1.2)
            t.wait_until("In the model")
            self.play(FadeIn(check_note), run_time=0.6)
            t.wait_until("Weighting the two")
            self.play(check.show(0), run_time=0.8)
            self.play(check.show(1), run_time=0.8)
            t.wait_until("In potential-outcomes")
            self.play(FadeIn(po), run_time=0.8)

    def frontdoor(self):
        self.slide("frontdoor", "The frontdoor criterion", book_section="s-d-separation-backdoor-and-frontdoor")
        u = var_node("U", th.INK_4, dashed=True)
        x = var_node("X", self.color)
        m = var_node("M", self.colors[2])
        y = var_node("Y", self.colors[1])
        VGroup(x, m, y).arrange(RIGHT, buff=1.4)
        u.next_to(VGroup(x, y), UP, buff=0.9)
        ux = DashedLine(u.get_center(), x.get_center(), buff=0.42, color=th.INK_4, stroke_width=3).add_tip(
            tip_length=0.2)
        uy = DashedLine(u.get_center(), y.get_center(), buff=0.42, color=th.INK_4, stroke_width=3).add_tip(
            tip_length=0.2)
        xm, my = edge(x, m), edge(m, y)
        names = VGroup(
            kit.label("smoking", size=th.SIZE_LABEL, color=th.INK_3).next_to(x, DOWN, buff=0.15),
            kit.label("tar", size=th.SIZE_LABEL, color=th.INK_3).next_to(m, DOWN, buff=0.15),
            kit.label("cancer", size=th.SIZE_LABEL, color=th.INK_3).next_to(y, DOWN, buff=0.15),
            kit.label("genotype, unmeasured", size=th.SIZE_LABEL, color=th.INK_4).next_to(u, UP, buff=0.12),
        )
        graph = VGroup(u, x, m, y, ux, uy, xm, my, names)
        f = kit.formula(r"P(Y \mid do(X{=}x)) = \sum_m P(M{=}m \mid X{=}x) \sum_{x'} P(Y \mid X{=}x', M{=}m)\, P(X{=}x')",
                        size=th.SIZE_MATH_SMALL)
        rows = [["naive difference", "$0.74 - 0.22 = 0.52$"], ["frontdoor formula", "$0.62 - 0.34 = 0.28$"],
                ["true effect of $do(X)$", "$0.62 - 0.34 = 0.28$"]]
        tab = kit.table(rows, align=["l", "r"], size=th.SIZE_SMALL, row_gap=0.22)
        conds = kit.bullets(
            [r"$M$ intercepts every directed path from $X$ to $Y$.",
             r"No unblocked backdoor path from $X$ to $M$.",
             r"$X$ blocks every backdoor path from $M$ to $Y$."],
            size=th.SIZE_SMALL, width=5.6, buff=0.2,
        )
        top = VGroup(graph, conds).arrange(RIGHT, buff=0.7)
        col = VGroup(top, f, tab).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "When the confounder itself is unmeasured, backdoor adjustment has nothing to condition on. "
            "The frontdoor criterion routes around it through a mediator. "
            "The classic picture: smoking, tar deposits, and cancer, with an unmeasured genotype confounding "
            "smoking and cancer. "
            "Tar must carry every directed path from smoking to cancer, with no open backdoor path from smoking "
            "to tar, and smoking blocking every backdoor path from tar to cancer. "
            "Then the effect of smoking on tar, and the effect of tar on cancer given smoking, chain together. "
            "In a binary version of this model, the naive difference is 0.52. "
            "The frontdoor formula gives 0.28, exactly the interventional effect, without ever seeing the genotype."
        ) as t:
            self.play(FadeIn(x), FadeIn(m), FadeIn(y), GrowArrow(xm), GrowArrow(my), run_time=1.0)
            t.wait_until("The classic picture")
            self.play(FadeIn(names[:3]), FadeIn(u), Create(ux), Create(uy), FadeIn(names[3]), run_time=1.2)
            t.wait_until("Tar must carry")
            self.play(LaggedStart(*[FadeIn(r_, shift=RIGHT * 0.1) for r_ in conds], lag_ratio=0.4), run_time=1.6)
            t.wait_until("Then the effect")
            self.play(Write(f), run_time=1.4)
            t.wait_until("In a binary")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("The frontdoor formula gives")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), run_time=0.8)

    def instrument(self):
        self.slide("instrument", "An instrument, and its four conditions",
                   book_section="s-instrumental-variables-and-the-local-average-treatment-effect")
        z = var_node("Z", th.TEAL)
        tt = var_node("T", self.color)
        y = var_node("Y", self.colors[1])
        u = var_node("U", th.INK_4, dashed=True)
        VGroup(z, tt, y).arrange(RIGHT, buff=1.5)
        u.next_to(VGroup(tt, y), UP, buff=0.9)
        zt, ty = edge(z, tt), edge(tt, y)
        ut = DashedLine(u.get_center(), tt.get_center(), buff=0.42, color=th.INK_4, stroke_width=3).add_tip(
            tip_length=0.2)
        uy = DashedLine(u.get_center(), y.get_center(), buff=0.42, color=th.INK_4, stroke_width=3).add_tip(
            tip_length=0.2)
        no_zy = ArcBetweenPoints(z.get_bottom() + DOWN * 0.08, y.get_bottom() + DOWN * 0.08, angle=0.7,
                                 color=th.BAD, stroke_width=3)
        mid = no_zy.point_from_proportion(0.5)
        no_zy = DashedVMobject(no_zy, num_dashes=24)
        x_mark = Cross(scale_factor=0.16, stroke_color=th.BAD, stroke_width=5).move_to(mid)
        graph = VGroup(z, tt, y, u, zt, ty, ut, uy, no_zy, x_mark)
        items = kit.bullets(
            [
                r"\textbf{Relevance}: $Z$ is associated with $T$.",
                r"\textbf{Exclusion}: $Z$ affects $Y$ only through $T$.",
                r"\textbf{Independence}: $Z$ is as good as randomly assigned.",
                r"\textbf{Monotonicity}: no defiers.",
            ],
            size=th.SIZE_SMALL, width=6.0, buff=0.32,
        )
        row = VGroup(graph, items).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "When no adjustment set exists and no mediator qualifies, an instrument offers another route. "
            "Z is a valid instrument for the effect of T on Y under four conditions. "
            "Relevance: Z is associated with treatment. "
            "Exclusion: Z affects the outcome only through treatment, with no direct path. "
            "Independence: Z is as good as randomly assigned, independent of the potential outcomes and potential "
            "treatments. "
            "And monotonicity: no unit is a defier, taking the opposite of what the instrument pushes it towards."
        ) as t:
            self.play(FadeIn(tt), FadeIn(y), GrowArrow(ty), FadeIn(u), Create(ut), Create(uy), run_time=1.0)
            t.wait_until("Z is a valid")
            self.play(FadeIn(z), GrowArrow(zt), run_time=0.7)
            for i, cue in enumerate(["Relevance:", "Exclusion:", "Independence:", "And monotonicity"]):
                t.wait_until(cue)
                anims = [FadeIn(items[i], shift=RIGHT * 0.15)]
                if i == 1:
                    anims += [Create(no_zy), Create(x_mark)]
                self.play(*anims, run_time=0.7)

    def late(self):
        self.slide("late", "The Wald ratio estimates the compliers' effect",
                   book_section="s-instrumental-variables-and-the-local-average-treatment-effect")
        shares = [("compliers", 0.5, 2, self.color), ("always-takers", 0.2, 5, self.colors[1]),
                  ("never-takers", 0.3, 1, self.colors[2])]
        bar_w = 6.4
        segs = VGroup()
        labs = VGroup()
        x0 = -bar_w / 2
        for name, sh, eff, col in shares:
            rect = Rectangle(width=bar_w * sh, height=0.55, fill_color=col, fill_opacity=0.35, stroke_color=col,
                             stroke_width=2)
            rect.move_to([x0 + bar_w * sh / 2, 0, 0])
            x0 += bar_w * sh
            segs.add(rect)
            labs.add(kit.label(f"{name}: {int(sh * 100)}%, effect {eff}", size=th.SIZE_LABEL, color=col,
                               weight=SEMIBOLD))
        labs.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        pop = VGroup(segs, labs).arrange(RIGHT, buff=0.55)
        wald = kit.formula(r"\hat\tau_{\text{LATE}} = \frac{\operatorname{Cov}(Y, Z)}{\operatorname{Cov}(T, Z)}",
                           size=th.SIZE_MATH_SMALL)
        calc = kit.formula(r"= \frac{7.9 - 6.9}{0.7 - 0.2} = \frac{1.0}{0.5} = 2", size=th.SIZE_MATH_SMALL,
                           color=self.color)
        eqs = VGroup(wald, calc).arrange(RIGHT, buff=0.25)
        rows = [["Wald ratio", "$2.0$"], ["Effect among compliers", "$2.0$"], ["Average treatment effect", "$2.3$"],
                ["Treated minus untreated", "$6.75$"]]
        tab = kit.table(rows, align=["l", "r"], size=th.SIZE_SMALL, row_gap=0.18, highlight_rows=[0, 1])
        note = kit.prose(r"With $Z$ randomised and binary, the covariances reduce to differences in means "
                         r"between $Z = 1$ and $Z = 0$.", size=th.SIZE_LABEL, color=th.INK_3, width=5.2)
        lower = VGroup(VGroup(eqs, note).arrange(DOWN, buff=0.35, aligned_edge=LEFT), tab).arrange(RIGHT, buff=0.7)
        col = VGroup(pop, lower).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Classify units by how their treatment responds to the instrument. "
            "Compliers take treatment exactly when the instrument pushes them to. "
            "Always-takers and never-takers ignore it. "
            "Here half the population are compliers, with an effect of 2, and the others have effects of 5 and 1. "
            "Imbens and Angrist showed that the Wald ratio, the covariance of Y with Z over the covariance of T "
            "with Z, identifies the average effect among compliers alone. "
            "Here it is 1 over a half, which is 2. "
            "That is the compliers' effect, not the population average of 2.3, and nowhere near the naive gap of "
            "6.75. "
            "It is local, because always-takers and never-takers give Z no variation in T to explain."
        ) as t:
            t.wait_until("Compliers take")
            self.play(GrowFromEdge(segs[0], LEFT), FadeIn(labs[0]), run_time=0.7)
            t.wait_until("Always-takers and")
            self.play(GrowFromEdge(segs[1], LEFT), FadeIn(labs[1]), GrowFromEdge(segs[2], LEFT), FadeIn(labs[2]),
                      run_time=0.9)
            t.wait_until("Imbens and Angrist")
            self.play(Write(wald), FadeIn(note), run_time=1.2)
            t.wait_until("Here it is")
            self.play(Write(calc), run_time=1.0)
            t.wait_until("That is the compliers")
            self.play(FadeIn(tab), run_time=0.9)

    def did(self):
        self.slide("did", "Difference-in-differences", book_section="s-quasi-experimental-designs")
        ax = kit.axes([-0.3, 1.3, 1], [16, 31, 5], width=5.6, height=4.0, y_numbers=[20, 25, 30])
        xl = VGroup(kit.label("before", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, 16), DOWN, buff=0.2),
                    kit.label("after", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(1, 16), DOWN, buff=0.2))
        ctrl = VGroup(Line(ax.c2p(0, 20), ax.c2p(1, 22), color=self.colors[2], stroke_width=5),
                      Dot(ax.c2p(0, 20), color=self.colors[2]), Dot(ax.c2p(1, 22), color=self.colors[2]))
        trt = VGroup(Line(ax.c2p(0, 24), ax.c2p(1, 29), color=self.color, stroke_width=5),
                     Dot(ax.c2p(0, 24), color=self.color), Dot(ax.c2p(1, 29), color=self.color))
        cf = DashedLine(ax.c2p(0, 24), ax.c2p(1, 26), color=self.color, stroke_width=3)
        gap = DoubleArrow(ax.c2p(1.08, 26), ax.c2p(1.08, 29), buff=0, color=th.INK, stroke_width=3,
                          tip_length=0.15)
        gap_tag = kit.math_label("3", size=th.SIZE_BODY, color=th.INK).next_to(gap, RIGHT, buff=0.1)
        tags = VGroup(
            kit.label("treated", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(0.25, 25.25), UL, buff=0.08),
            kit.label("control", size=th.SIZE_LABEL, color=self.colors[2]).next_to(ax.c2p(0.5, 21), DOWN, buff=0.12),
            kit.label("parallel trend", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(0.62, 25.1), DOWN,
                                                                                     buff=0.12),
        )
        plot = VGroup(ax, xl, ctrl, trt, cf, gap, gap_tag, tags)
        f = kit.formula(r"\hat\tau_{\text{DiD}} = (\bar Y_{\text{tr, post}} - \bar Y_{\text{tr, pre}}) - "
                        r"(\bar Y_{\text{co, post}} - \bar Y_{\text{co, pre}})", size=th.SIZE_MATH_SMALL)
        calc = kit.formula(r"= (29 - 24) - (22 - 20) = 3", size=th.SIZE_MATH_SMALL, color=self.color)
        txt = kit.prose(r"Identifies the effect on the treated under \textbf{parallel trends}: without treatment, "
                        r"both groups would have moved by the same amount.", size=th.SIZE_SMALL, width=6.2)
        cite = kit.prose(r"Card and Krueger (1994): New Jersey raised its minimum wage; Pennsylvania did not.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=6.2)
        right = VGroup(f, calc, txt, cite).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Two designs substitute a natural source of as-good-as-random variation. "
            "Difference-in-differences compares a treated group and a control group, before and after "
            "treatment begins. "
            "In this illustration the control group moves from 20 to 22. "
            "The treated group moves from 24 to 29. "
            "If the treated group would have moved in parallel with the control, it would have reached 26, "
            "and the effect on the treated is 5 minus 2, which is 3. "
            "Parallel trends is the identifying assumption. "
            "Card and Krueger's comparison of fast-food employment in New Jersey, which raised its minimum wage, "
            "and Pennsylvania, which did not, is the standard example."
        ) as t:
            self.play(Create(ax), FadeIn(xl), run_time=0.8)
            t.wait_until("In this illustration")
            self.play(Create(ctrl[0]), FadeIn(ctrl[1:]), FadeIn(tags[1]), run_time=0.9)
            t.wait_until("The treated group moves")
            self.play(Create(trt[0]), FadeIn(trt[1:]), FadeIn(tags[0]), Write(f), run_time=1.2)
            t.wait_until("If the treated group would")
            self.play(Create(cf), FadeIn(tags[2]), run_time=0.9)
            self.play(GrowFromCenter(gap), FadeIn(gap_tag), Write(calc), run_time=1.0)
            t.wait_until("Parallel trends is")
            self.play(FadeIn(txt), run_time=0.7)
            t.wait_until("Card and Krueger")
            self.play(FadeIn(cite), run_time=0.7)

    def rd(self):
        self.slide("rd", "Regression discontinuity", book_section="s-quasi-experimental-designs")
        r = kit.rng(2631)
        n = 400
        rv = r.uniform(-1, 1, n)
        y = 2 + 1.5 * rv + 1.2 * (rv >= 0) + r.normal(0, 0.35, n)
        h = 0.5
        left = (rv < 0) & (rv > -h)
        right = (rv >= 0) & (rv < h)
        bl = np.polyfit(rv[left], y[left], 1)
        br = np.polyfit(rv[right], y[right], 1)
        jump = np.polyval(br, 0) - np.polyval(bl, 0)
        ax = kit.axes([-1, 1, 0.5], [0, 6, 1], width=6.4, height=4.0, x_numbers=[-1, 0, 1], y_numbers=[0, 2, 4, 6],
                      x_label="R")
        pts = kit.scatter(ax, rv, y, color=th.INK_4, radius=0.035, opacity=0.6)
        cut = kit.vline(ax, 0, 6, color=th.INK_3)
        cut_tag = kit.math_label("c", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, 6), UP, buff=0.08)
        fl = ax.plot(lambda v: np.polyval(bl, v), x_range=[-h, 0], color=self.colors[2], stroke_width=5)
        fr = ax.plot(lambda v: np.polyval(br, v), x_range=[0, h], color=self.color, stroke_width=5)
        gap = Line(ax.c2p(0.05, np.polyval(bl, 0)), ax.c2p(0.05, np.polyval(br, 0)), color=th.INK, stroke_width=4)
        gap_tag = kit.math_label(rf"{jump:.2f}", size=th.SIZE_LABEL, color=th.INK).next_to(gap, RIGHT, buff=0.12)
        plot = VGroup(ax, pts, cut, cut_tag, fl, fr, gap, gap_tag)
        f = kit.formula(r"\tau_{\text{RD}} = \lim_{r \downarrow c} \mathbb{E}[Y \mid R = r] - "
                        r"\lim_{r \uparrow c} \mathbb{E}[Y \mid R = r]", size=th.SIZE_MATH_SMALL)
        txt = kit.prose(r"Treatment switches on when the running variable $R$ crosses $c$. Valid under "
                        r"\textbf{continuity} of both potential-outcome regressions at $c$.", size=th.SIZE_SMALL,
                        width=5.8)
        sim = kit.prose(rf"Simulated jump 1.2; local linear fits within 0.5 of $c$ estimate {jump:.2f}.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=5.8)
        right_col = VGroup(f, txt, sim).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right_col).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Regression discontinuity exploits treatment assigned by a cutoff. "
            "Units whose running variable R crosses c are treated, and units below the cutoff are not. "
            "The sharp design identifies the effect exactly at the cutoff, as the jump between the two one-sided "
            "limits of the regression of Y on R. "
            f"In this simulation the true jump is 1.2, and straight lines fitted within half a unit of the cutoff "
            f"estimate {jump:.2f}. "
            "It is valid when both potential-outcome regressions are continuous at c: nothing else about the units "
            "changes discontinuously there."
        ) as t:
            self.play(Create(ax), LaggedStart(*[FadeIn(p) for p in pts], lag_ratio=0.002), run_time=1.4)
            t.wait_until("Units whose")
            self.play(Create(cut), FadeIn(cut_tag), run_time=0.7)
            t.wait_until("The sharp design")
            self.play(Write(f), run_time=1.2)
            t.wait_until("In this simulation")
            self.play(Create(fl), Create(fr), run_time=1.0)
            self.play(Create(gap), FadeIn(gap_tag), FadeIn(sim), run_time=0.8)
            t.wait_until("It is valid")
            self.play(FadeIn(txt), run_time=0.8)

    def two_languages(self):
        self.slide("two-languages", "Two languages, one object", book_section="s-two-languages-one-object")
        rows = [
            [r"Consistency, $Y = Y(T)$", r"$do(X{=}x)$ sets $X$ for everyone"],
            [r"Ignorability given $X$", r"$X$ satisfies the backdoor criterion"],
            [r"Positivity, $0 < e(X) < 1$", r"no counterpart, though the formulas need it"],
            [r"no standard formulation", r"the frontdoor criterion"],
        ]
        tab = kit.table(rows, header=["Potential outcomes", "Graphs"], align=["l", "l"], size=th.SIZE_SMALL,
                        row_gap=0.32, col_gap=1.0)
        note = kit.prose(r"The adjustment formula evaluates $P(Y \mid T{=}t, X{=}x)$, which is undefined wherever "
                         r"$P(T{=}t \mid X{=}x) = 0$.", size=th.SIZE_SMALL, color=th.INK_3, width=11.5)
        col = VGroup(tab, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The two notations meet in a few places. "
            "Consistency, Y equals Y of T, and the do-operator setting X for everyone, express the same "
            "commitment: an intervention has a well-defined outcome. "
            "Ignorability given X and the backdoor criterion are the same claim in two notations. "
            "Positivity has no counterpart in the graph, which records which variables may affect which, but not "
            "whether every stratum holds treated and untreated units. "
            "The graphical formulas need it anyway. "
            "And the frontdoor criterion has no standard potential-outcomes formulation: it is a genuinely "
            "graphical idea."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            for i, cue in enumerate(["Consistency, Y", "Ignorability given X", "Positivity has", "And the frontdoor"]):
                t.wait_until(cue)
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.7)
                if i == 2:
                    t.wait_until("The graphical formulas")
                    self.play(FadeIn(note), run_time=0.7)

    def where_bite(self):
        self.slide("where-bite", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{The graph is an assumption.} A confounder nobody drew makes an unidentified effect look "
                r"identified.",
                r"\textbf{Monotonicity is substantive.} With defiers, the Wald ratio may have no causal meaning.",
                r"\textbf{Parallel trends is untestable after treatment.} Two-way fixed effects with staggered "
                r"adoption is biased when effects change over time (Goodman-Bacon, 2021).",
                r"\textbf{Manipulation breaks a discontinuity.} If units choose their side of the cutoff, the two "
                r"sides are no longer comparable.",
            ],
            size=th.SIZE_SMALL, width=12.2, buff=0.36,
        )
        self.place(items, "top-left")
        items.shift(DOWN * 0.15)
        with self.narrate(
            "Each strategy has a place where it breaks. "
            "The backdoor criterion is only as good as the graph: an unmeasured common cause that nobody drew "
            "makes an effect look identifiable when it is not. "
            "Monotonicity is a substantive claim. If defiers exist, the Wald ratio need not describe any "
            "well-defined subpopulation. "
            "Parallel trends concerns a counterfactual that is never observed, and Goodman-Bacon showed that the "
            "usual two-way fixed effects regression is biased when effects change over time, even if parallel "
            "trends holds. "
            "And regression discontinuity fails when units can steer which side of the cutoff they land on."
        ) as t:
            for i, cue in enumerate(["The backdoor criterion is only", "Monotonicity is", "Parallel trends concerns",
                                     "And regression discontinuity"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
