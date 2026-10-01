"""Chapter 28, postgraduate tier: the classical structure inside language models.

Teaches from content/chapters/28-statistics-inside-language-models/postgrad.md.

Numbers (checked with numpy and scipy in a scratch script):

- Softmax illustration, z = (2, 1, 0, -1): softmax(z) = (0.644, 0.237,
  0.087, 0.032), and a central-difference gradient of A(z) = log sum e^z
  gives the same four numbers.
- Bradley-Terry: sigma(1) = 0.731.
- Baseline illustration (simulated, kit.rng(2821)): a two-output policy with
  pi(y = 1) = 0.5, score +0.5 or -0.5, reward R = 10 + y + N(0, 1); the
  gradient is 0.25. With G = 16 samples per estimate and 4000 estimates:
  no baseline, mean 0.251 and sd 1.28 (theory sqrt(27.8125/16) = 1.318);
  baseline b = 10.5 = E[R], mean 0.251 and sd 0.126 (theory
  sqrt(0.25/16) = 0.125).
- Speculative decoding illustration: p = (0.5, 0.3, 0.2), q = (0.2, 0.5,
  0.3); min(p, q) = (0.2, 0.3, 0.2), acceptance 0.7, residual
  (p - q)^+ = (0.3, 0, 0), output min + residual = (0.5, 0.3, 0.2) = p.
  3000 simulated draws, kit.rng(2822), give frequencies 0.493, 0.307, 0.199.
- Conformal illustration: n = 19 calibration scores, alpha = 0.1,
  k = ceil(20 x 0.9) = 18, P(rank <= 18) = 18/20 = 0.9; 20000 simulated
  exponential trials, kit.rng(2823), give coverage 0.899.
- Watermark illustration: T = 200, gamma = 0.25, G = 80; null mean 50, sd
  sqrt(200 x 0.25 x 0.75) = 6.12; z = 30/6.12 = 4.90; the normal tail is
  4.8e-7 and the exact binomial tail 2.2e-6, both below 1e-5 as the slide
  says.
- GRPO illustration (simulated, kit.rng(2824)): G = 4, 1 - 1/G = 0.75;
  two outputs with pi = 0.5, R = y + N(0, 0.25), true gradient 0.25;
  200000 groups give 0.188 with the group mean (ratio 0.751) and 0.250 with
  the leave-one-out mean.
- Annotator illustration: 60% of annotators prefer A with probability 0.9,
  40% prefer B with probability 0.9; pooled P(A > B) = 0.58, fitted strength
  gap logit(0.58) = 0.323, against log 9 = 2.197 within each group.
"""

from manim import *
from scipy import special, stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

EXTRA_SAY = [
    ("π_ref", "pi ref"),
    ("π_θ", "pi theta"),
    ("π", "pi"),
    ("θ", "theta"),
    ("γ", "gamma"),
    ("∇", "the gradient of "),
    ("Bradley-Terry", "Bradley Terry"),
    ("GRPO", "G R P O"),
    ("RLHF", "R L H F"),
    ("DPO", "D P O"),
    ("REINFORCE", "reinforce"),
]


def voiced(text: str) -> str:
    out = []
    for sentence in split_sentences(text):
        for a, b in EXTRA_SAY:
            sentence = sentence.replace(a, b)
        v = spoken(sentence)
        out.append(v[:1].upper() + v[1:])
    return " ".join(out)


Z = np.array([2.0, 1.0, 0.0, -1.0])
P_T = np.array([0.5, 0.3, 0.2])  # target model
Q_D = np.array([0.2, 0.5, 0.3])  # draft model


def softmax(z):
    e = np.exp(z - np.max(z))
    return e / e.sum()


