---
title: Conditioning and Bayes, from the axioms up
subtitle: How should evidence change what you believe?
notes: |
  The school version of this chapter treated conditional probability as a ratio you compute on the spot. Today we ask what kind of object it is, what independence means for more than two events, and how to combine several pieces of evidence without fooling yourself. Expect the derivations to be short and the consequences to be large.
---

# Introduction

One definition, and what it quietly assumes.

Note:
We open with a question the ratio alone handles badly: what happens when evidence arrives in more than one piece?

### Two positive tests {#hook}

- A condition affects 1% of people; the test has 99% sensitivity and 99% specificity
- One positive result: the chance of the condition is **50%**
- A second, independent test is also positive

**The question:** what is the chance after both, and what does "independent" have to mean for the answer to hold?

> [!QUESTION] Isn't it 50% plus a bit?
> No. It is 99%, because evidence multiplies odds rather than adding probabilities. We derive that today.

Note:
Most of the room will remember the 50 percent from the school treatment, or will have met a version of it at work. Ask for a guess about the second test before you go on. Many people expect a modest rise. The real answer is 99 percent, but only under an assumption about how the two tests fail, and that assumption is where applied work goes wrong.

### What you already know {#already-know book=s-what-you-already-know}

- The axioms: $P(A) \ge 0$, $P(\Omega) = 1$, countable additivity for disjoint events
- Derived rules: $P(A^c) = 1 - P(A)$ and inclusion-exclusion
- The ratio $P(A \mid B) = P(A \cap B)/P(B)$ for $P(B) > 0$
- Total probability and Bayes' theorem for a finite partition

Note:
These four lines are the starting kit. The axioms came from the previous chapter, and the derived rules followed from them with no extra assumptions. The ratio definition and the finite law of total probability are what the school tier stated. Everything today is built from these lines, and we will reuse the derived rules without proving them again.

### The road ahead {#roadmap}

The session climbs through five steps:

```mermaid
flowchart LR
  A["Conditioning is a measure"] --> B["Independence, pairwise and mutual"]
  B --> C["Total probability and first-step analysis"]
  C --> D["Bayes in odds form"]
  D --> E["Simpson's paradox and assumptions"]
```

Note:
First we show that conditioning gives a full probability measure, which hands us many results for free. Then we see that independence for three events is more than three pairwise checks. We extend total probability and use it to solve a classic problem. Then the odds form of Bayes, which is the right tool for sequential evidence, and finally the ways conditioning arguments break in practice.

# Conditioning is a measure

Fix the condition, and you get a whole probability rule.

Note:
This section turns the ratio into an object. Once you see that conditioning gives a probability measure, every theorem you already know comes along with it.

### P( · | B) satisfies the axioms {#measure book=s-conditional-probability-is-a-probability-measure video=measure}

Fix $B$ with $P(B) > 0$ and set $Q(A) = P(A \mid B)$.

- **Non-negative**: $P(A \cap B) \ge 0$ and $P(B) > 0$
- **Normalised**: $Q(\Omega) = P(\Omega \cap B)/P(B) = 1$
- **Countably additive**: disjoint $A_i$ give disjoint $A_i \cap B$, so

$$Q\Big(\bigcup_i A_i\Big) = \frac{\sum_i P(A_i \cap B)}{P(B)} = \sum_i Q(A_i)$$

Note:
Each axiom takes one line. The only step with any content is additivity: intersecting disjoint sets with B keeps them disjoint, so the sum passes through. Stress that this is a calculation, not an extra assumption. Conditioning on B is a change of probability measure, and the next slide shows why that matters.

### Every theorem comes for free {#free-theorems book=s-conditional-probability-is-a-probability-measure video=free-theorems}

Anything proved from the axioms alone holds with $\mid B$ on every term:

$$P(A^c \mid B) = 1 - P(A \mid B)$$

$$P(A \cup C \mid B) = P(A \mid B) + P(C \mid B) - P(A \cap C \mid B)$$

