---
tier: undergrad
minutes: 19
sources:
  - "Ross, A First Course in Probability, ch. 1–2"
  - "Blitzstein & Hwang, Introduction to Probability, ch. 1"
  - "Feller, An Introduction to Probability Theory and Its Applications, Vol. I, ch. II"
  - "Wackerly §2.6"
questions:
  - q: "You put k identical balls into n labelled boxes. Why is the number of possible fillings C(n+k−1, k), and why can't you use that count as the denominator of a probability when the balls are thrown independently and uniformly?"
    a: "Write the balls as k stars and separate the n boxes with n − 1 bars. Each filling is one arrangement of k stars and n − 1 bars in a row of n + k − 1 symbols, fixed by choosing which k positions hold stars, so there are C(n+k−1, k) fillings. When distinguishable balls are thrown independently, the fillings are not equally likely: with 2 balls and 2 boxes, 'one in each' happens in 2 of the 4 equally likely ordered outcomes, probability 1/2, while 'both in box 1' has probability 1/4. The equally likely outcomes are the n^k ordered assignments, and the stars-and-bars count must not be used as the denominator."
  - q: "State the formula for the number of derangements D_n of n objects and say what happens to D_n / n! as n grows."
    a: "Inclusion–exclusion over the events 'object i is in its own place' gives D_n = n! Σ_{j=0}^{n} (−1)^j / j!. The ratio D_n / n! is the partial sum of the series for e^{−1}, so it tends to 1/e ≈ 0.3679. The convergence is very fast: D_8 / 8! = 14833/40320 ≈ 0.36788, already correct to four decimal places. The chance that nobody gets their own hat is almost the same for 8 people as for 8 million."
  - q: "Prove Vandermonde's identity Σ_j C(m, j) C(n, r−j) = C(m+n, r) by counting."
    a: "Take a group of m women and n men and count the committees of size r. Counted directly, there are C(m+n, r). Counted by the number j of women on the committee, there are C(m, j) ways to pick the women and C(n, r−j) ways to pick the men, and the cases j = 0, 1, …, r are disjoint, so the total is Σ_j C(m, j) C(n, r−j). Both sides count the same set, so they are equal. Dividing by C(m+n, r) shows that the hypergeometric probabilities sum to 1."
  - q: "Stirling's formula says n! ≈ √(2πn)(n/e)^n. In what sense is this an approximation, and how good is it at n = 10?"
    a: "The ratio of the two sides tends to 1 as n → ∞, so the relative error vanishes, but the absolute error grows without bound. The relative error is about 1/(12n). At n = 10 the formula gives about 3,598,696 against the true 3,628,800, a ratio of 0.9917, which is an error of about 0.83%, close to 1/120."
---

The school tier counted arrangements and committees of distinct people, and the
previous chapter's undergraduate tier compressed the same ideas into three
formulas. Those formulas answer a narrow set of questions. They cannot count
the ways to distribute identical objects, they overcount as soon as conditions
overlap, and they produce numbers too large to evaluate exactly once $n$
reaches the hundreds. This tier builds the tools that close those gaps, and it
flags the one place where a correct count gives a wrong probability.

## What you already know

- The multiplication principle: $k$ steps with $n_1, \dots, n_k$ choices give
  $n_1 n_2 \cdots n_k$ outcomes.
- $P^n_r = n!/(n-r)!$ ordered selections and $\binom{n}{r} = n!/(r!(n-r)!)$
  unordered selections of $r$ from $n$ distinct objects.
- $P(A) = |A|/|S|$ when every outcome in a finite $S$ is equally likely.
- Inclusion–exclusion for two and three events, and Boole's inequality.
- The birthday problem with 30 people gives a shared birthday with probability
  about 0.706.

## Four ways to sample

Draw $k$ times from $n$ distinct objects. Whether you record the order, and
whether each object goes back before the next draw, gives four counts, set out
in the following table:

| | Without replacement | With replacement |
|---|---|---|
| Ordered | $\dfrac{n!}{(n-k)!}$ | $n^k$ |
| Unordered | $\dbinom{n}{k}$ | $\dbinom{n+k-1}{k}$ |

Three of the four cells are the school tier's formulas. The fourth, unordered
with replacement, is a stars-and-bars count, derived in the next section. Under
uniform random sampling, the outcomes in the three familiar cells are equally
likely. The outcomes in the fourth are not. With $n = 2$ and $k = 2$, the
unordered outcomes $\{1,1\}$, $\{1,2\}$, and $\{2,2\}$ have probabilities
$1/4$, $1/2$, and $1/4$, because $\{1,2\}$ arises from two ordered draws. For a
probability computed from sampling with replacement, count ordered outcomes.

## Multinomial coefficients

The school tier divided $6!$ by $3!\,2!$ to count the arrangements of BANANA.
The general version counts the ways to split $n$ distinct objects into labelled
groups of sizes $n_1, \dots, n_k$ with $n_1 + \cdots + n_k = n$:

