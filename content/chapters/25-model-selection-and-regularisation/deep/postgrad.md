---
tier: postgrad
minutes: 32
sources:
  - title: "Hastie, Tibshirani, and Wainwright, Statistical Learning with Sparsity, chapters 2 and 11"
    url: "https://hastie.su.domains/StatLearnSparsity/"
  - title: "Bickel, Ritov, and Tsybakov, Simultaneous analysis of Lasso and Dantzig selector (2009)"
    url: "https://arxiv.org/abs/0801.1095"
  - title: "Hastie, Montanari, Rosset, and Tibshirani, Surprises in high-dimensional ridgeless least squares interpolation (2022)"
    url: "https://arxiv.org/abs/1903.08560"
  - title: "Dalalyan, Hebiri, and Lederer, On the prediction performance of the lasso (2017)"
    url: "https://arxiv.org/abs/1402.1700"
  - title: "Watanabe, A widely applicable Bayesian information criterion (2013)"
    url: "https://arxiv.org/abs/1208.6338"
  - title: "Wasserman, CMU 36-705 Intermediate Statistics lecture notes"
    url: "https://www.stat.cmu.edu/~larry/=stat705/"
---

The core tier stated each result with its conditions and the one step that
carries it. This page supplies the steps it called standard. You get the
AIC bias computed as a trace, with an example where the trace is not $k$;
the Laplace expansion behind BIC with every term kept, and a model where it
fails; a complete proof, in the simplest possible case, that consistency
costs worst-case risk; the Hoerl-Kennard theorem that some ridge penalty
always beats least squares; the lasso oracle inequality with explicit
constants; and the exact finite-sample risk of the minimum-norm interpolator,
which produces double descent without any asymptotics.

## AIC's penalty is a trace, and it equals $k$ only when the model is right

Let $Y_1, \dots, Y_n$ be independent with density $g$, fitted by a model
$\{f(\cdot \mid \theta) : \theta \in \Theta \subseteq \mathbb{R}^k\}$ that
need not contain $g$. Let $\theta^\ast$ maximise
$\bar\ell(\theta) = \mathbb{E}_g \log f(Y \mid \theta)$, the parameter
closest to $g$ in Kullback-Leibler divergence, and define

$$J = -\mathbb{E}_g\left[\nabla^2 \log f(Y \mid \theta^\ast)\right], \qquad K = \mathbb{E}_g\left[\nabla\log f(Y \mid \theta^\ast)\,\nabla\log f(Y \mid \theta^\ast)^\top\right]$$

Under the usual regularity conditions, the maximum likelihood estimator
satisfies $\sqrt n(\hat\theta - \theta^\ast) \xrightarrow{d} N(0,
J^{-1}KJ^{-1})$, the sandwich covariance.

The target is $T = n\,\bar\ell(\hat\theta)$, the expected log-likelihood of a
fresh sample of size $n$ under the fitted density, with the expectation over
the fresh sample only. The in-sample quantity is $\hat\ell = \ell_n(\hat\theta)$.
Split their difference into three pieces:

$$\hat\ell - T = \underbrace{\left[\ell_n(\hat\theta) - \ell_n(\theta^\ast)\right]}_{A} + \underbrace{\left[\ell_n(\theta^\ast) - n\bar\ell(\theta^\ast)\right]}_{B} + \underbrace{\left[n\bar\ell(\theta^\ast) - n\bar\ell(\hat\theta)\right]}_{C}$$

$B$ is a centred sum and has expectation exactly zero. For $A$, expand
$\ell_n(\theta^\ast)$ around $\hat\theta$, where the gradient vanishes:
$A = \tfrac12 n(\hat\theta - \theta^\ast)^\top \hat J_n(\hat\theta -
\theta^\ast)$ with $\hat J_n \xrightarrow{p} J$. For $C$, expand $\bar\ell$
around $\theta^\ast$, where its gradient vanishes: $C = \tfrac12
n(\hat\theta - \theta^\ast)^\top J(\hat\theta - \theta^\ast) + o_p(1)$. With
$W = \sqrt n(\hat\theta - \theta^\ast)$, both $A$ and $C$ converge in
distribution to $\tfrac12 W^\top J W$, whose mean is
$\tfrac12\operatorname{tr}(J\,J^{-1}KJ^{-1}) = \tfrac12\operatorname{tr}(J^{-1}K)$.
So

