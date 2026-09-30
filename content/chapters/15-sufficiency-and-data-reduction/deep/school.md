---
tier: school
minutes: 14
sources:
  - title: "NCERT Mathematics Part II, class 12, chapter 13: Probability"
    url: "https://ncert.nic.in/textbook/pdf/lemh207.pdf"
  - title: "Wikipedia, German tank problem"
    url: "https://en.wikipedia.org/wiki/German_tank_problem"
  - title: "MIT 18.655 Mathematical Statistics, lecture notes 6: Sufficiency"
    url: "https://ocw.mit.edu/courses/18-655-mathematical-statistics-spring-2016/resources/mit18_655s16_lecnote6"
  - title: "OpenIntro Statistics, fourth edition"
    url: "https://www.openintro.org/book/os/"
---

The core of this chapter showed that two coin sequences with the same number
of heads get the same probability. This page turns that observation into a
test you can run with the conditional probability you learnt in class 12,
then works two more examples: one with counts, and one where the useful
summary is the largest value rather than the total. It ends with a short set
of exercises and their answers.

## Checking sufficiency with conditional probability

Here is a sharper way to say "the order of the tosses tells you nothing". Toss
a coin 4 times and suppose you are told only that exactly 2 heads came up.
Ask: given that fact, how likely is each particular sequence?

There are $\binom{4}{2} = 6$ sequences with 2 heads: HHTT, HTHT, HTTH, THHT,
THTH, and TTHH. Each has probability $p^2(1-p)^2$, so the chance of getting
2 heads at all is $6p^2(1-p)^2$. By the definition of conditional probability,

$$P(\text{HTHT} \mid 2 \text{ heads}) = \frac{P(\text{HTHT})}{P(2 \text{ heads})} = \frac{p^2(1-p)^2}{6p^2(1-p)^2} = \frac{1}{6}$$

The $p$ cancels. Check it with two different coins:

| Coin | $P(\text{one sequence})$ | $P(2 \text{ heads})$ | Conditional probability |
|---|---|---|---|
| $p = 0.2$ | $0.04 \times 0.64 = 0.0256$ | $6 \times 0.0256 = 0.1536$ | $0.0256/0.1536 = 1/6$ |
| $p = 0.6$ | $0.36 \times 0.16 = 0.0576$ | $6 \times 0.0576 = 0.3456$ | $0.0576/0.3456 = 1/6$ |

Once you know the count, every arrangement is equally likely, whatever the
coin. That is the real reason the order carries no information: its
probabilities, after you know the count, are the same for every value of $p$.
A summary is **sufficient** exactly when this cancellation happens.

You could even throw the sequence away and later rebuild a fake one: write the
6 arrangements on slips, draw one at random, and you get a sequence that
behaves exactly like the real one. You did not need to know $p$ to do it. Any
conclusion you could have drawn from the real order, you could have drawn from
the fake one, which proves the order was never telling you about $p$.

Compare a summary that is not sufficient. Toss twice and record only whether
there was **at least one head**. Given that fact,

$$P(\text{HH} \mid \text{at least one head}) = \frac{p^2}{1-(1-p)^2} = \frac{p}{2-p}$$

For $p = 0.2$ this is $0.2/1.8 \approx 0.111$. For $p = 0.6$ it is
$0.6/1.4 \approx 0.429$. The answer changes with $p$, so after you know "at
least one head", the full data still has something to say about the coin:
whether it was one head or two. This summary throws evidence away.

## A second example: goals in football matches

Goals in a football match are often modelled as Poisson counts with some
average $\lambda$ per match. Two scouts watch 4 matches each of the same
team:

- Scout A records 0, 3, 1, and 2 goals.
- Scout B records 2, 2, 1, and 1 goals.

Both totals are 6. Using the Poisson formula for each match and multiplying,

$$P(\text{A's data}) = \frac{e^{-4\lambda}\lambda^{6}}{0!\,3!\,1!\,2!} = \frac{e^{-4\lambda}\lambda^6}{12}, \qquad P(\text{B's data}) = \frac{e^{-4\lambda}\lambda^6}{2!\,2!\,1!\,1!} = \frac{e^{-4\lambda}\lambda^6}{4}$$

The two probabilities are not equal, and that is fine. Look at their ratio:

$$\frac{P(\text{A's data})}{P(\text{B's data})} = \frac{4}{12} = \frac{1}{3}$$

The $\lambda$ has cancelled, so the ratio is $1/3$ for every possible average.
With numbers:

| $\lambda$ | $P(\text{A's data})$ | $P(\text{B's data})$ | Ratio |
|---|---|---|---|
| 1.5 | 0.002353 | 0.007059 | 1/3 |
| 2.5 | 0.000924 | 0.002771 | 1/3 |

Why does a fixed ratio mean "same evidence"? Evidence about $\lambda$ is a
comparison: how much better does $\lambda = 1.5$ explain the data than
$\lambda = 2.5$? For scout A that comparison is
$0.002353/0.000924 \approx 2.55$. For scout B it is
$0.007059/0.002771 \approx 2.55$, the same. Whatever two values of $\lambda$
you compare, the two scouts agree, because the factor $1/3$ sits in front of
both. Only the total, 6 goals in 4 matches, decides the comparison. Both
scouts estimate $\hat\lambda = 6/4 = 1.5$ goals per match.

The factors like $3!$ and $2!$ that differ between the scouts belong to the
data alone. They never touch $\lambda$, so they cannot help you tell one
value of $\lambda$ from another.

