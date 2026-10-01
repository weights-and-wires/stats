"""Chapter 19, postgraduate tier: exact Neyman-Pearson, Karlin-Rubin, UMPU, trio.

Teaches from content/chapters/19-optimal-tests/postgrad.md. Numbers (checked
with scipy):

- Randomised Neyman-Pearson illustration: X ~ Poisson(lambda), lambda_0 = 2
  against lambda_1 = 4, alpha = 0.05. Lambda(x) = 2^x e^-2 is increasing;
  P_2(X > 5) = 0.0166, P_2(X = 5) = 0.0361, so k = Lambda(5) = 4.33 and
  gamma = (0.05 - 0.0166)/0.0361 = 0.926; size exactly 0.05. Power at
  lambda = 4: 0.360, against 0.215 for the nonrandomised X >= 6 (and
  X >= 5 has size 0.0527 > 0.05).
- Power function of that test: 0.0034, 0.0175, 0.05, 0.177, 0.360, 0.547,
  0.703 at lambda = 1, 1.5, 2, 3, 4, 5, 6 (non-decreasing).
- Two-sided normal mean, shift d in standard errors: upper test Z > 1.645
  has power 0.639 at d = 2 and 0.0001 at d = -2; |Z| > 1.96 has 0.516 at
  d = +-2 and 0.05 at d = 0, with zero slope there.
- Trio, X ~ Binomial(20, p), x = 8, H0: p = 0.2: p_hat = 0.4,
  LR = 2[8 log 2 + 12 log 0.75] = 4.19, Wald = 0.2^2 * 20/0.24 = 3.33,
  score = (8 - 4)^2/3.2 = 5.00; Wald on the logit scale = 4.62;
  chi^2_{1,0.05} = 3.84. l'(0.2) = 25, I(0.2) = 125, I(0.4) = 83.3.
- Boundary: X ~ N(mu, 1), Theta = [0, inf), H0: mu = 0, so
  -2 log lambda = max(Z, 0)^2; 200000 draws with kit.rng(1903): 0.500 at
  zero, P(> 3.84) = 0.025 (exactly P(Z > 1.96) = 0.025).
- Cauchy location, theta_1 = 1 against theta_0 = 0:
  Lambda(x) = (1 + x^2)/(1 + (x - 1)^2), maximum 2.618 at x = 1.618,
  minimum 0.382 at x = -0.618, tending to 1 in both tails.
- Hauck-Donner, X ~ Binomial(20, p), H0: p = 0.5, Wald on the logit scale:
  7.67, 8.69, 8.24 at x = 17, 18, 19, while LR = 10.82, 14.72, 19.79.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

ALPHA = 0.05
L0, L1 = 2.0, 4.0
P_0 = stats.poisson(L0)
GAMMA = (ALPHA - P_0.sf(5)) / P_0.pmf(5)

_FIX = [("H₀", "H nought"), ("H₁", "H one"), ("Θ₀", "theta nought"), ("θ₀", "theta nought"),
        ("θ₁", "theta one"), ("θ₂", "theta two"), ("φ*", "fie star"), ("φ", "fie"), ("Λ", "big lambda"),
        ("γ", "gamma"), ("η", "ayta"), ("ℓ", "ell"), ("Karlin-Rubin", "Karlin Rubin"),
        ("Hauck-Donner", "Hauck Donner"), ("UMPU", "U M P U")]


def voice(text: str) -> str:
    """The spoken form of `text`, with the chapter's symbols read aloud."""
    out = []
    for s in split_sentences(text):
        for a, b in _FIX:
            s = s.replace(a, b)
        out.append(spoken(s))
    return " ".join(out)


def bar(ax, x, h, width, color, opacity):
    p0, p1 = ax.c2p(x - width / 2, 0), ax.c2p(x + width / 2, h)
    return Rectangle(width=p1[0] - p0[0], height=max(p1[1] - p0[1], 1e-3), fill_color=color, fill_opacity=opacity,
                     stroke_color=color, stroke_width=1.5).move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])