$$\mathbb{E}[\hat\ell - T] \to \operatorname{tr}(J^{-1}K)$$

provided the quadratic forms are uniformly integrable, which is the
measure-theoretic condition that turns convergence in distribution into
convergence of means. Without it, the argument shows that the optimism has
a limiting distribution with mean $\operatorname{tr}(J^{-1}K)$, and says
nothing about the mean of the optimism itself.

When the model is correct, $g = f(\cdot \mid \theta^\ast)$, the information
identity gives $K = J$ and the trace is $k$. That recovers AIC. When it is
misspecified, the correct penalty is $2\operatorname{tr}(\hat J^{-1}\hat K)$,
**Takeuchi's information criterion**.

**A case where the trace is not $k$.** Fit the model $N(\mu, 1)$ to data
whose true variance is $\sigma^2$. The score is $y - \mu$, so $J = 1$ and
$K = \sigma^2$, and the trace is $\sigma^2$. The computation is exact here:
$\hat\mu = \bar Y$, $\mathbb{E}[\hat\ell] = c - \tfrac12(n-1)\sigma^2$ and
$\mathbb{E}[T] = c - \tfrac{n}{2}(\sigma^2 + \sigma^2/n)$, so
$\mathbb{E}[\hat\ell - T] = \sigma^2$ for every $n$. Overdispersed data,
$\sigma^2 = 3$, need a penalty three times AIC's, and AIC applied to such a
model admits spurious parameters far too readily.

**A case where $k$ is right but $n$ is small.** For the normal linear model
with $k - 1$ regression coefficients and $\sigma^2$ estimated by
$\text{RSS}/n$, the bias is available in closed form. The target is
$-2T = n\log(2\pi\hat\sigma^2) + [n\sigma^2 + \lVert X(\hat\beta -
\beta)\rVert^2]/\hat\sigma^2$, and $-2\hat\ell = n\log(2\pi\hat\sigma^2) + n$.
Since $n\hat\sigma^2/\sigma^2 \sim \chi^2_{n-k+1}$ independently of
$\hat\beta$, $\mathbb{E}[1/\hat\sigma^2] = n/(\sigma^2(n - k - 1))$ and
$\mathbb{E}\lVert X(\hat\beta - \beta)\rVert^2 = \sigma^2(k-1)$. Hence

$$\mathbb{E}[-2T] - \mathbb{E}[-2\hat\ell] = \frac{n(n + k - 1)}{n - k - 1} - n = \frac{2kn}{n - k - 1}$$

exactly, when the model contains the truth. This is **AICc**,
$-2\hat\ell + 2kn/(n - k - 1)$, and it tends to $2k$ as $n \to \infty$. With
$n = 20$ and $k = 4$ the exact penalty is $10.67$ against AIC's 8, and a
simulation of 100,000 datasets gives 10.67, with a Monte Carlo standard
error of 0.04.

## BIC's expansion, term by term, and a model where it breaks

Write $\ell_n(\theta)$ for the log-likelihood with maximiser $\hat\theta$,
$\hat J_n = -n^{-1}\nabla^2\ell_n(\hat\theta)$, and $\pi$ for a prior density
that is continuous and positive at $\theta_0$. Expand to second order around
$\hat\theta$:

$$\ell_n(\theta) = \ell_n(\hat\theta) - \tfrac{n}{2}(\theta - \hat\theta)^\top\hat J_n(\theta - \hat\theta) + R_n(\theta)$$

The integrand $e^{\ell_n(\theta)}\pi(\theta)$ concentrates in a
neighbourhood of $\hat\theta$ of width $n^{-1/2}$. Replacing $\pi(\theta)$
by $\pi(\hat\theta)$ there and integrating the Gaussian kernel,

