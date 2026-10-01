"""Chapter 15, undergraduate tier: sufficiency, factorisation, and Rao-Blackwell.

Teaches from content/chapters/15-sufficiency-and-data-reduction/undergrad.md.
Numbers (checked with Python):

- Definition: five Bernoulli(p) trials with T = 3. Each of the C(5, 3) = 10
  arrangements has probability p^3 (1-p)^2 (0.0230 at p = 0.3, 0.0346 at
  p = 0.5, 0.0205 at p = 0.8), and P(T = 3) = 10 p^3 (1-p)^2, so each has
  conditional probability exactly 1/10 for every p.
- Uniform: samples 1.2, 3.1, 0.6, 2.7, 3.8 and 3.8, 0.4, 2.2, 1.9, 3.5 share
  the maximum 3.8, so both have L(theta) = theta^-5 for theta >= 3.8.
- Worked example: n = 5, W = X_1. Of the 10 arrangements with T = 3, 6 = C(4, 2)
  have X_1 = 1, so P(X_1 = 1 | T = 3) = 6/10 = 3/5 = t/5. At p = 0.4:
  Var(W) = 0.24, Var(X-bar) = 0.24/5 = 0.048, and E[Var(W | T)] =
  E[(T/5)(1 - T/5)] = 0.4 - (1.2 + 4)/25 = 0.192, so 0.24 = 0.192 + 0.048.
  P(X-bar = k/5) is Binomial(5, 0.4): 0.0778, 0.2592, 0.3456, 0.2304, 0.0768,
  0.0102.
"""

from itertools import combinations

from manim import *
from scipy import stats

import kit
from kit import theme as th

N = 5
T_OBS = 3
ARRANGEMENTS = ["".join("H" if i in c else "T" for i in range(N)) for c in combinations(range(N), T_OBS)]