def edge_axes(ax):
    """Moves an axis line that would cross the plot's interior to the plot's edge.

    Manim draws each axis through the origin. When the origin is inside the
    plot, the line splits the plot while the kit's tick numbers sit at the
    edge, so this hides that line and draws one along the edge instead.
    """
    (x0, x1), (y0, y1) = ax.x_range[:2], ax.y_range[:2]
    if y0 < 0 < y1:
        ax.x_axis.set_opacity(0)
        ax.add(Line(ax.c2p(x0, y0), ax.c2p(x1, y0), color=th.INK_3, stroke_width=th.STROKE_AXIS))
    if x0 < 0 < x1 and ax.y_axis.get_stroke_opacity() > 0:
        ax.y_axis.set_opacity(0)
        ax.add(Line(ax.c2p(x0, y0), ax.c2p(x0, y1), color=th.INK_3, stroke_width=th.STROKE_AXIS))
    return ax


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kw):
        return super().narrate(text, say=say or voice(text), **kw)

    def construct(self):
        self.title_slide(
            narration=(
                "Optimal tests, made exact. Among all tests with the same error rate, which one is the most "
                "powerful?"
            )
        )
        self.where_it_stops()
        self.randomised_np()
        self.karlin_rubin()
        self.monotone_power()
        self.exponential_families()
        self.no_two_sided()
        self.umpu()
        self.trio()
        self.trio_numbers()
        self.boundary()
        self.cauchy_hauck()
        self.closing_slide(
            [
                r"Randomise on $\{\Lambda = k\}$: the lemma holds exactly, and $\phi^*$ is essentially unique.",
                r"Karlin-Rubin: a monotone likelihood ratio gives a UMP one-sided test.",
                r"Two-sided: no UMP test; restrict to unbiased tests for a UMPU one.",
                r"LR, Wald, score: one limit, different finite-$n$ behaviour; Wilks needs an interior $\theta_0$.",
            ],
            narration=(
                "Here is what to keep. Randomising on the boundary makes the Neyman-Pearson lemma exact, and the "
                "most powerful test is essentially unique. "
                "Karlin-Rubin turns a monotone likelihood ratio into a uniformly most powerful one-sided test. "
                "A two-sided alternative has none, and restricting to unbiased tests restores an optimum. "
                "The likelihood ratio, Wald, and score statistics share one limit but differ at finite n, and "
                "Wilks' theorem fails on the boundary. "
                "The next chapter turns to data that arrive as counts in categories."
            ),
            stepping_up=(
                "The research lecture asks what optimality means under a computational budget, an adversary, or "
                "an experimenter who peeks, and follows the likelihood ratio into machine learning."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def where_it_stops(self):
        self.slide("where-it-stops", "Where the undergraduate argument stops", book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"Neyman-Pearson for two simple hypotheses, proved on rejection regions; a monotone likelihood ratio "
            r"gives a UMP one-sided test; $-2\log\lambda \xrightarrow{d} \chi^2_r$ by Wilks.",
            self.tier, title="Already in hand", width=12.4, size=th.SIZE_SMALL,
        )
        head = kit.label("What this lecture makes exact", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        gaps = kit.bullets(
            [r"A threshold $k$ with size exactly $\alpha$ need not exist for discrete data.",
             r"The UMP claim was stated, not proved: Karlin-Rubin.",
             r"Why two-sided problems have no UMP test, and how unbiasedness repairs them.",
             r"The likelihood ratio, Wald, and score statistics, and where Wilks fails."],
            size=th.SIZE_SMALL, width=12.0, marker_color=self.color, buff=0.3,
        )
        col = VGroup(known, VGroup(head, gaps).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The undergraduate tier proved the Neyman-Pearson lemma when hitting size α needed no extra trick, "
            "and stated without proof that a monotone likelihood ratio gives a uniformly most powerful test. "
            "Four things remain. "
            "For discrete data, a threshold with size exactly α may not exist. "
            "The one-sided optimality result needs a proof. "
            "The two-sided case needs an explanation, and a repair. "
            "And once no test is best, you need the three statistics practice falls back on, and the conditions "
            "they need."
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Four things")
            self.play(FadeIn(head), run_time=0.4)
            for i, cue in enumerate(["For discrete data", "The one-sided", "The two-sided case", "And once no"]):
                t.wait_until(cue)
                self.play(FadeIn(gaps[i], shift=RIGHT * 0.15), run_time=0.6)

    def randomised_np(self):
        self.slide("randomised-np", "Exact optimality with a randomised test",
                   book_section="s-exact-optimality-with-randomised-tests")
        f = kit.formula(r"\phi^*(x) = \begin{cases} 1 & \Lambda(x) > k \\ \gamma & \Lambda(x) = k \\ 0 & "
                        r"\Lambda(x) < k \end{cases}", size=th.SIZE_MATH_SMALL)
        cond = kit.formula(r"\mathbb{E}_{\theta_0}[\phi^*(X)] = \alpha", size=th.SIZE_MATH_SMALL, color=self.color)
        left = VGroup(f, cond).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = kit.axes([-0.5, 10.5, 1], [0, 0.3, 0.1], width=6.6, height=3.0, x_numbers=list(range(0, 11, 2)),
                      y_numbers=[0, 0.1, 0.2, 0.3], decimals=1, x_label=r"x")
        edge_axes(ax)
        p0 = [P_0.pmf(k) for k in range(11)]
        base = VGroup(*[bar(ax, k, p0[k], 0.7, th.INK_3, 0.18) for k in range(11)])
        rej = VGroup(*[bar(ax, k, p0[k], 0.7, th.BAD, 0.55) for k in range(6, 11)])
        part = bar(ax, 5, p0[5] * GAMMA, 0.7, th.BAD, 0.55)
        part.align_to(base[5], DOWN)
        gtag = kit.math_label(r"\gamma = 0.926", color=th.BAD).next_to(base[5], UP, buff=0.12)
        cap = kit.prose(r"$X \sim \mathrm{Poisson}$: $\lambda_0 = 2$ against $\lambda_1 = 4$, "
                        r"$\Lambda(x) = 2^x e^{-2}$ increasing.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        cap.next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        plot = VGroup(ax, base, rej, part, gtag, cap)
        res = kit.prose(r"Reject for $x \ge 6$, and with probability $0.926$ at $x = 5$: size exactly $0.05$, power "
                        r"$0.360$ at $\lambda = 4$, against $0.215$ for $x \ge 6$ alone.", size=th.SIZE_SMALL,
                        color=th.INK_2, width=12.4)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        col = VGroup(row, res).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "For discrete data the likelihood ratio jumps, and no plain threshold need land on α. "
            "A randomised test rejects above k, never below k, and with probability γ where the ratio equals k. "
            "Choose k and γ so the size is exactly α. Randomising on the boundary fills the gap between "
            "neighbouring tests. "
            "Here is a Poisson example, testing 2 against 4. The ratio increases in x. "
            "Reject from 6 upwards, and at 5 reject with probability 0.926. "
            "The lemma then holds exactly, and φ* is essentially unique."
        ) as t:
            self.play(Write(f), run_time=1.6)
            t.wait_until("Choose k and γ")
            self.play(Write(cond), run_time=1.0)
            t.wait_until("Here is a Poisson")
            self.play(Create(ax), FadeIn(cap), LaggedStart(*[GrowFromEdge(b, DOWN) for b in base], lag_ratio=0.05),
                      run_time=1.4)
            t.wait_until("Reject from 6")
            self.play(FadeIn(rej), run_time=0.7)
            self.play(GrowFromEdge(part, DOWN), FadeIn(gtag), run_time=0.9)
            t.wait_until("The lemma then")
            self.play(FadeIn(res), run_time=0.8)

    def karlin_rubin(self):
        self.slide("karlin-rubin", "Karlin-Rubin", book_section="s-karlin-rubin-and-uniformly-most-powerful-one-sided-tests")
        thm = kit.callout(
            "theorem",
            r"If $\{f_\theta\}$ has a monotone likelihood ratio in $T(X)$, the test that rejects $H_0: \theta \le "
            r"\theta_0$ for $H_1: \theta > \theta_0$ when $T(X) > c$, with $P_{\theta_0}(T(X) > c) = \alpha$, is "
            r"uniformly most powerful at level $\alpha$.",
            self.tier, title="Theorem (Karlin-Rubin)", width=12.4, size=th.SIZE_SMALL,
        )
        steps = kit.bullets(
            [r"Fix any $\theta_1 > \theta_0$. Neyman-Pearson: reject for large $L(\theta_1 \mid x)/L(\theta_0 \mid x)$.",
             r"The monotone ratio makes that the same as rejecting for large $T(x)$.",
             r"The cut-off $c$ is pinned by the size at $\theta_0$ alone, so it does not depend on $\theta_1$.",
             r"One region is most powerful against every $\theta_1 > \theta_0$: uniformly most powerful."],
            size=th.SIZE_SMALL, width=12.0, buff=0.3,
        )
        col = VGroup(thm, steps).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Here is the theorem behind the one-sided result. "
            "If the family has a monotone likelihood ratio in T, then rejecting for large T, with the cut-off set "
            "by the size at θ₀, is uniformly most powerful for θ at most θ₀ against θ above θ₀. "
            "The proof is short. Fix any alternative θ₁ above θ₀, and apply Neyman-Pearson to the simple pair. "
            "The monotone ratio turns rejecting for a large ratio into rejecting for a large T. "
            "The cut-off comes from the size at θ₀ alone, so it does not depend on θ₁. "
            "The same region is therefore most powerful against every alternative at once."
        ) as t:
            t.wait_until("If the family")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)
            for i, cue in enumerate(["The proof is short", "The monotone ratio", "The cut-off comes", "The same region"]):
                t.wait_until(cue)
                self.play(FadeIn(steps[i], shift=RIGHT * 0.15), run_time=0.6)

    def monotone_power(self):
        self.slide("monotone-power", "Power rises, so the whole null is controlled",
                   book_section="s-karlin-rubin-and-uniformly-most-powerful-one-sided-tests")
        ax = kit.axes([0.5, 6.5, 1], [0, 0.8, 0.2], width=7.4, height=3.8, x_numbers=[1, 2, 3, 4, 5, 6],
                      y_numbers=[0, 0.2, 0.4, 0.6, 0.8], decimals=1, x_label=r"\lambda")

        def beta(lam):
            P = stats.poisson(lam)
            return P.sf(5) + GAMMA * P.pmf(5)

        curve = ax.plot(beta, x_range=[0.5, 6.5, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        zone = Polygon(ax.c2p(0.5, 0), ax.c2p(2, 0), ax.c2p(2, 0.8), ax.c2p(0.5, 0.8), fill_color=th.INK_4,
                       fill_opacity=0.12, stroke_width=0)
        ztag = kit.math_label(r"\Theta_0 = \{\lambda \le 2\}", color=th.INK_3).move_to(ax.c2p(1.25, 0.68))
        aline = DashedLine(ax.c2p(0.5, ALPHA), ax.c2p(6.5, ALPHA), color=th.BAD, stroke_width=2)
        top = Dot(ax.c2p(2, ALPHA), radius=0.08, color=th.BAD)
        # The point sits on the axis, so a down-right tag lands on the tick at 3.
        ttag = kit.math_label(r"\beta(2) = 0.05", color=th.BAD).move_to(ax.c2p(1.45, 0.36))
        p4 = Dot(ax.c2p(4, beta(4)), radius=0.08, color=self.color)
        p4tag = kit.math_label(r"\beta(4) = 0.36", color=self.color).next_to(p4, UL, buff=0.1)
        plot = VGroup(zone, ax, ztag, aline, curve, top, ttag, p4, p4tag)
        txt = kit.prose(r"A second use of the monotone ratio shows $\beta(\theta) = P_\theta(T > c)$ is non-decreasing. "
                        r"So the largest rejection rate over $\theta \le \theta_0$ is at $\theta_0$: the size is "
                        r"controlled on the whole composite null.", size=th.SIZE_SMALL, color=th.INK_2, width=4.8)
        row = VGroup(plot, txt).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "One more step finishes the proof. "
            "The null here is composite: every θ up to θ₀. "
            "A second use of the monotone likelihood ratio shows that the power function is non-decreasing in θ. "
            "Here it is for the Poisson test, now testing λ at most 2. "
            "It rises from almost zero, passes 0.05 exactly at λ equal to 2, and reaches 0.36 at 4. "
            "So the worst case over the whole null is at its boundary, and the size is α on the entire composite "
            "null, not only at θ₀."
        ) as t:
            t.wait_until("Here it is")
            self.play(Create(ax), FadeIn(zone), FadeIn(ztag), Create(aline), run_time=0.9)
            self.play(Create(curve), run_time=1.6)
            t.wait_until("It rises")
            self.play(FadeIn(top, scale=0.5), FadeIn(ttag), run_time=0.6)
            self.play(FadeIn(p4, scale=0.5), FadeIn(p4tag), run_time=0.6)
            t.wait_until("So the worst")
            self.play(FadeIn(txt), run_time=0.8)

    def exponential_families(self):
        self.slide("exponential-families", "Exponential families inherit it for free",
                   book_section="s-karlin-rubin-and-uniformly-most-powerful-one-sided-tests")
        d = kit.Derivation(
            [
                r"f_\theta(x) &= h(x)\exp\{\eta(\theta)T(x) - A(\theta)\}",
                r"\log\frac{f_{\theta_2}(x)}{f_{\theta_1}(x)} &= [\eta(\theta_2) - \eta(\theta_1)]\,T(x) - "
                r"[A(\theta_2) - A(\theta_1)]",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.5,
        )
        note = kit.prose(r"With $\eta$ increasing and $\theta_2 > \theta_1$, the log ratio is linear and increasing in "
                         r"$T(x)$: a monotone likelihood ratio.", size=th.SIZE_SMALL, color=th.INK_2, width=11.8)
        tab = kit.table(
            [["Binomial", r"$\log\frac{p}{1-p}$", r"$x$"], ["Poisson", r"$\log\lambda$", r"$x$"],
             [r"Normal, $\sigma$ known", r"$\mu/\sigma^2$", r"$x$"]],
            header=["Family", r"$\eta(\theta)$", r"$T(x)$"], align=["l", "c", "c"], size=th.SIZE_SMALL,
        )
        cap = kit.prose("One observation shown; for a sample, $T$ is the sum.", size=th.SIZE_LABEL, color=th.INK_3,
                        width=None)
        col = VGroup(d, note, VGroup(tab, cap).arrange(DOWN, buff=0.2)).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Most textbook problems satisfy the condition automatically. "
            "Write a one-parameter exponential family with natural parameter η of θ and sufficient statistic T. "
            "The log likelihood ratio between two parameter values is linear in T, with slope η of θ two minus η "
            "of θ one. "
            "If η is increasing, that slope is positive whenever θ two exceeds θ one, so the ratio is monotone "
            "in T. "
            "Binomial, Poisson, and normal-mean testing problems all inherit a uniformly most powerful one-sided "
            "test this way."
        ) as t:
            t.wait_until("Write a one-parameter")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("The log likelihood ratio")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("If η is increasing")
            self.play(FadeIn(note), run_time=0.8)
            t.wait_until("Binomial, Poisson")
            self.play(FadeIn(tab.rules), *[FadeIn(VGroup(*r)) for r in tab.cells], FadeIn(cap), run_time=1.0)

    def no_two_sided(self):
        self.slide("no-ump-two-sided", "Why two-sided alternatives have no UMP test",
                   book_section="s-why-two-sided-alternatives-have-no-uniformly-most-powerful-test")
        ax = kit.axes([-3, 3, 1], [0, 1.05, 0.25], width=7.4, height=3.8, x_numbers=[-2, 0, 2],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"(\theta - \theta_0)\sqrt n/\sigma")
        edge_axes(ax)
        za = stats.norm.isf(ALPHA)
        up = ax.plot(lambda d: stats.norm.sf(za - d), x_range=[-3, 3, 0.01], color=self.color,
                     stroke_width=th.STROKE_CURVE)
        down = ax.plot(lambda d: stats.norm.cdf(-za - d), x_range=[-3, 3, 0.01], color=th.ORANGE,
                       stroke_width=th.STROKE_CURVE)
        env = DashedVMobject(ax.plot(lambda d: max(stats.norm.sf(za - d), stats.norm.cdf(-za - d)),
                                     x_range=[-3, 3, 0.01], color=th.INK_2, stroke_width=2.5), num_dashes=60)
        aline = DashedLine(ax.c2p(-3, ALPHA), ax.c2p(3, ALPHA), color=th.BAD, stroke_width=2)
        key = kit.legend([(r"\text{UMP for } \theta > \theta_0", self.color),
                          (r"\text{UMP for } \theta < \theta_0", th.ORANGE),
                          (r"\text{the best at each } \theta", th.INK_2)])
        key.move_to(ax.c2p(0, 0.82))
        plot = VGroup(ax, aline, up, down, env, key)
        txt = kit.bullets(
            [r"The upper test has power at most $\alpha$ for every $\theta < \theta_0$; the lower test mirrors it.",
             r"No single level-$\alpha$ test reaches the dashed envelope everywhere.",
             r"Outside exponential families the two can coincide: for uniform$(0,\theta)$, a two-sided UMP test "
             r"exists."],
            size=th.SIZE_SMALL, width=4.8, buff=0.3,
        )
        row = VGroup(plot, txt).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "No monotone likelihood ratio rescues a two-sided alternative. "
            "The test most powerful against θ above θ₀ rejects for large T. "
            "Against every θ below θ₀, its power is at most α. "
            "The test built for θ below θ₀ has the mirrored defect. "
            "No single level-α test reaches the dashed envelope on both sides. "
            "In a one-parameter exponential family, no uniformly most powerful two-sided test exists. "
            "A uniform sample on zero to θ is the exception: one test is uniformly most powerful on both sides."
        ) as t:
            self.play(Create(ax), Create(aline), run_time=0.8)
            t.wait_until("The test most powerful")
            self.play(Create(up), FadeIn(key[0]), run_time=1.0)
            t.wait_until("Against every θ")
            self.play(FadeIn(txt[0]), run_time=0.6)
            t.wait_until("The test built")
            self.play(Create(down), FadeIn(key[1]), run_time=1.0)
            t.wait_until("No single level")
            self.play(Create(env), FadeIn(key[2]), FadeIn(txt[1]), run_time=1.2)
            t.wait_until("A uniform sample")
            self.play(FadeIn(txt[2]), run_time=0.7)

    def umpu(self):
        self.slide("umpu", "Unbiasedness restores an optimum",
                   book_section="s-why-two-sided-alternatives-have-no-uniformly-most-powerful-test")
        ax = kit.axes([-3, 3, 1], [0, 1.05, 0.25], width=6.6, height=3.6, x_numbers=[-2, 0, 2],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"(\theta - \theta_0)\sqrt n/\sigma")
        edge_axes(ax)
        z2 = stats.norm.isf(ALPHA / 2)
        two = ax.plot(lambda d: stats.norm.sf(z2 - d) + stats.norm.cdf(-z2 - d), x_range=[-3, 3, 0.01],
                      color=self.color, stroke_width=th.STROKE_CURVE)
        aline = DashedLine(ax.c2p(-3, ALPHA), ax.c2p(3, ALPHA), color=th.BAD, stroke_width=2)
        tangent = Line(ax.c2p(-0.9, ALPHA), ax.c2p(0.9, ALPHA), color=th.INK, stroke_width=4)
        ttag = kit.math_label(r"\beta'(\theta_0) = 0", color=th.INK).next_to(ax.c2p(0, ALPHA), UP, buff=0.35)
        lab = kit.math_label(r"|Z| > z_{\alpha/2}", color=self.color).move_to(ax.c2p(1.9, 0.82))
        plot = VGroup(ax, aline, two, tangent, ttag, lab)
        defn = kit.callout(
            "definition",
            r"$\beta(\theta) \le \alpha$ on $\Theta_0$ and $\beta(\theta) \ge \alpha$ off it. In a one-parameter "
            r"exponential family a \textbf{UMPU} two-sided test exists.",
            self.tier, title="Unbiased at level $\\alpha$", width=5.4, size=th.SIZE_SMALL,
        )
        more = kit.prose(r"The power must touch $\alpha$ from above at $\theta_0$. For a normal mean this is the "
                         r"equal-tailed test; for a variance, the UMPU cut-offs are not equal-tailed. Invariance "
                         r"is a second route, giving for instance the $F$ test for variances.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=5.4)
        right = VGroup(defn, more).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The repair narrows the competition instead of abandoning optimality. "
            "Call a test unbiased if its power is at most α on the null and at least α everywhere off it. "
            "That removes the lopsided one-sided tests, and in a one-parameter exponential family a uniformly "
            "most powerful unbiased test then exists. "
            "Its power touches α from above at θ₀, so the power function has a stationary point there. "
            "For a normal mean the problem is symmetric, and the condition gives the familiar equal-tailed test. "
            "For an asymmetric problem, such as a variance, the cut-offs are generally not equal-tailed. "
            "Invariance is a second way to narrow the class, and it gives, for example, the F test for comparing "
            "variances."
        ) as t:
            t.wait_until("Call a test unbiased")
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=0.9)
            t.wait_until("That removes")
            self.play(Create(ax), Create(aline), run_time=0.7)
            self.play(Create(two), FadeIn(lab), run_time=1.2)
            t.wait_until("Its power touches")
            self.play(Create(tangent), FadeIn(ttag), run_time=0.8)
            t.wait_until("For a normal mean")
            self.play(FadeIn(more), run_time=0.8)

    def trio(self):
        self.slide("trio", "Three statistics from one log-likelihood",
                   book_section="s-the-asymptotic-trio-likelihood-ratio-wald-and-score")
        n, x, p0 = 20, 8, 0.2
        ph = x / n
        ll = lambda p: x * np.log(p) + (n - x) * np.log(1 - p)
        rel = lambda p: ll(p) - ll(ph)
        ax = kit.axes([0.1, 0.7, 0.1], [-7, 1, 1], width=6.6, height=4.2, x_numbers=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7],
                      y_numbers=[-6, -4, -2, 0], decimals=1, x_label=r"p", y_label=r"\ell(p) - \ell(\hat p)")
        edge_axes(ax)
        for lab in ax.number_labels:
            pass
        curve = ax.plot(rel, x_range=[0.1, 0.7, 0.005], color=self.color, stroke_width=th.STROKE_CURVE)
        drop = Line(ax.c2p(p0, rel(p0)), ax.c2p(p0, 0), color=th.BAD, stroke_width=5)
        top = DashedLine(ax.c2p(p0, 0), ax.c2p(ph, 0), color=th.ORANGE, stroke_width=4)
        hat = Dot(ax.c2p(ph, 0), radius=0.07, color=self.color)
        nul = Dot(ax.c2p(p0, rel(p0)), radius=0.07, color=th.BAD)
        slope = 25.0
        tan = Line(ax.c2p(p0 - 0.06, rel(p0) - slope * 0.06), ax.c2p(p0 + 0.08, rel(p0) + slope * 0.08),
                   color=th.TEAL, stroke_width=4)
        l_lr = kit.math_label(r"\text{LR}", color=th.BAD).next_to(drop, LEFT, buff=0.12)
        l_w = kit.math_label(r"\text{Wald}", color=th.ORANGE).next_to(top, UP, buff=0.12)
        l_s = kit.math_label(r"\text{score}", color=th.TEAL).next_to(tan.get_end(), RIGHT, buff=0.1)
        plot = VGroup(ax, curve, drop, top, tan, hat, nul, l_lr, l_w, l_s)
        rows = VGroup(
            kit.formula(r"\text{LR} = -2[\ell(\theta_0) - \ell(\hat\theta)]", size=th.SIZE_MATH_SMALL - 2,
                        color=th.BAD),
            kit.formula(r"\text{W} = (\hat\theta - \theta_0)^2\, I(\hat\theta)", size=th.SIZE_MATH_SMALL - 2,
                        color=th.ORANGE),
            kit.formula(r"\text{S} = \ell'(\theta_0)^2 / I(\theta_0)", size=th.SIZE_MATH_SMALL - 2, color=th.TEAL),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        lim = kit.prose(r"A Taylor expansion of $\ell$ about $\hat\theta$ shows all three are the same quadratic "
                        r"form to leading order: each $\xrightarrow{d} \chi^2_r$ under $H_0$.", size=th.SIZE_SMALL,
                        color=th.INK_2, width=5.0)
        cap = kit.prose(r"$\mathrm{Binomial}(20, p)$, $x = 8$, $H_0: p = 0.2$.", size=th.SIZE_LABEL, color=th.INK_3,
                        width=None)
        right = VGroup(cap, rows, lim).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Once no exact optimum exists, three statistics from the log-likelihood supply an approximate one. "
            "Here is a binomial log-likelihood, with the estimate at 0.4 and the null value at 0.2. "
            "The likelihood ratio statistic is twice the vertical drop from the peak to the null. "
            "The Wald statistic is the horizontal distance from the estimate to the null, squared and scaled "
            "by the information at the estimate. "
            "The score statistic is the squared slope of the log-likelihood at the null, scaled by the "
            "information there. "
            "Expanding about the estimate shows all three are the same quadratic to leading order, so each "
            "tends to a chi-square limit."
        ) as t:
            t.wait_until("Here is a binomial")
            self.play(Create(ax), FadeIn(cap), Create(curve), FadeIn(hat), FadeIn(nul), run_time=1.4)
            t.wait_until("The likelihood ratio statistic")
            self.play(Create(drop), FadeIn(l_lr), FadeIn(rows[0]), run_time=0.9)
            t.wait_until("The Wald statistic")
            self.play(Create(top), FadeIn(l_w), FadeIn(rows[1]), run_time=0.9)
            t.wait_until("The score statistic")
            self.play(Create(tan), FadeIn(l_s), FadeIn(rows[2]), run_time=0.9)
            t.wait_until("Expanding about")
            self.play(FadeIn(lim), run_time=0.8)

    def trio_numbers(self):
        self.slide("trio-numbers", "They agree only in the limit",
                   book_section="s-the-asymptotic-trio-likelihood-ratio-wald-and-score")
        tab = kit.table(
            [
                [r"LR", r"$4.19$", r"reject", "both fits", "exactly invariant"],
                [r"Wald, scale $p$", r"$3.33$", r"do not reject", "unrestricted fit", "not invariant"],
                [r"Wald, scale $\log\frac{p}{1-p}$", r"$4.62$", r"reject", "unrestricted fit", ""],
                [r"Score", r"$5.00$", r"reject", "null fit", ""],
            ],
            header=["Statistic", "Value", r"vs $3.84$", "Needs", "Reparameterisation"],
            align=["l", "r", "l", "l", "l"], size=th.SIZE_SMALL, row_gap=0.32,
        )
        tab.cells[2][2].set_color(th.GOOD)
        for r in (1, 3, 4):
            tab.cells[r][2].set_color(th.BAD)
        cap = kit.prose(r"$\mathrm{Binomial}(20, p)$, $x = 8$, $H_0: p = 0.2$, all against $\chi^2_{1,0.05} = 3.84$.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        notes = kit.bullets(
            [r"Same hypothesis, two Wald statistics: $p = 0.2$ and $\log\frac{p}{1-p} = \log\frac14$ are "
             r"equivalent, but the distance is measured in different coordinates.",
             r"The score needs only the null fit, which suits testing whether extra covariates belong."],
            size=th.SIZE_SMALL, width=12.0, buff=0.28,
        )
        col = VGroup(cap, tab, notes).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The three agree only in the limit, and at finite n they can reach different conclusions. "
            "For this binomial, the likelihood ratio is 4.19, past 3.84, so it rejects. "
            "Wald, on the probability scale, is 3.33, and it does not reject. "
            "Write the same hypothesis on the log-odds scale, and Wald becomes 4.62, and rejects. "
            "That is the invariance failure: Wald measures a distance in whatever coordinates θ is written in. "
            "The likelihood ratio depends on θ only through the likelihood, so it is exactly invariant. "
            "The score is 5, and it needs only the null fit, which makes it the cheap choice when the "
            "alternative model is awkward to fit."
        ) as t:
            self.play(FadeIn(cap), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("For this binomial")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("Wald, on the")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("Write the same")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.7)
            t.wait_until("That is the invariance")
            self.play(FadeIn(notes[0]), run_time=0.7)
            t.wait_until("The score is 5")
            self.play(FadeIn(VGroup(*tab.cells[4])), FadeIn(notes[1]), run_time=0.8)

    def boundary(self):
        self.slide("boundary", "On the boundary, Wilks' theorem fails", book_section="s-where-the-conditions-bite")
        z = kit.rng(1903).normal(size=200000)
        stat = np.maximum(z, 0) ** 2
        pos = stat[stat > 0]
        edges = np.arange(0, 8.01, 0.25)
        counts, _ = np.histogram(pos, bins=edges)
        ax = kit.axes([0, 8, 1], [0, 0.8, 0.2], width=6.6, height=3.6, x_numbers=[0, 2, 4, 6, 8],
                      y_numbers=[0, 0.2, 0.4, 0.6, 0.8], decimals=1, x_label=r"-2\log\lambda")
        hist = kit.bars(ax, edges, counts / (len(stat) * 0.25), color=self.colors[1], fill_opacity=0.3)
        half = ax.plot(lambda v: min(0.5 * stats.chi2.pdf(v, 1), 0.8), x_range=[0.2, 8, 0.02], color=self.color,
                       stroke_width=th.STROKE_CURVE)
        atom = Arrow(ax.c2p(0.0, 0.0), ax.c2p(0.0, 0.78), buff=0, color=th.BAD, stroke_width=6,
                     max_tip_length_to_length_ratio=0.08)
        atag = kit.prose(r"mass $\tfrac12$ at zero", size=th.SIZE_LABEL, color=th.BAD, width=None)
        atag.next_to(atom.get_end(), RIGHT, buff=0.15)
        key = kit.legend([(r"\tfrac12\chi^2_1", self.color)])
        key.move_to(ax.c2p(5.8, 0.45))
        plot = VGroup(ax, hist, half, atom, atag, key)
        side = VGroup(
            kit.prose(r"$X \sim N(\mu, 1)$ with $\mu \ge 0$, testing $\mu = 0$. The estimate sits on the boundary "
                      r"half the time, so $-2\log\lambda = \max(Z, 0)^2$.", size=th.SIZE_SMALL, color=th.INK_2,
                      width=5.0),
            kit.prose(r"Limit: $\tfrac12\delta_0 + \tfrac12\chi^2_1$. The $\chi^2_1$ cut-off $3.84$ rejects $2.5\%$ "
                      r"of the time, not $5\%$.", size=th.SIZE_SMALL, color=th.BAD, width=5.0),
            kit.prose(r"The same mixture appears for a variance component of zero in a mixed model (Pinheiro and "
                      r"Bates, 2000).", size=th.SIZE_LABEL, color=th.INK_3, width=5.0),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Wilks' theorem needs θ₀ in the interior of the parameter space. "
            "Put it on the boundary, and the estimate gets pushed against that boundary a large fraction of the "
            "time. "
            "The simplest case is a normal mean known to be at least zero, tested at zero. "
            "Half the time the estimate is exactly zero, so the statistic has an atom of one half at zero. "
            "The other half follows chi-square with one degree of freedom. "
            "Using the ordinary chi-square cut-off, the test rejects 2.5 percent of the time when it promises 5. "
            "The same equal mixture shows up when testing whether a variance component in a mixed model is "
            "zero."
        ) as t:
            t.wait_until("The simplest case")
            self.play(FadeIn(side[0]), Create(ax), run_time=0.9)
            t.wait_until("Half the time")
            self.play(GrowArrow(atom), FadeIn(atag), run_time=0.8)
            t.wait_until("The other half")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.4)
            self.play(Create(half), FadeIn(key), run_time=0.9)
            t.wait_until("Using the ordinary")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("The same equal")
            self.play(FadeIn(side[2]), run_time=0.7)

    def cauchy_hauck(self):
        self.slide("cauchy-hauck-donner", "Two more traps: Cauchy and Hauck-Donner",
                   book_section="s-where-the-conditions-bite")
        ax1 = kit.axes([-6, 10, 2], [0, 3, 1], width=5.6, height=3.0, x_numbers=[-6, -2, 2, 6, 10],
                       y_numbers=[0, 1, 2, 3], x_label=r"x")
        edge_axes(ax1)
        lr = ax1.plot(lambda v: (1 + v**2) / (1 + (v - 1) ** 2), x_range=[-6, 10, 0.02], color=self.color,
                      stroke_width=th.STROKE_CURVE)
        one = DashedLine(ax1.c2p(-6, 1), ax1.c2p(10, 1), color=th.INK_4, stroke_width=2)
        pk = Dot(ax1.c2p(1.618, 2.618), radius=0.07, color=self.color)
        pkt = kit.math_label(r"2.618", color=self.color).next_to(pk, UR, buff=0.06)
        h1 = kit.prose(r"Cauchy: $\Lambda(x)$ for $\theta_1 = 1$ against $\theta_0 = 0$", size=th.SIZE_LABEL,
                       color=th.INK_3, width=None).next_to(ax1, UP, buff=0.15)
        left = VGroup(ax1, lr, one, pk, pkt, h1)
        ax2 = kit.axes([9.5, 19.5, 1], [0, 20, 5], width=5.6, height=3.0, x_numbers=[10, 12, 14, 16, 18],
                       y_numbers=[0, 10, 20], x_label=r"x")
        n = 20
        xs = np.arange(10, 20)
        ph = xs / n
        wald = np.log(ph / (1 - ph)) ** 2 * n * ph * (1 - ph)
        lrs = 2 * (xs * np.log(ph / 0.5) + (n - xs) * np.log((1 - ph) / 0.5))
        lrs[0] = 0.0
        wd = VGroup(*[Dot(ax2.c2p(a, b), radius=0.07, color=th.ORANGE) for a, b in zip(xs, wald)])
        ld = VGroup(*[Dot(ax2.c2p(a, b), radius=0.07, color=th.BAD) for a, b in zip(xs, lrs)])
        crit = DashedLine(ax2.c2p(9.5, 3.84), ax2.c2p(19.5, 3.84), color=th.INK_4, stroke_width=2)
        key = kit.legend([(r"\text{LR}", th.BAD), (r"\text{Wald (log-odds)}", th.ORANGE)])
        key.move_to(ax2.c2p(12.6, 15.5))
        h2 = kit.prose(r"$\mathrm{Binomial}(20, p)$, $H_0: p = \tfrac12$", size=th.SIZE_LABEL, color=th.INK_3,
                       width=None).next_to(ax2, UP, buff=0.15)
        right = VGroup(ax2, crit, wd, ld, key, h2)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        n1 = kit.prose(r"Not monotone: the best region changes shape with $\theta_1$, so no UMP test, even "
                       r"one-sided.", size=th.SIZE_SMALL, color=th.INK_2, width=5.6)
        n2 = kit.prose(r"Wald falls from $8.69$ to $8.24$ as $x$ goes from 18 to 19, while the evidence grows.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=5.6)
        notes = VGroup(n1, n2)
        n1.next_to(left, DOWN, buff=0.4).align_to(left, LEFT)
        n2.next_to(right, DOWN, buff=0.4).align_to(right, LEFT)
        col = VGroup(row, notes)
        self.place(col)
        with self.narrate(
            "Two more conditions bite. "
            "Karlin-Rubin needs a monotone likelihood ratio, and the Cauchy location family has none. "
            "The ratio rises to a peak and falls back towards one in the far tail, so the best region changes "
            "shape with the alternative. "
            "No uniformly most powerful test exists there, even one-sided. "
            "The Wald statistic has its own trap, the Hauck-Donner effect. "
            "Here it is for a single log-odds. As the count moves away from the null, the likelihood ratio keeps "
            "climbing. "
            "Wald falls from 8.69 to 8.24 as the count goes from 18 to 19, because the estimated "
            "information shrinks faster than the squared distance grows."
        ) as t:
            t.wait_until("Karlin-Rubin needs")
            self.play(Create(ax1), FadeIn(h1), Create(one), run_time=0.8)
            t.wait_until("The ratio rises")
            self.play(Create(lr), run_time=1.4)
            self.play(FadeIn(pk), FadeIn(pkt), FadeIn(n1), run_time=0.7)
            t.wait_until("The Wald statistic has")
            self.play(Create(ax2), FadeIn(h2), Create(crit), FadeIn(key), run_time=0.8)
            t.wait_until("Here it is")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in ld], lag_ratio=0.1), run_time=1.2)
            t.wait_until("Wald falls")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in wd], lag_ratio=0.1), FadeIn(n2), run_time=1.4)
