---
tier: undergrad
minutes: 19
sources:
  - "Wackerly §10.10–10.11"
questions:
  - q: "State the Neyman-Pearson lemma for a simple null $H_0: \\theta = \\theta_0$ against a simple alternative $H_1: \\theta = \\theta_1$, and say precisely what 'most powerful' means in it."
    a: "Among every test of size at most $\\alpha$, the test that rejects when the likelihood ratio $\\Lambda(x) = L(\\theta_1 \\mid x)/L(\\theta_0 \\mid x)$ exceeds a threshold $k$, with $k$ chosen so the test has size exactly $\\alpha$, has power against $\\theta_1$ at least as large as any other level-$\\alpha$ test. 'Most powerful' means no other test with the same or smaller false-alarm rate detects $\\theta_1$ more often; it says nothing about how the test performs against any alternative other than $\\theta_1$."
  - q: "In the worked example, the rejection region $\\bar x > 104.94$ is most powerful against $\\mu_1 = 110$. Why is the same region also the most powerful test against $\\mu_1 = 200$, or against any $\\mu_1 > 100$, without recomputing anything?"
    a: "The normal family with known variance has a monotone likelihood ratio in $\\bar x$: for any pair $\\theta_1 > \\theta_0$, the likelihood ratio $L(\\theta_1 \\mid x)/L(\\theta_0 \\mid x)$ is an increasing function of $\\bar x$. The Neyman-Pearson lemma applied to the pair $(100, \\mu_1)$ therefore always produces a rejection region of the form $\\bar x > c$ for some $c$, and that $c$ is fixed by the size constraint at $\\theta_0 = 100$ alone, not by the value of $\\mu_1$. The same region is separately most powerful against every $\\mu_1 > 100$, which is exactly what makes the test uniformly most powerful."
  - q: "For a normal population with known variance, the likelihood ratio statistic for $H_0: \\mu = \\mu_0$ against $H_1: \\mu \\neq \\mu_0$ satisfies $-2\\log\\lambda(X) = Z^2$ exactly, for every sample size. Why does this case not need Wilks' large-sample approximation, when most likelihood ratio tests do?"
    a: "$Z = (\\bar X - \\mu_0)/(\\sigma/\\sqrt n)$ has an exact standard normal distribution under $H_0$ for any $n$, because $\\bar X$ is exactly normal when the population is normal and $\\sigma$ is known. Squaring an exact standard normal gives an exact chi-square with one degree of freedom, with no approximation involved. Most models don't hand you an exact distribution for the maximum likelihood estimator at every $n$, so their likelihood ratio statistics only approach a chi-square distribution as $n$ grows, through the same Taylor-expansion argument that gives the asymptotic normality of the maximum likelihood estimator."
  - q: "For a normal population with known mean, is there a uniformly most powerful test of $H_0: \\sigma^2 = \\sigma_0^2$ against the two-sided alternative $H_1: \\sigma^2 \\neq \\sigma_0^2$?"
    a: "No. A test built to be most powerful against alternatives with $\\sigma^2 > \\sigma_0^2$ rejects for a large value of the test statistic, and that same rejection region is not the most powerful choice against alternatives with $\\sigma^2 < \\sigma_0^2$, which call for rejecting on small values instead. No single rejection region is simultaneously optimal in both directions, so a uniformly most powerful test does not exist for this two-sided problem, even though the underlying family does have a monotone likelihood ratio for each one-sided comparison separately."
---

The school tier showed you, by example, that a one-sided test can out-detect
a two-sided one at the same false-alarm rate. It never told you whether an
even better test might exist, because "I compared two rules and one won" is
not a proof that no third rule could beat both. This tier supplies the proof,
for the cleanest version of the problem, and then extends it as far as it
reaches.

## What you already know

- A test of size $\alpha$ rejects $H_0$ with probability at most $\alpha$
  under $H_0$, and its power function $\beta(\theta)$ is the probability of
  rejection at each value of $\theta$.
- The likelihood $L(\theta \mid x)$ is the joint density or mass function of
  the data, viewed as a function of $\theta$ with the observed $x$ held fixed.
- $z_\alpha$ denotes the value with $P(Z > z_\alpha) = \alpha$ for a standard
  normal $Z$.
- A $p$-value is the smallest level at which the observed data would lead you
  to reject.
- For an i.i.d. normal sample with known variance, $\bar X \sim N(\mu, \sigma^2/n)$
  exactly, for any $n$.

## The Neyman-Pearson lemma

