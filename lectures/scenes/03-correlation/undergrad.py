"""Chapter 3, undergraduate tier: covariance, the bound on rho, and Fisher's z.

Teaches from content/chapters/03-correlation/undergrad.md. Numbers (checked
with numpy and scipy):

- Units: with sd(height) = 0.08 m, sd(weight) = 8 kg and rho = 0.6,
  Cov = 0.6 * 0.08 * 8 = 0.384 m kg; in centimetres it is 38.4 cm kg, and
  rho stays 0.6.
- The quadratic q(t) = E[(U + tV)^2] for standardised U, V is
  1 + 2 rho t + t^2; its lowest value is 1 - rho^2 at t = -rho (0.64 at
  rho = 0.6), and it touches zero only at rho = +1 or -1.
- Sampling r, n = 10, 20000 simulated samples each (seeds 3205 and 3206,
  population sd): rho = 0 gives sd(r) = 0.335; rho = 0.8 gives sd(r) = 0.149.
  The r-wobbles table rounds these to 0.33 and 0.15. After z = arctanh(r),
  sd(z) is 0.379 at rho = 0 and 0.374 at rho = 0.8, against
  1/sqrt(n - 3) = 1/sqrt(7) = 0.378.
- Attenuation: 0.6 / sqrt(2) = 0.424, shown as 0.42. The scatter is built
  from orthonormal standardised vectors x, w, e with y = 0.6x + 0.8w and
  x' = x + s e, so its sample r is exactly 0.6 / sqrt(1 + s^2).
- Worked example: r = 0.98748 (school data, n = 8); z = arctanh(r) =
  2.534; SE = 1/sqrt(5) = 0.447; z interval 1.657 to 3.410; back on the r
  scale 0.930 to 0.998 (the tier prints 0.93 and 1.00).
- The X, X^2 scatter uses mirrored x values, so its sample covariance is
  exactly 0.
"""

from manim import *

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken


# Spoken forms the kit's PRONUNCIATIONS table lacks. The kit is frozen, so
# this scene builds `say=` itself, sentence by sentence, from the kit's rules.
EXTRA_SAY = [("ρ", "rho"), ("Cauchy", "Koshee"), ("arctanh", "arc tanh")]


def voiced(text: str) -> str:
    out = []
    for sentence in split_sentences(text):
        for a, b in EXTRA_SAY:
            sentence = sentence.replace(a, b)
        v = spoken(sentence)
        out.append(v[:1].upper() + v[1:])
    return " ".join(out)

HOURS = [4, 6, 8, 5, 7, 9, 3, 6]
SCORES = [20, 28, 32, 22, 30, 35, 15, 26]


def orthonormal(seed: int, n: int, k: int):
    """k standardised, centred, mutually uncorrelated vectors of length n."""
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


def square_axes(side, lim):
    ax = kit.axes([-lim, lim, 1], [-lim, lim, 1], width=side, height=side)
    ax.x_axis.set_opacity(0)
    ax.y_axis.set_opacity(0)
    box = Square(side_length=side, color=th.RULE_STRONG, stroke_width=th.STROKE_HAIRLINE).move_to(ax)
    return ax, box