> [!QUESTION] Why bother proving it's a measure?
> Because you never re-derive the complement rule, inclusion-exclusion, monotonicity, or continuity for conditional probabilities. One check buys all of them.

Note:
This is the payoff of the previous slide. Every result in the last chapter, the complement rule, inclusion-exclusion, monotonicity, continuity along nested events, holds for Q exactly as stated. In practice it means that when you work inside a condition, such as "given the customer churned", every rule you know still works unchanged.

### The chain rule {#chain-rule book=d-the-chain-rule-and-a-surprise-from-p-lya-s-urn}

If $P(A_1 \cap \cdots \cap A_{n-1}) > 0$:

$$P(A_1 \cap \cdots \cap A_n) = P(A_1)\,P(A_2 \mid A_1) \cdots P(A_n \mid A_1 \cap \cdots \cap A_{n-1})$$

- Proof: induction, applying the two-event rule to $B = A_1 \cap \cdots \cap A_{n-1}$ and $A_n$
- Top four cards are the four aces: $\frac{4}{52} \cdot \frac{3}{51} \cdot \frac{2}{50} \cdot \frac{1}{49} = \frac{1}{270{,}725}$

Note:
The multiplication rule extends to any number of events, and the proof is a short induction. The positivity condition ensures every conditional in the product is defined. The aces example matches one over 52 choose 4, as it must. Mention that this same identity is what a language model is built on: the probability of a sentence is a product of next-token conditionals.

# Independence, pairwise and mutual

Checking every pair is not enough.

Note:
For two events, independence is one equation. For three or more, there are several equations, and this section shows that the pairwise ones do not imply the rest.

### Mutual independence {#mutual-independence book=s-pairwise-independence-is-weaker-than-mutual-independence video=pairwise}

$A_1, \dots, A_n$ are **mutually independent** when, for every subset $I \subseteq \{1, \dots, n\}$,

$$P\Big(\bigcap_{i \in I} A_i\Big) = \prod_{i \in I} P(A_i)$$

- **Pairwise independence** checks only the subsets of size two
- Mutual implies pairwise; the reverse fails

Note:
Mutual independence asks every subcollection to factor, not only the pairs. For three events that is three pairwise equations and one three-way equation. Pairs are a special case of subsets, so mutual implies pairwise. The next slide shows a clean example where all the pairwise equations hold and the three-way one fails.

### Three events, every pair independent {#two-coins book=s-pairwise-independence-is-weaker-than-mutual-independence}

Two fair coins. $A$: first is heads. $B$: second is heads. $C$: the tosses disagree.

| Outcome | $A$ | $B$ | $C$ |
|---|---|---|---|
| HH | yes | yes | no |
| HT | yes | no | yes |
| TH | no | yes | yes |
| TT | no | no | no |

- Every pair: $P = 1/4 = (1/2)(1/2)$
- All three: $P(A \cap B \cap C) = 0 \ne 1/8$

Note:
Read the table row by row. Each pair of events shares exactly one of the four outcomes, so each pairwise intersection has probability one quarter, matching the product. But no outcome is in all three, because two heads cannot disagree. So the three-way factorisation fails. At work, this is why a model that assumes joint independence needs the joint condition checked, or a mechanism that guarantees it.

### Conditional independence {#conditional-independence book=s-conditional-independence-and-simpson-s-paradox}

$A$ and $B$ are **conditionally independent given** $C$ when

$$P(A \cap B \mid C) = P(A \mid C)\,P(B \mid C)$$

- A separate property from independence of $A$ and $B$ on their own
- It is what lets two medical tests' evidence multiply, given disease status

> [!QUESTION] Does conditional independence imply ordinary independence?
> No, and the reverse fails too. Two tests can be conditionally independent given disease status yet strongly associated overall, since both track the disease.

Note:
Conditional independence is the version of independence that matters most in applied work. Two screening tests are not independent overall: if one is positive, the person more likely has the disease, so the other is more likely positive. But given the disease status, their errors may be independent. That is exactly the property the two-test calculation will need.

# Total probability and first-step analysis

Condition on the first step, and the rest of the process starts afresh.