$$\binom{n}{n_1, n_2, \dots, n_k} = \frac{n!}{n_1!\, n_2! \cdots n_k!}$$

Choose the first group in $\binom{n}{n_1}$ ways, the second from what is left
in $\binom{n-n_1}{n_2}$ ways, and so on. The product telescopes to the
displayed ratio. Splitting the 11 letter positions of MISSISSIPPI among M, I,
S, and P gives $11!/(1!\,4!\,4!\,2!) = 34650$ words. Expanding
$(x_1 + \cdots + x_k)^n$ and collecting terms gives the **multinomial
theorem**: the coefficient of $x_1^{n_1} \cdots x_k^{n_k}$ is the multinomial
coefficient, because each term picks which $n_1$ of the $n$ brackets supply
$x_1$, and so on.

## Stars and bars

The number of ways to put $k$ identical balls into $n$ labelled boxes, which
is the number of solutions of $x_1 + \cdots + x_n = k$ in non-negative
integers, is

$$\binom{n+k-1}{k} = \binom{n+k-1}{n-1}$$

Write the balls as $k$ stars and the walls between boxes as $n - 1$ bars. A
filling is a row of $n + k - 1$ symbols, fixed by which positions hold bars.
If every box must be non-empty, place one ball in each first and distribute
the remaining $k - n$: there are $\binom{k-1}{n-1}$ positive solutions. An
upper limit on one variable is handled by subtracting the solutions that break
it, which is inclusion–exclusion in miniature.

## Identities by counting twice

Expanding $(1 + x)^n$ by choosing $x$ from $k$ of the $n$ brackets gives the
**binomial theorem**, $(1+x)^n = \sum_{k=0}^{n} \binom{n}{k} x^k$. Putting
$x = 1$ gives $\sum_k \binom{n}{k} = 2^n$, the number of subsets of an
$n$-set. Putting $x = -1$ shows that subsets of even and odd size are equally
many for $n \ge 1$.

The cleanest proofs of these identities count one set in two ways. Pascal's
rule $\binom{n}{k} = \binom{n-1}{k-1} + \binom{n-1}{k}$ splits $k$-subsets by
whether they contain a named element. **Vandermonde's identity**,

$$\sum_{j} \binom{m}{j}\binom{n}{r-j} = \binom{m+n}{r}$$

counts committees of $r$ from $m$ women and $n$ men, split by the number $j$ of
women. Divided by $\binom{m+n}{r}$, its terms are the hypergeometric
probabilities of drawing $j$ women, so the identity is the statement that those
probabilities sum to 1. Taking $m = n = r$ gives
$\sum_j \binom{n}{j}^2 = \binom{2n}{n}$.

## Inclusion–exclusion and the matching problem

For events $A_1, \dots, A_n$, the three-event formula extends to

$$P\Big(\bigcup_{i=1}^n A_i\Big) = \sum_{j=1}^{n} (-1)^{j+1} \sum_{i_1 < \cdots < i_j} P(A_{i_1} \cap \cdots \cap A_{i_j})$$

An outcome in exactly $m \ge 1$ of the events is counted
$\sum_{j=1}^{m} (-1)^{j+1}\binom{m}{j} = 1$ times, which is the alternating
binomial sum again.

In the **matching problem**, $n$ letters go into $n$ addressed envelopes at
random, all $n!$ orders equally likely. Let $A_i$ be the event that letter $i$
reaches its own envelope. Any $j$ named letters are all matched in $(n-j)!$ of
the $n!$ orders, and there are $\binom{n}{j}$ ways to name them, so each inner
sum is $\binom{n}{j}(n-j)!/n! = 1/j!$. Hence

$$P(\text{no match}) = \sum_{j=0}^{n} \frac{(-1)^j}{j!} \longrightarrow e^{-1} \approx 0.3679$$

The count of **derangements**, permutations with no fixed point, is
$D_n = n! \sum_{j=0}^n (-1)^j/j!$, giving $D_4 = 9$, $D_5 = 44$, and
$D_8 = 14833$. Exactly $m$ matches happen in $\binom{n}{m} D_{n-m}$ orders, and
the probability tends to $e^{-1}/m!$. The number of matches settles into a
Poisson(1) distribution, which
[The standard families](/book/09-the-standard-families) returns to.

## Occupancy and the birthday problem

Throw $k$ distinguishable balls independently and uniformly into $N$ boxes,
giving $N^k$ equally likely outcomes. The chance that no two share a box is
$\prod_{i=0}^{k-1}(1 - i/N)$. Using $1 - x \le e^{-x}$ and summing,

$$P(\text{some box holds two}) \approx 1 - \exp\!\Big(-\frac{k(k-1)}{2N}\Big)$$

For birthdays, $N = 365$ and $k = 23$ give an exact value of 0.507 and an
approximation of 0.500. A collision becomes likely once $k$ is near
$\sqrt{2N\ln 2}$, about $1.18\sqrt{N}$, because $k$ balls form
$\binom{k}{2}$ pairs and each pair collides with chance $1/N$.

