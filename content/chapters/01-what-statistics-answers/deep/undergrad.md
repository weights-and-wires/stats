---
tier: undergrad
minutes: 24
sources:
  - title: "Penn State STAT 506, Sampling Theory and Methods, lesson 1: estimating the mean and total under SRS"
    url: "https://online.stat.psu.edu/stat506/Lesson01.html"
  - title: "Penn State STAT 506, lesson 6: stratified sampling"
    url: "https://online.stat.psu.edu/stat506/Lesson06.html"
  - title: "Penn State STAT 506, lesson 7: cluster and systematic sampling"
    url: "https://online.stat.psu.edu/stat506/Lesson07.html"
  - title: "MIT OCW 18.05, Introduction to Probability and Statistics"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/"
  - title: "OpenIntro Statistics, 4th edition, section 1.3: sampling principles and strategies"
    url: "https://github.com/OpenIntroStat/openintro-statistics"
---

## Deriving the finite population correction

The core tier stated that sampling $n$ units without replacement from $N$
multiplies $\sigma^2/n$ by $(N-n)/(N-1)$. The derivation is short once you
write the sample mean in terms of indicators, and it shows exactly where the
negative dependence comes from.

Fix the population values $y_1,\dots,y_N$. They are constants. Let $I_j = 1$ if
unit $j$ is in the sample and $I_j = 0$ otherwise. Under simple random sampling
without replacement, every subset of size $n$ is equally likely, so the sample
mean is

$$\bar y = \frac{1}{n}\sum_{j=1}^{N} I_j y_j$$

and all the randomness sits in the indicators. Two probabilities do all the
work:

$$P(I_j = 1) = \frac{n}{N}, \qquad P(I_j = 1, I_k = 1) = \frac{n(n-1)}{N(N-1)} \quad (j \neq k)$$

The first holds because $j$ is in $\binom{N-1}{n-1}$ of the $\binom{N}{n}$
subsets. The second holds because the pair is in $\binom{N-2}{n-2}$ of them.
From these,

$$\operatorname{Var}(I_j) = \frac{n}{N}\left(1 - \frac{n}{N}\right), \qquad \operatorname{Cov}(I_j, I_k) = \frac{n(n-1)}{N(N-1)} - \frac{n^2}{N^2} = -\frac{n(N-n)}{N^2(N-1)}$$

The covariance is negative. Including unit $j$ uses up a slot, which makes
including unit $k$ slightly less likely.

Unbiasedness follows from linearity: $\mathbb{E}[\bar y] = n^{-1}\sum_j (n/N)
y_j = \bar Y$, where $\bar Y$ is the population mean. For the variance, centre
the values first. Write $d_j = y_j - \bar Y$. Subtracting the constant $\bar Y$
from every unit shifts $\bar y$ by the same constant, so the variance is
unchanged, and the centred values satisfy $\sum_j d_j = 0$. That constraint
gives $\sum_{j \neq k} d_j d_k = (\sum_j d_j)^2 - \sum_j d_j^2 = -\sum_j d_j^2$.
Then

$$\operatorname{Var}(\bar y) = \frac{1}{n^2}\left[\operatorname{Var}(I_1)\sum_j d_j^2 + \operatorname{Cov}(I_1, I_2)\sum_{j \neq k} d_j d_k\right] = \frac{1}{n^2}\big[\operatorname{Var}(I_1) - \operatorname{Cov}(I_1, I_2)\big]\sum_j d_j^2$$

The bracket simplifies:

$$\operatorname{Var}(I_1) - \operatorname{Cov}(I_1, I_2) = \frac{n(N-n)}{N^2}\left(1 + \frac{1}{N-1}\right) = \frac{n(N-n)}{N(N-1)}$$

Write $\sigma^2 = N^{-1}\sum_j d_j^2$ for the population variance with divisor
$N$, and the result is

$$\operatorname{Var}(\bar y) = \frac{\sigma^2}{n}\cdot\frac{N-n}{N-1}$$

