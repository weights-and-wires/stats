---
tier: school
minutes: 12
sources:
  - "12.pdf ch. 4"
  - "Weiss ch. 5"
questions:
  - q: "You roll two fair dice and let X be their sum. Why is P(X = 7) bigger than P(X = 2), when both are just one value out of eleven possible sums?"
    a: "There is only one way to make 2 (a one and a one), but there are six ways to make 7 (one and six, two and five, three and four, and each reversed). Out of the 36 equally likely pairs of faces, P(X = 2) = 1/36 and P(X = 7) = 6/36 = 1/6. The sums themselves are not equally likely, even though the underlying dice rolls are, because more pairs of faces add up to 7 than add up to 2."
  - q: "A discrete random variable Y takes the values 1, 2, 3, and 4 with probabilities 0.1, 0.3, 0.3, and an unknown value. What must that last probability be, and why?"
    a: "It must be 0.3. A probability mass function has to assign a probability of zero or more to every value, and those probabilities have to add up to exactly 1 across every value the variable can take. Since 0.1 + 0.3 + 0.3 = 0.7, the remaining value must supply the other 0.3 for the total to reach 1."
  - q: "For a continuous random variable measuring a randomly chosen person's exact height, why is P(height = 170 cm exactly) equal to 0, even though plenty of people are close to 170 cm?"
    a: "A continuous random variable's probability lives in the area under its density curve, and a single exact height is a line with no width, so the area above it is zero. This does not say nobody is near 170 cm. It says the chance of hitting that one infinitely precise value, out of the uncountably many heights near it, is zero, while the chance of falling in a band such as 169.5 cm to 170.5 cm is a perfectly ordinary positive number."
  - q: "Using the sum-of-two-dice table, what is P(X ≤ 4), and what is the cumulative distribution function doing when you compute it?"
    a: "P(X ≤ 4) = P(X = 2) + P(X = 3) + P(X = 4) = (1 + 2 + 3)/36 = 6/36 = 1/6. The cumulative distribution function F(x) is a running total: it adds up every probability mass at or below x, so F(4) answers 'what is the chance of 4 or under' in a single number, rather than making you add up the individual probabilities by hand every time."
---

Sit down to play a board game that uses two dice, and before your turn you
want to know your chances. Not the chance of any particular pair of numbers
turning up, but the chance that your total is high enough to reach the good
square, or low enough to avoid the snake. Every total from 2 to 12 is
possible, but they are not all equally likely, and knowing exactly how likely
each one is turns a guess into a plan.

## The idea

The sum of two dice is a rule, not a die. Before you roll, you do not know
what the sum will be, but you know every value it might take and, if you work
it out, exactly how likely each one is. A quantity like this, whose value is
uncertain before you look but whose behaviour follows a fixed pattern, is
called a **random variable**. Write it as a capital letter, $X$, and write the
values it might take, in lower case, as $x$.

### Discrete random variables and the probability mass function

The sum of two dice can only be a whole number from 2 to 12. You can list
every value it might take, so $X$ is a **discrete random variable**. The
**probability mass function**, written $p(x)$, gives the probability that $X$
lands on exactly the value $x$: $p(x) = P(X = x)$.

Two facts are true of every probability mass function, and they are not
extra assumptions, they follow from what a probability is. No probability can
be negative, so $p(x) \ge 0$ for every value $x$. Every roll produces some
value, so adding up $p(x)$ across every possible value must give exactly 1.

### The cumulative distribution function

Often you want the chance of landing at or below some value, not exactly on
it, such as "what is the chance my total is 4 or less." The **cumulative
distribution function**, written $F(x)$, answers this in one step:
$F(x) = P(X \le x)$. It is a running total of the probability mass function,
adding up every $p(t)$ for values $t$ at or below $x$.

Picture $F$ as a staircase. It starts at 0 for values below the smallest
possible sum, climbs by a jump of size $p(x)$ every time you pass a value $X$
can take, and reaches 1 once you are past the largest possible sum. Between
jumps, the staircase is flat: no new probability arrives, because the dice
cannot land on a total that is not a whole number.

```demo
{ "id": "distribution-explorer", "caption": "Switch between a discrete and a continuous family and watch probability change from bars you count to area you have to measure." }
```

### Continuous random variables and the density

Not every random variable can be listed. The exact weight of a bag of rice
picked off a shelf, or the exact number of seconds you wait for a bus, can
take any value in a stretch of the number line, rather than a fixed set of
whole numbers. A random variable like this is **continuous**, and it needs a
different tool, because there is no way to list "every value" between two
numbers, and asking for the probability of one exact value gives an answer of
zero no matter what that value is: a single point has no width, so it
carries no area.

