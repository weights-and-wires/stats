"""Chapter 8, postgraduate tier: Lebesgue expectation, L^p, and characteristic functions.

Teaches from content/chapters/08-expectation-and-moments/postgrad.md.
Numbers and facts (checked with numpy/exact arithmetic):

- Spike Fatou example: Ω = (0, 1) with P uniform, X_n = n·1{(0, 1/n)}.
  X_n(ω) = 0 once 1/n ≤ ω, so X_n → 0 at every ω, while E[X_n] = n · (1/n)
  = 1, so E[liminf] = 0 < 1 = liminf E[X_n]. The mass escapes upwards onto a
  vanishing set. The animation runs n from 2 to 8 (axes 0..1 by 0..8).
- Monotone picture: X = √x on (0, 1); X_n uses left-endpoint heights
  √(k/n) on dyadic n = 2, 4, 8, 16, so each X_n is simple, 0 ≤ X_n ≤ X, and
  X_n increases with n.
- UI: with X_n → X in probability, UI ⇔ E|X_n − X| → 0 (Vitali). UI is not
  necessary for E[X_n] → E[X] alone (n·1(0,1/n) − n·1(1/n,2/n) has mean 0).
- On a probability space, L^q ⊂ L^p for q ≥ p ≥ 1. Numerically: for
  X ~ Exp(1), ||X||_1 = 1, ||X||_2 = √2 ≈ 1.414, ||X||_4 = (24)^{1/4} ≈ 2.213.
- Characteristic function: |φ(t)| ≤ 1 always because |e^{itX}| = 1.
- Standard lognormal: E[X^n] = exp(n²/2). At t = 0.1 the series term
  E[X^k] t^k/k! for k = 1..10 is 0.165, 0.0369, 0.0150, 0.0124, 0.0224,
  0.0912, 0.867, 19.6, 1069, 1.43e5 (log10 from -0.78 down to -1.91 at k = 4,
  then up to 5.15); the bars show these on a log scale. Labelled: 0.012,
  19.6, 1.4e5 for k = 4, 8, 10. Moments for k = 1, 4, 8, 10: 1.649,
  2981, 7.90e13, 5.18e21 (spoken: 1.65, 2981, 7.9e13). The terms eventually grow, so
  the MGF series diverges for every t ≠ 0.
  Σ (E[X^{2k}])^{-1/(2k)} stays finite on the first many terms (partial sum
  of k=1..19 ≈ 0.58), consistent with moment indeterminacy; Heyde (1963)
  exhibits distinct densities sharing every lognormal moment.
- Dominated convergence needs an integrable Y with |X_n| ≤ Y; the spike has
  no such Y in L^1 (sup_n X_n(ω) is of order 1/ω, not integrable on (0, 1)).
- Heyde picture: f(x)(1 + 0.25 sin(2π log x)) with f the standard lognormal
  density, a member of Heyde's family sharing every moment with f.
"""

import math

from manim import *
from scipy import stats

import kit
from kit import narration as kn
from kit import theme as th

SAY = [
    ("Lebesgue", "Lebeg"),
    ("Hölder", "Herlder"),
    ("Holder", "Herlder"),
    ("Minkowski", "Minkofski"),
    ("Lévy", "Levy"),
    ("Carleman", "Carleman"),
    ("Heyde", "Hyde"),
    ("ω", "omega"),
]


