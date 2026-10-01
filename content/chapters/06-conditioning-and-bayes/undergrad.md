---
tier: undergrad
minutes: 17
sources:
  - "Wackerly §2.7–2.10"
  - "Weiss ch. 4"
questions:
  - q: "Show that $P(\\cdot \\mid B)$ satisfies the three probability axioms, and say what that buys you."
    a: "Non-negativity holds because $P(A \\cap B) \\ge 0$ and $P(B) > 0$. Normalisation holds because $P(\\Omega \\mid B) = P(\\Omega \\cap B)/P(B) = P(B)/P(B) = 1$. Countable additivity holds because for disjoint $A_1, A_2, \\dots$, the sets $A_1 \\cap B, A_2 \\cap B, \\dots$ are also disjoint, so $P\\big(\\bigcup_i A_i \\mid B\\big) = P\\big(\\bigcup_i (A_i \\cap B)\\big)/P(B) = \\sum_i P(A_i \\cap B)/P(B) = \\sum_i P(A_i \\mid B)$. Because $P(\\cdot \\mid B)$ is itself a probability measure, every theorem already proved from the axioms — the complement rule, inclusion-exclusion, monotonicity — holds with $\\mid B$ attached to every term, with no separate proof required."
  - q: "Give three events that are pairwise independent but not mutually independent, and say which equation fails."
    a: "Toss two fair coins. Let $A$ be \"the first toss is heads\", $B$ be \"the second toss is heads\", and $C$ be \"the two tosses disagree\". Each pair among $A$, $B$, $C$ is independent, and $P(A \\cap B) = P(A)P(B) = 1/4$, with the same holding for the other two pairs. But $A \\cap B \\cap C$ is empty, since agreeing on both being heads makes disagreement impossible, so $P(A \\cap B \\cap C) = 0$ while $P(A)P(B)P(C) = 1/8$. The three-way factorisation required for mutual independence fails even though every pairwise factorisation holds."
  - q: "In the kidney stone data, was treatment and outcome independent, conditionally independent given stone size, or neither? Explain."
    a: "Neither, and that is the point of the example. Treatment and outcome are associated both marginally (treatment B has the higher overall success rate) and conditionally within each stone-size group (treatment A has the higher success rate for both small and large stones). The two associations run in opposite directions because stone size is unevenly distributed across treatments: doctors preferred open surgery for the harder, large-stone cases. Neither the marginal nor the conditional relationship is independence, and knowing one direction of association tells you nothing about the other's sign."
  - q: "Two independent screening tests, each with sensitivity and specificity 0.99, are run on a patient from a population with 1% prevalence, and both come back positive. Use the odds form of Bayes' rule to find the posterior probability of the condition."
    a: "The prior odds are $0.01/0.99 = 1/99$. Each test has likelihood ratio $\\text{LR}^+ = 0.99/0.01 = 99$. Because the tests are independent given disease status, their likelihood ratios multiply: posterior odds after both positives are $(1/99) \\times 99 \\times 99 = 99$. Converting back, the posterior probability is $99/(99+1) = 0.99$. Two independent positive tests move the probability from 1% to 99%, whereas one alone only reached 50%, because the second piece of evidence multiplies the same likelihood ratio into odds that are already no longer near the prior."
---

The school tier handed you a ratio, $P(A \mid B) = P(A \cap B)/P(B)$, and used
it to compute one number at a time. It never asked what kind of object
$P(\cdot \mid B)$ is once $B$ is fixed, and it stopped at pairs of events,
where independence is a single equation to check. This tier answers both
questions, and along the way rebuilds Bayes' rule in a form built for
combining several pieces of evidence in sequence.

## What you already know

- The three probability axioms: $P(A) \ge 0$, $P(\Omega) = 1$, and
  $P\big(\bigcup_i A_i\big) = \sum_i P(A_i)$ for pairwise disjoint events.
- The complement rule $P(A^c) = 1 - P(A)$ and inclusion-exclusion
  $P(A \cup B) = P(A) + P(B) - P(A \cap B)$, both derived from the axioms
  rather than assumed separately.
- $P(A \mid B) = P(A \cap B)/P(B)$ for $P(B) > 0$.
- The law of total probability and Bayes' theorem for a finite partition, at
  the level the school tier stated them.

## Conditional probability is a probability measure

Fix an event $B$ with $P(B) > 0$ and define $Q(A) = P(A \mid B)$ for every
event $A$. This $Q$ satisfies all three axioms on its own: $Q$ is
non-negative, $Q(\Omega) = 1$, and $Q$ is countably additive over disjoint
events, because intersecting disjoint sets with $B$ keeps them disjoint. That
is a short calculation, not a new assumption.

