---
tier: research
minutes: 26
sources:
  - title: "Hastie, Montanari, Rosset, and Tibshirani (2022), Surprises in high-dimensional ridgeless least squares interpolation"
    url: "https://arxiv.org/abs/1903.08560"
  - title: "Bartlett, Long, Lugosi, and Tsigler (2020), Benign overfitting in linear regression"
    url: "https://arxiv.org/abs/1906.11300"
  - title: "Ali, Kolter, and Tibshirani (2019), A continuous-time view of early stopping for least squares"
    url: "https://arxiv.org/abs/1810.10082"
  - title: "von Oswald and colleagues (2023), Transformers learn in-context by gradient descent"
    url: "https://arxiv.org/abs/2212.07677"
  - title: "Besiroglu, Erdil, Barnett, and You (2024), Chinchilla scaling: a replication attempt"
    url: "https://arxiv.org/abs/2404.10102"
  - title: "Reiersøl (1950), Identifiability of a linear relation between variables which are subject to error, Econometrica"
    url: "https://doi.org/10.2307/1907835"
  - title: "Erickson and Whited (2002), Two-step GMM estimation of the errors-in-variables model using high-order moments, Econometric Theory"
    url: "https://doi.org/10.1017/s0266466602183101"
  - title: "Montanari and Saeed (2022), Universality of empirical risk minimization"
    url: "https://arxiv.org/abs/2202.08832"
---

## An exact risk calculation, worked in full

The core tier cited the exact risk curves of Hastie and colleagues. The
isotropic Gaussian case can be done by hand in finite samples, and doing it
shows exactly which tools the general theory needs.

**Set-up.** Rows of $X \in \mathbb{R}^{n\times p}$ are independent
$N(0, I_p)$, $y = X\beta + \varepsilon$ with $\varepsilon \sim N(0, \sigma^2I_n)$
independent of $X$, and $\hat\beta = X^+y$, the minimum-norm least squares
solution. For a fresh $x \sim N(0, I_p)$, the excess prediction risk is
$\mathbb{E}[(x^\top(\hat\beta - \beta))^2] = \mathbb{E}\lVert\hat\beta - \beta\rVert^2$,
so the target is $R(p, n) = \mathbb{E}\lVert\hat\beta - \beta\rVert^2$.

The proof needs two facts. First, if $W \sim \text{Wishart}_k(m, I)$ with
$m > k + 1$, then $\mathbb{E}[W^{-1}] = I_k/(m - k - 1)$. Second, the law of $X$
is invariant under $X \mapsto XO$ for orthogonal $O$, so the row space of
$X$ is a uniformly distributed $n$-dimensional subspace when $p > n$.

**Under-parametrised, $p < n - 1$.** Here $\hat\beta - \beta = (X^\top X)^{-1}X^\top\varepsilon$
and, conditioning on $X$,

$$R = \sigma^2\,\mathbb{E}\operatorname{tr}\big((X^\top X)^{-1}\big) = \frac{\sigma^2p}{n - p - 1},$$

since $X^\top X \sim \text{Wishart}_p(n, I)$.

**Over-parametrised, $p > n + 1$.** Here $\hat\beta = X^\top(XX^\top)^{-1}y = P\beta + X^\top(XX^\top)^{-1}\varepsilon$,
where $P$ projects onto the row space of $X$. The cross term has mean zero,
so $R$ splits into a bias and a variance. The variance is
$\sigma^2\,\mathbb{E}\operatorname{tr}\big((XX^\top)^{-1}\big) = \sigma^2n/(p - n - 1)$,
because $XX^\top \sim \text{Wishart}_n(p, I)$. The bias is
$\mathbb{E}\lVert(I - P)\beta\rVert^2 = \beta^\top(I - \mathbb{E}P)\beta$. Rotational
invariance forces $\mathbb{E}P = cI$, and $\operatorname{tr}P = n$ gives $c = n/p$.
So

$$R = \lVert\beta\rVert^2\Big(1 - \frac np\Big) + \frac{\sigma^2n}{p - n - 1}.$$

**The limit.** With $p/n \to \gamma$, the risk tends to
$\sigma^2\gamma/(1 - \gamma)$ for $\gamma < 1$ and to
$\lVert\beta\rVert^2(1 - 1/\gamma) + \sigma^2/(\gamma - 1)$ for $\gamma > 1$. Both
branches blow up at $\gamma = 1$, which is the double-descent peak. The
following table compares the finite-sample formula with a 400-replication
simulation at $n = 100$, $\sigma = 0.5$, and $\lVert\beta\rVert = 1$.

