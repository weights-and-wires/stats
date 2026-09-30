---
tier: school
minutes: 15
sources:
  - title: "NCERT Mathematics Part II, class 12, chapter 13 (Probability), section on random variables and their distributions"
    url: "https://ncert.nic.in/textbook/pdf/lemh207.pdf"
  - title: "MIT 18.05 Introduction to Probability and Statistics (Spring 2022), reading 4a: discrete random variables"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class04-prep-a_pdf/"
  - title: "MIT 18.05 Introduction to Probability and Statistics (Spring 2022), reading 5b: continuous random variables"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class05-prep-b_pdf/"
  - title: "Blitzstein and Hwang, Introduction to Probability, chapters 3 and 5 (free online edition)"
    url: "http://probabilitybook.net"
---

## One experiment, many random variables

The core tier used a single random variable, the sum of two dice. The same
roll supports as many random variables as you care to define, and seeing
several side by side is the fastest way to understand what the phrase means.
Roll a red die and a blue die. The outcome is the pair of faces. Each of the
following is a rule that turns that pair into one number:

- $X$ is the sum of the two faces.
- $Y$ is the larger of the two faces.
- $Z$ is the difference between them, ignoring sign.

All three are random for the same reason: you do not know the pair before
the roll. None of them is a die. The 36 pairs stay equally likely, but each
rule groups the pairs differently, so each random variable gets its own
probability mass function.

Take $Y$, the larger face. The quickest route to its distribution runs
through the cumulative distribution function, not the mass function. The
event "the larger face is at most $k$" says that both faces are at most
$k$. The red die lands at most $k$ with probability $k/6$, and so does the
blue die, and the two dice do not influence each other, so

$$F_Y(k) = P(Y \le k) = \frac{k}{6} \times \frac{k}{6} = \frac{k^2}{36}, \qquad k = 1, 2, \dots, 6$$

To get the mass function back, subtract neighbouring running totals. The
chance that the larger face is exactly $k$ is the chance it is at most $k$
minus the chance it is at most $k-1$:

$$p_Y(k) = F_Y(k) - F_Y(k-1) = \frac{k^2 - (k-1)^2}{36} = \frac{2k - 1}{36}$$

So $p_Y(1) = 1/36$, $p_Y(2) = 3/36$, and so on up to $p_Y(6) = 11/36$. The
odd numbers $1, 3, 5, 7, 9, 11$ add to 36, so the two conditions from the
core tier hold. There is a picture behind the formula. Lay the 36 pairs out
as a six-by-six grid. The pairs with larger face at most $k$ fill a $k$ by
$k$ square in the corner. Growing the square from side $k-1$ to side $k$
adds an L-shaped strip of $2k - 1$ cells, and those cells are exactly the
pairs whose larger face equals $k$.

The lesson is worth keeping. Sometimes $P(X = x)$ is hard to count directly
and $P(X \le x)$ is easy. Then you find the cumulative distribution function
first and recover the mass function by subtracting.

For $Z$, the gap between the faces, counting the grid gives 6 pairs with
gap 0, 10 with gap 1, 8 with gap 2, 6 with gap 3, 4 with gap 4, and 2 with
gap 5. Those counts add to 36 as well. The most likely gap is 1, not 0,
which surprises most people the first time they see it.

## A second worked example: sales recorded in a shop

Probabilities do not always come from counting equally likely cases. Often
they come from data. A mobile accessories shop records how many phone covers
it sells each day over 200 days. Let $X$ be the number sold on a day. The
following table shows the record:

| Covers sold, $x$ | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Number of days | 18 | 42 | 60 | 44 | 24 | 12 |
| $p(x)$ | 0.09 | 0.21 | 0.30 | 0.22 | 0.12 | 0.06 |
| $F(x)$ | 0.09 | 0.30 | 0.60 | 0.82 | 0.94 | 1.00 |

**Step 1: make a mass function.** Divide each count by 200. Treating these
relative frequencies as probabilities is a modelling choice: you are
assuming the next day behaves like the 200 you watched. Every $p(x)$ is at
least zero, and $0.09 + 0.21 + 0.30 + 0.22 + 0.12 + 0.06 = 1$.

