---
tier: school
minutes: 13
sources:
  - "12.pdf ch. 4"
  - "Weiss ch. 5"
questions:
  - q: "In the lottery example, the average net result per ticket works out to a loss of ₹5, yet no single ticket ever loses exactly ₹5. What does the ₹5 figure mean, then?"
    a: "It is not a value any one ticket produces. It is the weighted average of the two outcomes a ticket can produce, ₹14,980 with probability 0.001 and minus ₹20 with probability 0.999, weighted by those probabilities. Buy thousands of tickets and your total result divided by the number of tickets settles near minus ₹5 each, even though every individual ticket landed on one of the two actual outcomes, never on the average itself."
  - q: "A stall charges ₹10 to play and pays ₹100 with probability 0.05 and nothing otherwise. Is this a fair game?"
    a: "No. The expected payout is 0.05 × 100 + 0.95 × 0 = ₹5, which is below the ₹10 fee. On average a player loses ₹5 per play. A fair game needs the expected payout to equal the fee, so the stall keeps ₹5 per play on average, whatever any single player experiences."
  - q: "Game A always pays exactly ₹0. Game B pays plus ₹1,000 or minus ₹1,000 with equal probability. Both have an expected winnings of ₹0. Are the two games the same?"
    a: "No, and expectation alone cannot tell them apart. Game A has variance 0, since it never deviates from its mean. Game B has variance (1000)² × 0.5 + (−1000)² × 0.5 = 1,000,000, giving a standard deviation of ₹1,000. Two games can share a mean and differ completely in how far a single play can swing from it, which is exactly what variance measures and expectation does not."
  - q: "Why does doubling every outcome of a random variable multiply its variance by four rather than by two?"
    a: "Var(aX) = a²Var(X). Doubling every outcome doubles every deviation from the mean, and variance is built from the square of each deviation, so a deviation twice as large contributes four times the squared deviation. The scaling factor gets squared because variance is a squared quantity, which is also why standard deviation, its square root, only doubles."
---

A stall at a school fair charges ₹20 to play a game: pick a card from a
shuffled deck of 1,000, and one of them is marked as the winner of a ₹15,000
prize. Ninety-nine per cent of the students walk past without a second
thought, and one per cent hand over their pocket money because "somebody has
to win it, and it might as well be me." This chapter gives you a way to
decide, before you play, whether the game is worth playing.

## The idea

Every random outcome that pays out a number, whether it is a dice roll, an
exam score, or a lottery ticket, has a value it settles towards if you could
watch it happen over and over. That settling value is the **expectation** of
the random variable, written $\mathbb{E}[X]$.

Suppose $X$ can take the values $x_1, x_2, \dots, x_k$, each with probability
$p(x_1), p(x_2), \dots, p(x_k)$. The expectation weights each possible value
by how often it happens:

$$\mathbb{E}[X] = \sum_{i=1}^{k} x_i \, p(x_i)$$

This is an average, but not the plain kind you get by adding numbers and
dividing by how many there are. It is a weighted average, where outcomes that
happen more often pull the total towards themselves. Roll a fair six-sided
die and every face carries weight $1/6$, so
$\mathbb{E}[X] = (1+2+3+4+5+6)/6 = 3.5$. No roll of the die ever shows $3.5$.
The expectation is not a value the die produces on any single roll; it is the
value the average of many rolls converges towards.

You can also ask for the expectation of something computed from $X$, such as
its square, or the payout of a game that depends on $X$. If $g$ is that
function, weight $g(x_i)$ the same way:

$$\mathbb{E}[g(X)] = \sum_{i=1}^{k} g(x_i)\, p(x_i)$$

This is how you turn a game's rules directly into an expected payout, without
first working out the distribution of the payout itself.

Expectation obeys one rule that makes it easy to work with. Shifting every
outcome by a constant $b$, or scaling every outcome by a constant $a$, moves
the expectation the same way:

$$\mathbb{E}[aX + b] = a\,\mathbb{E}[X] + b$$

Add a bonus of ₹5 to every prize in a game and the expected prize rises by
exactly ₹5. Double every prize and the expected prize doubles. This property
is called **linearity**, and it holds whatever the shape of the distribution
of $X$.

### Why the average is not the whole story

Two games can share the same expected winnings and feel completely
different to play. A game that always pays exactly the expected amount is
predictable. A game that pays wildly more or less than its average, with the
swings cancelling out only over many plays, is a gamble. You need a second
number to tell them apart: one that measures how far a typical outcome sits
from the expectation.

Take the deviation of $X$ from its expectation, $X - \mathbb{E}[X]$, and
square it before averaging. Squaring stops positive and negative deviations
from cancelling each other and, unlike averaging the absolute deviation,
gives a quantity that is easy to build formulas from. The result is the
**variance**:

$$\operatorname{Var}(X) = \mathbb{E}\!\left[(X - \mathbb{E}[X])^2\right]$$

Expanding the square and using linearity gives an equivalent formula that is
usually faster to compute by hand:

$$\operatorname{Var}(X) = \mathbb{E}[X^2] - \left(\mathbb{E}[X]\right)^2$$

Variance is measured in squared units, which makes it awkward to interpret
directly. A prize measured in rupees produces a variance measured in rupees
squared. Taking the square root brings the units back to rupees, and that
square root is the **standard deviation**, written $\sigma$ or $\operatorname{SD}(X)$.

Shifting a random variable by a constant does not change how spread out it
is, but scaling it does, and the effect on variance is sharper than the
effect on the mean:

$$\operatorname{Var}(aX + b) = a^2 \operatorname{Var}(X)$$

The constant $b$ vanishes entirely, since shifting every outcome by the same
amount leaves every deviation from the mean unchanged. The constant $a$ gets
squared, because variance is already a squared quantity.

## The formulas you need

Write $X$ for a random variable taking values $x_1,\dots,x_k$ with
probabilities $p(x_1),\dots,p(x_k)$.

Expectation, the probability-weighted average outcome:

$$\mathbb{E}[X] = \sum_{i=1}^{k} x_i\, p(x_i)$$

Expectation of a function $g$ of the random variable:

$$\mathbb{E}[g(X)] = \sum_{i=1}^{k} g(x_i)\, p(x_i)$$

Linearity, for constants $a$ and $b$:

$$\mathbb{E}[aX + b] = a\,\mathbb{E}[X] + b$$

Variance, the average squared deviation from the mean:

$$\operatorname{Var}(X) = \mathbb{E}[X^2] - \left(\mathbb{E}[X]\right)^2$$

Standard deviation, variance brought back to the original units:

$$\operatorname{SD}(X) = \sqrt{\operatorname{Var}(X)}$$

Variance under scaling and shifting, for constants $a$ and $b$:

$$\operatorname{Var}(aX + b) = a^2\operatorname{Var}(X)$$

## A worked example

Return to the fair-stall game. A ticket costs ₹20. One ticket in 1,000 wins
₹15,000; the other 999 win nothing. Let $X$ be the net result of playing:
your winnings minus the ₹20 you paid.

**Step 1.** List the outcomes of $X$ and their probabilities. Winning nets
$15{,}000 - 20 = 14{,}980$ rupees, with probability $0.001$. Losing nets
$0 - 20 = -20$ rupees, with probability $0.999$.

**Step 2.** Compute $\mathbb{E}[X]$.

$$\mathbb{E}[X] = (14{,}980)(0.001) + (-20)(0.999) = 14.98 - 19.98 = -5$$

**Step 3.** Compute $\mathbb{E}[X^2]$, needed for the variance.

$$\mathbb{E}[X^2] = (14{,}980)^2(0.001) + (-20)^2(0.999) = 224{,}400.4 + 399.6 = 224{,}800$$

**Step 4.** Compute the variance and standard deviation.

$$\operatorname{Var}(X) = 224{,}800 - (-5)^2 = 224{,}775, \qquad \operatorname{SD}(X) = \sqrt{224{,}775} \approx 474$$

**Step 5.** Read what the two numbers mean. The expectation says that
somebody who buys many tickets loses about ₹5 per ticket on average. The
standard deviation, at about ₹474, says that any single ticket's result
swings enormously around that average, since a ticket either loses a small,
fixed ₹20 or wins a huge ₹14,980. A small negative average is hiding a large
amount of drama in individual outcomes, and the standard deviation is the
number that says so.

## Common mistakes

- **Treating the expectation as the most likely outcome.** In the example
  above, the expectation is minus ₹5, a value $X$ can never actually take.
  $X$ only ever equals ₹14,980 or minus ₹20.
- **Averaging outcomes without their probabilities.** Adding $14{,}980$ and
  $-20$ and dividing by two ignores that losing is 999 times more likely
  than winning, and gives a wildly wrong answer.
- **Calling a game fair because the top prize sounds large.** A prize of
  ₹15,000 feels generous next to a ₹20 ticket, but the prize is fair only if
  the expected payout equals the ticket price, which here it does not.
- **Computing variance as $(\mathbb{E}[X])^2 - \mathbb{E}[X^2]$**, the two
  terms in the wrong order. Variance cannot be negative, so a negative
  result is a signal the subtraction ran backwards.
- **Forgetting that variance is in squared units.** Reporting "the variance
  is ₹224,775" mixes units; the variance is in rupees squared, and only the
  standard deviation, ₹474, is back in rupees.

## Stepping up

This tier defined expectation only for a random variable with a short,
countable list of outcomes. The undergraduate tier extends the same idea to
random variables that can take any value on a continuum, where the sum
becomes an integral, and states the exact condition, $\mathbb{E}|X| < \infty$,
under which an expectation is guaranteed to exist at all. It also introduces
a single object, the moment generating function, that produces every moment
you might want, and a set of inequalities, Markov's and Chebyshev's among
them, that bound how far a random variable can stray from its mean using only
the mean and variance, with no need to know the rest of the distribution.
