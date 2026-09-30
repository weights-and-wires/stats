---
tier: school
minutes: 14
sources:
  - title: "OpenStax Introductory Statistics 2e, chapter 7: the central limit theorem"
    url: "https://openstax.org/books/introductory-statistics-2e/pages/7-introduction"
  - title: "Penn State STAT 414 Introduction to Probability Theory, online notes"
    url: "https://online.stat.psu.edu/stat414/"
  - title: "MIT OCW 18.05 Introduction to Probability and Statistics, Spring 2022"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/"
  - title: "NIST/SEMATECH e-Handbook of Statistical Methods, section 6.3.2: what are variables control charts?"
    url: "https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc32.htm"
---

The core of this chapter told you two facts about the sample mean $\bar X$: it is centred on $\mu$, and its standard deviation is $\sigma/\sqrt{n}$. This page makes you check those facts with your own hands, explains why the divisor is $\sqrt{n}$ and not $n$, works three more problems of the kind examiners set, and shows where a factory uses exactly this idea every hour of every shift.

## Building a sampling distribution by hand

A sampling distribution sounds abstract because you usually cannot list every possible sample. With a small enough population you can, and doing it once removes the mystery.

Picture a short lane with four houses. The numbers of children living in them are 0, 1, 2, and 5. Treat these four numbers as the whole population. Its mean is $\mu = (0+1+2+5)/4 = 2$. Its variance is the average squared distance from 2:

$$\sigma^2 = \frac{(0-2)^2 + (1-2)^2 + (2-2)^2 + (5-2)^2}{4} = \frac{4 + 1 + 0 + 9}{4} = 3.5$$

A survey worker picks a house at random, notes the number of children, puts the house back in the pool, and picks again. That is a random sample of size $n = 2$ drawn *with replacement*, so the two picks are independent. There are $4 \times 4 = 16$ equally likely ordered samples, from $(0,0)$ up to $(5,5)$. Work out the mean of each one and count how often each value appears. The results are in the following table.

| Value of $\bar x$ | 0 | 0.5 | 1 | 1.5 | 2 | 2.5 | 3 | 3.5 | 5 |
|---|---|---|---|---|---|---|---|---|---|
| Number of samples | 1 | 2 | 3 | 2 | 1 | 2 | 2 | 2 | 1 |

That table *is* the sampling distribution of $\bar X$ for this lane and this sample size. Every probability is its count divided by 16.

Check the first fact. The mean of all sixteen sample means is

$$\frac{0(1) + 0.5(2) + 1(3) + 1.5(2) + 2(1) + 2.5(2) + 3(2) + 3.5(2) + 5(1)}{16} = \frac{32}{16} = 2$$

which is exactly $\mu$. Check the second fact. The squared distances of the sample means from 2, weighted by their counts, add up to $4 + 4.5 + 3 + 0.5 + 0 + 0.5 + 2 + 4.5 + 9 = 28$, so the variance of $\bar X$ is $28/16 = 1.75$. The formula predicts $\sigma^2/n = 3.5/2 = 1.75$. The two agree exactly.

Look at the shape too. The population is lopsided, because one house has far more children than the others, and the sampling distribution is still lopsided: the single sample $(5,5)$ sits alone out at 5. The centre and spread formulas held anyway. They need only independent random draws. The normal *shape* is a separate matter. It needs a normal population, or a large sample, which is the subject of [Large samples](/book/12-large-samples).

## Why the spread shrinks by the square root of n

A first guess might be that averaging $n$ observations should cut the error by a factor of $n$. It cuts it by only $\sqrt{n}$, and the reason is worth seeing.

Think about the *total* of $n$ independent observations first. For independent random variables, variances add. Each observation contributes variance $\sigma^2$, so the total has variance $n\sigma^2$ and standard deviation $\sigma\sqrt{n}$. The total's spread grows, but more slowly than $n$ itself, because some observations land above $\mu$ and some below, and they partly cancel. Dividing the total by $n$ to get the mean divides the standard deviation by $n$ as well:

$$\operatorname{SE}(\bar X) = \frac{\sigma\sqrt{n}}{n} = \frac{\sigma}{\sqrt{n}}$$

If every error pointed the same way, there would be no cancellation, and averaging would not help at all. If errors cancelled perfectly, the mean would have no error. Independent errors sit in between, and $\sqrt{n}$ is the exact amount of cancellation independence gives you.

This has a practical cost that surprises people. To halve the standard error you need four times as many observations, not twice as many. An opinion poll of 1000 people estimates a proportion near one half with a standard error of about $\sqrt{0.25/1000} \approx 0.0158$, roughly 1.6 percentage points. To bring that down to 0.8 points, the pollster needs about 4000 people. Precision gets expensive quickly, which is why sample sizes in real surveys stop where they do.

