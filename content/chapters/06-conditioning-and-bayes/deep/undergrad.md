---
tier: undergrad
minutes: 25
sources:
  - title: "MIT 18.05, Reading 3: Conditional probability, independence and Bayes' theorem"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class03-prep_pdf/"
  - title: "MIT 18.05, Reading 12b: Bayesian updating with odds"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class12-prep-b_pdf/"
  - title: "Blitzstein and Hwang, Introduction to Probability, chapter 2"
    url: "http://probabilitybook.net/"
  - title: "Grinstead and Snell, Introduction to Probability, chapters 4 and 12"
    url: "https://math.dartmouth.edu/~prob/prob/prob.pdf"
  - title: "MIT 6.041SC Probabilistic Systems Analysis and Applied Probability, unit 1"
    url: "https://ocw.mit.edu/courses/6-041sc-probabilistic-systems-analysis-and-applied-probability-fall-2013/"
---

## The chain rule and a surprise from Pólya's urn

The multiplication rule extends to any number of events. If
$P(A_1 \cap \cdots \cap A_{n-1}) > 0$, then

$$P(A_1 \cap A_2 \cap \cdots \cap A_n) = P(A_1)\,P(A_2 \mid A_1)\,P(A_3 \mid A_1 \cap A_2) \cdots P(A_n \mid A_1 \cap \cdots \cap A_{n-1})$$

**Proof.** Induction on $n$. The case $n = 2$ is the definition of
conditional probability. Apply the two-event rule to
$B = A_1 \cap \cdots \cap A_{n-1}$ and $A_n$:
$P(B \cap A_n) = P(B)\,P(A_n \mid B)$, and expand $P(B)$ by the inductive
hypothesis. The positivity condition makes every conditional defined, since
each conditioning event contains $A_1 \cap \cdots \cap A_{n-1}$ and so has
probability at least as large.

The chain rule is how sequential experiments are computed. The probability
that the top four cards of a shuffled pack are the four aces is

$$\frac{4}{52} \cdot \frac{3}{51} \cdot \frac{2}{50} \cdot \frac{1}{49} = \frac{1}{270{,}725}$$

which matches $1/\binom{52}{4}$, as it must. It is also the identity a
language model is built on, $p(x_{1:n}) = \prod_t p(x_t \mid x_{<t})$, taken
up at the research tier.

**Pólya's urn.** An urn holds $r$ red and $b$ black balls. Draw a ball, note
its colour, and return it together with $c$ more balls of the same colour.
The draws are strongly dependent: a red draw makes the next red draw more
likely. What is the probability that the second draw is red? Condition on the
first draw with the law of total probability:

$$P(R_2) = \frac{r}{r+b} \cdot \frac{r+c}{r+b+c} + \frac{b}{r+b} \cdot \frac{r}{r+b+c} = \frac{r(r+c+b)}{(r+b)(r+b+c)} = \frac{r}{r+b}$$

The second draw has exactly the same probability of being red as the first,
despite the dependence. More is true. By the chain rule,
$P(R_1 \cap B_2) = \frac{r}{r+b} \cdot \frac{b}{r+b+c}$ and $P(B_1 \cap R_2) =
\frac{b}{r+b} \cdot \frac{r}{r+b+c}$, which are equal. The probability of a
sequence of colours depends only on how many of each colour it contains, not
on their order. Sequences with that property are called **exchangeable**, and
Pólya's urn is the standard example of draws that are exchangeable without
being independent. The same urn reappears in
[The Bayesian account](/book/17-the-bayesian-account): its draws have exactly
the distribution of coin tosses whose unknown bias has a Beta prior.

## First-step analysis: the gambler's ruin

The law of total probability is at its most powerful when the event you
condition on is the first step of a process that then starts afresh. The
gambler's ruin is the classic case, and its solution is used across
probability.

A gambler has $k$ rupees and bets 1 rupee at a time. Each bet is won with
probability $p$ and lost with probability $q = 1 - p$, independently. The
gambler stops on reaching $N$ rupees or on going broke. Let $p_k$ be the
probability of reaching $N$ first, starting from $k$.

**The equation.** Condition on the first bet. If it is won, the gambler has
$k + 1$ rupees and, because later bets are independent of the first, faces
the same game from $k + 1$. So for $0 < k < N$,

