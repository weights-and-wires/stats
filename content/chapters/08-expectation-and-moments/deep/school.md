---
tier: school
minutes: 14
sources:
  - title: "NCERT Mathematics Part II, class 12, chapter 13 (Probability), sections on the mean and variance of a random variable"
    url: "https://ncert.nic.in/textbook/pdf/lemh207.pdf"
  - title: "MIT 18.05 Introduction to Probability and Statistics (Spring 2022), reading 4b: discrete random variables, expected value"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class04-prep-b_pdf/"
  - title: "MIT 18.05 Introduction to Probability and Statistics (Spring 2022), reading 5a: variance of discrete random variables"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class05-prep-a_pdf/"
  - title: "Blitzstein and Hwang, Introduction to Probability, chapter 4 (free online edition)"
    url: "http://probabilitybook.net"
---

## Why these formulas, and not others

The core tier gave the formulas for expectation and variance. This section
shows where each one comes from, so that you could rebuild them yourself.

### Why the weighted average is the right average

The core tier defined $\mathbb{E}[X] = \sum x_i\,p(x_i)$ and called it a
long-run average. It is worth seeing why that particular formula, and not
some other, is the long-run average.

Play the fair-stall game from the core tier $n$ times, where $n$ is large,
say 100,000. You expect to win on about $0.001 \times n = 100$ plays and to
lose on about $0.999 \times n = 99{,}900$ plays. Your total net result is
then about

$$100 \times 14{,}980 + 99{,}900 \times (-20) = 1{,}498{,}000 - 1{,}998{,}000 = -500{,}000$$

rupees. Divide by the number of plays and you get $-5$ rupees per play.
Look at what happened in the arithmetic. Each outcome was multiplied by
$n\,p(x_i)$, the number of times it turns up, then everything was divided
by $n$. The $n$ cancels, and what remains is $\sum x_i\,p(x_i)$. The
weights in the formula are the fractions of the time each outcome occurs.
That is the whole reason for the formula.

A second picture helps with symmetric distributions. Draw the probability
mass function as a bar chart on a thin rod, with bar heights as weights.
The expectation is the point where the rod balances, the centre of mass
of the bars. If the bar chart is symmetric about some value, the rod
balances there. That is why the fair die has $\mathbb{E}[X] = 3.5$, the
midpoint of 1 and 6, without any arithmetic. It is also why the sum of two
dice, with its symmetric triangle of probabilities from the previous
chapter, has expectation 7.

The balance picture explains a warning from the core tier. Moving one
small bar far to the right tips the balance a long way. In the lottery,
the winning bar has probability only 0.001, but it sits 15,000 rupees from
the rest, and it drags the expectation from $-20$ up to $-5$. The mean is
sensitive to rare, extreme outcomes in a way the most likely value is not.

### Where the variance shortcut comes from

The core tier gave two formulas for variance and said they agree. Here is
the algebra, using only sums, so you can see each step. Write
$\mu = \mathbb{E}[X]$ and expand the square inside the definition:

$$\operatorname{Var}(X) = \sum_i (x_i - \mu)^2 p(x_i) = \sum_i x_i^2 p(x_i) - 2\mu \sum_i x_i p(x_i) + \mu^2 \sum_i p(x_i)$$

The three sums are, in order, $\mathbb{E}[X^2]$, then $\mu$, then 1. So

$$\operatorname{Var}(X) = \mathbb{E}[X^2] - 2\mu \cdot \mu + \mu^2 = \mathbb{E}[X^2] - \mu^2$$

Two facts come out of this for free. Variance is a sum of squares times
probabilities, so it is never negative, and therefore
$\mathbb{E}[X^2] \ge (\mathbb{E}[X])^2$ always. And variance is zero only
when every outcome with positive probability equals $\mu$, that is, when
$X$ is not random at all.

The scaling rule has an equally short reason. If $Y = aX + b$, then
$\mathbb{E}[Y] = a\mu + b$, so each deviation is
$Y - \mathbb{E}[Y] = a(X - \mu)$. The $b$ has cancelled. Squaring gives
$a^2 (X - \mu)^2$, and averaging gives $a^2\operatorname{Var}(X)$.

Why square the deviations at all, rather than average their sizes? Both
are reasonable measures of spread, and the average absolute deviation
$\mathbb{E}|X - \mu|$ is used in practice. Squaring wins as a default for
two reasons you can check. The shortcut formula works for squares and has
no equivalent for absolute values. And, as
[Several variables at once](/book/10-several-variables-at-once) shows,
variances of independent quantities add, which absolute deviations do
not. That second fact is what makes the insurance example that follows
work.

