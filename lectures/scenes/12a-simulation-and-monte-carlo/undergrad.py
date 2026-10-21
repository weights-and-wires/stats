"""Chapter 12a, undergraduate tier: simulation and Monte Carlo.

Teaches from content/chapters/12a-simulation-and-monte-carlo/undergrad.md.
Numbers (checked with numpy and scipy): the generator x_{k+1} = (5 x_k + 3)
mod 16 from x_0 = 7 runs 6, 1, 8, 11, 10, 5, 12, 15, 14, 9, 0, 3, 2, 13, 4, 7,
and returns to 6, so the period is 16; the first uniforms are 0.375, 0.0625,
0.5, 0.6875. Exponential with rate 1 and u = 0.62 gives x = 0.968. Discrete
p = (0.2, 0.5, 0.3) has cumulative 0.2, 0.7, 1, so u = 0.62 gives X = 2.
Beta(2,2): c = max f = 1.5, acceptance 1/c = 2/3. For e^U on (0,1): variance
0.2420, SE at n = 10,000 is 0.0049; n for half-width 0.001 is 930,000 and for
0.01 is 9,300. Antithetic: Cov = -0.2342, rho = -0.968, pair variance 0.00391
against sigma^2/2 = 0.1210, SE 0.00088 on 5,000 pairs. Control variate:
Cov(e^U, U) = 0.1409, b* = -1.690, rho = 0.992, variance 0.00394, SE 0.00063.
Importance sampling: theta = P(Z > 3) = 0.00135, plain SE 0.00037 (27% of
theta), N(3,1) proposal SE 0.000025, variance ratio 218; w(x) = e^{-3x+4.5}.
Replications for coverage within 0.005: 7,300. Exponential n = 10 t interval:
coverage 0.900 (SE 0.0007) and size 0.100 in 200,000 replications. Worked run
with seed 42 and 10,000 uniforms: 1.71321 (SE 0.00491), 1.71821 (SE 0.00088),
1.71807 (SE 0.00063); e - 1 = 1.71828; matching plain draws about 312,000 and
610,000.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

E1 = np.e - 1
VAR_EU = (np.e**2 - 1) / 2 - (np.e - 1) ** 2


def pts_line(ax, xs, ys, color, width=3, opacity=1.0):
    m = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=opacity)
    m.set_points_as_corners([ax.c2p(x, y) for x, y in zip(xs, ys)])
    return m


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Simulation and Monte Carlo. "
                "When an integral or a probability is too hard to work out, can you roll the dice a million times instead?"
            )
        )
        self.generator()
        self.inverse_continuous()
        self.inverse_discrete()
        self.reject_demo()
        self.reject_proof()
        self.mc_error()
        self.antithetic()
        self.control()
        self.importance()
        self.coverage()
        self.assumptions()
        self.worked()
        self.closing_slide(
            [
                r"Seeded uniforms feed inverse transforms and rejection sampling.",
                r"The error of a Monte Carlo average is $\sigma/\sqrt{n}$.",
                r"Antithetic, control, and importance methods shrink $\sigma$.",
                r"Simulation can audit a confidence interval or a test.",
            ],
            narration=(
                "Here is what to keep. "
                "A seeded generator makes uniforms, and inverse transforms or rejection turn them into draws from your target. "
                "An average of draws has error σ over root n, so each extra decimal costs 100 times the work. "
                "Antithetic pairs, control variates, and importance sampling shrink σ instead. "
                "And simulation lets you test whether an interval or a test keeps its promise."
            ),
            stepping_up=(
                "The postgraduate chapter replaces independent draws with a Markov chain, for targets "
                "known only up to a constant."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def generator(self):
        self.slide("pseudo-random", "Random numbers from a fixed rule",
                   book_section="s-pseudo-random-numbers-and-seeds")
        seq = [7, 6, 1, 8, 11, 10, 5]
        R = 1.75

        def pos(v):
            a = PI / 2 - TAU * v / 16
            return np.array([R * np.cos(a), R * np.sin(a), 0])

        ring = VGroup()
        for v in range(16):
            ring.add(Dot(pos(v), radius=0.07, color=th.INK_4))
            lab = kit.math_label(str(v), size=th.SIZE_LABEL, color=th.INK_3)
            lab.move_to(pos(v) * 1.28)
            ring.add(lab)
        arrows = VGroup(*[
            Arrow(pos(a), pos(b), buff=0.13, color=self.color, stroke_width=4,
                  tip_length=0.2)
            for a, b in zip(seq[:-1], seq[1:])
        ])
        seed_dot = Dot(pos(7), radius=0.13, color=self.color)
        form = kit.formula(r"x_{k+1} = (a\,x_k + c) \bmod m, \qquad u_k = x_k/m", size=th.SIZE_MATH_SMALL)
        vals = kit.prose(r"$a = 5,\ c = 3,\ m = 16$, seed $x_0 = 7$", size=th.SIZE_SMALL, width=None)
        run = kit.prose(r"$x_k$: $6, 1, 8, 11, 10, 5, \dots$", size=th.SIZE_SMALL, color=self.color, width=None)
        us = kit.prose(r"$u_k$: $0.375,\ 0.0625,\ 0.5,\ 0.6875$", size=th.SIZE_SMALL, color=self.color, width=None)
        per = kit.prose(r"Period 16. Same seed, same stream.", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        side = VGroup(form, vals, run, us, per).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        row = VGroup(VGroup(ring, arrows, seed_dot), side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Every simulation starts from numbers that behave like independent uniforms. "
            "A computer makes them by a fixed rule, so they are pseudo-random. "
            "The oldest rule is the linear congruential generator. "
                        "With a equal to 5, c equal to 3, m equal to 16, and seed 7, the stream runs 6, 1, 8, 11, 10, 5. "
            "Dividing by 16 gives uniforms 0.375, 0.0625, 0.5, and 0.6875. "
            "It visits all 16 values before repeating, so its period is 16. "
            "The same seed always gives the same stream, so record it."
        ) as t:
            self.play(FadeIn(ring), FadeIn(seed_dot), run_time=1.0)
            t.wait_until("The oldest rule")
            self.play(Write(form), run_time=1.2)
            t.wait_until("With a equal")
            self.play(FadeIn(vals), run_time=0.6)
            for i in range(len(arrows)):
                self.play(GrowArrow(arrows[i]), run_time=0.3)
            self.play(FadeIn(run), run_time=0.5)
            t.wait_until("Dividing by 16")
            self.play(FadeIn(us), run_time=0.7)
            t.wait_until("It visits all")
            self.play(FadeIn(per), run_time=0.7)

    def inverse_continuous(self):
        self.slide("inverse-transform", "Inverse transform: uniforms into draws",
                   book_section="s-inverse-transform-sampling")
        ax = kit.axes([0, 5, 1], [0, 1.05, 0.25], width=7.0, height=3.7, x_numbers=[0, 1, 2, 3, 4, 5],
                      y_numbers=[0, 0.5, 1], decimals=1)
        cdf = ax.plot(lambda x: 1 - np.exp(-x), x_range=[0, 5, 0.02], color=self.color,
                      stroke_width=th.STROKE_CURVE)
        flab = kit.math_label(r"F", size=th.SIZE_BODY, color=self.color).move_to(ax.c2p(4.2, 0.82))
        x0 = -np.log(1 - 0.62)
        hl = DashedLine(ax.c2p(0, 0.62), ax.c2p(x0, 0.62), color=th.INK_3, stroke_width=3)
        vl = DashedLine(ax.c2p(x0, 0.62), ax.c2p(x0, 0), color=th.INK_3, stroke_width=3)
        udot = Dot(ax.c2p(0, 0.62), radius=0.08, color=self.colors[1])
        xdot = Dot(ax.c2p(x0, 0), radius=0.09, color=self.colors[1])
        ul = kit.math_label(r"u = 0.62", size=th.SIZE_LABEL, color=self.colors[1]).next_to(udot, UR, buff=0.12)
        xl = kit.math_label(r"x = 0.97", size=th.SIZE_LABEL, color=self.colors[1]).next_to(xdot, UR, buff=0.5)
        r = kit.rng(1211)
        draws = -np.log(1 - r.uniform(size=30))
        draws = draws[draws < 5]
        dots = VGroup(*[Dot(ax.c2p(v, 0.0), radius=0.05, color=self.color, fill_opacity=0.55, stroke_width=0)
                        for v in draws])
        plot = VGroup(ax, cdf, flab, hl, vl, udot, xdot, ul, xl, dots)
        f1 = kit.formula(r"X = F^{-1}(U)", size=th.SIZE_MATH)
        f2 = kit.formula(r"F(x) = 1 - e^{-\lambda x}", size=th.SIZE_MATH_SMALL, color=th.INK_2)
        f3 = kit.formula(r"X = -\frac{\log(1-U)}{\lambda}", size=th.SIZE_MATH_SMALL, color=self.color)
        side = VGroup(f1, f2, f3).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Turning uniforms into draws from a target F is the next step. "
            "Here F is the exponential distribution function, with rate 1. "
            "Take a uniform, say 0.62, and read across to the curve. "
            "Then read down to the axis: x equals 0.97. "
            "For a continuous, strictly increasing F, the value X equals F inverse of U has distribution function F. "
            "The exponential has F of x equal to 1 minus e to the minus λ x, "
            "so the inverse is minus log of 1 minus U, over λ. "
            "Repeat, and the draws crowd near zero, as the exponential should."
        ) as t:
            self.play(Create(ax), Create(cdf), FadeIn(flab), run_time=1.2)
            t.wait_until("Take a uniform")
            self.play(FadeIn(udot), FadeIn(ul), Create(hl), run_time=1.0)
            t.wait_until("Then read down")
            self.play(Create(vl), FadeIn(xdot), FadeIn(xl), run_time=1.0)
            t.wait_until("For a continuous")
            self.play(Write(f1), run_time=1.0)
            t.wait_until("The exponential has")
            self.play(FadeIn(f2), run_time=0.6)
            self.play(Write(f3), run_time=1.0)
            t.wait_until("Repeat, and")
            self.play(LaggedStart(*[FadeIn(d, scale=2.0) for d in dots], lag_ratio=0.08), run_time=2.5)

    def inverse_discrete(self):
        self.slide("discrete-and-box-muller", "Steps, and a trick for the normal",
                   book_section="s-inverse-transform-sampling")
        ax = kit.axes([0, 4, 1], [0, 1.1, 0.25], width=5.4, height=3.3, x_numbers=[0, 1, 2, 3, 4],
                      y_numbers=[0, 0.5, 1], decimals=1)
        steps = VGroup()
        for lo, hi, h in [(0, 1, 0.0), (1, 2, 0.2), (2, 3, 0.7), (3, 4, 1.0)]:
            steps.add(Line(ax.c2p(lo, h), ax.c2p(hi, h), color=self.color, stroke_width=th.STROKE_CURVE))
        jumps = VGroup(*[Dot(ax.c2p(x, h), radius=0.07, color=self.color) for x, h in [(1, 0.2), (2, 0.7), (3, 1.0)]])
        hl = DashedLine(ax.c2p(0, 0.62), ax.c2p(2, 0.62), color=th.INK_3, stroke_width=3)
        vl = DashedLine(ax.c2p(2, 0.62), ax.c2p(2, 0), color=th.INK_3, stroke_width=3)
        udot = Dot(ax.c2p(0, 0.62), radius=0.08, color=self.colors[1])
        xdot = Dot(ax.c2p(2, 0), radius=0.09, color=self.colors[1])
        ul = kit.math_label(r"u = 0.62", size=th.SIZE_LABEL, color=self.colors[1]).next_to(udot, UR, buff=0.1)
        xl = kit.math_label(r"X = 2", size=th.SIZE_LABEL, color=self.colors[1]).next_to(xdot, UR, buff=0.35)
        plot = VGroup(ax, steps, jumps, hl, vl, udot, xdot, ul, xl)
        gi = kit.formula(r"F^{-1}(u) = \min\{x : F(x) \ge u\}", size=th.SIZE_MATH_SMALL)
        pm = kit.prose(r"$p(1) = 0.2,\ p(2) = 0.5,\ p(3) = 0.3$", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        bm = kit.callout(
            "note",
            kit.formula(r"Z_1 = \sqrt{-2\log U_1}\cos(2\pi U_2)", r"\\", r"Z_2 = \sqrt{-2\log U_1}\sin(2\pi U_2)",
                        size=th.SIZE_MATH_SMALL - 4),
            self.tier, title="Box–Muller transform", width=6.4,
        )
        side = VGroup(gi, pm, bm).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A discrete F is a step function with no inverse, so you use the generalised inverse. "
            "It returns the smallest x whose F is at least u. "
            "Take probabilities 0.2, 0.5, and 0.3 on the values 1, 2, and 3. "
            "The cumulative values are 0.2, 0.7, and 1. "
            "A uniform of 0.62 lands on the second step, so X equals 2. "
                        "Some inverses have no closed form. "
            "For the normal, the Box–Muller transform turns two independent uniforms into two independent standard normals."
        ) as t:
            self.play(Create(ax), Create(steps), FadeIn(jumps), run_time=1.2)
            t.wait_until("It returns the smallest")
            self.play(Write(gi), run_time=1.2)
            t.wait_until("Take probabilities")
            self.play(FadeIn(pm), run_time=0.7)
            t.wait_until("A uniform of 0.62")
            self.play(FadeIn(udot), FadeIn(ul), Create(hl), run_time=0.8)
            self.play(Create(vl), FadeIn(xdot), FadeIn(xl), run_time=0.8)
            t.wait_until("Some inverses have")
            self.play(FadeIn(bm, shift=UP * 0.1), run_time=1.0)

    def reject_demo(self):
        self.slide("accept-reject", "Acceptance–rejection with an envelope",
                   book_section="s-acceptance-rejection")
        ax = kit.axes([0, 1, 0.25], [0, 1.65, 0.5], width=6.8, height=3.9, x_numbers=[0, 0.5, 1], decimals=1)
        f = ax.plot(lambda x: 6 * x * (1 - x), x_range=[0, 1, 0.005], color=self.color,
                    stroke_width=th.STROKE_CURVE)
        env = DashedLine(ax.c2p(0, 1.5), ax.c2p(1, 1.5), color=th.INK_3, stroke_width=3)
        flab = kit.math_label(r"f", size=th.SIZE_BODY, color=self.color).move_to(ax.c2p(0.08, 1.6))
        elab = kit.math_label(r"c\,g = 1.5", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(1, 1.5), UP, buff=0.12).shift(LEFT * 0.6)
        r = kit.rng(1212)
        n = 400
        ys = r.uniform(size=n)
        us = r.uniform(size=n)
        acc = us <= 6 * ys * (1 - ys) / 1.5
        dots = VGroup()
        for y, u, a in zip(ys, us, acc):
            dots.add(Dot(ax.c2p(y, 1.5 * u), radius=0.045 if a else 0.04,
                         color=self.color if a else th.INK_4, fill_opacity=0.85 if a else 0.6, stroke_width=0))
        k = int(acc.sum())
        plot = VGroup(ax, f, env, flab, elab, dots)
        l1 = kit.prose(r"$f(x) = 6x(1-x)$ on $(0,1)$", size=th.SIZE_SMALL, width=None)
        l2 = kit.prose(r"Uniform proposal $g$, $c = \max f = 1.5$", size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
        l3 = kit.prose(rf"Kept {k} of {n}. Rate $1/c = 2/3$.", size=th.SIZE_SMALL, color=self.color, width=4.6)
        side = VGroup(l1, l2, l3).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Some densities have no usable inverse. "
            "Then pick a proposal density g that you can sample from, and a constant c with f at most c times g everywhere. "
            "Here f is the beta density 6 x times 1 minus x, g is uniform, and c is the peak of f, 1.5. "
            "Draw a point Y from g and an independent uniform U. "
            "Plot it at height c g of Y times U, under the envelope. "
            "Keep the point if it falls under f, and throw it away if not. "
                        "The acceptance rate is 1 over c, so two proposals in three are kept."
        ) as t:
            self.play(Create(ax), Create(f), FadeIn(flab), run_time=1.0)
            self.play(Create(env), FadeIn(elab), FadeIn(l1), run_time=0.8)
            t.wait_until("Then pick")
            self.play(FadeIn(l2), run_time=0.8)
            t.wait_until("Draw a point")
            self.play(LaggedStart(*[FadeIn(d, scale=2.0) for d in dots[:30]], lag_ratio=0.1), run_time=2.0)
            t.wait_until("Keep the point")
            self.play(LaggedStart(*[FadeIn(d) for d in dots[30:]], lag_ratio=0.01), run_time=2.0)
            t.wait_until("The acceptance rate")
            self.play(FadeIn(l3), run_time=0.8)

    def reject_proof(self):
        self.slide("accept-reject-proof", "Why the accepted draws follow f",
                   book_section="s-acceptance-rejection")
        d = kit.Derivation(
            [
                r"P(Y \le x,\ \text{accept}) &= \int_{-\infty}^{x} g(y)\,\frac{f(y)}{c\,g(y)}\,dy = \frac{F(x)}{c}",
                r"P(\text{accept}) &= \frac{1}{c} \qquad (x \to \infty)",
                r"P(X \le x) &= \frac{F(x)/c}{1/c} = F(x)",
                r"\text{proposals per draw} &\sim \text{geometric, mean } c",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.5,
        )
        note = kit.prose(r"Needs $f \le c\,g$ everywhere. Smallest valid $c$: $\max_x f(x)/g(x)$.",
                         size=th.SIZE_BODY, color=self.color, width=None)
        col = VGroup(d, note).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Why do the kept draws have density f? Because f is at most c g, the ratio f over c g is a valid probability. "
            "The chance of a proposal at most x being accepted is the integral of g times f over c g, "
            "and g cancels, leaving F of x over c. "
            "Letting x grow gives the acceptance rate, 1 over c. "
            "Dividing the two gives the distribution function of the kept draws, which is F. "
            "The number of proposals until the first acceptance is geometric with success probability 1 over c, "
            "so it has mean c. "
            "So you want the smallest valid c, the peak of f over g, because a tight envelope wastes fewer proposals."
        ) as t:
            self.play(d.show(0), run_time=1.6)
            t.wait_until("Letting x grow")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Dividing the two")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The number of proposals")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("So you want the smallest")
            self.play(FadeIn(note), run_time=0.8)

    def mc_error(self):
        self.slide("monte-carlo-error", "Monte Carlo: an average with an error bar",
                   book_section="s-monte-carlo-integration-and-its-error")
        r = kit.rng(1213)
        n = 10000
        u = r.uniform(size=n)
        run = np.cumsum(np.exp(u)) / np.arange(1, n + 1)
        ks = np.unique(np.round(np.logspace(1, 4, 360)).astype(int))
        ax = kit.axes([1, 4, 1], [1.2, 2.3, 0.5], width=6.8, height=3.7, show_y_axis=False)
        ticks = VGroup()
        for v, s in [(1, "10"), (2, "100"), (3, "1000"), (4, "10000")]:
            ticks.add(kit.math_label(s, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(v, 1.2), DOWN, buff=0.16))
        xl = kit.math_label(r"n", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(4, 1.2), DOWN, buff=0.5)
        sd = np.sqrt(VAR_EU)
        up = pts_line(ax, np.log10(ks), E1 + 1.96 * sd / np.sqrt(ks), th.INK_4, width=3)
        lo = pts_line(ax, np.log10(ks), E1 - 1.96 * sd / np.sqrt(ks), th.INK_4, width=3)
        target = DashedLine(ax.c2p(1, E1), ax.c2p(4, E1), color=th.INK_3, stroke_width=3)
        curve = pts_line(ax, np.log10(ks), np.clip(run[ks - 1], 1.2, 2.3), self.color, width=th.STROKE_CURVE)
        tl = kit.math_label(r"\theta = e - 1", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(4, E1), UP, buff=0.12).shift(LEFT * 0.7)
        plot = VGroup(ax, ticks, xl, up, lo, target, curve, tl)
        f1 = kit.formula(r"\hat\theta_n = \frac{1}{n}\sum_{i=1}^{n} h(X_i)", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\operatorname{SE}(\hat\theta_n) = \frac{\sigma}{\sqrt{n}}", size=th.SIZE_MATH_SMALL, color=self.color)
        f3 = kit.formula(r"\hat\theta_n \pm 1.96\,\frac{s}{\sqrt{n}}", size=th.SIZE_MATH_SMALL)
        f4 = kit.formula(r"n \ge \left(\frac{1.96\,\sigma}{\varepsilon}\right)^2", size=th.SIZE_MATH_SMALL, color=th.INK_2)
        cap = kit.prose(r"Plain draws of $e^U$, with the 95\% band.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        side = VGroup(f1, f2, f3, f4).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        left = VGroup(plot, cap).arrange(DOWN, buff=0.25)
        row = VGroup(left, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Write the quantity you want as an expectation, θ equals the expectation of h of X. "
            "Average h over n independent draws. "
                        "Its standard error is σ over root n, where σ² is the variance of h of X. "
            "The central limit theorem gives an approximate 95 percent interval: the estimate plus or minus 1.96 s over root n. "
            "Watch it for the integral of e to the x on 0 to 1. "
            "The running average wanders early, then settles inside a band that narrows like 1 over root n. "
            "To pin the answer within ε, you need n at least 1.96 σ over ε, squared."
        ) as t:
            self.play(Write(f1), run_time=1.2)
            t.wait_until("Average h over")
            self.play(Create(ax), FadeIn(ticks), FadeIn(xl), Create(target), FadeIn(tl), run_time=1.0)
            t.wait_until("Its standard error")
            self.play(Write(f2), run_time=1.0)
            t.wait_until("The central limit")
            self.play(Write(f3), run_time=1.2)
            t.wait_until("Watch it")
            self.play(FadeIn(cap), Create(up), Create(lo), run_time=1.0)
            self.play(Create(curve), run_time=3.0, rate_func=linear)
            t.wait_until("To pin the answer")
            self.play(Write(f4), run_time=1.0)

    def antithetic(self):
        self.slide("antithetic", "Antithetic pairs: draw U and 1 − U",
                   book_section="s-variance-reduction")
        ax = kit.axes([0, 1, 0.25], [0, 3, 1], width=6.0, height=3.7, x_numbers=[0, 0.5, 1], decimals=1)
        curve = ax.plot(lambda x: np.exp(x), x_range=[0, 1, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        clab = kit.math_label(r"h(u) = e^u", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(0.3, 2.35))
        tr = ValueTracker(0.65)

        def marks():
            u = tr.get_value()
            a, b = np.exp(u), np.exp(1 - u)
            g = VGroup(
                Dot(ax.c2p(u, a), radius=0.09, color=self.colors[1]),
                Dot(ax.c2p(1 - u, b), radius=0.09, color=self.colors[1]),
                DashedLine(ax.c2p(u, 0), ax.c2p(u, a), color=th.INK_4, stroke_width=3),
                DashedLine(ax.c2p(1 - u, 0), ax.c2p(1 - u, b), color=th.INK_4, stroke_width=3),
                Line(ax.c2p(0, (a + b) / 2), ax.c2p(1, (a + b) / 2), color=self.colors[1], stroke_width=3),
            )
            return g

        live = always_redraw(marks)
        theta = DashedLine(ax.c2p(0, E1), ax.c2p(1, E1), color=th.INK_3, stroke_width=2)
        plot = VGroup(ax, curve, clab, theta)
        f1 = kit.formula(r"\operatorname{Var} = \frac{\sigma^2}{2}(1 + \rho)", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\rho \approx -0.968", size=th.SIZE_MATH_SMALL, color=self.color)
        f3 = kit.prose(r"Pair variance $0.0039$, against $\sigma^2/2 = 0.1210$ for two independent draws.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=5.2)
        warn = kit.callout("warning", r"A non-monotone $h$ can make $\rho$ positive.", self.tier, width=5.2,
                           size=th.SIZE_SMALL)
        side = VGroup(f1, f2, f3, warn).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        self.add(live)
        with self.narrate(
            "Variance reduction lowers σ, so the same n buys a smaller error. "
            "The first method pairs each uniform U with 1 minus U, which is also uniform. "
            "Average h at both. "
            "Because e to the u is increasing, a small U has a large partner, so the errors cancel. "
            "Each pair has variance σ² over 2, times 1 plus rho, where rho is the correlation of the two values. "
            "Here rho is about minus 0.968, so the pair variance is 0.0039. "
            "Two independent draws would have 0.121. "
            "It needs a monotone h."
        ) as t:
            self.play(Create(ax), Create(curve), FadeIn(clab), Create(theta), run_time=1.0)
            self.play(FadeIn(live), run_time=0.5)
            t.wait_until("Because e to the u")
            self.play(tr.animate.set_value(0.2), run_time=2.5)
            t.wait_until("Each pair has")
            self.play(Write(f1), run_time=1.2)
            t.wait_until("Here rho")
            self.play(FadeIn(f2), run_time=0.6)
            self.play(FadeIn(f3), run_time=0.8)
            t.wait_until("It needs a")
            self.play(FadeIn(warn), run_time=0.8)

    def control(self):
        self.slide("control-variates", "Control variates: borrow a known mean",
                   book_section="s-variance-reduction")
        r = kit.rng(1214)
        xs = r.uniform(size=220)
        ys = np.exp(xs)
        ax = kit.axes([0, 1, 0.25], [1, 3, 1], width=5.6, height=3.6, x_numbers=[0, 0.5, 1], decimals=1,
                      x_label=r"C = U")
        dots = VGroup(*[Dot(ax.c2p(x, y), radius=0.045, color=self.color, fill_opacity=0.65, stroke_width=0)
                        for x, y in zip(xs, ys)])
        slope, icpt = np.polyfit(xs, ys, 1)
        fit = Line(ax.c2p(0, icpt), ax.c2p(1, icpt + slope), color=self.colors[1], stroke_width=th.STROKE_CURVE)
        mu = DashedLine(ax.c2p(0.5, 1), ax.c2p(0.5, 3), color=th.INK_3, stroke_width=3)
        mul = kit.math_label(r"\mu_C = \tfrac{1}{2}", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0.5, 3), UP, buff=0.1)
        yl = kit.math_label(r"h(U) = e^U", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(0, 3), RIGHT, buff=0.2).shift(DOWN * 0.15)
        plot = VGroup(ax, dots, fit, mu, mul, yl)
        f1 = kit.formula(r"Y_c = h(X) + b\,(C - \mu_C)", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"b^* = -\frac{\operatorname{Cov}(h(X), C)}{\operatorname{Var}(C)}", size=th.SIZE_MATH_SMALL)
        f3 = kit.formula(r"\operatorname{Var}(Y_{b^*}) = \sigma^2(1 - \rho^2)", size=th.SIZE_MATH_SMALL, color=self.color)
        f4 = kit.prose(r"Here $\rho \approx 0.992$, so the variance falls from $0.2420$ to $0.0039$.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=5.6)
        side = VGroup(f1, f2, f3, f4).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The second method uses a variable C that moves with h of X and has a mean you know exactly. "
            "Here C is the uniform itself, with mean one half. "
            "The points show e to the U rising with U. "
            "Average Y c, which is h plus b times C minus its known mean. "
            "The mean is the same for any b. "
            "The variance is smallest at b star, minus the covariance over the variance of C, "
            "and it equals σ² times 1 minus rho squared. "
            "Here rho is about 0.992, so the variance drops from 0.242 to 0.0039. "
            "In practice you estimate b star from the same draws, which adds a small bias that vanishes as n grows."
        ) as t:
            self.play(Create(ax), FadeIn(yl), run_time=0.8)
            t.wait_until("Here C is the uniform")
            self.play(FadeIn(mu), FadeIn(mul), run_time=0.7)
            t.wait_until("The points show")
            self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.01), run_time=2.0)
            self.play(Create(fit), run_time=0.8)
            t.wait_until("Average Y c")
            self.play(Write(f1), run_time=1.2)
            t.wait_until("The variance is smallest")
            self.play(Write(f2), run_time=1.2)
            self.play(Write(f3), run_time=1.2)
            t.wait_until("Here rho is about 0.992")
            self.play(FadeIn(f4), run_time=0.8)

    def importance(self):
        self.slide("importance-sampling", "Importance sampling: draw and reweight",
                   book_section="s-variance-reduction")
        ax = kit.axes([-3, 7, 1], [0, 0.45, 0.1], width=6.6, height=3.4, show_y_axis=False,
                      x_numbers=[-2, 0, 2, 3, 4, 6])
        f = kit.density(ax, lambda x: stats.norm.pdf(x, 0, 1), x_range=[-3, 7], color=self.colors[1], fill_opacity=0.08)
        g = kit.density(ax, lambda x: stats.norm.pdf(x, 3, 1), x_range=[-3, 7], color=self.color, fill_opacity=0.08)
        cut = kit.vline(ax, 3, 0.42)
        fl = kit.math_label(r"f = N(0,1)", size=th.SIZE_LABEL, color=self.colors[1]).move_to(ax.c2p(-1.9, 0.42))
        gl = kit.math_label(r"g = N(3,1)", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(5.3, 0.36))
        r = kit.rng(1215)
        gd = r.normal(3, 1, size=30)
        dots = VGroup(*[Dot(ax.c2p(v, 0.012), radius=0.05, color=self.color, fill_opacity=0.7, stroke_width=0)
                        for v in gd])
        plot = VGroup(ax, f, g, cut, fl, gl, dots)
        w = kit.formula(r"w(x) = \frac{f(x)}{g(x)} = e^{-3x + 4.5}", size=th.SIZE_MATH_SMALL)
        est = kit.formula(r"\hat\theta_{\text{IS}} = \frac{1}{n}\sum_{i=1}^{n} h(X_i)\,w(X_i)", size=th.SIZE_MATH_SMALL)
        rows = [["Plain", "$0.00037$"], [r"Using $g$", "$0.000025$"]]
        tab = kit.table(rows, header=["", "SE"], align=["l", "r"], size=th.SIZE_SMALL - 2)
        th0 = kit.prose(r"$\theta = P(Z > 3) = 0.00135$", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        side = VGroup(th0, est, w, tab).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "To estimate an expectation under f, draw from another density g and reweight by f over g. "
                        "Take θ equal to the probability that a standard normal exceeds 3, which is 0.00135. "
            "With 10,000 plain draws only about 13 land past 3, and the standard error is 0.00037, 27 percent of θ. "
            "Draw instead from a normal centred at 3. "
            "The weight is e to the power of minus 3 x plus 4.5. It needs g positive wherever h times f is not zero, and a finite variance. "
            "The standard error falls to 0.000025, a variance about 218 times smaller."
        ) as t:
            self.play(Create(ax), FadeIn(f), FadeIn(fl), run_time=1.0)
            t.wait_until("To estimate an expectation")
            self.play(Write(est), run_time=1.2)
            t.wait_until("Take θ equal")
            self.play(Create(cut), FadeIn(th0), run_time=0.8)
            t.wait_until("With 10,000 plain")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("Draw instead")
            self.play(FadeIn(g), FadeIn(gl), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(d, scale=2.0) for d in dots], lag_ratio=0.05), run_time=1.5)
            t.wait_until("The weight is")
            self.play(Write(w), run_time=1.2)
            t.wait_until("The standard error falls")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)

    def coverage(self):
        self.slide("checking-coverage", "Checking an interval by simulation",
                   book_section="s-checking-a-procedure-by-simulation")
        r = kit.rng(1216)
        m = 36
        x = r.exponential(1.0, size=(m, 10))
        mean = x.mean(axis=1)
        half = stats.t.ppf(0.975, 9) * x.std(axis=1, ddof=1) / np.sqrt(10)
        ax = kit.axes([-0.5, 2.5, 0.5], [0, m + 1, 1], width=6.4, height=4.2, show_y_axis=False,
                      x_numbers=[0, 1, 2], decimals=0)
        bars_ = VGroup()
        for i in range(m):
            lo, hi = mean[i] - half[i], mean[i] + half[i]
            ok = lo <= 1 <= hi
            c = self.color if ok else th.BAD
            bars_.add(Line(ax.c2p(max(lo, -0.5), i + 1), ax.c2p(min(hi, 2.5), i + 1), color=c, stroke_width=4))
        truth = DashedLine(ax.c2p(1, 0), ax.c2p(1, m + 1), color=th.INK, stroke_width=3)
        tl = kit.math_label(r"\mu = 1", size=th.SIZE_LABEL, color=th.INK).next_to(ax.c2p(1, m + 1), UP, buff=0.1)
        plot = VGroup(ax, truth, tl, bars_)
        se = kit.formula(r"\operatorname{SE}(\hat p) = \sqrt{\hat p(1-\hat p)/R}", size=th.SIZE_MATH_SMALL)
        need = kit.prose(r"Within $\pm 0.005$ of $0.95$: $R \ge 7{,}300$.", size=th.SIZE_SMALL, color=th.INK_2, width=5.6)
        res = kit.callout(
            "result",
            r"Exponential, $n = 10$, 200,000 replications: the 95\% $t$ interval covers 90.0\% "
            r"(SE $0.0007$). The $t$ test of $H_0: \mu = 1$ has size 10.0\%.",
            self.tier, width=5.6, size=th.SIZE_SMALL,
        )
        side = VGroup(se, need, res).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A confidence interval promises 95 percent coverage. "
                        "Fix a true model, here an exponential with mean 1, and draw samples of size 10. "
            "Build the t interval from each one, and count how many cover the truth. "
                        "The share that covers has standard error the square root of p hat times 1 minus p hat, over R. "
            "To pin coverage near 0.95 within 0.005 you need about 7,300 replications. "
            "With 200,000, the interval covers only 90 percent of the time, with standard error 0.0007. "
            "The matching t test rejects a true null 10 percent of the time, double its nominal 5 percent."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Fix a true model")
            self.play(Create(truth), FadeIn(tl), run_time=0.8)
            t.wait_until("Build the t interval")
            self.play(LaggedStart(*[Create(b) for b in bars_], lag_ratio=0.08), run_time=3.0)
            t.wait_until("The share that covers")
            self.play(Write(se), run_time=1.2)
            t.wait_until("To pin coverage")
            self.play(FadeIn(need), run_time=0.8)
            t.wait_until("With 200,000")
            self.play(FadeIn(res, shift=UP * 0.1), run_time=1.0)

    def assumptions(self):
        self.slide("when-it-fails", "When the error bar lies",
                   book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets(
            [
                r"\textbf{Inputs:} a short-period generator puts points on a few planes.",
                r"\textbf{Variance:} $\int_0^1 x^{-1/2}\,dx$ by $U^{-1/2}$ has infinite variance.",
                r"\textbf{Envelope:} $f \le c\,g$ must hold everywhere.",
                r"\textbf{Importance:} $g>0$ where $hf\ne 0$; lighter tails than $f$ give unbounded weights.",
                r"\textbf{Antithetic:} the function must be monotone.",
            ],
            size=th.SIZE_SMALL,
            width=11.0,
        )
        self.place(rows, "top")
        with self.narrate(
                        "The generator must behave like independent uniforms. "
            "The variance must be finite. "
            "Averaging U to the power minus a half gives infinite variance, so the interval is meaningless. "
            "In rejection sampling, f must stay under c g everywhere, or the sampler is silently wrong. "
            "In importance sampling, g must be positive wherever h times f is not zero, and a proposal with lighter tails than the target makes the weights unbounded and the variance possibly infinite. "
            "And antithetic pairs need a monotone function."
        ) as t:
            cues = ["The generator must", "The variance must", "In rejection sampling", "In importance sampling",
                    "And antithetic"]
            for row, cue in zip(rows, cues):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=UP * 0.1), run_time=0.7)

    def worked(self):
        self.slide("worked-example", "One integral, three estimators",
                   book_section="s-a-worked-example")
        res = [("Plain", 1.71321, 0.00491), ("Antithetic", 1.71821, 0.00088), ("Control", 1.71807, 0.00063)]
        rows = [[n, f"${est:.5f}$", f"${se:.5f}$"] for n, est, se in res]
        tab = kit.table(rows, header=["", r"Estimate", "SE"], align=["l", "r", "r"], size=th.SIZE_SMALL)
        head = kit.prose(r"$\theta = \int_0^1 e^x\,dx = e - 1 \approx 1.71828$, 10,000 uniforms, seed 42.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=6.4)
        ax = kit.axes([1.700, 1.730, 0.01], [0, 4, 1], width=5.2, height=2.6, show_y_axis=False,
                      x_numbers=[1.70, 1.71, 1.72, 1.73], decimals=2, number_size=th.SIZE_LABEL - 4)
        truth = DashedLine(ax.c2p(E1, 0), ax.c2p(E1, 3.6), color=th.INK, stroke_width=3)
        ints = VGroup()
        for (n, est, se), y, c in zip(res, [3, 2, 1], [self.colors[1], self.color, self.colors[2]]):
            ints.add(Line(ax.c2p(est - 1.96 * se, y), ax.c2p(est + 1.96 * se, y), color=c, stroke_width=6))
            ints.add(Dot(ax.c2p(est, y), radius=0.08, color=c))
        cap = kit.prose(r"95\% intervals; the dashed line is $e - 1$.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        left = VGroup(head, tab).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        right = VGroup(VGroup(ax, truth, ints), cap).arrange(DOWN, buff=0.3)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        gain = kit.prose(r"Same 10,000 uniforms: the accuracy of about 300,000 and 600,000 plain draws.",
                         size=th.SIZE_SMALL, color=self.color, width=None)
        col = VGroup(row, gain).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Take the integral of e to the x from 0 to 1, which is e minus 1, about 1.718, with 10,000 uniforms. "
            "Plain Monte Carlo gives 1.713, with standard error 0.0049. "
            "Antithetic pairs give 1.718, with standard error 0.00088. "
            "The control variate gives 1.718, with standard error 0.00063. "
                        "That matches about 300,000 and 600,000 plain draws."
        ) as t:
            self.play(FadeIn(head), run_time=0.8)
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), Create(ax), Create(truth), FadeIn(cap), run_time=1.0)
            t.wait_until("Plain Monte Carlo")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(ints[0:2]), run_time=0.9)
            t.wait_until("Antithetic pairs")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(ints[2:4]), run_time=0.9)
            t.wait_until("The control variate")
            self.play(FadeIn(VGroup(*tab.cells[3])), FadeIn(ints[4:6]), run_time=0.9)
            t.wait_until("That matches")
            self.play(FadeIn(gain), run_time=0.9)