| $p$ | 20 | 50 | 80 | 95 | 120 | 150 | 200 | 400 |
|---|---|---|---|---|---|---|---|---|
| Formula | 0.063 | 0.255 | 1.053 | 5.94 | 1.48 | 0.844 | 0.753 | 0.834 |
| Simulation | 0.063 | 0.259 | 1.046 | 6.23 | 1.52 | 0.841 | 0.756 | 0.830 |

**What the calculation says.** For $\gamma > 1$, the limit is minimised at
$\gamma = 1/(1 - \sigma)$ when $\sigma < \lVert\beta\rVert = 1$, where it equals
$\sigma(2 - \sigma)$. At $\sigma = 0.5$, that is 0.75 at $\gamma = 2$, as the
table shows. That value beats the null estimator $\hat\beta = 0$, whose risk is
1, but it never beats the under-parametrised branch near $\gamma = 0$. In this
well-specified isotropic model, where the fit uses all $p$ true features,
over-parametrisation is survivable and never beneficial. Hastie and colleagues
show that in misspecified models, where the fit sees only some of the features
that generate $y$, the global minimum of the risk can fall at $\gamma > 1$. The
bias term $\lVert\beta\rVert^2(1 - 1/\gamma)$ is the reason: an isotropic
design spreads the signal evenly over directions the interpolator cannot see.
Benign overfitting needs an anisotropic spectrum, which is the subject of the
next section but one.

## Implicit regularisation: why gradient descent finds the minimum-norm solution

Neural networks are trained by gradient methods, not by computing $X^+y$. For
least squares the two coincide, and the proof is short.

**Proposition.** Run gradient descent on $L(w) = \frac1{2n}\lVert y - Xw\rVert^2$
from $w_0 = 0$ with step size $\eta < 2/\lambda_{\max}(X^\top X/n)$. The iterates
converge to $X^+y$.

*Proof.* The update $w_{t+1} = w_t + \frac\eta nX^\top(y - Xw_t)$ adds a vector
in $\operatorname{row}(X) = \operatorname{col}(X^\top)$ at every step, so every
iterate lies in $\operatorname{row}(X)$. On that subspace $L$ is strictly convex
and the step size makes the iteration a contraction, so $w_t$ converges to the
unique minimiser of $L$ within $\operatorname{row}(X)$. Every least squares
solution has the form $X^+y + v$ with $v \in \operatorname{null}(X) = \operatorname{row}(X)^\perp$,
and the only one in $\operatorname{row}(X)$ is $X^+y$. Since
$\lVert X^+y + v\rVert^2 = \lVert X^+y\rVert^2 + \lVert v\rVert^2$, it also has the
smallest norm. $\square$

The algorithm, not the objective, selects the interpolator. Early stopping
selects something else. Along a right singular vector with eigenvalue $s_j$
of $X^\top X/n$, gradient descent after $t$ steps keeps a fraction
$1 - (1 - \eta s_j)^t$ of the least squares coefficient, and ridge with penalty
$\lambda$ keeps $s_j/(s_j + \lambda)$. Both filters pass large-$s_j$ directions and
suppress small ones. Ali, Kolter, and Tibshirani make the analogy exact for
gradient flow: with the calibration $\lambda = 1/t$, the estimation risk of
gradient flow is at most 1.6862 times that of ridge, for every $t$, every
design, and every $\beta$. Their proof compares the two filters coordinate by
coordinate, the same move this section used.

## Effective ranks and when interpolation is benign

Bartlett, Long, Lugosi, and Tsigler replace the parameter count with two
effective ranks of the covariance $\Sigma$, with eigenvalues
$\lambda_1 \ge \lambda_2 \ge \cdots$:

$$r_k(\Sigma) = \frac{\sum_{i>k}\lambda_i}{\lambda_{k+1}}, \qquad R_k(\Sigma) = \frac{\big(\sum_{i>k}\lambda_i\big)^2}{\sum_{i>k}\lambda_i^2}.$$

Let $k^\ast$ be the smallest $k$ with $r_k(\Sigma) \ge bn$ for a universal
constant $b$. Up to universal constants and with high probability, the
variance part of the excess risk of the minimum-norm interpolator is of
order $\sigma^2\big(k^\ast/n + n/R_{k^\ast}(\Sigma)\big)$, with matching upper and
lower bounds. The bias part is controlled by
$\lVert\beta\rVert^2\lVert\Sigma\rVert\max\{\sqrt{r_0(\Sigma)/n},\, r_0(\Sigma)/n,\, \sqrt{\log(1/\delta)/n}\}$,
where $\delta$ is the failure probability of the high-probability statement. Overfitting is
benign when $r_0(\Sigma) = o(n)$, $k^\ast = o(n)$, and $n = o(R_{k^\ast}(\Sigma))$.

