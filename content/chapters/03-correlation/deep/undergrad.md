---
tier: undergrad
minutes: 24
sources:
  - title: "MIT 18.05 Introduction to Probability and Statistics, class 7 reading: covariance and correlation"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class07-prep-b_pdf/"
  - title: "Fisher (1915), Frequency distribution of the values of the correlation coefficient in samples from an indefinitely large population"
    url: "https://doi.org/10.2307/2331838"
  - title: "Wasserman, All of Statistics"
    url: "https://www.stat.cmu.edu/~larry/all-of-statistics/"
  - title: "NCERT Statistics for Economics, class 11, chapter 6: Correlation"
    url: "https://ncert.nic.in/textbook/pdf/kest106.pdf"
---

## The sample coefficient as a cosine

The core tier proved $|\rho| \le 1$ for random variables. The sample
coefficient $r$ obeys the same bound for a reason you can see in
$\mathbb{R}^n$. Stack the centred data into two vectors,

$$\mathbf{u} = (x_1 - \bar x, \dots, x_n - \bar x)^\top, \qquad \mathbf{v} = (y_1 - \bar y, \dots, y_n - \bar y)^\top.$$

Then $S_{xy} = \mathbf{u}^\top\mathbf{v}$, $S_{xx} = \lVert\mathbf{u}\rVert^2$,
and $S_{yy} = \lVert\mathbf{v}\rVert^2$, so

$$r = \frac{S_{xy}}{\sqrt{S_{xx}S_{yy}}} = \frac{\mathbf{u}^\top\mathbf{v}}{\lVert\mathbf{u}\rVert\,\lVert\mathbf{v}\rVert} = \cos\theta,$$

where $\theta$ is the angle between the two centred data vectors. The
Cauchy-Schwarz inequality in $\mathbb{R}^n$ gives $|r| \le 1$, with equality
exactly when $\mathbf{v} = c\,\mathbf{u}$ for some $c \neq 0$, which says every
point lies on one line of slope $c$. The same algebra shows that
$r = \frac{1}{n-1}\sum_i z_{x,i}\,z_{y,i}$, where $z_{x,i} = (x_i - \bar x)/s_x$
uses the sample standard deviation with divisor $n - 1$, so $r$ is an average
product of standardised values.

Two small facts follow at once. First, with $n = 2$ the centred vectors are
$(a, -a)$ and $(b, -b)$, which are always parallel, so $r = \pm 1$ for any two
distinct points. A perfect correlation from two observations carries no
information. Second, both vectors lie in the $(n-1)$-dimensional subspace of
vectors whose entries sum to zero. That is the geometric source of the
degrees of freedom that appear in the next section.

## Testing whether the population correlation is zero

Suppose $(X_i, Y_i)$ are a random sample from a bivariate normal distribution
and you want to test $H_0: \rho = 0$. The test statistic is

$$T = \frac{r\sqrt{n-2}}{\sqrt{1 - r^2}},$$

and under $H_0$ it has a $t$ distribution with $n - 2$ degrees of freedom.
The derivation goes through the fitted line of the next chapter, which is the
reason the two chapters sit side by side.

**Step 1: condition on the $x$ values.** For a bivariate normal pair, the
conditional distribution of $Y$ given $X = x$ is normal, with a mean linear in
$x$ and a variance $\sigma_Y^2(1-\rho^2)$ that does not depend on $x$. So,
given the $x_i$, the $Y_i$ follow the simple linear regression model
$Y_i = \beta_0 + \beta_1 x_i + \varepsilon_i$ with independent normal errors,
and $\beta_1 = \rho\,\sigma_Y/\sigma_X$. Testing $\rho = 0$ is testing
$\beta_1 = 0$.

**Step 2: rewrite the slope's $t$ statistic in terms of $r$.** The slope
estimate is $\hat\beta_1 = S_{xy}/S_{xx} = r\sqrt{S_{yy}/S_{xx}}$. The residual
sum of squares is $\text{RSS} = S_{yy}(1 - r^2)$, an identity derived in
[Fitting a line](/book/04-fitting-a-line). With $\hat\sigma^2 = \text{RSS}/(n-2)$,
the slope's standard error is $\hat\sigma/\sqrt{S_{xx}}$, and

