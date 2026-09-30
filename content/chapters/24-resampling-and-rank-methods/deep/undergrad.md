---
tier: undergrad
minutes: 25
sources:
  - title: "Wasserman, All of Statistics, chapter 8 (the bootstrap) and chapter 10 (hypothesis testing)"
    url: "https://www.stat.cmu.edu/~larry/all-of-statistics/"
  - title: "Hesterberg (2015), What teachers should know about the bootstrap"
    url: "https://arxiv.org/abs/1411.5279"
  - title: "Efron (1979), Bootstrap methods: another look at the jackknife, Annals of Statistics 7(1)"
    url: "https://doi.org/10.1214/aos/1176344552"
  - title: "OpenIntro, Introduction to Modern Statistics (2e), chapter 11: Hypothesis testing with randomization"
    url: "https://openintro-ims.netlify.app/foundations-randomization"
  - title: "MIT OCW 18.05, Introduction to probability and statistics (Spring 2022), bootstrap readings"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/"
---

The core tier stated that the permutation p-value is exact, gave the rank
tests' null distributions as known, and showed the bootstrap failing for a
maximum. This page proves the exactness, including the version with random
relabellings that software runs. It derives the mean and variance of the rank
statistics, builds a case where the rank-sum test and the $t$ test disagree
about equal means, checks the bootstrap against a case with a known answer, and
reproduces the maximum's failure in code alongside two repairs.

## Why the permutation p-value is exact, including the Monte Carlo version

Fix the multiset of $n$ observed values. Let $G$ be the set of
$M = \binom{n}{n_1}$ ways to assign $n_1$ of them to group one, and let
$T_g$ be the test statistic under assignment $g$. Under the sharp null,
exchangeability makes the observed assignment a uniform draw from $G$. So
$T_{\text{obs}} = T_{g_0}$ for a uniformly random $g_0$. Large values of $T$
count as evidence, and the p-value is
$p = \#\{g : T_g \ge T_{\text{obs}}\}/M$.

**Claim.** $P_{H_0}(p \le \alpha) \le \alpha$ for every $\alpha$ and every $n$.

*Proof.* Let $k = \lfloor\alpha M\rfloor$. The event $p \le \alpha$ says at most
$k$ assignments have $T_g \ge T_{\text{obs}}$. Call an assignment $g$ *high* if
at most $k$ assignments have a statistic at least $T_g$. There are at most $k$
high assignments. If there were $k + 1$, take the one among them with the
smallest statistic. All $k + 1$ high assignments have statistics at least as
large as it, so it would not be high. Since $g_0$ is uniform on $G$,
$P(p \le \alpha) = P(g_0 \text{ is high}) \le k/M \le \alpha$. $\square$

Ties can only make the test more conservative. Nothing in the proof uses the shape of
the data's distribution, or any limit.

**When $M$ is too large to list.** Software draws $B$ assignments
$g_1, \dots, g_B$ independently and uniformly from $G$ and reports