$$p_k = p\,p_{k+1} + q\,p_{k-1}, \qquad p_0 = 0, \quad p_N = 1$$

**The solution.** Since $p + q = 1$, rewrite the equation as
$p(p_{k+1} - p_k) = q(p_k - p_{k-1})$. With $d_k = p_{k+1} - p_k$ and
$\rho = q/p$, this says $d_k = \rho\,d_{k-1}$, so $d_k = \rho^k d_0$. Summing
the differences from 0,

$$p_k = d_0 \sum_{j=0}^{k-1} \rho^j = d_0 \, \frac{1 - \rho^k}{1 - \rho} \qquad (\rho \ne 1)$$

The boundary condition $p_N = 1$ fixes $d_0 = (1 - \rho)/(1 - \rho^N)$, and

$$p_k = \frac{1 - (q/p)^k}{1 - (q/p)^N} \quad (p \ne \tfrac12), \qquad p_k = \frac{k}{N} \quad (p = \tfrac12)$$

The fair case follows because every $d_k$ equals $d_0$, so $p_k = k d_0$ and
$d_0 = 1/N$. A second-order recurrence with two boundary values has exactly
one solution, so this is the answer, not merely an answer.

**The numbers are harsh.** On a European roulette wheel a bet on red wins
with probability $18/37 \approx 0.486$. A gambler with 10 rupees aiming for
20 succeeds with probability about 0.368, against 0.5 for a fair game. A
gambler with 50 aiming for 100 succeeds with probability about 0.063. The
house edge is under 3% per bet, and the longer game compounds it: with
$\rho = q/p > 1$, the $\rho^N$ in the denominator grows exponentially in the
target.

The following code checks the formula by simulation:

```python
import numpy as np

p, k, N = 18 / 37, 10, 20
rho = (1 - p) / p
exact = (1 - rho**k) / (1 - rho**N)

rng = np.random.default_rng(1)
wins = 0
for _ in range(20_000):
    x = k
    while 0 < x < N:
        x += 1 if rng.random() < p else -1
    wins += x == N
print(round(exact, 3), round(wins / 20_000, 3))   # 0.368 and about 0.369
```

**Where the method needs its assumption.** The first-step equation used one
fact: after the first bet, the future is the same game from a different starting
point. That needs independent bets with a constant $p$. A gambler who changes
stake size after losses, or a game whose odds drift, breaks the fresh-start
property, and the recurrence no longer describes the problem. The same
first-step conditioning also gives the expected length of the fair game. The
equation $E_k = 1 + \tfrac12 E_{k+1} + \tfrac12 E_{k-1}$ with $E_0 = E_N = 0$
has solution $E_k = k(N-k)$, which is 2,500 bets for 50 rupees aiming at 100.
Expectation itself is the subject of
[Expectation and moments](/book/08-expectation-and-moments).

## Monty Hall and the assumption that decides it

The school tier stated that switching wins with probability $2/3$ when the
host knows where the car is. Bayes' theorem makes the dependence on the host's
rule explicit, and shows how a change of rule changes the answer.

You pick door 1, and the host opens door 3 to show a goat. Let $C_i$ be "the
car is behind door $i$", each with prior probability $1/3$, and let $O_3$ be
"the host opens door 3". Suppose that when the car is behind door 1, so the
host has a free choice, he opens door 3 with probability $h$. The likelihoods
are $P(O_3 \mid C_1) = h$, $P(O_3 \mid C_2) = 1$ because he must avoid the
car, and $P(O_3 \mid C_3) = 0$. Bayes' theorem gives

$$P(C_2 \mid O_3) = \frac{\tfrac13 \cdot 1}{\tfrac13 h + \tfrac13 \cdot 1 + \tfrac13 \cdot 0} = \frac{1}{1 + h}$$

The usual rule, choosing at random, has $h = 1/2$ and gives $2/3$. A host who
always opens door 3 when he can has $h = 1$, and then seeing door 3 opened
tells you nothing, so switching wins with probability $1/2$. A host who never
opens door 3 unless forced has $h = 0$, and door 3 opening proves the car is
behind door 2. Since $1/(1+h) \ge 1/2$ for every $h$, switching never hurts,
but how much it helps depends on a fact about the host that the story often
leaves out.

