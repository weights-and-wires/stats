---
tier: undergrad
minutes: 19
sources:
  - "Wackerly §7.1–7.2"
  - "Weiss ch. 7"
questions:
  - q: "Use moment generating functions to show that if $X_1,\\dots,X_n$ are i.i.d. $N(\\mu,\\sigma^2)$, then $\\bar X \\sim N(\\mu, \\sigma^2/n)$."
    a: "Each $X_i$ has MGF $M_{X_i}(t) = \\exp(\\mu t + \\sigma^2 t^2/2)$. Independence gives $M_{\\sum X_i}(t) = \\prod_i M_{X_i}(t) = \\exp(n\\mu t + n\\sigma^2 t^2/2)$. Since $\\bar X = n^{-1}\\sum X_i$, $M_{\\bar X}(t) = M_{\\sum X_i}(t/n) = \\exp(\\mu t + (\\sigma^2/n)t^2/2)$. That is exactly the MGF of an $N(\\mu, \\sigma^2/n)$ random variable, and because the MGF determines the distribution uniquely, $\\bar X$ has that distribution."
  - q: "Why does $(n-1)S^2/\\sigma^2$ carry $n-1$ degrees of freedom rather than $n$?"
    a: "The identity $\\sum_i (X_i-\\mu)^2 = \\sum_i (X_i - \\bar X)^2 + n(\\bar X - \\mu)^2$ splits a sum of $n$ independent squared standard normals, a $\\chi^2_n$ quantity once divided by $\\sigma^2$, into two independent pieces. The second piece, $n(\\bar X-\\mu)^2/\\sigma^2$, is a single squared standard normal, a $\\chi^2_1$. What remains for the first piece, $(n-1)S^2/\\sigma^2 = \\sum_i(X_i-\\bar X)^2/\\sigma^2$, must then be $\\chi^2_{n-1}$, because degrees of freedom subtract under this decomposition. The lost degree of freedom is the one constraint $\\sum_i (X_i - \\bar X) = 0$ that computing $\\bar X$ from the same sample imposes on the deviations."
  - q: "Show that the square of a t-distributed random variable with $\\nu$ degrees of freedom follows an $F_{1,\\nu}$ distribution."
    a: "Write $T = Z/\\sqrt{V/\\nu}$ for independent $Z \\sim N(0,1)$ and $V \\sim \\chi^2_\\nu$. Then $T^2 = Z^2/(V/\\nu)$. Since $Z^2 \\sim \\chi^2_1$, this is the ratio of a $\\chi^2_1$ variable divided by 1, over an independent $\\chi^2_\\nu$ variable divided by $\\nu$, which is exactly the definition of $F_{1,\\nu}$. So $T^2 \\sim F_{1,\\nu}$."
  - q: "Why does the t-distribution have heavier tails than the normal, and why does $t_\\nu$ converge to $N(0,1)$ as $\\nu \\to \\infty$?"
    a: "$T = Z/\\sqrt{V/\\nu}$ divides a fixed standard normal by an independent, randomly fluctuating quantity $\\sqrt{V/\\nu}$. When that denominator happens to be small, $T$ becomes large, and this extra source of variability inflates the tails beyond what $Z$ alone would produce. As $\\nu \\to \\infty$, $V/\\nu$ is an average of $\\nu$ independent $\\chi^2_1$ variables and converges in probability to its mean, 1, by the law of large numbers. Dividing $Z$ by something converging to 1 makes $T$ converge in distribution to $Z$ itself, which is why $t_\\nu$ looks close to normal once $\\nu$ is large and only heavy-tailed for small $\\nu$."
---

The school tier asserted that, for a normal population, $\bar X$ is itself
normal with mean $\mu$ and standard deviation $\sigma/\sqrt{n}$, and that the
chi-square, t, and F distributions govern the sample variance and its
comparisons. Neither claim was derived. This tier derives all four, for
exactly the case school tier stated them: a normal population.

## What you already know

- For an i.i.d. sample $X_1,\dots,X_n$, $\mathbb{E}[\bar X]=\mu$ and
  $\operatorname{Var}(\bar X)=\sigma^2/n$.
- Where it exists on an open interval containing 0, a moment generating
  function determines a distribution uniquely.
- If $X$ and $Y$ are independent, $M_{X+Y}(t) = M_X(t)M_Y(t)$.
- For $X \sim N(\mu,\sigma^2)$, $M_X(t) = \exp(\mu t + \sigma^2 t^2/2)$.
- $\operatorname{Var}(aX+b) = a^2\operatorname{Var}(X)$.

## The exact distribution of the sample mean

Take $X_1,\dots,X_n$ i.i.d. $N(\mu,\sigma^2)$. The moment generating function
of $\bar X = n^{-1}\sum_i X_i$ follows from two facts you already have.
Independence turns the MGF of the sum into a product:

