"""Chapter 28, undergraduate tier: cross-entropy, sampling knobs, scaling, evaluation.

Teaches from content/chapters/28-statistics-inside-language-models/undergrad.md.

Numbers (checked with numpy and scipy in a scratch script):

- Cost curve: -ln 0.9 = 0.105 and -ln 0.1 = 2.303 nats.
- Perplexity of a uniform choice among 20 tokens: loss ln 20 = 2.996 nats,
  so PPL = e^(ln 20) = 20.
- Temperature illustration, logits z = (2, 1, 0.5, 0, -1): softmax at
  tau = 1 is (0.563, 0.207, 0.126, 0.076, 0.028); at tau = 0.5 it is
  (0.829, 0.112, 0.041, 0.015, 0.002); at tau = 2 it is (0.3745, 0.227,
  0.177, 0.138, 0.084). Each sums to 1. Shown to two
  decimals: 0.83, 0.56, 0.37 (from 0.3745, not 0.375).
- Top-p illustration, p = 0.9 on (0.42, 0.23, 0.15, 0.09, 0.06, 0.03, 0.02):
  cumulative sums 0.42, 0.65, 0.80, 0.89, 0.95, so the nucleus is the top 5
  words (mass 0.95); renormalised: (0.442, 0.242, 0.158, 0.095, 0.063).
- Scaling illustration (simulated, kit.rng(2811)): losses
  L = (1 + (1e11/N)^0.12) x lognormal noise (sd 0.01) at log10 N = 6, 6.5,
  ..., 9. The least-squares line on log10 axes has slope -0.087 (so the
  fitted alpha is 0.087), residual sd 0.005. Beyond the fitted range the
  simulated truth at log10 N = 10, 11, 12 is 2.32, 2.00, 1.76 against the
  line's 2.21, 1.81, 1.48: the line overpredicts the gain.
- Calibration illustration (simulated, kit.rng(2812)): 2000 predictions,
  stated confidence uniform on 0.5 to 1, correct with probability
  0.5 + 0.6 (c - 0.5). Bins of width 0.1 have observed accuracy 0.525,
  0.605, 0.643, 0.705, 0.715 at mean confidence 0.55, 0.651, 0.75, 0.852,
  0.948; overall accuracy 0.64. The scene recomputes these and shows them.
- Paired comparison illustration: 200 questions, A right on 120 (0.60),
  B right on 130 (0.65); B alone right on 18, A alone right on 8.
  Unpaired SE = sqrt(0.6 x 0.4/200 + 0.65 x 0.35/200) = 0.0483, so the gap
  0.05 is 1.03 SE. Paired: D-bar = 0.05, s_D = 0.358 (dividing by n - 1),
  SE = 0.358/sqrt(200) = 0.0253, so the gap is 1.98 SE.
- Worked example: -ln 0.5 = 0.693, -ln 0.2 = 1.609, -ln 0.8 = 0.223,
  -ln 0.4 = 0.916; sum 3.441; mean 0.860 nats; PPL = e^0.860 = 2.36.
"""

from manim import *

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

EXTRA_SAY = [
    ("τ", "tau"),
    ("θ", "theta"),
    ("log₁₀", "log ten"),
]


def voiced(text: str) -> str:
    out = []
    for sentence in split_sentences(text):
        for a, b in EXTRA_SAY:
            sentence = sentence.replace(a, b)
        v = spoken(sentence)
        out.append(v[:1].upper() + v[1:])
    return " ".join(out)


def softmax(z, tau=1.0):
    e = np.exp(np.asarray(z, dtype=float) / tau)
    return e / e.sum()


LOGITS = [2.0, 1.0, 0.5, 0.0, -1.0]
WORKED = [0.5, 0.2, 0.8, 0.4]