**A worked spectrum.** Take $s$ eigenvalues equal to 1 and $p - s$ equal to a
small $\epsilon$. For $k = s$, the tail is flat, so
$r_s = R_s = p - s$. If $s + \epsilon(p - s) < bn \le p - s$, then $k^\ast = s$,
and the variance is of order $\sigma^2\big(s/n + n/(p - s)\big)$. The bias
condition needs $r_0 = s + \epsilon(p - s) = o(n)$. All three hold for fixed
$s$, $p = n^2$, and $\epsilon = n^{-3/2}$: then $\epsilon p \approx n^{1/2}$ and
$n/p = 1/n$. The signal sits in a few strong directions, and a huge number of
weak directions absorb the noise that interpolation forces the fit to carry.
The isotropic case of the first section fails the first condition, since
$r_0(I_p) = p$ is not $o(n)$ when $p > n$, and its bias does not vanish.

## Errors in variables: a map, and the two regression lines as bounds

The core tier stated attenuation. The literature asks what can be recovered
and under which assumptions.

**Identification can fail completely.** In the classical model
$Y = \beta_0 + \beta_1X + \varepsilon$ and $W = X + U$, with $X$, $U$, and
$\varepsilon$ independent and Gaussian, the pair $(W, Y)$ is bivariate normal.
Its three second moments are
$\operatorname{Var}W = \sigma_X^2 + \sigma_U^2$,
$\operatorname{Var}Y = \beta_1^2\sigma_X^2 + \sigma_\varepsilon^2$, and
$\operatorname{Cov}(W, Y) = \beta_1\sigma_X^2$, and there are four unknowns. So
$\beta_1$ is not identified. The constraints $\sigma_U^2 \ge 0$ and
$\sigma_\varepsilon^2 \ge 0$ give $\operatorname{Cov}^2/\operatorname{Var}Y \le \sigma_X^2 \le \operatorname{Var}W$,
and with $\beta_1 = \operatorname{Cov}/\sigma_X^2$ and positive covariance,

$$\frac{\operatorname{Cov}(W, Y)}{\operatorname{Var}W} \le \beta_1 \le \frac{\operatorname{Var}Y}{\operatorname{Cov}(W, Y)}.$$

The lower end is the slope of $Y$ on $W$, and the upper end is the reciprocal
of the slope of $W$ on $Y$. The two regression lines of the school tier are
exactly the sharp bounds on the true slope, a result due to Gini (1921) and
Frisch (1934), and every value between them is
consistent with the data. For the school dataset the interval is
$[3.762, 3.807]$, narrow because $r = 0.994$.

**What restores identification.** Four lines of work each settled one route.

