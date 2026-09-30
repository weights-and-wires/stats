---
tier: postgrad
minutes: 32
sources:
  - title: "Wald (1949), Note on the consistency of the maximum likelihood estimate, Annals of Mathematical Statistics"
    url: "https://projecteuclid.org/journals/annals-of-mathematical-statistics/volume-20/issue-4/Note-on-the-Consistency-of-the-Maximum-Likelihood-Estimate/10.1214/aoms/1177729952.full"
  - title: "van der Vaart, Asymptotic Statistics, chapters 5 and 7 (M-estimators, differentiability in quadratic mean)"
    url: "https://www.cambridge.org/core/books/asymptotic-statistics/A3C7DAD3F7E66A1FA60E9C8FE132EE1D"
  - title: "White (1982), Maximum likelihood estimation of misspecified models, Econometrica"
    url: "https://doi.org/10.2307/1912526"
  - title: "Neyman and Scott (1948), Consistent estimates based on partially consistent observations, Econometrica"
    url: "https://doi.org/10.2307/1914288"
  - title: "Wasserman, 36-705 Intermediate Statistics, lecture notes 15"
    url: "https://www.stat.cmu.edu/~larry/=stat705/"
---

## Wald's consistency theorem, proved in full

The core tier gave the Kullback-Leibler argument and pointed elsewhere for the
step that turns convergence of the objective into convergence of its maximiser.
Wald's 1949 proof does that step with a compactness argument and no derivatives
at all, which is why it also covers models like the uniform where the score
identity fails.

Write $m_\theta(x) = \ln f(x;\theta) - \ln f(x;\theta_0)$, with values in
$[-\infty, \infty)$, and $\ell_n(\theta) - \ell_n(\theta_0) = \sum_i m_\theta(X_i)$.

**Theorem (Wald).** Assume the following four conditions:

- (W1) $\Theta$ is a compact metric space.
- (W2) For $P_{\theta_0}$-almost every $x$, the map $\theta \mapsto \ln f(x;\theta)$
  is upper semicontinuous.
- (W3) Every $\theta$ has a neighbourhood $B$ with
  $\mathbb{E}_{\theta_0}\big[\sup_{\theta' \in B} m_{\theta'}(X)\big] < \infty$.
- (W4) The model is identifiable: $\theta \ne \theta_0$ implies
  $P_\theta \ne P_{\theta_0}$.

Then every sequence $\hat\theta_n$ with $\ell_n(\hat\theta_n) \ge \ell_n(\theta_0)$,
in particular every maximiser, satisfies $\hat\theta_n \to \theta_0$ almost
surely.

*Proof.* **Step 1: the population objective is negative away from the truth.**
Since $\ln y \le y - 1$, the positive part of $m_\theta$ is at most
$f(x;\theta)/f(x;\theta_0)$, whose $P_{\theta_0}$-expectation is at most 1. So
$\mathbb{E}_{\theta_0} m_\theta$ is well defined in $[-\infty, \infty)$. Jensen's
inequality for the strictly concave logarithm gives
$\mathbb{E}_{\theta_0} m_\theta \le \ln \mathbb{E}_{\theta_0}[f_\theta/f_{\theta_0}] \le 0$,
with equality only if $f_\theta/f_{\theta_0} = 1$ almost surely on
$\{f_{\theta_0} > 0\}$. That would force $f_\theta$ to integrate to 1 there, so
$P_\theta = P_{\theta_0}$, which (W4) rules out. So
$\mathbb{E}_{\theta_0} m_\theta = -\operatorname{KL}(P_{\theta_0} \,\|\, P_\theta) < 0$,
possibly $-\infty$.

**Step 2: negativity survives a small supremum.** Fix $\theta \ne \theta_0$ and
let $U_r(x) = \sup\{m_{\theta'}(x) : d(\theta', \theta) < r\}$. By (W2), $U_r$
decreases to $m_\theta$ as $r \downarrow 0$. By (W3), $U_r$ is bounded above by an
integrable function for small $r$. Monotone convergence for a decreasing
sequence with an integrable upper bound gives
$\mathbb{E}_{\theta_0}U_r \downarrow \mathbb{E}_{\theta_0}m_\theta < 0$, so some
$r_\theta > 0$ has $\mathbb{E}_{\theta_0}U_{r_\theta} < 0$.