Two checks confirm it. At $n = 1$ the factor is 1, and one draw has variance
$\sigma^2$. At $n = N$ the factor is 0, because a census has no sampling error.
Survey texts often write the same result as $(1 - n/N)\,S_y^2/n$, where
$S_y^2 = \sum_j d_j^2/(N-1)$ is the population variance with divisor $N - 1$.
The two forms are equal. Both factors, $(N-n)/(N-1)$ in the first form and
$1 - n/N$ in the second, are called the finite population correction.

The formula needs $S_y^2$, which you do not know. The sample variance $s^2$,
with divisor $n - 1$, estimates it without bias, and a pairing argument shows
why without any algebra on indicators. For any list of $m$ numbers, the
variance with divisor $m - 1$ equals the average of $(y_i - y_j)^2/2$ over all
$\binom{m}{2}$ pairs. [Summarising one variable](/book/02-summarising-one-variable)
proves that identity in its deeper sections. Apply it twice. The sample
variance $s^2$ is the average of $(y_i - y_j)^2/2$ over pairs inside the
sample. Under simple random sampling, every pair of population units is equally
likely to be a pair inside the sample, so the expected value of that average is
the average over all population pairs, which is $S_y^2$. Hence
$\mathbb{E}[s^2] = S_y^2$, and $(1 - n/N)\,s^2/n$ is an unbiased estimate of
$\operatorname{Var}(\bar y)$.

## Sample size for a proportion, and why the population barely matters

A proportion is the mean of 0-and-1 values, whose population variance is
$p(1-p)$. The previous section gives

$$\operatorname{Var}(\hat p) = \frac{p(1-p)}{n}\cdot\frac{N-n}{N-1}$$

A survey designer wants the estimate within $\pm e$ with about 95% confidence,
which by the normal approximation of [Large samples](/book/12-large-samples)
means $z_{0.025}\sqrt{\operatorname{Var}(\hat p)} = e$, with
$z_{0.025} \approx 1.96$. Ignore the correction first and solve for
$n_0 = z_{0.025}^2\, p(1-p)/e^2$. Then put the correction back:

$$\frac{p(1-p)}{n}\cdot\frac{N-n}{N-1} = \frac{p(1-p)}{n_0} \quad\Longrightarrow\quad n = \frac{n_0 N}{N - 1 + n_0}$$

With $e = 0.03$ and the worst case $p = 0.5$, $n_0 \approx 1067$. The
following table shows the required $n$ for several population sizes:

| Population size $N$ | Required sample size $n$ |
|---|---|
| 2,000 | 697 |
| 20,000 | 1,014 |
| 200,000 | 1,062 |
| 1.4 billion | 1,068 |

Each $n$ is rounded up. Past a population of a few hundred thousand, the
population size has no practical effect. A national poll of India and a poll of
one city need the same sample for the same precision, provided both samples are
random. The correction matters only when the sample is a noticeable fraction of
the population, such as a survey of a 2,000-student college.

## Neyman allocation, derived

The core tier showed that stratification cuts variance. It left open how to
split the sample across strata. Suppose the population splits into $H$ strata
with weights $W_h$ (the fraction of the population in stratum $h$), stratum
standard deviations $S_h$, and a sample of $n_h$ from stratum $h$. For large
strata the stratified estimator $\bar y_{\text{st}} = \sum_h W_h \bar y_h$ has
variance

$$V(n_1,\dots,n_H) = \sum_{h=1}^{H} \frac{W_h^2 S_h^2}{n_h}$$

and you want to minimise it subject to $\sum_h n_h = n$. The Cauchy-Schwarz
inequality does it in one line:

$$\left(\sum_h W_h S_h\right)^2 = \left(\sum_h \frac{W_h S_h}{\sqrt{n_h}}\cdot\sqrt{n_h}\right)^2 \le \left(\sum_h \frac{W_h^2 S_h^2}{n_h}\right)\left(\sum_h n_h\right) = V \cdot n$$

So $V \ge (\sum_h W_h S_h)^2/n$ for every allocation. Equality in
Cauchy-Schwarz holds when the two vectors are proportional, that is when
$W_h S_h/\sqrt{n_h} \propto \sqrt{n_h}$, which gives **Neyman allocation**:

$$n_h = n\,\frac{W_h S_h}{\sum_k W_k S_k}$$

Sample more heavily where the stratum is large and where it is variable.

