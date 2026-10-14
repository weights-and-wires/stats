---
tier: undergrad
minutes: 24
sources:
  - "Wackerly §6.1–6.6"
  - "Casella & Berger §2.1"
  - "Casella & Berger §2.3"
  - "Casella & Berger §4.3"
  - "Casella & Berger §4.6"
questions:
  - q: "X is Uniform(0, 1). Why does Y = −2 ln X have density (1/2)e^{−y/2} on y > 0, and why is there a minus sign to deal with?"
    a: "The map g(x) = −2 ln x is decreasing on (0, 1), with inverse x = e^{−y/2} and derivative dx/dy = −(1/2)e^{−y/2}. The change-of-variable formula multiplies f_X at the inverse, which is 1, by the absolute value of that derivative, giving (1/2)e^{−y/2} for y > 0. The absolute value is there because a decreasing map reverses the order of the events: F_Y(y) = P(X ≥ e^{−y/2}) = 1 − F_X(e^{−y/2}), and the minus sign in front of F_X cancels the negative derivative of the inverse, so the density comes out positive."
  - q: "To find the density of U = X/(X + Y) from the joint density of X and Y, why do you introduce a second variable such as V = X + Y?"
    a: "The two-variable change-of-variable formula needs a one-to-one map from (x, y) to a pair (u, v), because only then does the Jacobian of the inverse map exist. A single function U of two variables is not one-to-one, so you add an auxiliary variable V that makes the pair invertible, apply the formula to get the joint density of (U, V), and then integrate V out. A good choice of V makes the inverse map and the final integral easy; for the Gamma case, V = X + Y makes the joint density factor, so U and V turn out to be independent."
  - q: "N is Poisson(λ), and given N, S counts how many of N independent trials succeed, each with probability p. Use generating functions to show S is Poisson(λp)."
    a: "S is a random sum of N Bernoulli(p) variables, so its pgf is G_N(G_X(s)). The Bernoulli pgf is G_X(s) = 1 − p + ps, and the Poisson pgf is G_N(s) = e^{λ(s − 1)}. Substituting gives e^{λ(1 − p + ps − 1)} = e^{λp(s − 1)}, which is the pgf of a Poisson(λp) variable. A pgf determines its distribution, so S is Poisson(λp)."
  - q: "X₁ ~ Gamma(2, λ = 3) and X₂ ~ Gamma(5, λ = 3) are independent. What is the distribution of X₁ + X₂, and why would the argument fail if the rates differed?"
    a: "The mgf of Gamma(α, λ) is (λ/(λ − t))^α for t < λ, so the mgf of the sum is (3/(3 − t))² (3/(3 − t))⁵ = (3/(3 − t))⁷, the mgf of Gamma(7, 3). By uniqueness the sum is Gamma(7, 3). With different rates the product (λ₁/(λ₁ − t))^{α₁}(λ₂/(λ₂ − t))^{α₂} is not of the form (λ/(λ − t))^α for any single λ and α, so it does not identify a Gamma distribution; the sum still has a distribution, but it is not a Gamma."
  - q: "The characteristic function of a standard Cauchy variable is e^{−|t|}. What is the distribution of the mean of n independent standard Cauchy variables?"
    a: "The characteristic function of a sum of independent variables is the product of theirs, and scaling by 1/n replaces t by t/n. So the mean has characteristic function (e^{−|t/n|})^n = e^{−|t|}, which is the standard Cauchy characteristic function again. The mean of n Cauchy variables is standard Cauchy, exactly as spread out as one observation, so averaging buys nothing. An mgf could not show this, because the Cauchy has no mgf."
---

You know how one customer's service time is distributed, and you want the time five customers take, or the distribution of a ratio of two independent normals. [Several variables at once](/book/10-several-variables-at-once)
listed three methods for jobs like these: the cdf method, the Jacobian, and the
mgf. This chapter turns each one into a procedure you can run, adds convolution
and the probability generating function, and works the standard cases that
exams and later chapters rely on.

## What you already know