## More worked examples, including a factory control chart

**Example 1: a probability between two values.** Heights of boys in class 12 across a large state follow a normal distribution with mean 168 cm and standard deviation 7 cm. A teacher measures a random sample of 16 boys. Find the probability that the sample mean lies between 166 cm and 170 cm.

The standard error is $7/\sqrt{16} = 7/4 = 1.75$ cm. Standardise both ends:

$$z_1 = \frac{166 - 168}{1.75} \approx -1.14, \qquad z_2 = \frac{170 - 168}{1.75} \approx 1.14$$

From the table, $P(Z < 1.14) \approx 0.8729$, so the probability of landing between the two values is $2(0.8729) - 1 \approx 0.746$. Without rounding $z$ to two decimals, the answer is 0.747. About three samples in four have a mean within 2 cm of 168. Compare a single boy: the probability that one boy's height is between 166 and 170 cm is only about 0.225, because a single height uses $\sigma = 7$ rather than 1.75. That gap is the whole value of averaging.

**Example 2: choosing the sample size.** A juice-filling machine puts a normally distributed volume into each bottle, with standard deviation 8 ml. An inspector wants the sample mean to be within 2 ml of the true mean $\mu$ with probability at least 0.95. How many bottles must she measure?

She needs $P(|\bar X - \mu| < 2) \ge 0.95$. The middle 95% of a standard normal lies between $-1.96$ and $1.96$, so the condition is

$$1.96 \times \frac{8}{\sqrt{n}} \le 2 \quad\Longrightarrow\quad \sqrt{n} \ge \frac{1.96 \times 8}{2} = 7.84 \quad\Longrightarrow\quad n \ge 61.47$$

Sample sizes are whole numbers, and 61 bottles falls short, so she must measure **62 bottles**. Always round a required sample size up, never to the nearest whole number.

**Example 3: an $\bar x$ control chart.** Factories do not wait for complaints to find a faulty machine. Every hour, a worker weighs a small sample of packets, plots the sample mean on a chart, and compares it with two lines called control limits. This is a Shewhart control chart, and it is the sampling distribution of $\bar X$ put to daily use.

A tea machine fills packets with mean 500 g and standard deviation 5 g when it works properly. Each hour, 5 packets are weighed. The standard error is $5/\sqrt{5} \approx 2.236$ g, and the control limits are placed three standard errors either side of the target:

$$500 \pm 3 \times 2.236 = 493.29 \text{ g to } 506.71 \text{ g}$$

When the machine is working properly, a sample mean falls outside these limits with probability $2 \times P(Z > 3) \approx 0.0027$. That is a false alarm about once in every 370 samples, which the factory accepts. Suppose the machine drifts so that its true mean becomes 504 g. The chance that one sample mean crosses the upper limit becomes

$$P\!\left(Z > \frac{506.71 - 504}{2.236}\right) = P(Z > 1.21) \approx 0.113$$

so the chart catches the drift in about 9 hourly samples on average. The limits use $\sigma/\sqrt{n}$ and not $\sigma$. Limits drawn at $500 \pm 3 \times 5$ would almost never sound an alarm, even for a machine that had gone badly wrong.

## Degrees of freedom and the wider t-curve

The phrase "degrees of freedom" puts many students off, but the idea behind $n - 1$ is small and concrete.

Suppose three numbers have mean 6, and you are told the first two are 4 and 7. The third is then forced to be 7, because the three must add to 18. The deviations from the mean, $-2$, $+1$, and $+1$, always add to zero. Once you know any two deviations, the third is fixed. Only $n - 1$ of them are free to vary, and that count is the degrees of freedom.

The same fact explains why $S^2$ divides by $n - 1$. The sample mean $\bar x$ is the point that makes the sum of squared deviations as small as it can be. For the data 4, 7, 7, the squared deviations from $\bar x = 6$ add up to $4 + 1 + 1 = 6$. If the true mean were 5, the squared deviations from 5 would add up to $1 + 4 + 4 = 9$. Measuring spread around $\bar x$ instead of around the unknown $\mu$ always makes the sum look a little too small. Dividing by $n - 1$ instead of $n$ corrects for that on average.

When $\sigma$ is unknown and you use $S$ in its place, $S$ is itself a guess, and a guess based on few observations can be quite wrong. The t-distribution builds that extra uncertainty in with wider tails. The following table shows the value that cuts off the top 2.5% for several degrees of freedom, next to the normal value 1.96.