**Step 3: compactness and the law of large numbers.** Fix $\varepsilon > 0$. The
set $K = \{\theta : d(\theta, \theta_0) \ge \varepsilon\}$ is compact, so finitely
many of the balls $B(\theta, r_\theta)$ cover it, say $B_1, \dots, B_m$ with
suprema $U^{(1)}, \dots, U^{(m)}$. The strong law of large numbers holds for
variables with integrable positive part and mean in $[-\infty, 0)$, so almost
surely $n^{-1}\sum_i U^{(j)}(X_i) \to \mathbb{E}_{\theta_0}U^{(j)} < 0$ for each $j$.
Since the supremum of a sum is at most the sum of suprema,

$$\sup_{\theta \in K} \frac{\ell_n(\theta) - \ell_n(\theta_0)}{n} \le \max_{j \le m}\ \frac1n\sum_{i=1}^n U^{(j)}(X_i) < 0$$

for all large $n$, almost surely. So $\ell_n(\hat\theta_n) \ge \ell_n(\theta_0)$
forces $\hat\theta_n \notin K$ eventually, that is
$d(\hat\theta_n, \theta_0) < \varepsilon$. $\square$

Three measure-theoretic points deserve a sentence each. The supremum $U_r$ is
over an uncountable set, so its measurability needs either separability with
continuity in $\theta$ or the outer expectations of empirical process theory.
Allowing the value $-\infty$ is what lets the theorem cover the uniform on
$[0,\theta]$, where $\ln f(x;\theta) = -\infty$ for $\theta < x$; that function
is upper semicontinuous in $\theta$, and (W1) to (W4) hold on $\Theta = [a, b]$
with $a > 0$. And a non-compact $\Theta$ needs a separate argument that the
maximiser does not escape to infinity.

**Where (W3) bites.** [Ferguson (1982)](https://www.jstor.org/stable/2287314)
published a model on the compact
interval $\Theta = [0,1]$, identifiable and continuous in $\theta$, whose
density contains a spike that sharpens without bound as $\theta \to 1$. The
maximum likelihood estimate converges to 1 almost surely whatever the true
value. The envelope condition (W3) is what fails. The normal mixture of the
undergraduate tier is the cruder version, where $\sup L = \infty$ and no
maximiser exists at all.

## Asymptotic normality with the remainder controlled

The core tier's Taylor expansion wrote the remainder as $o_p$ and referred to
Casella and Berger. The following version, due to Cramér, makes the control
explicit.

**Theorem (Cramér).** Let $\Theta$ be an open interval containing $\theta_0$.
Suppose the support of $f(\cdot;\theta)$ does not depend on $\theta$,
$\ln f(x;\theta)$ is three times differentiable in $\theta$, differentiation
under the integral sign is valid twice, and $0 < I(\theta_0) < \infty$. Suppose
also that there are $c > 0$ and $M$ with
$|\partial_\theta^3 \ln f(x;\theta)| \le M(x)$ for $|\theta - \theta_0| < c$ and
$\mathbb{E}_{\theta_0}M(X) < \infty$. Then every consistent sequence of roots
$\hat\theta_n$ of $\ell_n'(\theta) = 0$ satisfies
$\sqrt n(\hat\theta_n - \theta_0) \xrightarrow{d} N\big(0, 1/I(\theta_0)\big)$.

*Proof.* On the event $\{|\hat\theta_n - \theta_0| < c\}$, whose probability
tends to 1, Taylor's theorem with the Lagrange remainder gives some
$\tilde\theta_n$ between $\hat\theta_n$ and $\theta_0$ with

$$0 = \ell_n'(\hat\theta_n) = \ell_n'(\theta_0) + (\hat\theta_n - \theta_0)\,\ell_n''(\theta_0) + \tfrac12(\hat\theta_n - \theta_0)^2\,\ell_n'''(\tilde\theta_n)$$

Divide by $\sqrt n$ and rearrange:

$$\sqrt n(\hat\theta_n - \theta_0) = \frac{n^{-1/2}\,\ell_n'(\theta_0)}{-n^{-1}\ell_n''(\theta_0) - \tfrac12(\hat\theta_n - \theta_0)\,n^{-1}\ell_n'''(\tilde\theta_n)}$$