$$\log p(y \mid M) = \ell_n(\hat\theta) + \log\pi(\hat\theta) + \frac{k}{2}\log(2\pi) - \frac{k}{2}\log n - \frac12\log\det\hat J_n + o_p(1)$$

The rigorous version needs the remainder to be negligible uniformly on the
shrinking neighbourhood and the posterior mass outside it to vanish, which
identifiability and a positive definite $J$ supply. Multiplying by $-2$ and
keeping only the terms that grow with $n$ gives BIC. Everything dropped is
$O_p(1)$: the prior at $\hat\theta$, the $2\pi$, and the curvature. So BIC
differences recover log Bayes factors only up to an $O_p(1)$ error, which is
enough for consistency, because the leading terms separate at rate $n$ or
$\log n$, but not enough to read a BIC difference as a posterior probability.

**An exact check.** Take $Y_i \sim N(\mu, 1)$ with prior $\mu \sim N(0,
\tau^2)$. The marginal likelihood is available in closed form, and

$$-2\log p(y) = n\log(2\pi) + \sum_i(y_i - \bar y)^2 + \log(1 + n\tau^2) + \frac{n\bar y^2}{1 + n\tau^2}$$

while BIC is $n\log(2\pi) + \sum_i(y_i - \bar y)^2 + \log n$. The difference
tends to $\log\tau^2 + \bar y^2/\tau^2$, an $O(1)$ quantity that depends on
the prior. With $\tau^2 = 1$ and $\bar y \to 0$ it vanishes, which is why
BIC is sometimes described as the Bayes factor under a unit-information
prior.

**Where it breaks.** The expansion needs $J$ positive definite at the truth.
In models with hidden structure, the set of parameters giving the true
distribution is a curve or a union of curves, and the Hessian is singular
there. The smallest example: $Y_i \sim N(ab, 1)$ with $(a, b)$ uniform on
$[-1, 1]^2$ and true $ab = 0$. The truth is the union of the two axes. When
$\bar y = 0$, the marginal likelihood divided by the maximised likelihood is

$$\frac14\int_{-1}^1\int_{-1}^1 e^{-n a^2 b^2/2}\,da\,db \sim \sqrt{\frac{\pi}{2}}\,\frac{\log n}{2\sqrt n}$$

By symmetry the ratio equals
$\int_0^1\!\int_0^1 e^{-na^2b^2/2}\,db\,da$. The inner integral is
$\sqrt{\pi/(2n)}\operatorname{erf}(a\sqrt{n/2})/a$, and
$\int_0^1 \operatorname{erf}(a\sqrt{n/2})/a\,da = \tfrac12\log n + O(1)$. The
penalty is therefore $\log n - 2\log\log n + O(1)$, not the $2\log n$ that
BIC assigns to a two-parameter model. Numerical integration confirms that
$\sqrt n\,I_n/\log n$ settles near 0.68 by $n = 10^6$ (the constant above
is 0.627, and the gap closes at rate $1/\log n$). Watanabe's theory replaces
$k/2$ by the real log canonical threshold $\lambda$, here $\tfrac12$, with a
multiplicity correction for the $\log\log n$ term. Mixture models, factor
analysis, and neural networks are all singular in this sense, so BIC
over-penalises them.

## The consistency-efficiency conflict in the smallest case

Yang's theorem is proved for regression over general model lists, but its
mechanism is visible with two models. Let $X_1, \dots, X_n \sim N(\mu, 1)$,
let $M_0$ say $\mu = 0$ and $M_1$ leave $\mu$ free, and consider every
penalised-likelihood rule. The log-likelihood gain from $M_1$ is $n\bar
X^2/2$, so a rule with penalty difference $c_n/2$ selects $M_1$ when $n\bar
X^2 > c_n$. AIC has $c_n = 2$ and BIC has $c_n = \log n$. The estimator
after selection is $\tilde\mu = \bar X\,\mathbf{1}\{n\bar X^2 > c_n\}$.