Note:
The law of total probability gets two upgrades in this section: it extends to infinite partitions, and it becomes a method for solving whole processes.

### A countable partition {#countable-partition book=s-the-law-of-total-probability-for-a-countable-partition video=lotp}

If $A_1, A_2, \dots$ are pairwise disjoint and cover $\Omega$:

$$P(B) = \sum_{i=1}^{\infty} P(B \mid A_i)\,P(A_i)$$

- Write $B = \bigcup_i (B \cap A_i)$, a disjoint union
- Countable additivity, then the multiplication rule, term by term
- Finiteness was never used

Note:
The finite proof works without change. Split B along the partition, add the pieces by countable additivity, and rewrite each piece with the multiplication rule. This form appears whenever the partition is naturally infinite, such as conditioning on a count that can take any non-negative integer value, like the number of calls arriving in an hour.

### The gambler's ruin {#gamblers-ruin book=d-first-step-analysis-the-gambler-s-ruin}

Start with $k$ rupees, bet 1 at a time, win with probability $p$, $q = 1 - p$. Stop at $N$ or at 0.

Condition on the first bet:

$$p_k = p\,p_{k+1} + q\,p_{k-1}, \qquad p_0 = 0, \quad p_N = 1$$

- After the first bet, the game restarts from $k \pm 1$
- That needs independent bets with a constant $p$

Note:
Let p sub k be the probability of reaching N before going broke, from k rupees. Condition on the first bet: win and you face the same game from k plus 1, lose and you face it from k minus 1. That fresh-start property is what makes first-step analysis work. A gambler who changes stake after losses breaks it, and the recurrence no longer describes the game.

### Solving the recurrence {#ruin-solution book=d-first-step-analysis-the-gambler-s-ruin}

With $d_k = p_{k+1} - p_k$ and $\rho = q/p$, the recurrence says $d_k = \rho\, d_{k-1}$. Summing the differences and using $p_N = 1$:

$$p_k = \frac{1 - \rho^k}{1 - \rho^N} \quad (p \ne \tfrac12), \qquad p_k = \frac{k}{N} \quad (p = \tfrac12)$$

> [!TIP]
> A second-order recurrence with two boundary values has exactly one solution, so this is the answer, not merely an answer.

Note:
Rewrite the equation as p times the next difference equals q times the previous one, so the differences form a geometric sequence with ratio rho. Summing them gives a geometric series, and the boundary condition at N fixes the constant. In the fair case every difference is equal, so the answer is linear in k. Uniqueness comes from the two boundary values.

### Why the house wins {#ruin-numbers book=d-first-step-analysis-the-gambler-s-ruin}

European roulette, bet on red: $p = 18/37 \approx 0.486$. Start at half the target.

```mermaid
xychart-beta
  title "P(double your money) against target N"
  x-axis "Target N, starting at N/2" [2, 10, 20, 40, 60, 80, 100]
  y-axis "Probability" 0 --> 0.6
  bar [0.486, 0.433, 0.368, 0.253, 0.165, 0.103, 0.063]
```

> [!QUESTION] The edge is under 3% per bet. Why so harsh?
> With $\rho > 1$, the $\rho^N$ in the denominator grows exponentially in the target.

Note:
A fair game would give 0.5 in every bar. Starting at 10 and aiming for 20, the gambler succeeds about 37 percent of the time; starting at 50 for 100, about 6 percent. A small per-bet edge compounds over a long game. The fair game also has a first-step answer for its length: k times N minus k bets, which is 2,500 bets from 50 aiming at 100.

# Bayes in odds form

The form of Bayes' rule built for evidence that arrives in pieces.

Note:
This is the core of the chapter. We name the parts of Bayes' theorem, rewrite it in odds, and use it to answer the opening question.

## The odds form

### Prior, likelihood, posterior, odds {#odds-form book=s-bayes-rule-odds-and-the-likelihood-ratio video=odds}