- If $Y = g(X)$ with $g$ monotone and differentiable, then $f_Y(y) = f_X(g^{-1}(y))\,\lvert d g^{-1}(y)/dy\rvert$.
- For a one-to-one map $(X, Y) \to (U, V)$, the joint density picks up the factor $\lvert J\rvert$, with $J = \partial(x, y)/\partial(u, v)$.
- For independent $X$ and $Y$, $M_{X+Y}(t) = M_X(t)\,M_Y(t)$, and an mgf that exists near 0 determines its distribution.
- Gamma($\alpha, \lambda$) has density $\lambda^\alpha x^{\alpha-1}e^{-\lambda x}/\Gamma(\alpha)$ on $x > 0$ and mgf $(\lambda/(\lambda - t))^\alpha$ for $t < \lambda$; $\chi^2_k$ is Gamma($k/2, 1/2$).
- Conditioning averages out: $\mathbb{E}[Y] = \mathbb{E}[\mathbb{E}[Y \mid X]]$.

## The cdf method and the change-of-variable formula

The cdf method always works. To find the distribution of $Y = g(X)$, write the event $\{Y \le y\}$ as an event about $X$,
compute its probability, and differentiate.

Take $U \sim \text{Uniform}(0, 1)$ and $Y = -2\ln U$. The map is decreasing, so
$Y \le y$ exactly when $U \ge e^{-y/2}$:

$$F_Y(y) = P(U \ge e^{-y/2}) = 1 - e^{-y/2}, \qquad f_Y(y) = \tfrac12 e^{-y/2}, \quad y > 0$$

So $Y$ is exponential with mean 2, which is Gamma($1, 1/2$), which is
$\chi^2_2$. Box–Muller, later in this chapter, uses exactly this fact.

When $g$ is monotone and differentiable with a non-zero derivative, the same
steps give the change-of-variable formula. For increasing $g$, differentiating
$F_X(g^{-1}(y))$ gives $f_X(g^{-1}(y))\,(g^{-1})'(y)$. For decreasing $g$, the
cdf is $1 - F_X(g^{-1}(y))$, and its derivative carries a minus sign that
cancels the negative $(g^{-1})'$. Both cases are one formula with an absolute
value:

$$f_Y(y) = f_X\big(g^{-1}(y)\big)\left\lvert \frac{d}{dy}g^{-1}(y)\right\rvert$$

A linear map is the most common case. If $Y = aX + b$ with $a \ne 0$, then
$f_Y(y) = f_X((y - b)/a)/\lvert a\rvert$, which is why a linear function of a
normal is normal.

## Transformations that are not one-to-one

When several values of $x$ map to the same $y$, the probability arriving at $y$
comes from all of them. Split the support into pieces on which $g$ is monotone,
apply the formula on each piece, and add:

$$f_Y(y) = \sum_{x_i:\, g(x_i) = y} \frac{f_X(x_i)}{\lvert g'(x_i)\rvert}$$

For $Z \sim N(0, 1)$ and $Y = Z^2$, each $y > 0$ has the two preimages
$\pm\sqrt y$, and $\lvert g'(\pm\sqrt y)\rvert = 2\sqrt y$:

$$f_Y(y) = 2\cdot\frac{\phi(\sqrt y)}{2\sqrt y} = \frac{1}{\sqrt{2\pi}}\,y^{-1/2}e^{-y/2}, \qquad y > 0$$

This is the Gamma($1/2, 1/2$) density, so $Z^2 \sim \chi^2_1$, the fact
[The standard families](/book/09-the-standard-families) asked you to take on
trust. When the support is not symmetric, the number of preimages changes with
$y$. For $X \sim \text{Uniform}(-1, 2)$ and $Y = X^2$, values of $y$ in
$(0, 1)$ have two preimages and values in $(1, 4)$ have one, so the density has
two pieces.

## Two variables and an auxiliary variable

For a single function $U = g(X, Y)$, the Jacobian method needs a second
function to make the map invertible. The procedure has the following four
steps:

1. Choose an auxiliary variable $V$ so that $(x, y) \mapsto (u, v)$ is one-to-one.
2. Solve for $x(u, v)$ and $y(u, v)$, and compute $J = \partial(x, y)/\partial(u, v)$.
3. Write $f_{U,V}(u, v) = f_{X,Y}(x(u,v), y(u,v))\,\lvert J\rvert$ on the image of the support.
4. Integrate $v$ out to get $f_U$.

**Ratios.** For $Z = X/Y$, take $W = Y$. Then $x = zw$, $y = w$, and $J = w$, so

$$f_Z(z) = \int_{-\infty}^{\infty} \lvert w\rvert\, f_{X,Y}(zw, w)\,dw$$

For independent standard normals the integrand is
$\lvert w\rvert e^{-w^2(1+z^2)/2}/(2\pi)$, which integrates to
$f_Z(z) = 1/[\pi(1 + z^2)]$. A ratio of independent standard normals is
standard Cauchy, and it has no mean.

**Beta from Gammas.** Let $X \sim \text{Gamma}(\alpha, \lambda)$ and
$Y \sim \text{Gamma}(\beta, \lambda)$ be independent, with $U = X/(X+Y)$ and
$V = X + Y$. The inverse is $x = uv$, $y = (1-u)v$, and $J = v$. Substituting,

$$f_{U,V}(u, v) = \frac{u^{\alpha-1}(1-u)^{\beta-1}}{B(\alpha, \beta)}\cdot\frac{\lambda^{\alpha+\beta}v^{\alpha+\beta-1}e^{-\lambda v}}{\Gamma(\alpha+\beta)}, \qquad 0 < u < 1,\ v > 0$$

The joint density factors over a rectangle, so $U \sim \text{Beta}(\alpha, \beta)$,
$V \sim \text{Gamma}(\alpha+\beta, \lambda)$, and the two are independent. The common rate $\lambda$ drops out of the proportion entirely.

**Box–Muller.** Take independent standard normals $X$ and $Y$, and change to
$S = X^2 + Y^2$ and the angle $\Theta$. With $x = \sqrt s\cos\theta$ and
$y = \sqrt s\sin\theta$, the Jacobian is $1/2$, so

$$f_{S,\Theta}(s, \theta) = \frac{1}{2\pi}e^{-s/2}\cdot\frac12 = \underbrace{\tfrac12 e^{-s/2}}_{s > 0}\cdot\underbrace{\tfrac{1}{2\pi}}_{0 < \theta < 2\pi}$$

$S$ is exponential with mean 2, $\Theta$ is uniform, and they are independent.
Run the map backwards: draw $U_1, U_2$ uniform, set $S = -2\ln U_1$ from the
first section and $\Theta = 2\pi U_2$, and $\sqrt S\cos\Theta$ and
$\sqrt S\sin\Theta$ are two independent standard normals.

## Convolution for sums

For a sum, the auxiliary-variable recipe with $Z = X + Y$ and $W = X$ has
$\lvert J\rvert = 1$. For independent $X$ and $Y$ it gives the **convolution**
formulas:

$$p_Z(z) = \sum_{k} p_X(k)\,p_Y(z - k), \qquad f_Z(z) = \int_{-\infty}^{\infty} f_X(x)\,f_Y(z - x)\,dx$$

For two independent Uniform(0, 1) variables, the
integrand is 1 when $0 < x < 1$ and $0 < z - x < 1$. For $0 < z < 1$ that is
$0 < x < z$, and for $1 < z < 2$ it is $z - 1 < x < 1$, so $f_Z(z) = z$ and
$f_Z(z) = 2 - z$ on the two pieces: a triangle. For two independent
Exponential($\lambda$) variables,
$f_Z(z) = \int_0^z \lambda e^{-\lambda x}\lambda e^{-\lambda(z-x)}\,dx = \lambda^2 z e^{-\lambda z}$,
the Gamma($2, \lambda$) density. In the discrete case, convolving two Poisson
pmfs and applying the binomial theorem gives Poisson($\lambda_1 + \lambda_2$).

Convolution works for any independent pair, but it becomes tedious fast, which motivates the transforms that follow.

## Probability generating functions

For $X$ taking values in $\{0, 1, 2, \dots\}$, the **probability generating
function** (pgf) is

$$G_X(s) = \mathbb{E}[s^X] = \sum_{k=0}^{\infty} p_X(k)\,s^k, \qquad \lvert s\rvert \le 1$$

It always exists on that range, and $G_X(1) = 1$. It stores the pmf as coefficients, so $p_X(k) = G_X^{(k)}(0)/k!$, and it stores factorial
moments at $s = 1$:

$$G_X'(1) = \mathbb{E}[X], \qquad G_X''(1) = \mathbb{E}[X(X-1)], \qquad \operatorname{Var}(X) = G_X''(1) + G_X'(1) - G_X'(1)^2$$

The pgf and the mgf are the same object written two ways,
$M_X(t) = G_X(e^t)$. The pgfs of the counting families are short:

| Distribution | pgf $G_X(s)$ |
|---|---|
| Bernoulli($p$) | $1 - p + ps$ |
| Binomial($n, p$) | $(1 - p + ps)^n$ |
| Poisson($\lambda$) | $e^{\lambda(s-1)}$ |
| Geometric($p$) on $\{1, 2, \dots\}$ | $ps/[1 - (1-p)s]$ |

For independent $X$ and $Y$, $G_{X+Y}(s) = \mathbb{E}[s^X s^Y] = G_X(s)G_Y(s)$,
and a pgf determines its pmf. A Binomial($n, p$) is a sum of $n$ Bernoulli
trials because its pgf is the $n$th power of theirs.

## Random sums

Let $S = X_1 + \dots + X_N$, where the $X_i$ are i.i.d., $N$ is a count
independent of them, and $S = 0$ when $N = 0$. Condition on $N$:
$\mathbb{E}[s^S \mid N = n] = G_X(s)^n$, and averaging over $N$ gives

$$G_S(s) = G_N\big(G_X(s)\big), \qquad M_S(t) = G_N\big(M_X(t)\big)$$

where the second form handles continuous $X_i$. Differentiating, or applying
the laws of total expectation and total variance, gives

$$\mathbb{E}[S] = \mathbb{E}[N]\,\mathbb{E}[X], \qquad \operatorname{Var}(S) = \mathbb{E}[N]\operatorname{Var}(X) + \operatorname{Var}(N)\,\mathbb{E}[X]^2$$

The variance adds the spread of each term to the spread in how many terms there are. A Poisson($\lambda$) number of Bernoulli($p$) trials
gives $G_S(s) = e^{\lambda(1 - p + ps - 1)} = e^{\lambda p(s-1)}$, so $S$ is
Poisson($\lambda p$). This is **thinning**: if each of a Poisson number of
arrivals is kept with probability $p$, the kept ones are still Poisson. The
same composition drives branching processes, where the chance a family line
dies out is the smallest root of $G(s) = s$ in $[0, 1]$, with $G$ the
offspring pgf.

## Moment generating functions as identifiers

The mgf method has two steps. Multiply the mgfs of independent terms, and then
recognise the product as the mgf of a named family. Uniqueness, from
[Expectation and moments](/book/08-expectation-and-moments), does the rest.
The following table lists the families that are closed under independent sums:

| Terms (independent) | Sum |
|---|---|
| Binomial($n_i, p$), common $p$ | Binomial($\sum n_i, p$) |
| Poisson($\lambda_i$) | Poisson($\sum\lambda_i$) |
| $N(\mu_i, \sigma_i^2)$, weights $a_i$ | $N(\sum a_i\mu_i, \sum a_i^2\sigma_i^2)$ |
| Gamma($\alpha_i, \lambda$), common $\lambda$ | Gamma($\sum\alpha_i, \lambda$) |
| $\chi^2_{k_i}$ | $\chi^2_{\sum k_i}$ |

The mgf also handles a change of scale, since $M_{cX}(t) = M_X(ct)$. For
$X \sim \text{Gamma}(\alpha, \lambda)$, this gives
$cX \sim \text{Gamma}(\alpha, \lambda/c)$, so $2\lambda X \sim \chi^2_{2\alpha}$.
That identity turns a total of exponential waiting times into a chi-square statistic, a pivot for exact intervals on a rate.

The mgf fails for heavy tails, because $\mathbb{E}[e^{tX}]$ can be infinite
for every $t \ne 0$. The **characteristic function**
$\varphi_X(t) = \mathbb{E}[e^{itX}]$ repairs this. It exists for every
distribution because $\lvert e^{itX}\rvert = 1$, it determines the
distribution, and it multiplies over independent sums. The standard Cauchy has
$\varphi(t) = e^{-\lvert t\rvert}$, so the mean of $n$ independent copies has
$\varphi(t/n)^n = e^{-\lvert t\rvert}$: the average of Cauchy observations is
exactly as spread out as one observation.

## Assumptions and when they fail

- **Monotonicity and a non-zero derivative.** Without them, use the cdf method or the sum over preimages.
- **A one-to-one map with the right support.** The Jacobian formula holds only
  on the image of the support. Forgetting to transform the support, such as
  $0 < u < 1$ and $v > 0$, is the most common error in these problems.
- **Independence for convolution and products of transforms.** For dependent
  terms, $f_{X+Y}(z) = \int f_{X,Y}(x, z - x)\,dx$ still holds, but no product
  of marginal transforms gives the answer.
- **Matching parameters for reproductive families.** Gammas must share a rate
  and binomials a success probability; otherwise the sum is not in the family.
- **$N$ independent of the terms in a random sum.** Otherwise $G_N(G_X(s))$ and the mean formula both fail.
- **An mgf in an open interval around 0.** Cauchy and other heavy-tailed laws
  have none; use the characteristic function.

## A worked example

An insurer receives $N \sim \text{Poisson}(4)$ claims a month. Claim sizes
$X_i$, in thousands of rupees, are independent Exponential with mean 2, so
$\mathbb{E}[X] = 2$ and $\operatorname{Var}(X) = 4$. The month's payout is
$S = X_1 + \dots + X_N$.

The random-sum formulas give the first two moments:

$$\mathbb{E}[S] = 4 \times 2 = 8, \qquad \operatorname{Var}(S) = 4 \times 4 + 4 \times 2^2 = 32$$

so the standard deviation is $\sqrt{32} \approx 5.66$. The mgf is
$M_S(t) = \exp\{4[1/(1 - 2t) - 1]\}$ for $t < 1/2$, which matches no named
family. $S$ is a mixed distribution: it has an atom $P(S = 0) = e^{-4}
\approx 0.0183$ and a density elsewhere.

For the tail $P(S > 15)$, condition on $N$. Given $N = n \ge 1$, $S$ is a sum
of $n$ exponentials with rate $1/2$, so it is Gamma($n, 1/2$). The following
code sums those tails against the Poisson weights and checks the result by
simulation:

```python
import numpy as np
from scipy import stats

lam, mean_claim, threshold = 4, 2.0, 15
# Given N = n >= 1, S is a sum of n exponentials: Gamma(n, rate 1/2)
n = np.arange(1, 80)
exact = np.sum(stats.poisson.pmf(n, lam)
               * stats.gamma.sf(threshold, a=n, scale=mean_claim))

rng = np.random.default_rng(1)
counts = rng.poisson(lam, size=200_000)
totals = np.array([rng.exponential(mean_claim, k).sum() for k in counts])
print(round(exact, 4), (totals > threshold).mean(), (totals == 0).mean())
```

The exact tail is $0.1156$, and the simulation agrees to about three decimal
places. A normal approximation with mean 8 and standard deviation 5.66 gives
$P(Z > 1.237) \approx 0.108$, which understates the risk. The payout is skewed to the right, so reserves set from the normal curve are too small.

## Stepping up

This tier treated each transformation as a calculation and took two facts on
trust: that an mgf or characteristic function determines its distribution, and
that you can differentiate under the expectation to extract moments. The postgraduate tiers of
[Expectation and moments](/book/08-expectation-and-moments) and
[Large samples](/book/12-large-samples) state these facts as theorems with
their conditions. They explain why a characteristic function determines a
distribution, where the moment sequence alone does not, and use Lévy's
continuity theorem to turn convergence of characteristic functions into
convergence in distribution, which is how the central limit theorem is proved.