**Consistency needs $c_n \to \infty$ and $c_n/n \to 0$.** Under $\mu = 0$,
$n\bar X^2 \sim \chi^2_1$, so the probability of wrongly choosing $M_1$ is
$P(\chi^2_1 > c_n)$, which tends to zero if and only if $c_n \to \infty$.
For AIC it is $0.157$ forever. Under $\mu \ne 0$, $\sqrt n\bar X = Z +
\sqrt n\mu$ with $Z \sim N(0,1)$, and wrongly choosing $M_0$ has probability
$P(\lvert Z + \sqrt n\mu\rvert \le \sqrt{c_n}) \to 0$ if $c_n/n \to 0$.

**Consistency costs worst-case risk.** Parametrise $\mu = h/\sqrt n$. On the
event that $M_1$ is chosen, $n(\tilde\mu - \mu)^2 = Z^2$; otherwise it is
$h^2$. So the scaled risk is

$$R_n(h) = n\,\mathbb{E}(\tilde\mu - \mu)^2 = \mathbb{E}\left[Z^2\,\mathbf{1}\{\lvert Z + h\rvert > \sqrt{c_n}\}\right] + h^2\,P(\lvert Z + h\rvert \le \sqrt{c_n})$$

Put $h = \sqrt{c_n}$. The second term is at least $c_n\,P(-2\sqrt{c_n} \le Z
\le 0)$, which tends to $c_n/2$ when $c_n \to \infty$. Hence

$$\sup_\mu n\,\mathbb{E}(\tilde\mu - \mu)^2 \ge \frac{c_n}{2}(1 - o(1)) \to \infty$$

while $\bar X$ alone has $n\,\mathbb{E}(\bar X - \mu)^2 = 1$ for every $\mu$.
A consistent rule has worst-case risk larger than the unrestricted estimator
by a factor that grows without bound, at the parameter values of order
$\sqrt{\log n / n}$ that it keeps rounding to zero. AIC's fixed $c_n = 2$
keeps the worst case bounded: numerically, $\sup_h R_n(h) \approx 1.65$,
attained near $h = 1.9$. For BIC it is about $2.8$ at $n = 100$ and $5.2$ at
$n = 10^4$. You cannot have both bounded worst-case inflation, which needs
$c_n$ bounded, and consistency, which needs $c_n \to \infty$. This is the
Hodges phenomenon of [What makes an estimator good](/book/13-what-makes-an-estimator-good)
in model-selection dress.

## Some ridge penalty always beats least squares

**Theorem (Hoerl and Kennard, 1970).** In the linear model $y = X\beta +
\varepsilon$ with $X$ of full column rank and $\operatorname{Var}(\varepsilon)
= \sigma^2 I$, there is a $\lambda > 0$ with
$\mathbb{E}\lVert\hat\beta_\lambda - \beta\rVert^2 <
\mathbb{E}\lVert\hat\beta_0 - \beta\rVert^2$, for every $\beta$.

*Proof.* With $X = UDV^\top$ and $\alpha = V^\top\beta$, the undergraduate
deep dive showed the risk is $\sum_j f_j(\lambda)$ with
$f_j(\lambda) = (\lambda^2\alpha_j^2 + \sigma^2 d_j^2)/(d_j^2 + \lambda)^2$.
Compare one term with its value at zero. The inequality $f_j(\lambda) <
\sigma^2/d_j^2$ is equivalent, after clearing denominators, to

$$d_j^2\lambda^2\alpha_j^2 < 2\sigma^2 d_j^2\lambda + \sigma^2\lambda^2 \iff \lambda(d_j^2\alpha_j^2 - \sigma^2) < 2\sigma^2 d_j^2$$

This holds for every $\lambda > 0$ when $d_j^2\alpha_j^2 \le \sigma^2$, and
for $\lambda < 2\sigma^2 d_j^2/(d_j^2\alpha_j^2 - \sigma^2)$ otherwise. That
bound exceeds $2\sigma^2/\alpha_j^2$. So every term improves, and the total
strictly improves, whenever $0 < \lambda < 2\sigma^2/\max_j\alpha_j^2$. $\square$