The consequence is larger than the calculation. Every theorem you have proved
from the axioms alone — the complement rule, inclusion-exclusion, monotonicity,
continuity of probability along a nested sequence of events — holds for $Q$
exactly as stated, which means it holds for $P(\cdot \mid B)$ with $\mid B$
attached to every term:

$$P(A^c \mid B) = 1 - P(A \mid B), \qquad P(A \cup C \mid B) = P(A \mid B) + P(C \mid B) - P(A \cap C \mid B)$$

You never re-derive these. Conditioning on $B$ is a change of probability
measure, and the whole machinery of the axioms comes along for free.

## Pairwise independence is weaker than mutual independence

Two events are independent when $P(A \cap B) = P(A)P(B)$. For more than two
events, the natural extension asks for every subcollection to factor:
$A_1, \dots, A_n$ are **mutually independent** when for every subset
$I \subseteq \{1, \dots, n\}$,

$$P\Big(\bigcap_{i \in I} A_i\Big) = \prod_{i \in I} P(A_i)$$

**Pairwise independence** asks only that each pair satisfies its own equation.
Mutual independence implies pairwise independence, since pairs are a special
case of subsets, but the reverse fails. Toss two fair coins and set
$A = \{\text{first is heads}\}$, $B = \{\text{second is heads}\}$,
$C = \{\text{the two tosses disagree}\}$. Each of the three pairs is
independent — you can check $P(A \cap B) = P(A)P(B)$, and the same for the
other two pairs, all equal to $1/4$. But $A \cap B \cap C$ is impossible,
because two heads cannot disagree, so $P(A \cap B \cap C) = 0$ while
$P(A)P(B)P(C) = 1/8$. Checking every pair is not enough to certify that a
model treating the three events as jointly independent is valid.

## The law of total probability for a countable partition

The school tier's version used finitely many pieces. The same argument
extends without modification to a countably infinite partition
$A_1, A_2, \dots$ of $\Omega$, meaning the $A_i$ are pairwise disjoint and
$\bigcup_i A_i = \Omega$. For any event $B$,

$$P(B) = \sum_{i=1}^{\infty} P(B \mid A_i)\,P(A_i)$$

The proof writes $B = \bigcup_i (B \cap A_i)$, a disjoint union because the
$A_i$ are disjoint, and applies countable additivity followed by the
multiplication rule term by term. Nothing about finiteness was used, which is
why this form of the law reappears whenever a partition is naturally infinite,
such as conditioning on the value of a discrete random variable that can take
any non-negative integer.

## Bayes' rule, odds, and the likelihood ratio

Name the three quantities in Bayes' theorem the way you will use them for the
rest of the book. For a hypothesis $H$ and evidence $E$:

$$\underbrace{P(H \mid E)}_{\text{posterior}} = \frac{\overbrace{P(E \mid H)}^{\text{likelihood}}\ \overbrace{P(H)}^{\text{prior}}}{P(E)}$$

The prior is what you believed before the evidence. The likelihood is how
probable the evidence is if the hypothesis is true. The posterior is your
updated belief.

Dividing the formula for $H$ by the same formula for $H^c$ eliminates $P(E)$
and produces the **odds form** of Bayes' rule. Define the odds of $H$ as
$O(H) = P(H)/P(H^c)$. Then

$$O(H \mid E) = \frac{P(E \mid H)}{P(E \mid H^c)} \times O(H)$$

The factor $\text{LR} = P(E \mid H)/P(E \mid H^c)$ is the **likelihood
ratio**: posterior odds equal the likelihood ratio times prior odds. This
form is worth carrying forward because sequential, conditionally independent
pieces of evidence combine by multiplying their likelihood ratios into the
running odds, one factor per piece, with no need to recompute a law of total
probability at every step. The worked example below uses exactly this.

```demo
{ "id": "bayes-updater", "caption": "Feed binomial data to a Beta prior one observation at a time and watch the posterior sharpen, the continuous analogue of multiplying likelihood ratios into odds above." }
```

## The prosecutor's fallacy

The prosecutor's fallacy is the confusion of $P(E \mid H)$ with $P(H \mid E)$
treated as though they were the same number. A forensic expert testifies that
a fingerprint match occurs by chance in only one person in a million,
$P(\text{match} \mid \text{innocent}) = 10^{-6}$. It does not follow that the
defendant is innocent with probability one in a million. That claim is about
$P(\text{innocent} \mid \text{match})$, and Bayes' theorem shows it depends on
the prior probability of guilt before the match was found, exactly as the
screening test in the school tier's worked example depended on the
condition's prevalence. The match rate among the innocent plays the same
mathematical role as the screening test's false-positive rate: both are
$P(E \mid H^c)$, and both need a prior, the prior probability of guilt or the
prevalence, to become $P(H \mid E)$.