## A third example: serial numbers and the largest value

Not every sufficient summary is a total. During the Second World War, Allied
statisticians estimated how many tanks Germany was producing from the serial
numbers stamped on captured tanks. Model it this way: tanks are numbered
$1, 2, \ldots, N$, the number $N$ is unknown, and the captured tanks are a
random selection, each tank captured at most once.

Suppose 4 tanks are captured with serial numbers 19, 40, 42, and 60. For a
given $N$, the chance of capturing these 4 tanks in this order is

$$P = \frac{1}{N} \times \frac{1}{N-1} \times \frac{1}{N-2} \times \frac{1}{N-3} \quad \text{if } N \ge 60$$

and $0$ if $N < 60$, because a tank numbered 60 cannot exist in a smaller
fleet. Look at what this depends on. The numbers 19, 40, and 42 do not appear
at all. Only the largest serial, 60, matters: it decides where the
probability switches from $0$ to a positive value. Any 4 serials with
largest value 60, such as 3, 11, 27, and 60, give exactly the same
probability for every $N$. The **largest value** is the sufficient statistic
here.

The largest value on its own underestimates $N$, since the fleet is almost
never exactly as big as the biggest number you happened to see. The 4
observed serials cut the numbers from 1 to 60 into gaps, and the 56 unseen
numbers below 60 spread over 4 gaps of about 14 each. Adding one more gap of
that size above the maximum gives the estimate

$$\hat N = m + \frac{m}{k} - 1 = 60 + \frac{60}{4} - 1 = 74$$

where $m$ is the largest serial and $k$ is the number of tanks captured. This
estimate is right on average: over many repetitions of the capture it
averages to the true $N$.

The method worked in practice. For August 1942, the serial-number estimate
was 327 tanks a month, intelligence reports said about 1,550, and German
records found after the war showed 342. The statisticians were far closer.
In practice they read serial numbers off gearboxes, chassis, and engines, and
used several of them to cross-check one another. Their method rests on the
idea on this page: the largest serial, together with how many were seen.

## What sufficiency does not promise

These are the points that still trip people up after the core tier.

- **A sufficient summary is sufficient for one unknown in one model.** The
  total goals are sufficient for $\lambda$ only if every match has the same
  average. If the team plays better at home, the home and away totals are
  both needed, and the grand total loses information.
- **Sufficient is not the same as "the estimate".** The largest serial, 60, is
  sufficient for $N$, but the estimate is 74. Sufficiency says which summary
  to keep. You still have to decide what to compute from it.
- **The total is not always enough, even for averages.** If you want the
  spread of a set of measurements as well as their mean, the total alone
  cannot tell you whether the values were 5, 5, 5 or 0, 5, 10. You also need
  the total of the squares. The undergraduate tier shows how to read off
  exactly which totals a model needs.
- **Different probabilities do not mean different evidence.** Scouts A and B
  got different probabilities for their data, yet identical evidence about
  $\lambda$. What matters is whether the probabilities keep a fixed ratio as
  the unknown changes.

## Try it yourself

Work these before reading the answers below them.

1. A coin is tossed 3 times and exactly 1 head appears. List the possible
   sequences and find the conditional probability of each, given 1 head.
2. Two shopkeepers count customers in 3 separate hours. One records 3, 0, and
   3. The other records 2, 2, and 2. Assuming Poisson counts with the same
   average, find the ratio of the two probabilities and say whether it depends
   on the average.
3. Captured serial numbers are 7, 23, and 31. Estimate the fleet size.
4. You toss a coin 5 times and record only the result of the first toss.
   Is that a sufficient summary for $p$?

**Answers.**

1. The sequences are HTT, THT, and TTH, each with probability $p(1-p)^2$. The
   chance of 1 head is $3p(1-p)^2$, so each has conditional probability
   $1/3$, whatever $p$ is.
2. The probabilities are $e^{-3\lambda}\lambda^6/(3!\,0!\,3!)$ and
   $e^{-3\lambda}\lambda^6/(2!\,2!\,2!)$, so the ratio is $8/36 = 2/9$. It
   does not depend on $\lambda$, so both shopkeepers have the same evidence,
   and both estimate $\hat\lambda = 6/3 = 2$ customers an hour.
3. $\hat N = 31 + 31/3 - 1 \approx 40.3$, so about 40 tanks.
4. No. Given that the first toss was a head, the chance that all 5 were heads
   is $p^4$, which depends on $p$. The other 4 tosses still carry evidence,
   so the first toss alone throws it away. The count of heads in all 5 tosses
   is the sufficient summary.

## Further reading

- [NCERT Mathematics Part II, chapter 13](https://ncert.nic.in/textbook/pdf/lemh207.pdf).
  The conditional probability and Bernoulli trials used on this page, with
  the textbook's own exercises for practice.
- [Wikipedia, German tank problem](https://en.wikipedia.org/wiki/German_tank_problem).
  The wartime story in more detail, with the table of estimates against
  records and the reasoning behind $m + m/k - 1$.
- [OpenIntro Statistics](https://www.openintro.org/book/os/). A free
  introductory textbook. Its chapters on the binomial and Poisson
  distributions give more practice with the probability formulas used here.
- [MIT 18.655, lecture notes 6](https://ocw.mit.edu/courses/18-655-mathematical-statistics-spring-2016/resources/mit18_655s16_lecnote6).
  Graduate notes on sufficiency. Read the first two pages to see the
  conditional-probability check from this page written as a formal
  definition.
