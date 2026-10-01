"""Chapter 5, postgraduate tier: σ-fields, extension, and zero-one laws.

Teaches from content/chapters/05-probability-as-measure/postgrad.md.
Checked: a point mass at 0 is a probability on every subset of [0, 1], so
the setup slide claims only that no translation-invariant, length-like
probability exists on every subset (the Vitali argument). Borel-Cantelli
counterexample: repeated
event with P=1/2 has divergent sum but limsup probability 1/2. Tail event
identity: an event independent of itself satisfies P(A)=P(A)^2, so P(A) is
0 or 1. No new floating-point results beyond these identities.
"""

from manim import *

import kit
from kit import theme as th


def voiced(text: str, pairs: dict[str, str]) -> str:
    for a, b in pairs.items():
        text = text.replace(a, b)
    return text


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Probability as a measure, on the structure that survives an uncountable sample space. "
                "What does a number between zero and one attached to an event mean?"
            )
        )
        self.where_it_stops()
        self.sigma_field()
        self.vitali()
        self.extension()
        self.pi_lambda()
        self.random_variables()
        self.borel_cantelli_one()
        self.borel_cantelli_two()
        self.zero_one()
        self.conditions()
        self.closing_slide(
            [
                r"Events live in a $\sigma$-field; translation-invariant length cannot be defined on every subset of $[0,1]$.",
                r"Carath\'eodory extends a countably additive set function from a field; $\pi$-$\lambda$ gives uniqueness.",
                r"A random variable is a measurable map; its law is the pushforward of $P$.",
                r"Borel-Cantelli and Kolmogorov's zero-one law control limsup and tail events.",
            ],
            narration=(
                "Here is what to keep. Events live in a sigma-field, because length, unchanged by shifts, cannot be "
                "defined on every subset of the unit interval. "
                "Carathéodory extends a countably additive set function from a field, and the pi-lambda theorem "
                "gives uniqueness on the generated sigma-field. "
                "A random variable is a measurable map, and its law is the pushforward of P. "
                "Borel-Cantelli and Kolmogorov's zero-one law control lim sup and tail events. "
                "The next chapter asks how a probability should change when you learn something."
            ),
            stepping_up=(
                "The research lecture asks what happens when you refuse to fix one measure: wagers, "
                "credal sets, and probability on infinite string spaces."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def where_it_stops(self):
        self.slide("setup", "Where the undergraduate axioms stop", book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"Three axioms on every subset of $S$: $P(A)\ge 0$, $P(S)=1$, countable additivity. For finite or "
            r"countable $S$, such a $P$ always exists.",
            self.tier,
            title="Already in hand",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        gaps = kit.bullets(
            [
                r"For $S=[0,1]$, can every subset carry a length-like probability?",
                r"How do you build a measure from a simpler specification on intervals?",
                r"What makes $P(X\le x)$ even defined for a function $X$?",
            ],
            size=th.SIZE_BODY,
            width=12.0,
            marker_color=self.color,
        )
        head = kit.label("What fails, and what fixes it", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        col = VGroup(known, VGroup(head, gaps).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The undergraduate lecture proved every rule from three axioms, and never asked whether those "
            "axioms can be satisfied on every subset of a sample space. "
            "For a finite or countable S, they always can. "
            "For an uncountable S, such as a measurement on the unit interval, no probability that behaves "
            "like length, unchanged when a set is shifted, can be defined on every subset. "
            "Three questions open. "
            "Can every subset of the unit interval carry a probability that behaves like length? "
            "How do you build a measure from a simpler specification on intervals? "
            "And what makes a statement such as P of X at most x even defined for a function X? "
            "This lecture answers all three. "
            "On a finite sample space the full power set works. "
            "The trouble starts when the outcomes fill an interval."
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Three questions")
            self.play(FadeIn(head), run_time=0.5)
            for i, cue in enumerate([
                "Can every subset",
                "How do you build",
                "And what makes",
            ]):
                t.wait_until(cue)
                self.play(FadeIn(gaps[i], shift=RIGHT * 0.15), run_time=0.6)

    def sigma_field(self):
        self.slide("sigma-field", "σ-fields and probability spaces",
                   book_section="s-sample-spaces-sigma-fields-and-measurable-spaces")
        text = (
            "A sigma-field F on a set Omega is a collection of subsets closed under three operations. "
            "It contains Omega. "
            "It is closed under complements. "
            "And it is closed under countable unions. "
            "The pair Omega, F is a measurable space, and only sets in F are called events. "
            "A probability measure is a function from F to the unit interval that obeys the three axioms. "
            "The triple Omega, F, P is a probability space. "
            "For real outcomes, the standard choice is the Borel sigma-field: the smallest sigma-field "
            "containing every open interval."
        )
        items = kit.bullets(
            [
                r"$\Omega \in \mathcal{F}$",
                r"$A \in \mathcal{F} \implies A^c \in \mathcal{F}$",
                r"$A_1, A_2, \dots \in \mathcal{F} \implies \bigcup_i A_i \in \mathcal{F}$",
            ],
            size=th.SIZE_BODY,
            width=7.5,
        )
        box = kit.callout(
            "definition",
            r"$(\Omega, \mathcal{F}, P)$: only sets in $\mathcal{F}$ are events; $P$ obeys the three axioms on them.",
            self.tier,
            title="Probability space",
            width=12.2,
            size=th.SIZE_SMALL,
        )
        borel = kit.prose(
            r"Borel $\sigma$-field $\mathcal{B}(\mathbb{R})$: the smallest $\sigma$-field containing every open interval.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        lead = kit.prose(r"A $\sigma$-field $\mathcal{F}$ on $\Omega$:", size=th.SIZE_BODY, width=None)
        col = VGroup(lead, items, box, borel).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top-left")
        with self.narrate(text, say=voiced(text, {"F": "F", "Omega": "omega"})) as t:
            self.play(FadeIn(lead), run_time=0.6)
            t.wait_until("It contains Omega")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("It is closed under complements")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("And it is closed under countable")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The triple")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.8)
            t.wait_until("For real outcomes")
            self.play(FadeIn(borel), run_time=0.7)

    def vitali(self):
        self.slide("vitali", "Why you cannot measure every subset",
                   book_section="s-why-you-cannot-measure-every-subset")
        circle = Circle(radius=1.85, stroke_color=th.INK_3, stroke_width=2)
        # Chord representatives hinting at a Vitali set on the circle.
        rng = kit.rng(505)
        chords = VGroup()
        for _ in range(14):
            ang = float(rng.uniform(0, TAU))
            p = circle.point_at_angle(ang)
            d = Dot(p, radius=0.055, color=self.color)
            chords.add(d)
        shifts = VGroup(*[
            DashedLine(ORIGIN, 1.85 * np.array([np.cos(a), np.sin(a), 0]), color=th.INK_4, stroke_width=1.5)
            for a in np.linspace(0, TAU, 8, endpoint=False)
        ])
        wrap = kit.label("[0, 1) wrapped into a circle", size=th.SIZE_LABEL, color=th.INK_3)
        wrap.next_to(circle, DOWN, buff=0.25)
        pic = VGroup(circle, shifts, chords, wrap)
        claim = kit.prose(
            r"Want $\mu$ on \textbf{every} subset of $[0,1)$, with the three axioms and translation invariance.",
            size=th.SIZE_SMALL, width=6.4,
        )
        steps = kit.bullets(
            [
                r"Vitali set $V$: one representative per rational-difference class.",
                r"Rational shifts of $V$ are disjoint and cover $[0,1)$.",
                r"Additivity forces $\sum_q \mu(V+q)=1$; invariance forces every term equal.",
                r"No non-negative constant works: contradiction.",
            ],
            size=th.SIZE_SMALL,
            width=6.4,
            buff=0.28,
        )
        fix = kit.callout(
            "result",
            r"Restrict $\mathcal{F}$ to exclude $V$ (Borel, or its completion). Lebesgue measure lives there.",
            self.tier,
            width=12.2,
            size=th.SIZE_SMALL,
        )
        right = VGroup(claim, steps).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(pic, right).arrange(RIGHT, buff=0.7)
        col = VGroup(row, fix).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Fix the unit interval with addition wrapping around like a clock. "
            "Suppose you want a set function defined on every subset, obeying the three axioms and translation "
            "invariance: shifting a set does not change its measure. "
            "A Vitali set picks one representative from each class of points that differ by a rational. "
            "The countably many rational shifts of that set are pairwise disjoint, and their union is the whole "
            "interval. "
            "Countable additivity then demands that the sum of their measures equals 1. "
            "Translation invariance forces every term equal. "
            "No non-negative constant, multiplied by infinitely many copies, can sum to 1. "
            "The fix restricts the sigma-field so that Vitali sets are not events, and Lebesgue measure lives "
            "on what remains."
        ) as t:
            self.play(Create(circle), FadeIn(wrap), FadeIn(claim), run_time=1.0)
            t.wait_until("A Vitali set")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in chords], lag_ratio=0.08),
                      FadeIn(steps[0]), run_time=1.4)
            t.wait_until("The countably many")
            self.play(LaggedStart(*[Create(s) for s in shifts], lag_ratio=0.1), FadeIn(steps[1]), run_time=1.2)
            t.wait_until("Countable additivity then")
            self.play(FadeIn(steps[2]), run_time=0.6)
            t.wait_until("No non-negative")
            self.play(FadeIn(steps[3]), run_time=0.6)
            t.wait_until("The fix restricts")
            self.play(FadeIn(fix, shift=UP * 0.1), run_time=0.8)

    def extension(self):
        self.slide("extension", "Building a measure from a field",
                   book_section="s-building-a-measure-extension-and-uniqueness")
        flow = VGroup(
            kit.callout("note", r"Field $\mathcal{A}$: closed under complements and finite unions.",
                        self.tier, title="Start small", width=5.6, size=th.SIZE_SMALL),
            kit.callout("theorem",
                        r"A countably additive set function on $\mathcal{A}$ extends to the generated "
                        r"$\sigma$-field. Unique if $\sigma$-finite.",
                        self.tier, title="Carathéodory", width=5.6, size=th.SIZE_SMALL),
        ).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        arrow = Arrow(LEFT * 0.2, RIGHT * 0.2, buff=0, color=th.INK_4, stroke_width=4)
        # Visual: nested boxes field ⊂ sigma-field
        outer = RoundedRectangle(width=7.2, height=2.4, corner_radius=0.15, stroke_color=self.color,
                                 stroke_width=2, fill_color=th.tint(self.color, 0.12), fill_opacity=1)
        inner = RoundedRectangle(width=3.6, height=1.4, corner_radius=0.12, stroke_color=self.colors[1],
                                 stroke_width=2, fill_color=th.tint(self.colors[1], 0.25), fill_opacity=1)
        l_out = kit.math_label(r"\sigma(\mathcal{A})", size=th.SIZE_LABEL, color=self.color).next_to(
            outer.get_corner(UR), DL, buff=0.2)
        l_in = kit.math_label(r"\mathcal{A}", size=th.SIZE_LABEL, color=self.colors[1]).move_to(inner)
        nest = VGroup(outer, inner, l_out, l_in)
        note = kit.prose(
            r"Lebesgue measure is the extension of ordinary length from finite unions of intervals.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(flow, nest, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "A sigma-field is usually too large to specify a measure on directly, so the construction starts "
            "smaller. "
            "A field satisfies the same closure conditions, but only for finite unions. "
            "Carathéodory's extension theorem says a countably additive set function on a field extends to a "
            "countably additive measure on the sigma-field the field generates. "
            "The extension is unique whenever the original measure is sigma-finite. "
            "Lebesgue measure is exactly this: ordinary length on finite unions of intervals, extended."
        ) as t:
            t.wait_until("A field satisfies")
            self.play(FadeIn(flow[0], shift=UP * 0.1), run_time=0.8)
            t.wait_until("Carathéodory's extension")
            self.play(FadeIn(flow[1], shift=UP * 0.1), run_time=0.8)
            t.wait_until("The extension is unique")
            self.play(FadeIn(outer), FadeIn(l_out), run_time=0.8)
            self.play(FadeIn(inner), FadeIn(l_in), run_time=0.8)
            t.wait_until("Lebesgue measure")
            self.play(FadeIn(note), run_time=0.7)

    def pi_lambda(self):
        self.slide("pi-lambda", "Uniqueness: the π-λ theorem",
                   book_section="s-building-a-measure-extension-and-uniqueness")
        defs = kit.bullets(
            [
                r"$\pi$-system: closed under finite intersections.",
                r"$\lambda$-system: contains $\Omega$; closed under complements and countable disjoint unions.",
            ],
            size=th.SIZE_BODY,
            width=12.0,
        )
        thm = kit.callout(
            "theorem",
            r"If a $\pi$-system sits inside a $\lambda$-system, the $\sigma$-field it generates sits inside too.",
            self.tier,
            title="Dynkin",
            width=12.2,
            size=th.SIZE_SMALL,
        )
        use = kit.prose(
            r"Two probabilities that agree on all intervals $(-\infty, x]$ agree on $\mathcal{B}(\mathbb{R})$: "
            r"those intervals form a $\pi$-system generating the Borel sets.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        lead = kit.prose("Why checking a generating family is enough:", size=th.SIZE_BODY, width=None)
        col = VGroup(lead, defs, thm, use).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top-left")
        text = (
            "Uniqueness on the generated sigma-field comes from Dynkin's pi-lambda theorem. "
            "A pi-system is closed under finite intersections. "
            "A lambda-system contains the whole space and is closed under complements and countable disjoint "
            "unions. "
            "If a pi-system sits inside a lambda-system, the sigma-field it generates sits inside too. "
            "So two probability measures that agree on a generating pi-system agree everywhere. "
            "That is why checking agreement on all intervals from minus infinity to x is enough to identify a "
            "distribution on the Borel line."
        )
        with self.narrate(text, say=voiced(text, {"pi-lambda": "pie lambda", "pi-system": "pie system",
                                                   "lambda-system": "lambda system"})) as t:
            self.play(FadeIn(lead), run_time=0.6)
            t.wait_until("A pi-system")
            self.play(FadeIn(defs[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A lambda-system")
            self.play(FadeIn(defs[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("If a pi-system sits")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.8)
            t.wait_until("That is why")
            self.play(FadeIn(use), run_time=0.7)

    def random_variables(self):
        self.slide("random-variables", "Random variables as measurable maps",
                   book_section="s-random-variables-as-measurable-maps")
        box_l = RoundedRectangle(width=4.0, height=2.2, corner_radius=0.12, stroke_color=th.INK_3,
                                 stroke_width=2)
        lab_l = kit.math_label(r"(\Omega, \mathcal{F}, P)", size=th.SIZE_BODY).move_to(box_l)
        title_l = kit.label("Probability space", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD)
        left_g = VGroup(title_l, VGroup(box_l, lab_l)).arrange(DOWN, buff=0.2)
        box_r = RoundedRectangle(width=4.0, height=2.2, corner_radius=0.12, stroke_color=self.color,
                                 stroke_width=2)
        lab_r = kit.math_label(r"(\mathbb{R}, \mathcal{B})", size=th.SIZE_BODY, color=self.color).move_to(box_r)
        title_r = kit.label("Borel line", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD)
        right_g = VGroup(title_r, VGroup(box_r, lab_r)).arrange(DOWN, buff=0.2)
        pair = VGroup(left_g, right_g).arrange(RIGHT, buff=2.4)
        cond = kit.formula(
            r"X^{-1}(B) \in \mathcal{F} \quad\text{for every Borel } B",
            size=th.SIZE_MATH_SMALL,
        )
        law = kit.prose(
            r"Induced law: $P_X(B) = P(X^{-1}(B))$. Later chapters work with $P_X$, not with $\Omega$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        self.place(VGroup(pair, cond, law).arrange(DOWN, buff=0.55))
        arrow = Arrow(left_g.get_right(), right_g.get_left(), buff=0.15, color=self.color, stroke_width=4)
        xlab = kit.math_label(r"X", size=th.SIZE_BODY, color=self.color).next_to(arrow, UP, buff=0.1)
        with self.narrate(
            "A random variable on a probability space is a function from Omega to the reals whose preimage of "
            "every Borel set is an event. "
            "That measurability condition is exactly what makes P of X in B meaningful: it is P of the preimage, "
            "and the preimage must belong to F. "
            "The induced law of X is the pushforward measure on the Borel line. "
            "Every later chapter on distributions works with that pushforward, not with Omega itself."
        ) as t:
            self.play(FadeIn(left_g), FadeIn(right_g), run_time=1.0)
            t.wait_until("That measurability")
            self.play(GrowArrow(arrow), FadeIn(xlab), Write(cond), run_time=1.4)
            t.wait_until("The induced law")
            self.play(FadeIn(law), run_time=0.8)

    def borel_cantelli_one(self):
        self.slide("bc-one", "Borel-Cantelli, first half",
                   book_section="s-borel-cantelli-and-kolmogorov-s-zero-one-law")
        thm = kit.callout(
            "theorem",
            r"If $\sum_n P(A_n) < \infty$, then $P(A_n \text{ i.o.}) = P(\limsup A_n) = 0$.",
            self.tier,
            title="No independence needed",
            width=12.2,
            size=th.SIZE_SMALL,
        )
        steps = kit.Derivation(
            [
                r"P\Big(\bigcup_{n\ge N} A_n\Big) &\le \sum_{n\ge N} P(A_n)",
                r"\sum_{n\ge N} P(A_n) &\to 0 \quad\text{as } N\to\infty",
                r"P(\limsup A_n) &= \lim_{N} P\Big(\bigcup_{n\ge N} A_n\Big) = 0",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        note = kit.prose(
            r"The bound is Boole's inequality on the tail. Convergence of the series drives the tail to zero.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(thm, steps, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top-left")
        text = (
            "For a sequence of events, write limsup for the event that infinitely many of them occur. "
            "Borel-Cantelli, first half: if the sum of the probabilities converges, then the probability of "
            "infinitely many is zero. "
            "The proof bounds the probability of the tail union by the tail sum, using Boole's inequality. "
            "A convergent series has tails that go to zero. "
            "No independence is used."
        )
        with self.narrate(text, say=voiced(text, {"limsup": "lim sup"})) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The proof bounds")
            self.play(steps.show(0), run_time=1.0)
            t.wait_until("A convergent series")
            self.play(steps.show(1), run_time=1.0)
            self.play(steps.show(2), run_time=1.0)
            t.wait_until("No independence")
            self.play(FadeIn(note), run_time=0.7)

    def borel_cantelli_two(self):
        self.slide("bc-two", "Borel-Cantelli, second half needs independence",
                   book_section="s-borel-cantelli-and-kolmogorov-s-zero-one-law")
        thm = kit.callout(
            "theorem",
            r"If the $A_n$ are independent and $\sum_n P(A_n)=\infty$, then $P(\limsup A_n)=1$.",
            self.tier,
            title="Independence is essential",
            width=12.2,
            size=th.SIZE_SMALL,
        )
        idea = kit.prose(
            r"$P(\text{none of }A_N,\dots,A_M) = \prod_{n=N}^{M}(1-P(A_n)) \le \exp\!\big(-\sum_{n=N}^{M} P(A_n)\big) "
            r"\to 0$ as $M\to\infty$.",
            size=th.SIZE_SMALL, width=12.0,
        )
        counter = kit.callout(
            "warning",
            r"Counterexample without independence: set every $A_n$ equal to one fixed event of probability "
            r"$1/2$. The sum diverges, yet $\limsup A_n$ has probability $1/2$.",
            self.tier,
            width=12.2,
            size=th.SIZE_SMALL,
        )
        col = VGroup(thm, idea, counter).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top-left")
        text = (
            "The second half reverses the conclusion when the events are independent and the sum diverges: "
            "infinitely many occur with probability 1. "
            "Independence lets the probability that none of a block occur factor as a product. "
            "The bound 1 minus x at most e to the minus x, together with a divergent sum, drives that product "
            "to zero. "
            "Without independence the direction fails outright. "
            "Take every Aₙ equal to one fixed event of probability one half. "
            "The sum diverges, yet the limsup is that same event, with probability one half."
        )
        with self.narrate(text, say=voiced(text, {"Aₙ": "A n", "limsup": "lim sup"})) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Independence lets")
            self.play(FadeIn(idea), run_time=0.8)
            t.wait_until("Without independence")
            self.play(FadeIn(counter, shift=UP * 0.1), run_time=0.8)

    def zero_one(self):
        self.slide("zero-one", "Kolmogorov's zero-one law",
                   book_section="s-borel-cantelli-and-kolmogorov-s-zero-one-law")
        defn = kit.prose(
            r"For independent $X_1,X_2,\dots$, the \textbf{tail $\sigma$-field} is "
            r"$\mathcal{T}=\bigcap_n \sigma(X_n,X_{n+1},\dots)$.",
            size=th.SIZE_BODY, width=12.0,
        )
        thm = kit.callout(
            "theorem",
            r"Every $A\in\mathcal{T}$ has $P(A)\in\{0,1\}$.",
            self.tier,
            title="Zero-one",
            width=12.2,
            size=th.SIZE_SMALL,
        )
        idea = kit.bullets(
            [
                r"$\mathcal{T}$ is independent of $\sigma(X_1,\dots,X_n)$ for every $n$.",
                r"Hence, by a $\pi$-$\lambda$ argument, $\mathcal{T}$ is independent of $\sigma(X_1, X_2, \dots)$, "
                r"which contains $\mathcal{T}$.",
                r"An event independent of itself satisfies $P(A)=P(A)^2$, so $P(A)\in\{0,1\}$.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
            buff=0.28,
        )
        eg = kit.prose(
            r"``Do the partial averages converge?'' is a tail event: changing finitely many terms never changes "
            r"convergence.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(defn, thm, idea, eg).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top-left")
        with self.narrate(
            "Kolmogorov's zero-one law sharpens the second half into a general statement. "
            "For independent random variables, the tail sigma-field collects events determined by the "
            "sequence's behaviour arbitrarily far out, unaffected by any finite initial segment. "
            "Every tail event has probability exactly 0 or exactly 1. "
            "The proof idea: the tail is independent of the first n variables for every n, hence independent "
            "of itself. "
            "An event independent of itself satisfies P of A equals P of A squared, forcing 0 or 1. "
            "Whether the sample averages converge is a tail event, so the tail property forces the probability "
            "to be 0 or 1. "
            "For independent, identically distributed variables with a finite mean, the strong law is the "
            "further calculation that selects 1. "
            "Changing any finite batch of the variables never moves a tail event."
        ) as t:
            self.play(FadeIn(defn), run_time=0.8)
            t.wait_until("Every tail event")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The proof idea")
            self.play(FadeIn(idea[0], shift=RIGHT * 0.15), run_time=0.55)
            self.play(FadeIn(idea[1], shift=RIGHT * 0.15), run_time=0.55)
            t.wait_until("An event independent of itself")
            self.play(FadeIn(idea[2], shift=RIGHT * 0.15), run_time=0.55)
            t.wait_until("Whether the sample")
            self.play(FadeIn(eg), run_time=0.7)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Second Borel-Cantelli needs independence.} A repeated event of probability $1/2$ is "
                r"the counterexample.",
                r"\textbf{Carath\'eodory uniqueness needs $\sigma$-finiteness.} Without it, two measures can "
                r"agree on a field and disagree on the generated $\sigma$-field.",
                r"\textbf{Measurability is a real constraint.} An uncountable supremum of measurable maps need "
                r"not be measurable.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.35,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Three places where the hypotheses are load-bearing. "
            "The second Borel-Cantelli half needs independence; a divergent sum alone guarantees nothing. "
            "Carathéodory's uniqueness clause needs sigma-finiteness: without it, two measures can agree on a "
            "generating field and still disagree on the sigma-field it generates. "
            "And measurability is a real constraint on which functions are random variables: an uncountable "
            "supremum of measurable maps need not itself be measurable. "
            "Lebesgue measure, and any distribution with a density, is sigma-finite, so uniqueness applies, "
            "but sigma-finiteness is a hypothesis of the theorem."
        ) as t:
            for row, cue in zip(items, [
                "The second Borel-Cantelli",
                "Carathéodory's uniqueness",
                "And measurability is",
            ]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.65)
