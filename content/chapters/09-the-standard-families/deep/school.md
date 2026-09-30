---
tier: school
minutes: 14
sources:
  - title: "NCERT Mathematics Part II, class 12, chapter 13 (Probability)"
    url: "https://ncert.nic.in/textbook/pdf/lemh207.pdf"
  - title: "OpenIntro Statistics, chapter 4 (Distributions of random variables)"
    url: "https://www.openintro.org/book/os/"
  - title: "MIT OCW 18.05 Introduction to Probability and Statistics, Spring 2022"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/"
  - title: "Blitzstein and Hwang, Introduction to Probability, chapters 3 and 4"
    url: "http://probabilitybook.net"
---

The core tier handed you three formulas and one worked example for each of
two of them. This page slows down. It explains why each formula has the
shape it has, so that you could rebuild it on an exam day when memory fails.
It then works three more examples with real-looking data, gives you a short
set of problems to try before you read the answers, and takes the classic
confusions apart one at a time.

## Why each formula has the shape it does

**The binomial coefficient counts orders.** Suppose you test $n = 4$ bulbs
and want exactly $k = 2$ defective ones. One way this can happen is
defective, defective, good, good. The probability of that exact order is
$p \cdot p \cdot (1-p) \cdot (1-p) = p^2(1-p)^2$, because independent trials
multiply. Every other order with two defectives, such as good, defective,
good, defective, has the same probability, since it uses the same four
factors in a different sequence. So the answer is $p^2(1-p)^2$ times the
number of orders. There are six of them:

$$DDGG,\ DGDG,\ DGGD,\ GDDG,\ GDGD,\ GGDD$$

and $\binom{4}{2} = 6$ is exactly the number of ways to choose which two of
the four positions hold a $D$. That is the whole formula: one order's
probability, multiplied by how many orders there are.

**The mean $np$ is the average per trial, added up.** Each trial contributes
one defective with probability $p$ and zero otherwise, so each trial
contributes $p$ on average. Twenty bulbs contribute $20p$. Nothing more
than addition is going on.

**The variance $np(1-p)$ is largest when $p = \tfrac12$.** The factor
$p(1-p)$ measures how unpredictable one trial is. The following values show
it rising to a peak in the middle and falling symmetrically:

| $p$ | 0.1 | 0.3 | 0.5 | 0.7 | 0.9 |
|---|---|---|---|---|---|
| $p(1-p)$ | 0.09 | 0.21 | 0.25 | 0.21 | 0.09 |

A trial that almost always succeeds, or almost always fails, is nearly
predictable, so its variance is small. A fair coin is the hardest trial to
predict, and it has the largest variance.

**The $e^{-\lambda}$ in the Poisson formula is the chance of no event.** Take
a helpline with $\lambda = 2$ calls an hour on average. Cut the hour into $n$
tiny pieces, so short that each piece holds a call with probability
$\lambda/n$ and almost never two. No call in the whole hour means no call in
every piece, which has probability $(1 - \lambda/n)^n$. Make the pieces
smaller and watch what happens:

| Pieces $n$ | 10 | 100 | 1000 |
|---|---|---|---|
| $(1 - 2/n)^n$ | 0.1074 | 0.1326 | 0.1351 |

The values settle at $e^{-2} \approx 0.1353$. That is why $e$ appears: it
is the number that $(1 - \lambda/n)^n$ approaches as the pieces shrink, the
same limit you meet in compound interest.

**The Poisson shape comes from one ratio.** Dividing the formula for $k$
events by the formula for $k - 1$ events gives

$$\frac{P(X = k)}{P(X = k-1)} = \frac{\lambda}{k}$$

While $k$ is smaller than $\lambda$, this ratio is above 1, so the
probabilities climb. Once $k$ passes $\lambda$, the ratio drops below 1 and
they fall. So a Poisson distribution always peaks near its mean, and the
right tail thins out faster and faster, because each step multiplies by a
smaller fraction.

**Standardising lets one table serve every normal curve.** There are
infinitely many normal distributions, one for each mean and standard
deviation, and nobody could print a table for each. Subtracting the mean
slides the curve so it centres on zero. Dividing by the standard deviation
stretches or squeezes it so its spread is 1. After those two moves every
normal curve is the same curve, the standard normal, and one table is
enough.

## Three more worked examples

