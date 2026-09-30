---
tier: school
minutes: 16
sources:
  - title: "OpenIntro Statistics, fourth edition, chapters 5 and 7"
    url: "https://www.openintro.org/book/os/"
  - title: "OpenStax Introductory Statistics 2e, chapter 8: Confidence intervals"
    url: "https://openstax.org/books/introductory-statistics-2e/pages/8-introduction"
  - title: "MIT 18.05, class 22 reading: Confidence intervals based on normal data"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class22-prep_pdf"
---

The core of this chapter gave you four formulas and one careful sentence
about what 95% confidence means. This page explains why the formulas have
the shape they do, then works two more examples end to end: an opinion poll
and a small lab test where the $t$-value matters. It finishes with the
misreadings that survive a first lesson, and a set of exercises with
answers.

## Where 1.96 and the square root come from

Start from a fact about sample means rather than about intervals. If you
take many random samples of size $n$ and compute $\bar x$ for each, the
values of $\bar x$ pile up around the true mean $\mu$ with standard deviation
$\sigma/\sqrt n$. When the measurements follow a normal curve, or the sample
is large, that pile has a bell shape. This number is called the **standard
error**. For a normal curve, 95% of the area lies within 1.96 standard
deviations of the centre. So for 95% of samples,

$$\mu - 1.96\,\frac{\sigma}{\sqrt n} \;\le\; \bar x \;\le\; \mu + 1.96\,\frac{\sigma}{\sqrt n}$$

Next, turn the statement round. "The sample mean is within 1.96 standard errors
of $\mu$" says exactly the same thing as "$\mu$ is within 1.96 standard errors
of the sample mean", because distance does not care which end you measure
from. So for those same 95% of samples,

$$\bar x - 1.96\,\frac{\sigma}{\sqrt n} \;\le\; \mu \;\le\; \bar x + 1.96\,\frac{\sigma}{\sqrt n}$$

That is the confidence interval. It catches $\mu$ exactly when your sample
mean landed in the middle 95% of its possible values, and misses when your
sample mean landed in one of the two 2.5% tails. This is why the 95% belongs
to the method: it is the chance, before you sample, that $\bar x$ lands in
the middle.

**Why 1.96 and not 2?** It comes from the normal table:
$P(-1.96 \le Z \le 1.96) = 0.95$ for a standard normal $Z$. Other levels use
other values, and a higher level always means a wider interval.

| Confidence level | $z$-value |
|---|---|
| 90% | 1.645 |
| 95% | 1.960 |
| 99% | 2.576 |

**Why divide by $\sqrt n$?** One measurement has spread $\sigma$. An average
of $n$ independent measurements has variance $\sigma^2/n$, because the random
errors partly cancel: some are too high, some too low. Taking the square root
gives spread $\sigma/\sqrt n$. The consequence is the square-root law: to
halve the width of an interval you need four times as much data, and to cut
it to a tenth you need a hundred times as much.

**Why is the $t$-value bigger?** When you do not know $\sigma$, you
estimate it with $s$, and with a small sample $s$ can come out too small by
luck. The $t$-values make the interval wider to allow for that extra risk. The
effect fades as $n$ grows, because $s$ becomes a reliable estimate of
$\sigma$:

| Sample size $n$ | $t_{n-1,\,0.025}$ |
|---|---|
| 5 | 2.776 |
| 10 | 2.262 |
| 30 | 2.045 |
| 100 | 1.984 |

## A second example: an opinion poll

A polling firm asks 1,200 randomly chosen voters whether they support a proposed
metro line, and 654 say yes.

**Step 1. The sample proportion.** $\hat p = 654/1200 = 0.545$, or 54.5%.

**Step 2. The standard error.**

$$\sqrt{\frac{\hat p(1-\hat p)}{n}} = \sqrt{\frac{0.545 \times 0.455}{1200}} = \sqrt{0.00020665} \approx 0.01438$$

**Step 3. The margin of error and the interval.** $1.96 \times 0.01438
\approx 0.0282$, so the 95% interval is $0.545 \pm 0.028$, from about 51.7% to
57.3%.

**Step 4. Read it.** The whole interval lies above 50%, so the poll gives
good evidence that a majority of all voters, not only these 1,200, support
the line. If the interval had been 48.7% to 54.3%, the poll could not have
told you which side had the majority.

**Why polls quote "plus or minus 3 points".** The quantity $p(1-p)$ is
largest when $p = 0.5$, because $p(1-p) = 0.25 - (p - 0.5)^2$. A pollster
who does not yet know $p$ plans for the worst case. For a margin of error of
3 percentage points,

$$n = \left(\frac{1.96 \times 0.5}{0.03}\right)^2 = (32.67)^2 \approx 1067.1$$

so about 1,068 people, rounding up. That is why so many national polls
interview around a thousand people. The same margin needs about the same
sample whether the country has ten million voters or nine hundred million.
The population size does not appear in the formula, as long as the sample is
a small fraction of it.

**What the margin does not cover.** The $\pm 2.8$ points measure only the
luck of which 1,200 people were picked. If supporters were more willing to
answer the phone, or the question was worded to lead, the true value could be
far outside the interval, and no formula on this page detects it.

## A third example: a small sample and the t-value

A lab tests the battery life of 8 phones of one model, in hours:

$$11.2,\ 12.5,\ 10.8,\ 13.1,\ 11.9,\ 12.2,\ 10.5,\ 12.6$$