What a continuous random variable has instead of a probability mass function
is a **density**, written $f(x)$. The density is not itself a probability.
It is a curve, and the probability of $X$ falling between two numbers $a$ and
$b$ is the area under that curve between $a$ and $b$. The whole curve, taken
over every possible value, encloses an area of exactly 1, which plays the
same role for a density that "the probabilities add up to 1" plays for a
probability mass function.

The cumulative distribution function still makes sense here. $F(x)$ is still
"the probability of landing at or below $x$", and for a continuous random
variable it is the area under the density curve from the far left up to $x$.
Unlike the dice staircase, this $F$ rises smoothly, with no jumps, because
no single point carries any probability of its own to jump by.

## The formulas you need

The two conditions a probability mass function satisfies, for a discrete
random variable taking values $x_1, x_2, \dots$:

$$p(x) \ge 0 \quad \text{for every } x, \qquad \sum_{x} p(x) = 1$$

The cumulative distribution function, built from the probability mass
function, where $p(t)$ is $X$'s probability mass function value:

$$F(x) = P(X \le x) = \sum_{t \le x} p(t)$$

The two conditions a density satisfies, for a continuous random variable:

$$f(x) \ge 0 \quad \text{for every } x, \qquad \int_{-\infty}^{\infty} f(x)\,dx = 1$$

The probability that a continuous random variable falls in an interval,
where $a$ and $b$ are the interval's endpoints:

$$P(a \le X \le b) = \int_{a}^{b} f(x)\,dx$$

## A worked example

Roll two fair dice and let $X$ be their sum. There are 36 equally likely pairs
of faces, so you can build $X$'s probability mass function by counting, for
each possible sum, how many of the 36 pairs produce it.

**Step 1.** Count the pairs for each sum. A sum of 2 comes from only
(1, 1), so there is 1 way. A sum of 7 comes from (1, 6), (2, 5), (3, 4), and
each of those reversed, so there are 6 ways. Counting every sum this way gives
1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1 ways for the sums 2 through 12.

**Step 2.** Turn counts into probabilities. Divide each count by 36:

$$p(2) = \frac{1}{36}, \quad p(3) = \frac{2}{36}, \quad p(4) = \frac{3}{36}, \quad p(7) = \frac{6}{36} = \frac{1}{6}, \quad \dots$$

**Step 3.** Build the cumulative distribution function by running totals.

$$F(4) = p(2) + p(3) + p(4) = \frac{1 + 2 + 3}{36} = \frac{6}{36} = \frac{1}{6}$$

**Step 4.** Read what the answer means. There is a 1 in 6 chance that a roll
of two dice totals 4 or less. That happens to be the same chance as landing
exactly on 7, a coincidence of this particular pair of dice, not a rule that
holds for every random variable.

## Common mistakes

- **Assuming every sum is equally likely.** There are 11 possible sums, from 2
  to 12, but treating each as a 1-in-11 chance ignores that more pairs of
  faces produce a 7 than a 2. Count the ways, do not count the values.
- **Forgetting a value when checking that probabilities add to 1.** If you
  leave out $X = 12$ from your table, your probabilities will fall short of 1
  and every later calculation inherits the mistake.
- **Reading a density value as a probability.** A density $f(x)$ can be
  greater than 1; only the area under it, over some range, is a probability.
  A tall, narrow bump is perfectly valid.
- **Mixing up $P(X = x)$ and $P(X \le x)$.** The first is a single bar's
  height on the probability mass function. The second is the running total up
  to and including that bar, read off the cumulative distribution function.
- **Treating "probability zero" as "impossible" for a continuous variable.**
  $P(X = 170) = 0$ for a person's exact height does not mean nobody is 170 cm
  tall. It means a single infinitely precise value carries no area.

## Stepping up

This tier gave you the two conditions a probability mass function or a
density satisfies, and asserted them rather than showing where they come
from or what happens to a measurement that is discrete in part and continuous
in part, such as daily rainfall, which is exactly 0 on a dry day and can take
any positive value otherwise. The
undergraduate tier answers both. It defines a random variable formally as a
function on the outcomes of an experiment, states the exact properties a
cumulative distribution function must have, and shows how to recover a
probability mass function or a density from it, which is what lets you build
a single object that mixes jumps and smooth growth in one distribution.
