"""Chapter 15, postgraduate tier: factorisation, minimality, completeness, Basu, Cramér-Rao, likelihood.

Teaches from content/chapters/15-sufficiency-and-data-reduction/postgrad.md.
Numbers (checked with numpy and scipy):

- Uniform(0, 1), n = 10, 4,000 samples (seed 1551): (n+1)/n X_(n) has mean
  0.997 and variance 0.0087, against theta^2 / (n(n+2)) = 1/120 = 0.0083;
  the unbiased 2 X-bar has mean 0.994 and variance 0.0330, against
  theta^2 / (3n) = 1/30 = 0.0333.
- Basu: 600 normal samples of n = 10 (seed 1552); the sample correlation of
  X-bar and S^2 is 0.02.
- Likelihood principle: 3 heads in 12 tosses. Fixed n = 12: P(X <= 3 | p =
  1/2) = 0.0730. Toss until the 3rd head, which took 12 tosses: P(N >= 12 |
  p = 1/2) = P(Binomial(11, 1/2) <= 2) = 0.0327. Both likelihoods are
  proportional to p^3 (1-p)^9 (constants 220 and 55).
- Rates: theta^2 / (n(n+2)) is 1/3, 1/120, 1/10200 at n = 1, 10, 100, while
  theta^2 / (3n) is 1/3, 1/30, 1/300.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

EXTRA_SAY = [
    ("Lehmann-Scheffé", "Layman Sheffay"),
    ("Cramér-Rao", "Crah-mair Rao"),
    ("Fisher-Neyman", "Fisher Nayman"),
    ("Radon-Nikodym", "Radon Nikodim"),
    ("Basu", "Bah-soo"),
    ("σ-field", "sigma field"),
    ("τ", "tau"),
]


def voiced(text: str) -> str:
    out = []
    for sentence in split_sentences(text):
        for a, b in EXTRA_SAY:
            sentence = sentence.replace(a, b)
        v = spoken(sentence)
        out.append(v[:1].upper() + v[1:])
    return " ".join(out)


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in EXTRA_SAY):
            say = voiced(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Sufficiency and data reduction, as theorems. How much of your data can you throw away and lose "
                "nothing?"
            )
        )
        self.where_it_stops()
        self.sigma_field()
        self.factorisation()
        self.factorisation_proof()
        self.minimal()
        self.completeness()
        self.lehmann_scheffe()
        self.uniform_best()
        self.basu()
        self.cramer_rao()
        self.likelihood_principle()
        self.faster_than_bound()
        self.cautions()
        self.closing_slide(
            [
                r"Factorisation: $f_\theta = g_\theta(T)\,h$; $g_\theta$ cancels from the conditional law.",
                r"Minimal: $f_\theta(x)/f_\theta(y)$ free of $\theta$ exactly when $T(x) = T(y)$.",
                r"Complete and sufficient: Rao-Blackwell gives the unique best unbiased estimator.",
                r"Regular models: $\operatorname{Var}(W) \ge [\tau'(\theta)]^2 / I_n(\theta)$.",
            ],
            narration=(
                "Here is what to keep. In the factorisation theorem, the factor that carries θ cancels from the "
                "conditional law, which is why sufficiency and factorisation are the same thing. "
                "Minimality is read off the likelihood ratio. "
                "Completeness upgrades Rao-Blackwell from no worse to the unique best unbiased estimator, and "
                "Basu turns it into independence. "
                "Cramér-Rao bounds every unbiased estimator in a regular model, and the uniform shows what "
                "happens without regularity. "
                "The next chapter asks how wrong a single best number might be."
            ),
            stepping_up=(
                "The research lecture asks what sufficiency means without a likelihood to factorise: learned "
                "representations, approximate sufficiency, and the information bottleneck."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def where_it_stops(self):
        self.slide("where-it-stops", "Where the undergraduate argument stops", book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"Sufficiency through a $\theta$-free conditional law; factorisation $f(x;\theta) = g(T(x),\theta)h(x)$, "
            r"used but not proved; Rao-Blackwell: $\mathbb{E}[W\mid T]$ is unbiased and no worse than $W$.",
            self.tier,
            title="Already established",
            width=12.6,
            size=th.SIZE_SMALL,
        )
        head = kit.label("This lecture adds", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        gaps = kit.bullets(
            [
                r"A proof of the factorisation theorem, and a test for minimality.",
                r"Completeness: from \textit{no worse} to \textit{the unique best} unbiased estimator.",
                r"Two outside bounds: Cramér-Rao, and the likelihood principle.",
            ],
            size=th.SIZE_BODY,
            width=12.0,
            marker_color=self.color,
        )
        col = VGroup(known, VGroup(head, gaps).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The undergraduate lecture defined sufficiency through a conditional distribution that does not "
            "depend on θ, used the factorisation theorem without proving it, and showed that Rao-Blackwell "
            "never makes an unbiased estimator worse. "
            "This lecture proves the factorisation theorem and gives a test for which sufficient statistic is "
            "smallest. "
            "It adds completeness, which turns no worse into the unique best. "
            "And it adds two results that bound the enterprise from outside: the Cramér-Rao bound, and the "
            "likelihood principle."
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=1.0)
            t.wait_until("This lecture proves")
            self.play(FadeIn(head), FadeIn(gaps[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("It adds completeness")
            self.play(FadeIn(gaps[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("And it adds two")
            self.play(FadeIn(gaps[2], shift=RIGHT * 0.15), run_time=0.6)

    def sigma_field(self):
        self.slide("sigma-field", "Sufficiency without a density", book_section="s-sufficiency-as-a-sigma-field-statement")
        box = kit.callout(
            "definition",
            r"Let $\mathcal P = \{P_\theta : \theta \in \Theta\}$ on $(\mathcal X, \mathcal A)$, and let "
            r"$\mathcal T \subseteq \mathcal A$ be the $\sigma$-field generated by $T$. Then $T$ is \textbf{sufficient} "
            r"if, for every $A \in \mathcal A$, some version of $P_\theta(A \mid \mathcal T)$ is the same function "
            r"of the outcome for every $\theta$.",
            self.tier,
            width=12.4,
            size=th.SIZE_SMALL,
        )
        pic = VGroup()
        cells = VGroup(*[Rectangle(width=1.6, height=1.3, stroke_color=th.INK_4, stroke_width=2) for _ in range(5)])
        cells.arrange(RIGHT, buff=0)
        r = kit.rng(1501)
        pts = VGroup()
        for c in cells:
            for _ in range(6):
                pts.add(Dot(c.get_center() + np.array([r.uniform(-0.6, 0.6), r.uniform(-0.45, 0.45), 0]),
                            radius=0.05, color=self.colors[1]))
        lab = kit.prose(r"Each cell is an event $\{T = t\}$. Within a cell, the conditional law is the same for every "
                        r"$\theta$; only the cell's own probability moves.", size=th.SIZE_SMALL, color=th.INK_3,
                        width=11.0)
        pic = VGroup(VGroup(cells, pts), lab).arrange(DOWN, buff=0.35)
        col = VGroup(box, pic).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "First, restate sufficiency so it no longer needs a density. "
            "Take the σ-field generated by the statistic T. "
            "T is sufficient if every event has a version of its conditional probability, given that σ-field, "
            "that is the same function of the outcome for every θ. "
            "Picture the sample space cut into the cells where T is constant. "
            "Inside each cell, how the probability is spread does not depend on θ; only the weight of each cell "
            "moves. "
            "Conditional expectation is defined for any probability measure, so this makes sense even with no "
            "dominating measure at all."
        ) as t:
            t.wait_until("Take the σ-field")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Picture the sample")
            self.play(Create(cells), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.02), run_time=1.0)
            t.wait_until("Inside each cell")
            self.play(FadeIn(lab), run_time=0.8)
            self.play(*[c.animate.set_fill(self.color, opacity=o) for c, o in zip(cells, [0.05, 0.2, 0.35, 0.2, 0.08])],
                      run_time=1.0)
            self.play(*[c.animate.set_fill(self.color, opacity=o) for c, o in zip(cells, [0.3, 0.2, 0.1, 0.06, 0.03])],
                      run_time=1.0)

    def factorisation(self):
        self.slide("factorisation", "The factorisation theorem",
                   book_section="s-the-factorisation-theorem-proved-in-the-dominated-case")
        body = VGroup(
            kit.prose(r"Suppose $\mathcal P$ is dominated by a $\sigma$-finite $\mu$, with densities "
                      r"$f_\theta = dP_\theta/d\mu$. Then $T$ is sufficient if and only if there are $g_\theta \ge 0$ "
                      r"and $h \ge 0$, with $h$ free of $\theta$, such that", size=th.SIZE_SMALL, width=11.2),
            kit.formula(r"f_\theta(x) = g_\theta\big(T(x)\big)\,h(x) \quad \text{for } \mu\text{-almost every } x "
                        r"\text{ and every } \theta.", size=th.SIZE_MATH_SMALL, color=self.color),
        ).arrange(DOWN, buff=0.35)
        box = kit.callout("theorem", body, self.tier, title="Theorem (Fisher-Neyman)", width=12.4)
        note = kit.prose(r"The discrete case carries the whole argument. The general dominated case replaces sums "
                         r"by a Radon-Nikodym argument, the Halmos-Savage extension, with the same mechanism.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        col = VGroup(box, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Here is the Fisher-Neyman factorisation theorem. "
            "Suppose the family is dominated by a σ-finite measure, so every member has a density. "
            "Then T is sufficient exactly when each density splits into a factor that depends on the data only "
            "through T, times a factor h that does not involve θ. "
            "The discrete case carries the whole argument. "
            "The general case replaces sums by a Radon-Nikodym argument, but the mechanism is identical."
        ) as t:
            self.play(FadeIn(box.panel), FadeIn(box[1]), FadeIn(box.tag), run_time=0.6)
            t.wait_until("Suppose the family")
            self.play(FadeIn(body[0]), run_time=1.0)
            t.wait_until("Then T is sufficient")
            self.play(Write(body[1]), run_time=1.6)
            t.wait_until("The discrete case")
            self.play(FadeIn(note), run_time=0.8)

    def factorisation_proof(self):
        self.slide("factorisation-proof", "Why it holds: g cancels",
                   book_section="s-the-factorisation-theorem-proved-in-the-dominated-case")
        f = kit.formula(r"P_\theta(X = x \mid T = t)", r"=", r"\frac{f_\theta(x)}{\sum_{y:\,T(y)=t} f_\theta(y)}",
                        r"=", r"\frac{g_\theta(t)\,h(x)}{g_\theta(t)\sum_{y:\,T(y)=t} h(y)}", r"=",
                        r"\frac{h(x)}{\sum_{y:\,T(y)=t} h(y)}", size=th.SIZE_MATH_SMALL - 2)
        f[6].set_color(self.color)
        frac = f[4]
        s1 = Line(frac.get_corner(UL) + RIGHT * 0.0 + DOWN * 0.05, frac.get_corner(UL) + RIGHT * 0.95 + DOWN * 0.35,
                  color=th.BAD, stroke_width=3)
        s2 = Line(frac.get_corner(DL) + UP * 0.38, frac.get_corner(DL) + RIGHT * 0.95 + UP * 0.05, color=th.BAD,
                  stroke_width=3)
        lab1 = kit.prose(r"\textbf{If.} For any $x$ with $T(x) = t$:", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        lab2 = kit.prose(r"\textbf{Only if.} Sufficiency makes the first factor free of $\theta$:", size=th.SIZE_SMALL,
                         color=th.INK_2, width=None)
        g = kit.formula(r"f_\theta(x)", r"=", r"P_\theta\big(X = x \mid T = T(x)\big)", r"\cdot",
                        r"P_\theta\big(T = T(x)\big)", size=th.SIZE_MATH_SMALL - 2)
        bh = Brace(g[2], DOWN, color=self.colors[1])
        bg = Brace(g[4], DOWN, color=self.color)
        th_ = kit.math_label("h(x)", size=th.SIZE_LABEL, color=self.colors[1]).next_to(bh, DOWN, buff=0.1)
        tg = kit.math_label(r"g_\theta(T(x))", size=th.SIZE_LABEL, color=self.color).next_to(bg, DOWN, buff=0.1)
        col = VGroup(lab1, f, lab2, VGroup(g, bh, bg, th_, tg)).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        f.shift(RIGHT * 0.3)
        self.place(col)
        s1.move_to(frac.get_corner(UL) + np.array([0.48, -0.2, 0]))
        s2.move_to(frac.get_corner(DL) + np.array([0.48, 0.2, 0]))
        with self.narrate(
            "In the discrete case the proof is a few lines. "
            "Suppose the factorisation holds, and take any x with T of x equal to t. "
            "The conditional probability of x given T is its density over the sum of the densities in the same "
            "cell. "
            "Factor every term. "
            "The g factor is the same throughout the cell, so it cancels, and what is left involves only h: no θ. "
            "Conversely, if T is sufficient, write the density as the conditional probability of x given its "
            "own T, times the probability of that T. "
            "The first factor is θ-free by sufficiency: that is h. "
            "The second depends on x only through T: that is g."
        ) as t:
            t.wait_until("Suppose the factorisation")
            self.play(FadeIn(lab1), run_time=0.5)
            t.wait_until("The conditional probability")
            self.play(Write(f[0:3]), run_time=1.4)
            t.wait_until("Factor every")
            self.play(FadeIn(f[3:5]), run_time=0.9)
            t.wait_until("The g factor")
            self.play(Create(s1), Create(s2), run_time=0.6)
            self.play(FadeIn(f[5:]), run_time=0.9)
            t.wait_until("Conversely")
            self.play(FadeIn(lab2), Write(g), run_time=1.4)
            t.wait_until("The first factor")
            self.play(GrowFromCenter(bh), FadeIn(th_), run_time=0.7)
            t.wait_until("The second depends")
            self.play(GrowFromCenter(bg), FadeIn(tg), run_time=0.7)

    def minimal(self):
        self.slide("minimal", "Minimality from the likelihood ratio",
                   book_section="s-minimal-sufficiency-by-a-likelihood-ratio-criterion")
        box = kit.callout(
            "theorem",
            r"If $f_\theta(x)/f_\theta(y)$ is constant in $\theta$ exactly when $T(x) = T(y)$, then $T$ is minimal "
            r"sufficient.",
            self.tier,
            width=12.4,
            size=th.SIZE_SMALL,
        )
        d = kit.Derivation(
            [
                r"S \text{ sufficient} &\Rightarrow f_\theta(x) = g_\theta(S(x))\,h(x)",
                r"S(x) = S(y) &\Rightarrow \frac{f_\theta(x)}{f_\theta(y)} = \frac{h(x)}{h(y)} \text{ free of } \theta",
                r"&\Rightarrow T(x) = T(y), \text{ so } T \text{ is a function of } S",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.4,
        )
        ex = kit.bullets(
            [
                r"Normal, $(\mu, \sigma^2)$ unknown: constant exactly when $(\sum x_i, \sum x_i^2) = (\sum y_i, "
                r"\sum y_i^2)$. So $(\bar X, S^2)$ is minimal; no one number can be.",
                r"Uniform$(0, \theta)$: constant exactly when $\max_i x_i = \max_i y_i$. So $\max_i X_i$ is minimal.",
            ],
            size=th.SIZE_SMALL,
            width=12.2,
        )
        col = VGroup(box, d, ex).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        d.shift(RIGHT * 0.4)
        self.place(col)
        with self.narrate(
            "Which sufficient statistic is smallest? Look at the likelihood ratio of two samples. "
            "If that ratio is free of θ exactly when T agrees, then T is minimal sufficient. "
            "Here is why. "
            "Take any sufficient S and factorise. "
            "If two samples share the same S, the g factors cancel in the ratio, which is then free of θ. "
            "By hypothesis that forces T to agree, so T is a function of S. "
            "For the normal model the ratio is constant exactly when the sum and the sum of squares agree, so "
            "the pair is minimal and no single number can be. "
            "For the uniform it is constant exactly when the maxima agree."
        ) as t:
            t.wait_until("If that ratio")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Take any sufficient")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("If two samples")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("By hypothesis")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("For the normal model")
            self.play(FadeIn(ex[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("For the uniform")
            self.play(FadeIn(ex[1], shift=RIGHT * 0.15), run_time=0.7)

    def completeness(self):
        self.slide("completeness", "Completeness and Lehmann-Scheffé",
                   book_section="s-completeness-and-the-lehmann-scheff-theorem")
        defn = kit.callout(
            "definition",
            r"$T$ is \textbf{complete} if $\mathbb{E}_\theta[g(T)] = 0$ for all $\theta$ implies "
            r"$P_\theta(g(T) = 0) = 1$ for all $\theta$: no non-trivial function of $T$ is an unbiased estimator of "
            r"zero.",
            self.tier,
            width=12.4,
            size=th.SIZE_SMALL,
        )
        thm = kit.callout(
            "theorem",
            r"If $T$ is complete and sufficient, and $\varphi(T)$ is unbiased for $\tau(\theta)$, then $\varphi(T)$ is "
            r"the \textbf{unique} minimum-variance unbiased estimator of $\tau(\theta)$.",
            self.tier,
            title="Theorem (Lehmann-Scheffé)",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        note = kit.prose(r"Full-rank exponential families have complete sufficient statistics: $\bar X$ is the "
                         r"unique best unbiased estimator of a binomial, Poisson, or known-variance normal mean.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=12.2)
        col = VGroup(defn, thm, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Rao-Blackwell gives something no worse. Completeness gives the best. "
            "A statistic is complete if the only function of it with expectation zero for every θ is zero "
            "itself. "
            "No non-trivial function of T is an unbiased estimator of zero. "
            "The Lehmann-Scheffé theorem then says: if T is complete and sufficient, an unbiased function of T "
            "is the unique minimum-variance unbiased estimator. "
            "Full-rank exponential families have complete sufficient statistics, which is why x̄ is the best "
            "unbiased estimator of a binomial, Poisson, or known-variance normal mean."
        ) as t:
            t.wait_until("A statistic is complete")
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=0.9)
            t.wait_until("The Lehmann-Scheffé")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Full-rank")
            self.play(FadeIn(note), run_time=0.8)

    def lehmann_scheffe(self):
        self.slide("lehmann-scheffe-proof", "Every unbiased road leads to one estimator",
                   book_section="s-completeness-and-the-lehmann-scheff-theorem")
        ws = VGroup(*[kit.math_label(m, size=th.SIZE_BODY, color=th.INK_2) for m in (r"W_1", r"W_2", r"W_3", r"W_4")])
        ws.arrange(DOWN, buff=0.75).move_to(LEFT * 4.6)
        conds = VGroup(*[kit.math_label(rf"\mathbb{{E}}[W_{i + 1} \mid T]", size=th.SIZE_LABEL, color=self.colors[1])
                         for i in range(4)])
        for c, w in zip(conds, ws):
            c.move_to([-1.2, w.get_y(), 0])
        phi = kit.formula(r"\varphi(T)", color=self.color).move_to(RIGHT * 3.0)
        a1 = VGroup(*[Arrow(w.get_right(), c.get_left(), buff=0.15, color=th.INK_4, stroke_width=3,
                            max_tip_length_to_length_ratio=0.12) for w, c in zip(ws, conds)])
        a2 = VGroup(*[
            Arrow(c.get_right(), phi.get_left() + UP * dy, buff=0.12, color=self.color, stroke_width=3,
                  max_tip_length_to_length_ratio=0.1)
            for c, dy in zip(conds, (0.16, 0.05, -0.05, -0.16))
        ])
        l1 = kit.label("Rao-Blackwell: no worse", size=th.SIZE_LABEL, color=th.INK_3)
        l2 = kit.label("completeness: all equal", size=th.SIZE_LABEL, color=self.color)
        caps = VGroup(l1, l2).arrange(RIGHT, buff=1.0)
        diagram = VGroup(ws, conds, phi, a1, a2)
        caps.next_to(diagram, UP, buff=0.28)
        pic = VGroup(diagram, caps)
        steps = kit.prose(r"If $\varphi(T)$ and $\psi(T)$ are both unbiased, $\mathbb{E}_\theta[\varphi(T) - \psi(T)] = "
                          r"0$ for every $\theta$, so completeness forces $\varphi = \psi$ almost surely. Every unbiased "
                          r"$W$ improves to $\mathbb{E}[W\mid T] = \varphi(T)$, so $\operatorname{Var}(W) \ge "
                          r"\operatorname{Var}(\varphi(T))$.", size=th.SIZE_SMALL, color=th.INK_3, width=12.2)
        col = VGroup(pic, steps).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The proof needs one step beyond Rao-Blackwell: uniqueness. "
            "If two functions of T are both unbiased for the same target, their difference has expectation zero "
            "for every θ, so completeness forces them to agree almost surely. "
            "Now start from any unbiased estimator at all. "
            "Rao-Blackwell improves it, weakly, to its conditional expectation given T. "
            "That is an unbiased function of T, so it must be φ of T. "
            "Every road arrives at the same estimator, and every unbiased estimator's variance is at least its "
            "variance."
        ) as t:
            t.wait_until("Now start from")
            self.play(LaggedStart(*[FadeIn(w) for w in ws], lag_ratio=0.15), run_time=0.8)
            t.wait_until("Rao-Blackwell improves")
            self.play(LaggedStart(*[GrowArrow(a) for a in a1], lag_ratio=0.1), FadeIn(conds), FadeIn(l1),
                      run_time=1.2)
            t.wait_until("That is an unbiased")
            self.play(LaggedStart(*[GrowArrow(a) for a in a2], lag_ratio=0.1), FadeIn(phi), FadeIn(l2), run_time=1.2)
            t.wait_until("Every road")
            self.play(FadeIn(steps), run_time=0.9)

    def uniform_best(self):
        self.slide("uniform-best", "The uniform's best unbiased estimator",
                   book_section="s-completeness-and-the-lehmann-scheff-theorem")
        n, reps = 10, 4000
        r = kit.rng(1551)
        x = r.random((reps, n))
        best = (n + 1) / n * x.max(axis=1)
        mean2 = 2 * x.mean(axis=1)
        edges = np.arange(0.3, 1.71, 0.05)
        ax = kit.axes([0.3, 1.7, 0.1], [0, 5.0, 1], width=7.0, height=3.6, show_y_axis=False,
                      x_numbers=[0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6], decimals=1)
        cb, _ = np.histogram(best, bins=edges)
        cm, _ = np.histogram(mean2, bins=edges)
        hb = kit.bars(ax, edges, cb / (reps * 0.05), color=self.color, fill_opacity=0.4)
        hm = kit.bars(ax, edges, cm / (reps * 0.05), color=self.colors[1], fill_opacity=0.3)
        truth = kit.vline(ax, 1.0, 4.9, color=th.INK)
        key = kit.legend([(r"2\bar X", self.colors[1]), (r"\tfrac{n+1}{n}\max_i X_i", self.color)])
        plot = VGroup(key, VGroup(ax, hm, hb, truth)).arrange(DOWN, buff=0.25, aligned_edge=RIGHT)
        rows = [[r"$2\bar X$", rf"${mean2.var():.4f}$", r"$\theta^2/(3n) = 0.0333$"],
                [r"$\frac{n+1}{n}X_{(n)}$", rf"${best.var():.4f}$", r"$\theta^2/(n(n+2)) = 0.0083$"]]
        tab = kit.table(rows, header=["", "simulated", "exact"], align=["l", "r", "r"], size=th.SIZE_SMALL)
        side = VGroup(
            kit.prose(r"Uniform$(0, \theta)$ is not an exponential family, but $\max_i X_i$ is complete, so "
                      r"$\frac{n+1}{n}\max_i X_i$ is the unique best unbiased estimator.", size=th.SIZE_SMALL,
                      color=th.INK_2, width=5.2),
            kit.prose(r"Variances, $\theta = 1$, $n = 10$:", size=th.SIZE_LABEL, color=th.INK_3, width=None),
            tab,
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The uniform on zero to θ is not an exponential family, but its maximum is complete there too. "
            "So the maximum, scaled up by n plus 1 over n to remove its bias, is the unique best unbiased "
            "estimator of θ. "
            "Compare it with another unbiased estimator, twice the sample mean. "
            "With ten observations and θ equal to 1, both centre on 1. "
            "But twice the mean has variance one thirtieth, and the scaled maximum one hundred and twentieth: "
            "four times smaller."
        ) as t:
            self.play(FadeIn(side[0]), run_time=0.9)
            t.wait_until("Compare it")
            self.play(Create(ax), Create(truth), FadeIn(key[0]), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hm], lag_ratio=0.02), run_time=1.2)
            t.wait_until("With ten")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hb], lag_ratio=0.02), FadeIn(key[1]), run_time=1.2)
            t.wait_until("But twice")
            self.play(FadeIn(side[1]), FadeIn(tab), run_time=0.9)

    def basu(self):
        self.slide("basu", "Basu's theorem", book_section="s-basu-s-theorem")
        box = kit.callout(
            "theorem",
            r"If $T$ is complete and sufficient for $\theta$, and $S$ is \textbf{ancillary} (its distribution does not "
            r"depend on $\theta$), then $T$ and $S$ are independent.",
            self.tier,
            title="Theorem (Basu)",
            width=6.4,
            size=th.SIZE_SMALL,
        )
        steps = kit.bullets(
            [
                r"Fix $\sigma^2$ and treat it as known.",
                r"$\bar X$ is complete and sufficient for $\mu$.",
                r"$S^2$ is ancillary for $\mu$.",
                r"So $\bar X \perp S^2$; $\sigma^2$ was arbitrary.",
            ],
            size=th.SIZE_SMALL,
            width=6.2,
        )
        left = VGroup(box, steps).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        r = kit.rng(1552)
        y = r.normal(0, 1, (600, 10))
        xb, s2 = y.mean(axis=1), y.var(axis=1, ddof=1)
        ax = kit.axes([-1, 1, 0.5], [0, 3.6, 1], width=4.8, height=4.0, x_numbers=[-1, 0, 1], y_numbers=[1, 2, 3],
                      x_label=r"\bar X", y_label=r"S^2")
        cloud = kit.scatter(ax, xb, s2, color=self.color, radius=0.03, opacity=0.5)
        cap = kit.prose(rf"$600$ normal samples, $n = 10$: correlation ${np.corrcoef(xb, s2)[0, 1]:.2f}$",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        right = VGroup(VGroup(ax, cloud), cap).arrange(DOWN, buff=0.3)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A statistic is ancillary if its distribution does not depend on θ. "
            "Basu's theorem says that a complete sufficient statistic is independent of every ancillary one. "
            "The standard application needs no integration. "
            "In the normal model, fix σ² and treat it as known. "
            "Then x̄ is complete and sufficient for μ, and S² is ancillary for μ. "
            "So x̄ and S² are independent, and since σ² was arbitrary, that holds throughout the normal family. "
            "Six hundred simulated samples show no pattern at all. "
            "The t-distribution's derivation leans on exactly this independence."
        ) as t:
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.9)
            for i, cue in enumerate(["In the normal model", "Then x̄ is complete", "Then x̄ is complete",
                                     "So x̄ and S²"]):
                if i != 2:
                    t.wait_until(cue)
                self.play(FadeIn(steps[i], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Six hundred")
            self.play(Create(ax), LaggedStart(*[FadeIn(d) for d in cloud], lag_ratio=0.002), FadeIn(cap),
                      run_time=1.6)

    def cramer_rao(self):
        self.slide("cramer-rao", "The Cramér-Rao lower bound", book_section="s-the-cram-r-rao-lower-bound")
        reg = kit.prose(r"\textbf{Regularity.} The support of $f_\theta$ does not depend on $\theta$; $f_\theta$ is "
                        r"differentiable in $\theta$; and $\partial/\partial\theta$ passes inside $\int f_\theta\,d\mu = 1$ "
                        r"and $\int W f_\theta\,d\mu = \mathbb{E}_\theta[W]$.", size=th.SIZE_SMALL, color=th.INK_2,
                        width=12.4)
        d = kit.Derivation(
            [
                r"U &= \textstyle\sum_i \partial_\theta \log f_\theta(X_i), \quad \mathbb{E}_\theta[U] = 0, "
                r"\quad \operatorname{Var}_\theta(U) = nI(\theta) = I_n(\theta)",
                r"\operatorname{Cov}_\theta(W, U) &= \tau'(\theta) \qquad (\text{differentiate } "
                r"\mathbb{E}_\theta[W] = \tau(\theta))",
                r"\operatorname{Cov}(W,U)^2 &\le \operatorname{Var}(W)\operatorname{Var}(U) \qquad (\text{Cauchy-Schwarz})",
                r"\operatorname{Var}_\theta(W) &\ge \frac{[\tau'(\theta)]^2}{I_n(\theta)}",
            ],
            size=th.SIZE_MATH_SMALL - 4,
            buff=0.38,
        )
        eqn = kit.prose(r"Equality when $W - \tau(\theta)$ is proportional to $U$: a full-rank exponential family's "
                        r"natural sufficient statistic, suitably rescaled.", size=th.SIZE_SMALL, color=th.INK_3,
                        width=12.4)
        col = VGroup(reg, d, eqn).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Under regularity conditions, unbiased estimators face a limit no cleverness escapes. "
            "The support must not move with θ, and the derivative must pass inside the integrals for the density "
            "and for the estimator's mean. "
            "Write U for the score of the full sample: mean zero, variance n times the information. "
            "Differentiate the unbiasedness condition, and the covariance of W with U is τ prime. "
            "The Cauchy-Schwarz inequality is the step that carries the whole proof. "
            "Rearranged, the variance of W is at least τ prime squared over the total information. "
            "Equality holds when W minus τ is proportional to the score, which is where an exponential family's "
            "natural sufficient statistic sits."
        ) as t:
            self.play(FadeIn(reg), run_time=0.9)
            t.wait_until("Write U")
            self.play(d.show(0), run_time=1.1)
            t.wait_until("Differentiate the unbiasedness")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The Cauchy-Schwarz")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Rearranged")
            self.play(d.show(3), run_time=1.0)
            self.play(Circumscribe(d.lines[3], color=self.color, buff=0.1), run_time=1.0)
            t.wait_until("Equality holds")
            self.play(FadeIn(eqn), run_time=0.8)

    def likelihood_principle(self):
        self.slide("likelihood-principle", "Same likelihood, different p-values", book_section="s-the-likelihood-principle")
        ax = kit.axes([0, 1, 0.1], [0, 1.1, 0.25], width=5.4, height=3.2, show_y_axis=False,
                      x_numbers=[0, 0.25, 0.5, 0.75, 1.0], decimals=2, x_label="p")
        peak = (0.25**3) * (0.75**9)

        def shape(p):
            return p**3 * (1 - p) ** 9 / peak

        c1 = ax.plot(shape, x_range=[0, 1, 0.005], color=self.color, stroke_width=th.STROKE_CURVE + 3)
        c2 = DashedVMobject(ax.plot(shape, x_range=[0, 1, 0.005], color=self.colors[1], stroke_width=th.STROKE_CURVE),
                            num_dashes=40)
        cap = kit.prose(r"Both likelihoods $\propto p^3(1-p)^9$, rescaled", size=th.SIZE_LABEL, color=th.INK_3,
                        width=None)
        plot = VGroup(cap, VGroup(ax, c1, c2)).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        rows = [
            [r"fixed $n = 12$", r"$\binom{12}{3}p^3(1-p)^9$", r"$P(X \le 3) = 0.073$"],
            [r"until the 3rd head", r"$\binom{11}{2}p^3(1-p)^9$", r"$P(N \ge 12) = 0.033$"],
        ]
        tab = kit.table(rows, header=["Design", "Likelihood", r"$p$-value, $H_0: p = \frac12$"],
                        align=["l", "l", "l"], size=th.SIZE_SMALL)
        box = kit.callout("definition", r"All the evidence about $\theta$ in $x$ lives in $L(\theta \mid x)$: "
                          r"proportional likelihoods should give identical conclusions.", self.tier,
                          title="The likelihood principle", width=12.4, size=th.SIZE_SMALL)
        low = VGroup(plot, tab).arrange(RIGHT, buff=0.5)
        col = VGroup(box, low).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "The likelihood principle says that all the evidence about θ lives in the likelihood function, so "
            "proportional likelihoods should support identical conclusions. "
            "Sufficiency already points this way: the likelihood of a sufficient statistic is proportional to "
            "the full sample's. "
            "Here is the tension with frequentist testing. "
            "One experimenter tosses a coin twelve times and sees three heads. "
            "Another tosses until the third head, which takes twelve tosses. "
            "Both likelihoods are proportional to p cubed times 1 minus p to the ninth. "
            "But the p-values for a fair coin against a smaller p differ: about 0.073 for the first design and "
            "0.033 for the second, and only the second falls below 5 percent. "
            "The reference set of results at least as extreme depends on the design. "
            "Bayesian inference respects the principle; standard frequentist testing does not."
        ) as t:
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.9)
            t.wait_until("One experimenter")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1][:2])),
                      run_time=0.9)
            t.wait_until("Another tosses")
            self.play(FadeIn(VGroup(*tab.cells[2][:2])), run_time=0.7)
            t.wait_until("Both likelihoods")
            self.play(Create(ax), FadeIn(cap), Create(c1), run_time=1.0)
            self.play(Create(c2), run_time=1.0)
            t.wait_until("But the p-values")
            self.play(FadeIn(tab.cells[1][2]), run_time=0.7)
            self.play(FadeIn(tab.cells[2][2]), run_time=0.7)

    def faster_than_bound(self):
        self.slide("faster-than-the-bound", "Without regularity, faster than 1/n",
                   book_section="s-where-the-conditions-bite")
        ax = kit.axes([0, 2, 0.5], [-4, 0, 1], width=6.4, height=3.8, x_numbers=[0, 1, 2], y_numbers=[-4, -3, -2, -1],
                      x_label=r"n", y_label=r"\operatorname{Var}")
        for lab, k in zip(ax.number_labels[:3], ["1", "10", "100"]):
            lab.become(kit.math_label(k, size=th.SIZE_LABEL - 2, color=th.INK_3).move_to(lab))
        for lab, k in zip(ax.number_labels[3:], ["10^{-4}", "10^{-3}", "10^{-2}", "10^{-1}"]):
            lab.become(kit.math_label(k, size=th.SIZE_LABEL - 2, color=th.INK_3).move_to(lab, aligned_edge=RIGHT))
        # Log-log coordinates: x = log10 n, y = log10 variance (theta = 1).
        ns = np.logspace(0, 2, 120)
        slow = VMobject(color=self.colors[1], stroke_width=th.STROKE_CURVE)
        slow.set_points_smoothly([ax.c2p(np.log10(n), np.log10(1 / (3 * n))) for n in ns])
        fast = VMobject(color=self.color, stroke_width=th.STROKE_CURVE)
        fast.set_points_smoothly([ax.c2p(np.log10(n), np.log10(1 / (n * (n + 2)))) for n in ns])
        key = kit.legend([(r"2\bar X:\ \theta^2/(3n)", self.colors[1]),
                          (r"\tfrac{n+1}{n}X_{(n)}:\ \theta^2/(n(n+2))", self.color)])
        plot = VGroup(key, VGroup(ax, slow, fast)).arrange(DOWN, buff=0.3, aligned_edge=RIGHT)
        side = VGroup(
            kit.prose(r"Uniform$(0, \theta)$: the score $\partial_\theta \log(1/\theta) = -1/\theta$ has mean "
                      r"$-1/\theta$, not $0$.", size=th.SIZE_SMALL, color=th.INK_2, width=4.8),
            kit.prose(r"The support moves with $\theta$, so no Cramér-Rao bound applies.", size=th.SIZE_SMALL,
                      color=th.INK_2, width=4.8),
            kit.prose(r"The best unbiased estimator's variance shrinks like $1/n^2$.", size=th.SIZE_SMALL,
                      color=self.color, width=4.8),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Now the conditions bite. "
            "For the uniform on zero to θ, the score of one observation is minus one over θ, and its mean is "
            "minus one over θ, not zero: the direct symptom of a support that moves with θ. "
            "No valid Cramér-Rao bound follows. "
            "On log scales, an estimator with the usual one over n rate falls with slope minus one. "
            "The best unbiased estimator here, the scaled maximum, has variance θ² over n times n plus 2, which "
            "falls like one over n²: the irregularity that breaks the bound also removes its barrier."
        ) as t:
            t.wait_until("For the uniform")
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("No valid")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("On log scales")
            self.play(Create(ax), Create(slow), FadeIn(key[0]), run_time=1.2)
            t.wait_until("The best unbiased")
            self.play(Create(fast), FadeIn(key[1]), run_time=1.2)
            self.play(FadeIn(side[2]), run_time=0.7)

    def cautions(self):
        self.slide("cautions", "Three more conditions that do real work", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Basu needs completeness.} A merely sufficient statistic need not be independent of every "
                r"ancillary one; standard texts give dependent pairs.",
                r"\textbf{Lehmann-Scheffé needs an unbiased estimator to exist.} None exists for $1/p$ with a "
                r"binomial $p$.",
                r"\textbf{Completeness needs full rank.} A curved exponential family can lose completeness while "
                r"its statistic stays sufficient.",
            ],
            size=th.SIZE_BODY,
            width=12.4,
            buff=0.45,
            marker_color=th.BAD,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Three more conditions do real work. "
            "First, Basu's theorem names completeness because it needs it: a merely sufficient statistic need "
            "not be independent of every ancillary one. "
            "Second, Lehmann-Scheffé presumes an unbiased estimator exists. "
            "For one over a binomial p, none does, and completeness cannot manufacture one. "
            "Third, completeness needs full rank. "
            "In a curved exponential family the parameter lives on a lower-dimensional curve, and the same "
            "statistic can stay sufficient while it stops being complete."
        ) as t:
            for i, cue in enumerate(["First, Basu", "Second, Lehmann", "Third, completeness"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.7)