## A second worked example: pricing phone insurance

A company sells a one-year insurance plan for a phone at ₹600. From past
records, in a year 90 per cent of phones need nothing, 7 per cent need a
screen repair costing the company ₹3,000, and 3 per cent are lost or
destroyed and cost ₹12,000 to replace. Let $X$ be the company's payout on
one policy.

**Step 1: the expected payout.**

$$\mathbb{E}[X] = 0 \times 0.90 + 3{,}000 \times 0.07 + 12{,}000 \times 0.03 = 0 + 210 + 360 = 570$$

The company expects to pay ₹570 per policy and charges ₹600, so its
expected profit is ₹30 per policy.

**Step 2: the spread.** First the average squared payout:

$$\mathbb{E}[X^2] = 3{,}000^2 \times 0.07 + 12{,}000^2 \times 0.03 = 630{,}000 + 4{,}320{,}000 = 4{,}950{,}000$$

Then the variance and standard deviation:

$$\operatorname{Var}(X) = 4{,}950{,}000 - 570^2 = 4{,}950{,}000 - 324{,}900 = 4{,}625{,}100, \qquad \operatorname{SD}(X) \approx 2{,}151$$

**Step 3: read the numbers.** On a single policy, the company's result
swings by about ₹2,151 around an expected profit of only ₹30. Selling one
policy is a gamble. Selling many is a business, and the reason is a fact
proved in [Sampling distributions](/book/11-sampling-distributions): for
$n$ independent policies, the standard deviation of the average payout is
$\operatorname{SD}(X)/\sqrt{n}$. With 10,000 policies, that is
$2{,}151/100 \approx 21.5$ rupees. The ₹30 margin is then about 1.4
standard deviations of the average payout, which is why insurers want
large pools and why they add a further safety margin to the premium.

## A third worked example: expectation without the distribution

Linearity is more powerful than the core tier's $\mathbb{E}[aX + b]$
suggests. It also holds for sums: for any two random variables,
$\mathbb{E}[X + Y] = \mathbb{E}[X] + \mathbb{E}[Y]$, whether or not they
are independent. The undergraduate tier's deeper sections prove it. Here is what it
buys.

**Warm-up: heads in three tosses.** Let $X$ be the number of heads in three
tosses of a fair coin. The long way lists the distribution, with
probabilities $1/8, 3/8, 3/8, 1/8$ for 0, 1, 2, and 3 heads, and computes

$$\mathbb{E}[X] = \frac{0 + 3 + 6 + 3}{8} = 1.5, \qquad \mathbb{E}[X^2] = \frac{0 + 3 + 12 + 9}{8} = 3, \qquad \operatorname{Var}(X) = 3 - 1.5^2 = 0.75$$

The short way writes $X = I_1 + I_2 + I_3$, where $I_k$ is 1 if toss $k$ is
heads and 0 if not. Each $I_k$ has expectation
$1 \times \tfrac12 + 0 \times \tfrac12 = \tfrac12$, so
$\mathbb{E}[X] = 3 \times \tfrac12 = 1.5$ with no table at all. The same
argument gives the binomial mean $np$ in one line.

**The real payoff: the hat problem.** Ten students each write their name
on a slip and put it in a hat. The slips are shuffled, and each student
draws one at random. What is the expected number of students who draw
their own name?

The distribution of that number is hard to work out. Linearity makes the
question easy. Let $I_k = 1$ if student $k$ draws their own slip. By
symmetry, student $k$ is equally likely to draw any of the ten slips, so
$P(I_k = 1) = 1/10$ and $\mathbb{E}[I_k] = 1/10$. The number of matches is
$I_1 + \cdots + I_{10}$, so its expectation is
$10 \times \tfrac{1}{10} = 1$.

The indicators here are not independent. If the first nine students all
draw their own names, the tenth must too. Linearity does not care. The
answer is also 1 for a class of 100 or of 1,000, because the number of
students and the chance for each one cancel exactly. On average, one
student gets their own name, however large the class.

## Try it yourself

Work these before reading the answers that follow them.

1. $X$ takes the values 1, 2, and 3 with probabilities 0.2, 0.5, and 0.3.
   Find $\mathbb{E}[X]$, $\operatorname{Var}(X)$, and $\operatorname{SD}(X)$.
2. For the same $X$, let $Y = 5X - 2$. Find $\mathbb{E}[Y]$ and
   $\operatorname{SD}(Y)$ without listing the values of $Y$.
