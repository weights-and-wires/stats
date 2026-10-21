"""Chapter 16a, postgraduate tier: the design as the probability space.

Teaches from content/chapters/16a-survey-sampling/postgrad.md.
Numbers (checked by enumeration with numpy):
  N = 4, y = (11, 19, 32, 38), T = 100, x = (1, 2, 3, 4), n = 2,
  pi = (0.2, 0.4, 0.6, 0.8) (sums of p(s) over samples containing each unit).
  p(s) = 0.02, 0.08, 0.10, 0.10, 0.28, 0.42 for {12, 13, 14, 23, 24, 34}.
  HT = 102.5, 108.3, 102.5, 100.8, 95.0, 100.8; mean exactly 100.
  SYG = 168.8, 1.4, 33.8, 47.6, 0.0, 4.9; mean 13.67 = Var_p(HT) = 13.67.
  pi_ij <= pi_i pi_j for all six pairs (e.g. pi_12 = 0.02 vs 0.08).
  SRSWOR N * ybar (n = 2): 600. Hansen-Hurwitz with p_i = x_i / 10: 19.17.
  600 / 13.67 = 43.9, a factor of 44.
  Basu's elephant: one typical elephant with pi = 99/100, 49 others with
  pi = 1/4900 each (99/100 + 49/4900 = 1). HT = (100/99) y or 4900 y.
"""

from manim import *
from scipy import stats

import re

import kit
from kit import theme as th
from kit.narration import spoken, split_sentences

# Respellings for names and symbols the voice would misread.
_RESPELL = [
    (r"Horvitz–Thompson", "Horvits Thompson"),
    (r"Horvitz", "Horvits"),
    (r"Sen–Yates–Grundy", "Sen Yates Grundy"),
    (r"Hansen–Hurwitz", "Hansen Hurwits"),
    (r"Godambe", "Go-dumbay"),
    (r"Basu", "Bah-soo"),
    (r"Hájek", "Hayek"),
    (r"\bpi\b", "pie"),
    (r"\bphi\b", "fie"),
]


def _voice(text):
    """The spoken form: respell the names, then apply the kit's rules."""
    for pattern, repl in _RESPELL:
        text = re.sub(pattern, repl, text)
    return " ".join(spoken(s) for s in split_sentences(text))



