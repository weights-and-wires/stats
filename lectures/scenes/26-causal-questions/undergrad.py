"""Chapter 26, undergraduate tier: potential outcomes, randomisation, adjustment.

Teaches from content/chapters/26-causal-questions/undergrad.md.

Numbers (checked with numpy):
- Six-unit illustration: Y(1) = 7, 5, 9, 6, 8, 4 and Y(0) = 5, 5, 6, 7, 4, 3,
  individual effects 2, 0, 3, -1, 4, 1, average 9/6 = 1.5.
- Simulated population (seed 2621, N = 2000): severity S ~ N(0, 1),
  Y(0) = 10 - 2S + noise, Y(1) = Y(0) + 2 + 0.5 noise, so tau = 2.00. Over
  2000 coin-flip assignments the difference in means averages 2.00 (sd
  0.10). With P(T = 1 | S) = 1 / (1 + exp(1.5 S)) it averages 4.03, which
  splits as effect on the treated 1.99 plus selection bias 2.04.
- Regression adjustment (seed 2624, 300 units): Y = 3 + 2T + 1.5X + noise
  with P(T = 1 | X) = 1 / (1 + exp(-1.5X)); the fitted coefficient on T is
  2.05 (standard error 0.14) against a raw difference in means of 4.19.
- Collider (seed 2623, 600 points): A and B independent N(0, 1), C = A + B
  + noise(0.5); r(A, B) = 0.00 overall and -0.56 among the 182 points with
  C > 0.8.
- Bootcamp: naive means 66.4 and 50.8 (difference 15.6); stratum
  differences 4 and 8; adjusted 0.5(4) + 0.5(8) = 6.
"""

from manim import *

import kit
from kit import theme as th

Y1 = [7, 5, 9, 6, 8, 4]
Y0 = [5, 5, 6, 7, 4, 3]
T_OBS = [1, 0, 1, 0, 0, 1]


def node(text, col, size=th.SIZE_SMALL):
    word = kit.label(text, size=size, color=th.INK, weight=MEDIUM)
    box = RoundedRectangle(width=word.width + 0.5, height=word.height + 0.42, corner_radius=0.12,
                           fill_color=th.tint(col, 0.12), fill_opacity=1, stroke_color=col, stroke_width=2)
    word.move_to(box)
    return VGroup(box, word)


def population():
    """The simulated population behind the randomisation and bias slides."""
    r = kit.rng(2621)
    n = 2000
    s = r.normal(0, 1, n)
    y0 = 10 - 2 * s + r.normal(0, 1, n)
    y1 = y0 + 2 + 0.5 * r.normal(0, 1, n)
    return r, s, y0, y1


def replications(reps=2000):
    r, s, y0, y1 = population()
    tau = float((y1 - y0).mean())
    rand = []
    for _ in range(reps):
        t = r.random(len(s)) < 0.5
        rand.append(y1[t].mean() - y0[~t].mean())
    e = 1 / (1 + np.exp(1.5 * s))
    conf, att, bias = [], [], []
    for _ in range(reps):
        t = r.random(len(s)) < e
        conf.append(y1[t].mean() - y0[~t].mean())
        att.append((y1[t] - y0[t]).mean())
        bias.append(y0[t].mean() - y0[~t].mean())
    return tau, np.array(rand), np.array(conf), float(np.mean(att)), float(np.mean(bias))