$$\hat p = \frac{1 + \#\{b : T_{g_b} \ge T_{\text{obs}}\}}{B + 1}$$

This is also exactly valid, for every $B$. Under the null, $g_0, g_1, \dots, g_B$
are $B + 1$ independent uniform draws from $G$, so the $B + 1$ statistics are
exchangeable. The same counting argument, applied to those $B + 1$ values
instead of all $M$, gives $P(\hat p \le \alpha) \le \alpha$. The "$1 +$" is the
observed assignment counting itself, and it matters. Drop it and use
$\tilde p = \#\{b : T_{g_b} \ge T_{\text{obs}}\}/B$ instead. For a
continuous statistic, the number of draws at or above $T_{\text{obs}}$ is
uniform on $\{0, 1, \dots, B\}$ under the null, so
$P(\tilde p \le \alpha) = (\lfloor\alpha B\rfloor + 1)/(B + 1)$, which
exceeds $\alpha$ whenever $\alpha B$ is a whole number. At $B = 1000$ and
$\alpha = 0.05$ it is $51/1001 \approx 0.051$. The excess is small, but the
test is no longer exact. With $B = 999$, the smallest reportable p-value is
$0.001$.

**A test you already know.** Fisher's exact test for a two-by-two table, from
[counts and categories](/book/20-counts-and-categories), is this permutation
test. The statistic is the count in one cell, and the fraction of assignments
giving each count is the hypergeometric probability. The lady tasting tea on
the school page is the same calculation.

**When exchangeability fails.** Exactness needs the sharp null, not merely
equal means. Take group one with $n_1 = 10$ observations from $N(0, 4^2)$ and
group two with $n_2 = 40$ from $N(0, 1)$. The means are equal, but the labels
carry information about spread, so the observations are not exchangeable. In
4,000 simulated datasets, a permutation test on the difference in means, with
499 random assignments each, rejected at the nominal 5% level 31% of the time.
The small group has the large variance, and the permutation distribution,
which pools the two groups, badly understates how variable its mean is. The
postgraduate tier derives the limiting size of this test, and shows that
permuting a studentised statistic repairs it.

## The null distributions of the rank statistics, derived

**Rank-sum.** Pool the $n = n_1 + n_2$ observations, assume no ties, and let
$W$ be the sum of group one's ranks. Under the null the ranks of group one are
a simple random sample of size $n_1$ drawn without replacement from
$\{1, \dots, n\}$. Each rank $R$ has mean $(n+1)/2$ and variance
$(n^2 - 1)/12$, the mean and variance of a uniform draw from $\{1, \dots, n\}$.
So $\mathbb{E}W = n_1(n+1)/2$.

For the variance, two distinct ranks $R_i, R_j$ in the sample have a common
covariance $c$. The sum of *all* $n$ ranks is the constant $n(n+1)/2$, so

$$0 = \operatorname{Var}\left(\sum_{i=1}^n R_i\right) = n\operatorname{Var}(R) + n(n-1)c \quad\Longrightarrow\quad c = -\frac{\operatorname{Var}(R)}{n-1} = -\frac{n+1}{12}$$

Then

$$\operatorname{Var}W = n_1\frac{n^2-1}{12} - n_1(n_1 - 1)\frac{n+1}{12} = \frac{n_1(n+1)}{12}\bigl[(n-1) - (n_1-1)\bigr] = \frac{n_1n_2(n+1)}{12}$$

The Mann-Whitney statistic $U = W - n_1(n_1+1)/2$ counts the pairs in which the
group-one value is larger, and $U/(n_1n_2)$ estimates $P(X > Y)$.

For the school page's sleep data, $n_1 = n_2 = 4$, the no-screens ranks are 6,
7, 4, and 8, so $W = 25$ and $U = 15$. The null mean is $18$ and the variance is
$4 \times 4 \times 9/12 = 12$. A normal approximation with a continuity
correction gives $z = (25 - 0.5 - 18)/\sqrt{12} \approx 1.88$ and a one-sided
p-value of $0.030$. The exact value, by counting the 70 splits, is
$2/70 \approx 0.029$. A one-sided pooled two-sample $t$ test on the same data
gives $0.014$, smaller because it uses the sizes of the gaps.

**Signed-rank.** For $m$ nonzero paired differences, rank the $|D_i|$ and let
$T^+$ be the sum of the ranks of the positive differences. Under the null of a
distribution symmetric about zero, the sign of each difference is independent
of its size and is positive with probability $\frac12$. So
$T^+ = \sum_{r=1}^m r\,I_r$ with $I_r$ independent Bernoulli$(\frac12)$, giving

$$\mathbb{E}T^+ = \frac12\sum_{r=1}^m r = \frac{m(m+1)}{4}, \qquad \operatorname{Var}T^+ = \frac14\sum_{r=1}^m r^2 = \frac{m(m+1)(2m+1)}{24}$$

For $m = 10$ these are $27.5$ and $96.25$. Here the independence is exact, not
approximate, which is why the signed-rank calculation is simpler than the
rank-sum one.

**Ties.** Tied values get the average of the ranks they span. The mean of $W$
is unchanged, and the variance shrinks to
$\frac{n_1n_2}{12}\left[(n+1) - \frac{\sum_j(t_j^3 - t_j)}{n(n-1)}\right]$, where
$t_j$ is the size of the $j$-th group of tied values. The exact permutation
distribution with midranks is still valid, because the proof in the previous
section never needed distinct values.

## What a rank test detects, and where it parts from the t test

The rank-sum test's statistic estimates $P(X > Y)$, and the test is sensitive to
departures of that probability from $\frac12$. It is not a test of equal means,
and it is not a test of equal medians. A concrete case shows the difference.

Let $X \sim \text{Exponential}(1)$ and $Y \sim N(1, 0.1^2)$. Both have mean 1.
But $P(X > Y) = \mathbb{E}[e^{-Y}] = e^{-1 + 0.005} \approx 0.370$, far from
$\frac12$, because the exponential puts most of its mass below 1 and balances
the mean with a long right tail. In 4,000 simulated experiments with 40
observations per group, the rank-sum test rejected at the 5% level 52% of the
time. Welch's $t$ test, which does test equal means, rejected 7% of the time,
close to its nominal 5%, with the excess coming from the exponential's skew at
this sample size. Both tests behaved correctly. They were answering different
questions. A significant rank-sum result says values from one population tend
to be smaller, not that the means differ.

**The estimate that goes with the test.** The rank-sum test inverts to the
**Hodges-Lehmann estimator** of a shift: the median of all $n_1n_2$ pairwise
differences $X_i - Y_j$. For the sleep data the 16 differences have median
1.2 hours, against a difference in means of 1.125. Like the test, it moves by
at most a bounded amount if one value is replaced by an arbitrarily large one.

**What the rank test costs and saves.** The following table shows the
proportion of 4,000 simulated experiments in which each test rejected, with 20
observations per group and a true shift of 0.8:

| Population | $t$ test | Rank-sum test |
|---|---|---|
| Normal | 0.70 | 0.67 |
| $t$ with 2 degrees of freedom | 0.24 | 0.40 |
| Normal, 10% contaminated by $N(0, 5^2)$ | 0.35 | 0.54 |

Under normality the rank test loses a little power. Under heavy tails it gains
a great deal, because a few extreme values inflate the $t$ test's standard
error, while one value, however extreme, can change the Mann-Whitney count,
and so the rank sum, by at most the size of the other group. The postgraduate tier
turns these rows into limits and proves that the loss in the first row is
close to the worst possible.

## The bootstrap where you can check it by hand

For the sample mean, the bootstrap distribution can be computed exactly, so you
can see what it gets right and what it gets slightly wrong.

A bootstrap resample is $n$ independent draws from $\hat F_n$. One draw has
mean $\bar x$ and variance $\hat\sigma^2 = \frac1n\sum(x_i - \bar x)^2$, the
plug-in variance, which divides by $n$. So

$$\mathbb{E}^*\bar X^* = \bar x, \qquad \operatorname{Var}^*\bar X^* = \frac{\hat\sigma^2}{n} = \frac{n-1}{n}\cdot\frac{S^2}{n}$$

where the star means probability over resampling with the data held fixed. The
ideal bootstrap standard error of the mean is $\sqrt{(n-1)/n}$ times the
textbook $S/\sqrt n$. For the five values 3.1, 4.7, 2.2, 5.9, and 4.0, it is
0.571 against 0.638, smaller by the factor $\sqrt{4/5} \approx 0.894$. The
bootstrap targets the plug-in answer, and the plug-in answer is slightly
optimistic in small samples. For the mean you can fix this by hand. For a
median or a correlation there is no textbook formula, and the plug-in answer
is the best you have.

**Bias estimation works the same way.** The plug-in variance of a resample has
$\mathbb{E}^*\hat\sigma^{*2} = \frac{n-1}{n}\hat\sigma^2$, since the plug-in
variance of $n$ independent draws has expectation $\frac{n-1}{n}$ times the
variance of the distribution drawn from. The bootstrap estimate of bias is
therefore $\mathbb{E}^*\hat\sigma^{*2} - \hat\sigma^2 = -\hat\sigma^2/n$, and
the bias-corrected estimator is $\hat\sigma^2(1 + 1/n)$. The exactly unbiased
$S^2$ is $\hat\sigma^2(1 + 1/(n-1))$. The bootstrap has removed the leading
term of the bias without being told any formula.

**How large $B$ needs to be, in numbers.** With $B$ random resamples, the
estimated standard error has a coefficient of variation of about
$1/\sqrt{2B}$ when the bootstrap distribution is close to normal: 5% for
$B = 200$ and 2.2% for $B = 1000$. Interval endpoints are harder. The Monte
Carlo standard deviation of an estimated 2.5% quantile is about
$\sqrt{0.025 \times 0.975/B}/f$, where $f$ is the bootstrap density at that
quantile. For a normal-shaped bootstrap distribution with standard deviation
$s$, that is about $2.67s/\sqrt B$: $0.085s$ at $B = 1000$ and $0.027s$ at
$B = 10{,}000$. This is why an interval needs ten times the resamples a
standard error does.

**Percentile against basic on skewed data.** The core tier motivated the basic
interval as a correction for skew. On the mean of exponential data with
$n = 20$, which is strongly right-skewed, a simulation of 20,000 samples with
999 resamples each gave the following nominal-95% coverages:

| Interval | Upper bound | Lower bound | Two-sided |
|---|---|---|---|
| Percentile | 0.883 | 0.967 | 0.902 |
| Basic | 0.863 | 0.977 | 0.884 |

The basic interval is worse here, in the tail that matters. Reflecting the
bootstrap quantiles through $\hat\theta$ is right when the spread of
$\hat\theta - \theta$ does not depend on $\theta$. For exponential data the
standard deviation is proportional to the mean, so samples with a low
$\bar x$ also have a narrow bootstrap distribution, and reflecting it moves
the upper limit too little. Neither interval accounts for that link between
level and spread. Studentising does, and the postgraduate tier shows that the
bootstrap-$t$ upper bound on the same data comes much closer to 0.95.

## The uniform maximum made visible, and two repairs

The core tier showed that resampling cannot reproduce the law of
$n(\theta - X_{(n)})$ for a uniform sample, which is close to
$\text{Exponential}(1)$ with median $\ln 2 \approx 0.693$ and 90th percentile
$\ln 10 \approx 2.303$. The following code compares the true distribution with
the naive bootstrap and two repairs, for $n = 500$ and $\theta = 1$:

```python
import numpy as np

rng = np.random.default_rng(1)
theta, n, B, m = 1.0, 500, 20000, 25
x = rng.uniform(0, theta, size=n)
top = x.max()

true = n * (theta - rng.uniform(0, theta, size=(B, n)).max(axis=1))
naive = n * (top - rng.choice(x, size=(B, n)).max(axis=1))
param = n * (top - rng.uniform(0, top, size=(B, n)).max(axis=1))
m_of_n = m * (top - rng.choice(x, size=(B, m)).max(axis=1))

for name, s in [("true", true), ("naive", naive),
                ("parametric", param), ("m-out-of-n", m_of_n)]:
    print(name, np.mean(s == 0), np.median(s), np.quantile(s, 0.9))
```

The following table shows the output for this sample:

| Method | $P(\text{statistic} = 0)$ | Median | 90th percentile |
|---|---|---|---|
| True sampling distribution | 0.000 | 0.684 | 2.29 |
| Naive bootstrap | 0.636 | 0.000 | 3.67 |
| Parametric bootstrap | 0.000 | 0.688 | 2.30 |
| $m$-out-of-$n$ bootstrap, $m = 25$ | 0.049 | 0.809 | 2.09 |

The naive bootstrap puts 64% of its mass at zero, the $1 - e^{-1}$ of the core
tier, and its upper tail depends on the accident of the gap between the two
largest observations. Two repairs work.

- **The parametric bootstrap** resamples from the fitted model,
  $\text{Uniform}(0, X_{(n)})$, instead of from $\hat F_n$. The fitted model
  has no atom at its maximum, and it reproduces the true distribution closely.
  The price is trusting the model.
- **The $m$-out-of-$n$ bootstrap** draws resamples of size $m$ much smaller
  than $n$ and scales by $m$. The chance that a resample contains the sample
  maximum is $1 - (1 - 1/n)^m$, which is about 0.049 for $m = 25$ and falls to
  zero when $m/n \to 0$. It needs no model, and it pays with a noisier answer
  and a choice of $m$.

A different failure has the same flavour. For a stationary autoregressive
series with lag-one correlation $\rho$, the variance of the sample mean is
approximately $\sigma^2(1+\rho)/((1-\rho)n)$, while resampling single points
targets $\sigma^2/n$. At $\rho = 0.5$ the naive bootstrap understates the
variance by a factor of 3 and the standard error by $\sqrt3 \approx 1.73$. The
block bootstrap, which resamples runs of consecutive points, is the repair,
and [data in time](/book/27-data-in-time) develops the dependence it keeps.

The resampling ideas on this page reappear in the next chapter: cross-validation
in [model selection and regularisation](/book/25-model-selection-and-regularisation)
resamples to estimate prediction error, and the permutation idea extends to
the many-test corrections of [many tests at once](/book/21-many-tests-at-once),
where permuting labels once and recording the largest of many statistics
gives a family-wise error correction that adapts to the correlation between
the tests.

## Further reading

- [Wasserman, All of Statistics](https://www.stat.cmu.edu/~larry/all-of-statistics/).
  Chapter 8 covers the bootstrap with the plug-in principle at this page's
  level, and chapter 10 includes permutation tests. Concise and precise.
- [Hesterberg, What teachers should know about the bootstrap](https://arxiv.org/abs/1411.5279).
  A long, careful survey of what the percentile, basic, and bootstrap-$t$
  intervals get right and wrong in small samples, with simulations.
- [Efron (1979), Bootstrap methods: another look at the jackknife](https://doi.org/10.1214/aos/1176344552).
  The paper that introduced the bootstrap. Its first sections are readable
  with this page in hand and show the plug-in idea in its original form.
- [OpenIntro, Hypothesis testing with randomization](https://openintro-ims.netlify.app/foundations-randomization).
  Worked randomisation tests on real studies, a good source of datasets to try
  the Monte Carlo p-value formula on.