$$\underbrace{P(H \mid E)}_{\text{posterior}} = \frac{\overbrace{P(E \mid H)}^{\text{likelihood}}\ \overbrace{P(H)}^{\text{prior}}}{P(E)}$$

Divide by the same formula for $H^c$. With odds $O(H) = P(H)/P(H^c)$:

$$O(H \mid E) = \underbrace{\frac{P(E \mid H)}{P(E \mid H^c)}}_{\text{likelihood ratio}} \times O(H)$$

Note:
The prior is what you believed before the evidence, the likelihood is how probable the evidence is if the hypothesis holds, and the posterior is the updated belief. Dividing the formula for H by the one for not-H cancels P of E, the awkward total-probability denominator. What remains is one sentence: posterior odds equal the likelihood ratio times the prior odds.

### Two tests, worked {#two-tests book=s-a-worked-example video=two-tests}

$\text{LR}^+ = 0.99/0.01 = 99$. Prior odds $= 0.01/0.99 = 1/99$.

```mermaid
xychart-beta
  title "Odds multiply by 99 per positive test"
  x-axis ["Prior", "One positive", "Two positives"]
  y-axis "P(condition)" 0 --> 1
  bar [0.01, 0.5, 0.99]
```

- One positive: odds $1$, probability $0.5$
- Two conditionally independent positives: odds $99$, probability $0.99$

Note:
Here is the answer to the opening question. One positive multiplies the odds of 1 to 99 by 99, giving odds of 1, which is 50 percent. A second positive multiplies again, giving odds of 99, which is 99 percent. The same factor lands far higher the second time because it multiplies odds that are no longer tiny. The multiplication is valid only because the tests are conditionally independent given disease status.

### Watch a posterior sharpen {#bayes-updater book=s-bayes-rule-odds-and-the-likelihood-ratio}

```demo
{ "id": "bayes-updater", "caption": "Feed binomial data to a Beta prior one observation at a time and watch the posterior sharpen, the continuous analogue of multiplying likelihood ratios into odds." }
```

Each observation multiplies in one more likelihood factor.

Note:
Let the audience drive this demo. Each observation plays the role of one more test result, multiplying a likelihood factor into the running belief. Point out that the curve narrows as data accumulate, and that a strong prior takes more data to move. The Beta prior itself is a later chapter; today the point is the sequential update.

### Yesterday's posterior is today's prior {#sequential-updating book=d-yesterday-s-posterior-is-today-s-prior}

$$P(H \mid E_1 \cap E_2) = \frac{P(E_2 \mid H \cap E_1)\,P(H \mid E_1)}{P(E_2 \mid E_1)}$$

- Bayes' theorem under the measure $Q = P(\cdot \mid E_1)$
- Order of evidence doesn't matter
- The likelihood is $P(E_2 \mid H \cap E_1)$; it equals $P(E_2 \mid H)$ only under conditional independence

> [!QUESTION] Can a test be designed so it only ever raises my belief?
> No. Your expected posterior equals your prior, so a test that could only raise it would carry no information.

Note:
The proof is one observation: apply Bayes' theorem inside the measure conditioned on the first piece of evidence, which we showed is a probability measure. Two consequences follow. The order of evidence is irrelevant, and the second likelihood must condition on the first piece of evidence. The balance in the question, expected posterior equals prior, follows from total probability.

## When the evidence misleads

### Evidence that shares an error {#shared-error book=d-when-pieces-of-evidence-share-an-error}

Healthy people with one false positive get a second one half the time.

| | Healthy | Condition |
|---|---|---|
| $P(T_1^+ \cap T_2^+)$ | $0.01 \times 0.5 = 0.005$ | $0.99 \times 0.995 = 0.985$ |

- Combined LR $\approx 197$, not $99 \times 99 = 9{,}801$
- Posterior odds $\approx 1.99$: probability $\approx 0.67$, not $0.99$

Note:
Suppose a substance in some people's blood fools both tests. The joint probability of two positives among healthy people is 0.005, not 0.0001. The combined likelihood ratio drops from about 9,800 to about 197, and the posterior from 0.99 to about two thirds. This is not rounding: it is the difference between "almost certainly" and "probably". Ask how the audience would check for a shared failure mode.