Consider the narrowest testing problem there is: a simple null,
$H_0: \theta = \theta_0$, against a simple alternative,
$H_1: \theta = \theta_1$, with $\theta_1$ a single named value rather than a
range. Define the **likelihood ratio test** at threshold $k$: reject $H_0$
when

$$\Lambda(x) = \frac{L(\theta_1 \mid x)}{L(\theta_0 \mid x)} > k$$

and choose $k$ so that this rule has size exactly $\alpha$ under $H_0$.

**Neyman-Pearson lemma.** Among all tests of size at most $\alpha$, this
likelihood ratio test has the largest possible power against $\theta_1$.

The proof is a direct argument on the rejection regions, and it is worth
seeing because nothing about it is specific to normal data. Let $\phi^*$
denote the indicator of the likelihood ratio test, and let $\phi$ be any
other test with $\mathbb{E}_{\theta_0}[\phi] \le \alpha = \mathbb{E}_{\theta_0}[\phi^*]$.
For every $x$,

$$(\phi^*(x) - \phi(x))\bigl(L(\theta_1 \mid x) - kL(\theta_0 \mid x)\bigr) \ge 0$$

because when $\Lambda(x) > k$, $\phi^*(x) = 1 \ge \phi(x)$ and the second
factor is positive; when $\Lambda(x) < k$, $\phi^*(x) = 0 \le \phi(x)$ and the
second factor is negative. Either way the product is non-negative, so
integrating over $x$ keeps the sum non-negative:

$$\int \phi^* L(\theta_1) \,dx - \int \phi L(\theta_1)\,dx \;\ge\; k\left(\int \phi^* L(\theta_0)\,dx - \int \phi L(\theta_0)\,dx\right) = k(\alpha - \mathbb{E}_{\theta_0}[\phi]) \ge 0$$

The left side is $\text{power}(\phi^*) - \text{power}(\phi)$, so
$\text{power}(\phi^*) \ge \text{power}(\phi)$ for every competitor $\phi$. No
assumption about the shape of $L$ entered the argument, only that both sides
of the comparison used the same $\theta_0$ and $\theta_1$.

## The likelihood ratio test in general

Real hypotheses rarely name a single value on each side. The **generalised
likelihood ratio test** handles a null $\Theta_0$ and a full parameter space
$\Theta \supseteq \Theta_0$ by comparing the best explanation each side can
offer:

$$\lambda(x) = \frac{\sup_{\theta \in \Theta_0} L(\theta \mid x)}{\sup_{\theta \in \Theta} L(\theta \mid x)}, \qquad 0 < \lambda(x) \le 1$$

A small $\lambda(x)$ means the best the null can do falls well short of the
best any parameter value can do, which is evidence against $H_0$. The test
rejects when $\lambda(x)$ falls below a threshold chosen for size $\alpha$.

For a normal population with known variance and $H_0: \mu = \mu_0$ against
$H_1: \mu \neq \mu_0$, the supremum over $\Theta_0$ is $L(\mu_0 \mid x)$ and
the supremum over $\Theta$ is attained at the maximum likelihood estimate
$\hat\mu = \bar x$. Substituting and simplifying gives

$$-2\log\lambda(x) = \frac{(\bar x - \mu_0)^2}{\sigma^2/n} = Z^2$$

which is exactly chi-square with one degree of freedom under $H_0$, for any
$n$, because $Z$ is exactly standard normal. The generalised likelihood ratio
test recovers the ordinary two-sided $Z$ test as a special case.

For a normal population with known mean and $H_0: \sigma^2 = \sigma_0^2$
against $H_1: \sigma^2 \neq \sigma_0^2$, the same substitution with the
maximum likelihood estimate $\hat\sigma^2 = n^{-1}\sum(x_i - \mu)^2$ gives
$-2\log\lambda(x) = n\bigl[\log(\sigma_0^2/\hat\sigma^2) + \hat\sigma^2/\sigma_0^2 - 1\bigr]$,
a statistic with no simple exact distribution, though the underlying quantity
$\sum(x_i-\mu)^2/\sigma_0^2$ is exactly chi-square with $n$ degrees of freedom
under $H_0$. In general, the exact distribution of $-2\log\lambda(X)$ is only
known in special cases like the mean above, and elsewhere you fall back on
**Wilks' theorem**: under regularity conditions, $-2\log\lambda(X)$ converges
in distribution to a chi-square with $r$ degrees of freedom as $n$ grows,
where $r$ is the number of free parameters $\Theta$ has beyond $\Theta_0$.