**Step 2: build the running total.** Each entry in the $F$ row is the entry
before it plus the $p(x)$ above it, so $F(2) = 0.09 + 0.21 + 0.30 = 0.60$.

**Step 3: answer questions from $F$ alone.** Most questions about ranges
become one subtraction.

- The chance of selling at most 2 covers is $F(2) = 0.60$.
- The chance of selling more than 3 is $1 - F(3) = 1 - 0.82 = 0.18$.
- The chance of selling 2, 3, or 4 is $P(1 < X \le 4) = F(4) - F(1) = 0.94 - 0.30 = 0.64$.

**Step 4: watch the inequality signs.** For a discrete random variable,
"less than 3" and "at most 3" are different events. $P(X < 3)$ leaves out
the 22 per cent of days with exactly 3 sales, so $P(X < 3) = F(2) = 0.60$,
while $P(X \le 3) = F(3) = 0.82$. Every time you convert a question into
$F$, ask whether the endpoint belongs to the event.

**Step 5: read a typical day off $F$.** The smallest $x$ with
$F(x) \ge 0.5$ is $x = 2$, so the median day sells 2 covers. At least half
the days, 60 per cent of them, sell 2 or fewer.

What this means for the shop: on nearly one day in five it sells 4 or more
covers, so stocking only 3 of a popular design would leave it short on about
18 per cent of days.

## A third worked example: time at a counter

Next comes a continuous case with a density that is not flat. At a railway
reservation counter, the time $X$ in minutes that a customer spends being
served is modelled by the density

$$f(x) = k(4 - x) \quad \text{for } 0 \le x \le 4, \qquad f(x) = 0 \text{ otherwise}$$

The shape says short visits are common and long ones rare, with nobody
taking more than 4 minutes.

**Step 1: find $k$.** The total area must be 1:

$$\int_0^4 k(4 - x)\,dx = k\left[4x - \frac{x^2}{2}\right]_0^4 = k(16 - 8) = 8k = 1, \qquad k = \frac{1}{8}$$

**Step 2: find the cumulative distribution function.** For $0 \le x \le 4$,

$$F(x) = \int_0^x \frac{4 - t}{8}\,dt = \frac{x}{2} - \frac{x^2}{16}$$

As a check, $F(0) = 0$ and $F(4) = 2 - 1 = 1$.

**Step 3: compute probabilities.** The chance a customer is served within a
minute is $F(1) = 1/2 - 1/16 = 7/16 \approx 0.44$. The chance the service
takes between 1 and 3 minutes is

$$F(3) - F(1) = \left(\frac{3}{2} - \frac{9}{16}\right) - \frac{7}{16} = \frac{15}{16} - \frac{7}{16} = \frac{1}{2}$$

**Step 4: find the median.** Set $F(m) = 1/2$. Multiplying by 16 gives
$8m - m^2 = 8$, so $m^2 - 8m + 8 = 0$ and $m = 4 \pm 2\sqrt{2}$. Only the
root inside $[0, 4]$ makes sense, so $m = 4 - 2\sqrt{2} \approx 1.17$
minutes. Half of all customers are done in about 1 minute and 10 seconds.

Unlike the shop example, here $P(X < 3)$ and $P(X \le 3)$ are equal. The
single value 3 carries no area, so including or leaving out the endpoint
changes nothing.

## Why area, and not height, carries probability

Students often accept "probability is area under the density" as a rule to
memorise. It is worth seeing why no other rule could work.

Suppose you timed 10,000 customers at the counter and drew a histogram with
bars one minute wide. Each bar's height would be the fraction of customers
in that minute. Redraw it with bars half a minute wide. Each bar holds
roughly half as many customers, so the heights fall by half, and with
narrower bars again they keep falling towards zero. Heights measured as
plain fractions do not settle on any curve.

The fix is to divide each bar's fraction by its width. Then a bar's height
is "probability per minute", and as the bars narrow, these heights settle on
a fixed curve. That curve is the density. Its height is a rate, not a
probability, and a rate turns into a probability only when you multiply by
a width. Adding up height times width over many thin bars is exactly what
an integral does.

