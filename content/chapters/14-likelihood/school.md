---
tier: school
minutes: 13
sources:
  - "12.pdf ch. 8"
  - "Weiss ch. 8"
questions:
  - q: "You flip a coin 20 times and get 14 heads. What is the maximum likelihood estimate of the coin's probability of heads?"
    a: "The maximum likelihood estimate of a proportion is $\\hat p = x/n$, where $x$ is the number of successes and $n$ is the number of trials. Here $x = 14$ and $n = 20$, so $\\hat p = 14/20 = 0.7$. This is the value of $p$ under which getting 14 heads out of 20 flips was the most probable outcome, among every value of $p$ you could name."
  - q: "Why do you maximise the log-likelihood instead of the likelihood itself?"
    a: "The logarithm is an increasing function, so it never changes which parameter value gives the largest result — the peak stays in the same place. What changes is the arithmetic: a logarithm turns the product of many probabilities into a sum, and a sum is far easier to differentiate and solve than a product, especially once you have many observations multiplied together."
  - q: "A clinic records the number of patients arriving each hour for five hours: 3, 5, 4, 6, 2. Assuming a Poisson model for hourly arrivals, what is the maximum likelihood estimate of the average arrival rate $\\lambda$?"
    a: "The maximum likelihood estimate of a Poisson mean is $\\hat\\lambda = \\bar x$, the average of the observed counts. The five counts sum to 20, so $\\bar x = 20/5 = 4$. The estimate is $\\hat\\lambda = 4$ patients per hour."
  - q: "Two different sequences of 10 coin flips both contain exactly 6 heads, but the heads land in a different order in each. Do the two sequences give different maximum likelihood estimates of $p$?"
    a: "No. The likelihood of any specific sequence with $x$ heads out of $n$ flips is $p^x(1-p)^{n-x}$, which depends only on the counts $x$ and $n$, not on the order in which the heads and tails appeared. Both sequences have $x = 6$ and $n = 10$, so both give $\\hat p = 6/10 = 0.6$."
  - q: "Why is it wrong to read the likelihood $L(p)$ as the probability that $p$ equals some particular value?"
    a: "The likelihood is a function of the candidate parameter $p$, computed with the data you already observed held fixed, and it does not need to add up to 1 as $p$ ranges over its possible values, the way a genuine probability distribution over $p$ would. It tells you how the fixed data compares in probability under different values of $p$, which ranks candidates rather than stating how probable each one is."
---

Suppose you find a coin on the street and suspect it is not perfectly fair.
You flip it 10 times and count 7 heads. You want a single best guess for $p$,
the coin's true probability of landing heads, and a rule for choosing that
guess that would work for any coin and any sequence of flips. This chapter
gives you that rule: pick the value of $p$ under which the flips you actually
saw were the most probable outcome.

## The idea

Write down every candidate value of $p$ you are willing to consider, say every
multiple of 0.1 from 0.3 to 0.9. For a specific candidate, ask how probable
your particular sequence of flips would have been under that value. Each flip
is independent, so the probability of any exact sequence with 7 heads and 3
tails, in whatever order you saw them, is $p^7(1-p)^3$.

| Candidate $p$ | Probability of your sequence, $p^7(1-p)^3$ |
|---|---|
| 0.3 | 0.000075 |
| 0.4 | 0.000354 |
| 0.5 | 0.000977 |
| 0.6 | 0.001792 |
| 0.7 | 0.002224 |
| 0.8 | 0.001678 |
| 0.9 | 0.000478 |

The table finds the answer without any calculus: among the candidates you
tried, $p = 0.7$ made your 7-heads-in-10 outcome the most probable, and it is
no coincidence that 0.7 is also the proportion of heads you observed.

### Finding the peak without a table

Tabulating candidates works for one example, but you want a rule for any $n$
and any count of heads $x$. Write the probability of a specific sequence with
$x$ heads out of $n$ flips as a function of $p$:

$$L(p) = p^x (1-p)^{n-x}$$

This is the **likelihood**. It looks like the binomial probability formula
with the counting factor $\binom{n}{x}$ left off, which is fine: that factor
does not involve $p$, so it never changes which $p$ makes $L(p)$ biggest.

To find the peak, differentiate with respect to $p$ and set the result to
zero, the way you would for any function. It helps to take the logarithm of
$L(p)$ first, for a reason the next section explains.

$$\ell(p) = \ln L(p) = x \ln p + (n - x)\ln(1 - p)$$

$$\ell'(p) = \frac{x}{p} - \frac{n - x}{1 - p}$$