## Monotone likelihood ratio and uniformly most powerful tests

The Neyman-Pearson lemma answers a question about one alternative at a time.
A family has a **monotone likelihood ratio** in a statistic $T(x)$ when, for
every pair $\theta_1 > \theta_0$, the ratio $L(\theta_1 \mid x)/L(\theta_0 \mid x)$
is a non-decreasing function of $T(x)$. The normal family with known variance
has this property in $T(x) = \bar x$, and so does every one-parameter
exponential family in its natural sufficient statistic.

When a monotone likelihood ratio holds, applying the lemma to the pair
$(\theta_0, \theta_1)$ always produces a rejection region of the same shape,
$T(x) > c$, whatever value $\theta_1 > \theta_0$ you plug in, and the cutoff
$c$ is pinned down by the size requirement at $\theta_0$ alone. The identical
rejection region is therefore most powerful against every alternative
$\theta_1 > \theta_0$ at once, which makes it a **uniformly most powerful**
test for the composite one-sided hypothesis $H_1: \theta > \theta_0$. This is
the mechanism behind the school tier's fertiliser example: the one-sided
rejection region was not merely a good guess, it is the single best rule for
detecting an increase of any size.

## Assumptions and when they fail

- **The Neyman-Pearson lemma needs two exact hypotheses.** It answers nothing
  directly about a composite alternative unless a monotone likelihood ratio
  extends it, as above.
- **Hitting size exactly $\alpha$ needs a continuous null distribution for
  $\Lambda(X)$.** With discrete data, the achievable sizes jump in steps, and
  no non-randomised threshold $k$ may land on the $\alpha$ you want.
- **A uniformly most powerful test requires a monotone likelihood ratio, and
  not every family has one.** Families built from a location parameter with a
  non-normal shape, such as the Cauchy, can fail to have a monotone likelihood
  ratio in any single statistic, and no uniformly most powerful test exists
  for them even for a one-sided alternative.
- **A two-sided alternative generally has no uniformly most powerful test at
  all.** The region that is best against $\theta > \theta_0$ rejects for large
  values of $T(x)$; the region best against $\theta < \theta_0$ rejects for
  small values. No single region does both jobs at once.
- **Wilks' chi-square approximation is a large-sample statement.** It needs
  $\theta_0$ to sit inside the interior of the parameter space and the usual
  smoothness conditions on the likelihood, and it can be a poor approximation
  at the sample sizes real studies use.

## A worked example

A factory line produces components with weight $\mu_0 = 100$ grams under
normal running, with known $\sigma = 15$ grams. Engineers suspect a
miscalibration has shifted the mean upward and want the most powerful test of
$H_0: \mu = 100$ against a specific competing value $\mu_1 = 110$, at
$\alpha = 0.05$, from a sample of $n = 25$ components.

By the Neyman-Pearson lemma, the most powerful test rejects for large $\bar x$
(the normal family's monotone likelihood ratio in $\bar x$ gives this shape
directly). The size constraint fixes the cutoff:

$$c = \mu_0 + z_{0.05}\frac{\sigma}{\sqrt n} = 100 + 1.645 \times \frac{15}{5} = 100 + 4.935 = 104.94$$

Power against $\mu_1 = 110$:

$$Z = \frac{104.94 - 110}{15/5} = \frac{-5.06}{3} = -1.687, \qquad \text{power} = P(Z > -1.687) \approx 0.954$$

The test catches a true shift to 110 grams about 95% of the time. Because the
normal family has a monotone likelihood ratio in $\bar x$, this same rule,
reject when $\bar x > 104.94$, is not only optimal against 110 grams; it is
the uniformly most powerful test against every $\mu_1 > 100$, with no
recalculation needed for a different suspected shift.

## Stepping up

This tier proved optimality only for exact hypotheses, or for one-sided
alternatives inside a monotone likelihood ratio family, and it stated Wilks'
theorem without saying which conditions it needs or what happens when they
fail. The postgraduate tier makes the Neyman-Pearson lemma exact even for
discrete data, by allowing a randomised test at the boundary; proves the
monotone likelihood ratio result properly, as the Karlin-Rubin theorem; shows
precisely why no uniformly most powerful test exists for a two-sided
alternative and how restricting to unbiased tests repairs the two-sided case;
and derives the likelihood ratio, Wald, and score statistics from a common
argument, naming the regularity conditions Wilks' theorem needs and the
specific way each one can fail.