## Conditional independence, and Simpson's paradox

Events $A$ and $B$ are **conditionally independent given** $C$ when
$P(A \cap B \mid C) = P(A \mid C)P(B \mid C)$. This is a separate property
from marginal independence: conditional independence given $C$ neither
implies nor is implied by independence of $A$ and $B$ on their own.

A well-known dataset on kidney stone treatments, reported by Charig and
colleagues, shows why the direction of an association can reverse once you
condition on a third variable. Comparing open surgery (treatment A) against a
less invasive procedure (treatment B):

| | Treatment A | Treatment B |
|---|---|---|
| Small stones | 81/87 succeed (93%) | 234/270 succeed (87%) |
| Large stones | 192/263 succeed (73%) | 55/80 succeed (69%) |
| Overall | 273/350 succeed (78%) | 289/350 succeed (83%) |

Treatment A has the higher success rate for small stones and for large
stones separately, yet treatment B has the higher success rate overall. The
reversal happens because stone size is unevenly split between the two
treatments: doctors used open surgery far more often on the harder large-stone
cases, so treatment A's overall rate is dragged down by carrying more of the
difficult cases. Treatment and outcome are associated overall, associated
within each stone-size group, and the two associations point in opposite
directions. Conditioning on stone size does not merely add precision here; it
changes which treatment looks better.

## Assumptions and when they fail

- **$P(B) > 0$.** The ratio definition is silent on conditioning on an event
  of probability zero, such as a continuous random variable taking one exact
  value. That case needs a different construction, taken up at the next
  tier.
- **The partition is exhaustive and disjoint.** The law of total probability
  and Bayes' theorem both require the $A_i$ to cover every outcome without
  overlap. A partition that omits a possibility or double-counts a case gives
  a sum that is not a probability.
- **Independence assumed from a marginal pattern.** The kidney stone data
  shows that an association observed overall can flip once you condition on a
  variable that both the treatment choice and the outcome depend on. Assuming
  two variables are independent, or that a conditional relationship matches
  the marginal one, because no confounder was considered is the single most
  common way an applied conditional-probability argument goes wrong.
- **Pairwise independence used to justify a joint factorisation.** The
  two-coin counterexample shows that checking independence one pair at a time
  never certifies that three or more events factor together. A model that
  assumes joint independence needs the joint condition checked directly, or
  needs to be built from a mechanism that guarantees it, such as genuinely
  separate physical trials.
- **Conditionally independent evidence, assumed rather than checked.** The
  odds-form calculation below multiplies likelihood ratios because the two
  tests are conditionally independent given disease status. Two tests that
  share a systematic source of error, such as the same faulty reagent, are
  not conditionally independent, and multiplying their likelihood ratios
  overstates the combined evidence.

## A worked example

Return to the screening test: prevalence 1%, sensitivity and specificity both
99%. Suppose the same patient takes a second, independent test with the same
characteristics, and it also comes back positive. Use the odds form to update
twice.

The likelihood ratio for a positive result is
$\text{LR}^+ = P(\text{positive} \mid \text{condition}) / P(\text{positive} \mid \text{no condition}) = 0.99/0.01 = 99$.
The prior odds are $0.01/0.99 \approx 1/99$.

```python
import numpy as np

prior_odds = 0.01 / 0.99
lr_positive = 0.99 / 0.01

odds_after_one = prior_odds * lr_positive
odds_after_two = odds_after_one * lr_positive

prob_after_one = odds_after_one / (1 + odds_after_one)
prob_after_two = odds_after_two / (1 + odds_after_two)

print(np.round([prob_after_one, prob_after_two], 3))
```

After one positive result, the odds are $(1/99) \times 99 = 1$, so the
probability is $1/2$, matching the school tier's 50%. After a second,
conditionally independent positive result, the odds become
$1 \times 99 = 99$, giving a probability of $99/100 = 0.99$. The second test
does not merely add a little confidence; it moves the probability from a coin
flip to near certainty, because the odds form multiplies rather than adds, and
a factor of 99 on odds that were already 1 lands far from where a factor of 99
on odds of $1/99$ landed.

## Stepping up

This tier defined conditional probability as a ratio and conditional
independence through a factorisation of that ratio, and both definitions
quietly assume $P(B) > 0$ throughout. The postgraduate tier removes that
restriction by defining conditional expectation directly, as the object
satisfying an integral identity rather than a division, which is well-defined
even when you condition on the exact value of a continuous random variable.
That change also produces the tower property and the decomposition of
variance into a within-group and a between-group piece, both stated as
general theorems rather than checked case by case, and it exposes a genuine
paradox in what "condition on $X = x$" even means once $X$ is continuous.