Three designs are worth comparing, and the comparison gives an exact
decomposition. Write $\mu_h$ for the stratum means, $\mu = \sum_h W_h \mu_h$,
and $\bar S = \sum_h W_h S_h$. For large strata, the population variance splits
into within and between parts:

$$\sigma^2 = \sum_h W_h S_h^2 + \sum_h W_h(\mu_h - \mu)^2$$

Then

$$n\,V_{\text{SRS}} - n\,V_{\text{prop}} = \sum_h W_h(\mu_h - \mu)^2, \qquad n\,V_{\text{prop}} - n\,V_{\text{Neyman}} = \sum_h W_h (S_h - \bar S)^2$$

where proportional allocation takes $n_h = nW_h$ and so has variance
$\sum_h W_h S_h^2/n$. The first gap is the variance *between* stratum means,
which any stratification removes. The second is the variance *of the stratum
standard deviations*, which only Neyman allocation removes. If the strata are
equally variable, proportional allocation is already optimal.

For a worked instance, take a university with four equal year groups, so
$W_h = 0.25$, with mean weekly study hours 12, 14, 17, and 21, and standard
deviations 2, 3, 4, and 5 hours. Then $\mu = 16$, the between-strata variance
is 11.5, the within-strata variance is 13.5, and $\sigma^2 = 25$. With
$n = 144$, the standard errors are as follows:

| Design | Variance of the estimate | Standard error (hours) |
|---|---|---|
| Simple random sample | $25/144 = 0.174$ | 0.417 |
| Proportional allocation, 36 per year | $13.5/144 = 0.094$ | 0.306 |
| Neyman allocation, 21, 31, 41, 51 | $3.5^2/144 = 0.085$ | 0.292 |

Stratifying at all buys most of the gain here, because the year means differ a
lot. Neyman allocation adds a little more, because the standard deviations
differ only moderately.

## Clustering and the design effect

Cluster sampling breaks the independence the core tier's formula needs, in the
direction that makes a study overconfident. Suppose you sample $k$ schools at
random and measure all $m$ students in each, so $n = km$. Model each student's
value as having variance $\sigma^2$ and correlation $\rho$ with every other
student in the same school, and zero correlation across schools. The
correlation $\rho$ is the **intraclass correlation**. The mean of one school's
$m$ students has variance

$$\frac{1}{m^2}\left[m\sigma^2 + m(m-1)\rho\sigma^2\right] = \frac{\sigma^2}{m}\big[1 + (m-1)\rho\big]$$

and averaging $k$ independent schools divides this by $k$:

$$\operatorname{Var}(\bar y) = \frac{\sigma^2}{n}\big[1 + (m-1)\rho\big]$$

The factor $1 + (m-1)\rho$ is the **design effect**. Dividing $n$ by it gives
the **effective sample size**, the number of independent observations the
clustered sample is worth.

Take 30 schools with 20 students each, 600 students in all, and $\rho = 0.1$.
The design effect is $1 + 19 \times 0.1 = 2.9$, and the effective sample size is
$600/2.9 \approx 207$. An analysis that treats the 600 as independent reports a
standard error too small by a factor of $\sqrt{2.9} \approx 1.7$. A modest
correlation of 0.1 does this much damage because it is multiplied by $m - 1 =
19$. The same formula governs repeated measurements on one person, pupils in
one classroom, and questions about one passage in a benchmark.

The model also sets a floor on $\rho$. A variance cannot be negative, so
$1 + (m-1)\rho \ge 0$, which forces $\rho \ge -1/(m-1)$. Negative intraclass
correlation is possible but bounded, and it is rare in practice.

### Systematic sampling and a hidden period

Systematic sampling, which takes every $k$th unit after a random start, is the
opposite case: one random number chooses the whole sample. That makes it a
cluster sample with a single cluster, and its variance depends entirely on how
the list is ordered.

Take a shop's daily sales over 52 weeks, 364 days, where every week repeats
the pattern 20, 22, 21, 23, 30, 45, and 50 thousand rupees from Monday to
Sunday. The true daily mean is about 30.14. With $k = 7$ and a random start,
the sample is 52 copies of one weekday, so the estimate is 20, 22, 21, 23, 30,
45, or 50, each with probability $1/7$. Its standard error is 11.5, the
standard deviation of a single day. Fifty-two observations are worth one. With
$k = 5$, the 72 or 73 sampled days, depending on the start, cycle through every weekday almost equally, and
the five possible estimates run from 30.01 to 30.30, a standard error of about
0.10. A simple random sample of 73 days would have a standard error of about
1.2. The same design is either twelve times better than random sampling or ten
times worse, depending on whether $k$ shares a period with the list.