**An ignorant host.** Suppose the host does not know where the car is. He opens
door 2 or door 3 at random, and it happens to show a goat. The event you
condition on is "door 3 opened and shows a goat". Its probability is
$\frac13 \cdot \frac12$ under $C_1$, $\frac13 \cdot \frac12$ under $C_2$, and 0
under $C_3$, because the car would have been revealed. The two remaining
cases are equally likely, and switching wins with probability exactly $1/2$.
The observation is the same in both versions, a goat behind door 3. The
likelihood of that observation differs, because the process that produced it
differs.

The following code simulates both hosts:

```python
import numpy as np

rng = np.random.default_rng(2)
n = 200_000
car = rng.integers(0, 3, n)           # player always picks door 0
# knowing host: opens a goat door among 1 and 2, at random if both are goats
opened = np.where(car == 0, rng.integers(1, 3, n), 3 - car)
switch_wins = (car == 3 - opened).mean()
# ignorant host: opens door 1 or 2 at random; keep only goat reveals
opened2 = rng.integers(1, 3, n)
goat = opened2 != car
switch_wins2 = (car[goat] == 3 - opened2[goat]).mean()
print(round(switch_wins, 3), round(switch_wins2, 3))   # about 0.667 and 0.5
```

The lesson carries well beyond game shows. Evidence is not only what you see
but how it came to be seen, and a likelihood written without a model of the
process that generated the data is a guess.

## Simpson's paradox as a weighted average

The core tier's kidney stone table shows treatment A winning in both stone
sizes and losing overall. The algebra explains why this is possible and when
it is not. By the law of total probability applied inside each treatment
group,

$$P(\text{success} \mid A) = P(\text{success} \mid A, \text{small})\,P(\text{small} \mid A) + P(\text{success} \mid A, \text{large})\,P(\text{large} \mid A)$$

and the same for $B$. Each overall rate is a weighted average of the two
stratum rates, and the weights are the treatment's own case mix, which is
where the trouble enters. The numbers from the table are:

| | Rate, small | Rate, large | Weight, small | Weight, large | Overall |
|---|---|---|---|---|---|
| Treatment A | 0.931 | 0.730 | 0.249 | 0.751 | 0.780 |
| Treatment B | 0.867 | 0.688 | 0.771 | 0.229 | 0.826 |

Treatment A's average puts three-quarters of its weight on the hard stratum.
B's puts three-quarters on the easy one. A higher rate in every stratum loses
to a better case mix.

**When reversal cannot happen.** If both treatments have the same case mix,
$P(\text{small} \mid A) = P(\text{small} \mid B) = w$, the two overall rates
are averages of the stratum rates with the same weights, and a treatment that
is better in every stratum is better overall. The proof is one line: a
weighted average with fixed nonnegative weights is increasing in each term.
Recomputing the kidney stone rates with the pooled case mix, 357 small and
343 large stones out of 700, gives 0.833 for A and 0.779 for B, and the
reversal disappears.

Randomised assignment of treatment makes the case mix equal in expectation,
which is why a randomised trial does not need to worry about this paradox for
the variables it randomised over. Deciding whether the stratified or the
pooled comparison answers your question needs more than probability. If stone
size affects both the choice of treatment and the outcome, you stratify. If
the stratifying variable were itself caused by the treatment, stratifying on
it would hide part of the treatment's effect.
[Causal questions](/book/26-causal-questions) makes that distinction
precise.

## When pieces of evidence share an error

The odds form multiplies likelihood ratios only when the pieces of evidence
are conditionally independent given the hypothesis. Here is what happens,
in numbers, when they are not.

Take the core tier's screening test: prevalence 1%, sensitivity and
specificity 99%. Suppose the two tests share a failure mode, such as a
substance in some people's blood that both react to. Given no condition, the
first test gives a false positive with probability 0.01, but a person who
gets one gets a false positive on the second test half the time,
$P(T_2^+ \mid T_1^+, \text{healthy}) = 0.5$. Among people with the condition,
suppose a first positive is followed by a second with probability 0.995. Then

$$P(T_1^+ \cap T_2^+ \mid \text{condition}) = 0.99 \times 0.995 = 0.98505, \qquad P(T_1^+ \cap T_2^+ \mid \text{healthy}) = 0.01 \times 0.5 = 0.005$$

The combined likelihood ratio is $0.98505 / 0.005 \approx 197$, not
$99 \times 99 = 9801$. With prior odds $1/99$, the posterior odds are about
$1.99$ and the posterior probability is about 0.666. The naive calculation
reports 0.99. The error is not a rounding matter: it is the difference
between "probably has the condition" and "almost certainly has it".