- *Non-Gaussianity.* [Reiersøl (1950)](https://doi.org/10.2307/1907835) proved
  that, with normal errors, $\beta_1$ is identified exactly when the latent $X$
  is not normal. This result underlies estimators built on higher moments,
  such as the generalised-method-of-moments estimator of
  [Erickson and Whited (2002)](https://doi.org/10.1017/s0266466602183101).
- *Known error variance or ratio.* A validation study that measures
  $\sigma_U^2$ turns the bounds into a point, the reliability-ratio
  correction. A known ratio $\sigma_\varepsilon^2/\sigma_U^2$ gives Deming
  regression, of which orthogonal regression is the ratio-one case.
- *Instruments.* A variable $Z$ correlated with $X$ and independent of $U$ and
  $\varepsilon$ gives $\beta_1 = \operatorname{Cov}(Z, Y)/\operatorname{Cov}(Z, W)$.
- *Simulation-extrapolation.* Cook and Stefanski (1994)
  add extra noise of known size at several levels, watch the estimate
  attenuate further, and extrapolate the trend back to zero noise.

## Open problems at a finer grain

**Universality beyond sub-Gaussian designs.** Exact risk formulas are proved
for Gaussian or sub-Gaussian features, and
[Montanari and Saeed (2022)](https://arxiv.org/abs/2202.08832) prove that the
training error and test error of empirical risk minimisation match those of a
Gaussian design with the same covariance under broad conditions. Which
feature distributions break this equivalence is open. Heavy-tailed features,
features on a low-dimensional manifold, and the strongly dependent features
of trained networks are each candidates, and the question is hard because the
proofs interpolate between the two designs and need moment control that such
features lack.

**Benign overfitting past linear models.** Tsigler and Bartlett
([2023](https://arxiv.org/abs/2009.14286)) extend the effective-rank
characterisation to ridge regression, including negative ridge penalties.
The analogous sharp characterisation for a trained two-layer network is open.
The difficulty is that the features themselves move during training, so the
covariance $\Sigma$ in the theorem is no longer fixed.

**What trained transformers compute in context.** Garg and colleagues
([2022](https://arxiv.org/abs/2208.01066)) train transformers on prompts of
$(x_i, y_i)$ pairs from random linear models and find that they match
least squares on a fresh query. Akyürek and colleagues
([2022](https://arxiv.org/abs/2211.15661)) and Bai and colleagues
([2023](https://arxiv.org/abs/2306.04637)) show constructions that implement
gradient descent, ridge, and algorithm selection. Whether a network trained by
gradient descent converges to one of these constructions, and at what sample
complexity, is open beyond one-layer linear attention.

**Honest uncertainty for extrapolated fits.** Besiroglu and colleagues (2024)
refit one of Hoffmann and colleagues' scaling-law estimates from data extracted
from the original paper. They report that the published confidence intervals
would require over 600,000 experiments, while the original work likely ran
fewer than 500. The general problem, valid inference for a nonlinear
regression fitted on a few dozen expensive runs and extrapolated by orders of
magnitude, has no accepted solution. It is hard because the extrapolation
error is dominated by the choice of functional form, which no within-range
residual can reveal.

## The machine learning bridge, worked through

**One layer of linear attention is one step of gradient descent on least
squares.** Take a prompt of tokens $z_i = (x_i, y_i) \in \mathbb{R}^{d+1}$ for
$i \le n$ and a query token $z_q = (x_q, 0)$. Linear self-attention, without the
softmax, outputs at the query

$$\frac1n\sum_{i=1}^n(W_Vz_i)\,(W_Kz_i)^\top(W_Qz_q).$$

Choose $W_K$ and $W_Q$ to extract the $x$ part, so $W_Kz_i = x_i$ and
$W_Qz_q = x_q$, and choose $W_V$ so that $W_Vz_i = (0, \eta y_i)$. The last
coordinate of the output is $\frac\eta n\sum_iy_ix_i^\top x_q$. Gradient descent on
$\frac1{2n}\sum_i(y_i - w^\top x_i)^2$ from $w = 0$ takes one step to
$w_1 = \frac\eta n\sum_iy_ix_i$, whose prediction at $x_q$ is the same number. This
is the construction of von Oswald and colleagues (2023). Stacking layers adds
steps, and learning $W_K$ and $W_Q$ adds a preconditioner.

**A scaling law is a regression, and the functional form is the model.**
Suppose the loss follows $L(N) = 1.8 + 300N^{-0.3}$ exactly, and you have five
noiseless runs with $N$ from $10^7$ to $10^9$. Fit the usual straight line to
$\log L$ against $\log N$. The fit has $R^2 \approx 0.986$ and slope
$-0.121$, far from the true exponent 0.3, because the constant 1.8 bends the
curve on log-log axes. The residuals run $+0.028, -0.015, -0.028, -0.013, +0.028$,
the same U-shape the school tier's residual plot warned about. Extrapolated to
$N = 10^{11}$, the fitted power law predicts a loss of 1.34, below the
irreducible 1.8, while the truth is 1.95. Every regression diagnostic in this
chapter would have flagged the fit, and a high $R^2$ would have hidden it.

## Further reading

- [Hastie, Montanari, Rosset, and Tibshirani, "Surprises in high-dimensional ridgeless least squares interpolation" (2022)](https://arxiv.org/abs/1903.08560).
  The general risk curves, of which the isotropic calculation here is the
  simplest case.
- [Bartlett, Long, Lugosi, and Tsigler, "Benign overfitting in linear regression" (2020)](https://arxiv.org/abs/1906.11300).
  The effective-rank theorem and the matching lower bounds.
- [Ali, Kolter, and Tibshirani, "A continuous-time view of early stopping for least squares" (2019)](https://arxiv.org/abs/1810.10082).
  The exact comparison of gradient flow and ridge, and a model of how to
  analyse an algorithm's implicit bias.
- [von Oswald and colleagues, "Transformers learn in-context by gradient descent" (2023)](https://arxiv.org/abs/2212.07677).
  The construction in the last section, with experiments on trained models.
- [Besiroglu, Erdil, Barnett, and You, "Chinchilla scaling: a replication attempt" (2024)](https://arxiv.org/abs/2404.10102).
  A worked case of regression diagnostics applied to a published scaling law.
- [Reiersøl, "Identifiability of a linear relation between variables which are subject to error" (1950)](https://doi.org/10.2307/1907835).
  The identification theorem behind every errors-in-variables estimator that
  uses more than second moments.