This range is twice the sufficient bound $\sigma^2/\max_j\alpha_j^2$ that
Hoerl and Kennard stated.

The derivative confirms the picture: $\frac{d}{d\lambda}\sum_j
f_j(\lambda)\big\rvert_{\lambda=0} = -2\sigma^2\sum_j d_j^{-4} < 0$, so the
risk is falling as it leaves least squares, steepest along the weakest
singular directions. The good range depends on $\alpha$, which is unknown,
so the theorem does not give an estimator that dominates least squares,
and a data-chosen $\lambda$ carries no such guarantee. The estimator that genuinely dominates, for $p \ge 3$, is of James-Stein type,
and its link to ridge is the Bayesian reading from the core tier: under
$\beta \sim N(0, \tau^2 I)$ the risk-minimising $\lambda$ is
$\sigma^2/\tau^2$, and estimating $\tau^2$ from the data is empirical Bayes,
which [The Bayesian account](/book/17-the-bayesian-account) develops.

## The lasso oracle inequality, line by line

Use the scaling $\hat\beta \in \operatorname*{arg\,min}_\beta
\frac{1}{2n}\lVert y - X\beta\rVert^2 + \lambda\lVert\beta\rVert_1$, which
matches the core tier's objective with its $\lambda$ equal to $2n$ times
this one. Assume $y = X\beta^\star + \varepsilon$ with
$\varepsilon \sim N(0, \sigma^2 I)$, columns normalised so that
$\lVert X_j\rVert^2 = n$, and $\beta^\star$ supported on $S$ with
$\lvert S\rvert = s$. Write $\Delta = \hat\beta - \beta^\star$.

**Step 1, the basic inequality.** Since $\hat\beta$ beats $\beta^\star$ in
the objective, substituting $y = X\beta^\star + \varepsilon$ and expanding
the squares gives

$$\frac{1}{2n}\lVert X\Delta\rVert^2 \le \frac1n\varepsilon^\top X\Delta + \lambda\left(\lVert\beta^\star\rVert_1 - \lVert\hat\beta\rVert_1\right)$$

**Step 2, control the noise.** Hölder's inequality gives
$\lvert\varepsilon^\top X\Delta\rvert/n \le \lVert X^\top\varepsilon/n\rVert_\infty
\lVert\Delta\rVert_1$. Each coordinate $X_j^\top\varepsilon/n$ is
$N(0, \sigma^2/n)$, so a union bound gives
$P(\lVert X^\top\varepsilon/n\rVert_\infty > t) \le 2p\,e^{-nt^2/(2\sigma^2)}$.
Choose $t = \sigma\sqrt{2\log(2p/\delta)/n}$ and $\lambda = 2t$. On an event
of probability at least $1 - \delta$, the noise term is at most
$\tfrac{\lambda}{2}\lVert\Delta\rVert_1$.

**Step 3, the cone.** Since $\beta^\star_{S^c} = 0$, the triangle inequality
gives $\lVert\beta^\star\rVert_1 - \lVert\hat\beta\rVert_1 \le
\lVert\Delta_S\rVert_1 - \lVert\Delta_{S^c}\rVert_1$. Putting steps 1 and 2
together,

$$\frac{1}{2n}\lVert X\Delta\rVert^2 \le \frac{3\lambda}{2}\lVert\Delta_S\rVert_1 - \frac{\lambda}{2}\lVert\Delta_{S^c}\rVert_1$$

The left side is nonnegative, so $\lVert\Delta_{S^c}\rVert_1 \le
3\lVert\Delta_S\rVert_1$: the error lies in the cone on which the restricted
eigenvalue condition is imposed.

**Step 4, use the condition.** Suppose $\lVert X\delta\rVert^2/n \ge
\kappa\lVert\delta\rVert^2$ on that cone, as in the core tier. With $u =
\lVert X\Delta\rVert/\sqrt n$,