$$\frac{\hat\beta_1}{\hat\sigma/\sqrt{S_{xx}}} = \frac{r\sqrt{S_{yy}/S_{xx}}}{\sqrt{S_{yy}(1-r^2)/\big((n-2)S_{xx}\big)}} = \frac{r\sqrt{n-2}}{\sqrt{1-r^2}}.$$

**Step 3: remove the conditioning.** Under normal errors and $\beta_1 = 0$, the
slope's $t$ statistic has a $t_{n-2}$ distribution given the $x_i$, a result
[The linear model](/book/22-the-linear-model) proves. That conditional
distribution is the same whatever the $x_i$ turned out to be, so it is also
the unconditional distribution of $T$.

A change of variable turns this into the exact null density of $r$ itself.
With $\nu = n - 2$, $1 + T^2/\nu = 1/(1 - r^2)$ and
$dT/dr = \sqrt\nu\,(1 - r^2)^{-3/2}$, so the $t_\nu$ density becomes

$$f(r) \propto (1 - r^2)^{(n-4)/2}, \qquad -1 < r < 1.$$

At $n = 4$ the null distribution of $r$ is uniform on $(-1, 1)$, and it
concentrates around 0 only slowly as $n$ grows.

For the eight students of the school tier's worked example, $r = 92/\sqrt{8680}$
and $1 - r^2 = 216/8680$, so $T = 92\sqrt 6/\sqrt{216} = 92/6 \approx 15.3$
on 6 degrees of freedom, with a two-sided $p$-value of about $5 \times 10^{-6}$.
Inverting the test gives the smallest $|r|$ that is significant at the 5% level,
$r_{\text{crit}} = t_{n-2,0.025}/\sqrt{n - 2 + t_{n-2,0.025}^2}$. The following
table lists it for several sample sizes.

| $n$ | 5 | 8 | 10 | 20 | 30 | 50 | 100 |
|---|---|---|---|---|---|---|---|
| $r_{\text{crit}}$ | 0.878 | 0.707 | 0.632 | 0.444 | 0.361 | 0.279 | 0.197 |

With five pairs, $r = 0.85$ is not significant. With a hundred, $r = 0.2$ is.
Significance and strength are different questions, and small samples produce
large correlations by chance far more often than intuition suggests.

## Where Fisher's transformation comes from

The core tier stated that $z = \operatorname{arctanh}(r)$ has approximate
variance $1/(n-3)$ free of $\rho$. The idea behind it is the delta method, which
[Large samples](/book/12-large-samples) develops.

For bivariate normal data, the sample correlation satisfies
$\sqrt n\,(r - \rho) \xrightarrow{d} N\big(0, (1-\rho^2)^2\big)$. The postgraduate
deep dive proves this. The variance $(1-\rho^2)^2/n$ is the trouble: near
$\rho = \pm 1$ it collapses to zero, near $\rho = 0$ it is largest, and it
depends on the parameter you are trying to estimate.