The opposite question asks whether every box is filled. Inclusion–exclusion
over the events "box $j$ is empty" gives

$$P(\text{no empty box}) = \sum_{j=0}^{N} (-1)^j \binom{N}{j}\Big(1 - \frac{j}{N}\Big)^k$$

Eight rolls of a die show all six faces with probability
$191520/6^8 \approx 0.114$.

## Stirling's approximation

Exact counts such as $\binom{1000}{500}$ overflow a calculator. **Stirling's
formula** says

$$n! \sim \sqrt{2\pi n}\,\Big(\frac{n}{e}\Big)^n$$

where $\sim$ means the ratio of the two sides tends to 1. The relative error is
about $1/(12n)$: at $n = 10$ the ratio is 0.9917. Applied to the central
binomial coefficient it gives $\binom{2n}{n} \sim 4^n/\sqrt{\pi n}$, so the
chance of exactly $n$ heads in $2n$ fair tosses is about $1/\sqrt{\pi n}$. For
100 tosses that is $1/\sqrt{50\pi} \approx 0.0798$, against the exact 0.0796.
The $\sqrt{n}$ in the denominator is the first sign of the normal
approximation in [Large samples](/book/12-large-samples).

## When the outcomes form a continuum

Some classical questions have uncountably many equally likely outcomes, and
the ratio of counts becomes a ratio of lengths, areas, or volumes. Two
numbers drawn independently and uniformly from $[0, 1]$ differ by less than
$1/2$ with probability $3/4$, the area of the band $|x - y| < 1/2$ inside the
unit square. In **Buffon's needle**, a needle of length $\ell$ dropped on
parallel lines a distance $d \ge \ell$ apart crosses a line with probability
$2\ell/(\pi d)$. **Bertrand's paradox** is the warning: a "random chord" of
a circle is longer than the side of the inscribed equilateral triangle with
probability $1/3$, $1/2$, or $1/4$, depending on whether you pick random
endpoints, a random distance from the centre, or a random midpoint. "Equally
likely" means nothing until the random mechanism is named.

## Assumptions and when they fail

- **Equally likely outcomes.** Every count here becomes a probability only
  through $|A|/|S|$. A well-shuffled deck or a fair draw justifies it. An
  unordered sample with replacement does not, as the $n = 2$ example showed,
  and a count of those outcomes gives the wrong denominator.
- **Distinguishable or not.** Stars and bars treats the balls as identical; the
  occupancy formulas treat them as distinguishable. Decide which before
  counting, because the two answers differ for every $k \ge 2$ and $n \ge 2$.
- **Uniform and independent birthdays.** Real birthdays cluster by season and
  twins share them. Any departure from uniformity raises the collision
  probability, so the formula gives a lower bound on the real chance.
- **Overlapping cases.** Adding counts of cases is valid only when the cases
  are disjoint. When they overlap, inclusion–exclusion replaces the sum.
- **Stirling gives a ratio, not a difference.** The absolute error of the
  formula grows without bound. Use it where the answer is a ratio of
  factorials, such as a probability, so the relative errors largely cancel.

## A worked example

Eight colleagues draw names from a hat for a gift exchange. What is the chance
that nobody draws their own name, and the chance that exactly one person does?

All $8! = 40320$ orders are equally likely. No fixed point happens in
$D_8 = 14833$ orders. Exactly one fixed point needs a choice of the person, 8
ways, and a derangement of the other 7, $D_7 = 1854$ ways, giving
$8 \times 1854 = 14832$ orders. The following code computes both and checks
them by simulation:

```python
import numpy as np
from math import factorial

def derangements(n):
    return round(factorial(n) * sum((-1) ** j / factorial(j) for j in range(n + 1)))

n = 8
p0 = derangements(n) / factorial(n)
p1 = n * derangements(n - 1) / factorial(n)
print(round(p0, 4), round(p1, 4))  # 0.3679 0.3679

rng = np.random.default_rng(1)
fixed = [(rng.permutation(n) == np.arange(n)).sum() for _ in range(100_000)]
print(np.mean(np.array(fixed) == 0))  # close to 0.368
```

Both probabilities are about 0.368, essentially $1/e$. The organiser can expect
a redraw a little under two times in three, whatever the size of the office.

## Stepping up

There is no postgraduate tier for this chapter. Counting arguments return in
later chapters as tools rather than as a topic. The hypergeometric and
multinomial distributions in [The standard families](/book/09-the-standard-families)
are Vandermonde and the multinomial coefficient with probabilities attached.
Permutation tests in [Resampling and rank methods](/book/24-resampling-and-rank-methods) count rearrangements of the data. Stirling's
formula reappears inside the normal approximation to the binomial. For more combinatorics, [Transformations and generating functions](/book/10a-transformations-and-generating-functions)
turns counts into coefficients of power series, and Feller's first volume,
chapters II to IV, goes further.