$$M_{\sum X_i}(t) = \prod_{i=1}^{n} M_{X_i}(t) = \exp\left(n\mu t + \frac{n\sigma^2 t^2}{2}\right)$$

Scaling by $1/n$ rescales the argument of the MGF:

$$M_{\bar X}(t) = M_{\sum X_i}\!\left(\frac{t}{n}\right) = \exp\left(\mu t + \frac{\sigma^2 t^2}{2n}\right)$$

That final expression is the MGF of an $N(\mu, \sigma^2/n)$ random variable, so

$$\bar X \sim N\left(\mu, \frac{\sigma^2}{n}\right)$$

Nothing about the shape of the population distribution beyond normality
entered this argument. A non-normal population has no MGF of this form, so the
conclusion genuinely stops here.

## Independence of the sample mean and the sample variance

A fact the school tier used without comment: for a normal population, $\bar X$
and $S^2 = (n-1)^{-1}\sum_i(X_i-\bar X)^2$ are independent random variables. A
short way to see why is geometric. Write the deviations $X_i - \bar X$ as a
vector in $\mathbb{R}^n$; it always lies in the hyperplane
$\{v : \sum_i v_i = 0\}$, which is orthogonal to the direction $(1,\dots,1)$
that $\bar X$ is built from. For a normal sample, coordinates of the
underlying random vector along orthogonal directions are themselves
independent, so a quantity built purely from the deviations, such as $S^2$, is
independent of $\bar X$. The postgraduate tier makes this rotation argument
precise as Cochran's theorem; here it is enough to use the fact.

## From a sum of squares to the chi-square distribution

Standardise each observation as $Z_i = (X_i - \mu)/\sigma$, so
$Z_1,\dots,Z_n$ are i.i.d. $N(0,1)$ and $\sum_i Z_i^2 \sim \chi^2_n$ by
definition of the chi-square distribution as a sum of squared independent
standard normals. The algebraic identity

$$\sum_{i=1}^{n} (X_i - \mu)^2 = \sum_{i=1}^{n} (X_i - \bar X)^2 + n(\bar X - \mu)^2$$

divides by $\sigma^2$ into

$$\underbrace{\sum_{i=1}^{n} Z_i^2}_{\chi^2_n} = \underbrace{\frac{(n-1)S^2}{\sigma^2}}_{\text{unknown}} + \underbrace{\left(\frac{\bar X - \mu}{\sigma/\sqrt n}\right)^2}_{Z^2 \sim \chi^2_1}$$

The rightmost term is the square of a standard normal, hence $\chi^2_1$. Using
the independence already established between $\bar X$ and $S^2$, and the fact
that moment generating functions of independent sums multiply, the left side's
$\chi^2_n$ MGF must equal the product of the unknown term's MGF and the
$\chi^2_1$ MGF. Solving for the unknown MGF identifies it as the MGF of a
$\chi^2_{n-1}$ distribution:

$$\frac{(n-1)S^2}{\sigma^2} \sim \chi^2_{n-1}$$

The degree of freedom lost from $n$ to $n-1$ is exactly the one linear
constraint, $\sum_i (X_i - \bar X) = 0$, that using $\bar X$ in place of the
unknown $\mu$ imposes on the deviations.

## The t-distribution

In practice $\sigma$ is unknown, and the natural fix, replacing $\sigma$ by
$S$ in the standardised mean, no longer produces a normal statistic. Define
the t-distribution with $\nu$ degrees of freedom as the distribution of

$$T = \frac{Z}{\sqrt{V/\nu}}, \qquad Z \sim N(0,1), \quad V \sim \chi^2_\nu \text{ independent of } Z$$

For the sample mean, write

$$T = \frac{\bar X - \mu}{S/\sqrt n} = \frac{(\bar X - \mu)/(\sigma/\sqrt n)}{\sqrt{\left[(n-1)S^2/\sigma^2\right]/(n-1)}}$$

The numerator is $Z \sim N(0,1)$ and the bracketed quantity in the denominator
is $\chi^2_{n-1}$, independent of $Z$ because $\bar X$ and $S^2$ are
independent. So $T \sim t_{n-1}$.

Because $T$ divides a fixed normal variable by an independent, fluctuating
quantity, $T$ takes on more extreme values than $Z$ alone would, which is why
$t_\nu$ has heavier tails than the standard normal. As $\nu \to \infty$,
$V/\nu$ converges in probability to 1 by the law of large numbers, since it
averages $\nu$ independent $\chi^2_1$ variables, and dividing $Z$ by something
converging to 1 sends $t_\nu$ towards $N(0,1)$ in distribution.

## The F-distribution and its link to t

Define the F-distribution with $d_1$ and $d_2$ degrees of freedom as