**Step 1. The mean.** The total is 94.8, so $\bar x = 94.8/8 = 11.85$ hours.

**Step 2. The sample standard deviation.** The deviations from 11.85 are
$-0.65, 0.65, -1.05, 1.25, 0.05, 0.35, -1.35, 0.75$. Their squares add up to
6.02, so

$$s^2 = \frac{6.02}{8 - 1} = 0.86, \qquad s = \sqrt{0.86} \approx 0.927$$

**Step 3. The standard error.** $s/\sqrt 8 = 0.927/2.828 \approx 0.328$
hours.

**Step 4. The $t$-value.** With $n - 1 = 7$ degrees of freedom and 95%
confidence, the table gives $t_{7,\,0.025} = 2.365$.

**Step 5. The interval.** $2.365 \times 0.328 \approx 0.775$, so the interval
is $11.85 \pm 0.78$, from about 11.07 to 12.63 hours.

**Step 6. Use it.** The manufacturer advertises "13 hours of battery life".
The value 13 lies outside the interval, so these 8 phones are not consistent
with an average of 13 hours. The chapter on
[hypothesis tests](/book/18-hypothesis-tests) makes that kind of comparison
precise.

**What happens if you use $z$ by mistake.** With 1.96 in place of 2.365 the
margin is $1.96 \times 0.328 \approx 0.643$ and the interval is 11.21 to 12.49.
It looks more precise, but a "95%" interval built that way from 8 normal
measurements captures the true mean only about 91% of the time. The extra
width of the $t$ interval is the honest price of estimating $\sigma$ from 8
values.

## Confusions that survive a first reading

Each of these sounds reasonable and is wrong.

- **"95% of phones last between 11.07 and 12.63 hours."** The interval is
  about the *average* battery life. Individual phones vary with standard
  deviation about 0.93 hours, so many single phones fall outside it: the
  shortest in the sample, 10.5 hours, already does.
- **"If I repeat the study, there is a 95% chance the repeat mean lands in my
  interval."** Both means are random, so their difference varies more than
  one mean does. Its standard deviation is $\sqrt 2$ times the standard error,
  and the chance works out to $P(|Z| \le 1.96/\sqrt 2) = P(|Z| \le 1.386)
  \approx 0.83$, not 0.95.
- **"If two intervals overlap, the two groups are not really different."**
  Group A has mean 50 and group B has mean 56, each with standard error 2.
  Their 95% intervals are 46.08 to 53.92 and 52.08 to 59.92, which overlap.
  But the difference $56 - 50 = 6$ has standard error
  $\sqrt{2^2 + 2^2} \approx 2.83$, and its interval $6 \pm 1.96 \times 2.83$
  runs from about 0.46 to 11.54, which excludes zero. Compare the difference
  directly, not the two separate intervals.
- **"A 99% interval is more accurate than a 95% one."** It is more likely to
  contain $\mu$, and it pays for that by being wider. With the same data you
  cannot have both more confidence and a narrower interval. Only more data
  gives you both.
- **"The interval proves the parameter is inside it."** A 95% method misses
  about one time in twenty. Across a newspaper that prints twenty such
  intervals in a week, about one of them is expected to be wrong, and nobody
  can say which.

## Try it yourself

Work these before reading the answers below them.

1. A random sample of 64 students has mean height 162 cm and standard
   deviation 8 cm. Find the 95% confidence interval for the mean height of
   all students.
2. Using the same data, find the 99% interval. How much wider is it?
3. In a survey of 400 households, 88 own an electric vehicle. Find the 95%
   interval for the proportion of all households that own one.
4. You want to estimate a mean delivery time to within $\pm 2$ minutes with
   95% confidence, and past data suggest $\sigma = 10$ minutes. How many
   deliveries should you time?
5. A friend says: "My 95% interval is 160.0 to 164.0, so there is a 95%
   probability that $\mu$ is between 160.0 and 164.0." What is wrong?

**Answers.**

1. Standard error $= 8/\sqrt{64} = 1$. The interval is $162 \pm 1.96$, from
   160.04 to 163.96 cm.
2. $162 \pm 2.576$, from 159.42 to 164.58 cm. The margin grows from 1.96 to
   2.576, about 31% wider.
3. $\hat p = 88/400 = 0.22$. Standard error
   $= \sqrt{0.22 \times 0.78/400} \approx 0.0207$. Margin
   $= 1.96 \times 0.0207 \approx 0.0406$. The interval runs from about 17.9%
   to 26.1%.
4. $n = (1.96 \times 10/2)^2 = 96.04$. Round up, never down: time 97
   deliveries.
5. Once the numbers 160.0 and 164.0 are computed, $\mu$ either lies between
   them or it does not; there is no chance left in it. The 95% describes the
   method: in repeated samples, 95% of intervals built this way contain
   $\mu$.

## Further reading

- [OpenIntro Statistics](https://www.openintro.org/book/os/). A free
  textbook. Chapter 5 builds confidence intervals for a proportion with more
  poll examples, and chapter 7 does the same for means with the $t$
  distribution.
- [OpenStax Introductory Statistics, chapter 8](https://openstax.org/books/introductory-statistics-2e/pages/8-introduction).
  Intervals for a mean with known and unknown $\sigma$ and for a proportion,
  with many short practice problems and answers.
- [MIT 18.05, class 22 reading](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class22-prep_pdf).
  A clear university reading on $z$ and $t$ intervals. It is the natural next
  step after this page.