def say(text: str) -> str:
    for a, b in SAY:
        text = text.replace(a, b)
    return " ".join(kn.spoken(s) for s in kn.split_sentences(text))


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Expectation as an integral. What is a random quantity worth on average, and how far does it stray?"
            )
        )
        self.already()
        self.integral()
        self.specialises()
        self.monotone()
        self.fatou()
        self.dominated()
        self.lp()
        self.ui()
        self.characteristic()
        self.moment_problem()
        self.no_mgf()
        self.conditions()
        self.closing_slide(
            [
                r"$\mathbb{E}[X]=\int X\,dP$, built from simple functions.",
                r"Monotone, Fatou, dominated: when $\lim\mathbb{E}=\mathbb{E}\lim$.",
                r"On a probability space, $L^q\subseteq L^p$ for $q\ge p$; UI sharpens DCT.",
                r"$\varphi_X(t)=\mathbb{E}[e^{itX}]$ always exists; moments need not determine the law.",
            ],
            narration=(
                "Here is what to keep. Expectation is one Lebesgue integral of X against P, built from simple "
                "functions. "
                "Monotone convergence, Fatou's lemma, and dominated convergence say when you may swap a limit "
                "and an expectation. "
                "On a probability space the L p spaces nest downwards, and uniform integrability is the sharper "
                "condition underneath dominated convergence. "
                "A characteristic function always exists, and the full list of moments need not pin down a "
                "distribution. "
                "The next chapter, The standard families, meets the named families these tools exist to study."
            ),
            stepping_up=(
                "The research lecture replaces Chebyshev with concentration inequalities and asks what "
                "estimators survive heavier tails."
            ),
            book_section="s-stepping-up",
        )

    def tell(self, text: str):
        return self.narrate(text, say=say(text))

    # --------------------------------------------------------------------

    def already(self):
        self.slide("already", "Two definitions that should be one",
                   book_section="s-what-you-already-know")
        cards = VGroup(
            kit.callout("note", kit.formula(r"\mathbb{E}[X]=\sum x\,p(x)", size=th.SIZE_MATH_SMALL),
                        self.tier, title="Discrete", width=5.8),
            kit.callout("note", kit.formula(r"\mathbb{E}[X]=\int x f(x)\,dx", size=th.SIZE_MATH_SMALL),
                        self.tier, title="Continuous", width=5.8),
        ).arrange(RIGHT, buff=0.4)
        gaps = kit.bullets(
            [
                r"What is the single construction both formulas specialise?",
                r"When may you pass a limit inside an expectation?",
                r"What replaces the MGF when $\mathbb{E}[e^{tX}]$ fails to exist?",
            ],
            size=th.SIZE_BODY,
            width=12.0,
            marker_color=self.color,
        )
        head = kit.label("Three questions this lecture answers", size=th.SIZE_LABEL, color=self.color,
                         weight=SEMIBOLD)
        col = VGroup(cards, VGroup(head, gaps).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.tell(
            "The undergraduate lecture built expectation twice: once as a sum, once as an integral. "
            "Neither habit survives a general probability space. "
            "This lecture replaces both with one construction. "
            "It asks when a limit of expectations equals the expectation of a limit. "
            "And it asks what replaces the moment generating function when that tool fails to exist."
        ) as t:
            t.wait_until("Neither habit")
            self.play(FadeIn(cards[0], shift=UP * 0.1), FadeIn(cards[1], shift=UP * 0.1), run_time=1.0)
            t.wait_until("This lecture replaces")
            self.play(FadeIn(head), run_time=0.5)
            for i, cue in enumerate(["This lecture replaces", "It asks when", "And it asks what"]):
                if i > 0:
                    t.wait_until(cue)
                self.play(FadeIn(gaps[i], shift=RIGHT * 0.15), run_time=0.55)

    def integral(self):
        self.slide("integral", "Expectation as an integral against P",
                   book_section="s-expectation-as-an-integral-against-a-measure")
        steps = kit.Derivation(
            [
                r"\text{simple } X=\sum_i c_i\mathbf{1}_{A_i}:\quad \mathbb{E}[X]=\sum_i c_i P(A_i)",
                r"X\ge 0:\quad \mathbb{E}[X]=\sup\{\mathbb{E}[Y]: Y\text{ simple},\ 0\le Y\le X\}",
                r"X=X^+-X^-:\quad \mathbb{E}[X]=\mathbb{E}[X^+]-\mathbb{E}[X^-]",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        cond = kit.callout(
            "definition",
            r"$\mathbb{E}[X]$ is \textbf{defined} if at least one of $\mathbb{E}[X^+]$, $\mathbb{E}[X^-]$ "
            r"is finite. It \textbf{exists} (finite) iff $\mathbb{E}|X|<\infty$.",
            self.tier,
            width=12.2,
            size=th.SIZE_SMALL,
        )
        col = VGroup(steps, cond).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.tell(
            "For a random variable X on a probability space, define E of X as the integral of X against P, "
            "in three stages. "
            "For a simple function, taking finitely many values, the expectation is the sum of each value "
            "times the probability of its set. "
            "For a non-negative X, take the supremum of expectations of simple functions sitting below X. "
            "For a general X, split into positive and negative parts, and subtract. "
            "The expectation is defined when at least one part is finite, and it exists as a finite number "
            "precisely when E of absolute X is finite."
        ) as t:
            t.wait_until("For a simple")
            self.play(steps.show(0), run_time=1.2)
            t.wait_until("For a non-negative")
            self.play(steps.show(1), run_time=1.2)
            t.wait_until("For a general")
            self.play(steps.show(2), run_time=1.0)
            t.wait_until("The expectation is defined")
            self.play(FadeIn(cond, shift=UP * 0.1), run_time=0.9)

    def specialises(self):
        self.slide("specialises", "One integral, two familiar formulas",
                   book_section="s-expectation-as-an-integral-against-a-measure")
        left = kit.callout(
            "result",
            r"If $P$ concentrates on countably many points, the supremum over simple functions collapses to "
            r"$\sum x\,p(x)$.",
            self.tier, title="Discrete", width=6.0, size=th.SIZE_SMALL,
        )
        right = kit.callout(
            "result",
            r"If $P$ has density $f$ against Lebesgue measure, it collapses to $\int x f(x)\,dx$.",
            self.tier, title="Continuous", width=6.0, size=th.SIZE_SMALL,
        )
        bridge = kit.formula(r"\mathbb{E}[X] = \int_\Omega X\, dP", size=th.SIZE_MATH)
        note = kit.prose(
            r"Discrete and continuous were never two theories. They were the same integral against two kinds "
            r"of measure.",
            size=th.SIZE_SMALL, color=self.color, width=12.0,
        )
        col = VGroup(bridge, VGroup(left, right).arrange(RIGHT, buff=0.4), note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.tell(
            "This single construction specialises. "
            "When P concentrates on countably many points, the supremum collapses to the familiar sum. "
            "When P has a density against Lebesgue measure, it collapses to the familiar integral. "
            "Discrete and continuous were never two different theories. "
            "They were the same integral against two different kinds of measure."
        ) as t:
            self.play(Write(bridge), run_time=1.2)
            t.wait_until("When P concentrates")
            self.play(FadeIn(left, shift=UP * 0.1), run_time=0.8)
            t.wait_until("When P has a density")
            self.play(FadeIn(right, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Discrete and continuous")
            self.play(FadeIn(note), run_time=0.8)

    def monotone(self):
        self.slide("monotone", "Monotone convergence",
                   book_section="s-three-theorems-about-swapping-limits-and-expectations")
        f = kit.formula(r"0 \le X_n \uparrow X \quad\Longrightarrow\quad \mathbb{E}[X_n]\uparrow\mathbb{E}[X]",
                        size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 1.1, 0.25], [0, 1.3, 0.25], width=7.0, height=3.0, x_numbers=[0, 0.5, 1],
                      y_numbers=[0, 0.5, 1], decimals=1)
        # Simple approximations rising to a curve
        curves = VGroup()
        colors = [th.INK_4, self.colors[2], self.colors[1], self.color]
        for i, n in enumerate([2, 4, 8, 16]):
            # simple X_n below sqrt(x): left-endpoint heights, increasing in n on dyadic n
            pts = []
            for k in range(n):
                a, b = k / n, (k + 1) / n
                h = np.sqrt(a)
                pts += [ax.c2p(a, h), ax.c2p(b, h)]
            path = VMobject(color=colors[i], stroke_width=2.5)
            path.set_points_as_corners(pts)
            curves.add(path)
        target = ax.plot(lambda x: np.sqrt(x), x_range=[0.001, 1], color=self.color, stroke_width=th.STROKE_CURVE)
        note = kit.prose(r"Monotonicity lets the supremum defining $\mathbb{E}[X]$ be approached along the "
                         r"sequence $X_n$, including when both sides are infinite.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=5.0)
        row = VGroup(VGroup(ax, curves, target), note).arrange(RIGHT, buff=0.55)
        col = VGroup(f, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.tell(
            "Three theorems say when you may swap a limit and an expectation. "
            "Monotone convergence: if non-negative X n increases pointwise to X, then the expectations "
            "increase to the expectation of X. "
            "Monotonicity is what lets the supremum defining E of X be approached along this particular "
            "sequence. "
            "Both sides may be infinite."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("Monotone convergence")
            self.play(Create(ax), run_time=0.6)
            for c in curves:
                self.play(Create(c), run_time=0.45)
            t.wait_until("Monotonicity is")
            self.play(Create(target), FadeIn(note), run_time=1.0)

    def fatou(self):
        self.slide("fatou", "Fatou's lemma, and a spike that escapes",
                   book_section="s-three-theorems-about-swapping-limits-and-expectations")
        f = kit.formula(r"\mathbb{E}[\liminf_n X_n] \le \liminf_n \mathbb{E}[X_n]", size=th.SIZE_MATH_SMALL)
        # Omega = (0, 1) with P uniform; X_n = n on (0, 1/n), 0 elsewhere.
        ax = kit.axes([0, 1, 0.25], [0, 8, 2], width=7.0, height=3.2, x_numbers=[0, 1],
                      y_numbers=[0, 2, 4, 6, 8], x_label=r"\omega")
        n_tracker = ValueTracker(2)

        def spike():
            n = n_tracker.get_value()
            p0, p1 = ax.c2p(0, 0), ax.c2p(1 / n, n)
            return Rectangle(width=max(p1[0] - p0[0], 1e-3), height=max(p1[1] - p0[1], 1e-3),
                             fill_color=self.color, fill_opacity=0.4, stroke_color=self.color,
                             stroke_width=2).move_to(p0, aligned_edge=DL)

        live = always_redraw(spike)
        tag = always_redraw(lambda: kit.math_label(
            rf"n={int(round(n_tracker.get_value()))},\ \mathbb{{E}}[X_n]=1",
            size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(0.45, 7.2), RIGHT, 0.05))
        note = kit.prose(r"$\Omega=(0,1)$, $P$ uniform. On $(0,1/n)$, height $n$. $X_n(\omega)\to 0$ for every "
                         r"$\omega$, yet $\mathbb{E}[X_n]=1$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=4.8)
        row = VGroup(VGroup(ax, live, tag), note).arrange(RIGHT, buff=0.55)
        col = VGroup(f, row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.tell(
            "Fatou's lemma: for non-negative X n, the expectation of the limit inferior is at most the limit "
            "inferior of the expectations. "
            "The inequality can be strict. "
            "Take ω uniform on 0 to 1, and let X n be n on the interval from 0 to 1 over n, and 0 elsewhere. "
            "As n grows, the spike narrows at the left edge and grows taller. "
            "It is 0 at every fixed ω once 1 over n has dropped below it. "
            "Each X n still has expectation n times 1 over n, which is 1. "
            "So the left side is 0 and the right side is 1. "
            "The mass escapes upwards onto a vanishing set."
        ) as t:
            self.play(Write(f), Create(ax), run_time=1.2)
            t.wait_until("Take ω uniform")
            self.add(live, tag)
            self.play(FadeIn(live), FadeIn(tag), run_time=0.6)
            t.wait_until("As n grows")
            self.play(n_tracker.animate.set_value(8), run_time=t.until("It is 0 at") + 1.0, rate_func=smooth)
            t.wait_until("Each X n still")
            self.play(FadeIn(note), run_time=0.8)

    def dominated(self):
        self.slide("dominated", "Dominated convergence",
                   book_section="s-three-theorems-about-swapping-limits-and-expectations")
        f = kit.formula(
            r"X_n\to X\ \text{a.s.},\quad |X_n|\le Y\in L^1 \quad\Longrightarrow\quad "
            r"\mathbb{E}[X_n]\to\mathbb{E}[X]",
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([0, 1.1, 0.25], [-1.3, 1.3, 0.5], width=7.2, height=3.0, x_numbers=[0, 0.5, 1],
                      y_numbers=[-1, 0, 1], decimals=1)
        # Oscillating but dominated by Y=1
        Yp = DashedLine(ax.c2p(0, 1), ax.c2p(1, 1), color=th.INK_4, stroke_width=2)
        Ym = DashedLine(ax.c2p(0, -1), ax.c2p(1, -1), color=th.INK_4, stroke_width=2)
        yl = kit.math_label(r"\pm Y", size=th.SIZE_LABEL, color=th.INK_4).next_to(ax.c2p(1, 1), RIGHT, 0.1)
        t_tracker = ValueTracker(1)

        def wave():
            n = t_tracker.get_value()
            return ax.plot(lambda x: np.sin(2 * np.pi * n * x) / n,
                           x_range=[0, 1, 0.005], color=self.color, stroke_width=th.STROKE_CURVE)

        live = always_redraw(wave)
        note = kit.prose(r"The dominating $Y$ caps how much mass any $X_n$ can carry. That is exactly what the "
                         r"spike lacked.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=4.8)
        row = VGroup(VGroup(ax, Yp, Ym, yl, live), note).arrange(RIGHT, buff=0.55)
        col = VGroup(f, row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.tell(
            "Dominated convergence: if X n converges almost surely to X, and a single integrable Y dominates "
            "every absolute X n, then the expectations converge to the expectation of X. "
            "The dominating function prevents mass from escaping. "
            "That is exactly the failure mode the spike exhibited. "
            "Finding an integrable dominator is usually the actual content of an application."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("The dominating function")
            self.play(Create(ax), Create(Yp), Create(Ym), FadeIn(yl), run_time=0.9)
            self.add(live)
            self.play(t_tracker.animate.set_value(6), run_time=2.5, rate_func=smooth)
            t.wait_until("Finding an integrable")
            self.play(FadeIn(note), run_time=0.8)

    def lp(self):
        self.slide("lp", "Lp spaces nest on a probability space",
                   book_section="s-l-p-spaces-and-the-inequalities-that-order-them")
        norms = kit.formula(r"\|X\|_p = \big(\mathbb{E}|X|^p\big)^{1/p}", size=th.SIZE_MATH_SMALL)
        hold = kit.callout(
            "theorem",
            kit.formula(r"\mathbb{E}|XY|\le \|X\|_p\|Y\|_q,\qquad \tfrac1p+\tfrac1q=1",
                        size=th.SIZE_MATH_SMALL),
            self.tier, title="Hölder", width=6.0,
        )
        mink = kit.callout(
            "theorem",
            kit.formula(r"\|X+Y\|_p \le \|X\|_p + \|Y\|_p", size=th.SIZE_MATH_SMALL),
            self.tier, title="Minkowski", width=6.0,
        )
        nest = kit.formula(r"q\ge p\ge 1 \implies \|X\|_p\le\|X\|_q \implies L^q\subseteq L^p",
                           size=th.SIZE_MATH_SMALL, color=self.color)
        tab = kit.table(
            [[r"$1$", "$1$"], [r"$2$", r"$\sqrt{2}\approx 1.41$"], [r"$4$", r"$24^{1/4}\approx 2.21$"]],
            header=[r"$p$", r"$\|X\|_p$ for $X\sim\mathrm{Exp}(1)$"],
            align=["c", "c"],
        )
        note = kit.prose(r"Finite variance is stronger than a finite mean here: $L^2\subseteq L^1$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=5.5)
        top = VGroup(norms, VGroup(hold, mink).arrange(RIGHT, buff=0.35)).arrange(DOWN, buff=0.4)
        bottom = VGroup(nest, VGroup(tab, note).arrange(RIGHT, buff=0.5)).arrange(DOWN, buff=0.4)
        col = VGroup(top, bottom).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.tell(
            "Write the L p norm as the p-th root of E of absolute X to the p. "
            "Hölder's inequality bounds the expectation of a product by a product of norms. "
            "Minkowski's inequality is the triangle inequality that makes the L p norm a genuine norm. "
            "On a probability space, Jensen shows that a larger p gives a larger norm, so L q sits inside "
            "L p when q is at least p. "
            "Finite variance is a stronger condition than a finite mean, for exactly this reason."
        ) as t:
            self.play(Write(norms), run_time=1.0)
            t.wait_until("Hölder's inequality")
            self.play(FadeIn(hold, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Minkowski's inequality")
            self.play(FadeIn(mink, shift=UP * 0.1), run_time=0.8)
            t.wait_until("On a probability space")
            self.play(Write(nest), FadeIn(tab), FadeIn(note), run_time=1.4)

    def ui(self):
        self.slide("ui", "Uniform integrability", book_section="s-uniform-integrability")
        f = kit.formula(
            r"\sup_n\mathbb{E}\!\big[|X_n|\,\mathbf{1}\{|X_n|>M\}\big]\to 0 \text{ as } M\to\infty",
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([0, 8, 1], [0, 1.1, 0.25], width=7.0, height=2.8, x_numbers=[0, 2, 4, 6, 8],
                      y_numbers=[0, 1], x_label=r"M")
        # 0.5 tick number by hand: kit decimals apply to both axes, and x is in whole numbers
        half = kit.math_label("0.5", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, 0.5), LEFT, 0.14)
        ax.add(half)
        # Tail mass curves for several n, all dropping as M grows
        curves = VGroup()
        for i, rate in enumerate([0.8, 1.0, 1.4]):
            curves.add(ax.plot(lambda x, r=rate: np.exp(-r * x), x_range=[0, 8],
                               color=self.colors[i], stroke_width=2.5))
        M = ValueTracker(1.5)
        cut = always_redraw(lambda: kit.vline(ax, M.get_value(), 1.05, color=th.BAD))
        band = always_redraw(lambda: Rectangle(
            width=max(ax.c2p(8, 0)[0] - ax.c2p(M.get_value(), 0)[0], 1e-3),
            height=ax.c2p(0, 1)[1] - ax.c2p(0, 0)[1],
            fill_color=th.BAD, fill_opacity=0.12, stroke_width=0,
        ).move_to(ax.c2p(M.get_value(), 0), aligned_edge=DL))
        note = kit.prose(r"No single $X_n$ may hide unbounded expectation in its own tail. A dominating $Y$ "
                         r"suffices for UI, but UI is strictly weaker. With $X_n\to X$ in probability, UI is "
                         r"exactly what gives $\mathbb{E}|X_n-X|\to 0$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=5.0)
        row = VGroup(VGroup(ax, curves, band, cut), note).arrange(RIGHT, buff=0.5)
        col = VGroup(f, row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.tell(
            "The condition that controls expectations under convergence in probability is uniform "
            "integrability. "
            "The family's truncated absolute expectations, beyond a level M, must tend to zero as M goes to "
            "infinity, uniformly in n. "
            "No single X n is allowed to hide unbounded expectation out in its own tail. "
            "A single dominating Y is enough for uniform integrability, but not necessary. "
            "With convergence in probability, uniform integrability is exactly what gives L 1 convergence: "
            "the expected absolute gap between X n and X tends to zero. "
            "Uniform integrability is the sharper condition underneath dominated convergence."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("The family's truncated")
            self.play(Create(ax), *[Create(c) for c in curves], run_time=1.0)
            self.add(band, cut)
            self.play(M.animate.set_value(5.5), run_time=2.2, rate_func=smooth)
            t.wait_until("A single dominating")
            self.play(FadeIn(note), run_time=0.8)

    def characteristic(self):
        self.slide("characteristic", "Characteristic functions always exist",
                   book_section="s-characteristic-functions-and-the-moment-problem")
        f = kit.formula(r"\varphi_X(t) = \mathbb{E}\!\left[e^{itX}\right]", size=th.SIZE_MATH)
        why = kit.prose(r"$|e^{itX}|=1$ for every real $t$, so $|\varphi_X(t)|\le 1$ with no tail assumption.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=None)
        props = kit.bullets(
            [
                r"Derivative property: $\varphi^{(k)}(0)=i^k\mathbb{E}[X^k]$ when the moment exists.",
                r"Product over independent sums: $\varphi_{X+Y}=\varphi_X\varphi_Y$.",
                r"Uniqueness: $\varphi_X$ determines the distribution of $X$.",
                r"Lévy continuity: $X_n\xrightarrow{d}X$ iff $\varphi_{X_n}(t)\to\varphi_X(t)$ with continuity "
                r"at 0.",
            ],
            size=th.SIZE_SMALL,
            width=12.2,
            buff=0.28,
        )
        col = VGroup(f, why, props).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.tell(
            "Replace the moment generating function with the characteristic function: E of e to the i t X. "
            "Because the complex exponential has absolute value 1, the characteristic function is bounded by 1 "
            "for every random variable, with no exception. "
            "It inherits the derivative property and the product rule over independent sums. "
            "Uniqueness still holds: the characteristic function determines the distribution. "
            "And Lévy's continuity theorem turns convergence in distribution into pointwise convergence of "
            "ordinary complex-valued functions."
        ) as t:
            self.play(Write(f), FadeIn(why), run_time=1.4)
            for i, cue in enumerate(["It inherits", "Uniqueness still", "And Lévy"]):
                t.wait_until(cue)
                # show props 0 then 1 together on first cue; then 2; then 3
                if i == 0:
                    self.play(FadeIn(props[0], shift=RIGHT * 0.1), FadeIn(props[1], shift=RIGHT * 0.1),
                              run_time=0.8)
                else:
                    self.play(FadeIn(props[i + 1], shift=RIGHT * 0.1), run_time=0.6)

    def moment_problem(self):
        self.slide("moment-problem", "Moments need not determine the law",
                   book_section="s-characteristic-functions-and-the-moment-problem")
        ax = kit.axes([0, 6, 1], [0, 0.7, 0.2], width=6.5, height=2.8, x_numbers=[0, 1, 2, 3, 4, 5],
                      show_y_axis=False)
        # lognormal-ish density
        dens = kit.density(ax, lambda x: stats.lognorm.pdf(x, s=1.0) if x > 0 else 0.0,
                           x_range=[0.05, 6], color=self.color, fill_opacity=0.18)
        # perturbed "ghost" density (schematic)
        pert = ax.plot(lambda x: stats.lognorm.pdf(x, s=1.0) * (1 + 0.25 * np.sin(2 * np.pi * np.log(max(x, 0.05)))),
                       x_range=[0.05, 6, 0.02], color=self.colors[1], stroke_width=th.STROKE_CURVE)
        key = kit.legend([(r"\text{lognormal}", self.color), (r"\text{Heyde perturbation}", self.colors[1])])
        key.move_to(ax.c2p(5.8, 0.65), aligned_edge=UR)
        f = kit.formula(r"\mathbb{E}[X^n]=\exp(n^2/2)\ \text{for standard lognormal}", size=th.SIZE_MATH_SMALL)
        car = kit.prose(r"Carleman's condition $\sum_k(\mathbb{E}[X^{2k}])^{-1/(2k)}=\infty$ is sufficient for "
                        r"moment determinacy. The lognormal fails it.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=5.5)
        warn = kit.callout(
            "warning",
            r"Method-of-moments fitting can leave a genuine ambiguity, not only finite-sample error.",
            self.tier, width=5.5, size=th.SIZE_SMALL,
        )
        right = VGroup(f, car, warn).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, dens, pert, key), right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.tell(
            "A separate question is whether the moments themselves determine the distribution. "
            "They need not. "
            "A distribution is moment-indeterminate when a different distribution shares every integer moment. "
            "Heyde exhibited such a family for the lognormal: modulate the density by a bounded periodic "
            "perturbation, and every moment stays the same. "
            "Carleman's condition is sufficient for determinacy, and the lognormal fails it. "
            "Fitting by matching moments can leave a genuine ambiguity about which law generated the data."
        ) as t:
            self.play(Create(ax), FadeIn(dens), FadeIn(key), run_time=1.0)
            t.wait_until("A distribution is")
            self.play(Write(f), run_time=1.0)
            t.wait_until("Heyde exhibited")
            self.play(Create(pert), run_time=1.2)
            t.wait_until("Carleman's condition")
            self.play(FadeIn(car), run_time=0.8)
            t.wait_until("Fitting by matching")
            self.play(FadeIn(warn), run_time=0.8)

    def no_mgf(self):
        self.slide("no-mgf", "Every moment, and still no MGF",
                   book_section="s-where-the-conditions-bite")
        ks = np.arange(1, 11)
        terms = np.exp(ks ** 2 / 2) * 0.1 ** ks / np.array([math.factorial(int(k)) for k in ks])
        logs = np.log10(terms)
        base = -2.5
        f = kit.formula(r"\mathbb{E}[X^k]=e^{k^2/2},\qquad \text{term}_k=\mathbb{E}[X^k]\,\frac{t^k}{k!}",
                        size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0.4, 10.6, 1], [base, 6, 1], width=6.4, height=3.4, x_numbers=list(range(1, 11)),
                      x_label=r"k")
        ticks = VGroup(*[kit.math_label(tex, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0.4, v), LEFT, 0.14)
                         for v, tex in [(-2, r"10^{-2}"), (0, r"1"), (2, r"10^{2}"), (4, r"10^{4}"), (6, r"10^{6}")]])
        one = DashedLine(ax.c2p(0.4, 0), ax.c2p(10.6, 0), color=th.INK_4, stroke_width=1.5)
        bars = VGroup()
        for k, v in zip(ks, logs):
            p0, p1 = ax.c2p(k - 0.32, base), ax.c2p(k + 0.32, v)
            color = self.color if v < 0 else th.BAD
            bars.add(Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=color, fill_opacity=0.45,
                               stroke_color=color, stroke_width=1.5).move_to((p0 + p1) / 2))
        vals = {4: "0.012", 8: "19.6", 10: r"1.4\times10^{5}"}
        tags = VGroup(*[kit.math_label(vals[k], size=th.SIZE_LABEL - 2, color=th.INK_2)
                        .next_to(bars[k - 1], UP, 0.08) for k in (4, 8, 10)])
        tl = kit.math_label(r"t=0.1", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0.8, 5.6), RIGHT, 0.05)
        plot = VGroup(ax, ticks, one, bars, tags, tl)
        left = VGroup(f, plot).arrange(DOWN, buff=0.4)
        note = kit.prose(
            r"The series $\sum_k \mathbb{E}[X^k]\,t^k/k!$ shrinks, then explodes. It diverges for every $t\neq 0$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=5.0,
        )
        box = kit.callout(
            "warning",
            r"A finite moment generating function is a strong extra condition. The lognormal has every moment "
            r"and no $M_X$ on any interval around zero.",
            self.tier, width=5.0, size=th.SIZE_SMALL,
        )
        right = VGroup(note, box).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.tell(
            "The standard lognormal has every moment finite. "
            "The k-th moment is e to the k squared over 2. "
            "The first moment is about 1.65. "
            "The fourth is about 2981. "
            "The eighth is already about 7.9 times 10 to the 13. "
            "The moment generating function would be the series of those moments, times t to the k, over k factorial. "
            "At t equals 0.1 the terms shrink at first. "
            "By k equals 8 the term is about 20, and by k equals 10 it is about 140,000. "
            "The series diverges for every t not equal to zero. "
            "So the lognormal has no moment generating function on any interval around zero, even though every "
            "moment exists."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("The moment generating function would")
            self.play(Create(ax), FadeIn(ticks), Create(one), FadeIn(tl), run_time=1.0)
            t.wait_until("At t equals")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars[:7]], lag_ratio=0.25),
                      FadeIn(tags[0]), run_time=2.0)
            t.wait_until("By k equals 8")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars[7:]], lag_ratio=0.4),
                      FadeIn(tags[1]), FadeIn(tags[2]), run_time=1.8)
            t.wait_until("The series diverges")
            self.play(FadeIn(note), run_time=0.8)
            t.wait_until("So the lognormal")
            self.play(FadeIn(box), run_time=0.8)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"Monotone convergence needs monotonicity, not only non-negativity. The spike is the witness.",
                r"Dominated convergence needs an integrable dominator — usually the hypothesis you have to "
                r"check.",
                r"Absence of an MGF does not mean expectations are unavailable; only that this route is closed.",
                r"The moment sequence alone is not the distribution, unless Carleman (or an equivalent) holds.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.36,
        )
        self.place(items, "top-left")
        with self.tell(
            "Four places the conditions bite. "
            "Monotone convergence needs monotonicity, not only non-negativity. The spike is non-negative and "
            "non-monotone, and Fatou is strict there. "
            "Dominated convergence needs an integrable dominator, and finding one is usually the actual work. "
            "Absence of a moment generating function does not mean expectations are unavailable, only that "
            "this particular route is closed. "
            "And the moment sequence alone is not the distribution, unless Carleman's condition or an "
            "equivalent holds."
        ) as t:
            for i, cue in enumerate(["Monotone convergence needs", "Dominated convergence needs",
                                     "Absence of a moment", "And the moment sequence"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.55)