The same assumption drives the **naive Bayes classifier**. For a message with
words $w_1, \dots, w_m$ and a class such as spam,

$$\log O(\text{spam} \mid w_1, \dots, w_m) = \log O(\text{spam}) + \sum_{j=1}^{m} \log \frac{P(w_j \mid \text{spam})}{P(w_j \mid \text{genuine})}$$

which is the odds form of Bayes applied once per word, valid if the words are
conditionally independent given the class. They are not: "free" and "offer"
travel together in spam. The sum then counts the shared evidence twice, and
the classifier's probabilities are pushed towards 0 and 1. Its rankings of
messages are often still good, which is why it works as a filter, but its
stated probabilities are overconfident. Reading a posterior of 0.999 from such a model as a 0.1% error
rate is the correlated-tests mistake in another form.

The general lesson connects forward. A $p$-value in
[Hypothesis tests](/book/18-hypothesis-tests) is a probability of data given
the null, $P(E \mid H_0)$, and treating it as $P(H_0 \mid E)$ is the
prosecutor's fallacy again. Combining several $p$-values as if they came from
independent studies, when the studies share data or methods, is the
correlated-tests error again.

## Yesterday's posterior is today's prior

Bayes' rule can be applied to evidence all at once or one piece at a time,
and the two routes always agree. For evidence $E_1$ and then $E_2$, with
every conditioning event of positive probability,

$$P(H \mid E_1 \cap E_2) = \frac{P(E_2 \mid H \cap E_1)\,P(H \mid E_1)}{P(E_2 \mid E_1)}$$

**Proof.** The right-hand side is Bayes' theorem applied to the probability
measure $Q = P(\cdot \mid E_1)$, which the core tier showed is a probability
measure in its own right. Under $Q$, the prior of $H$ is $Q(H) = P(H \mid
E_1)$, the likelihood of $E_2$ is $Q(E_2 \mid H) = P(E_2 \mid H \cap E_1)$,
and $Q(H \mid E_2) = P(H \cap E_1 \cap E_2)/P(E_1 \cap E_2) = P(H \mid E_1
\cap E_2)$. $\blacksquare$

Two consequences are worth stating. First, the order of the evidence does not
matter: updating on $E_2$ and then $E_1$ ends at the same posterior, because
both routes end at $P(H \mid E_1 \cap E_2)$. Second, the likelihood in the
second update is $P(E_2 \mid H \cap E_1)$, not $P(E_2 \mid H)$. The two agree
exactly when $E_1$ and $E_2$ are conditionally independent given $H$, and the
correlated-tests calculation shows what happens when you use the second in
place of the first.

The first consequence has a sharper form. Before $E_1$ is observed, your
expected posterior equals your prior. By the law of total probability,

$$P(H \mid E_1)\,P(E_1) + P(H \mid E_1^c)\,P(E_1^c) = P(H)$$

so the posterior cannot be expected to move in a known direction. If a test
could only ever raise your probability of $H$, the result would carry no
information, because you could have raised it in advance. This balance is the
elementary form of the martingale property of Bayesian updating, which the
research deep tier uses to test whether a language model's in-context
predictions behave like a Bayesian's.

## Further reading

- [Blitzstein and Hwang, Introduction to Probability](http://probabilitybook.net/),
  chapter 2. A widely used undergraduate treatment of conditioning as a
  problem-solving method, with first-step analysis, the gambler's ruin,
  Monty Hall variants, and Simpson's paradox.
- [MIT 18.05, Reading 12b: Bayesian updating with odds](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class12-prep-b_pdf/).
  The odds form and Bayes factors worked through with repeated updating,
  including updating the odds with several independent pieces of data.
- [Grinstead and Snell, Introduction to Probability](https://math.dartmouth.edu/~prob/prob/prob.pdf),
  chapter 12. Random walks and the gambler's ruin with the difference
  equation solved in full and many simulations.
- [MIT 6.041SC Probabilistic Systems Analysis](https://ocw.mit.edu/courses/6-041sc-probabilistic-systems-analysis-and-applied-probability-fall-2013/),
  unit 1. Lectures and recitations on conditioning, independence, and Bayes'
  rule at a slightly more formal level than 18.05.