def prob_bars(probs, xs, y0, unit, bar_w, colors, labels=True, fmt="{:.2f}", opacity=0.85):
    """Bars for a probability vector at fixed screen positions."""
    g = VGroup()
    for i, x in enumerate(xs):
        h = max(probs[i] * unit, 0.02)
        bar = Rectangle(width=bar_w, height=h, fill_color=colors[i], fill_opacity=opacity, stroke_width=0)
        bar.move_to([x, y0 + h / 2, 0])
        g.add(bar)
        if labels:
            g.add(kit.math_label(fmt.format(probs[i]), size=th.SIZE_LABEL, color=th.INK_3).next_to(bar, UP, 0.1))
    return g


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in EXTRA_SAY):
            say = voiced(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Statistics inside language models, made precise. "
                "Where is all of this hiding inside a model that predicts the next token?"
            )
        )
        self.tools()
        self.factorise()
        self.cross_entropy()
        self.perplexity()
        self.temperature()
        self.top_p()
        self.scaling()
        self.calibration()
        self.paired()
        self.teacher_forcing()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"Cross-entropy is the average negative log-likelihood: training is MLE.",
                r"Perplexity $e^{\mathcal{L}}$ is an effective number of choices per token.",
                r"Temperature and top-$p$ reshape $p_\theta$ before the draw; $\theta$ is unchanged.",
                r"Scaling laws are log-log regressions; scores are estimates, best compared paired.",
            ],
            narration=(
                "Here is what to keep. Cross-entropy is the average negative log-probability of the real next "
                "token, so minimising it is maximum likelihood. "
                "Perplexity, e to the cross-entropy, is the effective number of options per token. "
                "Temperature and top-p reshape the distribution before the draw, without touching the "
                "parameters. "
                "A scaling law is a straight line on log axes, fitted by least squares, and a benchmark score is "
                "an estimate, best compared with a paired standard error."
            ),
            stepping_up=(
                "The postgraduate lecture names the exponential family behind the softmax, derives the "
                "Bradley-Terry likelihood behind preference learning, and shows why speculative decoding is exact."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def tools(self):
        self.slide("tools", "Five tools you already have", book_section="s-what-you-already-know")
        pairs = [
            ("Maximum likelihood", "chapter 14", "training"),
            ("Log turns products into sums", "chapter 14", "cross-entropy"),
            (r"Standard error $\propto 1/\sqrt{n}$", "chapters 1 and 11", "benchmark scores"),
            ("Least squares on log axes", "chapter 4", "scaling laws"),
            ("Paired comparison", "same units, shared variance", "comparing two models"),
        ]
        rows = VGroup()
        for tool, where, use in pairs:
            a = kit.prose(tool, size=th.SIZE_SMALL, color=th.INK, width=None)
            b = kit.label(where, size=th.SIZE_LABEL, color=th.INK_4)
            left = VGroup(a, b).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
            arrow = Arrow(LEFT * 0.5, RIGHT * 0.5, buff=0, color=th.INK_4, stroke_width=3,
                          max_tip_length_to_length_ratio=0.25)
            c = kit.label(use, size=th.SIZE_SMALL, color=self.color, weight=SEMIBOLD)
            rows.add(VGroup(left, arrow, c))
        width_left = max(r[0].width for r in rows)
        for r in rows:
            r[0].move_to(ORIGIN, aligned_edge=LEFT)
            r[1].move_to([width_left + 0.9, r[0].get_center()[1], 0])
            r[2].next_to(r[1], RIGHT, buff=0.4)
        rows.arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        self.place(rows)
        with self.narrate(
            "The school lecture said training makes real text probable, without naming the quantity it "
            "minimises. "
            "This lecture makes it precise, with tools you already have. "
            "Maximum likelihood, from chapter 14, is what training does. "
            "Taking logs turns the product of probabilities into a sum, which is the cross-entropy. "
            "The standard error, shrinking like one over root n, measures benchmark scores. "
            "Least squares on log axes fits a scaling law. "
            "And a paired comparison is how to compare two models on the same questions."
        ) as t:
            for i, cue in enumerate(["Maximum likelihood, from", "Taking logs", "The standard error",
                                     "Least squares", "And a paired"]):
                t.wait_until(cue)
                self.play(FadeIn(rows[i][0], shift=RIGHT * 0.1), GrowArrow(rows[i][1]),
                          FadeIn(rows[i][2], shift=RIGHT * 0.1), run_time=0.8)

    def factorise(self):
        self.slide("factorise", "A distribution over text, one token at a time",
                   book_section="s-training-as-maximum-likelihood")
        f = kit.formula(r"p_\theta(x_{1:T}) = \prod_{t=1}^{T} p_\theta(x_t \mid x_{<t})")
        toks = ["The", "cat", "sat", "on", "the", "mat"]
        boxes = VGroup()
        for w in toks:
            r = RoundedRectangle(width=1.35, height=0.7, corner_radius=0.1, fill_color=th.SUNK, fill_opacity=1,
                                 stroke_color=th.RULE_STRONG, stroke_width=1.5)
            boxes.add(VGroup(r, kit.label(w, size=th.SIZE_SMALL, color=th.INK)))
        boxes.arrange(RIGHT, buff=0.35)
        subs = VGroup(*[kit.math_label(f"x_{i + 1}", size=th.SIZE_LABEL, color=th.INK_3).next_to(b, DOWN, 0.15)
                        for i, b in enumerate(boxes)])
        target = 4  # predict x_5 from x_1..x_4
        brace = Brace(VGroup(*boxes[:target]), UP, color=self.color, buff=0.15)
        btxt = kit.math_label(r"x_{<5}\ \text{(the context)}", size=th.SIZE_LABEL, color=self.color)
        btxt.next_to(brace, UP, buff=0.1)
        hl = SurroundingRectangle(boxes[target], color=self.colors[1], buff=0.06, corner_radius=0.1)
        ptxt = kit.math_label(r"p_\theta(x_5 \mid x_{<5})", size=th.SIZE_LABEL, color=self.colors[1])
        ptxt.next_to(hl, UP, buff=0.55)
        strip = VGroup(boxes, subs, brace, btxt, hl, ptxt)
        note = kit.prose(r"$\theta$ collects the model's parameters; $x_{<t}$ is shorthand for $x_1,\ldots,x_{t-1}$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(f, strip, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "A language model defines a probability for a whole sequence of tokens by factorising it, one "
            "token at a time. "
            "Each token gets a conditional probability, given every token before it, and the sequence "
            "probability is the product. "
            "Here the fifth token is predicted from the four before it, its context. "
            "θ collects the model's parameters. "
            "The same θ produces every one of these conditionals, at every position."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("Each token gets")
            self.play(LaggedStart(*[FadeIn(b) for b in boxes], lag_ratio=0.12), FadeIn(subs), run_time=1.2)
            t.wait_until("Here the fifth")
            self.play(GrowFromCenter(brace), FadeIn(btxt), Create(hl), FadeIn(ptxt), run_time=1.0)
            t.wait_until("θ collects")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("The same θ")
            for k in (1, 2, 3, 5):
                hl2 = SurroundingRectangle(boxes[k], color=self.colors[1], buff=0.06, corner_radius=0.1)
                self.play(Transform(hl, hl2), run_time=0.35)
            hl3 = SurroundingRectangle(boxes[target], color=self.colors[1], buff=0.06, corner_radius=0.1)
            self.play(Transform(hl, hl3), run_time=0.35)

    def cross_entropy(self):
        self.slide("cross-entropy", "Cross-entropy is a negative log-likelihood",
                   book_section="s-training-as-maximum-likelihood")
        d = kit.Derivation(
            [
                r"\mathcal{L}(\theta) &= -\frac{1}{T}\sum_{t=1}^{T} \log p_\theta(x_t \mid x_{<t})",
                r"T\,\mathcal{L}(\theta) &= -\log \prod_{t=1}^{T} p_\theta(x_t \mid x_{<t})",
                r"&= -\log L(\theta \mid x_{1:T})",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        ax = kit.axes([0, 1, 0.1], [0, 3.5, 0.5], width=5.0, height=3.4, x_numbers=[0, 0.5, 1],
                      y_numbers=[0, 1, 2, 3], decimals=1, x_label="p", y_label=r"-\ln p")
        curve = ax.plot(lambda p: -np.log(p), x_range=[0.03, 1, 0.005], color=self.color, stroke_width=th.STROKE_CURVE)
        sure = Dot(ax.c2p(0.9, -np.log(0.9)), radius=0.08, color=self.color)
        shock = Dot(ax.c2p(0.1, -np.log(0.1)), radius=0.08, color=th.BAD)
        st = kit.math_label(r"p = 0.9:\ 0.105", size=th.SIZE_LABEL, color=self.color).next_to(sure, UP, buff=0.45)
        st.shift(LEFT * 0.6)
        sh = kit.math_label(r"p = 0.1:\ 2.303", size=th.SIZE_LABEL, color=th.BAD).next_to(shock, RIGHT, buff=0.15)
        plot = VGroup(ax, curve, sure, shock, st, sh)
        mle = kit.prose(r"Minimising $\mathcal{L}$ is maximising the likelihood: training is MLE, on overlapping "
                        r"contexts rather than independent observations.", size=th.SIZE_SMALL, color=th.INK_3,
                        width=6.6)
        left = VGroup(d, mle).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Training minimises the cross-entropy loss. "
            "It is the average, over every position, of the negative log-probability the model gave the real "
            "next token. "
            "Each term is a cost. "
            "A token the model was sure of, at probability 0.9, costs about 0.1. "
            "A token it thought unlikely, at 0.1, costs about 2.3. "
            "Multiply the loss by T, and the sum of logs becomes the log of a product. "
            "That product is the likelihood, so T times the loss is the negative log-likelihood of chapter 14. "
            "Minimising cross-entropy is maximum likelihood, over tokens whose contexts overlap."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Each term is a cost")
            self.play(Create(ax), Create(curve), run_time=1.2)
            t.wait_until("A token the model was sure")
            self.play(FadeIn(sure, scale=0.5), FadeIn(st), run_time=0.6)
            t.wait_until("A token it thought")
            self.play(FadeIn(shock, scale=0.5), FadeIn(sh), run_time=0.6)
            t.wait_until("Multiply the loss")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("That product is")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Minimising cross-entropy")
            self.play(FadeIn(mle), run_time=0.8)

    def perplexity(self):
        self.slide("perplexity", "Perplexity: how many options, in effect",
                   book_section="s-training-as-maximum-likelihood")
        f = kit.formula(r"\operatorname{PPL} = e^{\mathcal{L}(\theta)}", r"\quad (\mathcal{L} \text{ in nats})")
        f[1].set_color(th.INK_3)
        k = 20
        ax = kit.axes([0, k, 1], [0, 0.06, 0.05], width=7.0, height=1.8, show_y_axis=False)
        bars = kit.bars(ax, np.arange(k + 1), np.full(k, 1 / k), color=self.color, fill_opacity=0.45, stroke=1.2)
        cap = kit.prose(r"A fair choice among 20 tokens: each costs $\ln 20$.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=None)
        chain = kit.formula(r"\mathcal{L} = \ln 20 \approx 3.00 \ \Rightarrow\ \operatorname{PPL} = e^{\ln 20} = 20",
                            size=th.SIZE_MATH_SMALL, color=self.color)
        note = kit.prose(r"A real model with perplexity 20 is, on average, as uncertain per token as this fair choice, "
                         r"even though no single step offers it 20 equally likely words.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        col = VGroup(f, VGroup(cap, VGroup(ax, bars)).arrange(DOWN, buff=0.25), chain, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "A loss in nats is hard to picture. "
            "Perplexity rescales it: e to the power of the cross-entropy. "
            "Here is why that helps. "
            "Suppose the model always makes a fair choice among 20 tokens. "
            "Every token then costs log 20, about 3 nats, so the cross-entropy is log 20 and the perplexity is "
            "exactly 20. "
            "So a real model with perplexity 20 is, on average, as uncertain per token as that fair choice, even "
            "though no single step offers it 20 equally likely words."
        ) as t:
            t.wait_until("Perplexity rescales")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Suppose the model")
            self.play(Create(ax), FadeIn(cap), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.05),
                      run_time=1.6)
            t.wait_until("Every token then")
            self.play(Write(chain), run_time=1.4)
            t.wait_until("So a real model")
            self.play(FadeIn(note), run_time=0.8)

    def temperature(self):
        self.slide("temperature", "Temperature sharpens or flattens the draw",
                   book_section="s-reshaping-the-distribution-before-drawing-from-it")
        f = kit.formula(r"p_\tau(w) = \frac{\exp(z_w/\tau)}{\sum_{w'} \exp(z_{w'}/\tau)}", size=th.SIZE_MATH_SMALL)
        words = ["sunny", "cloudy", "rainy", "windy", "snowy"]
        cols = [self.color] + [self.colors[1]] * 4
        bar_w, gap, unit = 0.85, 0.4, 3.2
        n = len(words)
        total = n * bar_w + (n - 1) * gap
        base = Line([-total / 2 - 0.2, 0, 0], [total / 2 + 0.2, 0, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
        names = VGroup(*[kit.label(w, size=th.SIZE_LABEL, color=th.INK_2).move_to(
            [-total / 2 + bar_w / 2 + i * (bar_w + gap), -0.3, 0]) for i, w in enumerate(words)])
        frame = Rectangle(width=total + 0.4, height=unit + 0.6, stroke_opacity=0).move_to([0, (unit + 0.6) / 2, 0])
        prompt = kit.prose(r"Tomorrow will be \rule{1.2cm}{0.5pt}", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        chart = VGroup(prompt, VGroup(frame, base, names)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        rows = [[r"$\tau$", r"$p(\text{sunny})$"]]
        tab = kit.table([[r"$0.5$", "$0.83$"], [r"$1$", "$0.56$"], [r"$2$", "$0.37$"]],
                        header=[r"$\tau$", r"$p_\tau(\text{sunny})$"], align=["c", "r"])
        logits = kit.math_label(r"z = (2,\ 1,\ 0.5,\ 0,\ -1)", size=th.SIZE_LABEL, color=th.INK_3)
        side = VGroup(f, logits, tab).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(chart, side).arrange(RIGHT, buff=0.8)
        self.place(row)
        del rows
        xs = [nm.get_center()[0] for nm in names]
        y0 = base.get_center()[1]
        sc = base.width / (total + 0.4)
        tau = ValueTracker(1.0)
        live = always_redraw(lambda: prob_bars(softmax(LOGITS, tau.get_value()), xs, y0, unit * sc, bar_w * sc, cols))
        tlab = always_redraw(lambda: kit.math_label(rf"\tau = {tau.get_value():.2f}", size=th.SIZE_BODY,
                                                    color=self.color).move_to(frame.get_corner(UR) + LEFT * 1.0
                                                                              + DOWN * 0.3))
        with self.narrate(
            "Generation draws the next token from the model's distribution, but rarely from it unmodified. "
            "Temperature, τ, divides the logits before the softmax. "
            "At τ equal to 1 nothing changes: sunny gets 0.56. "
            "Lower the temperature to a half, and the distribution sharpens toward the top word, which rises "
            "to 0.83. "
            "Raise it to 2, and it flattens toward uniform: sunny falls to 0.37. "
            "Every setting gives a valid distribution, and none of them changes the parameters θ."
        ) as t:
            self.play(Create(base), FadeIn(names), FadeIn(prompt), run_time=0.8)
            t.wait_until("Temperature, τ")
            self.play(Write(f), FadeIn(logits), run_time=1.2)
            t.wait_until("At τ equal to 1")
            self.add(live, tlab)
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("Lower the temperature")
            self.play(tau.animate.set_value(0.5), FadeIn(VGroup(*tab.cells[1])), run_time=2.0)
            t.wait_until("Raise it to 2")
            self.play(tau.animate.set_value(2.0), FadeIn(VGroup(*tab.cells[3])), run_time=2.4)

    def top_p(self):
        self.slide("top-p", "Top-p keeps the smallest set that covers p",
                   book_section="s-reshaping-the-distribution-before-drawing-from-it")
        words = ["great", "good", "fine", "long", "bad", "odd", "blue"]
        probs = np.array([0.42, 0.23, 0.15, 0.09, 0.06, 0.03, 0.02])
        keep = 5
        renorm = np.r_[probs[:keep] / probs[:keep].sum(), np.zeros(len(probs) - keep)]
        bar_w, gap, unit = 0.85, 0.35, 5.5
        n = len(words)
        total = n * bar_w + (n - 1) * gap
        xs = [-total / 2 + bar_w / 2 + i * (bar_w + gap) for i in range(n)]
        base = Line([-total / 2 - 0.2, 0, 0], [total / 2 + 0.2, 0, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
        names = VGroup(*[kit.label(w, size=th.SIZE_LABEL, color=th.INK_2).move_to([x, -0.3, 0])
                         for w, x in zip(words, xs)])
        ghost = Rectangle(width=total + 0.4, height=0.5 * unit + 0.5, stroke_opacity=0).move_to(
            [0, (0.5 * unit + 0.5) / 2, 0])
        prompt = kit.prose(r"The film was \rule{1.2cm}{0.5pt}", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        chart = VGroup(prompt, VGroup(ghost, base, names)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        cum = np.cumsum(probs)
        tab = kit.table([[w, f"${c:.2f}$"] for w, c in zip(words[:keep], cum[:keep])],
                        header=["word", "running total"], align=["l", "r"], size=th.SIZE_SMALL, row_gap=0.18)
        rule = kit.prose(r"Stop at the first total $\ge p = 0.9$: five words, mass $0.95$. Divide each by $0.95$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
        side = VGroup(tab, rule).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(chart, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        sc = base.width / (total + 0.4)
        xs = [nm.get_center()[0] for nm in names]
        y0 = base.get_center()[1]
        cols = [self.color] * keep + [self.colors[1]] * (n - keep)
        before = prob_bars(probs, xs, y0, unit * sc, bar_w * sc, cols)
        cut = prob_bars(probs, xs, y0, unit * sc, bar_w * sc, cols[:keep] + [th.RULE_STRONG] * (n - keep), labels=True)
        after = VGroup(prob_bars(renorm[:keep], xs[:keep], y0, unit * sc, bar_w * sc, cols[:keep]),
                       prob_bars(probs[keep:], xs[keep:], y0, unit * sc, bar_w * sc, [th.RULE_STRONG] * (n - keep),
                                 labels=False))
        with self.narrate(
            "Top-p sampling, also called nucleus sampling, truncates the distribution instead. "
            "Sort the words by probability and add them up from the top. "
            "Stop at the smallest set whose total reaches p, here 0.9. "
            "Four words reach only 0.89, so the nucleus is the top five, with total 0.95. "
            "Drop the rest. "
            "Divide each kept probability by 0.95, so they add to 1 again, and draw from the result. "
            "Like temperature, this changes what gets sampled, not the model's parameters."
        ) as t:
            self.play(FadeIn(prompt), Create(base), FadeIn(names), FadeIn(before), run_time=1.0)
            t.wait_until("Sort the words")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(VGroup(*tab.cells[i])) for i in range(1, keep + 1)], lag_ratio=0.3),
                      run_time=1.6)
            t.wait_until("Drop the rest")
            self.play(Transform(before, cut), run_time=0.8)
            t.wait_until("Divide each kept")
            self.play(Transform(before, after), FadeIn(rule), run_time=1.4)

    def scaling(self):
        self.slide("scaling-law", "A scaling law is a straight line on log axes",
                   book_section="s-scaling-laws-as-regression")
        r = kit.rng(2811)
        lN = np.arange(6, 9.01, 0.5)
        E, Nc, a = 1.0, 1e11, 0.12
        L = (E + (Nc / 10 ** lN) ** a) * np.exp(r.normal(0, 0.01, len(lN)))
        y = np.log10(L)
        slope, icpt = np.polyfit(lN, y, 1)
        self.alpha_hat = -slope
        far = np.array([10.0, 11.0, 12.0])
        y_far = np.log10(E + (Nc / 10 ** far) ** a)
        ax = kit.axes([5.5, 12.5, 1], [0.1, 0.75, 0.1], width=7.4, height=4.0,
                      x_numbers=[6, 7, 8, 9, 10, 11, 12], x_label=r"\log_{10} N", y_label=r"\log_{10} L")
        for v in (0.2, 0.4, 0.6):
            yl = kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2, color=th.INK_3)
            yl.next_to(ax.c2p(5.5, v), LEFT, buff=0.14)
            ax.add(yl)
        pts = VGroup(*[Dot(ax.c2p(x, v), radius=0.07, color=self.color) for x, v in zip(lN, y)])
        fit_in = Line(ax.c2p(5.8, slope * 5.8 + icpt), ax.c2p(9.2, slope * 9.2 + icpt), color=self.color,
                      stroke_width=4)
        fit_out = DashedLine(ax.c2p(9.2, slope * 9.2 + icpt), ax.c2p(12.3, slope * 12.3 + icpt), color=self.color,
                             stroke_width=3)
        span = Rectangle(width=ax.c2p(9.25, 0)[0] - ax.c2p(5.75, 0)[0], height=ax.y_length,
                         fill_color=th.tint(self.color, 0.08), fill_opacity=1, stroke_width=0)
        span.move_to([(ax.c2p(9.25, 0)[0] + ax.c2p(5.75, 0)[0]) / 2, ax.c2p(0, 0.425)[1], 0]).set_z_index(-2)
        span_lab = kit.label("fitted range", size=th.SIZE_LABEL, color=th.INK_3).next_to(span, DOWN, buff=-0.45)
        later = VGroup(*[Dot(ax.c2p(x, v), radius=0.07, color=th.BAD) for x, v in zip(far, y_far)])
        later_lab = kit.label("larger models", size=th.SIZE_LABEL, color=th.BAD)
        later_lab.move_to(ax.c2p(10.6, 0.43))
        plot = VGroup(span, ax, pts, fit_in, fit_out, later, span_lab, later_lab)
        f1 = kit.formula(r"L(N) \approx (N_c/N)^{\alpha}", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\log L = \alpha\log N_c - \alpha \log N", size=th.SIZE_MATH_SMALL)
        est = kit.prose(rf"Least-squares slope: $\hat\alpha \approx {-slope:.3f}$ (simulated losses).",
                        size=th.SIZE_SMALL, color=self.color, width=4.4)
        warn = kit.prose("Past the fitted range, the line is an extrapolation. Here the truth bends away from it.",
                         size=th.SIZE_SMALL, color=th.BAD, width=4.4)
        side = VGroup(f1, f2, est, warn).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The loss of a trained model falls roughly as a power law in its number of parameters, N. "
            "Take logs, and the power law becomes a straight line in log N, with slope minus α. "
            "So fitting a scaling law is chapter 4's fitting-a-line problem, on log axes. "
            "Here are simulated losses for models across three orders of magnitude. "
            "Least squares gives a slope, and so an estimate of α. "
            "People use that line to predict the loss of a model nobody has trained. "
            "In this simulation the true curve bends, and the larger models land above the line. "
            "Like any regression, a fitted scaling law is safe only inside its fitted range."
        ) as t:
            t.wait_until("The loss of a trained")
            self.play(Write(f1), run_time=0.9)
            t.wait_until("Take logs")
            self.play(Write(f2), run_time=1.1)
            t.wait_until("Here are simulated")
            self.play(Create(ax), FadeIn(span), FadeIn(span_lab), run_time=0.9)
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.15), run_time=1.2)
            t.wait_until("Least squares gives")
            self.play(Create(fit_in), FadeIn(est), run_time=1.0)
            t.wait_until("People use that line")
            self.play(Create(fit_out), run_time=1.0)
            t.wait_until("In this simulation")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in later], lag_ratio=0.3), FadeIn(later_lab),
                      run_time=1.2)
            t.wait_until("Like any regression")
            self.play(FadeIn(warn), run_time=0.8)

    def calibration(self):
        self.slide("calibration", "Calibration: does 80% mean 80% right?", book_section="s-calibration")
        r = kit.rng(2812)
        n = 2000
        conf = r.uniform(0.5, 1.0, n)
        ok = r.random(n) < 0.5 + 0.6 * (conf - 0.5)
        edges = np.linspace(0.5, 1.0, 6)
        idx = np.clip(np.digitize(conf, edges) - 1, 0, 4)
        acc = np.array([ok[idx == k].mean() for k in range(5)])
        self.calib = acc
        ax = kit.axes([0.5, 1.0, 0.1], [0.5, 1.0, 0.1], width=4.6, height=4.0, x_numbers=[0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
                      y_numbers=[0.5, 0.6, 0.7, 0.8, 0.9, 1.0], decimals=1, x_label=r"\text{stated confidence}",
                      y_label=r"\text{observed accuracy}")
        diag = DashedLine(ax.c2p(0.5, 0.5), ax.c2p(1.0, 1.0), color=th.INK_4, stroke_width=2.5)
        diag_lab = kit.label("perfectly calibrated", size=th.SIZE_LABEL, color=th.INK_4)
        diag_lab.move_to(ax.c2p(0.70, 0.95))
        bars = VGroup()
        for k in range(5):
            lo, hi = edges[k], edges[k + 1]
            p0, p1 = ax.c2p(lo, 0.5), ax.c2p(hi, acc[k])
            b = Rectangle(width=(p1[0] - p0[0]) * 0.86, height=p1[1] - p0[1], fill_color=self.color, fill_opacity=0.4,
                          stroke_color=self.color, stroke_width=1.5)
            b.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
            bars.add(b)
        plot = VGroup(ax, diag, diag_lab, bars)
        side = VGroup(
            kit.prose(r"A \textbf{reliability diagram}: bin predictions by stated confidence, plot the observed "
                      r"accuracy in each bin.", size=th.SIZE_SMALL, width=5.4),
            kit.prose(rf"Simulated model: at 90--100\% confidence it is right only {acc[4] * 100:.0f}\% of the time. "
                      r"It is overconfident.", size=th.SIZE_SMALL, color=th.BAD, width=5.4),
            kit.prose(r"The same question as chapter 16's coverage: does the stated number match how often the "
                      r"claim is right?", size=th.SIZE_SMALL, color=th.INK_3, width=5.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "A model's stated confidence is calibrated when, among all the answers it gave at 80 percent "
            "confidence, close to 80 percent turn out correct. "
            "A reliability diagram checks this. "
            "Bin the predictions by stated confidence, and plot the observed accuracy in each bin. "
            "A perfectly calibrated model traces the diagonal. "
            "This simulated model falls below it everywhere, and furthest at the top: it is overconfident. "
            "It is the same question chapter 16 asks of a confidence interval's coverage. "
            "Does the number attached to the uncertainty match how often the claim is actually right?"
        ) as t:
            t.wait_until("A reliability diagram")
            self.play(Create(ax), FadeIn(side[0]), run_time=1.0)
            t.wait_until("Bin the predictions")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.2), run_time=1.6)
            t.wait_until("A perfectly calibrated")
            self.play(Create(diag), FadeIn(diag_lab), run_time=0.9)
            t.wait_until("This simulated model")
            self.play(FadeIn(side[1]), Indicate(bars[4], color=th.BAD, scale_factor=1.05), run_time=1.0)
            t.wait_until("It is the same question")
            self.play(FadeIn(side[2]), run_time=0.8)

    def paired(self):
        self.slide("paired-scores", "Compare two models question by question",
                   book_section="s-benchmark-scores-as-estimates")
        tab = kit.table([["A right", "$112$", "$8$"], ["A wrong", "$18$", "$62$"]],
                        header=["200 questions", "B right", "B wrong"], align=["l", "r", "r"])
        tab.cells[1][2].set_color(self.colors[1])
        tab.cells[2][1].set_color(self.color)
        scores = kit.prose(r"A: $120/200 = 0.60$. \quad B: $130/200 = 0.65$. \quad Gap $0.05$.", size=th.SIZE_SMALL,
                           color=th.INK_2, width=None)
        f = kit.formula(r"\operatorname{SE}(\bar D) = \frac{s_D}{\sqrt n}, \quad "
                        r"s_D^2 = \frac{1}{n-1}\sum_i (D_i - \bar D)^2", size=th.SIZE_MATH_SMALL)
        dnote = kit.prose(r"$D_i = +1$ if only B is right, $-1$ if only A is, $0$ if they agree.", size=th.SIZE_SMALL,
                          color=th.INK_3, width=None)
        rows = [
            [r"Unpaired: $\sqrt{\tfrac{0.6 \times 0.4}{200} + \tfrac{0.65 \times 0.35}{200}}$", "$0.048$", "$1.0$"],
            [r"Paired: $0.358/\sqrt{200}$", "$0.025$", "$2.0$"],
        ]
        cmp_tab = kit.table(rows, header=["", "SE", "gap / SE"], align=["l", "r", "r"], size=th.SIZE_SMALL)
        left = VGroup(scores, tab).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        right = VGroup(dnote, f).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        top = VGroup(left, right).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        col = VGroup(top, cmp_tab).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "A benchmark score is a sample proportion, with the standard error from the school tier. "
            "Here two models answer the same 200 questions: A gets 60 percent and B gets 65. "
            "On 174 questions they agree, and those say nothing about which model is better. "
            "So work with the per-question difference, D, and its standard error. "
            "Treating the scores as independent gives a standard error of 0.048, and the gap is about one "
            "standard error. "
            "Pairing gives 0.025, and the same gap is about two. "
            "Pairing cancels the question-difficulty variance the two scores share, so a small real difference "
            "can show in the paired statistic while it hides in the unpaired one."
        ) as t:
            t.wait_until("Here two models")
            self.play(FadeIn(scores), FadeIn(tab.rules), *[FadeIn(VGroup(*row)) for row in tab.cells], run_time=1.0)
            t.wait_until("On 174 questions")
            self.play(Indicate(tab.cells[1][1], color=th.INK, scale_factor=1.25),
                      Indicate(tab.cells[2][2], color=th.INK, scale_factor=1.25), run_time=1.0)
            t.wait_until("So work with")
            self.play(FadeIn(dnote), Write(f), run_time=1.4)
            t.wait_until("Treating the scores")
            self.play(FadeIn(cmp_tab.rules), FadeIn(VGroup(*cmp_tab.cells[0])), FadeIn(VGroup(*cmp_tab.cells[1])),
                      run_time=0.9)
            t.wait_until("Pairing gives")
            self.play(FadeIn(VGroup(*cmp_tab.cells[2])), run_time=0.8)

    def teacher_forcing(self):
        self.slide("teacher-forcing", "Trained on true history, used on its own",
                   book_section="s-assumptions-and-when-they-fail")

        def token(word, color, fill):
            r = RoundedRectangle(width=1.2, height=0.62, corner_radius=0.1, fill_color=fill, fill_opacity=1,
                                 stroke_color=color, stroke_width=2)
            return VGroup(r, kit.label(word, size=th.SIZE_SMALL, color=color))

        true_words = ["The", "cat", "sat", "on", "the", "mat"]
        gen_words = ["The", "cat", "sat", "in", "a", "hat"]
        good = self.color
        bad = th.BAD
        top = VGroup(*[token(w, good, th.tint(good, 0.1)) for w in true_words]).arrange(RIGHT, buff=0.32)
        bottom = VGroup(*[token(w, good if i < 3 else bad, th.tint(good if i < 3 else bad, 0.1))
                          for i, w in enumerate(gen_words)]).arrange(RIGHT, buff=0.32)
        h1 = kit.label("Training: each step conditions on the real text", size=th.SIZE_LABEL, color=th.INK_3,
                       weight=SEMIBOLD)
        h2 = kit.label("Generation: each step conditions on the model’s own output", size=th.SIZE_LABEL,
                       color=th.INK_3, weight=SEMIBOLD)
        g1 = VGroup(h1, top).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        g2 = VGroup(h2, bottom).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        note = kit.prose(r"One wrong token (\textit{in}) becomes context for the next. Cross-entropy, scored on true "
                         r"histories, never penalises this, so a training loss of zero does not guarantee good "
                         r"generation.", size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        col = VGroup(g1, g2, note).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        loops = VGroup()
        for i in range(3, 5):
            loops.add(CurvedArrow(bottom[i].get_bottom() + DOWN * 0.05, bottom[i + 1].get_bottom() + DOWN * 0.05,
                                  angle=PI / 2, color=bad, stroke_width=2.5, tip_length=0.15))
        with self.narrate(
            "The derivation rests on assumptions, and the first is teacher forcing. "
            "Training scores each conditional probability against the real preceding tokens. "
            "Every step sees a correct history. "
            "Generation is different. "
            "The model conditions on its own previous tokens, and those can already contain a mistake. "
            "Here it writes in instead of on, and every later step builds on that error. "
            "Cross-entropy, computed on true histories, never scores the model under its own errors, so errors "
            "can compound over a long generation."
        ) as t:
            t.wait_until("Training scores")
            self.play(FadeIn(h1), LaggedStart(*[FadeIn(b, shift=RIGHT * 0.1) for b in top], lag_ratio=0.15),
                      run_time=1.4)
            t.wait_until("Generation is different")
            self.play(FadeIn(h2), LaggedStart(*[FadeIn(b, shift=RIGHT * 0.1) for b in bottom[:3]], lag_ratio=0.15),
                      run_time=1.0)
            t.wait_until("Here it writes")
            self.play(FadeIn(bottom[3], shift=RIGHT * 0.1), run_time=0.6)
            for i in range(2):
                self.play(Create(loops[i]), FadeIn(bottom[4 + i], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("Cross-entropy, computed")
            self.play(FadeIn(note), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "Four more conditions", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{The family need not contain the truth.} A finite network is never correctly specified, "
                r"so training finds the best approximation it can represent.",
                r"\textbf{Perplexity compares only within one tokeniser.} Different vocabularies split the same "
                r"sentence into different numbers of tokens.",
                r"\textbf{The score's SE assumes independent items.} Questions sharing a passage are correlated, and "
                r"the true variance is larger.",
                r"\textbf{A scaling law holds inside its fitted range.} It is an empirical fit, not a derived law.",
            ],
            size=th.SIZE_SMALL,
            width=8.2,
            buff=0.32,
        )
        sentence = "unbelievably"
        t1 = VGroup(*[kit.label(s, size=th.SIZE_SMALL, color=self.color) for s in ["un", "believ", "ably"]])
        t2 = VGroup(*[kit.label(s, size=th.SIZE_SMALL, color=self.colors[1]) for s in ["un", "be", "liev", "ab", "ly"]])
        def boxed(g, col):
            out = VGroup()
            for m in g:
                box = SurroundingRectangle(m, color=col, buff=0.1, corner_radius=0.06, stroke_width=2)
                out.add(VGroup(box, m))
            return out.arrange(RIGHT, buff=0.12)
        b1, b2 = boxed(t1, self.color), boxed(t2, self.colors[1])
        l1 = kit.label("Tokeniser 1: 3 tokens", size=th.SIZE_LABEL, color=self.color)
        l2 = kit.label("Tokeniser 2: 5 tokens", size=th.SIZE_LABEL, color=self.colors[1])
        word = kit.label(f"“{sentence}”", size=th.SIZE_BODY, color=th.INK, font=th.SERIF)
        pic = VGroup(word, VGroup(l1, b1).arrange(DOWN, buff=0.15, aligned_edge=LEFT),
                     VGroup(l2, b2).arrange(DOWN, buff=0.15, aligned_edge=LEFT)).arrange(DOWN, buff=0.45,
                                                                                       aligned_edge=LEFT)
        row = VGroup(items, pic).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "First, maximum likelihood is consistent for a correctly specified family, but a finite network "
            "approximating language never is, so training converges to the best approximation it can represent. "
            "Second, perplexity compares models only within one tokeniser. "
            "A token is not a fixed unit of text: the same word can be three tokens or five. "
            "Third, the standard error of a score assumes independent questions, and questions that share a "
            "passage are correlated. "
            "And fourth, a fitted scaling law holds only inside its fitted range."
        ) as t:
            t.wait_until("First, maximum")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Second, perplexity")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), FadeIn(word), run_time=0.6)
            t.wait_until("A token is not")
            self.play(FadeIn(l1), LaggedStart(*[FadeIn(b) for b in b1], lag_ratio=0.2), run_time=0.8)
            self.play(FadeIn(l2), LaggedStart(*[FadeIn(b) for b in b2], lag_ratio=0.2), run_time=0.8)
            t.wait_until("Third, the standard")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("And fourth")
            self.play(FadeIn(items[3], shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "Worked example: cross-entropy and perplexity",
                   book_section="s-a-worked-example")
        costs = -np.log(WORKED)
        mean = float(np.round(costs, 3).sum() / 4)
        ax = kit.axes([0, 4, 1], [0, 1.8, 0.5], width=5.6, height=3.6, y_numbers=[0, 0.5, 1.0, 1.5], decimals=1,
                      y_label=r"-\ln p")
        bars = VGroup()
        tags = VGroup()
        for i, (p, c) in enumerate(zip(WORKED, costs)):
            p0, p1 = ax.c2p(i + 0.15, 0), ax.c2p(i + 0.85, c)
            b = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=self.color, fill_opacity=0.4,
                          stroke_color=self.color, stroke_width=1.5).move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
            bars.add(b)
            tags.add(kit.math_label(rf"p = {p}", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(i + 0.5, 0), DOWN,
                                                                                           buff=0.18))
        avg = DashedLine(ax.c2p(0, mean), ax.c2p(4, mean), color=th.BAD, stroke_width=3)
        avg_lab = kit.math_label(r"\text{mean } 0.860", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(4, mean),
                                                                                               RIGHT, buff=0.15)
        plot = VGroup(ax, bars, tags, avg, avg_lab)
        d = kit.Derivation(
            [
                r"-\ln p &= 0.693,\ 1.609,\ 0.223,\ 0.916",
                r"\mathcal{L} &= \frac{3.441}{4} = 0.860 \text{ nats}",
                r"\operatorname{PPL} &= e^{0.860} \approx 2.36",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        read = kit.prose(r"As uncertain per token as a fair choice among about 2.4 options, though the "
                         r"probabilities ranged from 0.2 to 0.8.", size=th.SIZE_SMALL, color=th.INK_3, width=6.2)
        left = VGroup(d, read).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "A model assigns probabilities 0.5, 0.2, 0.8, and 0.4 to the four actual next tokens of a held-out "
            "passage. "
            "Step one: take the negative natural log of each. "
            "The surprising token, at 0.2, costs the most, 1.609. "
            "Step two: average them. The costs add to 3.441, and a quarter of that is 0.860 nats per token. "
            "Step three: exponentiate. The perplexity is about 2.36. "
            "So on this passage, the model is as uncertain per token as a fair choice among about 2.4 options."
        ) as t:
            self.play(Create(ax), FadeIn(tags), run_time=0.9)
            t.wait_until("Step one")
            self.play(d.show(0), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.2), run_time=1.4)
            t.wait_until("The surprising token")
            self.play(Indicate(bars[1], color=th.BAD, scale_factor=1.05), run_time=0.8)
            t.wait_until("Step two")
            self.play(d.show(1), Create(avg), FadeIn(avg_lab), run_time=1.2)
            t.wait_until("Step three")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("So on this passage")
            self.play(FadeIn(read), run_time=0.8)
