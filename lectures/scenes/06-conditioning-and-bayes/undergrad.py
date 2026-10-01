"""Chapter 6, undergraduate tier: conditional measures, odds form, Simpson.

Teaches from content/chapters/06-conditioning-and-bayes/undergrad.md.
Numbers (checked): two fair coins, A=first H, B=second H, C=disagree:
each has P=1/2; each pair has P(intersection)=1/4; P(A∩B∩C)=0 while
P(A)P(B)P(C)=1/8. Screening LR+=0.99/0.01=99; prior odds 0.01/0.99=1/99;
after one positive: odds 1, prob 0.5; after two: odds 99, prob 0.99.
Kidney stones: A small 81/87≈0.931, B small 234/270≈0.867; A large
192/263≈0.730, B large 55/80=0.6875; overall A 273/350=0.78, B 289/350≈0.826.
"""

from manim import *

import kit
from kit import theme as th


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Conditioning and Bayes, from the axioms up. "
                "How should evidence change what you believe?"
            )
        )
        self.measure()
        self.free_theorems()
        self.pairwise()
        self.lotp()
        self.odds()
        self.prosecutor()
        self.simpson()
        self.assumptions()
        self.two_tests()
        self.closing_slide(
            [
                r"$P(\cdot\mid B)$ is itself a probability measure.",
                r"Pairwise independence does not imply mutual independence.",
                r"Odds form: posterior odds $=$ LR $\times$ prior odds.",
                r"Conditional association can reverse a marginal one (Simpson).",
            ],
            narration=(
                "Here is what to keep. Conditioning on B produces a full probability measure, so every "
                "axiom-based theorem comes along for free. "
                "Pairwise independence does not imply mutual independence. "
                "The odds form of Bayes multiplies likelihood ratios into running odds. "
                "And conditioning on a third variable can reverse which association you see. "
                "The next chapter is random variables: how you turn an uncertain outcome into a number you can calculate with."
            ),
            stepping_up=(
                r"The postgraduate lecture defines $\mathbb{E}[X\mid\mathcal{G}]$ by an integral identity, "
                r"and shows that conditioning on a continuous level set is not unique."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def measure(self):
        self.slide("measure", "Conditional probability is a probability measure",
                   book_section="s-conditional-probability-is-a-probability-measure")
        lead = kit.prose(
            r"Fix $B$ with $P(B)>0$. Define $Q(A)=P(A\mid B)=P(A\cap B)/P(B)$.",
            size=th.SIZE_BODY, width=None,
        )
        items = kit.bullets(
            [
                r"$Q(A)\ge 0$, because $P(A\cap B)\ge 0$.",
                r"$Q(\Omega)=P(B)/P(B)=1$.",
                r"For disjoint $A_i$, the sets $A_i\cap B$ stay disjoint, so $Q$ is countably additive.",
            ],
            size=th.SIZE_BODY,
            width=12.0,
        )
        box = kit.callout(
            "result",
            r"$Q$ satisfies all three axioms. Conditioning on $B$ is a change of probability measure.",
            self.tier,
            width=12.2,
            size=th.SIZE_SMALL,
        )
        col = VGroup(lead, items, box).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top-left")
        with self.narrate(
            "The school lecture handed you a ratio and used it one number at a time. "
            "Fix an event B with positive probability, and define Q of A to be P of A given B. "
            "This Q satisfies all three axioms on its own. "
            "It is non-negative. "
            "It sends the whole space to 1. "
            "And it is countably additive over disjoint events, because intersecting them with B keeps them "
            "disjoint. "
            "Conditioning on B is a change of probability measure, not a one-off calculation."
        ) as t:
            self.play(FadeIn(lead), run_time=0.8)
            t.wait_until("It is non-negative")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.55)
            t.wait_until("It sends the whole")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.55)
            t.wait_until("And it is countably")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.55)
            t.wait_until("Conditioning on B is a change")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.8)

    def free_theorems(self):
        self.slide("free-theorems", "Every axiom theorem comes along for free",
                   book_section="s-conditional-probability-is-a-probability-measure")
        f1 = kit.formula(r"P(A^c \mid B) = 1 - P(A \mid B)", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(
            r"P(A \cup C \mid B) = P(A\mid B) + P(C\mid B) - P(A\cap C\mid B)",
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(
            r"Complement, inclusion-exclusion, monotonicity, continuity: attach $\mid B$ to every term. "
            r"No separate proof.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(
            kit.prose("Because $Q$ is a probability measure:", size=th.SIZE_BODY, width=None),
            f1, f2, note,
        ).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top-left")
        spoken = (
            "The consequence is larger than the calculation. "
            "Every theorem already proved from the axioms alone holds for Q exactly as stated. "
            "That means it holds for P(·|B), with given B attached to every term. "
            "The complement rule becomes 1 minus P of A given B. "
            "Inclusion-exclusion keeps its shape with given B on every probability. "
            "You never re-derive these. The whole machinery of the axioms comes along for free."
        )
        with self.narrate(spoken, say=spoken.replace("P(·|B)", "P of dot given B")) as t:
            t.wait_until("The complement rule becomes")
            self.play(Write(f1), run_time=1.2)
            t.wait_until("Inclusion-exclusion keeps")
            self.play(Write(f2), run_time=1.4)
            t.wait_until("You never re-derive")
            self.play(FadeIn(note), run_time=0.7)

    def pairwise(self):
        self.slide("pairwise", "Pairwise independence is weaker than mutual",
                   book_section="s-pairwise-independence-is-weaker-than-mutual-independence")
        # Two coins: HH HT TH TT
        cells = {}
        grid = VGroup()
        labels_txt = {("H", "H"): r"\text{HH}", ("H", "T"): r"\text{HT}", ("T", "H"): r"\text{TH}",
                      ("T", "T"): r"\text{TT}"}
        key_txt = {("H", "H"): r"A\cap B", ("H", "T"): r"A\cap C", ("T", "H"): r"B\cap C"}
        keys = VGroup()
        for i, a in enumerate("HT"):
            for j, b in enumerate("HT"):
                sq = Square(side_length=1.3, stroke_color=th.RULE_STRONG, stroke_width=2,
                            fill_color=th.RAISE, fill_opacity=1)
                sq.move_to([(j - 0.5) * 1.5, (0.5 - i) * 1.5, 0])
                lab = kit.math_label(labels_txt[(a, b)], size=th.SIZE_BODY).move_to(sq)
                if (a, b) in key_txt:
                    lab.shift(UP * 0.2)
                    keys.add(kit.math_label(key_txt[(a, b)], size=th.SIZE_LABEL, color=th.INK)
                             .move_to(sq).shift(DOWN * 0.3))
                c = VGroup(sq, lab)
                cells[(a, b)] = c
                grid.add(c)
        heads = VGroup(
            kit.label("2nd →", size=th.SIZE_LABEL, color=th.INK_4).next_to(grid, UP, 0.15).align_to(grid, LEFT),
            kit.label("1st", size=th.SIZE_LABEL, color=th.INK_4).rotate(PI / 2).next_to(grid, LEFT, 0.2),
        )
        pic = VGroup(grid, heads, keys)
        defs = kit.bullets(
            [
                r"$A$: first heads. $B$: second heads. $C$: the two disagree.",
                r"Each pair: $P(\text{intersection})=1/4=P\cdot P$. Pairwise independent.",
                r"$A\cap B\cap C=\varnothing$, so $P=0$, but $P(A)P(B)P(C)=1/8$.",
            ],
            size=th.SIZE_SMALL,
            width=6.6,
            buff=0.3,
        )
        row = VGroup(pic, defs).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "For more than two events, mutual independence asks every subcollection to factor. "
            "Pairwise independence asks only that each pair factors. "
            "Toss two fair coins. "
            "Let A be first heads, B be second heads, and C be the two tosses disagree. "
            "Each pair is independent: every pairwise intersection has probability one quarter. "
            "But A and B and C together is impossible, because two heads cannot disagree. "
            "So the three-way probability is 0, while the product of the three probabilities is one eighth. "
            "Checking every pair is not enough."
        ) as t:
            self.play(FadeIn(grid), FadeIn(heads), run_time=1.0)
            t.wait_until("Let A be first")
            self.play(FadeIn(defs[0]), run_time=0.6)
            t.wait_until("Each pair is independent")
            self.play(
                cells[("H", "H")][0].animate.set_fill(th.tint(self.color, 0.35)),
                cells[("H", "T")][0].animate.set_fill(th.tint(self.colors[1], 0.3)),
                cells[("T", "H")][0].animate.set_fill(th.tint(self.colors[2], 0.3)),
                FadeIn(keys),
                FadeIn(defs[1]),
                run_time=1.0,
            )
            t.wait_until("But A and B and C")
            self.play(FadeIn(defs[2]), run_time=0.7)
            self.play(Circumscribe(cells[("H", "H")], color=th.BAD, buff=0.08), run_time=1.0)

    def lotp(self):
        self.slide("lotp", "Law of total probability, countably many pieces",
                   book_section="s-the-law-of-total-probability-for-a-countable-partition")
        f = kit.formula(
            r"P(B) = \sum_{i=1}^{\infty} P(B \mid A_i)\,P(A_i)",
            color=self.color,
        )
        steps = kit.Derivation(
            [
                r"B &= \bigcup_i (B \cap A_i) \qquad\text{(disjoint, because the } A_i \text{ are)}",
                r"P(B) &= \sum_i P(B \cap A_i) = \sum_i P(B\mid A_i)\,P(A_i)",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        note = kit.prose(
            r"Nothing about finiteness was used. The same form reappears when conditioning on a discrete "
            r"random variable with infinitely many values.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(f, steps, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top-left")
        spoken = (
            "The school tier's law of total probability used finitely many pieces. "
            "The same argument extends to a countably infinite partition of the sample space. "
            "Write B as the union of B intersect Aᵢ. "
            "Those pieces are disjoint because the Aᵢ are. "
            "Countable additivity and the multiplication rule give the infinite sum. "
            "Nothing about finiteness was used. "
            "The same form reappears when you condition on a discrete random variable that can take any "
            "non-negative integer."
        )
        with self.narrate(spoken, say=spoken.replace("Aᵢ", "A sub i")) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("Write B as")
            self.play(steps.show(0), run_time=1.2)
            t.wait_until("Countable additivity")
            self.play(steps.show(1), run_time=1.2)
            t.wait_until("Nothing about finiteness")
            self.play(FadeIn(note), run_time=0.7)

    def odds(self):
        self.slide("odds", "Bayes in odds form", book_section="s-bayes-rule-odds-and-the-likelihood-ratio")
        names = kit.formula(
            r"\underbrace{P(H\mid E)}_{\text{posterior}} = "
            r"\frac{\overbrace{P(E\mid H)}^{\text{likelihood}}\ \overbrace{P(H)}^{\text{prior}}}{P(E)}",
            size=th.SIZE_MATH_SMALL,
        )
        odds = kit.formula(
            r"O(H\mid E) = \underbrace{\frac{P(E\mid H)}{P(E\mid H^c)}}_{\text{LR}} \times O(H)",
            size=th.SIZE_MATH_SMALL, color=self.color,
        )
        note = kit.prose(
            r"Sequential, conditionally independent pieces of evidence multiply their likelihood ratios "
            r"into the running odds — one factor per piece.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(names, odds, note).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top-left")
        with self.narrate(
            "Name the three quantities in Bayes' theorem the way you will use them for the rest of the book. "
            "The prior is what you believed before the evidence. "
            "The likelihood is how probable the evidence is if the hypothesis is true. "
            "The posterior is your updated belief. "
            "Dividing the formula for H by the same formula for not H eliminates P of E, and produces the "
            "odds form. "
            "Posterior odds equal the likelihood ratio times prior odds. "
            "Conditionally independent pieces of evidence then combine by multiplying likelihood ratios into "
            "the running odds, one factor per piece."
        ) as t:
            self.play(Write(names), run_time=1.8)
            t.wait_until("Dividing the formula")
            self.play(Write(odds), run_time=1.6)
            t.wait_until("Conditionally independent pieces")
            self.play(FadeIn(note), run_time=0.7)

    def prosecutor(self):
        self.slide("prosecutor", "The prosecutor's fallacy", book_section="s-the-prosecutor-s-fallacy")
        bad = kit.callout(
            "warning",
            r"$P(\text{match}\mid\text{innocent})=10^{-6}$ does \textbf{not} mean "
            r"$P(\text{innocent}\mid\text{match})=10^{-6}$.",
            self.tier,
            width=12.2,
            size=th.SIZE_SMALL,
        )
        items = kit.bullets(
            [
                r"With $H$ = guilty and $E$ = match, the forensic number is $P(E\mid H^c)$: how rare the match "
                r"is among the innocent.",
                r"What the court needs is $P(H^c\mid E)$, which still depends on the prior.",
                r"Same mathematics as the screening test: the match rate among the innocent plays the role of the "
                r"false-positive rate, and the prior probability of guilt plays the role of the prevalence.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
            buff=0.3,
        )
        col = VGroup(bad, items).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top-left")
        with self.narrate(
            "The prosecutor's fallacy confuses P of the evidence given innocence with P of innocence given "
            "the evidence. "
            "A fingerprint match that occurs by chance in one person in a million is a statement about how "
            "rare the match is among the innocent. "
            "It does not follow that the defendant is innocent with probability one in a million. "
            "That claim still depends on the prior probability of guilt before the match was found. "
            "The match rate among the innocent plays the same role as the screening test's false-positive rate. "
            "The prior probability of guilt plays the role of the prevalence, and both calculations need it "
            "to become the probability you care about. "
            "It is the same mix-up the screening example was built to catch: 99 percent sensitivity is not a "
            "99 percent chance that the student has the condition."
        ) as t:
            self.play(FadeIn(bad, shift=UP * 0.1), run_time=0.9)
            for i, cue in enumerate([
                "A fingerprint match",
                "It does not follow",
                "The match rate among",
            ]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def simpson(self):
        self.slide("simpson", "Simpson's paradox: association can reverse",
                   book_section="s-conditional-independence-and-simpson-s-paradox")
        rows = [
            [r"Small stones", r"$81/87$ ($93\%$)", r"$234/270$ ($87\%$)"],
            [r"Large stones", r"$192/263$ ($73\%$)", r"$55/80$ ($69\%$)"],
            [r"Overall", r"$273/350$ ($78\%$)", r"$289/350$ ($83\%$)"],
        ]
        tab = kit.table(rows, header=["", "Treatment A", "Treatment B"], align=["l", "c", "c"])
        note = kit.prose(
            r"A wins inside each stone-size group; B wins overall. Doctors used open surgery more often on "
            r"harder large-stone cases.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        mark = kit.prose(
            r"Conditionally independent given $C$: $P(A\cap B\mid C)=P(A\mid C)P(B\mid C)$. "
            r"It neither implies nor is implied by independence.",
            size=th.SIZE_SMALL, color=self.color, width=12.0,
        )
        col = VGroup(tab, note, mark).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Kidney stone data comparing open surgery, treatment A, against a less invasive procedure, "
            "treatment B. "
            "Treatment A has the higher success rate for small stones and for large stones separately. "
            "Yet treatment B has the higher success rate overall. "
            "The reversal happens because stone size is unevenly split: doctors used open surgery far more "
            "often on the harder large-stone cases. "
            "Conditioning on stone size does not merely add precision here. "
            "It changes which treatment looks better. "
            "Treatment and outcome are associated overall and associated inside each stone-size group, and "
            "the two associations point in opposite directions. "
            "Conditionally independent given C means that P of A and B given C equals P of A given C times "
            "P of B given C. "
            "That property neither implies nor is implied by independence. "
            "Neither relationship in the kidney data is independence."
        ) as t:
            self.play(FadeIn(tab), run_time=1.2)
            t.wait_until("Treatment A has")
            self.play(
                Circumscribe(VGroup(*tab.cells[1]), color=self.color, buff=0.05),
                Circumscribe(VGroup(*tab.cells[2]), color=self.color, buff=0.05),
                run_time=1.4,
            )
            t.wait_until("Yet treatment B")
            self.play(Circumscribe(VGroup(*tab.cells[3]), color=self.colors[1], buff=0.05), run_time=1.0)
            t.wait_until("The reversal happens")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("Conditionally independent given")
            self.play(FadeIn(mark), run_time=0.7)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail",
                   book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"$P(B)>0$: the ratio is silent on conditioning on a null event.",
                r"The partition must be exhaustive and disjoint.",
                r"A marginal association can flip once you condition on a confounder.",
                r"Pairwise checks never certify joint independence.",
                r"Shared error sources break conditional independence of evidence.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five assumptions sit under this lecture. "
            "The ratio needs P of B positive; conditioning on a continuous point needs a different "
            "construction. "
            "The partition must cover every outcome without overlap. "
            "An association observed overall can flip once you condition on a confounder. "
            "Checking independence one pair at a time never certifies joint independence. "
            "And two tests that share a systematic source of error are not conditionally independent, so "
            "multiplying their likelihood ratios overstates the combined evidence."
        ) as t:
            for row, cue in zip(items, [
                "The ratio needs",
                "The partition must",
                "An association observed",
                "Checking independence one",
                "And two tests that",
            ]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.55)

    def two_tests(self):
        self.slide("two-tests", "Two independent positives: likelihood ratios multiply", book_section="s-a-worked-example")
        steps = kit.Derivation(
            [
                r"\mathrm{LR}^+ &= 0.99/0.01 = 99, \qquad O(H)=0.01/0.99 = 1/99",
                r"O(H\mid +) &= (1/99)\times 99 = 1 \implies P = 1/2",
                r"O(H\mid +,+) &= 1\times 99 = 99 \implies P = 99/100 = 0.99",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        # Visual: probability climbing
        ax = kit.axes([0, 2.2, 1], [0, 1.05, 0.25], width=5.2, height=3.0,
                      x_numbers=None, y_numbers=[0.5, 1], decimals=1)
        xnums = VGroup(*[
            kit.math_label(str(k), size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(k, 0), DOWN, 0.16)
            for k in range(3)
        ])
        xt = kit.label("positive tests", size=th.SIZE_LABEL, color=th.INK_3).next_to(xnums, DOWN, 0.2)
        pts = [(0, 0.01), (1, 0.5), (2, 0.99)]
        dots = VGroup(*[Dot(ax.c2p(x, y), radius=0.09, color=self.color) for x, y in pts])
        labs = VGroup(
            kit.math_label(r"0.01", size=th.SIZE_LABEL, color=th.INK_3)
            .next_to(dots[0], LEFT, 0.15),
            kit.math_label(r"0.50", size=th.SIZE_LABEL, color=self.color).next_to(dots[1], UP, 0.12),
            kit.math_label(r"0.99", size=th.SIZE_LABEL, color=self.color).next_to(dots[2], LEFT, 0.12),
        )
        lines = VGroup(
            Line(ax.c2p(0, 0.01), ax.c2p(1, 0.5), color=self.color, stroke_width=3),
            Line(ax.c2p(1, 0.5), ax.c2p(2, 0.99), color=self.color, stroke_width=3),
        )
        plot = VGroup(ax, xnums, xt, lines, dots, labs)
        note = kit.prose(
            r"The second factor of 99 acts on odds that are already 1, so it lands far from where the first did.",
            size=th.SIZE_SMALL, color=th.INK_3, width=6.0,
        )
        right = VGroup(steps, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Return to the screening test: prevalence 1 percent, sensitivity and specificity both 99 percent. "
            "The likelihood ratio for a positive is 99. "
            "Prior odds are 1 over 99. "
            "After one positive, the odds become 1, so the probability is one half, matching the school "
            "lecture. "
            "After a second, conditionally independent positive, the odds become 99, giving probability 0.99. "
            "The second test does not merely add a little confidence. "
            "It moves the probability from a coin flip to near certainty, because the odds form multiplies. "
            "That second factor of 99 lands on odds that are already 1. "
            "The same factor, applied to the prior odds of 1 over 99, only reached a half. "
            "The multiplication is valid when the tests are conditionally independent given disease status."
        ) as t:
            self.play(Create(ax), FadeIn(xnums), FadeIn(xt), FadeIn(dots[0]), FadeIn(labs[0]), run_time=1.0)
            t.wait_until("The likelihood ratio")
            self.play(steps.show(0), run_time=1.2)
            t.wait_until("After one positive")
            self.play(Create(lines[0]), FadeIn(dots[1]), FadeIn(labs[1]), steps.show(1), run_time=1.4)
            t.wait_until("After a second")
            self.play(Create(lines[1]), FadeIn(dots[2]), FadeIn(labs[2]), steps.show(2), run_time=1.4)
            t.wait_until("The second test does not")
            self.play(FadeIn(note), run_time=0.7)