class Lecture(kit.Lecture):
    def construct(self):
        self.sim = replications()
        self.title_slide(
            narration=(
                "Causal questions, with potential outcomes. When does a fitted relationship tell you what "
                "would happen if you intervened?"
            )
        )
        self.two_outcomes()
        self.one_observed()
        self.randomisation_proof()
        self.randomised_sim()
        self.bias_split()
        self.ignorability()
        self.regression()
        self.collider()
        self.blocking()
        self.assumptions()
        self.bootcamp_naive()
        self.bootcamp_adjusted()
        self.closing_slide(
            [
                r"Each unit has $Y(1)$ and $Y(0)$; you only ever see one.",
                r"Under $T \perp (Y(1), Y(0))$, the difference in means is $\tau$.",
                r"Otherwise it is the effect on the treated plus selection bias.",
                r"Adjust for confounders, never for colliders.",
            ],
            narration=(
                "Here is what to keep. Every unit carries two potential outcomes, and you only ever see one. "
                "When treatment is independent of the potential outcomes, the difference in group means is the "
                "average treatment effect. "
                "When it is not, the difference is the effect on the treated plus a selection bias. "
                "Ignorability given covariates lets you stratify or regress the bias away, but adjusting for a "
                "collider adds bias instead. "
                "The next chapter drops a different assumption: that your observations are interchangeable."
            ),
            stepping_up=(
                "The postgraduate lecture draws the causal structure as a graph, decides what to adjust for "
                "with the backdoor and frontdoor criteria, and uses instruments when nothing can be adjusted for."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def _outcome_table(self, observed=False):
        rows = []
        for i, (a, b) in enumerate(zip(Y1, Y0)):
            rows.append([f"${i + 1}$", f"${a}$", f"${b}$", f"${a - b}$"])
        tab = kit.table(rows, header=["Unit", "$Y(1)$", "$Y(0)$", "$Y(1) - Y(0)$"], align=["c", "c", "c", "c"],
                        size=th.SIZE_SMALL, row_gap=0.2, col_gap=0.7)
        return tab

    def two_outcomes(self):
        self.slide("two-outcomes", "Two potential outcomes per unit",
                   book_section="s-potential-outcomes-and-the-fundamental-problem")
        tab = self._outcome_table()
        ate = kit.formula(r"\text{average} = \tfrac{9}{6} = 1.5", size=th.SIZE_MATH_SMALL, color=self.color)
        d1 = kit.prose(r"$Y(1)$: the outcome under treatment. $Y(0)$: the outcome without it.", size=th.SIZE_SMALL,
                       width=4.9)
        d2 = kit.prose(r"Both exist before treatment is assigned. Their difference is the \textbf{individual "
                       r"treatment effect}.", size=th.SIZE_SMALL, width=4.9)
        warn = kit.prose(r"This table is a view nobody ever gets.", size=th.SIZE_SMALL, color=th.BAD, width=4.9)
        right = VGroup(d1, d2, warn).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ate.next_to(tab, DOWN, buff=0.4).align_to(tab, RIGHT)
        row = VGroup(VGroup(tab, ate), right).arrange(RIGHT, buff=0.8)
        self.place(row)
        effect_col = VGroup(*[tab.cells[r][3] for r in range(1, 7)])
        with self.narrate(
            "Fix a unit, such as a patient, and a treatment that is either given or not. "
            "Attach to the unit two potential outcomes: Y of 1, the outcome it would show under treatment, and "
            "Y of 0, the outcome without it. "
            "Both exist as quantities before anyone decides which treatment the unit gets. "
            "Their difference is the individual treatment effect. "
            "In this made-up table of six patients, the effects are 2, 0, 3, minus 1, 4, and 1, and their "
            "average is 1.5. "
            "But this table is a view nobody ever gets."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0][:1])),
                      FadeIn(VGroup(*[tab.cells[r][0] for r in range(1, 7)])), run_time=0.8)
            t.wait_until("Attach to the unit")
            self.play(FadeIn(tab.cells[0][1]), FadeIn(tab.cells[0][2]), FadeIn(d1),
                      LaggedStart(*[FadeIn(VGroup(tab.cells[r][1], tab.cells[r][2])) for r in range(1, 7)],
                                  lag_ratio=0.15), run_time=1.6)
            t.wait_until("Their difference")
            self.play(FadeIn(tab.cells[0][3]), FadeIn(d2),
                      LaggedStart(*[FadeIn(c) for c in effect_col], lag_ratio=0.15), run_time=1.4)
            t.wait_until("In this made-up")
            self.play(Write(ate), run_time=1.0)
            t.wait_until("But this table")
            self.play(FadeIn(warn), run_time=0.6)

    def one_observed(self):
        self.slide("one-observed", "You only ever see one of them",
                   book_section="s-potential-outcomes-and-the-fundamental-problem")
        rows = []
        for i, (a, b, tt) in enumerate(zip(Y1, Y0, T_OBS)):
            rows.append([f"${i + 1}$", f"${a}$", f"${b}$", "$?$", f"${tt}$", f"${a if tt else b}$"])
        tab = kit.table(rows, header=["Unit", "$Y(1)$", "$Y(0)$", "$Y(1) - Y(0)$", "$T$", "$Y$"],
                        align=["c"] * 6, size=th.SIZE_SMALL, row_gap=0.2, col_gap=0.6)
        hidden = VGroup()
        for r_i, tt in enumerate(T_OBS, start=1):
            gone = tab.cells[r_i][2] if tt else tab.cells[r_i][1]
            hidden.add(gone)
        consist = kit.formula(r"Y = T\,Y(1) + (1 - T)\,Y(0)", size=th.SIZE_MATH_SMALL)
        sutva = kit.callout(
            "assumption",
            r"\textbf{Consistency}, with SUTVA: one version of the treatment, and no unit's outcome depends on "
            r"another unit's treatment.",
            self.tier, width=5.4, size=th.SIZE_LABEL + 2,
        )
        fund = kit.prose(r"The \textbf{fundamental problem}: the individual effect is unknowable. A population "
                         r"average is not.", size=th.SIZE_SMALL, color=self.color, width=5.4)
        right = VGroup(consist, sutva, fund).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(tab, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        qs = VGroup(*[tab.cells[1][3].copy().set_color(th.BAD).move_to(c) for c in hidden])
        new_cols = VGroup(*[tab.cells[r][c] for r in range(7) for c in (4, 5)])
        effect_q = VGroup(*[tab.cells[r][3] for r in range(1, 7)])
        with self.narrate(
            "In real data each unit receives one treatment, T, and you record one outcome. "
            "Write the observed outcome as T times Y of 1 plus one minus T times Y of 0. "
            "A treated unit shows its Y of 1, and an untreated unit shows its Y of 0, and nothing else. "
            "That is called consistency. "
            "It rules out hidden versions of the treatment, and it rules out one unit's outcome depending on "
            "another's treatment: together, the stable unit treatment value assumption. "
            "So for every unit, one potential outcome is missing, and so is its individual effect. "
            "That is the fundamental problem of causal inference. "
            "What you can still learn is a population average."
        ) as t:
            self.play(FadeIn(tab.rules), *[FadeIn(VGroup(*row_)) for row_ in
                                           [[tab.cells[r][c] for c in (0, 1, 2)] for r in range(7)]],
                      FadeIn(tab.cells[0][3]), run_time=0.8)
            self.play(FadeIn(new_cols), run_time=0.8)
            t.wait_until("Write the observed")
            self.play(Write(consist), run_time=1.0)
            t.wait_until("That is called")
            self.play(FadeIn(sutva, shift=UP * 0.1), run_time=0.8)
            t.wait_until("So for every unit")
            self.play(*[Transform(c, q) for c, q in zip(hidden, qs)], FadeIn(effect_q), run_time=1.2)
            t.wait_until("That is the fundamental")
            self.play(FadeIn(fund), run_time=0.8)

    def randomisation_proof(self):
        self.slide("randomisation", "What randomisation buys you",
                   book_section="s-the-average-treatment-effect-and-what-randomisation-buys-you")
        target = kit.formula(r"\tau = \mathbb{E}[Y(1)] - \mathbb{E}[Y(0)]", size=th.SIZE_MATH_SMALL,
                             color=self.color)
        d = kit.Derivation(
            [
                r"\mathbb{E}[Y \mid T=1] &= \mathbb{E}[Y(1) \mid T=1]",
                r"&= \mathbb{E}[Y(1)]",
                r"\mathbb{E}[Y \mid T=0] &= \mathbb{E}[Y(0)]",
                r"\mathbb{E}[Y \mid T=1] - \mathbb{E}[Y \mid T=0] &= \tau",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.4,
        )
        notes = [r"consistency", r"$T \perp (Y(1), Y(0))$", r"the same two steps", r"subtract"]
        tags = VGroup(*[kit.prose(n, size=th.SIZE_LABEL, color=self.color, width=None) for n in notes])
        col = VGroup(target, d).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "left")
        col.shift(RIGHT * 0.4)
        for tag, line in zip(tags, d.lines):
            tag.move_to([th.SAFE_RIGHT - 0.2 - tag.width / 2, line.get_center()[1], 0])
        with self.narrate(
            "The average treatment effect, τ, is the expected Y of 1 minus the expected Y of 0. "
            "The natural estimate is the difference in group means, and the question is when it equals τ. "
            "By consistency, the treated group's mean outcome is the mean of Y of 1 among the treated. "
            "If treatment is assigned independently of the potential outcomes, conditioning on T changes "
            "nothing, so that is the mean of Y of 1 over everyone. "
            "The same two steps give the control group's mean as the mean of Y of 0. "
            "Subtract, and the difference in means is τ. "
            "Independence is the only ingredient beyond consistency, and a coin flip supplies it."
        ) as t:
            self.play(Write(target), run_time=1.0)
            t.wait_until("By consistency")
            self.play(d.show(0), FadeIn(tags[0]), run_time=1.0)
            t.wait_until("If treatment is assigned")
            self.play(d.show(1), FadeIn(tags[1]), run_time=1.0)
            t.wait_until("The same two steps")
            self.play(d.show(2), FadeIn(tags[2]), run_time=1.0)
            t.wait_until("Subtract, and")
            self.play(d.show(3), FadeIn(tags[3]), run_time=1.0)
            t.wait_until("Independence is the only")
            self.play(Circumscribe(d.lines[3], color=self.color, buff=0.12), run_time=1.2)

    def randomised_sim(self):
        self.slide("randomised-sim", "A coin flip recovers τ; self-selection does not",
                   book_section="s-the-average-treatment-effect-and-what-randomisation-buys-you")
        tau, rand, conf, att, bias = self.sim
        ax = kit.axes([1.4, 4.6, 0.2], [0, 6.5, 1], width=10.5, height=3.4, show_y_axis=False,
                      x_numbers=[1.5, 2, 2.5, 3, 3.5, 4, 4.5], decimals=1)
        xt = kit.label("Difference in group means, one per assignment", size=th.SIZE_LABEL, color=th.INK_3)
        xt.next_to(ax, DOWN, buff=0.55)
        edges = np.arange(1.4, 4.61, 0.05)

        def hist(vals, col):
            counts, _ = np.histogram(vals, bins=edges)
            return kit.bars(ax, edges, counts / (len(vals) * 0.05), color=col, fill_opacity=0.35)

        h_rand = hist(rand, self.color)
        h_conf = hist(conf, self.colors[1])
        line = kit.vline(ax, tau, 6.3, color=th.INK)
        tau_tag = kit.math_label(rf"\tau = {tau:.2f}", size=th.SIZE_LABEL, color=th.INK).next_to(line, UP, buff=0.08)
        lab_r = kit.prose(rf"coin flip: mean {rand.mean():.2f}", size=th.SIZE_LABEL, color=self.color, width=None)
        lab_r.next_to(ax.c2p(1.55, 5.4), RIGHT, buff=0.12)
        lab_c = kit.prose(rf"self-selection: mean {conf.mean():.2f}", size=th.SIZE_LABEL,
                          color=self.colors[1], width=None)
        lab_c.next_to(ax.c2p(4.45, 5.4), LEFT, buff=0.12)
        setup = kit.prose(r"2000 simulated patients. Sicker patients have lower $Y(0)$; the drug adds about 2.",
                          size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(setup, VGroup(ax, xt, h_rand, h_conf, line, tau_tag, lab_r, lab_c)).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Here is the identity at work in a simulation. "
            "Two thousand patients, each with both potential outcomes. Sicker patients do worse either way, "
            "and the drug adds about 2 points. "
            "Assign treatment by coin flip, take the difference in means, and repeat two thousand times. "
            "The estimates pile up around τ. "
            "Then let healthier patients be treated more often, the way a cautious doctor might choose. "
            "The estimates pile up around 4: twice the true effect, however many times you repeat it."
        ) as t:
            self.play(FadeIn(setup), Create(ax), FadeIn(xt), run_time=1.0)
            t.wait_until("Assign treatment")
            self.play(Create(line), FadeIn(tau_tag), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in h_rand], lag_ratio=0.02), run_time=1.8)
            t.wait_until("The estimates pile up around τ")
            self.play(FadeIn(lab_r), run_time=0.6)
            t.wait_until("Then let healthier")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in h_conf], lag_ratio=0.02), run_time=1.8)
            t.wait_until("The estimates pile up around 4")
            self.play(FadeIn(lab_c), run_time=0.6)

    def bias_split(self):
        self.slide("bias-split", "Splitting the naive comparison",
                   book_section="s-confounding-ignorability-and-the-propensity-score")
        tau, rand, conf, att, bias = self.sim
        top = kit.formula(r"\mathbb{E}[Y \mid T=1] - \mathbb{E}[Y \mid T=0]", size=th.SIZE_MATH_SMALL)
        split = kit.formula(
            r"= \underbrace{\mathbb{E}[Y(1) \mid T=1] - \mathbb{E}[Y(0) \mid T=1]}_{\text{effect on the treated}}",
            r"+ \underbrace{\mathbb{E}[Y(0) \mid T=1] - \mathbb{E}[Y(0) \mid T=0]}_{\text{selection bias}}",
            size=th.SIZE_MATH_SMALL,
        )
        split[0].set_color(self.color)
        split[1].set_color(self.colors[1])
        nums = kit.formula(rf"{conf.mean():.2f}", r"=", rf"{att:.2f}", r"+", rf"{bias:.2f}",
                           size=th.SIZE_MATH, color=th.INK)
        nums[2].set_color(self.color)
        nums[4].set_color(self.colors[1])
        nums_note = kit.prose(r"Averages over the 2000 self-selected assignments.", size=th.SIZE_LABEL,
                              color=th.INK_3, width=None)
        meaning = kit.prose(r"The bias compares what the treated \textit{would} have shown untreated with what the "
                            r"controls \textit{did} show. It is zero when assignment does not sort units by $Y(0)$.",
                            size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        col = VGroup(top, split, VGroup(nums, nums_note).arrange(DOWN, buff=0.15), meaning).arrange(DOWN, buff=0.4)
        top.align_to(split, LEFT)
        self.place(col)
        with self.narrate(
            "Confounding is dependence between the treatment and the potential outcomes. "
            "To see what it does, add and subtract the treated group's mean of Y of 0, an outcome nobody observed. "
            "The first piece is a genuine causal quantity: the average effect among the treated. "
            "The second piece is selection bias. "
            "It compares what the treated would have shown without treatment with what the controls actually "
            "showed. "
            "In the simulation, the naive 4.03 is an effect on the treated of 1.99, plus a bias of 2.04. "
            "The bias is zero exactly when assignment does not sort units by their untreated outcome."
        ) as t:
            self.play(Write(top), run_time=1.0)
            t.wait_until("The first piece")
            self.play(FadeIn(split[0]), run_time=1.0)
            t.wait_until("The second piece")
            self.play(FadeIn(split[1]), run_time=1.0)
            t.wait_until("In the simulation")
            self.play(FadeIn(nums), FadeIn(nums_note), run_time=1.0)
            t.wait_until("The bias is zero")
            self.play(FadeIn(meaning), run_time=0.8)

    def ignorability(self):
        self.slide("ignorability", "Ignorability given X, and the propensity score",
                   book_section="s-confounding-ignorability-and-the-propensity-score")
        f1 = kit.formula(r"(Y(1), Y(0)) \perp T \mid X", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"e(X) = P(T = 1 \mid X)", size=th.SIZE_MATH_SMALL, color=self.color)
        ax = kit.axes([0, 6, 1], [0, 1, 0.5], width=6.0, height=3.2, y_numbers=[0, 1], x_label="X")
        curve = ax.plot(lambda x: 1 / (1 + np.exp(-1.6 * (x - 3))), x_range=[0, 6, 0.02], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        r = kit.rng(2624)
        xs = r.normal(0, 1.1, 70).clip(-2.9, 2.9)
        ts = r.random(70) < 1 / (1 + np.exp(-1.6 * xs))
        treated = VGroup(*[Dot(ax.c2p(x + 3, 1.0), radius=0.05, color=self.color, fill_opacity=0.7)
                           for x in xs[ts]])
        untreated = VGroup(*[Dot(ax.c2p(x + 3, 0.0), radius=0.05, color=self.colors[1], fill_opacity=0.7)
                             for x in xs[~ts]])
        lab_t = kit.label("treated", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(0, 1), RIGHT, buff=0.2)
        lab_t.shift(DOWN * 0.3)
        lab_u = kit.label("untreated", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax.c2p(6, 0), LEFT,
                                                                                         buff=0.1)
        lab_u.shift(UP * 0.3)
        plot = VGroup(ax, curve, treated, untreated, lab_t, lab_u)
        n1 = kit.prose(r"Given $X$, treatment behaves as if randomly assigned. Compare within each value of $X$, "
                       r"then average over $X$ to recover $\tau$.", size=th.SIZE_SMALL, width=5.4)
        n2 = kit.prose(r"Rosenbaum and Rubin (1983): ignorability given $X$ implies ignorability given $e(X)$ "
                       r"alone.", size=th.SIZE_SMALL, color=self.color, width=5.4)
        left = VGroup(f1, n1, f2, n2).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Full independence is often too strong, once you have covariates X that plausibly drove both "
            "treatment and outcome. "
            "The weaker, usable assumption is ignorability: given X, the potential outcomes are independent of "
            "treatment. "
            "Within each value of X, treatment behaves as if it were randomly assigned, so you compare there, and "
            "average over X to recover τ. "
            "The propensity score, e of X, is the chance of treatment given what you observed about the unit. "
            "Rosenbaum and Rubin showed that if ignorability holds given X, it holds given the propensity score "
            "alone, which matters once X has too many dimensions to stratify on directly."
        ) as t:
            t.wait_until("The weaker")
            self.play(Write(f1), run_time=1.0)
            t.wait_until("Within each value")
            self.play(FadeIn(n1), run_time=0.8)
            t.wait_until("The propensity score")
            self.play(Write(f2), Create(ax), run_time=1.0)
            self.play(Create(curve), LaggedStart(*[FadeIn(d) for d in [*treated, *untreated]], lag_ratio=0.01),
                      FadeIn(lab_t), FadeIn(lab_u), run_time=1.6)
            t.wait_until("Rosenbaum and Rubin")
            self.play(FadeIn(n2), run_time=0.8)

    def regression(self):
        self.slide("regression", "Stratification and regression adjustment",
                   book_section="s-adjustment-stratification-regression-and-colliders")
        r = kit.rng(2624)
        n = 300
        x = r.normal(0, 1.2, n)
        t_ = r.random(n) < 1 / (1 + np.exp(-1.5 * x))
        y = 3 + 2 * t_ + 1.5 * x + r.normal(0, 1, n)
        design = np.column_stack([np.ones(n), t_.astype(float), x])
        b = np.linalg.lstsq(design, y, rcond=None)[0]
        raw = y[t_].mean() - y[~t_].mean()
        # Plot shifted by (3.5, 4) so the axes meet at the lower left.
        ax = kit.axes([0, 7, 1], [0, 16, 2], width=6.4, height=4.0, x_label="X", y_label="Y")
        inside = (np.abs(x) < 3.4) & (y > -3.9) & (y < 11.9)
        pts_t = kit.scatter(ax, x[t_ & inside] + 3.5, y[t_ & inside] + 4, color=self.color, radius=0.045, opacity=0.6)
        pts_c = kit.scatter(ax, x[~t_ & inside] + 3.5, y[~t_ & inside] + 4, color=self.colors[1], radius=0.045,
                            opacity=0.6)
        line_t = ax.plot(lambda v: np.clip(b[0] + b[1] + b[2] * (v - 3.5) + 4, 0, 16), x_range=[0.2, 6.8],
                         color=self.color, stroke_width=4)
        line_c = ax.plot(lambda v: np.clip(b[0] + b[2] * (v - 3.5) + 4, 0, 16), x_range=[0.2, 6.8],
                         color=self.colors[1], stroke_width=4)
        gx = 3.0
        gap = Line(ax.c2p(gx + 3.5, b[0] + b[2] * gx + 4), ax.c2p(gx + 3.5, b[0] + b[1] + b[2] * gx + 4), color=th.INK,
                   stroke_width=4)
        gap_tag = kit.math_label(rf"\hat\beta_1 = {b[1]:.2f}", size=th.SIZE_LABEL, color=th.INK)
        gap_tag.next_to(gap, RIGHT, buff=0.12)
        plot = VGroup(ax, pts_t, pts_c, line_t, line_c, gap, gap_tag)
        f = kit.formula(r"\mathbb{E}[Y \mid T, X] = \beta_0 + \beta_1 T + \beta_2^\top X", size=th.SIZE_MATH_SMALL)
        s1 = kit.prose(r"\textbf{Stratify}: estimate the effect within each level of $X$, then weight by each "
                       r"level's share.", size=th.SIZE_SMALL, width=5.4)
        s2 = kit.prose(r"\textbf{Regress}: fit $Y$ on $T$ and $X$ together and read $\hat\beta_1$.",
                       size=th.SIZE_SMALL, width=5.4)
        s3 = kit.prose(rf"Raw difference in means: {raw:.2f}. Adjusted: {b[1]:.2f}; the simulated effect is 2.",
                       size=th.SIZE_SMALL, color=self.color, width=5.4)
        left = VGroup(s1, s2, f, s3).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Two ways to use ignorability. "
            "Stratification splits the data by X, estimates the effect within each group, and combines them, "
            "weighting each group by its share of the population. "
            "Regression adjustment fits Y on T and X together, and reads the coefficient on T as the effect. "
            "Here, units with high X are both more likely to be treated and higher on Y anyway. "
            f"The raw difference in means is about {raw:.1f}. "
            f"The fitted lines for the two groups are parallel, and the gap between them, β hat 1, is about "
            f"{b[1]:.1f}, close to the true effect of 2. "
            "That needs ignorability and a correctly specified model."
        ) as t:
            t.wait_until("Stratification splits")
            self.play(FadeIn(s1), run_time=0.7)
            t.wait_until("Regression adjustment")
            self.play(FadeIn(s2), Write(f), run_time=1.0)
            t.wait_until("Here, units")
            self.play(Create(ax), LaggedStart(*[FadeIn(p) for p in [*pts_t, *pts_c]], lag_ratio=0.003),
                      run_time=1.6)
            t.wait_until("The raw difference")
            self.play(FadeIn(s3), run_time=0.7)
            t.wait_until("The fitted lines")
            self.play(Create(line_t), Create(line_c), run_time=1.0)
            self.play(Create(gap), FadeIn(gap_tag), run_time=0.7)

    def collider(self):
        self.slide("collider", "Adjusting for a collider adds bias",
                   book_section="s-adjustment-stratification-regression-and-colliders")
        r = kit.rng(2623)
        n = 600
        a = r.normal(0, 1, n)
        b = r.normal(0, 1, n)
        c = a + b + r.normal(0, 0.5, n)
        keep = c > 0.8
        r_all = np.corrcoef(a, b)[0, 1]
        r_keep = np.corrcoef(a[keep], b[keep])[0, 1]
        ax = kit.axes([-3.2, 3.2, 1], [-3.2, 3.2, 1], width=4.6, height=4.2, x_label="A", y_label="B")
        dots_keep = kit.scatter(ax, a[keep], b[keep], color=self.color, radius=0.04, opacity=0.8)
        dots_rest = kit.scatter(ax, a[~keep], b[~keep], color=th.INK_4, radius=0.04, opacity=0.6)
        fit = np.polyfit(a[keep], b[keep], 1)
        line = ax.plot(lambda v: fit[1] + fit[0] * v, x_range=[-1.2, 3.0], color=self.color, stroke_width=4)
        tag_all = kit.math_label(rf"r = {r_all:.2f}", size=th.SIZE_LABEL, color=th.INK_3)
        tag_keep = kit.math_label(rf"r = {r_keep:.2f}\ \text{{when }} C > 0.8", size=th.SIZE_LABEL, color=self.color)
        tags = VGroup(tag_all, tag_keep).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        tags.next_to(ax, UP, buff=0.1).align_to(ax, RIGHT)
        plot = VGroup(ax, dots_rest, dots_keep, line, tags)
        na = node("A: drug", self.colors[2])
        nb = node("B: severity", self.colors[2])
        nc = node("C: symptom", self.colors[1])
        VGroup(na, nb).arrange(RIGHT, buff=1.2)
        nc.next_to(VGroup(na, nb), DOWN, buff=1.0)
        arr = VGroup(Arrow(na.get_bottom(), nc.get_top() + LEFT * 0.4, buff=0.1, color=th.INK_3, stroke_width=4),
                     Arrow(nb.get_bottom(), nc.get_top() + RIGHT * 0.4, buff=0.1, color=th.INK_3, stroke_width=4))
        dag = VGroup(na, nb, nc, arr)
        txt = kit.prose(r"Fixing the collider ties its two causes together: if $C$ is high and $A$ is low, $B$ "
                        r"must be high.", size=th.SIZE_SMALL, width=5.6)
        left = VGroup(dag, txt).arrange(DOWN, buff=0.5)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Adjustment removes bias only when you adjust for the right variable. "
            "A collider is a variable caused by two others in your system. "
            "Think of a symptom that is partly a side effect of the drug, and partly a sign of how severe the "
            "disease is. "
            "Here the drug and the severity are independent: their correlation is about zero. "
            "Now condition on the collider, keeping only the units where the symptom is high. "
            "Among those, the two causes are strongly negatively correlated. "
            "If the symptom is high and the drug did not cause it, the disease must be severe. "
            "Adjusting for a collider manufactures bias where there was none."
        ) as t:
            t.wait_until("A collider is")
            self.play(FadeIn(na), FadeIn(nb), run_time=0.6)
            self.play(FadeIn(nc), GrowArrow(arr[0]), GrowArrow(arr[1]), run_time=0.9)
            t.wait_until("Here the drug")
            self.play(Create(ax), FadeIn(dots_rest), FadeIn(dots_keep), FadeIn(tag_all), run_time=1.2)
            t.wait_until("Now condition")
            self.play(dots_rest.animate.set_opacity(0.15), run_time=1.0)
            t.wait_until("Among those")
            self.play(Create(line), FadeIn(tag_keep), run_time=1.0)
            t.wait_until("If the symptom")
            self.play(FadeIn(txt), run_time=0.8)

    def blocking(self):
        self.slide("blocking", "Blocking and factorial designs", book_section="s-blocking-and-factorial-designs")
        r = kit.rng(2625)
        blocks = ["Young", "Middle-aged", "Old"]
        cols = [self.colors[1], self.colors[2], self.colors[3]]
        per = 8
        rows = VGroup()
        assigns = []
        for bname, col in zip(blocks, cols):
            name = kit.label(bname, size=th.SIZE_LABEL, color=col, weight=SEMIBOLD)
            dots = VGroup(*[Circle(radius=0.15, color=col, stroke_width=3, fill_color=col, fill_opacity=0.15)
                            for _ in range(per)]).arrange(RIGHT, buff=0.16)
            name.next_to(dots, LEFT, buff=0.4)
            rows.add(VGroup(name, dots))
            perm = r.permutation(per)
            assigns.append(perm < per // 2)
        rows.arrange(DOWN, buff=0.45, aligned_edge=RIGHT)
        key = kit.prose(r"Filled: treated, four in every block, chosen at random.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None)
        key.next_to(rows, DOWN, buff=0.35).align_to(rows, LEFT)
        left = VGroup(rows, key)
        grid = kit.table([[r"Drug, no diet", r"Drug, diet"], [r"Neither", r"Diet, no drug"]], size=th.SIZE_SMALL,
                         align="c", row_gap=0.4, col_gap=0.6)
        g_head = kit.label("Factorial: every combination", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD)
        g_note = kit.prose(r"Main effects and their interaction, from one experiment.", size=th.SIZE_SMALL,
                           color=th.INK_2, width=4.4)
        right = VGroup(g_head, grid, g_note).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "When you can randomise, you can do better than one coin flip across the whole sample. "
            "Blocking groups units that resemble each other on a variable expected to affect the outcome, "
            "such as age. "
            "Then it randomises separately within each block. "
            "Comparisons happen within a block, where units were already alike, so between-block variation "
            "drops out of the estimate. "
            "A factorial design varies two or more treatments at once. "
            "Every unit gets one combination, and one dataset estimates each treatment's main effect and their "
            "interaction."
        ) as t:
            t.wait_until("Blocking groups")
            self.play(LaggedStart(*[FadeIn(r_) for r_ in rows], lag_ratio=0.3), run_time=1.2)
            t.wait_until("Then it randomises")
            fills = [d.animate.set_fill(opacity=1.0) for (name, dots), asg in zip(rows, assigns)
                     for d, treated in zip(dots, asg) if treated]
            self.play(LaggedStart(*fills, lag_ratio=0.08), FadeIn(key), run_time=1.6)
            t.wait_until("A factorial design")
            self.play(FadeIn(g_head), FadeIn(grid), run_time=1.0)
            t.wait_until("Every unit gets")
            self.play(FadeIn(g_note), run_time=0.7)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Consistency and no interference.} A vaccine that protects the unvaccinated in the same "
                r"trial breaks it.",
                r"\textbf{Ignorability.} Untestable from the data: an unmeasured cause of treatment and outcome "
                r"breaks it silently.",
                r"\textbf{Positivity}, $0 < e(X) < 1$. A stratum that is always treated has nothing to compare with.",
                r"\textbf{Correct functional form.} A wrong regression shape biases $\hat\beta_1$ even under "
                r"ignorability.",
            ],
            size=th.SIZE_SMALL,
            width=12.2,
            buff=0.38,
        )
        self.place(items, "top-left")
        items.shift(DOWN * 0.15)
        with self.narrate(
            "Four assumptions carried all of this. "
            "First, consistency and no interference. A vaccine trial where vaccinated people protect "
            "unvaccinated ones breaks it, because one unit's outcome depends on another's treatment. "
            "Second, ignorability. It cannot be tested from the data, because it is a statement about an "
            "outcome you never observe, and an unmeasured confounder breaks it silently. "
            "Third, positivity: every value of X must have some chance of each treatment. "
            "A stratum that is always treated has no comparable untreated unit, and no formula can invent one. "
            "Fourth, regression adjustment inherits every assumption about the model's shape."
        ) as t:
            for i, cue in enumerate(["First, consistency", "Second, ignorability", "Third, positivity",
                                     "Fourth, regression"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def bootcamp_naive(self):
        self.slide("bootcamp-naive", "A bootcamp: the naive gap is 15.6", book_section="s-a-worked-example")
        rows = [
            [r"None", r"$40$ at $52$", r"$160$ at $48$", r"$4$"],
            [r"Some", r"$160$ at $70$", r"$40$ at $62$", r"$8$"],
        ]
        tab = kit.table(rows, header=["Prior experience", "Enrolled", "Not enrolled", "Difference"],
                        align=["l", "c", "c", "c"], size=th.SIZE_SMALL, row_gap=0.32, col_gap=0.7)
        intro = kit.prose(r"Mean starting salary by prior programming experience (thousands).", size=th.SIZE_SMALL,
                          color=th.INK_3, width=None)
        d = kit.Derivation(
            [
                r"\bar y_{\text{enrolled}} &= \frac{40(52) + 160(70)}{200} = 66.4",
                r"\bar y_{\text{not}} &= \frac{160(48) + 40(62)}{200} = 50.8",
                r"66.4 - 50.8 &= 15.6",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.3,
        )
        col = VGroup(intro, tab, d).arrange(DOWN, buff=0.45)
        self.place(col)
        diff_col = VGroup(*[tab.cells[r][3] for r in range(3)])
        with self.narrate(
            "A worked example. A coding bootcamp wants its effect on graduates' starting salaries. "
            "Enrolment is not random: applicants with prior programming experience are more likely to enrol, "
            "and likely to earn more regardless. "
            "Among applicants with no experience, 40 enrolled and earned 52 thousand on average, against 48 for "
            "the 160 who did not. "
            "Among those with some experience, 160 enrolled at 70, against 62 for the 40 who did not. "
            "The naive comparison pools everyone. "
            "The enrolled average 66.4, the rest 50.8, a gap of 15.6. "
            "That number mixes the bootcamp's effect with the confounder's."
        ) as t:
            self.play(FadeIn(intro), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0][:3])), run_time=0.8)
            t.wait_until("Among applicants with no")
            self.play(FadeIn(VGroup(*tab.cells[1][:3])), run_time=0.7)
            t.wait_until("Among those with some")
            self.play(FadeIn(VGroup(*tab.cells[2][:3])), run_time=0.7)
            t.wait_until("The naive comparison")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("The enrolled average")
            self.play(d.show(1), run_time=0.9)
            self.play(d.show(2), run_time=0.9)
            t.wait_until("That number mixes")
            self.play(FadeIn(diff_col), run_time=0.7)

    def bootcamp_adjusted(self):
        self.slide("bootcamp-adjusted", "Stratified, the effect is 6", book_section="s-a-worked-example")
        ax = kit.axes([0, 3, 1], [0, 18, 3], width=6.0, height=4.0, y_numbers=[0, 3, 6, 9, 12, 15],
                      y_label=r"\text{effect}")
        vals = [("naive", 15.6, self.colors[1]), ("no experience", 4, self.colors[2]), ("some", 8, self.colors[2])]
        bars = VGroup()
        names = VGroup()
        for i, (name, v, col) in enumerate(vals):
            p0, p1 = ax.c2p(i + 0.2, 0), ax.c2p(i + 0.8, v)
            rect = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=col, fill_opacity=0.45,
                             stroke_color=col, stroke_width=2)
            rect.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
            bars.add(rect)
            lab = kit.label(name, size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(i + 0.5, 0), DOWN, buff=0.18)
            val = kit.math_label(f"{v:g}", size=th.SIZE_LABEL, color=th.INK_2).next_to(rect, UP, buff=0.1)
            names.add(VGroup(lab, val))
        adj = DashedLine(ax.c2p(0.05, 6), ax.c2p(2.95, 6), color=self.color, stroke_width=4)
        adj_tag = kit.math_label(r"\hat\tau_{\text{adjusted}} = 6", size=th.SIZE_LABEL, color=self.color)
        adj_tag.next_to(ax.c2p(2.95, 6), RIGHT, buff=0.15)
        plot = VGroup(ax, bars, names, adj, adj_tag)
        f = kit.formula(r"\hat\tau_{\text{adjusted}} = 0.5(4) + 0.5(8) = 6", size=th.SIZE_MATH_SMALL,
                        color=self.color)
        w = kit.prose(r"Weights $0.5$ and $0.5$: 200 applicants have no experience and 200 have some.",
                      size=th.SIZE_SMALL, width=5.0)
        concl = kit.prose(r"Prior experience explains most of the raw gap. The bootcamp's own contribution is the "
                          r"6 that survives.", size=th.SIZE_SMALL, color=th.INK_2, width=5.0)
        left = VGroup(f, w, concl).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Stratified adjustment compares like with like. "
            "Within the no-experience group the bootcamp adds 4 thousand. Within the experienced group it adds 8. "
            "Combine them with the population's own weights. "
            "Two hundred applicants have no experience and two hundred have some, so each stratum gets a half. "
            "Half of 4 plus half of 8 is 6. "
            "The adjusted estimate of 6 is well under half the naive 15.6. "
            "Prior experience explains most of the raw gap, and the bootcamp's own contribution is the smaller "
            "number that survives stratification."
        ) as t:
            self.play(Create(ax), GrowFromEdge(bars[0], DOWN), FadeIn(names[0]), run_time=1.0)
            t.wait_until("Within the no-experience")
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(names[1]), run_time=0.7)
            self.play(GrowFromEdge(bars[2], DOWN), FadeIn(names[2]), run_time=0.7)
            t.wait_until("Two hundred")
            self.play(FadeIn(w), run_time=0.7)
            t.wait_until("Half of 4")
            self.play(Write(f), Create(adj), FadeIn(adj_tag), run_time=1.2)
            t.wait_until("Prior experience explains")
            self.play(FadeIn(concl), run_time=0.8)