**Example 1: a Poisson model on real data.** A famous dataset, published by
Ladislaus Bortkiewicz in 1898, records deaths from horse kicks in Prussian
army cavalry corps. Across 200 corps-years, the counts were as follows.

| Deaths in a corps-year | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Number of corps-years | 109 | 65 | 22 | 3 | 1 |

**Step 1.** Find the average count. The total number of deaths is
$0(109) + 1(65) + 2(22) + 3(3) + 4(1) = 122$, so the mean is
$122/200 = 0.61$. Take $\lambda = 0.61$.

**Step 2.** Find the Poisson probabilities and multiply each by 200 to get
expected counts.

$$P(X = 0) = e^{-0.61} = 0.5434, \qquad 200 \times 0.5434 = 108.7$$

$$P(X = 1) = 0.61\, e^{-0.61} = 0.3314, \qquad 200 \times 0.3314 = 66.3$$

$$P(X = 2) = \frac{0.61^2}{2} e^{-0.61} = 0.1011, \qquad 200 \times 0.1011 = 20.2$$

Continuing the same way gives 4.1 expected corps-years with three deaths
and 0.7 with four or more.

**Step 3.** Compare. Observed counts of 109, 65, 22, 3, and 1 sit very
close to the expected 108.7, 66.3, 20.2, 4.1, and 0.7. The fit is
remarkable because nobody designed it: a horse kick is a rare event with
many independent chances to happen, which is exactly the Poisson story.
As a second check, the variance of the observed counts is about 0.61,
equal to the mean, as a Poisson model demands.

**Example 2: guessing on a multiple-choice test.** A student guesses all 10
questions on a test where each question has four options. What is the
probability of at least 3 correct?

Here $n = 10$ and $p = 0.25$. "At least 3" has eight cases (3 up to 10),
while its opposite, "at most 2", has only three. Use the complement.

$$P(X = 0) = 0.75^{10} = 0.0563$$

$$P(X = 1) = \binom{10}{1}(0.25)(0.75)^9 = 0.1877$$

$$P(X = 2) = \binom{10}{2}(0.25)^2(0.75)^8 = 0.2816$$

$$P(X \ge 3) = 1 - (0.0563 + 0.1877 + 0.2816) = 1 - 0.5256 = 0.4744$$

A blind guesser gets at least 3 right almost half the time. The mean is
$np = 2.5$ and the standard deviation is $\sqrt{10 \times 0.25 \times 0.75}
\approx 1.37$, so 3 correct answers is less than one standard deviation above
what guessing produces on average. A score of 3 out of 10 is weak evidence
that the student knew anything.

**Example 3: a normal probability between two values, and a cut-off.**
Heights of class 12 boys in a large district are roughly normal with mean
170 cm and standard deviation 7 cm.

*Part (a).* What fraction are between 160 cm and 180 cm?

$$z_1 = \frac{160 - 170}{7} \approx -1.43, \qquad z_2 = \frac{180 - 170}{7} \approx 1.43$$

The table gives $\Phi(1.43) = 0.9236$. By symmetry,
$\Phi(-1.43) = 1 - 0.9236 = 0.0764$. So the fraction is
$0.9236 - 0.0764 = 0.8472$, about 85%.

*Part (b).* A basketball coach wants the tallest 10%. What height marks the
cut-off? This time you know the area and want the value, so read the table
backwards: the $z$ with 0.90 to its left is about 1.28. Undo the
standardisation.

$$x = \mu + z\sigma = 170 + 1.28 \times 7 \approx 179.0 \text{ cm}$$

Boys taller than about 179 cm make the list. Reading a normal table in both
directions, area from value and value from area, is the skill most exam
questions test.

## Try it yourself

Work these before you read the answers that follow.

1. A typist makes on average 1.5 errors per page, with errors occurring
   independently. What is the probability that a page has no errors? What
   is the probability that a two-page letter has no errors?
2. Seeds from a packet germinate with probability 0.9 each, independently.
   You plant 10. What is the probability that at least 9 germinate?
3. Marks in an exam are normal with mean 60 and standard deviation 12. What
   fraction score above 84? What mark does the top 5% of students exceed?

**Answers.**

1. One page: $\lambda = 1.5$, so $P(X = 0) = e^{-1.5} \approx 0.223$. Two
   pages: the rate doubles to $\lambda = 3$, so $P(X = 0) = e^{-3} \approx
   0.050$. You can also get this as $0.223^2$, since the pages are
   independent.