The delta method says that for a smooth function $g$,
$\sqrt n\,\big(g(r) - g(\rho)\big) \xrightarrow{d} N\big(0, g'(\rho)^2(1-\rho^2)^2\big)$.
To make that variance a constant, choose $g'(\rho) = 1/(1-\rho^2)$. Partial
fractions give $1/(1-\rho^2) = \tfrac12\big[1/(1-\rho) + 1/(1+\rho)\big]$, and
integrating,

$$g(\rho) = \frac12\ln\frac{1+\rho}{1-\rho} = \operatorname{arctanh}(\rho).$$

So $\operatorname{Var}(z) \approx 1/n$. Fisher found the exact distribution of
$r$ under normality in 1915. He introduced $z$ in a 1921 paper in *Metron*,
where expanding that distribution gives the finer approximation $1/(n-3)$ and
a small upward bias,
$\mathbb{E}[z] \approx \operatorname{arctanh}(\rho) + \rho/(2(n-1))$.
A transformation chosen this way is called **variance stabilising**, and the
same trick produces $\arcsin\sqrt{\hat p}$ for a proportion and $\sqrt{X}$ for
a Poisson count.

The following simulation checks these claims at $n = 20$ and $\rho = 0.5$.

```python
import numpy as np

rng = np.random.default_rng(0)
n, rho, reps = 20, 0.5, 100_000
x = rng.standard_normal((reps, n))
y = rho * x + np.sqrt(1 - rho**2) * rng.standard_normal((reps, n))
xc = x - x.mean(axis=1, keepdims=True)
yc = y - y.mean(axis=1, keepdims=True)
r = (xc * yc).sum(1) / np.sqrt((xc**2).sum(1) * (yc**2).sum(1))
z = np.arctanh(r)

print(r.mean(), r.std(), (1 - rho**2) / np.sqrt(n))
print(z.mean(), np.arctanh(rho) + rho / (2 * (n - 1)), z.var() * (n - 3))
```

The mean of $r$ comes out near 0.490, slightly below $\rho$, and its standard
deviation near 0.178, somewhat above the asymptotic 0.168. The distribution of
$r$ is skewed to the left, with skewness about $-0.65$. On the $z$ scale, the
mean matches Fisher's bias formula to three decimal places, 0.563, and
$(n-3)\operatorname{Var}(z)$ is 0.99. At $\rho = 0.9$ the skewness of $r$ grows to
about $-1.4$, while $(n-3)\operatorname{Var}(z)$ stays near 0.98. That stability
is the reason to work on the $z$ scale.

The stable variance pays off most when you compare two correlations. Suppose
study time and marks correlate at $r_1 = 0.62$ in a sample of $n_1 = 40$ boys
and at $r_2 = 0.41$ in an independent sample of $n_2 = 45$ girls. Is the
difference real? On the raw scale you cannot tell, because the two values of
$r$ have different, unknown variances. On the $z$ scale,
$z_1 = \operatorname{arctanh}(0.62) \approx 0.725$ and
$z_2 = \operatorname{arctanh}(0.41) \approx 0.436$. The two samples are
independent, so the variance of the difference is the sum of the variances:

$$Z = \frac{z_1 - z_2}{\sqrt{1/(n_1 - 3) + 1/(n_2 - 3)}} = \frac{0.289}{\sqrt{1/37 + 1/42}} = \frac{0.289}{0.225} \approx 1.28.$$

The two-sided $p$-value is about 0.20. A gap of 0.21 in $r$ looks large, but
samples of this size cannot distinguish it from chance.

## Spearman and Kendall from first principles

**Spearman's formula derived.** Let $R_i$ and $Q_i$ be the ranks of $x_i$ and
$y_i$, with no ties. Each set of ranks is a rearrangement of $1, \dots, n$, so
$\sum R_i = n(n+1)/2$ and $\sum R_i^2 = n(n+1)(2n+1)/6$. The sum of squared
deviations of the ranks is then

$$S_{RR} = \sum R_i^2 - n\Big(\frac{n+1}{2}\Big)^2 = \frac{n(n^2-1)}{12},$$

and $S_{QQ}$ is the same. Write $d_i = R_i - Q_i$. Because both sets of ranks
have the same mean, $\sum d_i^2 = S_{RR} + S_{QQ} - 2S_{RQ}$, so
$S_{RQ} = n(n^2-1)/12 - \tfrac12\sum d_i^2$. Pearson's formula on the ranks is

$$r_s = \frac{S_{RQ}}{\sqrt{S_{RR}S_{QQ}}} = \frac{n(n^2-1)/12 - \tfrac12\sum d_i^2}{n(n^2-1)/12} = 1 - \frac{6\sum d_i^2}{n(n^2-1)}.$$

This proves that the school tier's formula is Pearson's $r$ on ranks. It also
shows why ties need a correction: with averaged ranks, $S_{RR}$ falls below
$n(n^2-1)/12$ and the simplification no longer holds.

**The population version.** For continuous $X$ and $Y$ with distribution
functions $F_X$ and $F_Y$, the rank of $x_i$ divided by $n$ estimates
$F_X(x_i)$. The population Spearman coefficient is

$$\rho_S = \operatorname{Corr}\big(F_X(X), F_Y(Y)\big).$$

Because $F_X(X)$ is uniform on $[0, 1]$ for continuous $X$, this is the ordinary
correlation after both marginals are made uniform. An increasing function
applied to $X$ changes neither the ranks nor $\rho_S$. Pearson's $\rho$ lacks
this property. If $Y = e^X$ with $X \sim N(0, 1)$, then $\rho_S = 1$. For
Pearson's coefficient, $\operatorname{Cov}(X, e^X) = \mathbb{E}[Xe^X] = e^{1/2}$
and $\operatorname{Var}(e^X) = e^2 - e$, so $\rho = e^{1/2}/\sqrt{e(e-1)} = 1/\sqrt{e-1} \approx 0.76$. The relationship is perfectly monotone, and Pearson's coefficient reports
only that it is not a straight line.

**Kendall's $\tau$.** Call two pairs $(x_i, y_i)$ and $(x_j, y_j)$
concordant when $(x_i - x_j)(y_i - y_j) > 0$ and discordant when the product
is negative. Kendall's coefficient is

$$\tau = \frac{(\text{number of concordant pairs}) - (\text{number of discordant pairs})}{\binom n2}.$$

Its population version is $\tau = P(\text{concordant}) - P(\text{discordant})$
for two independent draws from the joint distribution. It has a direct reading:
$\tau = 0.4$ means a randomly chosen pair of individuals is 40 percentage
points more likely to be ordered the same way on both variables than the
opposite way. For bivariate normal data, $\tau = (2/\pi)\arcsin\rho$ and
$\rho_S = (6/\pi)\arcsin(\rho/2)$. The postgraduate deep dive proves both.

## Three failures worked through

The core tier listed the assumptions. Each failure in this section comes with
numbers, so you can see its size.

**Zero correlation without independence breaks the test.** The $t$ test of
$\rho = 0$ is derived under bivariate normality, where zero correlation means
independence. Take $X \sim N(0,1)$, an independent $e \sim N(0,1)$, and
$Y = Xe$. Then $\operatorname{Cov}(X, Y) = \mathbb{E}[X^2]\mathbb{E}[e] = 0$,
so $\rho = 0$ and $H_0$ is true. Yet the spread of $Y$ grows with $|X|$. The
numerator of $r$ behaves like $\frac1n\sum X_iY_i$, whose variance is
$\mathbb{E}[X^2Y^2]/n = \mathbb{E}[X^4]\mathbb{E}[e^2]/n = 3/n$, three times the
$1/n$ that holds under independence. So $\sqrt n\,r$ is approximately $N(0, 3)$,
not $N(0, 1)$, and a nominal 5% test rejects with probability close to
$2\Phi(-1.96/\sqrt3) \approx 0.26$. The following simulation confirms it.

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(1)
n, reps = 50, 100_000
x = rng.standard_normal((reps, n))
y = x * rng.standard_normal((reps, n))    # uncorrelated, not independent
xc = x - x.mean(axis=1, keepdims=True)
yc = y - y.mean(axis=1, keepdims=True)
r = (xc * yc).sum(1) / np.sqrt((xc**2).sum(1) * (yc**2).sum(1))
t = r * np.sqrt(n - 2) / np.sqrt(1 - r**2)
print(np.mean(np.abs(t) > stats.t.ppf(0.975, n - 2)))
```

It prints about 0.25. A test that claims a 5% false alarm rate raises one in
four times. The Fisher $z$ interval fails in the same way: at $n = 50$ it covers
the true $\rho = 0$ only about 75% of the time.

**Pooling groups adds a between-group term.** The school deep dive showed two
exam papers where the within-paper correlation is $-0.8$ and the pooled one is
$+0.62$. The law of total covariance explains the flip. With $G$ the group
label,

$$\operatorname{Cov}(X, Y) = \mathbb{E}\big[\operatorname{Cov}(X, Y \mid G)\big] + \operatorname{Cov}\big(\mathbb{E}[X \mid G], \mathbb{E}[Y \mid G]\big).$$

In that example, each paper has within-group covariance $-1.6$, dividing by the
group size. The group means are $(3, 8)$ and $(8, 14)$, so the between-group
covariance is $\tfrac12\big[(-2.5)(-3) + (2.5)(3)\big] = 7.5$. The total is
$-1.6 + 7.5 = 5.9$. The same decomposition for the variances gives
$2 + 6.25 = 8.25$ for time and $2 + 9 = 11$ for errors, so the pooled
correlation is $5.9/\sqrt{8.25 \times 11} \approx 0.62$. The between-group term
is positive and large, and it swamps the negative within-group term.

**Correcting for attenuation, and its limits.** The core tier showed that
noise in one variable shrinks $\rho$. Suppose both are noisy:
$X' = X + e_1$ and $Y' = Y + e_2$, with errors independent of each other and
of $(X, Y)$. Define the **reliability** of a measurement as the fraction of its
variance that is signal, $\lambda_X = \sigma_X^2/(\sigma_X^2 + \sigma_{e_1}^2)$,
and define $\lambda_Y$ in the same way. The same covariance calculation as the core tier's gives

$$\rho_{X'Y'} = \rho_{XY}\sqrt{\lambda_X\lambda_Y}.$$

Spearman proposed inverting this in 1904: divide the observed correlation by
$\sqrt{\lambda_X\lambda_Y}$. If two tests with reliabilities 0.7 and 0.8
correlate at 0.42, the corrected estimate is $0.42/\sqrt{0.56} \approx 0.56$.
The correction is only as good as the reliability estimates. If you
underestimate the reliabilities, the corrected value can exceed 1, which is
a signal that something in the inputs is wrong rather than a discovery.

## How this chapter connects

The ideas here run through the rest of the book, and the following list names
where each one returns:

- [Summarising one variable](/book/02-summarising-one-variable) supplied the
  standard deviation, and $r$ is a covariance measured in units of standard
  deviations.
- [Fitting a line](/book/04-fitting-a-line) turns $r$ into a slope,
  $\hat\beta_1 = r\,s_y/s_x$, and $r^2$ into the fraction of variance explained.
- [Several variables at once](/book/10-several-variables-at-once) extends the
  covariance to a matrix and states the law of total covariance in general.
- [Large samples](/book/12-large-samples) proves the delta method that Fisher's
  transformation rests on.
- [Confidence intervals](/book/16-confidence-intervals) builds intervals like
  the $z$-scale one in the core tier and explains what their coverage means.
- [Resampling and rank methods](/book/24-resampling-and-rank-methods) gives a
  permutation test that is exact for independence, not for $\rho = 0$. When the
  variables may be dependent, as in the example above, test $\rho = 0$ with the
  studentised statistic $\sum u_i v_i / \sqrt{\sum u_i^2 v_i^2}$, where $u_i$ and
  $v_i$ are the centred data. It is approximately valid in large samples
  (DiCiccio and Romano, 2017). A bootstrap also works.
- [Causal questions](/book/26-causal-questions) says what extra structure you
  need before a correlation can support a causal claim.

## Further reading

- [MIT 18.05, class 7 reading on covariance and correlation](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class07-prep-b_pdf/).
  Short, clear notes with worked joint-distribution examples at the level of
  this tier.
- [Wasserman, *All of Statistics*](https://www.stat.cmu.edu/~larry/all-of-statistics/).
  Chapter 3 covers covariance and correlation, and chapter 5 the delta method
  used for Fisher's transformation.
- [Fisher, "Frequency distribution of the values of the correlation coefficient in samples from an indefinitely large population" (1915)](https://doi.org/10.2307/2331838).
  The paper that found the exact sampling distribution of $r$ under
  normality, from which the $z$ transformation's refinements follow.
- [NCERT Statistics for Economics, class 11, chapter 6](https://ncert.nic.in/textbook/pdf/kest106.pdf).
  Useful for seeing which parts of this tier's derivations the school
  formulas silently rely on.