$$F = \frac{U/d_1}{V/d_2}, \qquad U \sim \chi^2_{d_1}, \quad V \sim \chi^2_{d_2} \text{ independent}$$

Comparing the spread of two independent normal samples uses this directly:
with $S_1^2$ and $S_2^2$ from samples of size $n_1$ and $n_2$ from populations
with variances $\sigma_1^2$ and $\sigma_2^2$,

$$\frac{S_1^2/\sigma_1^2}{S_2^2/\sigma_2^2} \sim F_{n_1-1,\,n_2-1}$$

because each ratio $(n_i-1)S_i^2/\sigma_i^2$ is a scaled $\chi^2_{n_i-1}$
variable and the two samples are independent of each other. The t and F
distributions are not separate inventions: since $T = Z/\sqrt{V/\nu}$,
squaring gives $T^2 = Z^2/(V/\nu)$, and $Z^2 \sim \chi^2_1$, so
$T^2 \sim F_{1,\nu}$. Every two-sided t-test has an F-test computing the same
thing on the squared scale.

## Assumptions and when they fail

- **The population is exactly normal.** Every result above used the normal
  MGF or the definition of chi-square as a sum of squared normals. A skewed or
  heavy-tailed population invalidates $\bar X \sim N(\mu,\sigma^2/n)$,
  $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$, and everything built from them, for
  any finite $n$.
- **Independence of the observations.** The MGF-multiplication argument
  requires $X_1,\dots,X_n$ independent. Correlated observations break the
  product rule for the MGF of the sum, and none of the derived distributions
  apply as stated.
- **Independence of $\bar X$ and $S^2$.** This tier used the fact without
  proving it. It holds for a normal population and fails, in general, for
  other populations, which is why the t-distribution is specific to the
  normal case rather than a general recipe for handling unknown $\sigma$.
- **Two-sample F comparisons need independent samples.** If the two groups
  behind $S_1^2$ and $S_2^2$ share observations or are matched pairs, the
  independence the F-ratio relies on does not hold, and a paired analysis is
  needed instead.
- **Finite variance.** The chi-square and F derivations assume $\sigma^2$ is
  finite to start with; a population without a finite variance has no
  $S^2$ to speak of in the sense used here.

## A worked example

A machine's output is known to be normal with $\sigma = 4$ mm around a target
of $\mu = 100$ mm. A sample of $n = 16$ parts gives $\bar x = 102.1$ mm and
$s = 4.6$ mm.

**Testing the mean, $\sigma$ treated as known.** Standardise directly:

$$Z = \frac{102.1 - 100}{4/\sqrt{16}} = \frac{2.1}{1} = 2.1$$

**Testing the mean, $\sigma$ unknown and estimated by $s$.** Use the
t-statistic instead:

$$T = \frac{102.1 - 100}{4.6/\sqrt{16}} = \frac{2.1}{1.15} \approx 1.83$$

against a $t_{15}$ distribution rather than a standard normal, since $S$
carries its own sampling variability that $Z$ does not account for.

**Checking the spread.** To test whether $\sigma^2 = 16$ still holds, compute

$$\frac{(n-1)s^2}{\sigma^2} = \frac{15 \times 4.6^2}{16} = \frac{15 \times 21.16}{16} \approx 19.84$$

and compare it against a $\chi^2_{15}$ distribution. A short check with
`scipy.stats` confirms the tail probability:

```python
from scipy.stats import chi2, t

chi_stat = 15 * 4.6**2 / 16
p_variance = 1 - chi2.cdf(chi_stat, df=15)   # upper-tail probability
p_mean = 2 * (1 - t.cdf(1.83, df=15))        # two-sided p-value
print(round(p_variance, 3), round(p_mean, 3))
```

The variance statistic gives an upper-tail probability of about 0.18, and
$T$ gives a two-sided p-value of about 0.087. Neither gives strong reason to
doubt the specified spread or, with $\sigma$ estimated, the target mean. If
$\sigma = 4$ really is known, though, $Z = 2.1$ gives a two-sided p-value of
about 0.036, borderline at the 5% level. Which reading applies depends on
whether you trust the specified $\sigma$.

## Stepping up

This tier took normality of the population as given and reached the chi-square,
t, and F distributions through an MGF argument and one unproved fact about
independence. The postgraduate tier replaces that argument with Cochran's
theorem, a general statement about decomposing a sum of squares of normal
variables into independent chi-square pieces by orthogonal projection, which
is where the "$n-1$" and the independence of $\bar X$ and $S^2$ both come from
as special cases of one geometric fact. It also derives the t and F densities
directly by a change of variables, introduces the noncentral versions of these
distributions that a power calculation needs, and gives the exact distribution
of order statistics, which needs no normality at all.