$$\frac{u^2}{2} \le \frac{3\lambda}{2}\lVert\Delta_S\rVert_1 \le \frac{3\lambda}{2}\sqrt s\,\lVert\Delta\rVert_2 \le \frac{3\lambda}{2}\sqrt{\frac{s}{\kappa}}\,u$$

so $u \le 3\lambda\sqrt{s/\kappa}$. With probability at least $1 - \delta$,

$$\frac1n\lVert X(\hat\beta - \beta^\star)\rVert^2 \le \frac{9\lambda^2 s}{\kappa} = \frac{72\,\sigma^2}{\kappa}\cdot\frac{s\log(2p/\delta)}{n}, \qquad \lVert\hat\beta - \beta^\star\rVert_1 \le \frac{12\lambda s}{\kappa}$$

The second bound follows from $\lVert\Delta\rVert_1 \le 4\lVert\Delta_S\rVert_1
\le 4\sqrt s\lVert\Delta\rVert_2$ and step 4 again. That is the core tier's
$s\log p/n$ rate, with every constant visible.

**Without the condition.** Skip steps 3 and 4. Using $\lVert\Delta\rVert_1 \le \lVert\hat\beta\rVert_1 +
\lVert\beta^\star\rVert_1$ in steps 1 and 2 gives $\frac{1}{2n}\lVert
X\Delta\rVert^2 \le \frac{3\lambda}{2}\lVert\beta^\star\rVert_1$, the **slow
rate** $\lVert X\Delta\rVert^2/n \lesssim \sigma\lVert\beta^\star\rVert_1
\sqrt{\log p/n}$, which holds for any design at all.

**A design that breaks the condition.** Duplicate a column, $X_2 = X_1$,
and let $S = \{1\}$. The vector $\delta = (1, -1, 0, \dots, 0)$ has
$\lVert\delta_{S^c}\rVert_1 = 1 \le 3 = 3\lVert\delta_S\rVert_1$, so it lies
in the cone, and $X\delta = 0$, so $\kappa = 0$ and step 4 has nothing to
work with. The $\ell_1$ guarantee fails outright. If $\beta^\star = (b, 0,
\dots, 0)$, every split $(tb, (1-t)b, 0, \dots, 0)$ with $t \in [0, 1]$ has
the same fit and the same penalty, so the lasso cannot prefer $\beta^\star$,
and an $\ell_1$ error of order $\lvert b\rvert$ survives any amount of data.
Prediction is another matter. Since $\lvert\beta_1\rvert + \lvert\beta_2\rvert
\ge \lvert\beta_1 + \beta_2\rvert$, with equality when the signs agree, the
lasso on this design has the same fitted values as the lasso with the
duplicate removed, so its prediction error still attains the fast rate. The
restricted eigenvalue condition is sufficient for the fast rate, not
necessary. Dalalyan, Hebiri, and Lederer show that designs on which no
$\lambda$ gives the fast rate do exist, and that they have moderate rather
than extreme correlations.

## The exact risk of the minimum-norm interpolator

The research tier names double descent. In the isotropic Gaussian model it
has an exact finite-sample formula. Let the rows of $X
\in \mathbb{R}^{n \times p}$ be independent $N(0, I_p)$, $y = X\beta +
\varepsilon$ with $\varepsilon \sim N(0, \sigma^2 I_n)$ independent of $X$,
and $\hat\beta = X^+ y$, the least-squares solution when $p < n$ and the
minimum-norm interpolator when $p > n$. For an isotropic test point the
excess prediction risk is $\mathbb{E}\lVert\hat\beta - \beta\rVert^2$.

**Case $p < n - 1$.** $\hat\beta - \beta = (X^\top X)^{-1}X^\top\varepsilon$,
so the risk is $\sigma^2\,\mathbb{E}\operatorname{tr}(X^\top X)^{-1}$. The
matrix $X^\top X$ is Wishart with $n$ degrees of freedom, and the mean of an
inverse Wishart is $I_p/(n - p - 1)$. So the risk is $\sigma^2 p/(n - p - 1)$.