class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kw):
        return super().narrate(text, say=say if say is not None else _voice(text), **kw)

    def construct(self):
        self.title_slide(
            narration=(
                "Survey sampling, the general theory. If the values are fixed and only the selection is random, "
                "how much can you say about any design at all?"
            )
        )
        self.design_space()
        self.identities()
        self.ht_theorem()
        self.syg()
        self.enumerate_design()
        self.compare()
        self.pps()
        self.difference_estimator()
        self.godambe_basu()
        self.greg()
        self.deff_nonresponse()
        self.elephant()
        self.conditions()
        self.closing_slide(
            [
                r"A design is a distribution $p$ on subsets; $\pi_i$ and $\pi_{ij}$ are all you need.",
                r"$\hat T_{HT}$ is unbiased whenever every $\pi_i > 0$.",
                r"GREG is model-assisted: the model buys precision, never validity.",
                r"Weights cannot fix response that depends on $y$.",
            ],
            narration=(
                "Here is what to keep. A design is a probability distribution on subsets, "
                "and its inclusion probabilities pi i and pi i j are all you need. "
                "The Horvitz–Thompson estimator is unbiased whenever every pi i is positive. "
                "The generalised regression estimator is model-assisted, so a bad model costs precision and never validity. "
                "And no weighting removes bias when response depends on y, after everything observed. "
                "The next lecture asks what a design-based interval does and does not say."
            ),
            stepping_up=(
                "The research tier of the first chapter asks what remains of design-based inference when there is no design."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def design_space(self):
        self.slide("design-space", "The design is the probability space",
                   book_section="s-the-design-as-the-probability-space")
        probs = [0.02, 0.08, 0.10, 0.10, 0.28, 0.42]
        names = [r"$\{1,2\}$", r"$\{1,3\}$", r"$\{1,4\}$", r"$\{2,3\}$", r"$\{2,4\}$", r"$\{3,4\}$"]
        base_y = 0.0
        unit = 4.2  # height for probability 0.5
        bars = VGroup()
        for i, p in enumerate(probs):
            h = max(unit * p / 0.5, 0.02)
            r = Rectangle(width=0.9, height=h, fill_color=self.color, fill_opacity=0.35, stroke_color=self.color,
                          stroke_width=2)
            bars.add(r)
        bars.arrange(RIGHT, buff=0.35, aligned_edge=DOWN)
        labs = VGroup(*[kit.prose(n, size=th.SIZE_LABEL, width=None).next_to(b, DOWN, buff=0.15) for n, b in zip(names, bars)])
        vals = VGroup(*[kit.label(f"{p:.2f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(b, UP, buff=0.1)
                        for p, b in zip(probs, bars)])
        plot = VGroup(bars, labs, vals)
        side = VGroup(
            kit.prose(r"Population $U=\{1,2,3,4\}$, fixed $y_i$.", size=th.SIZE_SMALL, width=4.6),
            kit.formula(r"\pi_i = \sum_{s \ni i} p(s)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\pi_{ij} = \sum_{s \ni i,j} p(s)", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Unit 1: $0.02 + 0.08 + 0.10 = 0.2$.", size=th.SIZE_SMALL, color=self.color, width=4.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Let U be a labelled population with fixed values y i. "
            "A sampling design is a probability distribution p on subsets of U. "
            "Here is a small one: four units, and a sample of two, so six possible samples with these chances. "
            "Everything probabilistic is taken with respect to p. "
            "The design enters inference only through the first-order inclusion probability pi i, "
            "the chance that unit i is in the sample. "
            "And through the second-order probability pi i j, the chance that both i and j are. "
            "For unit 1, add up the samples that contain it, and you get 0.2."
        ) as t:
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("Here is a small")
            self.play(FadeIn(bars, lag_ratio=0.15), FadeIn(labs), FadeIn(vals), run_time=2.0)
            t.wait_until("The design enters")
            self.play(Write(side[1]), run_time=1.0)
            t.wait_until("And through the second")
            self.play(Write(side[2]), run_time=1.0)
            t.wait_until("For unit 1")
            hl = [bars[i] for i in (0, 1, 2)]
            self.play(*[b.animate.set_fill(th.BAD, opacity=0.55).set_stroke(th.BAD) for b in hl], run_time=0.8)
            self.play(FadeIn(side[3]), run_time=0.8)

    def identities(self):
        self.slide("identities", "Two identities from a fixed size", book_section="s-the-design-as-the-probability-space")
        d = kit.Derivation(
            [
                r"\Delta_{ij} &= \pi_{ij} - \pi_i\pi_j = \operatorname{Cov}_p(I_i, I_j)",
                r"\sum_i \pi_i &= \mathbb{E}_p[n(s)] \quad \text{since } \textstyle\sum_i I_i = n(s)",
                r"\sum_j \pi_{ij} &= n\pi_i \quad \text{if } n(s) = n",
                r"\sum_j \Delta_{ij} &= 0",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.5,
        )
        self.place(d)
        with self.narrate(
            "Let I i be one when unit i is in the sample, and zero when it is not. "
            "Write Delta i j for pi i j minus pi i times pi j. "
            "That is exactly the covariance of the two inclusion indicators. "
            "The indicators add up to the sample size, so the pi i add up to its expected value. "
            "If every sample has the same size n, then summing pi i j over j gives n times pi i. "
            "It follows that each row of the Delta matrix sums to zero. "
            "That one fact drives the Sen–Yates–Grundy variance form."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("The indicators add up")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("If every sample")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("It follows that")
            self.play(d.show(3), run_time=1.2)
            t.wait_until("That one fact")
            self.play(Circumscribe(d.lines[3], color=self.color, buff=0.12), run_time=1.2)

    def ht_theorem(self):
        self.slide("ht-theorem", "The Horvitz–Thompson estimator", book_section="s-the-horvitz-thompson-estimator")
        thm = kit.callout(
            "theorem",
            kit.prose(r"If $\pi_i > 0$ for every $i \in U$, then $\hat T_{HT} = \sum_{i\in s} y_i/\pi_i$ is unbiased for $T = \sum_{i \in U} y_i$.",
                      size=th.SIZE_SMALL, width=9.6),
            self.tier, title="Horvitz and Thompson, 1952", width=10.4,
        )
        d = kit.Derivation(
            [
                r"\hat T_{HT} &= \sum_{i \in U} I_i\,\check y_i, \qquad \check y_i = y_i/\pi_i",
                r"\mathbb{E}_p[\hat T_{HT}] &= \sum_{i} \mathbb{E}_p[I_i]\,\check y_i = \sum_i \pi_i\,\frac{y_i}{\pi_i} = T",
                r"\operatorname{Var}_p(\hat T_{HT}) &= \sum_{i}\sum_{j} \operatorname{Cov}_p(I_i, I_j)\,\check y_i\check y_j = \sum_{i}\sum_{j} \Delta_{ij}\,\check y_i\check y_j",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        col = VGroup(thm, d).arrange(DOWN, buff=0.5)
        self.place(col, "top")
        with self.narrate(
            "The Horvitz–Thompson estimator weights each sampled value by one over its inclusion probability. "
            "It is unbiased whenever every pi i is positive. "
            "Write it as a sum over the whole population of the indicator I i times y check i. "
            "The y values are fixed constants, and the expected indicator is pi i. "
            "By linearity, the pi i cancel and leave the sum of all the y, which is T. "
            "No assumption about the y values is needed. "
            "The variance is the covariance expansion of the same sum, and the covariance of two indicators is Delta i j. "
            "If some pi i is zero, the estimator reaches only the units with positive probability."
        ) as t:
            self.play(FadeIn(thm), run_time=1.0)
            t.wait_until("Write it as a sum")
            self.play(d.show(0), run_time=1.1)
            t.wait_until("By linearity")
            self.play(d.show(1), run_time=1.1)
            t.wait_until("The variance is")
            self.play(d.show(2), run_time=1.1)

    def syg(self):
        self.slide("syg", "The Sen–Yates–Grundy form", book_section="s-the-horvitz-thompson-estimator")
        form = kit.formula(
            r"\operatorname{Var}_p(\hat T_{HT}) = -\frac{1}{2}\sum_{i\neq j}\Delta_{ij}(\check y_i - \check y_j)^2",
            size=th.SIZE_MATH_SMALL,
        )
        est = kit.formula(
            r"\hat V_{SYG} = \frac{1}{2}\sum_{i\neq j\in s}\frac{\pi_i\pi_j - \pi_{ij}}{\pi_{ij}}(\check y_i - \check y_j)^2",
            size=th.SIZE_MATH_SMALL,
        )
        pts = kit.bullets(
            [r"Needs a fixed size: then $\sum_{j\neq i} \Delta_{ij} = -\Delta_{ii}$.",
             r"Zero when $\check y_i$ is constant, that is, $\pi_i \propto y_i$.",
             r"$\hat V_{SYG}$ needs every $\pi_{ij} > 0$, and is nonnegative whenever $\pi_{ij} \le \pi_i\pi_j$."],
            size=th.SIZE_SMALL, width=th.SAFE_WIDTH - 0.6, buff=0.25,
        )
        col = VGroup(form, est, pts).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "For a fixed-size design, the variance can be rewritten as minus a half, times a double sum of Delta i j "
            "times the squared difference of two y check values. "
            "Expanding the square reproduces the Horvitz–Thompson form exactly, because the other entries in each row of Delta add up to minus the diagonal one. "
            "If every pi i j is positive, an unbiased estimator weights each squared difference by pi i pi j minus pi i j, over pi i j. "
            "Three consequences matter. "
            "The rewrite needs a fixed sample size. "
            "The variance is zero when y check is constant, which means the inclusion probability is proportional to y. "
            "And the estimator is never negative when pi i j is at most pi i times pi j, which designs such as Sampford's satisfy."
        ) as t:
            self.play(Write(form), run_time=1.6)
            t.wait_until("an unbiased estimator")
            self.play(Write(est), run_time=1.6)
            t.wait_until("The rewrite needs")
            self.play(FadeIn(pts[0]), run_time=0.8)
            t.wait_until("The variance is zero")
            self.play(FadeIn(pts[1]), run_time=0.8)
            t.wait_until("And the estimator is never")
            self.play(FadeIn(pts[2]), run_time=0.8)

    def enumerate_design(self):
        self.slide("enumerate-design", "Checking the theorem by enumeration", book_section="s-a-small-design-you-can-enumerate")
        header = ["Sample", r"$\{1,2\}$", r"$\{1,3\}$", r"$\{1,4\}$", r"$\{2,3\}$", r"$\{2,4\}$", r"$\{3,4\}$"]
        rows = [
            [r"$p(s)$", "0.02", "0.08", "0.10", "0.10", "0.28", "0.42"],
            [r"$\hat T_{HT}$", "102.5", "108.3", "102.5", "100.8", "95.0", "100.8"],
            [r"$\hat V_{SYG}$", "168.8", "1.4", "33.8", "47.6", "0.0", "4.9"],
        ]
        tab = kit.table(rows, header=header, align=["l"] + ["r"] * 6, size=th.SIZE_SMALL, col_gap=0.45)
        res = VGroup(
            kit.prose(r"$y = (11, 19, 32, 38)$, $T = 100$, $\pi = (0.2, 0.4, 0.6, 0.8)$.", size=th.SIZE_SMALL, width=None),
            kit.prose(r"$\mathbb{E}_p[\hat T_{HT}] = 100$. $\operatorname{Var}_p(\hat T_{HT}) = \mathbb{E}_p[\hat V_{SYG}] = 13.67$.",
                      size=th.SIZE_SMALL, color=self.color, width=None),
            kit.prose(r"Every $\pi_{ij} \le \pi_i\pi_j$ (for example $\pi_{12} = 0.02 \le 0.08$), so no $\hat V_{SYG}$ is negative.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=None),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        col = VGroup(res[0], tab, res[1], res[2]).arrange(DOWN, buff=0.4)
        self.place(col, "top")
        with self.narrate(
            "Take four units with y equal to 11, 19, 32, and 38, so the total is 100. "
            "The inclusion probabilities are 0.2, 0.4, 0.6, and 0.8. "
            "Here are the six possible samples and their chances. "
            "Each sample gives a Horvitz–Thompson estimate. "
            "Weighted by the chances, they average to exactly 100. "
            "The Sen–Yates–Grundy estimates are in the last row. "
            "They average to 13.67, which is the true variance of the estimator. "
            "Every pi i j is at most pi i times pi j, so no estimate is negative."
        ) as t:
            self.play(FadeIn(res[0]), run_time=0.8)
            t.wait_until("Here are the six")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("Each sample gives")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.9)
            t.wait_until("Weighted by the chances")
            self.play(Circumscribe(VGroup(*tab.cells[2]), color=self.color, buff=0.1), run_time=1.0)
            t.wait_until("The Sen–Yates–Grundy estimates")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.9)
            t.wait_until("They average to")
            self.play(FadeIn(res[1]), run_time=1.0)
            t.wait_until("Every pi i j")
            self.play(FadeIn(res[2]), run_time=0.8)

    def compare(self):
        self.slide("compare-designs", "Matching the probabilities to the values", book_section="s-a-small-design-you-can-enumerate")
        data = [("SRSWOR, $N\\bar y$, $n = 2$", 600.0, "600"), ("Hansen–Hurwitz", 19.17, "19.17"), ("Horvitz–Thompson", 13.67, "13.67")]
        scale = 7.0
        labs = VGroup(*[kit.prose(n, size=th.SIZE_SMALL, width=None) for n, _, _ in data])
        labs.arrange(DOWN, buff=0.6, aligned_edge=RIGHT)
        rows = VGroup()
        for (n, v, s), lab in zip(data, labs):
            rect = Rectangle(width=max(scale * v / 600, 0.04), height=0.5, fill_color=self.color, fill_opacity=0.4,
                             stroke_color=self.color, stroke_width=2)
            rect.move_to([lab.get_right()[0] + 0.3 + rect.width / 2, lab.get_center()[1], 0])
            val = kit.label(s, size=th.SIZE_SMALL, color=th.INK_2).next_to(rect, RIGHT, buff=0.25)
            rows.add(VGroup(lab, rect, val))
        foot = kit.prose(r"Variance of the estimate of $T$. Matching $\pi_i$ to $y_i$ cuts it by a factor of 44.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=None)
        hh = kit.prose(r"Hansen–Hurwitz: $n = 2$ draws with $p_i = x_i/10$, $\operatorname{Var} = n^{-1}\sum_i p_i(y_i/p_i - T)^2$.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=th.SAFE_WIDTH - 0.4)
        col = VGroup(rows, hh, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Compare three ways of estimating that total. "
            "A simple random sample of two, scaled up by N, has variance 600. "
            "Drawing twice with replacement, with chances proportional to x, is the Hansen–Hurwitz estimator. Its variance is 19.17. "
            "Horvitz–Thompson on this design has 13.67. "
            "Matching the inclusion probabilities to the values cut the variance by a factor of 44."
        ) as t:
            t.wait_until("A simple random")
            self.play(FadeIn(rows[0]), run_time=1.0)
            t.wait_until("Drawing twice")
            self.play(FadeIn(rows[1]), FadeIn(hh), run_time=1.0)
            t.wait_until("Horvitz–Thompson on")
            self.play(FadeIn(rows[2]), run_time=1.0)
            t.wait_until("Matching the")
            self.play(FadeIn(foot), run_time=0.8)

    def pps(self):
        self.slide("pps", "Sampling with probability proportional to size",
                   book_section="s-sampling-with-probability-proportional-to-size")
        hh = kit.callout(
            "definition",
            kit.formula(r"\hat T_{HH} = \frac{1}{n}\sum_{k=1}^{n}\frac{y_{i_k}}{p_{i_k}}, \quad p_i = \frac{x_i}{T_x}",
                        size=th.SIZE_MATH_SMALL),
            self.tier, title="With replacement", width=10.4,
        )
        wor = kit.callout(
            "definition",
            kit.prose(r"A $\pi$ps design has $\pi_i = nx_i/T_x$, which needs $nx_i \le T_x$. Units above it go into a take-all stratum.",
                      size=th.SIZE_SMALL, width=9.6),
            self.tier, title="Without replacement", width=10.4,
        )
        foot = kit.prose(r"Sampford gives tractable $\pi_{ij}$ with $\pi_{ij} \le \pi_i\pi_j$.", size=th.SIZE_SMALL,
                         color=th.INK_2, width=None)
        col = VGroup(hh, wor, foot).arrange(DOWN, buff=0.4)
        self.place(col, "top")
        with self.narrate(
            "Suppose a size measure x is known for every unit, and y is roughly proportional to it. "
            "The Sen–Yates–Grundy form then says to make the inclusion probability proportional to x. "
            "With replacement, draw n units independently with chances x i over the total. "
            "The Hansen–Hurwitz estimator averages y over p, and has the variance estimator of an average of n independent terms. "
            "Without replacement, a pi p s design sets pi i to n x i over the total, which requires n x i to be at most the total. "
            "Units that would exceed 1 go into a take-all stratum. "
            "Sampford's design gives usable second-order probabilities, and satisfies the nonnegativity condition."
        ) as t:
            t.wait_until("With replacement, draw")
            self.play(FadeIn(hh), run_time=1.2)
            t.wait_until("Without replacement, a")
            self.play(FadeIn(wor), run_time=1.2)
            t.wait_until("Sampford's design")
            self.play(FadeIn(foot), run_time=0.8)

    def difference_estimator(self):
        self.slide("difference-estimator", "A guess can beat Horvitz–Thompson",
                   book_section="s-the-horvitz-thompson-estimator")
        d = kit.Derivation(
            [
                r"\hat T_{y^\ast} &= T^\ast + \sum_{i\in s}\frac{y_i - y_i^\ast}{\pi_i}, \qquad T^\ast = \sum_{i\in U} y_i^\ast",
                r"\mathbb{E}_p[\hat T_{y^\ast}] &= T^\ast + \sum_{i\in U}(y_i - y_i^\ast) = T",
                r"\hat T_{y^\ast} &= T^\ast = T \quad \text{in every sample, if } y = y^\ast",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.5,
        )
        foot = kit.prose(r"Unbiased for every design with all $\pi_i > 0$. Zero variance when the guess is exact.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=th.SAFE_WIDTH - 0.6)
        col = VGroup(d, foot).arrange(DOWN, buff=0.7)
        self.place(col, "top")
        with self.narrate(
            "Is Horvitz–Thompson the best you can do? "
            "Fix any guess y star for the values, with total T star. "
            "The difference estimator adds the weighted errors of the guess to T star. "
            "Because the expected indicator is pi i, the expected correction is the true total minus T star, so the estimator is unbiased. "
            "If the guess is exact, every term vanishes, and the estimate is the total with no error. "
            "This holds whenever each pi i is positive."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Because the expected")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("If the guess")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("This holds whenever")
            self.play(FadeIn(foot), run_time=0.8)

    def godambe_basu(self):
        self.slide("godambe-basu", "No uniformly best estimator", book_section="s-the-horvitz-thompson-estimator")
        thm = kit.callout(
            "theorem",
            kit.prose(r"For a design that is not a census, no design-unbiased estimator of $T$ has uniformly minimum variance.",
                      size=th.SIZE_SMALL, width=9.6),
            self.tier, title="Godambe, 1955; Basu, 1971", width=10.4,
        )
        pts = kit.bullets(
            [r"At any guess $y^\ast$, the difference estimator has variance $0$.",
             r"A uniformly best $\hat T$ would have variance $0$ at every $y$."],
            size=th.SIZE_SMALL, width=th.SAFE_WIDTH - 0.6, buff=0.3,
        )
        foot = kit.prose("No estimator that can miss a unit does. Choose using auxiliary information, or a model.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=th.SAFE_WIDTH - 0.6)
        col = VGroup(thm, pts, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "No estimator is best for every list of values. "
            "Suppose one were. "
            "At the guess y star, the difference estimator has variance zero, so it would too. "
            "The guess was arbitrary, so it would have variance zero everywhere, which no estimator that can miss a unit achieves. "
            "Horvitz–Thompson is admissible, but choosing among admissible estimators needs auxiliary information, or a model."
        ) as t:
            self.play(FadeIn(thm), run_time=1.0)
            t.wait_until("At the guess")
            self.play(FadeIn(pts[0]), run_time=0.8)
            t.wait_until("The guess was arbitrary")
            self.play(FadeIn(pts[1]), run_time=0.8)
            t.wait_until("Horvitz–Thompson is admissible")
            self.play(FadeIn(foot), run_time=0.8)

    def greg(self):
        self.slide("greg", "Model-assisted estimation and calibration",
                   book_section="s-model-assisted-estimation-and-calibration")
        est = kit.formula(
            r"\hat T_{GREG} = \hat T_{HT} + (\mathbf{T}_x - \hat{\mathbf{T}}_{x,HT})^\top\hat{\mathbf{B}}",
            size=th.SIZE_MATH_SMALL,
        )
        cal = kit.formula(r"\sum_{i\in s} w_i\,\mathbf{x}_i = \mathbf{T}_x", size=th.SIZE_MATH_SMALL)
        av = kit.formula(
            r"\operatorname{AV}(\hat T_{GREG}) = -\frac{1}{2}\sum_{i\neq j}\Delta_{ij}\Bigl(\frac{E_i}{\pi_i} - \frac{E_j}{\pi_j}\Bigr)^2",
            size=th.SIZE_MATH_SMALL,
        )
        notes = VGroup(
            kit.prose(r"$\hat{\mathbf{B}}$: design-weighted least squares. $E_i = y_i - \mathbf{x}_i^\top\mathbf{B}$: population residuals.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=th.SAFE_WIDTH - 0.6),
            kit.prose(r"The model need not be true. A bad model costs precision, never validity.", size=th.SIZE_SMALL,
                      color=self.color, width=None),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        col = VGroup(est, cal, av, notes).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Suppose the auxiliary vector x is known for every unit, or at least its population total is. "
            "Fit a working regression of y on x, weighted by the design. Call its coefficient B hat, and call the population version B. "
            "The generalised regression estimator corrects Horvitz–Thompson by the amount the sample misses the known totals. "
            "It is a weighted sum of y whose weights satisfy the calibration equations: "
            "the weighted x values reproduce the known totals. "
            "For a fixed-size design, its approximate variance is the Sen–Yates–Grundy form applied to the population residuals E i. "
            "Under regularity conditions on a sequence of populations and designs, it is design-consistent, with bias negligible against its standard error. "
            "None of this needs the model to be true. "
            "That is what model-assisted means. "
            "A good model makes the residuals small. A bad model costs precision, never validity."
        ) as t:
            t.wait_until("Fit a working")
            self.play(FadeIn(notes[0]), run_time=0.8)
            t.wait_until("The generalised regression")
            self.play(Write(est), run_time=1.6)
            t.wait_until("It is a weighted sum")
            self.play(Write(cal), run_time=1.3)
            t.wait_until("its approximate variance")
            self.play(Write(av), run_time=1.6)
            t.wait_until("None of this")
            self.play(FadeIn(notes[1]), run_time=0.8)

    def deff_nonresponse(self):
        self.slide("deff-nonresponse", "Design effects and nonresponse weights",
                   book_section="s-design-effects-and-nonresponse-weighting")
        deff = kit.formula(r"\text{deff} = \frac{\operatorname{Var}_p(\hat\theta)}{\operatorname{Var}_{\text{srs}}(\hat\theta)}, \qquad n_{\text{eff}} = \frac{n}{\text{deff}}",
                           size=th.SIZE_MATH_SMALL)
        parts = kit.bullets(
            [r"Clustering contributes about $1 + (\bar M - 1)\rho$.",
             r"Unequal weights unrelated to $y$ contribute $1 + \text{CV}_w^2$."],
            size=th.SIZE_SMALL, width=th.SAFE_WIDTH - 0.6, buff=0.25,
        )
        nr = kit.formula(r"\sum_{\text{resp}} \frac{y_i}{\pi_i\,\phi_i}", r"\quad \hat\phi_c = \frac{\sum_{\text{resp}} d_i}{\sum_{s} d_i}, \quad d_i = \frac{1}{\pi_i}",
                         size=th.SIZE_MATH_SMALL)
        warn = kit.prose(r"Respondent mean: bias about $\operatorname{Cov}_U(\phi_i, y_i)/\bar\phi$ when response depends on $y$ within a class.",
                         size=th.SIZE_SMALL, color=th.BAD, width=th.SAFE_WIDTH - 0.6)
        col = VGroup(deff, parts, nr, warn).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Kish's design effect compares an estimator's variance with that of a simple random sample of the same size. "
            "Dividing n by it gives the effective sample size. "
            "Clustering contributes about one plus M bar minus 1, times rho. "
            "Unequal weights that are unrelated to y contribute one plus their squared coefficient of variation. "
            "Nonresponse adds a second phase. "
            "Suppose each unit responds independently, with a positive propensity phi i. "
            "If phi i were known, dividing by it would keep the estimator unbiased. "
            "In practice you estimate it by the weighted response rate within a weighting class, using the design weights d i, which are one over pi i. "
            "That removes bias when response is the same within a class, whatever y is. "
            "If it depends on y within a class, the respondent mean keeps a bias of about the covariance of phi and y, over the mean propensity."
        ) as t:
            self.play(Write(deff), run_time=1.5)
            t.wait_until("Clustering contributes")
            self.play(FadeIn(parts[0]), run_time=0.8)
            t.wait_until("Unequal weights")
            self.play(FadeIn(parts[1]), run_time=0.8)
            t.wait_until("Suppose each unit")
            self.play(Write(nr[0]), run_time=1.2)
            t.wait_until("In practice you")
            self.play(Write(nr[1]), run_time=1.2)
            t.wait_until("If it depends")
            self.play(FadeIn(warn), run_time=0.8)

    def elephant(self):
        self.slide("elephant", "Basu's elephant", book_section="s-where-the-conditions-bite")
        dots = VGroup(*[Dot(radius=0.13, color=th.INK_4, fill_opacity=0.6) for _ in range(50)])
        dots.arrange_in_grid(5, 10, buff=0.28)
        sambo = dots[0]
        sambo.set_color(self.color).set_opacity(1.0).scale(1.6)
        names = VGroup(
            kit.prose(r"Sambo: $\pi = 99/100$", size=th.SIZE_LABEL, color=self.color, width=None),
            kit.prose(r"Each of 49 others: $\pi = 1/4900$", size=th.SIZE_LABEL, color=th.INK_3, width=None),
        ).arrange(RIGHT, buff=0.8)
        res = VGroup(
            kit.prose(r"Sambo drawn: $\hat T_{HT} = \tfrac{100}{99}\,y_{\text{Sambo}}$", size=th.SIZE_SMALL, color=self.color, width=None),
            kit.prose(r"Another drawn: $\hat T_{HT} = 4900\,y_{\text{Jumbo}}$", size=th.SIZE_SMALL, color=th.BAD, width=None),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        col = VGroup(dots, names, res).arrange(DOWN, buff=0.4)
        self.place(col, "top")
        with self.narrate(
            "Basu's elephant is the standard warning. "
            "A circus owner has 50 elephants and wants to estimate their total weight by weighing one. "
            "He gives the typical elephant, Sambo, inclusion probability 99 over 100, and each of the other 49 a chance of 1 over 4,900. "
            "If Sambo is drawn, the estimate is 100 over 99 times his weight. "
            "If another is drawn, it is 4,900 times that elephant's weight. "
            "Both are exactly unbiased, over the design, and both are useless. "
            "Horvitz–Thompson is efficient only when the inclusion probabilities track the values."
        ) as t:
            self.play(FadeIn(dots, lag_ratio=0.02), run_time=1.5)
            t.wait_until("He gives the typical")
            self.play(FadeIn(names), run_time=1.0)
            t.wait_until("If Sambo is drawn")
            self.play(Indicate(sambo, color=self.color, scale_factor=1.4), FadeIn(res[0]), run_time=1.0)
            t.wait_until("If another is drawn")
            self.play(dots[37].animate.set_color(th.BAD).set_opacity(1.0).scale(1.8), FadeIn(res[1]), run_time=1.0)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = [
            r"\textbf{Second order.} Systematic samples have $\pi_{ij} = 0$ for most pairs, so no unbiased variance estimator exists.",
            r"\textbf{Asymptotics.} A finite population has no $n \to \infty$. Normality needs nested populations and a Lindeberg-type condition.",
            r"\textbf{Informative nonresponse.} No weights remove bias when response depends on $y$ given everything observed.",
        ]
        rows = kit.bullets(items, size=th.SIZE_SMALL, width=th.SAFE_WIDTH - 0.4, buff=0.4)
        foot = kit.prose(r"When $\pi_i$ is unrelated to $y_i$, the Hájek ratio $\sum_s (y_i/\pi_i) \big/ \sum_s (1/\pi_i)$ is usually better, despite its $O(1/n)$ bias.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=th.SAFE_WIDTH - 0.4)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Three more conditions bite. "
            "A systematic sample has second-order probability zero for most pairs, so no unbiased variance estimator exists. "
            "A finite population has no n tending to infinity, so normality needs a sequence of nested populations and a Lindeberg-type condition. "
            "A few huge units, as in business surveys, break it. "
            "And no weighting removes bias when response depends on y, given everything observed. "
            "The design-based guarantee holds for the selection you controlled, and stops at the response you did not. "
            "When the inclusion probabilities are unrelated to y, the Hájek ratio is usually better than Horvitz–Thompson. "
            "It divides the weighted sum of y by the sum of the weights."
        ) as t:
            t.wait_until("A systematic sample")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("A finite population")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("And no weighting")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("When the inclusion")
            self.play(FadeIn(foot), run_time=0.8)