### Naive Bayes is the same mistake {#naive-bayes book=d-when-pieces-of-evidence-share-an-error}

$$\log O(\text{spam} \mid w_1, \dots, w_m) = \log O(\text{spam}) + \sum_{j=1}^{m} \log \frac{P(w_j \mid \text{spam})}{P(w_j \mid \text{genuine})}$$

- The odds form, once per word, assuming conditional independence
- "free" and "offer" travel together, so shared evidence counts twice

> [!QUESTION] Then why does naive Bayes work as a spam filter?
> Its ranking of messages is often good. Its stated probabilities are overconfident, so don't read 0.999 as a 0.1% error rate.

Note:
The naive Bayes classifier is the odds form applied word by word. Taking logs turns the product of likelihood ratios into a sum. The words are not conditionally independent given the class, so correlated words are counted twice and the probabilities are pushed towards 0 and 1. The ranking survives, which is why the filter works, but the calibration does not.

### The prosecutor's fallacy {#prosecutor book=s-the-prosecutor-s-fallacy video=prosecutor}

An expert testifies: a chance fingerprint match happens to one person in a million.

- That is $P(\text{match} \mid \text{innocent}) = 10^{-6}$
- It is **not** $P(\text{innocent} \mid \text{match})$
- Getting there needs the prior probability of guilt

> [!KEY]
> The match rate among the innocent plays the role of a false-positive rate, and the prior plays the role of prevalence.

Note:
This is the screening test in a courtroom. The one-in-a-million figure is a likelihood, the probability of the evidence under innocence. The jury needs the posterior, and Bayes' theorem says that depends on the prior. Mention the forward link: a p-value is also a probability of data given a hypothesis, and reading it as the probability of the hypothesis is the same fallacy.

### Monty Hall: the host's rule decides {#monty-hall book=d-monty-hall-and-the-assumption-that-decides-it}

You pick door 1; the host opens door 3. With free choice he opens door 3 with probability $h$.

```mermaid
xychart-beta
  title "P(switching wins) = 1/(1 + h)"
  x-axis "h" [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]
  y-axis "Probability" 0 --> 1
  line [1, 0.909, 0.833, 0.769, 0.714, 0.667, 0.625, 0.588, 0.556, 0.526, 0.5]
```

Note:
Likelihoods: h if the car is behind door 1, 1 if behind door 2 because the host must avoid it, 0 if behind door 3. Bayes gives 1 over 1 plus h. A random host, h one half, gives two thirds. Switching never hurts, but how much it helps depends on the host. An ignorant host who opens a door at random and happens to show a goat gives exactly one half: same observation, different process, different likelihood.

# Simpson's paradox and assumptions

When conditioning on a third variable flips the answer.

Note:
The last content section is about the most expensive mistake in applied conditioning: reading an overall association as if it held inside every group.

### The kidney stone data {#kidney-stones book=s-conditional-independence-and-simpson-s-paradox video=simpson}

Open surgery (A) against a less invasive procedure (B), from Charig and colleagues:

| | Treatment A | Treatment B |
|---|---|---|
| Small stones | 81/87 (93%) | 234/270 (87%) |
| Large stones | 192/263 (73%) | 55/80 (69%) |
| Overall | 273/350 (78%) | 289/350 (83%) |

> [!QUESTION] So which treatment is better?
> A wins in each stone size. B wins overall only because of who received it.

Note:
Let the room look at this table for a moment. Treatment A has the higher success rate for small stones and for large stones. Treatment B has the higher rate overall. Nothing is miscounted. The next slide shows the algebra that makes this possible, and the one after shows when it cannot happen.

### Each overall rate is a weighted average {#weighted-average book=d-simpson-s-paradox-as-a-weighted-average}

$$P(\text{s} \mid A) = P(\text{s} \mid A, \text{small})\,P(\text{small} \mid A) + P(\text{s} \mid A, \text{large})\,P(\text{large} \mid A)$$