3. A game costs ₹15. You roll a fair die and win, in rupees, the square of
   the number shown. Is the game in your favour?

**Answers.**

1. $\mathbb{E}[X] = 0.2 + 1.0 + 0.9 = 2.1$. Next,
   $\mathbb{E}[X^2] = 0.2 + 2.0 + 2.7 = 4.9$, so
   $\operatorname{Var}(X) = 4.9 - 2.1^2 = 4.9 - 4.41 = 0.49$ and
   $\operatorname{SD}(X) = 0.7$.
2. $\mathbb{E}[Y] = 5 \times 2.1 - 2 = 8.5$. The shift $-2$ does not
   affect spread, and the scale 5 multiplies the standard deviation by 5,
   so $\operatorname{SD}(Y) = 3.5$.
3. The expected prize is
   $\mathbb{E}[X^2] = (1 + 4 + 9 + 16 + 25 + 36)/6 = 91/6 \approx 15.17$
   rupees. That is 17 paise more than the fee, so the game is very slightly
   in your favour. A common slip is to compute $(\mathbb{E}[X])^2 = 3.5^2 =
   12.25$ instead, which wrongly makes the game look bad.

## Classic confusions, taken apart

The core tier's list of mistakes was about arithmetic. The confusions in
this list are about what expectation is, and each one leads students to
wrong answers that look reasonable.

- **$\mathbb{E}[g(X)]$ is not $g(\mathbb{E}[X])$.** Try it yourself, part
  3, shows this for squares: 15.17 against 12.25. It fails for reciprocals
  too. If $X$ is 1 or 3 with equal chance, then $\mathbb{E}[X] = 2$ and
  $1/\mathbb{E}[X] = 0.5$, but $\mathbb{E}[1/X] = (1 + 1/3)/2 \approx 0.67$.
  Only for $g(x) = ax + b$ can you move $g$ outside the expectation.
- **The mean, the median, and the most likely value are different
  questions.** For the lottery ticket, the most likely net result is $-20$,
  the median is $-20$, and the mean is $-5$. A distribution with a long
  right tail has its mean pulled above its median.
- **Standard deviations do not add.** For two independent quantities, the
  variances add, so the standard deviation of the sum is
  $\sqrt{\sigma_1^2 + \sigma_2^2}$, which is less than
  $\sigma_1 + \sigma_2$. Two independent dice each have standard deviation
  about 1.71, and their sum has standard deviation about 2.42, not 3.42.
- **A positive expectation is not a safe bet.** A game with a tiny
  positive expectation and an enormous standard deviation can still ruin a
  player with limited money long before the long run arrives.

## Where this shows up: negative marking in entrance examinations

Many entrance examinations give $+4$ marks for a correct answer to a
four-option multiple-choice question and $-1$ for a wrong one. Should you
guess when you have no idea? Let $X$ be the marks from a blind guess.

$$\mathbb{E}[X] = 4 \times \frac14 + (-1) \times \frac34 = 1 - 0.75 = 0.25$$

Blind guessing gains a quarter of a mark on average under this scheme. If
you can rule out one option and guess among the other three, the
expectation rises to $4 \times \tfrac13 - 1 \times \tfrac23 = \tfrac23$.

A scheme designer who wants blind guessing to be worth exactly zero on
average needs a penalty $c$ with $4 \times \tfrac14 - c \times \tfrac34 = 0$,
so $c = 4/3$. In general, with $k$ options and reward $r$, the fair penalty
is $r/(k - 1)$. A penalty of $-1$ is lighter than that, so the scheme
tolerates guessing. The expectation is only half the story, though. The
guess still loses a mark three times out of four, and across a paper the
variance of your total grows with every blind guess. A student who needs a
safe score and one who needs a high score can rationally make different
choices from the same expectation, which is exactly the distinction
between mean and spread this chapter draws.

## Further reading

- [NCERT Mathematics Part II, class 12, chapter 13](https://ncert.nic.in/textbook/pdf/lemh207.pdf).
  The sections on the mean and variance of a random variable, with
  board-style exercises for practice.
- [MIT 18.05, reading 4b: expected value](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class04-prep-b_pdf/).
  A short reading on expectation as a weighted average and on linearity,
  with worked examples.
- [MIT 18.05, reading 5a: variance of discrete random variables](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class05-prep-a_pdf/).
  Variance, standard deviation, and their properties, at the level of this
  tier.
- [Blitzstein and Hwang, *Introduction to Probability*](http://probabilitybook.net).
  Chapter 4 of this free book is a masterclass in indicator arguments like
  the hat problem, for a student who wants to go further.
