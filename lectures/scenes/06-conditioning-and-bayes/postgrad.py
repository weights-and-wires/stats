"""Chapter 6, postgraduate tier: conditional expectation and Borel-Kolmogorov.

Teaches from content/chapters/06-conditioning-and-bayes/postgrad.md.
Checked: recovering the ratio — for G=σ(B) with P(B)>0, the defining
identity on G=B gives E[1_A|G]=P(A∩B)/P(B) on B. Tower property is an
identity of versions. Law of total variance is an algebraic identity once
E[Y^2]<∞. Sphere surface density proportional to sin(φ): integrating
sin(φ) dφ from 0 to π gives 2 (the colatitude factor); the unit
sphere has area 4π. The meridian limit has density
(1/2)sin(φ) on [0,π], while the equator-as-limit is uniform on the circle.
No new floating-point claims beyond ∫_0^π sin φ dφ = 2.
"""

from manim import *

import kit
from kit import theme as th


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Conditioning and Bayes, without the ratio. "
                "How should evidence change what you believe?"
            )
        )
        self.where_ratio_fails()
        self.conditional_expectation()
        self.recover_ratio()
        self.tower()
        self.total_variance()
        self.regular()
        self.sphere()
        self.two_limits()
        self.conditions()
        self.closing_slide(
            [
                r"$\mathbb{E}[X\mid\mathcal{G}]$ is defined by an integral identity, unique a.s.",
                r"The tower property and the law of total variance follow from the identity.",
                r"Regular conditional distributions exist on standard Borel spaces.",
                r"Borel-Kolmogorov: $P(Y\mid X=x)$ needs $X$ named, not only $\{X=x\}$.",
            ],
            narration=(
                "Here is what to keep. Conditional expectation is defined by an integral identity, unique "
                "almost surely. "
                "The tower property and the law of total variance follow from it. "
                "Regular conditional distributions exist on the standard spaces used in statistics. "
                "And Borel-Kolmogorov shows that conditioning on a null set needs the random variable named, "
                "not only the geometric level set. "
                "The next chapter replaces events with random variables as the main object of calculation."
            ),
            stepping_up=(
                "The research lecture takes up approximating posteriors that have no closed form, and "
                "conditioning as a training objective in language models."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def where_ratio_fails(self):
        self.slide("where-ratio-fails", "Where the ratio definition stops",
                   book_section="s-what-you-already-know")
        known = kit.callout(
            "note",
            r"$P(A\mid B)=P(A\cap B)/P(B)$ needs $P(B)>0$. Bayes and the law of total probability were built "
            r"on that ratio.",
            self.tier,
            title="Undergraduate toolkit",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        gap = kit.prose(
            r"Ask ``what is the distribution of $Y$ given $X=x$'' for continuous $X$: $P(X=x)=0$, and the "
            r"denominator vanishes.",
            size=th.SIZE_BODY, color=self.color, width=12.0,
        )
        plan = kit.bullets(
            [
                r"Replace the ratio by an integral identity: conditional expectation.",
                r"Recover the ratio as a special case.",
                r"See that even ``condition on this circle'' is not unique.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
            marker_color=self.color,
        )
        col = VGroup(known, gap, plan).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top-left")
        with self.narrate(
            "The undergraduate lecture built everything on the ratio P of A given B. "
            "That ratio needs P of B positive. "
            "The moment you ask for the distribution of Y given that a continuous X equals a point x, the "
            "denominator is zero. "
            "This lecture replaces the ratio with a construction that survives that case. "
            "Define conditional expectation by an integral identity. "
            "Recover the ratio as a special case. "
            "And see that even conditioning on a geometric circle is not a uniquely specified question."
        ) as t:
            self.play(FadeIn(known, shift=UP * 0.1), run_time=0.9)
            t.wait_until("The moment you ask")
            self.play(FadeIn(gap), run_time=0.8)
            t.wait_until("Define conditional expectation")
            for i, cue in enumerate([
                "Define conditional expectation",
                "Recover the ratio",
                "And see that even",
            ]):
                if i > 0:
                    t.wait_until(cue)
                self.play(FadeIn(plan[i], shift=RIGHT * 0.15), run_time=0.55)

    def conditional_expectation(self):
        self.slide("conditional-expectation", "Conditional expectation as a Radon-Nikodym derivative",
                   book_section="s-conditional-expectation-as-a-radon-nikodym-derivative")
        setup = kit.prose(
            r"Integrable $X$, sub-$\sigma$-algebra $\mathcal{G}\subseteq\mathcal{F}$. "
            r"Set $\nu(G)=\int_G X\,dP$ on $\mathcal{G}$.",
            size=th.SIZE_SMALL, width=12.0,
        )
        ident = kit.formula(
            r"\int_G \mathbb{E}[X\mid\mathcal{G}]\,dP = \int_G X\,dP \qquad\text{for every }G\in\mathcal{G}",
            size=th.SIZE_MATH_SMALL, color=self.color,
        )
        note = kit.prose(
            r"Existence: Radon-Nikodym, because $\nu\ll P|_{\mathcal{G}}$. Unique up to a $P$-null set.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        punch = kit.callout(
            "definition",
            r"That identity, not a ratio, is what conditional expectation \textit{is}.",
            self.tier,
            width=12.2,
            size=th.SIZE_SMALL,
        )
        col = VGroup(setup, ident, note, punch).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top-left")
        text = (
            "Fix an integrable random variable X and a sub-sigma-algebra G. "
            "Define a signed measure on G by integrating X over each set in G. "
            "That measure is absolutely continuous with respect to P restricted to G. "
            "Radon-Nikodym then guarantees a G-measurable random variable, written E of X given G, "
            "satisfying an integral identity: integrating the conditional expectation over any G-set recovers "
            "integrating X itself. "
            "That defining identity, not a ratio, is what conditional expectation is. "
            "It is unique only almost surely: two versions can disagree on a null set, and the definition "
            "does not pick one of them."
        )
        with self.narrate(text) as t:
            self.play(FadeIn(setup), run_time=0.8)
            t.wait_until("Radon-Nikodym then")
            self.play(Write(ident), run_time=1.6)
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("That defining identity")
            self.play(FadeIn(punch, shift=UP * 0.1), run_time=0.8)

    def recover_ratio(self):
        self.slide("recover-ratio", "Recovering the familiar ratio",
                   book_section="s-conditional-expectation-as-a-radon-nikodym-derivative")
        steps = kit.Derivation(
            [
                r"\mathcal{G}=\sigma(B)=\{\varnothing, B, B^c, \Omega\}, \quad P(B)>0",
                r"\mathbb{E}[X\mid\mathcal{G}]\ \text{is constant on }B\text{ and on }B^c",
                r"\int_B c\,dP=\int_B X\,dP \implies c=\mathbb{E}[X\mid B]\ \text{on }B",
                r"X=\mathbf{1}_A \implies \mathbb{E}[\mathbf{1}_A\mid\mathcal{G}]"
                r"=P(A\cap B)/P(B)\ \text{on }B",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        note = kit.prose(
            r"Define $P(A\mid\mathcal{G})=\mathbb{E}[\mathbf{1}_A\mid\mathcal{G}]$. Every conditional "
            r"probability in this book is an instance of this one object.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(steps, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top-left")
        with self.narrate(
            "For an event B with positive probability, take G to be the sigma-algebra generated by B: "
            "empty set, B, its complement, and the whole space. "
            "A G-measurable random variable is constant on B and constant on the complement. "
            "Solving the defining identity with G equal to B recovers the ordinary conditional expectation "
            "on B. "
            "On B the conditional expectation is a single constant c. "
            "The identity then reads c times P of B equals the integral of X over B, so c is that integral "
            "divided by P of B. "
            "Taking X to be the indicator of A recovers the ratio P of A and B over P of B. "
            "The measure-theoretic definition specialises to everything the previous tier used. "
            "It generalises the construction that produced those results."
        ) as t:
            t.wait_until("For an event B")
            self.play(steps.show(0), run_time=1.2)
            t.wait_until("A G-measurable")
            self.play(steps.show(1), run_time=1.0)
            t.wait_until("Solving the defining")
            self.play(steps.show(2), run_time=1.2)
            t.wait_until("Taking X to be")
            self.play(steps.show(3), run_time=1.4)
            t.wait_until("The measure-theoretic")
            self.play(FadeIn(note), run_time=0.7)

    def tower(self):
        self.slide("tower", "The tower property", book_section="s-the-tower-property-and-conditional-variance")
        thm = kit.callout(
            "theorem",
            r"For $\mathcal{G}\subseteq\mathcal{H}\subseteq\mathcal{F}$: "
            r"$\mathbb{E}\big[\mathbb{E}[X\mid\mathcal{H}]\mid\mathcal{G}\big]=\mathbb{E}[X\mid\mathcal{G}]$.",
            self.tier,
            title="Tower",
            width=12.2,
            size=th.SIZE_SMALL,
        )
        special = kit.formula(
            r"\mathbb{E}\big[\mathbb{E}[X\mid\mathcal{H}]\big] = \mathbb{E}[X]",
            size=th.SIZE_MATH_SMALL, color=self.color,
        )
        why = kit.prose(
            r"For $G\in\mathcal{G}$, also $G\in\mathcal{H}$, so the inner conditional expectation already "
            r"matches $\int_G X\,dP$. That is exactly the identity the outer one needs.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(thm, special, why).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top-left")
        with self.narrate(
            "The tower property says that conditioning in stages collapses. "
            "If G sits inside H, then the conditional expectation given G of the conditional expectation "
            "given H equals the conditional expectation given G directly. "
            "Taking G trivial recovers the familiar fact: averaging a conditional expectation over the "
            "conditioning information reproduces the unconditional mean. "
            "The proof checks the defining identity: any G-set is also an H-set, so the inner object already "
            "matches the integral of X."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Taking G trivial")
            self.play(Write(special), run_time=1.2)
            t.wait_until("The proof checks")
            self.play(FadeIn(why), run_time=0.7)

    def total_variance(self):
        self.slide("total-variance", "Law of total variance",
                   book_section="s-the-tower-property-and-conditional-variance")
        thm = kit.formula(
            r"\operatorname{Var}(Y) = \mathbb{E}\big[\operatorname{Var}(Y\mid X)\big] "
            r"+ \operatorname{Var}\big(\mathbb{E}[Y\mid X]\big)",
            size=th.SIZE_MATH_SMALL, color=self.color,
        )
        # Two boxes: within + between
        within = kit.callout(
            "note",
            r"$\mathbb{E}[\operatorname{Var}(Y\mid X)]$: variation left inside each value of $X$, averaged.",
            self.tier, title="Within", width=5.8, size=th.SIZE_SMALL,
        )
        between = kit.callout(
            "note",
            r"$\operatorname{Var}(\mathbb{E}[Y\mid X])$: variation of the conditional mean as $X$ varies.",
            self.tier, title="Between", width=5.8, size=th.SIZE_SMALL,
        )
        row = VGroup(within, between).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        step = kit.prose(
            r"Write $\operatorname{Var}(Y\mid X)=\mathbb{E}[Y^2\mid X]-(\mathbb{E}[Y\mid X])^2$, take "
            r"expectations, apply the tower property to $\mathbb{E}[Y^2]$, and regroup.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(thm, row, step).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "The law of total variance splits a quantity's total variance into two pieces. "
            "The first is variation left over within each value of X, averaged across X. "
            "The second is variation in the conditional mean as X itself varies. "
            "The step that carries the proof: expand the conditional variance, take expectations, apply the "
            "tower property to the second moment, and regroup. "
            "Read against stratified sampling, the between-stratum term is exactly the variance of the "
            "conditional mean. "
            "The identity needs a finite second moment. "
            "If that moment is infinite, both sides can be undefined even when a conditional mean exists."
        ) as t:
            self.play(Write(thm), run_time=1.6)
            t.wait_until("The first is variation")
            self.play(FadeIn(within, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The second is variation")
            self.play(FadeIn(between, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The step that carries")
            self.play(FadeIn(step), run_time=0.7)

    def regular(self):
        self.slide("regular", "Regular conditional distributions",
                   book_section="s-regular-conditional-distributions")
        problem = kit.prose(
            r"$\mathbb{E}[\mathbf{1}_A\mid X]$ gives, for each fixed $A$, a function $x\mapsto P(A\mid X=x)$ "
            r"up to a null set of $x$. Nothing yet guarantees these form a probability measure in $A$ for "
            r"each fixed $x$.",
            size=th.SIZE_SMALL, width=12.0,
        )
        defn = kit.callout(
            "definition",
            r"A \textbf{regular conditional distribution} chooses versions so that $A\mapsto P(A\mid X=x)$ "
            r"is a probability measure for almost every $x$.",
            self.tier,
            width=12.2,
            size=th.SIZE_SMALL,
        )
        exist = kit.prose(
            r"Existence holds on standard Borel spaces — $\mathbb{R}^n$ and Polish spaces with their Borel "
            r"sigma-fields — covering essentially every model in this book.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(problem, defn, exist).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top-left")
        with self.narrate(
            "Conditional expectation of an indicator exists for each fixed event A, as a function of x, up "
            "to a null set. "
            "Nothing so far guarantees that this collection of functions, indexed by all events at once, "
            "forms a genuine probability measure in A for each fixed x. "
            "A regular conditional distribution is a choice of versions that does. "
            "Such versions exist whenever the underlying space is standard Borel: the reals, Euclidean "
            "space, or a Polish space with its Borel sigma-field. "
            "Existence can fail on more pathological measurable spaces, which is why the theorem carries a "
            "hypothesis. "
            "That covers essentially every model in this book."
        ) as t:
            self.play(FadeIn(problem), run_time=0.9)
            t.wait_until("A regular conditional")
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Such versions exist")
            self.play(FadeIn(exist), run_time=0.7)

    def sphere(self):
        self.slide("sphere", "A uniform point on a sphere", book_section="s-the-borel-kolmogorov-paradox-worked")
        # Stylised sphere: circle + equator + meridian
        sphere = Circle(radius=2.0, stroke_color=th.INK_3, stroke_width=2)
        equator = Ellipse(width=4.0, height=1.1, stroke_color=self.colors[1], stroke_width=3)
        meridian = Ellipse(width=1.1, height=4.0, stroke_color=self.color, stroke_width=4)
        labels = VGroup(
            kit.prose(r"meridian $\theta=\theta_0$", size=th.SIZE_LABEL, color=self.color, width=None)
            .next_to(meridian, UP, buff=0.15),
            kit.prose(r"equator", size=th.SIZE_LABEL, color=self.colors[1], width=None)
            .next_to(equator, RIGHT, buff=0.15),
        )
        pic = VGroup(sphere, equator, meridian, labels)
        dens = kit.prose(
            r"Uniform surface measure: density proportional to $\sin\varphi$ in colatitude $\varphi\in[0,\pi]$.",
            size=th.SIZE_SMALL, width=6.2,
        )
        check = kit.formula(r"\int_0^\pi \sin\varphi\,d\varphi = 2", size=th.SIZE_MATH_SMALL, color=self.color)
        area = kit.prose(
            r"The colatitude factor integrates to 2, and the unit sphere has area $4\pi$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=6.2,
        )
        right = VGroup(dens, check, area).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(pic, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Even once a regular conditional distribution exists, conditioning on X equals x is not "
            "self-evidently unique. "
            "Take a point distributed uniformly on the surface of a sphere. "
            "Write its position in colatitude φ, from the north pole, and longitude θ. "
            "The uniform surface measure has density proportional to sine φ, because circles of latitude "
            "shrink near the poles. "
            "A band of colatitude near the equator is a wide ring, while the same band near a pole is a small "
            "cap. "
            "That sine factor is the whole reason the area element is not uniform in colatitude. "
            "The colatitude factor integrates to 2. "
            "The full surface integral is 4 pi."
        ) as t:
            self.play(Create(sphere), run_time=0.8)
            t.wait_until("Take a point")
            self.play(Create(equator), Create(meridian), FadeIn(labels), run_time=1.2)
            t.wait_until("The uniform surface")
            self.play(FadeIn(dens), run_time=0.7)
            t.wait_until("The colatitude factor")
            self.play(Write(check), FadeIn(area), run_time=1.0)

    def two_limits(self):
        self.slide("two-limits", "Same circle, two limits, two answers",
                   book_section="s-the-borel-kolmogorov-paradox-worked")
        left = kit.callout(
            "note",
            r"Approach the meridian as a thin longitude band. "
            r"Conditional density of $\varphi$ stays proportional to $\sin\varphi$: denser at the equator.",
            self.tier,
            title="Limit through longitude",
            width=5.8,
            size=th.SIZE_SMALL,
        )
        right = kit.callout(
            "note",
            r"Rotate so the same meridian is an equator; approach as a thin colatitude band. "
            r"The limit is uniform in arc length.",
            self.tier,
            title="Limit through colatitude",
            width=5.8,
            size=th.SIZE_SMALL,
        )
        row = VGroup(left, right).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        punch = kit.callout(
            "warning",
            r"$P(Y\mid X=x)$ depends on the random variable $X$, not merely on the geometric set $\{X=x\}$. "
            r"Two coordinates can share a level set and still disagree.",
            self.tier,
            width=12.2,
            size=th.SIZE_SMALL,
        )
        col = VGroup(row, punch).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Approach the great circle through the poles as the limit of a thin longitude band. "
            "Within that band, the conditional density of colatitude stays proportional to sine φ: "
            "denser near the equator. "
            "The band has the same angular width at every colatitude, while the area element carries the "
            "sine factor. "
            "Now use rotational symmetry: relabel the same meridian as the equator of a rotated coordinate "
            "system, and approach it as a thin band of the new colatitude. "
            "Across that thin band, the sine of the new colatitude is close to 1 everywhere, so no point on "
            "the circle gets extra weight. "
            "That limit is uniform in arc length along the circle. "
            "Same geometric circle, two natural limiting sequences, two different conditional distributions. "
            "The resolution: P of Y given X equals x is defined through the random variable X, and it "
            "depends on how nearby points are grouped, not only on which points satisfy X equals x exactly. "
            "Saying condition on the meridian, without naming the coordinate that produces it, is not yet "
            "a fully specified question."
        ) as t:
            t.wait_until("Approach the great")
            self.play(FadeIn(left, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Now use rotational")
            self.play(FadeIn(right, shift=UP * 0.1), run_time=0.9)
            t.wait_until("The resolution")
            self.play(FadeIn(punch, shift=UP * 0.1), run_time=0.8)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Absolute continuity} holds automatically here because $\nu$ is built from $P$, but "
                r"fails for singular pairs of measures.",
                r"\textbf{Regular conditionals} need a standard Borel space; pathological spaces can lose them.",
                r"\textbf{Name $X$, not only $\{X=x\}$.} Borel-Kolmogorov is the correct statement that a "
                r"null set alone underdetermines the answer.",
                r"\textbf{Total variance needs $\mathbb{E}[Y^2]<\infty$.} Otherwise both sides can be undefined.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four places where the hypotheses are load-bearing. "
            "Absolute continuity holds automatically here, because the signed measure is an integral "
            "against P, but it fails for singular pairs of measures. "
            "Regular conditional distributions need a standard Borel space. "
            "Conditioning on a geometric description without naming the random variable underdetermines "
            "the answer. "
            "And the law of total variance needs finite second moment: otherwise both sides can be undefined."
        ) as t:
            for row, cue in zip(items, [
                "Absolute continuity holds",
                "Regular conditional distributions",
                "Conditioning on a geometric",
                "And the law of total variance",
            ]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