The numerator is a normalised sum of i.i.d. terms with mean 0 and variance
$I(\theta_0)$ by the score identity, so it converges to $N(0, I(\theta_0))$. In
the denominator, $-n^{-1}\ell_n''(\theta_0) \xrightarrow{p} I(\theta_0)$ by the
weak law and the information equality. The remainder satisfies
$|n^{-1}\ell_n'''(\tilde\theta_n)| \le n^{-1}\sum_i M(X_i) \xrightarrow{p} \mathbb{E}M < \infty$,
so it is bounded in probability. Multiplied by
$\hat\theta_n - \theta_0 = o_p(1)$, it vanishes. Slutsky's theorem gives the
limit $N\big(0, I(\theta_0)/I(\theta_0)^2\big)$. $\square$

The theorem applies to a consistent *root*. Cramér also showed that such a root
exists with probability tending to 1, and Wald's theorem identifies the global
maximiser as one when the likelihood has several peaks. In $\mathbb{R}^k$ the
same proof, with the Hessian matrix and a uniform bound on third derivatives,
gives the limit $N(0, I(\theta_0)^{-1})$.

**The conditions are sufficient, not necessary.** For the Laplace location
model $f(x;\theta) = \tfrac12 e^{-|x - \theta|}$, $\ln f$ is not differentiable
at $\theta = x$, and $\partial_\theta^2 \ln f = 0$ wherever it exists. The
"expected second derivative" definition gives $I = 0$, while the score
$\operatorname{sign}(x - \theta)$ has variance 1. The information equality fails
because the second interchange of derivative and integral is illegal. Yet the
maximum likelihood estimate is the sample median, and by the binomial argument
of the previous chapter's deeper undergraduate section,
$\sqrt n(\hat\theta_n - \theta) \to N\big(0, 1/(4f(\theta)^2)\big) = N(0, 1)$,
which is $1/I$ with $I$ defined as the score variance. The modern condition
that covers this case is differentiability in quadratic mean: $\sqrt{f_\theta}$
is differentiable in $L^2$, with derivative $\tfrac12\dot\ell_\theta\sqrt{f_\theta}$.
It needs no second derivatives, and it delivers the whole local theory,
including the Hájek-Le Cam bounds, with $I = \mathbb{E}[\dot\ell_\theta^2]$ as the
definition.

**Zero information changes the rate.** The condition $I(\theta_0) > 0$ fails in
the model $X_i \sim N(\theta^2, 1)$ at $\theta_0 = 0$. The score for one
observation is $2\theta(x - \theta^2)$, which is identically zero at $\theta = 0$,
so $I(0) = 0$. The maximum likelihood estimate satisfies
$\hat\theta_n^2 = \max(\bar X, 0)$, and since $\sqrt n\,\bar X \sim N(0,1)$ at the
truth, $n^{1/4}|\hat\theta_n| \xrightarrow{d} \sqrt{\max(Z, 0)}$. The rate is
$n^{1/4}$, not $\sqrt n$, and the limit is not normal. The model is also not
identifiable in the sign of $\theta$, which is the usual reason information
vanishes: the parameter enters the distribution only through a function whose
derivative is zero at the truth.

## The sandwich, derived, and a count model that needs it

**Theorem.** Let $X_1, \dots, X_n$ be i.i.d. from a distribution $P$ that need not
lie in the model. Suppose $\theta^\star$ is the unique maximiser of
$\mathbb{E}_P \ln f(X;\theta)$, interior to $\Theta$, that $\hat\theta_n \to \theta^\star$,
and that the third-derivative envelope of the previous theorem holds under $P$.
Write $\psi = \partial_\theta \ln f$,
$A = -\mathbb{E}_P\,\psi'(X;\theta^\star)$ and
$B = \mathbb{E}_P\,\psi(X;\theta^\star)^2$, with $A > 0$. Then
$\sqrt n(\hat\theta_n - \theta^\star) \xrightarrow{d} N(0, B/A^2)$.

*Proof.* The first-order condition for $\theta^\star$, with one interchange of
derivative and expectation, is $\mathbb{E}_P\,\psi(X;\theta^\star) = 0$. That is
the only property of the score the previous proof used for the numerator. The
same expansion gives numerator $\to N(0, B)$ and denominator $\to A$, and the
information equality, which would say $A = B$, is never invoked. $\square$

In $\mathbb{R}^k$ the variance is $A^{-1}BA^{-1}$, the bread-meat-bread form
that gives the estimator its name. You estimate it by plugging in
$\hat A = -n^{-1}\sum_i \psi'(X_i;\hat\theta)$ and
$\hat B = n^{-1}\sum_i \psi(X_i;\hat\theta)^2$.

**Overdispersed counts.** Fit a Poisson model to counts whose variance exceeds
their mean. The score is $\psi(x;\lambda) = x/\lambda - 1$, so
$\lambda^\star = \mathbb{E}_P X = \mu$, and

$$A = \frac{\mathbb{E}_P X}{\lambda^{\star 2}} = \frac1\mu, \qquad B = \frac{\operatorname{Var}_P(X)}{\mu^2}, \qquad \frac{B}{A^2} = \operatorname{Var}_P(X)$$

The model-based variance is $1/A = \mu$. The ratio of true to model-based
variance is the dispersion $\operatorname{Var}_P(X)/\mu$, and the plug-in
sandwich reduces to the divide-by-$n$ sample variance. The sandwich recovers
exactly what the Poisson model forgot.

Take negative binomial data with mean 4 and variance 12, and $n = 50$. The
model-based standard error is $\sqrt{4/50} \approx 0.283$, and the true one is
$\sqrt{12/50} \approx 0.490$. A simulation of 20 000 samples gives an empirical
standard deviation of 0.490. The model-based 95% interval covers the true mean
in 73.7% of samples, against the theoretical $2\Phi(1.96/\sqrt 3) - 1 \approx 0.742$.
The sandwich interval, with the divide-by-$n$ plug-in, covers about 93%,
short of 95% only through the usual small-sample slack of an estimated
variance. The target $\lambda^\star = \mu$ is
still the population mean, so the point estimate is fine. Only its claimed
precision was wrong. This is the logic of quasi-likelihood: a correctly
specified mean with a misspecified variance still gives consistent estimates,
and the sandwich repairs the inference.

## Neyman-Scott repaired: marginal and conditional likelihood

The core tier showed the joint maximum likelihood estimate of $\sigma^2$
converging to $\sigma^2/2$. Two general repairs remove the incidental
parameters before maximising, and both are exact in this example.

**Marginal likelihood.** The differences $D_i = X_{i1} - X_{i2}$ are
$N(0, 2\sigma^2)$ whatever the $\mu_i$. Their likelihood involves $\sigma^2$
alone, and maximising it gives

$$\tilde\sigma^2 = \frac{1}{2n}\sum_{i=1}^n D_i^2 = 2\hat\sigma^2$$

which is unbiased and consistent. This is restricted maximum likelihood in
miniature. In a linear model with $N$ observations and $p$ mean parameters, the
maximum likelihood variance estimate is the residual sum of squares over $N$,
biased by the factor $(N - p)/N$, and the restricted estimate divides by
$N - p$. Neyman-Scott has $N = 2n$ and $p = n$, so the factor is exactly
$\tfrac12$: the incidental-parameter failure is the degrees-of-freedom
correction, taken to the limit where it no longer vanishes.

**Conditional likelihood.** Binary panels make the same failure worse and the
repair more interesting. Let $Y_{i1}, Y_{i2}$ be independent with
$P(Y_{i1} = 1) = \Lambda(\alpha_i)$ and $P(Y_{i2} = 1) = \Lambda(\alpha_i + \beta)$,
where $\Lambda(u) = e^u/(1 + e^u)$ and each unit has its own intercept
$\alpha_i$.

*Joint maximum likelihood converges to $2\beta$.* A unit with outcomes $(0,0)$
or $(1,1)$ sends $\hat\alpha_i$ to $\mp\infty$ and contributes a factor tending
to 1, carrying no information about $\beta$. For a unit with outcomes $(0,1)$,
maximising $(1 - \Lambda(\alpha))\Lambda(\alpha + \beta)$ over $\alpha$ gives the
condition $\Lambda(\alpha) + \Lambda(\alpha + \beta) = 1$, so $\alpha = -\beta/2$,
and the maximised factor is $\Lambda(\beta/2)^2$. A unit with outcomes $(1,0)$
gives the same $\alpha$ and the factor $(1 - \Lambda(\beta/2))^2$. With $n_{01}$
and $n_{10}$ units of the two discordant types, the profile log-likelihood is
$2n_{01}\ln\Lambda(\beta/2) + 2n_{10}\ln(1 - \Lambda(\beta/2))$, maximised at

$$\hat\beta = 2\ln\frac{n_{01}}{n_{10}}$$

*Conditioning on the sufficient statistic removes $\alpha_i$.* Given
$Y_{i1} + Y_{i2} = 1$, the probability of the order $(0,1)$ is

$$\frac{(1 - \Lambda(\alpha_i))\Lambda(\alpha_i + \beta)}{(1 - \Lambda(\alpha_i))\Lambda(\alpha_i + \beta) + \Lambda(\alpha_i)(1 - \Lambda(\alpha_i + \beta))} = \frac{e^{\alpha_i + \beta}}{e^{\alpha_i + \beta} + e^{\alpha_i}} = \Lambda(\beta)$$

free of $\alpha_i$. The conditional likelihood is binomial in $n_{01}$ out of
$n_{01} + n_{10}$ with success probability $\Lambda(\beta)$, so
$\tilde\beta = \ln(n_{01}/n_{10})$, and the law of large numbers gives
$n_{01}/n_{10} \to e^\beta$. So $\tilde\beta \to \beta$ and $\hat\beta \to 2\beta$.
The two formulas say more than the limits: $\hat\beta = 2\tilde\beta$ exactly,
in every sample. The conditional estimator and its consistency are due to
[Andersen (1970)](https://www.jstor.org/stable/2984535), and
[Abrevaya (1997)](<https://doi.org/10.1016/S0165-1765(97)00044-X>) proved the
exact factor of 2 for two periods with general covariates.
A simulation with $\beta = 0.8$, intercepts drawn from $N(0, 1.5^2)$, and
200 000 units gives $\tilde\beta = 0.799$ and $\hat\beta = 1.598$. Conditioning
works here because $\alpha_i$ enters an exponential family with sufficient
statistic $Y_{i1} + Y_{i2}$. Without that structure, as in a probit version of
the same model, no exact conditional likelihood exists, and the incidental
parameter problem has only approximate fixes.

## A parameter on the boundary: half-normal limits and a chi-square mixture

The interior-point condition fails in a way that matters in practice whenever a
variance component, a mixing proportion, or a constrained effect might be zero.
The simplest case shows the whole structure.

Let $X_1, \dots, X_n \sim N(\mu, 1)$ with $\Theta = [0, \infty)$ and true
$\mu_0 = 0$. The constrained maximum likelihood estimate is
$\hat\mu = \max(\bar X, 0)$, so

$$\sqrt n\,\hat\mu = \max(\sqrt n\,\bar X, 0) \xrightarrow{d} \max(Z, 0), \qquad Z \sim N(0,1)$$

The limit has an atom of mass $\tfrac12$ at 0 and a half-normal density on
$(0, \infty)$. It is not normal, and $\hat\mu$ is biased upward even in the
limit. The likelihood ratio statistic for $H_0 : \mu = 0$ is
$2\big(\ell(\hat\mu) - \ell(0)\big) = n\hat\mu^2 = \max(\sqrt n\,\bar X, 0)^2$,
whose limit is the mixture $\tfrac12\chi^2_0 + \tfrac12\chi^2_1$, with $\chi^2_0$
the point mass at 0. The 5% critical value solves
$\tfrac12 P(\chi^2_1 > c) = 0.05$, giving $c = \chi^2_{1, 0.10} \approx 2.706$
instead of 3.841. In a simulation with $n = 25$, $\hat\mu = 0$ in 49.8% of
samples, the statistic exceeds 2.706 in 4.9%, and it exceeds 3.841 in only
2.4%. The naive test is conservative and gives away power.

[Chernoff (1954)](https://doi.org/10.1214/aoms/1177728725) found the general
form of the likelihood ratio limit. When $\theta_0$ lies on the boundary of a
parameter set that looks locally like a convex cone $C$, the statistic
converges to the squared distance, in the metric of $I(\theta_0)$, from a
Gaussian vector to $C$, which is a weighted mixture of chi-square
distributions, sometimes written $\bar\chi^2$. The matching statement for the
estimator, that $\sqrt n(\hat\theta_n - \theta_0)$ converges to the projection of
an $N(0, I(\theta_0)^{-1})$ vector onto $C$, is usually credited to
[Self and Liang (1987)](https://www.jstor.org/stable/2289471), who also worked
out the cases that arise in testing variance components in mixed models, where
the software default of a $\chi^2_1$ reference distribution is wrong in exactly
this way.

## Further reading

- [Wald (1949), Note on the consistency of the maximum likelihood estimate](https://projecteuclid.org/journals/annals-of-mathematical-statistics/volume-20/issue-4/Note-on-the-Consistency-of-the-Maximum-Likelihood-Estimate/10.1214/aoms/1177729952.full).
  The original compactness proof, a few pages long, with the conditions this
  section
  used.
- [van der Vaart, Asymptotic Statistics](https://www.cambridge.org/core/books/asymptotic-statistics/A3C7DAD3F7E66A1FA60E9C8FE132EE1D).
  Chapter 5 treats consistency and asymptotic normality of M-estimators in
  general, including the sandwich. Chapter 7 develops differentiability in
  quadratic mean and local asymptotic normality.
- [White (1982), Maximum likelihood estimation of misspecified models](https://doi.org/10.2307/1912526).
  The paper that established the Kullback-Leibler target and the sandwich
  variance for misspecified likelihoods, with a test of the information
  equality.
- [Neyman and Scott (1948), Consistent estimates based on partially consistent observations](https://doi.org/10.2307/1914288).
  The incidental parameter problem as originally posed, with the paired-normal
  example and several others.
- [Wasserman, 36-705 lecture notes](https://www.stat.cmu.edu/~larry/=stat705/).
  Lecture notes 15 give a uniform-law version of the consistency proof, a
  useful contrast with Wald's compactness argument.