| Degrees of freedom | 1 | 2 | 5 | 9 | 15 | 30 | normal |
|---|---|---|---|---|---|---|---|
| Upper 2.5% point | 12.706 | 4.303 | 2.571 | 2.262 | 2.131 | 2.042 | 1.960 |

With 9 degrees of freedom, from a sample of 10, you must go 2.262 standard errors out to reach the same tail probability that 1.96 gives for a normal curve. With 30 degrees of freedom the two are close. The t-curve approaches the normal as the sample grows because $S$ becomes a steadier estimate of $\sigma$.

## Three distributions students mix up

Most errors in this chapter come from confusing three different distributions. Each one describes a different collection of numbers, as follows:

- **The population distribution** describes every individual: every bag, every house, every student. Its centre is $\mu$ and its spread is $\sigma$. You usually never see it in full.
- **The distribution of your sample** describes the $n$ values you actually recorded. Its centre is $\bar x$ and its spread is $s$. It is a rough, small copy of the population distribution, and it changes every time you sample.
- **The sampling distribution of $\bar X$** describes the means of all the samples you could have drawn. Its centre is $\mu$ and its spread is $\sigma/\sqrt{n}$. You never see it either. You work it out from theory, as in the house example.

With this list in mind, several classic confusions dissolve. "Standard deviation" and "standard error" are different quantities: the first is the spread of individuals, and the second is the spread of the sampling distribution. A bigger sample does not make the *data* less spread out. The sample standard deviation $s$ settles near $\sigma$ as $n$ grows, while the standard error shrinks. The sampling distribution is not a histogram of your data, however many observations you have.

One more point matters when a population is small. The formula $\sigma/\sqrt{n}$ assumes independent draws, which sampling with replacement gives you. Sampling *without* replacement from a small population, such as 10 students chosen from a class of 40, makes the standard error somewhat smaller than $\sigma/\sqrt{n}$, because you cannot pick the same extreme student twice. When the population is very large compared with the sample, the difference is too small to matter.

## Try it yourself

Work each question before reading the answers after the list:

1. Waiting times at a bank counter are normal with standard deviation 12 minutes. For a random sample of 36 customers, find the standard error of the mean waiting time, and the probability that the sample mean exceeds the true mean by more than 3 minutes.
2. With 25 observations the standard error of a mean is 3. How many observations give a standard error of 1.5? How many give 1?
3. Five readings have mean 10, and four of them are 8, 12, 9, and 11. What is the fifth reading, and how many of the five deviations from the mean are free to vary?
4. A company claims its batteries last 21 hours on average. A sample of 9 batteries, from a normal population, gives $\bar x = 20.5$ hours and $s = 1.5$ hours. Compute $T$ and say whether the claim looks doubtful.
5. The tea factory in example 3 starts weighing 20 packets an hour instead of 5. What are the control limits?

**Answers.**

1. $\operatorname{SE} = 12/\sqrt{36} = 2$ minutes. Then $P(\bar X - \mu > 3) = P(Z > 1.5) \approx 0.0668$, about 7%.
2. The standard error is $\sigma/\sqrt{n}$, so $\sigma = 3 \times 5 = 15$. A standard error of 1.5 needs $\sqrt{n} = 10$, so 100 observations. A standard error of 1 needs $\sqrt{n} = 15$, so 225 observations.
3. The five readings add to 50, and the four known ones add to 40, so the fifth is 10. Four deviations are free, which is $n - 1$.
4. $T = (20.5 - 21)/(1.5/\sqrt{9}) = -0.5/0.5 = -1$, with 8 degrees of freedom. The upper 2.5% point of $t_8$ is 2.306, and $|T| = 1$ is well inside $\pm 2.306$. This sample gives no strong reason to doubt the claim.
5. The standard error is $5/\sqrt{20} \approx 1.118$ g, so the limits are $500 \pm 3.354$, from about 496.65 g to 503.35 g. Larger hourly samples give tighter limits, so smaller drifts are caught.

## Further reading

- [OpenStax Introductory Statistics, chapter 7](https://openstax.org/books/introductory-statistics-2e/pages/7-introduction). A free textbook chapter on the sampling distribution of the mean and of sums, with many more practice problems at this level.
- [Penn State STAT 414 online notes](https://online.stat.psu.edu/stat414/). The lessons on sampling distributions show the sample mean's centre and spread worked out for several populations, one step up from this page.
- [MIT OCW 18.05, Introduction to Probability and Statistics](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/). The class readings on the t-distribution and on standard error are short, clear, and pitched between school and university.
- [NIST e-Handbook of Statistical Methods, section on control charts](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc32.htm). How industry uses $\bar x$ charts in practice, including how the limits are set when $\sigma$ has to be estimated.