def sample_r(rho, n, reps, seed):
    r = kit.rng(seed)
    x = r.normal(size=(reps, n))
    w = r.normal(size=(reps, n))
    y = rho * x + np.sqrt(1 - rho**2) * w
    xc = x - x.mean(1, keepdims=True)
    yc = y - y.mean(1, keepdims=True)
    return (xc * yc).sum(1) / np.sqrt((xc**2).sum(1) * (yc**2).sum(1))


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in EXTRA_SAY):
            say = voiced(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Correlation, for random variables. How do you measure whether two things move together?"
            )
        )
        self.known()
        self.covariance()
        self.units()
        self.quadratic()
        self.bound()
        self.exactly_one()
        self.x_squared()
        self.r_wobbles()
        self.fisher_z()
        self.attenuation()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"$\rho = \operatorname{Cov}(X,Y)/(\sigma_X\sigma_Y)$ has no units.",
                r"Cauchy-Schwarz gives $|\rho| \le 1$; equality means $Y$ is affine in $X$.",
                r"Independence gives $\rho = 0$, but not the other way round.",
                r"Fisher's $z$ gives $r$ an interval; measurement error shrinks $\rho$.",
            ],
            narration=(
                "Here is what to keep. Correlation is covariance divided by both standard deviations, so it has "
                "no units. "
                "A quadratic that never goes negative gives the Cauchy-Schwarz inequality, and with it, the bound "
                "on ρ. Equality means Y is an exact linear function of X. "
                "Independence forces ρ to be zero, but zero correlation does not force independence. "
                "Fisher's z turns a sample r into an interval, and measurement error always shrinks correlation "
                "towards zero. "
                "The next chapter turns a correlation into a line for prediction."
            ),
            stepping_up=(
                r"The postgraduate lecture reads covariance as an inner product, so $\rho$ is the cosine of an "
                r"angle, and meets measures that catch what $\rho$ misses."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def known(self):
        self.slide("known", "From a table to random variables", book_section="s-what-you-already-know")
        before = kit.callout(
            "note",
            r"School tier: $r$ is a ratio of sums from a table, and it lands in $[-1, 1]$. Neither claim was "
            r"shown.",
            self.tier,
            title="Asserted so far",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        head = kit.label("What this lecture uses", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        facts = kit.bullets(
            [
                r"Linearity: $\mathbb{E}[aX + bY] = a\,\mathbb{E}[X] + b\,\mathbb{E}[Y]$.",
                r"$\operatorname{Var}(X) = \mathbb{E}[(X - \mu_X)^2]$ and $\operatorname{Var}(aX + b) = "
                r"a^2 \operatorname{Var}(X)$.",
                r"If $X$ and $Y$ are independent, $\mathbb{E}[XY] = \mathbb{E}[X]\,\mathbb{E}[Y]$.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
            marker_color=self.color,
        )
        col = VGroup(before, VGroup(head, facts).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The school lecture gave r as a ratio of sums from a table, and said it lands between minus 1 and 1. "
            "Neither claim was shown, and a fixed table of numbers cannot show them. "
            "This lecture treats X and Y as random variables with a joint distribution, so correlation becomes "
            "something you can derive properties for. "
            "Three facts carry it: expectation is linear, variance is an expected squared deviation, "
            "and for independent variables the expectation of a product is the product of expectations."
        ) as t:
            self.play(FadeIn(before, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Three facts")
            self.play(FadeIn(head), run_time=0.4)
            for row in facts:
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def covariance(self):
        self.slide("covariance", "Covariance: the same side of the mean",
                   book_section="s-covariance-and-the-correlation-coefficient")
        x, w = orthonormal(3201, 50, 2)
        y = with_r(x, w, 0.6)
        ax, box = square_axes(4.8, 3.2)
        vx = DashedLine(ax.c2p(0, -3.2), ax.c2p(0, 3.2), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        hy = DashedLine(ax.c2p(-3.2, 0), ax.c2p(3.2, 0), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        lx = kit.math_label(r"\mu_X", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, -3.2), DOWN, 0.12)
        ly = kit.math_label(r"\mu_Y", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(-3.2, 0), LEFT, 0.12)
        cols = [self.color if a * b > 0 else th.BAD for a, b in zip(x, y)]
        dots = VGroup(*[Dot(ax.c2p(a, b), radius=0.055, color=c, stroke_width=0) for a, b, c in zip(x, y, cols)])
        plot = VGroup(ax, box, vx, hy, lx, ly, dots)
        f = kit.formula(r"\operatorname{Cov}(X,Y) = \mathbb{E}\big[(X-\mu_X)(Y-\mu_Y)\big]",
                        size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"= \mathbb{E}[XY] - \mu_X\mu_Y", size=th.SIZE_MATH_SMALL)
        notes = kit.bullets(
            [
                r"Positive when $X$ and $Y$ tend to sit on the same side of their means.",
                r"Negative when they tend to sit on opposite sides.",
            ],
            size=th.SIZE_SMALL,
            width=6.6,
        )
        right = VGroup(f, f2, notes).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        f2.shift(RIGHT * 1.2)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The covariance of X and Y is the expected product of their deviations from their means. "
            "Expanding the product gives a second form: the expectation of X Y, minus the product of the means. "
            "When X and Y tend to sit on the same side of their means together, the products are mostly positive, "
            "and so is the covariance. "
            "When they tend to sit on opposite sides, it is negative."
        ) as t:
            self.play(Create(box), Create(vx), Create(hy), FadeIn(lx), FadeIn(ly), Write(f), run_time=1.4)
            t.wait_until("Expanding the product")
            self.play(Write(f2), run_time=1.0)
            t.wait_until("When X and Y tend")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.02),
                      FadeIn(notes[0], shift=RIGHT * 0.15), run_time=1.6)
            t.wait_until("When they tend")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)

    def units(self):
        self.slide("units", "Covariance has units; correlation does not",
                   book_section="s-covariance-and-the-correlation-coefficient")
        x, w = orthonormal(3202, 40, 2)
        y = with_r(x, w, 0.6)
        ax = kit.axes([-3, 3, 1], [-3, 3, 1], width=5.2, height=3.8)
        ax.y_axis.set_opacity(0)
        pts = kit.scatter(ax, x, y, color=self.color, radius=0.055, opacity=0.85)
        m_ticks = VGroup(*[kit.math_label(f"{1.6 + 0.08 * k:.2f}", size=th.SIZE_LABEL - 2, color=th.INK_3)
                           .next_to(ax.c2p(k, -3), DOWN, buff=0.16) for k in (-2, 0, 2)])
        cm_ticks = VGroup(*[kit.math_label(f"{160 + 8 * k:d}", size=th.SIZE_LABEL - 2, color=th.INK_3)
                            .move_to(m_ticks[i]) for i, k in enumerate((-2, 0, 2))])
        m_unit = kit.label("height (m)", size=th.SIZE_LABEL, color=th.INK_3)
        m_unit.next_to(m_ticks, DOWN, buff=0.18).align_to(ax, RIGHT)
        cm_unit = kit.label("height (cm)", size=th.SIZE_LABEL, color=th.INK_3).move_to(m_unit).align_to(ax, RIGHT)
        y_unit = kit.label("weight (kg)", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, UP, buff=0.1).align_to(
            ax, LEFT)
        plot = VGroup(ax, pts, m_ticks, m_unit, y_unit)
        rows = [[r"$\operatorname{Cov}(X,Y)$", r"$0.384$", r"$38.4$"], [r"$\rho$", r"$0.6$", r"$0.6$"]]
        tab = kit.table(rows, header=["", "metres", "centimetres"], align=["l", "r", "r"])
        rho_f = kit.formula(r"\rho = \operatorname{Corr}(X,Y) = \frac{\operatorname{Cov}(X,Y)}{\sigma_X\,\sigma_Y}",
                            size=th.SIZE_MATH_SMALL)
        inv = kit.prose(r"Rescaling by a positive constant, or shifting by any constant, leaves $\rho$ unchanged.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=6.0)
        setup = kit.prose(r"$\sigma_X = 0.08$ m, $\sigma_Y = 8$ kg, $\rho = 0.6$", size=th.SIZE_SMALL,
                          color=th.INK_3, width=None)
        right = VGroup(setup, tab, rho_f, inv).arrange(DOWN, buff=0.42, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        cm_ticks.move_to(m_ticks)
        cm_unit.move_to(m_unit).align_to(m_unit, RIGHT)
        with self.narrate(
            "The size of a covariance depends on the units of both variables. "
            "Take height and weight, with height's standard deviation 0.08 metres, weight's 8 kilograms, "
            "and a correlation of 0.6. "
            "In metres, the covariance is 0.384. "
            "Measure the same heights in centimetres. The picture does not change at all, "
            "but the covariance is multiplied by 100, to 38.4. "
            "Dividing by both standard deviations removes that defect. "
            "The result is the correlation coefficient ρ, and it is 0.6 in any units."
        ) as t:
            self.play(Create(ax), FadeIn(m_ticks), FadeIn(m_unit), FadeIn(y_unit), FadeIn(setup), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.02), run_time=1.2)
            t.wait_until("In metres")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0][:2])), FadeIn(VGroup(*tab.cells[1][:2])),
                      run_time=0.8)
            t.wait_until("Measure the same")
            self.play(ReplacementTransform(m_ticks, cm_ticks), ReplacementTransform(m_unit, cm_unit), run_time=1.2)
            t.wait_until("but the covariance")
            self.play(FadeIn(tab.cells[0][2]), FadeIn(tab.cells[1][2]), run_time=0.8)
            t.wait_until("Dividing by both")
            self.play(Write(rho_f), run_time=1.2)
            t.wait_until("The result is")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(inv), run_time=0.8)

    def quadratic(self):
        self.slide("quadratic", "A quadratic that never goes negative",
                   book_section="s-why-correlation-cannot-exceed-1-in-size")
        d = kit.Derivation(
            [
                r"0 \le \mathbb{E}[(U + tV)^2] &= \mathbb{E}[U^2] + 2t\,\mathbb{E}[UV] + t^2\,\mathbb{E}[V^2]",
                r"4\big(\mathbb{E}[UV]\big)^2 - 4\,\mathbb{E}[U^2]\,\mathbb{E}[V^2] &\le 0",
                r"\big(\mathbb{E}[UV]\big)^2 &\le \mathbb{E}[U^2]\,\mathbb{E}[V^2]",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        tags = VGroup(
            kit.prose("for every real $t$", size=th.SIZE_LABEL, color=self.color, width=None),
            kit.prose("at most one real root: discriminant $\\le 0$", size=th.SIZE_LABEL, color=self.color,
                      width=None),
            kit.prose("Cauchy-Schwarz", size=th.SIZE_LABEL, color=self.color, width=None),
        )
        ax = kit.axes([-2.5, 1.5, 0.5], [0, 3, 1], width=5.0, height=2.6, x_numbers=[-2, -1, 0, 1],
                      x_label="t")
        q = ax.plot(lambda v: 1 + 1.2 * v + v**2, x_range=[-2.5, 1.2], color=self.color,
                    stroke_width=th.STROKE_CURVE)
        low = Dot(ax.c2p(-0.6, 0.64), radius=0.07, color=self.color)
        low_tag = kit.prose(r"stays above $0$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        low_tag.next_to(low, DOWN, buff=0.2)
        plot = VGroup(ax, q, low, low_tag)
        cap = kit.prose(r"Example: standardised $U, V$ with $\mathbb{E}[UV] = 0.6$ give $1 + 1.2t + t^2$.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=5.2)
        low_row = VGroup(plot, cap).arrange(RIGHT, buff=0.6)
        col = VGroup(d, low_row).arrange(DOWN, buff=0.55)
        self.place(col)
        for tag, line in zip(tags, d.lines):
            tag.next_to(line, DOWN, buff=0.06).align_to(line, RIGHT)
        tags[0].next_to(d.lines[0], UP, buff=0.08).align_to(d.lines[0], RIGHT)
        tags[1].next_to(d.lines[1], RIGHT, buff=0.4)
        tags[2].next_to(d.lines[2], RIGHT, buff=0.4)
        with self.narrate(
            "Here is why correlation cannot exceed 1 in size. "
            "Take any two random variables U and V with finite variance, and any real number t. "
            "The expected square of U plus t V can never be negative, and expanding it gives a quadratic in t. "
            "A quadratic that never goes negative cannot cross the axis, so it has at most one real root. "
            "Its discriminant is at most zero. "
            "Rearranged, that is the Cauchy-Schwarz inequality: the squared expectation of U V is at most the "
            "product of the expected squares."
        ) as t:
            t.wait_until("The expected square")
            self.play(d.show(0), FadeIn(tags[0]), run_time=1.2)
            self.play(Create(ax), Create(q), FadeIn(cap), run_time=1.2)
            t.wait_until("A quadratic that never")
            self.play(FadeIn(low, scale=0.5), FadeIn(low_tag), run_time=0.7)
            t.wait_until("Its discriminant")
            self.play(d.show(1), FadeIn(tags[1]), run_time=1.0)
            t.wait_until("Rearranged")
            self.play(d.show(2), FadeIn(tags[2]), run_time=1.0)

    def bound(self):
        self.slide("bound", "From Cauchy-Schwarz to the bound on ρ",
                   book_section="s-why-correlation-cannot-exceed-1-in-size")
        sub = kit.formula(r"U = X - \mu_X, \qquad V = Y - \mu_Y", size=th.SIZE_MATH_SMALL, color=self.color)
        d = kit.Derivation(
            [
                r"\big(\mathbb{E}[UV]\big)^2 &\le \mathbb{E}[U^2]\,\mathbb{E}[V^2]",
                r"\operatorname{Cov}(X,Y)^2 &\le \operatorname{Var}(X)\operatorname{Var}(Y)",
                r"\rho^2 &\le 1",
                r"-1 \le \rho &\le 1",
            ],
            size=th.SIZE_MATH,
            buff=0.38,
        )
        note = kit.prose(r"The school tier asserted this range for $r$. Here it is a theorem about any two "
                         r"variables with finite variance.", size=th.SIZE_SMALL, color=th.INK_3, width=11.0)
        col = VGroup(sub, d, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Now choose U and V to be the deviations of X and Y from their means. "
            "The left side becomes the squared covariance. The right side becomes the product of the variances. "
            "Divide through by both variances, and the square of ρ is at most 1. "
            "So ρ lies between minus 1 and 1, for any two variables with finite variance."
        ) as t:
            self.play(Write(sub), d.show(0), run_time=1.2)
            t.wait_until("The left side")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Divide through")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("So ρ lies")
            self.play(d.show(3), FadeIn(note), run_time=1.0)

    def exactly_one(self):
        self.slide("exactly-one", "When the bound is reached: a perfect line",
                   book_section="s-when-correlation-is-exactly-pm-1")
        x, w = orthonormal(3203, 50, 2)
        rho = ValueTracker(0.6)
        ax, box = square_axes(4.4, 3.4)
        qa = kit.axes([-2.2, 2.2, 1], [0, 4, 1], width=4.6, height=3.0, x_numbers=[-2, -1, 0, 1, 2], x_label="t")
        qtitle = kit.math_label(r"\mathbb{E}[(U + tV)^2] = 1 + 2\rho t + t^2", size=th.SIZE_LABEL, color=th.INK_3)
        qplot = VGroup(qtitle, qa).arrange(DOWN, buff=0.25)
        eq = kit.formula(r"|\rho| = 1 \iff Y - \mu_Y = c\,(X - \mu_X) \text{ with probability } 1",
                         size=th.SIZE_MATH_SMALL)
        signs = kit.prose(r"$c > 0$ when $\rho = 1$, \quad $c < 0$ when $\rho = -1$", size=th.SIZE_SMALL,
                          color=th.INK_3, width=None)
        top = VGroup(VGroup(ax, box), qplot).arrange(RIGHT, buff=0.9)
        col = VGroup(top, eq, signs).arrange(DOWN, buff=0.4)
        self.place(col)
        rho_pos = ax.c2p(-2.2, 2.9)

        def cloud():
            return kit.scatter(ax, x, with_r(x, w, rho.get_value()), color=self.color, radius=0.05, opacity=0.85)

        def parab():
            v = rho.get_value()
            # Plot only where the parabola stays inside the axes (top is 4),
            # so the curve is never clipped flat.
            root = np.sqrt(v * v + 3)
            lo = max(-2.2, -v - root)
            hi = min(2.2, -v + root)
            return qa.plot(lambda s: 1 + 2 * v * s + s * s, x_range=[lo, hi, 0.02], color=self.color,
                           stroke_width=th.STROKE_CURVE)

        def low():
            v = rho.get_value()
            return Dot(qa.c2p(-v, 1 - v * v), radius=0.07, color=th.BAD if abs(v) > 0.995 else self.color)

        def rlab():
            return kit.math_label(rf"\rho = {rho.get_value():.2f}", size=th.SIZE_LABEL + 2,
                                  color=self.color).move_to(rho_pos)

        live = [always_redraw(f) for f in (cloud, parab, low, rlab)]
        with self.narrate(
            "When is the bound reached? "
            "For standardised variables the quadratic is 1 plus 2 ρ t plus t squared. "
            "As ρ grows towards 1, its lowest point sinks. "
            "At ρ equal to 1 it touches zero, at a repeated root t nought. "
            "Then U plus t nought V is zero with probability 1, and every point sits on one line. "
            "So a correlation of size 1 means Y minus its mean is a constant multiple of X minus its mean: "
            "Y is an affine function of X. "
            "The constant is positive for ρ equal to 1, and negative for minus 1. "
            "A correlation of exactly 1 is not a strong linear relationship. It is a perfect one."
        ) as t:
            self.play(Create(box), Create(qa), FadeIn(qtitle), *[FadeIn(m) for m in live], run_time=1.2)
            t.wait_until("As ρ grows")
            self.play(rho.animate.set_value(0.9), run_time=2.0)
            t.wait_until("At ρ equal to 1 it")
            self.play(rho.animate.set_value(1.0), run_time=1.6)
            t.wait_until("So a correlation")
            self.play(Write(eq), run_time=1.4)
            t.wait_until("The constant is")
            self.play(rho.animate.set_value(-1.0), run_time=3.0)
            self.play(FadeIn(signs), run_time=0.6)

    def x_squared(self):
        self.slide("x-squared", "Zero correlation, total dependence",
                   book_section="s-independence-dependence-and-what-correlation-misses")
        r = kit.rng(3204)
        half = np.abs(r.normal(size=22))
        half = half[half < 2.2]
        xs = np.concatenate([-half, half])
        ys = xs**2
        assert abs(np.cov(xs, ys)[0, 1]) < 1e-12
        ax = kit.axes([-2.4, 2.4, 1], [0, 5, 1], width=5.6, height=4.0, x_numbers=[-2, -1, 0, 1, 2], x_label="x")
        pts = kit.scatter(ax, xs, ys, color=self.color, radius=0.065, opacity=0.9)
        curve = ax.plot(lambda v: v * v, x_range=[-2.2, 2.2], color=th.INK_4, stroke_width=2.5)
        k = int(np.argmax(half))
        a = half[k]
        pa = Dot(ax.c2p(a, a * a), radius=0.1, color=th.WARN)
        pb = Dot(ax.c2p(-a, a * a), radius=0.1, color=th.WARN)
        pair = DashedLine(pb.get_center(), pa.get_center(), color=th.WARN, stroke_width=th.STROKE_AXIS)
        pair_tag = kit.math_label(r"x \cdot x^2 \text{ and } (-x)(-x)^2 \text{ cancel}", size=th.SIZE_LABEL,
                                  color=th.WARN).next_to(pair, UP, buff=0.15)
        plot = VGroup(ax, curve, pts, pa, pb, pair, pair_tag)
        setup = kit.prose(r"$X \sim N(0,1)$ and $Y = X^2$.", size=th.SIZE_BODY, width=None)
        d = kit.Derivation(
            [
                r"\operatorname{Cov}(X,Y) &= \mathbb{E}[X \cdot X^2] - \mathbb{E}[X]\,\mathbb{E}[X^2]",
                r"&= \mathbb{E}[X^3] - 0",
                r"&= 0",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        why = kit.prose(r"The density is symmetric about $0$, so every odd moment is $0$. Yet $Y$ is a "
                        r"function of $X$.", size=th.SIZE_SMALL, color=th.INK_3, width=5.8)
        right = VGroup(setup, d, why).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "If X and Y are independent, the expectation of the product factors, so the covariance and ρ are zero. "
            "The converse fails, and here is the standard counterexample. "
            "Let X be standard normal, and let Y be X squared. "
            "The covariance is the expectation of X cubed, minus the mean of X times the mean of Y. "
            "The normal density is symmetric about zero, so every odd moment vanishes. "
            "A point at x and its mirror at minus x cancel. "
            "So ρ is zero, and yet Y is a deterministic function of X: the strongest dependence there is. "
            "Correlation sees only the linear part, and this relationship is entirely curved."
        ) as t:
            t.wait_until("Let X be")
            self.play(Create(ax), FadeIn(setup), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.03), Create(curve),
                      run_time=1.4)
            t.wait_until("The covariance is")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The normal density")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("A point at x")
            self.play(FadeIn(pa, scale=0.5), FadeIn(pb, scale=0.5), Create(pair), FadeIn(pair_tag), run_time=1.0)
            t.wait_until("So ρ is zero")
            self.play(d.show(2), FadeIn(why), run_time=1.0)

    def r_wobbles(self):
        self.slide("r-wobbles", "The sample r is a random variable",
                   book_section="s-the-sample-correlation-coefficient-and-fisher-s-z")
        n = 10
        r0 = sample_r(0.0, n, 20000, 3205)
        r8 = sample_r(0.8, n, 20000, 3206)
        edges = np.arange(-1, 1.0001, 0.05)
        h0 = np.histogram(r0, bins=edges)[0] / (len(r0) * 0.05)
        h8 = np.histogram(r8, bins=edges)[0] / (len(r8) * 0.05)
        top = float(np.ceil(max(h0.max(), h8.max())))
        ax = kit.axes([-1, 1, 0.25], [0, top, 1], width=8.4, height=3.8, show_y_axis=False,
                      x_numbers=[-1, -0.5, 0, 0.5, 1], decimals=1, x_label="r")
        b0 = kit.bars(ax, edges, h0, color=self.colors[1], fill_opacity=0.3)
        b8 = kit.bars(ax, edges, h8, color=self.color, fill_opacity=0.3)
        m0 = kit.vline(ax, 0, top * 0.8, color=self.colors[1])
        m8 = kit.vline(ax, 0.8, top * 0.95, color=self.color)
        l0 = kit.math_label(r"\rho = 0", size=th.SIZE_LABEL, color=self.colors[1]).next_to(m0, UP, buff=0.08)
        l8 = kit.math_label(r"\rho = 0.8", size=th.SIZE_LABEL, color=self.color).next_to(m8, UP, buff=0.08)
        plot = VGroup(ax, b0, b8, m0, m8, l0, l8)
        rows = [[r"$\rho = 0$", "$0.33$", "symmetric"], [r"$\rho = 0.8$", "$0.15$", "long left tail"]]
        tab = kit.table(rows, header=["", r"sd of $r$", "shape"], align=["l", "r", "l"], size=th.SIZE_SMALL)
        cap = kit.prose(r"$20{,}000$ bivariate normal samples of $n = 10$ for each $\rho$.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=3.9)
        side = VGroup(tab, cap).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Given a sample, the sample correlation r estimates ρ. But r is itself a random variable. "
            "Here are twenty thousand samples of size 10 from a bivariate normal with ρ equal to zero. "
            "The values of r spread widely, and symmetrically, around zero. "
            "Now the same with ρ equal to 0.8. "
            "The spread shrinks, and the shape is skewed, with a long tail to the left. "
            "Both the spread and the shape depend on the unknown ρ, which makes a direct interval for ρ "
            "hard to build."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Here are twenty")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in b0], lag_ratio=0.02), Create(m0), FadeIn(l0),
                      run_time=1.6)
            t.wait_until("The values of r")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      FadeIn(cap), run_time=0.8)
            t.wait_until("Now the same")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in b8], lag_ratio=0.02), Create(m8), FadeIn(l8),
                      run_time=1.6)
            t.wait_until("The spread shrinks")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)

    def fisher_z(self):
        self.slide("fisher-z", "Fisher's z steadies the spread",
                   book_section="s-the-sample-correlation-coefficient-and-fisher-s-z")
        n = 10
        z0 = np.arctanh(sample_r(0.0, n, 20000, 3205))
        z8 = np.arctanh(sample_r(0.8, n, 20000, 3206))
        edges = np.arange(-1.6, 2.8001, 0.1)
        h0 = np.histogram(z0, bins=edges)[0] / (len(z0) * 0.1)
        h8 = np.histogram(z8, bins=edges)[0] / (len(z8) * 0.1)
        se = 1 / np.sqrt(n - 3)
        ax = kit.axes([-1.6, 2.8, 0.4], [0, 1.2, 0.4], width=8.2, height=3.2, show_y_axis=False,
                      x_numbers=[-1, 0, 1, 2], x_label="z")
        b0 = kit.bars(ax, edges, h0, color=self.colors[1], fill_opacity=0.28)
        b8 = kit.bars(ax, edges, h8, color=self.color, fill_opacity=0.28)
        c0 = kit.density(ax, lambda v: stats_norm_pdf(v, 0.0, se), x_range=[-1.6, 1.6], color=self.colors[1],
                         fill_opacity=0)
        c8 = kit.density(ax, lambda v: stats_norm_pdf(v, np.arctanh(0.8), se), x_range=[-0.2, 2.8],
                         color=self.color, fill_opacity=0)
        plot = VGroup(ax, b0, b8, c0, c8)
        f = kit.formula(r"z = \operatorname{arctanh}(r) = \tfrac12 \ln\!\left(\frac{1+r}{1-r}\right)",
                        size=th.SIZE_MATH_SMALL)
        approx = kit.formula(r"z \approx N\!\left(\operatorname{arctanh}(\rho),\ \tfrac{1}{n-3}\right)",
                             size=th.SIZE_MATH_SMALL, color=self.color)
        sds = kit.prose(
            r"Simulated sd of $z$: $0.379$ at $\rho=0$, \ $0.374$ at $\rho=0.8$. \ $1/\sqrt{7}=0.378$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.2,
        )
        top = VGroup(f, approx).arrange(RIGHT, buff=0.8)
        col = VGroup(top, plot, sds).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Fisher's z transformation removes both problems at once. "
            "Take the inverse hyperbolic tangent of r: a half the log of one plus r over one minus r. "
            "Apply it to the same simulated values. "
            "Both histograms become close to normal, and they now have the same width. "
            "For data close to bivariate normal, z is approximately normal, centred near the inverse tanh of ρ, "
            "with variance 1 over n minus 3, which no longer depends on ρ. "
            "With n equal to 10, that standard deviation is about 0.378, and the simulations agree."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("Apply it")
            self.play(Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in b0], lag_ratio=0.02),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in b8], lag_ratio=0.02), run_time=1.8)
            t.wait_until("For data close")
            self.play(Write(approx), Create(c0.curve), Create(c8.curve), run_time=1.4)
            t.wait_until("With n equal")
            self.play(FadeIn(sds), run_time=0.7)

    def attenuation(self):
        self.slide("attenuation", "Measurement error shrinks correlation",
                   book_section="s-attenuation-from-measurement-error")
        x, w, e = orthonormal(3207, 50, 3)
        y = 0.6 * x + 0.8 * w
        s = ValueTracker(0.0)
        lim = 4.6
        assert np.abs(x + e).max() < lim and np.abs(y).max() < 3.2
        ax = kit.axes([-lim, lim, 1], [-3.2, 3.2, 1], width=6.0, height=4.2)
        ax.x_axis.set_opacity(0)
        ax.y_axis.set_opacity(0)
        box = Rectangle(width=6.0, height=4.2, color=th.RULE_STRONG, stroke_width=th.STROKE_HAIRLINE).move_to(ax)
        xl = kit.math_label(r"X' = X + e", size=th.SIZE_LABEL, color=th.INK_3).next_to(box, DOWN, buff=0.12)
        yl = kit.math_label(r"Y", size=th.SIZE_LABEL, color=th.INK_3).next_to(box, LEFT, buff=0.12)
        d = kit.Derivation(
            [
                r"\operatorname{Cov}(X', Y) &= \operatorname{Cov}(X, Y)",
                r"\operatorname{Var}(X') &= \sigma_X^2 + \sigma_e^2",
                r"\rho_{X'Y} &= \rho_{XY}\cdot\frac{\sigma_X}{\sqrt{\sigma_X^2 + \sigma_e^2}}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        ex = kit.prose(r"$\sigma_e^2 = \sigma_X^2$: \ $0.6/\sqrt{2} \approx 0.42$", size=th.SIZE_SMALL,
                       color=self.color, width=None)
        right = VGroup(d, ex).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, box, xl, yl), right).arrange(RIGHT, buff=0.6)
        self.place(row)
        r_pos = ax.c2p(-lim + 1.2, 2.6)

        def cloud():
            return kit.scatter(ax, x + s.get_value() * e, y, color=self.color, radius=0.055, opacity=0.85)

        def readout():
            v = 0.6 / np.sqrt(1 + s.get_value() ** 2)
            return kit.math_label(rf"r = {v:.2f}", size=th.SIZE_BODY, color=self.color).move_to(r_pos)

        live = [always_redraw(cloud), always_redraw(readout)]
        with self.narrate(
            "Suppose you want the correlation between Y and a true quantity X, but you can only measure X plus an "
            "error e, independent of both. "
            "Because e is independent of Y, the covariance is unchanged. "
            "Because e is independent of X, the variance grows by the error's variance. "
            "So the observed correlation is the true one times a factor below 1. "
            "Watch the error grow. The points spread sideways, and r falls. "
            "When the error variance equals the variance of X, a true 0.6 is seen as about 0.42. "
            "Measurement error always shrinks correlation towards zero. This is called attenuation."
        ) as t:
            self.play(Create(box), FadeIn(xl), FadeIn(yl), *[FadeIn(m) for m in live], run_time=1.0)
            t.wait_until("Because e is independent of Y")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Because e is independent of X")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("So the observed")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Watch the error")
            self.play(s.animate.set_value(1.0), run_time=3.5)
            t.wait_until("When the error variance")
            self.play(FadeIn(ex), run_time=0.7)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Finite variance.} For Cauchy data, $\operatorname{Cov}$ and $\rho$ do not exist, and "
                r"$r$ never settles.",
                r"\textbf{Linearity is all it sees.} $\rho = 0$ never rules out a strong curve.",
                r"\textbf{Fisher's $z$ needs near-normal data.} Otherwise, or for small $n$, its interval "
                r"miscovers.",
                r"\textbf{Attenuation assumes independent error.} Otherwise $r$ can move either way.",
                r"\textbf{$r$ is random.} With small $n$ it can sit far from $\rho$.",
            ],
            size=th.SIZE_SMALL,
            width=12.3,
            buff=0.34,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five assumptions carry this lecture. "
            "First, finite variance. For a heavy-tailed distribution such as the Cauchy, covariance and ρ do not "
            "exist, and a sample r swings from one sample to the next. "
            "Second, correlation captures only the linear part, so ρ equal to zero never rules out a curve. "
            "Third, Fisher's z needs data close to bivariate normal. Otherwise, or with small n, the interval can "
            "miss ρ more often than it claims. "
            "Fourth, attenuation assumes the measurement error is independent. If not, r can move either way. "
            "And fifth, r is a random variable. With small n it can sit far from ρ."
        ) as t:
            for row, cue in zip(items, ["First, finite", "Second, correlation", "Third, Fisher", "Fourth, attenuation",
                                        "And fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "How precise is r = 0.987 with eight students?",
                   book_section="s-a-worked-example")
        r = float(np.corrcoef(HOURS, SCORES)[0, 1])
        z = np.arctanh(r)
        se = 1 / np.sqrt(8 - 3)
        zlo, zhi = z - 1.96 * se, z + 1.96 * se
        d = kit.Derivation(
            [
                r"z &= \operatorname{arctanh}(0.987) \approx 2.53",
                r"\operatorname{SE} &= 1/\sqrt{8 - 3} \approx 0.447",
                r"z \pm 1.96\,\operatorname{SE} &\approx (1.66,\ 3.41)",
                r"\tanh \Rightarrow \rho &\in (0.93,\ 0.998)",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.38,
        )
        ax = kit.axes([1, 4, 0.5], [0.85, 1.0, 0.05], width=5.6, height=4.0)
        ylabs = VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL - 2, color=th.INK_3)
                         .next_to(ax.c2p(1, v), LEFT, buff=0.14) for v in (0.85, 0.9, 0.95, 1.0)])
        xlabs = VGroup(*[kit.math_label(f"{v}", size=th.SIZE_LABEL - 2, color=th.INK_3)
                         .next_to(ax.c2p(v, 0.85), DOWN, buff=0.16) for v in (1, 2, 3, 4)])
        zt = kit.math_label("z", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(4, 0.85), RIGHT, buff=0.2)
        rt = kit.math_label("r", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(1, 1.0), UP, buff=0.15)
        curve = ax.plot(lambda v: np.tanh(v), x_range=[np.arctanh(0.85), 4], color=th.INK_3, stroke_width=3)
        plot = VGroup(ax, ylabs, xlabs, zt, rt, curve)
        cap = kit.prose(r"Symmetric on the $z$ scale, lopsided on the $r$ scale.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None)
        read = kit.prose(r"At $n = 8$ the data fix the direction and rough size, not the value.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=5.6)
        left = VGroup(d, read).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        right = VGroup(plot, cap).arrange(DOWN, buff=0.3)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        # Build the guides after placing, from the placed axes.
        zband = Line(ax.c2p(zlo, 0.85), ax.c2p(zhi, 0.85), color=self.color, stroke_width=10)
        rband = Line(ax.c2p(1, np.tanh(zlo)), ax.c2p(1, np.tanh(zhi)), color=self.color, stroke_width=10)
        guides = VGroup(*[
            VGroup(DashedLine(ax.c2p(v, 0.85), ax.c2p(v, np.tanh(v)), color=self.color, stroke_width=2),
                   DashedLine(ax.c2p(v, np.tanh(v)), ax.c2p(1, np.tanh(v)), color=self.color, stroke_width=2))
            for v in (zlo, zhi)
        ])
        centre = Dot(ax.c2p(z, np.tanh(z)), radius=0.07, color=self.color)
        with self.narrate(
            "Return to the eight students from the school lecture, where r is about 0.987. "
            "How precise is that value, with only eight pairs? "
            "On the z scale, the inverse tanh of 0.987 is about 2.53. "
            "The standard error is 1 over the root of 8 minus 3, about 0.447. "
            "So a 95 percent interval for z runs from about 1.66 to 3.41. "
            "Map both ends back through the hyperbolic tangent. "
            "The interval for ρ runs from about 0.93 to 0.998. "
            "Even a correlation this close to 1 carries real uncertainty with eight pairs: "
            "the data fix the direction and rough size of the relationship, not its exact value."
        ) as t:
            self.play(Create(ax), FadeIn(ylabs), FadeIn(xlabs), FadeIn(rt), Create(curve), run_time=1.2)
            t.wait_until("On the z scale")
            self.play(d.show(0), FadeIn(centre, scale=0.5), run_time=1.0)
            t.wait_until("The standard error")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("So a 95 percent")
            self.play(d.show(2), Create(zband), run_time=1.0)
            t.wait_until("Map both ends")
            self.play(Create(guides), run_time=1.4)
            t.wait_until("The interval for ρ")
            self.play(d.show(3), Create(rband), FadeIn(cap), run_time=1.0)
            t.wait_until("Even a correlation")
            self.play(FadeIn(read), run_time=0.7)


def stats_norm_pdf(v, m, s):
    return float(np.exp(-0.5 * ((v - m) / s) ** 2) / (s * np.sqrt(2 * np.pi)))