**Case $p > n + 1$.** Here $X^+ = X^\top(XX^\top)^{-1}$ and
$\hat\beta = P\beta + X^\top(XX^\top)^{-1}\varepsilon$, where $P = X^+X$ is
the orthogonal projection onto the row space of $X$. The error splits into
a bias $-(I - P)\beta$ and a variance part, which are uncorrelated since
$\varepsilon$ has mean zero. The row space is an $n$-dimensional subspace
whose distribution is invariant under rotations, so $\mathbb{E}P = (n/p)I$ and
$\mathbb{E}\lVert(I - P)\beta\rVert^2 = \lVert\beta\rVert^2(1 - n/p)$. The
variance is $\sigma^2\,\mathbb{E}\operatorname{tr}(XX^\top)^{-1} = \sigma^2
n/(p - n - 1)$, by the same Wishart fact with the roles of $n$ and $p$
swapped. So

$$\mathbb{E}\lVert\hat\beta - \beta\rVert^2 = \begin{cases} \dfrac{\sigma^2 p}{n - p - 1}, & p < n - 1 \\[2ex] \lVert\beta\rVert^2\left(1 - \dfrac{n}{p}\right) + \dfrac{\sigma^2 n}{p - n - 1}, & p > n + 1 \end{cases}$$

Both branches blow up as $p$ approaches $n$, where $X$ becomes square and its
smallest singular value approaches zero. Past the peak, the variance falls
because the minimum-norm solution spreads the noise over more directions,
and the bias rises because the projection captures a shrinking fraction of
$\beta$. With $n = 50$, $\lVert\beta\rVert = \sigma = 1$, the formula gives
$1.04$ at $p = 25$, $4.44$ at $p = 40$, $1.52$ at $p = 100$, and $1.09$ at
$p = 200$, and simulations of 4000 designs each agree to within one per cent.
As $p/n \to \gamma$, the risk tends to $\sigma^2\gamma/(1 - \gamma)$ below
the threshold and $\lVert\beta\rVert^2(1 - 1/\gamma) + \sigma^2/(\gamma - 1)$
above it, the limits Hastie, Montanari, Rosset, and Tibshirani derive for
general covariance.

When $\sigma^2 \ge \lVert\beta\rVert^2$, the second descent never goes
below $\lVert\beta\rVert^2$, the risk of predicting zero. Isotropy is what prevents
benign overfitting: every direction carries the same variance, so the noise
absorbed by the interpolator has nowhere harmless to go. The research tier
takes up the anisotropic spectra for which the second descent does reach the
optimal risk.

## Further reading

- Hastie, Tibshirani, and Wainwright,
  [*Statistical Learning with Sparsity*](https://hastie.su.domains/StatLearnSparsity/),
  chapter 11. The basic-inequality proofs for the lasso in prediction,
  $\ell_2$, and support recovery, with the compatibility and restricted
  eigenvalue conditions compared.
- Bickel, Ritov, and Tsybakov,
  [Simultaneous analysis of Lasso and Dantzig selector](https://arxiv.org/abs/0801.1095)
  (2009). The paper that introduced the restricted eigenvalue condition and
  proved the oracle inequalities above.
- Dalalyan, Hebiri, and Lederer,
  [On the prediction performance of the lasso](https://arxiv.org/abs/1402.1700)
  (2017). When the fast rate survives without the restricted eigenvalue
  condition, and a design on which no tuning achieves it.
- Hastie, Montanari, Rosset, and Tibshirani,
  [Surprises in high-dimensional ridgeless least squares interpolation](https://arxiv.org/abs/1903.08560)
  (2022). The proportional-asymptotic risk of ridge and ridgeless regression
  for general covariance, including the limits quoted in the last section.
- Watanabe,
  [A widely applicable Bayesian information criterion](https://arxiv.org/abs/1208.6338)
  (2013). The replacement for BIC in singular models, and the real log
  canonical threshold that replaces $k/2$.
- Wasserman,
  [36-705 Intermediate Statistics](https://www.stat.cmu.edu/~larry/=stat705/)
  lecture notes. Model selection, the sandwich covariance under
  misspecification, and the Hodges estimator, at the level of this page.