You can test this with the counter density. Near $x = 1$, $f(1) = 3/8$. For
a narrow window of width 0.1, height times width predicts
$P(1 \le X \le 1.1) \approx 0.375 \times 0.1 = 0.0375$. The exact answer is
$F(1.1) - F(1) = 0.036875$, very close. Shrink the width to 0.01 and the
probability shrinks to about $0.0037$. Shrink it to nothing and the
probability becomes zero. That is why $P(X = 1) = 0$ even though times near
1 minute are common.

The units explain the last puzzle from the core tier, a density bigger than
1. Measure the same service times in hours instead of minutes. The whole
distribution then fits inside $1/15$ of an hour. The area must still be 1,
so the curve must be 60 times taller, and $f$ at zero becomes
$0.5 \times 60 = 30$ per hour. Nothing about the customers changed. Only the
unit of the rate changed.

## Try it yourself

Work these before reading the answers that follow them.

1. A random variable $X$ takes the values 1, 2, 3, and 4 with
   $P(X = x) = cx$. Find $c$, then $F(3)$ and $P(X \ge 2)$.
2. A density is $f(x) = 3x^2/8$ for $0 \le x \le 2$ and zero elsewhere.
   Check it is a valid density, and find $P(X \le 1)$.
3. A student claims a random variable has $F(1) = 0.4$, $F(2) = 0.7$, and
   $F(3) = 0.6$. What is wrong?

**Answers.**

1. The probabilities must add to 1, so $c(1 + 2 + 3 + 4) = 10c = 1$ and
   $c = 1/10$. Then $F(3) = (1 + 2 + 3)/10 = 0.6$. For the last part, use
   the complement: $P(X \ge 2) = 1 - P(X = 1) = 1 - 0.1 = 0.9$.
2. The density is never negative, and
   $\int_0^2 3x^2/8\,dx = [x^3/8]_0^2 = 1$, so it is valid. Then
   $P(X \le 1) = [x^3/8]_0^1 = 1/8$. Most of the area sits near 2, where
   the curve is tallest.
3. A running total of probabilities can never go down, because moving the
   cut-off from 2 to 3 only adds outcomes to the event. $F(3) = 0.6$ below
   $F(2) = 0.7$ would need $P(2 < X \le 3) = -0.1$, a negative probability.

## Where this shows up: your exam percentile

If you sit an entrance examination in India, such as JEE Main, you receive a
percentile, not only a raw score. The National Testing Agency computes it,
for each session, as 100 times the fraction of candidates whose raw score is
equal to or less than yours. In the language of this chapter, let $X$ be the
raw score of a candidate chosen at random from that session. Your percentile
is $100 \times F(\text{your score})$, where $F$ is the cumulative
distribution function built from the whole session's results.

Three facts from this chapter explain how percentiles behave. First, $F$
never decreases, so a higher raw score can never give a lower percentile in
the same session. Second, scores are whole numbers, so $F$ is a staircase,
and every candidate on the same raw score gets exactly the same percentile.
Third, the percentile depends on the whole distribution, not on your score
alone. A score of 150 in a hard session, where most candidates score low,
sits higher on the staircase than the same 150 in an easy one. That is the
reason for reporting a percentile: it places you on the distribution rather
than on the paper.

The cumulative distribution function returns later in the book in exactly
this role. Quantiles and medians are read off it, and
[Resampling and rank methods](/book/24-resampling-and-rank-methods) builds
whole statistical tests out of the ranks it produces.

## Further reading

- [NCERT Mathematics Part II, class 12, chapter 13](https://ncert.nic.in/textbook/pdf/lemh207.pdf).
  The section on random variables and their probability distributions has
  many practice questions of the "find $k$" and "tabulate the distribution"
  kind used in board examinations.
- [MIT 18.05, reading 4a: discrete random variables](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class04-prep-a_pdf/).
  A short, clear reading that treats mass functions and cumulative
  distribution functions side by side, with dice examples.
- [MIT 18.05, reading 5b: continuous random variables](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class05-prep-b_pdf/).
  Introduces densities and cumulative distribution functions for
  continuous random variables, with short worked integrals to practise on.
- [Blitzstein and Hwang, *Introduction to Probability*](http://probabilitybook.net).
  Chapters 3 and 5 of this free book go further with the same ideas and
  have excellent worked problems for a student ready to stretch.