## Simulating bias against sampling error

The core tier's claim that bias survives any sample size is easiest to believe
when you watch it happen. The following script builds a skewed population of
12,000 study-hour values, then compares simple random samples against samples
from a frame that misses the top 10% of the population:

```python
import numpy as np

rng = np.random.default_rng(1)
N = 12_000
hours = rng.gamma(shape=4, scale=4, size=N)           # a skewed population
mu, sigma = hours.mean(), hours.std()                  # std divides by N
reachable = hours < np.quantile(hours, 0.9)            # the frame misses the top 10%

for n in (100, 400, 1600):
    srs = [rng.choice(hours, n, replace=False).mean() for _ in range(4000)]
    bad = [rng.choice(hours[reachable], n, replace=False).mean() for _ in range(4000)]
    fpc_se = sigma / np.sqrt(n) * np.sqrt((N - n) / (N - 1))
    print(n, round(np.std(srs), 3), round(fpc_se, 3),
          round(np.mean(bad) - mu, 3), round(np.std(bad), 3))
```

The output looks like the following table, where the population has
$\mu \approx 15.9$ and $\sigma \approx 8.0$:

| $n$ | Simulated SE, random frame | Formula SE | Bias, bad frame | SE, bad frame |
|---|---|---|---|---|
| 100 | 0.800 | 0.794 | $-1.85$ | 0.573 |
| 400 | 0.392 | 0.392 | $-1.84$ | 0.282 |
| 1,600 | 0.188 | 0.186 | $-1.85$ | 0.131 |

Three things stand out. The simulated standard error matches the finite
population formula to within simulation noise. The bad frame's bias sits at
about $-1.85$ hours at every sample size. And the bad frame's standard error
is *smaller* than the random frame's, because cutting off the top tail also
cuts variance. A biased design can look more precise than an honest one, which
is exactly how a large convenience sample persuades people.

## How this chapter feeds the rest of the book

The objects defined here return in almost every later chapter, and knowing
where helps you read this one.

- [Summarising one variable](/book/02-summarising-one-variable) treats the sample
  mean, variance, and quantiles as estimators of population quantities, and
  derives why the sample variance divides by $n - 1$.
- [Sampling distributions](/book/11-sampling-distributions) computes the whole
  distribution of $\bar X$, not only its mean and variance.
- [Large samples](/book/12-large-samples) supplies the normal approximation that
  turned the standard error into a 95% margin in the sample size formula.
- [What makes an estimator good](/book/13-what-makes-an-estimator-good) builds on
  the bias and variance split, and shows cases where accepting a little bias
  lowers the mean squared error.
- [Causal questions](/book/26-causal-questions) uses the same device as random
  sampling, randomisation, to assign treatments instead of to select units. The
  indicator argument in the first section is the argument that makes a
  randomised experiment's difference in means unbiased.

## Further reading

- [Penn State STAT 506, lesson 1](https://online.stat.psu.edu/stat506/Lesson01.html).
  Open course notes on estimating a mean and a total under simple random
  sampling, with the finite population correction and its estimator.
- [Penn State STAT 506, lesson 6](https://online.stat.psu.edu/stat506/Lesson06.html).
  Stratified sampling, including optimal allocation when sampling costs differ
  across strata, which generalises the Neyman result here.
- [Penn State STAT 506, lesson 7](https://online.stat.psu.edu/stat506/Lesson07.html).
  Cluster and systematic sampling, and how to estimate the variance when units
  arrive in groups.
- [MIT OCW 18.05](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/).
  A full first course in probability and statistics whose readings on
  expectation, variance, and the central limit theorem support every
  derivation in this section.
- [OpenIntro Statistics, section 1.3](https://github.com/OpenIntroStat/openintro-statistics).
  A readable account of sampling strategies and their failure modes, useful for
  examples to set beside the algebra.