2. $P(X = 9) + P(X = 10) = 10(0.9)^9(0.1) + 0.9^{10} = 0.3874 + 0.3487 =
   0.7361$.
3. $z = (84 - 60)/12 = 2$, and the table gives $1 - 0.9772 = 0.0228$, about
   2.3%. For the top 5%, the $z$ with 0.95 to its left is 1.645, so the mark
   is $60 + 1.645 \times 12 \approx 79.7$.

## The classic confusions, taken apart

**"At least one" is not "exactly one".** With $n = 15$ bulbs and $p = 0.04$,
exactly one defective has probability 0.339 (the core example), but at least
one defective has probability $1 - 0.96^{15} \approx 0.458$. The phrase "at
least" nearly always means: use the complement.

**The interval has to match the rate.** A rate of 3 calls per hour gives
$\lambda = 1.5$ for half an hour and $\lambda = 6$ for two hours. Students
lose marks by using the hourly $\lambda$ for a different span. Rescale
$\lambda$ first, then use the formula.

**"Less than" and "at most" differ for counts, and not for measurements.**
For a binomial count, $P(X < 3)$ covers 0, 1, and 2, while $P(X \le 3)$ also
includes 3, and the difference can be large. For a normal measurement,
$P(X < 750)$ and $P(X \le 750)$ are equal, because a single exact value such
as 750.000... hours has probability zero on a continuous scale. Probability
for a measurement lives on intervals, never on single points.

**A small bag breaks the binomial.** A bag holds 3 red and 2 blue balls, and
you draw 2 without replacement. The chance of two reds is
$\frac{3}{5} \times \frac{2}{4} = 0.30$. The binomial formula with
$p = 0.6$ would give $0.6^2 = 0.36$, which is wrong, because the second draw
no longer has $p = 0.6$. With 3,000 red and 2,000 blue balls, the second
draw would have $p = 2999/4999 \approx 0.59994$, and the binomial answer
would be almost exact. The population size relative to the sample decides
whether the binomial is safe.

**The Poisson shortcut needs $p$ small, not only $n$ large.** A book of 500
pages where each page has probability 0.004 of a misprint has $np = 2$. The
exact binomial $P(X = 0) = 0.996^{500} = 0.1348$, and the Poisson shortcut
gives $e^{-2} = 0.1353$, nearly identical. For 500 coin tosses with
$p = 0.5$, the Poisson shortcut is useless, even though $n$ is as large,
because $p$ is not small.

## Where these families earn their keep

Factories use the binomial for acceptance sampling. A buyer tests 20 items
from each delivery and rejects the delivery if more than one is faulty. The
binomial formula tells both sides, before any testing happens, how often a
good delivery will be rejected by bad luck and how often a poor one will
slip through. The rule is a negotiation between those two probabilities.

Hospitals, telephone exchanges, and bank counters use the Poisson to plan
staff. If emergency arrivals average 4 an hour, the Poisson probabilities
say how often 8 or more arrive in the same hour, and that tail probability,
not the average, decides how many doctors must be on shift.

Entrance tests report percentiles. A percentile is counted, not read from
a curve: it is 100 times the number of candidates who scored at or below
you, divided by the number of candidates. When marks are roughly
bell-shaped, a normal model reproduces those counts closely, so the area to
the left of your standardised score, the table-reading skill from Example
3, gives a good estimate of your percentile before the official figure is
published. When marks bunch up or have a long tail, the normal estimate
drifts from the counted value, and the official percentile is always the
counted one.

The link to the next chapter is direct: [several variables at
once](/book/10-several-variables-at-once) asks what happens when two such
measurements, such as marks in two papers, are studied together.

## Further reading

- [NCERT Mathematics Part II, chapter 13](https://ncert.nic.in/textbook/pdf/lemh207.pdf).
  The Bernoulli trials and binomial section, with the board's own solved
  examples on "at least" and "at most" questions.
- [OpenIntro Statistics, chapter 4](https://www.openintro.org/book/os/).
  A free textbook whose sections on the normal, binomial, and Poisson
  distributions include many applied exercises with data.
- [MIT OCW 18.05, Spring 2022](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/).
  Class notes for weeks 2 and 3 build each distribution from its story, one
  step beyond this page.
- [Blitzstein and Hwang, Introduction to Probability](http://probabilitybook.net).
  Chapters 3 and 4 tell the story behind every discrete family, including
  why the Poisson fits rare-event counts so well.