def coin(face: str, color, radius: float = 0.2) -> VGroup:
    """A coin: a tinted disc with H or T on it."""
    disc = Circle(radius=radius, fill_color=color, fill_opacity=0.14, stroke_color=color, stroke_width=2.5)
    letter = kit.label(face, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD).move_to(disc)
    return VGroup(disc, letter)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Sufficiency, precisely. How much of your data can you throw away and lose nothing?"
            )
        )
        self.definition()
        self.fake_sample()
        self.factorisation()
        self.factor_table()
        self.uniform()
        self.minimal()
        self.rao_blackwell()
        self.total_variance()
        self.assumptions()
        self.worked_conditioning()
        self.worked_gain()
        self.closing_slide(
            [
                r"$T$ is sufficient when $X \mid T = t$ does not depend on $\theta$.",
                r"Factorisation: $f(x;\theta) = g(T(x),\theta)\,h(x)$.",
                r"Minimal sufficient: a function of every other sufficient statistic.",
                r"Rao-Blackwell: $\mathbb{E}[W \mid T]$ is unbiased and never has larger variance.",
            ],
            narration=(
                "Here is what to keep. A statistic is sufficient when the conditional distribution of the sample "
                "given it does not depend on the parameter. "
                "The factorisation theorem turns that check into algebra: all the dependence on θ must pass "
                "through T. "
                "A minimal sufficient statistic is the most reduced one, a function of every other. "
                "And Rao-Blackwell conditions an unbiased estimator on a sufficient statistic, keeping it unbiased "
                "and never increasing its variance. "
                "The next chapter asks how wrong a single best number might be."
            ),
            stepping_up=(
                "The postgraduate lecture proves the factorisation theorem, gives a likelihood-ratio test for "
                "minimality, and adds completeness and the Cramér-Rao bound."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def definition(self):
        self.slide("definition", "Sufficiency, precisely", book_section="s-sufficiency-precisely")
        box = kit.callout(
            "definition",
            r"$T = T(X_1,\ldots,X_n)$ is \textbf{sufficient} for $\theta$ if the conditional distribution of "
            r"$(X_1,\ldots,X_n)$ given $T = t$ does not depend on $\theta$, for every $t$.",
            self.tier,
            width=12.4,
            size=th.SIZE_SMALL,
        )
        ax1 = kit.axes([0, 10, 1], [0, 0.04, 0.01], width=5.4, height=2.4, show_y_axis=False)
        ax2 = kit.axes([0, 10, 1], [0, 0.12, 0.02], width=5.4, height=2.4, show_y_axis=False)
        cap1 = kit.prose(r"$P_p(X = x)$ for the $10$ arrangements with $T = 3$", size=th.SIZE_LABEL,
                         color=th.INK_3, width=None)
        cap2 = kit.prose(r"$P_p(X = x \mid T = 3)$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        p1 = VGroup(cap1, ax1).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        p2 = VGroup(cap2, ax2).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        panels = VGroup(p1, p2).arrange(RIGHT, buff=0.8, aligned_edge=DOWN)
        col = VGroup(box, panels).arrange(DOWN, buff=0.45)
        tenth = kit.math_label(r"\text{each } \tfrac{1}{10}", size=th.SIZE_LABEL, color=self.color)
        tenth.next_to(ax2.c2p(10, 0.1), UL, buff=0.06)
        col.add(tenth)
        self.place(col)
        p = ValueTracker(0.3)

        def joint():
            v = p.get_value() ** 3 * (1 - p.get_value()) ** 2
            return kit.bars(ax1, np.arange(11), [v] * 10, color=self.colors[1], fill_opacity=0.35)

        cond = kit.bars(ax2, np.arange(11), [0.1] * 10, color=self.color, fill_opacity=0.35)
        bars1 = always_redraw(joint)
        plab = always_redraw(lambda: kit.math_label(rf"p = {p.get_value():.1f}", size=th.SIZE_LABEL,
                                                    color=self.colors[1]).next_to(ax1.c2p(10, 0.036), LEFT, buff=0.0))
        with self.narrate(
            "Here is the definition sufficiency is built on. "
            "A statistic T is sufficient for θ if, once you know its value, the conditional distribution of the "
            "whole sample does not depend on θ. "
            "Take five coin tosses and condition on three heads. "
            "There are ten arrangements, and how likely each one is depends on p. "
            "But divide by the chance of three heads, and every arrangement gets exactly one tenth. "
            "Change p, and the conditional distribution does not move."
        ) as t:
            self.play(FadeIn(box, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Take five coin")
            self.play(Create(ax1), FadeIn(cap1), run_time=0.8)
            t.wait_until("There are ten")
            self.add(bars1, plab)
            self.play(FadeIn(bars1), FadeIn(plab), run_time=0.6)
            self.play(p.animate.set_value(0.5), run_time=1.2)
            t.wait_until("But divide")
            self.play(Create(ax2), FadeIn(cap2), FadeIn(cond), FadeIn(tenth), run_time=1.0)
            t.wait_until("Change p")
            self.play(p.animate.set_value(0.8), run_time=1.6)
            self.play(p.animate.set_value(0.4), run_time=1.2)

    def fake_sample(self):
        self.slide("fake-sample", "A fake sample is as good as the real one", book_section="s-sufficiency-precisely")
        real = VGroup(*[coin(f, self.color if f == "H" else self.colors[1], radius=0.3) for f in "HTHHT"]).arrange(
            RIGHT, buff=0.2)
        lab_r = kit.label("Real sample", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD)
        t_val = kit.formula(r"t = 3", color=self.color)
        lab_f = kit.label("Fake samples drawn from X | T = 3, with no p", size=th.SIZE_LABEL, color=th.INK_3,
                          weight=SEMIBOLD)
        r = kit.rng(1501)
        fakes = VGroup()
        for _ in range(4):
            heads = set(r.choice(N, T_OBS, replace=False).tolist())
            fakes.add(VGroup(*[coin("H" if i in heads else "T", self.color if i in heads else self.colors[1],
                                    radius=0.3) for i in range(N)]).arrange(RIGHT, buff=0.2))
        fakes.arrange_in_grid(rows=2, cols=2, buff=(0.9, 0.3))
        arrow1 = Arrow(LEFT, RIGHT, color=th.INK_4, stroke_width=4)
        top = VGroup(VGroup(lab_r, real).arrange(DOWN, buff=0.2), arrow1, t_val).arrange(RIGHT, buff=0.5)
        note = kit.prose(r"The fake sample follows the same law as the real one, so it is exactly as useful for "
                         r"inference about $\theta$. Everything beyond $t$ is noise a random number generator could "
                         r"have supplied.", size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        col = VGroup(top, VGroup(lab_f, fakes).arrange(DOWN, buff=0.3), note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Here is what that definition means. "
            "Record only t, the number of heads, and throw the sample away. "
            "Because the conditional distribution given t does not involve θ, you can draw a fresh, fake sample "
            "from it without knowing θ: here, three heads placed at random among five tosses. "
            "The fake sample follows the same law as the real one, so it is exactly as useful for any inference "
            "about θ. "
            "Everything the real sample said beyond t was noise that a random number generator, ignorant of θ, "
            "could have supplied."
        ) as t:
            self.play(FadeIn(lab_r), FadeIn(real), run_time=0.8)
            t.wait_until("Record only")
            self.play(GrowArrow(arrow1), TransformFromCopy(real, t_val), run_time=1.0)
            self.play(real.animate.set_opacity(0.25), run_time=0.5)
            t.wait_until("Because the conditional")
            self.play(FadeIn(lab_f), run_time=0.5)
            for f in fakes:
                self.play(FadeIn(f, shift=DOWN * 0.1), run_time=0.7)
            t.wait_until("The fake sample follows")
            self.play(FadeIn(note), run_time=0.8)

    def factorisation(self):
        self.slide("factorisation", "The factorisation theorem", book_section="s-the-factorisation-theorem")
        f = kit.formula(r"f(x;\theta)", r"=", r"g\big(T(x),\theta\big)", r"\,", r"h(x)")
        f[2].set_color(self.color)
        f[4].set_color(self.colors[1])
        b1 = Brace(f[2], DOWN, color=self.color)
        b2 = Brace(f[4], DOWN, color=self.colors[1])
        t1 = kit.prose(r"$\theta$ via $T$ only", size=th.SIZE_LABEL, color=self.color,
                       width=2.5).next_to(b1, DOWN, buff=0.12)
        t2 = kit.prose(r"no $\theta$", size=th.SIZE_LABEL, color=self.colors[1], width=1.4).next_to(
            b2, DOWN, buff=0.12)
        overlap = t1.get_right()[0] + 0.3 - t2.get_left()[0]
        if overlap > 0:
            t2.shift(RIGHT * overlap)
        eq = VGroup(f, b1, b2, t1, t2)
        head = kit.prose(r"$T$ is sufficient for $\theta$ if and only if the joint density or mass function "
                         r"can be written", size=th.SIZE_BODY, width=11.0)
        col = VGroup(head, eq).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Checking a conditional distribution from the definition is awkward. "
            "The factorisation theorem turns the check into algebra. "
            "T is sufficient for θ if and only if the joint density can be split into two factors. "
            "The first, g, may involve θ, but it sees the data only through T. "
            "The second, h, may involve the data in any way at all, but contains no θ. "
            "All the dependence on θ has to pass through T."
        ) as t:
            t.wait_until("The factorisation theorem")
            self.play(FadeIn(head), run_time=0.8)
            t.wait_until("T is sufficient")
            self.play(Write(f), run_time=1.4)
            t.wait_until("The first, g")
            self.play(GrowFromCenter(b1), FadeIn(t1), run_time=0.8)
            t.wait_until("The second, h")
            self.play(GrowFromCenter(b2), FadeIn(t2), run_time=0.8)

    def factor_table(self):
        self.slide("four-models", "Four models, four factorisations", book_section="s-the-factorisation-theorem")
        rows = [
            [r"Bernoulli$(p)$", r"$\sum_i X_i$", r"$p^{\sum x_i}(1-p)^{n-\sum x_i} \times 1$"],
            [r"Poisson$(\lambda)$", r"$\sum_i X_i$", r"$e^{-n\lambda}\lambda^{\sum x_i} \times \big(\prod_i x_i!\big)^{-1}$"],
            [r"Normal$(\mu,\sigma_0^2)$", r"$\sum_i X_i$", r"exponent: a term in $\sum x_i$ and $\mu$, times one in "
                                                         r"$\sum x_i^2$ alone"],
            [r"Uniform$(0,\theta)$", r"$\max_i X_i$", r"$\theta^{-n}\mathbf{1}\{\max_i x_i \le \theta\} \times "
                                                      r"\mathbf{1}\{\min_i x_i \ge 0\}$"],
        ]
        tab = kit.table(rows, header=["Model", "Sufficient $T$", r"$g(T,\theta) \times h(x)$"],
                        align=["l", "c", "l"], size=th.SIZE_SMALL, row_gap=0.34)
        note = kit.prose(r"$\sigma_0^2$ known in the normal row.", size=th.SIZE_LABEL, color=th.INK_4, width=None)
        col = VGroup(tab, note).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Four models show the pattern. "
            "For Bernoulli trials the probability depends on the data only through the number of successes, and h "
            "is 1. "
            "For a Poisson rate, the sum carries all the λ, and the factorials form h. "
            "For a normal mean with known variance, the exponent splits into a term in the sum and μ, times a "
            "term in the sum of squares alone. "
            "And for a uniform on zero to θ, the statistic is the maximum, not the sum."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            for i, cue in enumerate(["For Bernoulli", "For a Poisson", "For a normal", "And for a uniform"]):
                t.wait_until(cue)
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.7)
                if i == 2:
                    self.play(FadeIn(note), run_time=0.4)

    def uniform(self):
        self.slide("uniform", "The uniform: the maximum carries θ", book_section="s-the-factorisation-theorem")
        sa = [1.2, 3.1, 0.6, 2.7, 3.8]
        sb = [3.8, 0.4, 2.2, 1.9, 3.5]
        la = NumberLine(x_range=[0, 7, 1], length=6.2, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                        include_numbers=False)
        lb = la.copy()
        lines = VGroup(la, lb).arrange(DOWN, buff=0.9)
        nums = VGroup(*[kit.math_label(str(v), size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(lb.n2p(v), DOWN, 0.15)
                        for v in range(8)])
        ax = kit.axes([0, 7, 1], [0, 0.0016, 0.0005], width=5.0, height=3.2, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6], x_label=r"\theta")
        f = kit.formula(r"\prod_i f(x_i;\theta) = \theta^{-n}\,\mathbf{1}\{\max_i x_i \le \theta\}",
                        size=th.SIZE_MATH_SMALL)
        left = VGroup(VGroup(lines, nums), f).arrange(DOWN, buff=0.6)
        row = VGroup(left, ax).arrange(RIGHT, buff=0.7)
        self.place(row)
        da = VGroup(*[Dot(la.n2p(v), radius=0.08, color=self.color if v == 3.8 else th.INK_3) for v in sa])
        db = VGroup(*[Dot(lb.n2p(v), radius=0.08, color=self.color if v == 3.8 else th.INK_3) for v in sb])
        tag_a = kit.label("Sample A", size=th.SIZE_LABEL, color=th.INK_3).next_to(la, UP, buff=0.2).align_to(la, LEFT)
        tag_b = kit.label("Sample B", size=th.SIZE_LABEL, color=th.INK_3).next_to(lb, UP, buff=0.2).align_to(lb, LEFT)
        mx = kit.math_label(r"\max = 3.8", size=th.SIZE_LABEL, color=self.color).next_to(la.n2p(3.8), UP, buff=0.2)
        mx.align_to(la.n2p(3.8), LEFT).shift(RIGHT * 0.15)
        zero = Line(ax.c2p(0, 0), ax.c2p(3.8, 0), color=self.color, stroke_width=6)
        curve = ax.plot(lambda v: v ** -5, x_range=[3.8, 7, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        jump = DashedLine(ax.c2p(3.8, 0), ax.c2p(3.8, 3.8 ** -5), color=th.INK_4, stroke_width=th.STROKE_AXIS)
        with self.narrate(
            "The uniform row rewards a second look. "
            "The density is one over θ on zero to θ, and zero elsewhere. "
            "So the joint density is θ to the minus n exactly when every observation lies below θ, which happens "
            "exactly when the maximum does. "
            "Here are two samples with different values but the same maximum, 3.8. "
            "They give the same likelihood: zero until θ reaches 3.8, then θ to the minus n. "
            "All the dependence on θ sits where the indicator switches off, at the largest observation, which "
            "is why the maximum, and not the mean, is the statistic that matters."
        ) as t:
            t.wait_until("So the joint")
            self.play(Write(f), run_time=1.4)
            t.wait_until("Here are two")
            self.play(Create(lines), FadeIn(nums), FadeIn(tag_a), FadeIn(tag_b), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in da], lag_ratio=0.15),
                      LaggedStart(*[FadeIn(d, scale=0.5) for d in db], lag_ratio=0.15), run_time=1.2)
            self.play(FadeIn(mx), run_time=0.5)
            t.wait_until("They give the same")
            self.play(Create(ax), Create(zero), run_time=0.8)
            self.play(Create(jump), Create(curve), run_time=1.0)

    def minimal(self):
        self.slide("minimal", "Minimal sufficiency: reduce as far as you can", book_section="s-minimal-sufficiency")
        steps = [
            (r"(x_1,\ldots,x_n)", "always sufficient: take $h = 1$"),
            (r"\Big(\textstyle\sum_i x_i,\ \sum_i x_i^2\Big) \ \leftrightarrow\ (\bar x, s^2)",
             r"minimal for $(\mu, \sigma^2)$"),
            (r"\bar x", r"not sufficient once $\sigma^2$ is unknown"),
        ]
        boxes = VGroup()
        for i, (tex, sub) in enumerate(steps):
            m = kit.formula(tex, size=th.SIZE_MATH if i == 2 else th.SIZE_MATH_SMALL, color=th.BAD if i == 2 else th.INK)
            s = kit.prose(sub, size=th.SIZE_SMALL, color=th.BAD if i == 2 else th.INK_3, width=None)
            boxes.add(VGroup(m, s).arrange(DOWN, buff=0.15))
        arrows = VGroup()
        ladder = VGroup(boxes[0], boxes[1], boxes[2]).arrange(DOWN, buff=0.75)
        for a, b in zip(boxes[:-1], boxes[1:]):
            arrows.add(Arrow(a.get_bottom(), b.get_top(), buff=0.1, color=th.INK_4, stroke_width=3,
                             max_tip_length_to_length_ratio=0.25))
        cross = Cross(boxes[2][0], stroke_color=th.BAD, stroke_width=3, scale_factor=1.0)
        expo = kit.formula(r"-\frac{1}{2\sigma^2}\sum_i x_i^2 + \frac{\mu}{\sigma^2}\sum_i x_i - \frac{n\mu^2}{2\sigma^2}",
                           size=th.SIZE_MATH_SMALL - 2)
        expo_cap = kit.prose(r"The normal exponent needs both sums before $\theta = (\mu, \sigma^2)$ can be "
                             r"separated from a $\theta$-free rest.", size=th.SIZE_SMALL, color=th.INK_3, width=4.8)
        right = VGroup(expo, expo_cap).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(VGroup(ladder, arrows, cross), right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Sufficient statistics are never unique. "
            "The whole sample is always sufficient, because taking h equal to 1 satisfies the factorisation "
            "trivially. "
            "A minimal sufficient statistic is the most reduced one: a function of every other sufficient "
            "statistic, so nothing more can go without losing evidence. "
            "For the normal model with both parameters unknown, the exponent needs the sum and the sum of "
            "squares before θ can be separated out. "
            "So the pair, x̄ and s², is minimal sufficient. "
            "x̄ alone is not enough once the variance joins the unknowns."
        ) as t:
            t.wait_until("The whole sample")
            self.play(FadeIn(boxes[0]), run_time=0.8)
            t.wait_until("For the normal model")
            self.play(Write(expo), FadeIn(expo_cap), run_time=1.4)
            t.wait_until("So the pair")
            self.play(GrowArrow(arrows[0]), FadeIn(boxes[1]), run_time=0.9)
            t.wait_until("x̄ alone")
            self.play(GrowArrow(arrows[1]), FadeIn(boxes[2]), run_time=0.8)
            self.play(Create(cross), run_time=0.6)

    def rao_blackwell(self):
        self.slide("rao-blackwell", "Rao-Blackwell: condition to improve", book_section=(
            "s-rao-blackwell-sufficiency-produces-a-better-estimator"))
        body = VGroup(
            kit.prose(r"Let $W$ be unbiased for $\tau(\theta)$, $T$ sufficient for $\theta$, and "
                      r"$\varphi(T) = \mathbb{E}[W \mid T]$. Then $\varphi(T)$ is a statistic, it is unbiased for "
                      r"$\tau(\theta)$, and", size=th.SIZE_SMALL, width=11.0),
            kit.formula(r"\operatorname{Var}(\varphi(T)) \le \operatorname{Var}(W) \quad \text{for every } \theta",
                        size=th.SIZE_MATH_SMALL, color=self.color),
        ).arrange(DOWN, buff=0.35)
        box = kit.callout("theorem", body, self.tier, title="Theorem (Rao-Blackwell)", width=12.2)
        notes = kit.bullets(
            [
                r"\textbf{A statistic:} sufficiency makes the distribution behind $\mathbb{E}[W\mid T]$ free of "
                r"$\theta$.",
                r"\textbf{Unbiased:} $\mathbb{E}[\varphi(T)] = \mathbb{E}\big[\mathbb{E}[W\mid T]\big] = "
                r"\mathbb{E}[W] = \tau(\theta)$, by the tower property.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
        )
        col = VGroup(box, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Sufficiency is more than a description. It converts into a procedure for improving an estimator. "
            "Start with any unbiased estimator W, and condition it on a sufficient statistic T. "
            "The result, φ of T, is a genuine statistic: sufficiency makes the conditional distribution behind "
            "the expectation free of θ. "
            "It is unbiased, by the tower property. "
            "And its variance is never larger than W's, for any θ."
        ) as t:
            self.play(FadeIn(box.panel), FadeIn(box[1]), FadeIn(box.tag), run_time=0.6)
            t.wait_until("Start with any")
            self.play(FadeIn(body[0]), run_time=1.0)
            t.wait_until("The result")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("It is unbiased")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("And its variance")
            self.play(Write(body[1]), run_time=1.2)

    def total_variance(self):
        self.slide("total-variance", "The proof: total variance, read the right way",
                   book_section="s-rao-blackwell-sufficiency-produces-a-better-estimator")
        f = kit.formula(r"\operatorname{Var}(W)", r"=", r"\mathbb{E}[\operatorname{Var}(W\mid T)]", r"+",
                        r"\operatorname{Var}(\varphi(T))", size=th.SIZE_MATH_SMALL)
        f[2].set_color(self.colors[1])
        f[4].set_color(self.color)
        b = Brace(f[2], DOWN, color=self.colors[1])
        bt = kit.math_label(r"\ge 0", size=th.SIZE_LABEL, color=self.colors[1]).next_to(b, DOWN, buff=0.1)
        eq = VGroup(f, b, bt)
        w_total, w_in, w_phi = 0.24, 0.192, 0.048
        unit = 40.0
        whole = Rectangle(width=w_total * unit, height=0.55, fill_color=th.INK_4, fill_opacity=0.25, stroke_width=0)
        part1 = Rectangle(width=w_in * unit, height=0.55, fill_color=self.colors[1], fill_opacity=0.4, stroke_width=0)
        part2 = Rectangle(width=w_phi * unit, height=0.55, fill_color=self.color, fill_opacity=0.5, stroke_width=0)
        split = VGroup(part1, part2).arrange(RIGHT, buff=0)
        lw = kit.math_label(r"\operatorname{Var}(W) = 0.24", size=th.SIZE_LABEL, color=th.INK_2)
        l1 = kit.math_label(r"0.192", size=th.SIZE_LABEL, color=self.colors[1])
        l2 = kit.math_label(r"0.048", size=th.SIZE_LABEL, color=self.color)
        bars = VGroup(whole, split).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        lw.next_to(whole, RIGHT, buff=0.2)
        l1.move_to(part1)
        l2.next_to(part2, RIGHT, buff=0.2)
        cap = kit.prose(r"Bernoulli, $n = 5$, $p = 0.4$, $W = X_1$, $T = \sum_i X_i$.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None)
        pic = VGroup(cap, VGroup(bars, lw, l1, l2)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        concl = kit.prose(r"Equality only when $\operatorname{Var}(W \mid T) = 0$: $W$ was already a function of $T$.",
                          size=th.SIZE_SMALL, color=th.INK_3, width=11.0)
        col = VGroup(eq, pic, concl).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The variance inequality is the law of total variance, read the right way round. "
            "The variance of W splits into the expected conditional variance, plus the variance of φ of T. "
            "The first term is an average of variances, so it cannot be negative. "
            "Take five Bernoulli trials with p equal to 0.4, and W the first observation. "
            "Its variance, 0.24, splits into 0.192, plus 0.048 for the conditioned estimator. "
            "Conditioning throws away the first piece. "
            "The two variances are equal only when W was already a function of T."
        ) as t:
            t.wait_until("The variance of W splits")
            self.play(Write(f), run_time=1.6)
            t.wait_until("The first term")
            self.play(GrowFromCenter(b), FadeIn(bt), run_time=0.7)
            t.wait_until("Take five")
            self.play(FadeIn(cap), GrowFromEdge(whole, LEFT), FadeIn(lw), run_time=1.0)
            t.wait_until("Its variance")
            self.play(GrowFromEdge(part1, LEFT), FadeIn(l1), run_time=0.8)
            self.play(GrowFromEdge(part2, LEFT), FadeIn(l2), run_time=0.6)
            t.wait_until("The two variances")
            self.play(FadeIn(concl), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "Assumptions and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{A density or mass function you can write down.} Families with no common form need the "
                r"dominated case of the postgraduate tier.",
                r"\textbf{Sufficient is not the same as small.} The whole sample is sufficient; ask for "
                r"\textit{minimal} sufficiency.",
                r"\textbf{An unbiased starting point.} If none exists for $\tau(\theta)$, there is nothing to "
                r"condition.",
                r"\textbf{Conditioning cannot repair bias.} $\mathbb{E}[\varphi(T)] = \mathbb{E}[W]$, biased or not.",
                r"\textbf{The uniform breaks the adding-up habit.} $\theta$ enters through the support, so handle "
                r"the indicators directly.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five cautions. "
            "First, the factorisation theorem as stated needs a density or mass function you can write down. "
            "Second, sufficient does not mean small: the whole sample is always sufficient, so ask for minimal "
            "sufficiency if you want the smallest. "
            "Third, Rao-Blackwell needs an unbiased estimator to start from, and some functionals have none. "
            "Fourth, conditioning cannot repair bias: a biased estimator stays exactly as biased, with smaller "
            "variance. "
            "Fifth, in the uniform model θ enters through the support, so the indicator functions have to be "
            "handled directly."
        ) as t:
            for i, cue in enumerate(["First, the", "Second, sufficient", "Third, Rao", "Fourth, conditioning",
                                     "Fifth, in the"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_conditioning(self):
        self.slide("worked-conditioning", "Conditioning the first toss on the total", book_section="s-a-worked-example")
        grid = VGroup()
        for s in ARRANGEMENTS:
            grid.add(VGroup(*[coin(f, self.color if f == "H" else self.colors[1]) for f in s]).arrange(RIGHT, buff=0.08))
        grid.arrange_in_grid(rows=5, cols=2, buff=(0.6, 0.22))
        cap = kit.prose(r"The $10$ arrangements with $T = 3$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        left = VGroup(cap, grid).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        d = kit.Derivation(
            [
                r"W &= X_1, \quad \mathbb{E}[W] = p",
                r"P(X_1 = 1 \mid T = 3) &= \frac{6}{10} = \frac{3}{5}",
                r"P(X_1 = 1 \mid T = t) &= \frac{t}{5}",
                r"\varphi(T) &= \mathbb{E}[X_1 \mid T] = \frac{T}{5} = \bar X",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        row = VGroup(left, d).arrange(RIGHT, buff=0.55)
        firsts = VGroup(*[SurroundingRectangle(row_[0], color=th.WARN, buff=0.04, corner_radius=0.04)
                          for row_, s in zip(grid, ARRANGEMENTS) if s[0] == "H"])
        block = VGroup(row, firsts)
        self.place(block)
        with self.narrate(
            "Take five Bernoulli trials, and the crude estimator W equal to the first observation alone. "
            "It is unbiased, but it ignores four of the five tosses. "
            "Condition it on the total. "
            "Given three heads, here are the ten equally likely arrangements. "
            "The first toss is a head in six of them, so the conditional chance is three fifths. "
            "By symmetry, every position is equally likely to hold each of the t heads, so the chance is t over "
            "5 in general. "
            "Rao-Blackwellizing the first observation reproduces the sample mean."
        ) as t:
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Given three heads")
            self.play(FadeIn(cap), LaggedStart(*[FadeIn(r_) for r_ in grid], lag_ratio=0.1), run_time=1.4)
            t.wait_until("The first toss")
            self.play(LaggedStart(*[Create(b) for b in firsts], lag_ratio=0.12), run_time=1.0)
            self.play(d.show(1), run_time=0.8)
            t.wait_until("By symmetry")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("Rao-Blackwellizing")
            self.play(d.show(3), run_time=1.0)

    def worked_gain(self):
        self.slide("worked-gain", "Same centre, a fifth of the variance", book_section="s-a-worked-example")
        p = 0.4
        ax = kit.axes([-0.1, 1.1, 0.2], [0, 0.65, 0.1], width=7.0, height=3.6, show_y_axis=False,
                      x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0], decimals=1)
        w_bars = VGroup(*[
            kit.bars(ax, [v - 0.05, v + 0.05], [h], color=self.colors[1], fill_opacity=0.4)
            for v, h in [(0.0, 1 - p), (1.0, p)]
        ])
        pmf = stats.binom.pmf(np.arange(6), 5, p)
        x_bars = VGroup(*[
            kit.bars(ax, [k / 5 - 0.05, k / 5 + 0.05], [h], color=self.color, fill_opacity=0.45)
            for k, h in enumerate(pmf)
        ])
        centre = kit.vline(ax, p, 0.62, color=th.INK)
        ctag = kit.math_label(r"p = 0.4", size=th.SIZE_LABEL, color=th.INK).next_to(ax.c2p(p, 0.62), UP, buff=0.05)
        key = kit.legend([(r"W = X_1", self.colors[1]), (r"\varphi(T) = \bar X", self.color)])
        plot = VGroup(key, VGroup(ax, w_bars, x_bars, centre, ctag)).arrange(DOWN, buff=0.3, aligned_edge=RIGHT)
        side = VGroup(
            kit.formula(r"\operatorname{Var}(W) = p(1-p) = 0.24", size=th.SIZE_MATH_SMALL, color=self.colors[1]),
            kit.formula(r"\operatorname{Var}(\bar X) = \frac{p(1-p)}{n} = 0.048", size=th.SIZE_MATH_SMALL,
                        color=self.color),
            kit.prose(r"A factor of $5$, exactly $n$. Both still average to $p$.", size=th.SIZE_SMALL,
                      color=th.INK_2, width=4.6),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Take p equal to 0.4 to see the size of the gain. "
            "The first observation alone is either 0 or 1, with variance 0.4 times 0.6, which is 0.24. "
            "The sample mean spreads over six values, closer to the centre. "
            "Its variance is 0.24 over 5, which is 0.048. "
            "Conditioning on the sufficient statistic cut the variance by a factor of 5, exactly n, without "
            "touching the bias: both estimators still average to 0.4."
        ) as t:
            self.play(Create(ax), Create(centre), FadeIn(ctag), run_time=0.8)
            t.wait_until("The first observation")
            self.play(FadeIn(w_bars), FadeIn(key[0]), FadeIn(side[0]), run_time=1.0)
            t.wait_until("The sample mean")
            self.play(w_bars.animate.set_opacity(0.35), LaggedStart(*[GrowFromEdge(b, DOWN) for b in x_bars],
                                                                     lag_ratio=0.15), FadeIn(key[1]), run_time=1.4)
            t.wait_until("Its variance")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("Conditioning on")
            self.play(FadeIn(side[2]), run_time=0.8)