| | Rate small | Rate large | Share small | Overall |
|---|---|---|---|---|
| A | 0.931 | 0.730 | 0.249 | 0.780 |
| B | 0.867 | 0.688 | 0.771 | 0.826 |

Note:
Apply total probability inside each treatment group, with s for success. Each overall rate averages the two stratum rates, weighted by that treatment's own case mix; the share of large stones is one minus the share of small ones. Treatment A puts three quarters of its weight on the hard, large-stone stratum; B puts three quarters on the easy one. A higher rate in every stratum loses to a better case mix.

### Confounding, and when reversal can't happen {#confounding book=d-simpson-s-paradox-as-a-weighted-average}

```mermaid
flowchart LR
  S["Stone size"] --> T["Treatment chosen"]
  S --> O["Outcome"]
  T --> O
```

- Same case mix for both: the stratum winner wins overall
- Pooled mix, 357 small and 343 large: A 0.833, B 0.779
- Randomisation equalises the case mix in expectation

Note:
Stone size drives both the choice of treatment and the outcome, which is what a confounder means. If both treatments had the same case mix, the overall rates would be averages with the same weights, and the better treatment in every stratum would win overall. Reweighting with the pooled case mix restores A's advantage. Whether to stratify is a causal question, taken up in a later chapter.

### Assumptions and when they fail {#assumptions book=s-assumptions-and-when-they-fail video=assumptions}

- $P(B) > 0$: conditioning on one exact value of a continuous variable needs more
- The partition must be exhaustive and disjoint
- Overall associations can flip once you condition on a confounder
- Pairwise checks never certify joint independence
- Multiplying likelihood ratios needs conditional independence, checked rather than assumed

Note:
These five lines are the audit checklist for any conditioning argument you meet at work. The first one points ahead: the ratio is silent when the condition has probability zero, and the postgraduate treatment builds a construction that handles it. The last two are the ones most often violated in real analyses, from medical evidence to spam filters.

# Summary

What to keep from today.

Note:
We close with the key ideas, the formulas, and the bridge to the next chapter.

### Key ideas {#summary book=s-stepping-up video=where-next}

- Conditioning on $B$ gives a full probability measure; the axioms' theorems come free
- Pairwise independence is weaker than mutual independence
- First-step analysis is total probability applied to a process
- Odds form: posterior odds = likelihood ratio × prior odds
- Shared errors and confounders break the clean calculations

Note:
If the audience remembers one technique, make it the odds form, because it is how you combine evidence correctly. If they remember one warning, make it conditional independence: multiplying evidence is only valid when the pieces fail independently given the hypothesis. Everything else on this slide follows from the measure property.

### Formulas to remember {#formulas}

| Result | Formula |
|---|---|
| Chain rule | $P(\cap_i A_i) = \prod_i P(A_i \mid A_1 \cap \cdots \cap A_{i-1})$ |
| Total probability | $P(B) = \sum_{i=1}^{\infty} P(B \mid A_i)\,P(A_i)$ |
| Odds form | $O(H \mid E) = \text{LR} \times O(H)$ |
| Gambler's ruin | $p_k = (1 - \rho^k)/(1 - \rho^N)$ |
| Mutual independence | $P(\cap_{i \in I} A_i) = \prod_{i \in I} P(A_i)$ for every $I$ |

Note:
These are the five results worth writing on a card. The chain rule and total probability are the workhorses for sequential problems. The odds form is the tool for evidence. The gambler's ruin formula is the model answer for first-step analysis. Mutual independence reminds you to check every subset, not only pairs.

### What comes next {#whats-next}

- Every question today was about an **event**
- Most real questions are about a **number** attached to the outcome
- Next chapter: **random variables**, and conditioning on their values
- Conditioning on a continuous value has probability zero, and the postgraduate tier handles it

Note:
Events are a clumsy thing to calculate with. The next chapter attaches numbers to outcomes, and the countable law of total probability returns immediately, conditioning on the value of a discrete random variable. Keep the warning about probability-zero conditions in mind, because continuous random variables raise it right away.