Setting $\ell'(p) = 0$ and solving:

$$\frac{x}{p} = \frac{n-x}{1-p} \implies x(1-p) = (n-x)p \implies x = np \implies \hat p = \frac{x}{n}$$

For your coin, $\hat p = 7/10 = 0.7$, matching the table.

### Why maximise the logarithm instead

Taking the logarithm before differentiating is a shortcut, not a different
method. The logarithm is an increasing function, so whichever $p$ makes $L(p)$
biggest also makes $\ln L(p)$ biggest — the peak does not move. What changes is
the arithmetic: a logarithm turns the product $p^x(1-p)^{n-x}$ into a sum, and
a sum is far easier to differentiate than a product, especially once a sample
has hundreds of observations multiplied together.

### The same idea for counts, not only yes-or-no

The identical question — which parameter value makes the data most probable —
works for any distribution, not only coin flips. Suppose you count how many
customers arrive at a shop each hour, and you model that count with a Poisson
distribution with unknown mean $\lambda$. Running through the same steps,
writing the likelihood for $n$ hourly counts, taking logarithms, differentiating,
and solving, gives

$$\hat\lambda = \bar x$$

the average of the counts you observed. A different distribution gives the
same rule.

## The formulas you need

The likelihood for a binomial-type sample, where $x$ counts how many of your
$n$ independent trials came out a success and $p$ is the candidate probability
of success on each trial:

$$L(p) = p^x(1-p)^{n-x}$$

The log-likelihood, the natural logarithm of $L(p)$, used because it turns a
product into a sum:

$$\ell(p) = x\ln p + (n-x)\ln(1-p)$$

The maximum likelihood estimate of a proportion, with $x$ and $n$ as above:

$$\hat p = \frac{x}{n}$$

The maximum likelihood estimate of a Poisson mean, where $x_1,\dots,x_n$ are
the counts you observed and $\bar x$ is their average:

$$\hat\lambda = \bar x$$

## A worked example

A factory tests 40 items from a production run and finds 6 defective. The
manager wants the maximum likelihood estimate of $p$, the probability that any
one item is defective.

**Step 1.** Identify $n$ and $x$: $n = 40$ items tested, $x = 6$ defective.

**Step 2.** Apply the formula.

$$\hat p = \frac{6}{40} = 0.15$$

**Step 3.** Check that this beats its neighbours, the way the coin table did.
The log-likelihood at $p = 0.15$ is
$\ell(0.15) = 6\ln(0.15) + 34\ln(0.85) \approx -16.91$. At $p = 0.10$ it is
$\approx -17.40$, and at $p = 0.20$ it is $\approx -17.24$. Both neighbours
give a smaller log-likelihood, confirming $p = 0.15$ sits at the peak.

**Step 4.** State the answer. The maximum likelihood estimate of the defect
rate is 15%, meaning that among all the values the manager was willing to
consider, $p = 0.15$ made the six defective items out of forty the least
surprising outcome.

## Common mistakes

- **Treating the likelihood as a probability distribution over $p$.** The
  table above ranks candidates; it does not add up to 1 across them, and it
  should not be read as a probability that $p$ takes any particular value.
- **Forgetting that only the counts matter.** Two sequences with the same $x$
  and $n$ give the same estimate, whatever order the successes appeared in.
- **Reporting $x$ instead of $x/n$.** Dropping the division by $n$ gives a
  number that is not even a valid probability once $x$ exceeds 1.
- **Applying the formula when the trials are not independent, or the true
  probability is changing.** The formulas above assume every trial has the
  same $p$ and no trial tells you anything about another. A machine that wears
  out during the 40 tests breaks that assumption, and $\hat p = x/n$ then
  estimates an average of a moving target rather than a single value.
- **Rounding intermediate numbers too early.** Rounding $\hat p$ before using
  it in a further calculation, rather than carrying the exact fraction, can
  shift a later answer more than the rounding looks like it should.

## Stepping up

This tier found the maximum likelihood estimate by tabulating candidates or by
a short calculus argument, for cases where a single formula like
$\hat p = x/n$ falls out cleanly. The undergraduate tier treats the likelihood
as a genuine function of the parameter, with the data held fixed, and derives
estimates for models — the normal distribution with two unknowns, the
exponential, and a uniform distribution where ordinary calculus fails and the
maximum sits at the edge — where no tidy formula announces itself. It also
introduces the sharpness of the peak, called Fisher information, which
measures how confidently the estimate can be trusted.