def vbars(probs, xs, y0, unit, width, color, opacity=0.8, stroke=0):
    g = VGroup()
    for p, x in zip(probs, xs):
        h = max(p * unit, 0.001)
        r = Rectangle(width=width, height=h, fill_color=color, fill_opacity=opacity if p > 0 else 0,
                      stroke_color=color, stroke_width=stroke)
        r.move_to([x, y0 + h / 2, 0])
        g.add(r)
    return g


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in EXTRA_SAY):
            say = voiced(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Statistics inside language models, as classical theory. "
                "Where is all of this hiding inside a model that predicts the next token?"
            )
        )
        self.known()
        self.softmax_family()
        self.softmax_score()
        self.bradley_terry()
        self.dpo()
        self.baseline()
        self.speculative()
        self.speculative_proof()
        self.conformal()
        self.watermark()
        self.grpo_bias()
        self.one_strength()
        self.closing_slide(
            [
                r"Softmax is a categorical exponential family: $\nabla A(z) = \operatorname{softmax}(z)$.",
                r"Preference data is Bradley-Terry; DPO refits it through $\pi_\theta$.",
                r"Baselines are control variates; speculative decoding is exact rejection sampling.",
                r"Conformal coverage and watermark tests transfer, if their conditions hold.",
            ],
            narration=(
                "Here is what to keep. The softmax layer is a categorical exponential family, and its output "
                "probabilities are the gradient of the log-partition function. "
                "Preference learning fits the Bradley-Terry model, and DPO is the same likelihood with a different "
                "parameterisation. "
                "A baseline is a control variate, and speculative decoding is rejection sampling with a residual "
                "step that makes it exact. "
                "Conformal coverage and the watermark test carry over unchanged, but each estimator is only as good "
                "as the conditions it quietly assumes."
            ),
            stepping_up=(
                "The research lecture asks where the transplant is incomplete: consistency when the family never "
                "contains the truth, one strength for disagreeing annotators, and guarantees for usefulness rather "
                "than likelihood."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def known(self):
        self.slide("known", "Classical results in unfamiliar places", book_section="s-what-you-already-know")
        rows = [
            [r"Exponential family, $\nabla A(\eta) = \mathbb{E}_\eta[T(X)]$", "the softmax output layer"],
            [r"Logistic regression, a GLM", "preference learning"],
            [r"Score has mean zero", "policy-gradient baselines"],
            [r"Rejection sampling", "speculative decoding"],
            [r"Exchangeability; a one-sided test", "conformal sets; watermarks"],
        ]
        tab = kit.table(rows, header=["Classical result", "Where it reappears"], align=["l", "l"],
                        size=th.SIZE_SMALL, row_gap=0.3)
        for r in tab.cells[1:]:
            r[1].set_color(self.color)
        self.place(tab)
        with self.narrate(
            "The undergraduate tier used cross-entropy, sampling knobs, and benchmark comparisons as tools whose "
            "structure it never examined. "
            "This lecture names that structure. "
            "The output layer is an exponential family. "
            "Preference data is fitted by a logistic model. "
            "A policy-gradient baseline rests on the score having mean zero. "
            "A sampling shortcut is exact rejection sampling. "
            "And coverage guarantees and watermark detection are exchangeability and a one-sided test."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            for i, cue in enumerate(["The output layer", "Preference data", "A policy-gradient",
                                     "A sampling shortcut", "And coverage"]):
                t.wait_until(cue)
                self.play(FadeIn(VGroup(*tab.cells[i + 1]), shift=RIGHT * 0.1), run_time=0.6)

    def softmax_family(self):
        self.slide("softmax-family", "The softmax layer is an exponential family",
                   book_section="s-the-softmax-layer-as-an-exponential-family")
        f = kit.formula(r"p(x \mid z) = \exp\!\big(z^\top x - A(z)\big), \qquad A(z) = \log \sum_{v} e^{z_v}",
                        size=th.SIZE_MATH_SMALL)
        roles = kit.prose(r"$x$ one-hot: the sufficient statistic. \ $z \in \mathbb{R}^V$: the natural parameter. "
                          r"\ $A$: the log-partition function.", size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        ident = kit.formula(r"\nabla A(z) = \mathbb{E}[X] = \operatorname{softmax}(z)", size=th.SIZE_MATH_SMALL,
                            color=self.color)
        p = softmax(Z)
        eps = 1e-6
        grad = np.array([(np.log(np.exp(Z + eps * e).sum()) - np.log(np.exp(Z - eps * e).sum())) / (2 * eps)
                         for e in np.eye(len(Z))])
        self.grad = grad
        n = len(Z)
        bw, gap, unit = 0.8, 0.9, 3.2
        xs = [i * (2 * bw + gap) for i in range(n)]
        base = Line([xs[0] - bw - 0.3, 0, 0], [xs[-1] + bw + 0.3, 0, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
        b1 = vbars(p, [x - bw / 2 for x in xs], 0, unit, bw * 0.95, self.color)
        b2 = vbars(grad, [x + bw / 2 for x in xs], 0, unit, bw * 0.95, self.colors[1], opacity=0.45, stroke=2)
        names = VGroup(*[kit.math_label(rf"v = {i + 1}", size=th.SIZE_LABEL, color=th.INK_3).move_to([x, -0.3, 0])
                         for i, x in enumerate(xs)])
        vals = VGroup(*[kit.math_label(f"{v:.3f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(
            VGroup(b1[i], b2[i]), UP, buff=0.12) for i, v in enumerate(p)])
        key = kit.legend([(r"\operatorname{softmax}(z)_v", self.color), (r"\partial A / \partial z_v", self.colors[1])])
        zlab = kit.math_label(r"z = (2,\ 1,\ 0,\ -1)", size=th.SIZE_LABEL, color=th.INK_3)
        side = VGroup(zlab, key).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        chart = VGroup(base, b1, b2, names, vals)
        row = VGroup(chart, side).arrange(RIGHT, buff=0.8)
        col = VGroup(f, roles, ident, row).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Take the logits z over a vocabulary of size V, and a one-hot observed token x. "
            "The categorical distribution is then a canonical exponential family. "
            "The token itself is the sufficient statistic, the logits are the natural parameter, and the "
            "log-sum-exp is the log-partition function. "
            "For any exponential family, the gradient of the log-partition function is the mean of the "
            "sufficient statistic. "
            "Here that mean is the softmax. "
            "Differentiate A numerically at these logits, and the gradient matches the softmax probabilities "
            "bar for bar. "
            "The output probabilities are the family's mean parameters, not an incidental transformation."
        ) as t:
            t.wait_until("The categorical")
            self.play(Write(f), run_time=1.6)
            t.wait_until("The token itself")
            self.play(FadeIn(roles), run_time=0.8)
            t.wait_until("Here that mean")
            self.play(Write(ident), run_time=1.2)
            self.play(Create(base), FadeIn(names), FadeIn(zlab), LaggedStart(*[GrowFromEdge(b, DOWN) for b in b1],
                                                                             lag_ratio=0.15), run_time=1.2)
            t.wait_until("Differentiate A")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in b2], lag_ratio=0.15), FadeIn(key), FadeIn(vals),
                      run_time=1.4)

    def softmax_score(self):
        self.slide("softmax-score", "Classical results apply to the logits",
                   book_section="s-the-softmax-layer-as-an-exponential-family")
        d = kit.Derivation(
            [
                r"\nabla_z \log p(x \mid z) &= x - \nabla A(z) = x - \operatorname{softmax}(z)",
                r"\mathbb{E}\big[\nabla_z \log p(X \mid z)\big] &= \mathbb{E}[X] - \operatorname{softmax}(z) = 0",
                r"I(z) &= \nabla^2 A(z)",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.5,
        )
        tags = ["the score", "mean zero at the truth", "Fisher information is the Hessian of $A$"]
        notes = VGroup(*[kit.prose(tg, size=th.SIZE_LABEL, color=self.color, width=None) for tg in tags])
        change = kit.callout(
            "note",
            r"What changes at scale: $z$ is not a free parameter per observation but a shared function of the "
            r"whole context, computed by a network. Casella and Berger, chapter 3, has the general theory.",
            self.tier,
            width=12.4,
            size=th.SIZE_SMALL,
        )
        col = VGroup(d, change).arrange(DOWN, buff=0.7)
        self.place(col)
        for tag, line in zip(notes, d.lines):
            tag.next_to(line, DOWN, buff=0.08).align_to(line, RIGHT)
        with self.narrate(
            "Because the softmax is an exponential family, its classical results apply to the logits without "
            "modification. "
            "The score, the gradient of the log-probability in z, is the observed token minus the softmax. "
            "Its expectation is the mean of x minus the softmax, which is zero: the score has mean zero at the "
            "true parameter. "
            "And the Fisher information is the Hessian of the log-partition function. "
            "What changes at scale is only that z is not a free parameter per observation. "
            "It is a complicated, shared function of the whole context, computed by a network."
        ) as t:
            t.wait_until("The score, the gradient")
            self.play(d.show(0), FadeIn(notes[0]), run_time=1.2)
            t.wait_until("Its expectation")
            self.play(d.show(1), FadeIn(notes[1]), run_time=1.2)
            t.wait_until("And the Fisher")
            self.play(d.show(2), FadeIn(notes[2]), run_time=1.0)
            t.wait_until("What changes at scale")
            self.play(FadeIn(change, shift=UP * 0.1), run_time=0.9)

    def bradley_terry(self):
        self.slide("bradley-terry", "Preference votes follow Bradley-Terry",
                   book_section="s-preference-learning-as-bradley-terry")
        f = kit.formula(r"P(y_1 \succ y_2 \mid x) = \sigma\big(r(y_1) - r(y_2)\big)", size=th.SIZE_MATH_SMALL)
        sig = kit.formula(r"\sigma(u) = \frac{1}{1 + e^{-u}}", size=th.SIZE_MATH_SMALL, color=th.INK_3)
        ax = kit.axes([-5, 5, 1], [0, 1, 0.25], width=6.4, height=3.2, x_numbers=[-4, -2, 0, 2, 4],
                      x_label=r"r(y_1) - r(y_2)", y_label=r"P(y_1 \succ y_2)")
        for v in (0.5, 1.0):
            yl = kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2, color=th.INK_3)
            yl.next_to(ax.c2p(-5, v), LEFT, buff=0.14)
            ax.add(yl)
        curve = ax.plot(special.expit, x_range=[-5, 5, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        u = ValueTracker(-3.0)
        dot = always_redraw(lambda: Dot(ax.c2p(u.get_value(), special.expit(u.get_value())), radius=0.08,
                                        color=self.colors[1]))
        guide = always_redraw(lambda: DashedLine(ax.c2p(u.get_value(), 0), ax.c2p(u.get_value(),
                                                 special.expit(u.get_value())), color=self.colors[1],
                                                 stroke_width=2))
        mark = kit.math_label(r"\sigma(1) = 0.731", size=th.SIZE_LABEL, color=self.colors[1])
        mark.move_to(ax.c2p(3.1, 0.55))
        plot = VGroup(ax, curve, mark)
        side = VGroup(
            f,
            sig,
            kit.prose(r"One scalar strength $r$ per response. Fitting $r$ by maximum likelihood on votes is a "
                      r"\textbf{logistic regression} on the response-pair difference: the GLM of chapter 23.",
                      size=th.SIZE_SMALL, width=5.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(side, plot).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Preference learning starts from people voting on which of two responses they prefer. "
            "RLHF's reward model, and DPO after it, both start from the Bradley-Terry model of paired comparison. "
            "Each response has a scalar strength r, and the chance that the first is preferred is the logistic "
            "function of the difference in strengths. "
            "Equal strengths give a coin flip. "
            "A difference of 1 gives about 0.73. "
            "Fitting the strengths by maximum likelihood on observed votes is a logistic regression on the "
            "pair difference, the generalised linear model of chapter 23."
        ) as t:
            t.wait_until("RLHF's reward")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Each response has")
            self.play(FadeIn(sig), Create(ax), Create(curve), run_time=1.4)
            self.add(dot, guide)
            t.wait_until("Equal strengths")
            self.play(u.animate.set_value(0.0), run_time=1.2)
            t.wait_until("A difference of 1")
            self.play(u.animate.set_value(1.0), FadeIn(mark), run_time=1.0)
            t.wait_until("Fitting the strengths")
            self.play(FadeIn(side[2]), run_time=0.8)

    def dpo(self):
        self.slide("dpo", "DPO refits the same likelihood through the policy",
                   book_section="s-preference-learning-as-bradley-terry")
        reparam = kit.formula(
            r"r(y) = \beta \log \frac{\pi_\theta(y \mid x)}{\pi_{\mathrm{ref}}(y \mid x)} + c(x)",
            size=th.SIZE_MATH_SMALL,
        )
        lr1 = r"\log \frac{\pi_\theta(y_1 \mid x)}{\pi_{\mathrm{ref}}(y_1 \mid x)}"
        lr2 = r"\log \frac{\pi_\theta(y_2 \mid x)}{\pi_{\mathrm{ref}}(y_2 \mid x)}"
        size = th.SIZE_MATH_SMALL - 2
        line0 = kit.formula(r"r(y_1) - r(y_2) =", r"\beta" + lr1, r"+ c(x)", r"- \beta" + lr2, r"- c(x)", size=size)
        line1 = kit.formula(r"=", r"\beta \Big[" + lr1 + r"-" + lr2 + r"\Big]", size=size)
        lines = VGroup(line0, line1).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        line1.shift(RIGHT * (line0[0][-1].get_left()[0] - line1[0].get_left()[0]))
        concl = kit.callout(
            "result",
            r"The Bradley-Terry log-likelihood becomes a function of $\pi_\theta$ alone, with $\pi_{\mathrm{ref}}$ "
            r"fixed. Still maximum likelihood for the same model: the reparameterisation changes which parameters "
            r"are fitted, not the model fitted to the data.",
            self.tier,
            width=12.4,
            size=th.SIZE_SMALL,
        )
        col = VGroup(reparam, lines, concl).arrange(DOWN, buff=0.5)
        self.place(col)
        cross = VGroup(*[Line(line0[i].get_corner(DL), line0[i].get_corner(UR), color=th.BAD, stroke_width=4)
                         for i in (2, 4)])
        with self.narrate(
            "Direct preference optimisation reparameterises the strength through the policy. "
            "The strength of a response is β times the log-ratio of the policy to a fixed reference policy, "
            "plus any function c of the prompt alone. "
            "Substitute into the Bradley-Terry difference, for two responses to the same prompt. "
            "The prompt-level term appears once with each sign, so it cancels, whatever its value. "
            "What is left is expressed entirely through the policy and the fixed reference. "
            "So no separate reward network is ever fitted, yet this is still maximum likelihood for the same "
            "Bradley-Terry model."
        ) as t:
            t.wait_until("The strength of")
            self.play(Write(reparam), run_time=1.4)
            t.wait_until("Substitute into")
            self.play(FadeIn(line0, shift=DOWN * 0.1), run_time=1.4)
            t.wait_until("The prompt-level term")
            self.play(LaggedStart(*[Create(c) for c in cross], lag_ratio=0.4), run_time=1.0)
            t.wait_until("What is left")
            self.play(line0.animate.set_color(th.INK_3), FadeIn(line1, shift=DOWN * 0.1), run_time=1.2)
            t.wait_until("So no separate")
            self.play(FadeIn(concl, shift=UP * 0.1), run_time=0.9)

    def baseline(self):
        self.slide("baseline", "A baseline is a control variate",
                   book_section="s-variance-reduction-in-policy-gradient-estimators")
        est = kit.formula(r"\hat g = \frac{1}{n}\sum_{i} \big(R(y_i) - b\big)\nabla_\theta \log \pi_\theta(y_i \mid x)",
                          size=th.SIZE_MATH_SMALL)
        ident = kit.formula(r"\mathbb{E}\big[b\,\nabla_\theta \log \pi_\theta(y)\big] = "
                            r"b\,\mathbb{E}\big[\nabla_\theta \log \pi_\theta(y)\big] = 0",
                            size=th.SIZE_MATH_SMALL, color=self.color)
        r = kit.rng(2821)
        G, reps, p1 = 16, 4000, 0.5

        def draw(b):
            y = r.random((reps, G)) < p1
            R = 10 + y + r.normal(0, 1, (reps, G))
            s = np.where(y, 1 - p1, -p1)
            return ((R - b) * s).mean(axis=1)

        e0, e1 = draw(0.0), draw(10.5)
        self.baseline_sd = (float(e0.std()), float(e1.std()))
        # The no-baseline estimate sits near a lattice (10.5 k - 80)/16, k = number of y = 1 draws;
        # bin on that lattice so the histogram is not aliased.
        edges0 = (10.5 * np.arange(2.5, 15.0, 1.0) - 80) / 16
        edges1 = np.arange(-4, 4.51, 0.05)
        c0, _ = np.histogram(e0, bins=edges0)
        c1, _ = np.histogram(e1, bins=edges1)
        ax0 = kit.axes([-4, 5, 1], [0, 0.4, 0.1], width=6.6, height=1.5, show_y_axis=False,
                       x_numbers=[-4, -2, 0, 2, 4])
        ax1 = kit.axes([-4, 5, 1], [0, 3.6, 1], width=6.6, height=1.5, show_y_axis=False,
                       x_numbers=[-4, -2, 0, 2, 4])
        h0 = kit.bars(ax0, edges0, c0 / (reps * np.diff(edges0)), color=self.colors[1], fill_opacity=0.35, stroke=1)
        h1 = kit.bars(ax1, edges1, c1 / (reps * 0.05), color=self.color, fill_opacity=0.45, stroke=0.8)
        v0 = kit.vline(ax0, 0.25, 0.4, color=th.INK_3)
        v1 = kit.vline(ax1, 0.25, 3.6, color=th.INK_3)
        l0 = kit.prose(rf"$b = 0$: mean $0.25$, sd ${e0.std():.2f}$", size=th.SIZE_LABEL, color=self.colors[1],
                       width=None)
        l1 = kit.prose(rf"$b = \mathbb{{E}}[R]$: mean $0.25$, sd ${e1.std():.2f}$", size=th.SIZE_LABEL,
                       color=self.color, width=None)
        p0 = VGroup(l0, VGroup(ax0, h0, v0)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        p1g = VGroup(l1, VGroup(ax1, h1, v1)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        plots = VGroup(p0, p1g).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        side = VGroup(
            kit.prose(r"Toy policy: two outputs, rewards near $10$, true gradient $0.25$; $4000$ estimates from "
                      r"$16$ samples each.", size=th.SIZE_SMALL, color=th.INK_3, width=4.8),
            kit.prose(r"Same centre, a tenth of the spread. GRPO uses the group's mean reward as $b$, in place of "
                      r"a trained value function.", size=th.SIZE_SMALL, color=th.INK_2, width=4.8),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        low = VGroup(plots, side).arrange(RIGHT, buff=0.6)
        col = VGroup(VGroup(est, ident).arrange(DOWN, buff=0.25), low).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "A policy-gradient estimator multiplies each sampled reward, minus a baseline b, by the score of that "
            "sample. "
            "Any baseline that does not depend on the sampled outputs leaves the expectation unchanged. "
            "The reason is the fact from the softmax slide: the score has mean zero, so the baseline term "
            "averages to zero. "
            "This is the control-variate identity of Monte Carlo. "
            "In this toy policy the rewards sit near 10, so without a baseline the estimates scatter widely. "
            "Subtract the expected reward, and the centre stays at the true gradient while the spread falls to "
            "a tenth. "
            "GRPO sets b to the mean reward of a sampled group, in place of a trained value function."
        ) as t:
            self.play(Write(est), run_time=1.4)
            t.wait_until("The reason is")
            self.play(Write(ident), run_time=1.4)
            t.wait_until("In this toy")
            self.play(FadeIn(side[0]), Create(ax0), FadeIn(l0), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in h0], lag_ratio=0.02), Create(v0), run_time=1.2)
            t.wait_until("Subtract the expected")
            self.play(Create(ax1), FadeIn(l1), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in h1], lag_ratio=0.005), Create(v1), run_time=1.4)
            t.wait_until("GRPO sets b")
            self.play(FadeIn(side[1]), run_time=0.8)

    def speculative(self):
        self.slide("speculative", "Speculative decoding: propose, accept, repair",
                   book_section="s-speculative-decoding-as-an-exact-rejection-sampling-identity")
        steps = kit.bullets(
            [
                r"Draw $x \sim q$ from the cheap draft model.",
                r"Accept with probability $\min\big(1,\ p(x)/q(x)\big)$.",
                r"On rejection, draw from the residual $\propto \max\big(0,\ p(x') - q(x')\big)$.",
            ],
            size=th.SIZE_SMALL,
            width=5.6,
        )
        n = 3
        bw, gap, unit = 0.75, 0.6, 5.0
        xs = [i * (2 * bw + gap) for i in range(n)]
        base = Line([xs[0] - bw - 0.3, 0, 0], [xs[-1] + bw + 0.3, 0, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
        names = VGroup(*[kit.math_label(rf"x_{i + 1}", size=th.SIZE_LABEL, color=th.INK_3).move_to([x, -0.3, 0])
                         for i, x in enumerate(xs)])
        qb = vbars(Q_D, [x - bw / 2 for x in xs], 0, unit, bw * 0.92, self.colors[1], opacity=0.25, stroke=2)
        pb = vbars(P_T, [x + bw / 2 for x in xs], 0, unit, bw * 0.92, th.INK_2, opacity=0.0, stroke=3)
        pb.set_z_index(2)
        mins = np.minimum(P_T, Q_D)
        res = np.maximum(P_T - Q_D, 0)
        acc = vbars(mins, [x + bw / 2 for x in xs], 0, unit, bw * 0.92, self.color, opacity=0.75)
        fill = VGroup()
        for i, x in enumerate(xs):
            if res[i] > 0:
                h = res[i] * unit
                rr = Rectangle(width=bw * 0.92, height=h, fill_color=self.colors[2], fill_opacity=0.75,
                               stroke_width=0)
                rr.move_to([x + bw / 2, mins[i] * unit + h / 2, 0])
                fill.add(rr)
        chart = VGroup(base, names, qb, pb, acc, fill)
        key = kit.legend([(r"q\ \text{(draft)}", self.colors[1]), (r"p\ \text{(target, outline)}", th.INK_2),
                          (r"\text{accepted: } \min(p, q)", self.color), (r"\text{residual: } (p - q)^+", self.colors[2])])
        nums = kit.prose(r"$p = (0.5, 0.3, 0.2)$, \ $q = (0.2, 0.5, 0.3)$. Accepted mass $0.7$; the residual puts "
                         r"the missing $0.3$ on $x_1$.", size=th.SIZE_SMALL, color=th.INK_3, width=5.6)
        left = VGroup(steps, nums).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        right = VGroup(chart, key).arrange(RIGHT, buff=0.5)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Speculative decoding speeds up generation from a large target model, p, using a cheap draft model, q. "
            "Draw a candidate token from the draft. "
            "Accept it with probability the smaller of 1 and p over q. "
            "So each token is accepted with mass equal to the smaller of p and q. "
            "That leaves a gap wherever the target wants more than the draft offered. "
            "On rejection, draw instead from the residual, proportional to the positive part of p minus q. "
            "Here the residual puts the missing 0.3 exactly where the gap is, and every bar is restored to p."
        ) as t:
            self.play(Create(base), FadeIn(names), run_time=0.6)
            t.wait_until("Draw a candidate")
            self.play(FadeIn(steps[0], shift=RIGHT * 0.1), LaggedStart(*[GrowFromEdge(b, DOWN) for b in qb],
                                                                       lag_ratio=0.2), run_time=1.0)
            t.wait_until("Accept it with")
            self.play(FadeIn(steps[1], shift=RIGHT * 0.1), LaggedStart(*[GrowFromEdge(b, DOWN) for b in pb],
                                                                       lag_ratio=0.2), run_time=1.0)
            t.wait_until("So each token")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in acc], lag_ratio=0.2), run_time=1.2)
            t.wait_until("On rejection")
            self.play(FadeIn(steps[2], shift=RIGHT * 0.1), run_time=0.6)
            t.wait_until("Here the residual")
            self.play(GrowFromEdge(fill[0], DOWN), FadeIn(key), FadeIn(nums), run_time=1.2)

    def speculative_proof(self):
        self.slide("speculative-proof", "The repair makes it exact",
                   book_section="s-speculative-decoding-as-an-exact-rejection-sampling-identity")
        d = kit.Derivation(
            [
                r"P(x, \text{accept}) &= q(x)\min\!\big(1, p(x)/q(x)\big) = \min\big(p(x), q(x)\big)",
                r"P(\text{reject}) &= 1 - \textstyle\sum_{x'} \min(p, q) = \textstyle\sum_{x'} \max(0,\ p - q)",
                r"P(x) &= \min(p, q) + P(\text{reject})\,\frac{\max(0,\ p(x) - q(x))}{\sum_{x'} \max(0,\ p - q)} = p(x)",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.45,
        )
        r = kit.rng(2822)
        N = 3000
        resid = np.maximum(P_T - Q_D, 0)
        resid = resid / resid.sum()
        out = []
        for _ in range(N):
            x = r.choice(3, p=Q_D)
            if r.random() < min(1.0, P_T[x] / Q_D[x]):
                out.append(x)
            else:
                out.append(r.choice(3, p=resid))
        freq = np.bincount(out, minlength=3) / N
        self.spec_freq = freq
        tab = kit.table([[rf"$x_{i + 1}$", f"${P_T[i]:.1f}$", f"${freq[i]:.3f}$"] for i in range(3)],
                        header=["", "$p$", "3000 draws"], align=["l", "r", "r"], size=th.SIZE_SMALL)
        note = kit.prose(r"No approximation: the speed-up comes only from the draft proposing several tokens "
                         r"cheaply before the target verifies them.", size=th.SIZE_SMALL, color=th.INK_3, width=6.6)
        low = VGroup(tab, note).arrange(RIGHT, buff=0.8)
        col = VGroup(d, low).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Here is why the output is exactly p. "
            "The chance of drawing x and accepting it is q times the acceptance probability, which is the smaller "
            "of p and q. "
            "The chance of a rejection is one minus the total accepted mass, which equals the total residual mass. "
            "Add the rejection branch, where the residual is drawn, and the residual's normaliser cancels. "
            "Term by term, the smaller of p and q plus the positive part of p minus q is p. "
            "It is classical rejection sampling, with the repair step restoring the target. "
            "Three thousand simulated draws land on the target probabilities."
        ) as t:
            t.wait_until("The chance of drawing")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("The chance of a rejection")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Add the rejection")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("Three thousand")
            self.play(FadeIn(tab.rules), *[FadeIn(VGroup(*row)) for row in tab.cells], FadeIn(note), run_time=1.0)

    def conformal(self):
        self.slide("conformal", "Conformal coverage needs only exchangeability",
                   book_section="s-conformal-prediction-applied-to-generated-outputs")
        claim = kit.formula(r"P\big(Y_{\text{test}} \in C(X_{\text{test}})\big) \ge 1 - \alpha",
                            size=th.SIZE_MATH_SMALL)
        r = kit.rng(2823)
        n, alpha = 19, 0.1
        k = int(np.ceil((n + 1) * (1 - alpha)))
        cal = np.sort(r.exponential(1.0, n))
        trials = r.exponential(1.0, (20000, n + 1))
        thr = np.sort(trials[:, :n], axis=1)[:, k - 1]
        cover = float(np.mean(trials[:, n] <= thr))
        self.coverage = cover
        line = NumberLine(x_range=[0, n + 1, 1], length=11.0, include_ticks=False, color=th.INK_3,
                          stroke_width=th.STROKE_AXIS)
        # Rank positions: the calibration scores in order, with n + 1 = 20 slots for the test score.
        pos = [line.n2p(i + 0.5) for i in range(n + 1)]
        cal_dots = VGroup(*[Dot(line.n2p(i + 1), radius=0.09, color=th.INK_3) for i in range(n)])
        slots = VGroup(*[Rectangle(width=0.4, height=0.5, stroke_color=self.color if i < k else th.BAD,
                                   stroke_width=2, fill_color=th.tint(self.color if i < k else th.BAD, 0.12),
                                   fill_opacity=1).move_to(p + UP * 0.6) for i, p in enumerate(pos)])
        cut = DashedLine(line.n2p(k) + DOWN * 0.3, line.n2p(k) + UP * 1.2, color=th.INK_2, stroke_width=2.5)
        cut_lab = kit.math_label(rf"k = \lceil (n+1)(1-\alpha) \rceil = {k}", size=th.SIZE_LABEL, color=th.INK_2)
        cut_lab.next_to(cut, UP, buff=0.1)
        lab = kit.prose(rf"$n = {n}$ calibration scores, sorted. The test score's rank is uniform on "
                        rf"$\{{1, \ldots, {n + 1}\}}$.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        pic = VGroup(line, cal_dots, slots, cut, cut_lab)
        res = kit.prose(rf"$P(\text{{rank}} \le {k}) = {k}/{n + 1} = {k / (n + 1):.2f}$. Simulated coverage over "
                        rf"20{{,}}000 trials: ${cover:.3f}$.", size=th.SIZE_SMALL, color=self.color, width=None)
        use = kit.prose(r"For generation: how many completions to sample before the set holds an admissible "
                        r"answer, or how far to walk back a claim. No assumption on the model's correctness.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        col = VGroup(claim, lab, pic, res, use).arrange(DOWN, buff=0.38)
        self.place(col)
        test = Dot(radius=0.12, color=self.colors[1]).move_to(slots[0])
        seq = [3, 11, 17, 6, 19, 9]
        with self.narrate(
            "Conformal prediction gives a coverage guarantee with no assumption that the model is right. "
            "If the calibration and test data are exchangeable, the conformal set at level one minus α covers "
            "the truth with at least that probability, marginally. "
            "The proof is a rank argument. "
            "Sort the calibration scores. "
            "Under exchangeability, the test score is equally likely to land in any of the n plus 1 slots. "
            "Keep the first k slots, and coverage is k over n plus 1: here 18 over 20, which is 0.9. "
            "Applied to generation, the guarantee can set how many completions to sample, or how far to walk "
            "back a claim before it meets a factuality target."
        ) as t:
            self.play(Write(claim), run_time=1.2)
            t.wait_until("Sort the calibration")
            self.play(Create(line), LaggedStart(*[FadeIn(dd, scale=0.5) for dd in cal_dots], lag_ratio=0.05),
                      FadeIn(lab), run_time=1.2)
            t.wait_until("Under exchangeability")
            self.play(LaggedStart(*[FadeIn(s) for s in slots], lag_ratio=0.03), FadeIn(test), run_time=1.0)
            for j in seq:
                self.play(test.animate.move_to(slots[j]), run_time=0.45)
            t.wait_until("Keep the first k")
            self.play(Create(cut), FadeIn(cut_lab), FadeOut(test), run_time=0.8)
            self.play(FadeIn(res), run_time=0.8)
            t.wait_until("Applied to generation")
            self.play(FadeIn(use), run_time=0.8)

    def watermark(self):
        self.slide("watermark", "Detecting a watermark is a one-sided test",
                   book_section="s-watermark-detection-as-a-hypothesis-test")
        T, gam, G = 200, 0.25, 80
        mean, sd = gam * T, np.sqrt(T * gam * (1 - gam))
        zval = (G - mean) / sd
        self.z = zval
        f = kit.formula(r"z = \frac{G - \gamma T}{\sqrt{T\gamma(1-\gamma)}}", size=th.SIZE_MATH_SMALL)
        null = kit.prose(r"$H_0$: text not from the watermarked sampler, so $G \sim \operatorname{Binomial}(T, "
                         r"\gamma)$ is treated as the count of green tokens.", size=th.SIZE_SMALL, color=th.INK_2,
                         width=5.4)
        calc = kit.formula(rf"\frac{{80 - 50}}{{\sqrt{{200 \times 0.25 \times 0.75}}}} = \frac{{30}}{{6.12}} "
                           rf"\approx {zval:.2f}", size=th.SIZE_MATH_SMALL, color=self.color)
        pval = kit.prose(r"Approximately $N(0,1)$ under $H_0$, by the central limit theorem: the one-sided p-value "
                         r"is below $10^{-5}$.", size=th.SIZE_SMALL, color=th.INK_3, width=5.4)
        ax = kit.axes([20, 90, 10], [0, 0.075, 0.025], width=6.0, height=2.8, show_y_axis=False,
                      x_numbers=[20, 30, 40, 50, 60, 70, 80, 90])
        dens = kit.density(ax, lambda x: stats.norm.pdf(x, mean, sd), color=th.INK_4, fill_opacity=0.15)
        obs = kit.vline(ax, G, 0.06, color=self.color)
        obs_lab = kit.math_label(r"G = 80", size=th.SIZE_LABEL, color=self.color).next_to(obs, UP, buff=0.1)
        nl = kit.prose(r"Null: mean $\gamma T = 50$, sd $6.12$.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        plot = VGroup(ax, dens, obs, obs_lab)
        cap = kit.prose(r"$T = 200$ tokens, green fraction $\gamma = 0.25$, $G = 80$ green.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=None)
        right = VGroup(cap, nl, plot).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        left = VGroup(null, f, calc, pval).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A watermarking scheme splits the vocabulary at each step into a pseudo-random green list, a "
            "fraction γ of the words. "
            "Under the null hypothesis that a text did not come from the watermarked sampler, the green count G "
            "in T tokens is treated as binomial with T trials and probability γ. "
            "Standardise the count. "
            "Take 200 tokens with γ equal to a quarter: the null centres on 50 green tokens, with standard "
            "deviation 6.12. "
            "A text with 80 green tokens gives z of about 4.9. "
            "The central limit theorem makes z approximately standard normal under the null, so the one-sided "
            "p-value is tiny: the one-sided test of a binomial proportion."
        ) as t:
            t.wait_until("Under the null")
            self.play(FadeIn(null), run_time=0.8)
            t.wait_until("Standardise the count")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Take 200 tokens")
            self.play(FadeIn(cap), Create(ax), FadeIn(dens), FadeIn(nl), run_time=1.2)
            t.wait_until("A text with 80")
            self.play(Create(obs), FadeIn(obs_lab), Write(calc), run_time=1.4)
            t.wait_until("The central limit")
            self.play(FadeIn(pval), run_time=0.8)

    def grpo_bias(self):
        self.slide("grpo-bias", "GRPO’s baseline includes its own sample", book_section="s-where-the-conditions-bite")
        d = kit.Derivation(
            [
                r"\bar R &= \tfrac{1}{G} R_i + \tfrac{1}{G}\textstyle\sum_{j \ne i} R_j",
                r"\mathbb{E}\big[(R_i - \bar R)\,\nabla_\theta \log \pi_\theta(y_i)\big] &= (1 - 1/G)\,\nabla J",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        r = kit.rng(2824)
        G, reps = 4, 200000
        y = r.random((reps, G)) < 0.5
        R = y.astype(float) + r.normal(0, 0.5, (reps, G))
        s = np.where(y, 0.5, -0.5)
        gm = float(((R - R.mean(axis=1, keepdims=True)) * s).mean())
        loo = float(((R - (R.sum(axis=1, keepdims=True) - R) / (G - 1)) * s).mean())
        self.grpo = (gm, loo)
        vals = [0.25, gm, loo]
        names = [r"\nabla J", r"\text{group mean}", r"\text{leave one out}"]
        cols = [th.INK_4, th.BAD, self.color]
        bw, gap, unit = 1.0, 1.3, 12.0
        xs = [i * (bw + gap) for i in range(3)]
        base = Line([xs[0] - bw, 0, 0], [xs[-1] + bw, 0, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
        bars = VGroup(*[vbars([v], [x], 0, unit, bw, c, opacity=0.6)[0] for v, x, c in zip(vals, xs, cols)])
        labs = VGroup(*[kit.math_label(nm, size=th.SIZE_LABEL, color=th.INK_2).move_to([x, -0.32, 0])
                        for nm, x in zip(names, xs)])
        nums = VGroup(*[kit.math_label(f"{v:.3f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(b, UP, buff=0.1)
                        for v, b in zip(vals, bars)])
        cap = kit.prose(rf"$G = 4$, toy policy, 200{{,}}000 groups: ratio ${gm / 0.25:.2f}$.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None)
        chart = VGroup(cap, VGroup(base, bars, labs, nums)).arrange(DOWN, buff=0.3)
        notes = kit.bullets(
            [
                r"One update per group: a shrunken but correctly directed gradient. The leave-one-out mean removes "
                r"the factor exactly.",
                r"Several steps on one group: later steps are off-policy, an importance-weighted quantity whose bias "
                r"the derivation never controls.",
            ],
            size=th.SIZE_SMALL,
            width=6.4,
            buff=0.3,
        )
        left = VGroup(d, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(left, chart).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The baseline argument needs b independent of the sample it multiplies. "
            "GRPO's group mean includes the sample's own reward. "
            "Split the mean into that sample's share and the rest. "
            "The rest is independent and contributes nothing, but the own share shrinks the expected gradient to "
            "one minus 1 over G times the true gradient. "
            "With groups of 4, a simulation lands at three quarters of the truth, and the leave-one-out mean "
            "recovers it exactly. "
            "That bias only rescales the step. "
            "Reusing one group for several gradient steps is worse: the policy has moved, the samples are "
            "off-policy, and the derivation never accounts for that bias."
        ) as t:
            t.wait_until("Split the mean")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The rest is independent")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("With groups of 4")
            self.play(FadeIn(cap), Create(base), FadeIn(labs), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.3), FadeIn(nums), run_time=1.4)
            t.wait_until("That bias only")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("Reusing one group")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.1), run_time=0.7)

    def one_strength(self):
        self.slide("one-strength", "One strength averages away disagreement", book_section="s-where-the-conditions-bite")
        groups = [("60% of annotators", 0.9, self.color), ("40% of annotators", 0.1, self.colors[1])]
        pooled = 0.6 * 0.9 + 0.4 * 0.1
        gap = float(np.log(pooled / (1 - pooled)))
        self.bt_gap = gap
        bw, unit = 1.3, 3.4
        xs = [0, 2.6, 5.4]
        base = Line([xs[0] - 1.0, 0, 0], [xs[-1] + 1.0, 0, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
        half = DashedLine([xs[0] - 1.0, 0.5 * unit, 0], [xs[-1] + 1.0, 0.5 * unit, 0], color=th.INK_4, stroke_width=2)
        vals = [0.9, 0.1, pooled]
        cols = [self.color, self.colors[1], th.INK_3]
        bars = VGroup(*[vbars([v], [x], 0, unit, bw, c, opacity=0.6)[0] for v, x, c in zip(vals, xs, cols)])
        labs = VGroup(
            kit.label("group 1: 60%", size=th.SIZE_LABEL, color=th.INK_2).move_to([xs[0], -0.32, 0]),
            kit.label("group 2: 40%", size=th.SIZE_LABEL, color=th.INK_2).move_to([xs[1], -0.32, 0]),
            kit.label("pooled fit", size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD).move_to([xs[2], -0.32, 0]),
        )
        nums = VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(b, UP, buff=0.1)
                        for v, b in zip(vals, bars)])
        ylab = kit.math_label(r"P(A \succ B)", size=th.SIZE_LABEL, color=th.INK_3)
        ylab.next_to(base, UP, buff=unit + 0.3).align_to(base, LEFT)
        chart = VGroup(ylab, base, half, bars, labs, nums)
        side = VGroup(
            kit.prose(r"Bradley-Terry gives each response one scalar $r(y)$: a single, shared ordering.",
                      size=th.SIZE_SMALL, width=5.0),
            kit.prose(rf"Each group: strength gap $\pm\log 9 \approx \pm 2.20$. Pooled: $\operatorname{{logit}}"
                      rf"(0.58) \approx {gap:.2f}$, a mild preference.", size=th.SIZE_SMALL, color=th.INK_2,
                      width=5.0),
            kit.prose("Internally consistent, and an Elo-style leaderboard reports it, yet a real, structured "
                      "disagreement has been averaged away.", size=th.SIZE_SMALL, color=th.BAD, width=5.0),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(chart, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "The second condition that bites is Bradley-Terry's single global strength. "
            "The model gives each response one scalar, which assumes one shared preference ordering. "
            "Suppose 60 percent of annotators prefer A nine times in ten, and the other 40 percent prefer B "
            "nine times in ten. "
            "Pooled, A wins 58 percent of votes, and the fitted strength gap is about 0.32. "
            "That reads as a mild, shared preference for A. "
            "It is an internally consistent number, and a leaderboard will report it, but it averages away a "
            "real, structured disagreement instead of reporting it."
        ) as t:
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("Suppose 60 percent")
            self.play(Create(base), Create(half), FadeIn(ylab), FadeIn(labs[:2]), run_time=0.8)
            self.play(GrowFromEdge(bars[0], DOWN), FadeIn(nums[0]), run_time=0.7)
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(nums[1]), run_time=0.7)
            t.wait_until("Pooled, A wins")
            self.play(GrowFromEdge(bars[2], DOWN), FadeIn(nums[2]), FadeIn(labs[2]), FadeIn(side[1]), run_time=1.0)
            t.wait_until("It is an internally")
            self.play(FadeIn(side[2]), run_time=0.8)
