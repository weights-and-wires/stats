---
tier: research
minutes: 20
sources:
  - title: "Belkin, Hsu, and Xu (2020), Two models of double descent for weak features"
    url: "https://arxiv.org/abs/1903.07571"
  - title: "Hastie, Montanari, Rosset, and Tibshirani (2022), Surprises in high-dimensional ridgeless least squares interpolation"
    url: "https://arxiv.org/abs/1903.08560"
  - title: "Bartlett, Long, Lugosi, and Tsigler (2020), Benign overfitting in linear regression"
    url: "https://arxiv.org/abs/1906.11300"
  - title: "Cattaneo, Jansson, and Newey (2018), Inference in linear regression models with many covariates and heteroskedasticity"
    url: "https://arxiv.org/abs/1507.02493"
  - title: "Kline, Saggio, and Sølvsten (2020), Leave-out estimation of variance components"
    url: "https://arxiv.org/abs/1806.01494"
  - title: "von Oswald and colleagues (2023), Transformers learn in-context by gradient descent"
    url: "https://arxiv.org/abs/2212.07677"
  - title: "Akyürek and colleagues (2023), What learning algorithm is in-context learning? Investigations with linear models"
    url: "https://arxiv.org/abs/2211.15661"
  - title: "Hewitt and Liang (2019), Designing and interpreting probes with control tasks"
    url: "https://arxiv.org/abs/1909.03368"
  - title: "Hu and Lu (2022), Universality laws for high-dimensional learning with random features"
    url: "https://arxiv.org/abs/2009.07669"
  - title: "Ba and colleagues (2022), High-dimensional asymptotics of feature learning: how one gradient step improves the representation"
    url: "https://arxiv.org/abs/2205.01445"
---

The core tier pointed at the frontier: least squares once $p$ is comparable
to $n$, inference on penalised coefficients, and the linear model hiding
inside neural networks. This page works through the techniques underneath.
It derives the exact ridgeless risk in the isotropic Gaussian case, which is
the template for every proportional-asymptotics result, and proves why
minimum-norm interpolation is the object gradient descent selects. It gives
an exact account of why heteroskedasticity-robust standard errors break when
leverages stay large, with the repair and the lemma that makes the repair
well defined. It then does two machine-learning bridges on paper: a linear
attention layer as one gradient step on least squares, and what a
high-dimensional probe can and cannot show. It ends with a map of the
literature and open problems stated precisely.

## The ridgeless risk, derived exactly

Take rows $\mathbf x_i \sim N(\mathbf 0, I_p)$ independently, a fixed
$\boldsymbol\beta$ with $\lVert\boldsymbol\beta\rVert = r$, and
$\mathbf y = X\boldsymbol\beta + \boldsymbol\varepsilon$ with
$\boldsymbol\varepsilon \sim N(\mathbf 0, \sigma^2 I_n)$. Let
$\hat{\boldsymbol\beta} = X^{+}\mathbf y$, the minimum-norm least-squares
solution. For a fresh isotropic $\mathbf x$, the excess prediction risk is
$\mathbb{E}\lVert\hat{\boldsymbol\beta} - \boldsymbol\beta\rVert^2$. Two facts
do all the work.

1. **Inverse-Wishart mean.** If $W$ is $k \times k$ Wishart with identity
   scale and $m > k + 1$ degrees of freedom, $\mathbb{E}[W^{-1}] = I_k/(m - k - 1)$.
2. **Rotation invariance.** $XO$ has the same law as $X$ for every
   orthogonal $O$, so the row space of $X$ is a uniformly distributed
   $\min(n,p)$-dimensional subspace.

**Underparameterised, $p < n - 1$.** Here $\hat{\boldsymbol\beta} - \boldsymbol\beta = (X^\top X)^{-1}X^\top\boldsymbol\varepsilon$,
and conditioning on $X$ gives
$\mathbb{E}\lVert\hat{\boldsymbol\beta} - \boldsymbol\beta\rVert^2 = \sigma^2\,\mathbb{E}\operatorname{tr}(X^\top X)^{-1}$.
By fact 1 with $k = p$ and $m = n$, the risk is $\sigma^2 p/(n - p - 1)$.

**Overparameterised, $p > n + 1$.** Here $X^{+} = X^\top(XX^\top)^{-1}$ and
$P = X^{+}X$ is the orthogonal projection onto the row space. So

$$\hat{\boldsymbol\beta} - \boldsymbol\beta = -(I - P)\boldsymbol\beta + X^\top(XX^\top)^{-1}\boldsymbol\varepsilon$$

and the cross term has mean zero. By fact 2,
$\mathbb{E}[P] = (n/p)I_p$, so the bias is
$\mathbb{E}\lVert(I-P)\boldsymbol\beta\rVert^2 = r^2(1 - n/p)$. The variance is
$\sigma^2\,\mathbb{E}\operatorname{tr}(XX^\top)^{-1}$, and $XX^\top$ is
$n \times n$ Wishart with $p$ degrees of freedom, so fact 1 gives
$\sigma^2 n/(p - n - 1)$. Altogether,

$$\mathbb{E}\lVert\hat{\boldsymbol\beta} - \boldsymbol\beta\rVert^2 = \begin{cases} \dfrac{\sigma^2 p}{n - p - 1}, & p < n - 1, \\[2ex] r^2\left(1 - \dfrac{n}{p}\right) + \dfrac{\sigma^2 n}{p - n - 1}, & p > n + 1. \end{cases}$$

These are exact at finite $n$, as in Belkin, Hsu, and Xu. With $n = 100$,
$r = \sigma = 1$, and 2000 simulated designs, the formula and simulation
agree to within one per cent at $p = 50$, $200$, and $400$: $1.020$ against
$1.025$, $1.510$ against $1.513$, and $1.084$ against $1.084$. At $p = 90$
the formula gives $10.0$ and the simulation $9.8$. With $\gamma = p/n$ fixed,
the limits are $\sigma^2\gamma/(1-\gamma)$ below the threshold and
$r^2(1 - 1/\gamma) + \sigma^2/(\gamma - 1)$ above it. Both diverge at
$\gamma = 1$, because the smallest eigenvalue of the sample covariance tends
to zero there, which is the Marchenko-Pastur edge.

**The second descent, located.** For $\gamma > 1$, setting the derivative to
zero gives $\gamma^* = r/(r - \sigma)$ when the signal-to-noise ratio
$r/\sigma$ exceeds 1. At that point the risk is $2r\sigma - \sigma^2$. That is
below the null risk $r^2$, since the difference is $(r - \sigma)^2$, but it
never reaches zero. Isotropic interpolation is tempered, not benign.

**What changes with a general covariance.** With $\operatorname{Cov}(\mathbf x) = \Sigma$,
rotation invariance is lost, and the proofs replace facts 1 and 2 by
deterministic equivalents for the resolvent $(\hat\Sigma - zI)^{-1}$, where
$\hat\Sigma = X^\top X/n$. Hastie and colleagues carry this out for general
spectra. Bartlett and colleagues isolate the condition for the excess risk to
vanish. With eigenvalues $\lambda_1 \ge \lambda_2 \ge \dots$, define

$$r_k(\Sigma) = \frac{\sum_{i > k}\lambda_i}{\lambda_{k+1}}, \qquad R_k(\Sigma) = \frac{\big(\sum_{i > k}\lambda_i\big)^2}{\sum_{i > k}\lambda_i^2}$$

and let $k^*$ be the first $k$ with $r_k(\Sigma) \ge bn$ for a constant $b$.
Overfitting is benign when $r_0(\Sigma) = o(n)$, $k^*/n \to 0$, and
$n/R_{k^*}(\Sigma) \to 0$. The signal must live in a few large directions,
and the tail must have many small, roughly equal directions to absorb the
noise. The isotropic case with $p$ proportional to $n$ fails the first and
third conditions, since $r_0 = p$ and $R_0 = p$, which is why its risk stays
bounded away from zero, at best $2r\sigma - \sigma^2$.

## Why minimum norm: the implicit bias of gradient descent, proved

Nobody computes $X^{+}\mathbf y$ in a network. The reason the minimum-norm
solution is the right object is that gradient descent finds it.

**Claim.** Let $p \ge n$ with $XX^\top$ invertible. Run gradient descent on
$L(\mathbf w) = \tfrac{1}{2n}\lVert\mathbf y - X\mathbf w\rVert^2$ from
$\mathbf w_0 = \mathbf 0$ with step size $\eta < 2n/\lambda_{\max}(XX^\top)$.
Then $\mathbf w_t \to X^{+}\mathbf y$.

*Proof.* Each step adds $\eta X^\top(\mathbf y - X\mathbf w_t)/n$, a vector in
the row space of $X$. So every iterate lies in that row space. The residual
obeys $\mathbf r_{t+1} = (I - \eta XX^\top/n)\mathbf r_t$, a contraction under
the step-size condition, so $X\mathbf w_t \to \mathbf y$. Every interpolant
has the form $X^{+}\mathbf y + \mathbf u$ with $\mathbf u \in \operatorname{null}(X)$,
and the row space meets that affine set only at $\mathbf u = \mathbf 0$. The
limit is the interpolant with
$\lVert X^{+}\mathbf y + \mathbf u\rVert^2 = \lVert X^{+}\mathbf y\rVert^2 + \lVert\mathbf u\rVert^2$
smallest. $\square$

Started from $\mathbf w_0 \ne \mathbf 0$, the same argument gives the
interpolant closest to $\mathbf w_0$. That is the bridge to networks. In the
lazy or neural tangent kernel regime of [Jacot and colleagues](https://arxiv.org/abs/1806.07572),
a wide network satisfies
$f(\mathbf x; \boldsymbol\theta) \approx f(\mathbf x; \boldsymbol\theta_0) + \nabla_{\boldsymbol\theta}f(\mathbf x; \boldsymbol\theta_0)^\top(\boldsymbol\theta - \boldsymbol\theta_0)$
throughout training. Training on squared loss is then gradient descent on a
linear model whose design matrix has rows
$\nabla_{\boldsymbol\theta}f(\mathbf x_i; \boldsymbol\theta_0)^\top$, and it
converges to the minimum-distance interpolant in those features. The risk
formulas above become statements about networks in that regime, with $\Sigma$
the covariance of the tangent features.

## Inference with many covariates: leverage is the obstacle

Fix the design and let $\operatorname{Var}(\varepsilon_i) = \sigma_i^2$. For a
coefficient $\hat\beta_j = \mathbf a^\top\mathbf y$, where $\mathbf a^\top$ is
row $j$ of $(X^\top X)^{-1}X^\top$, the variance is
$\sum_i a_i^2\sigma_i^2$. Every sandwich estimator plugs in some estimate
of $\sigma_i^2$ built from the residuals $\mathbf e = M\mathbf y$, where
$M = I - H$. The exact bias follows from $\mathbf e = M\boldsymbol\varepsilon$:

$$\mathbb{E}[e_i^2] = \sum_{l} M_{il}^2\sigma_l^2 = (1 - h_{ii})^2\sigma_i^2 + \sum_{l \ne i} M_{il}^2\sigma_l^2$$

Under homoskedasticity this is $\sigma^2(1 - h_{ii})$, because
$\sum_l M_{il}^2 = M_{ii}$. HC2 divides by $1 - h_{ii}$ and is then exactly
unbiased. When $p/n \to c > 0$, the average leverage is $p/n$, which does not
vanish. The terms $M_{il}^2\sigma_l^2$ then mix other observations' variances
into $e_i^2$, and no rescaling of $e_i^2$ alone removes them.
Cattaneo, Jansson, and Newey show that the Eicker-White estimator is
inconsistent in that regime, and the leverage corrections above do not
rescue it in general.

**The repair is a linear system.** Stack the display above for all $i$:
$\mathbb{E}[\mathbf e \odot \mathbf e] = (M \odot M)\boldsymbol\sigma^2$,
where $\odot$ is the entrywise product. If $M \odot M$ is invertible, then
$\hat{\boldsymbol\sigma}^2 = (M \odot M)^{-1}(\mathbf e \odot \mathbf e)$ is
exactly unbiased for $\boldsymbol\sigma^2$, and so is the plug-in variance
$\sum_i a_i^2\hat\sigma_i^2$. This is the Cattaneo-Jansson-Newey estimator.
Unbiasedness has a price. Individual $\hat\sigma_i^2$ are often negative,
about half of them in the simulation below, and the plug-in variance can be
negative in principle, though it never was in the 4000 draws there.
Implementations truncate it at a small positive value, which is one reason
the studentised statistic in open problem 3 below is delicate.

**Lemma.** If $\max_i h_{ii} < 1/2$, then $M \odot M$ is strictly diagonally
dominant, hence invertible.

*Proof.* The diagonal entry is $(1 - h_{ii})^2$. The off-diagonal row sum is
$\sum_{l \ne i}M_{il}^2 = M_{ii} - M_{ii}^2 = h_{ii}(1 - h_{ii})$, using
$M^2 = M$. Dominance needs $(1 - h_{ii})^2 > h_{ii}(1 - h_{ii})$, that is,
$h_{ii} < 1/2$. $\square$

In a simulation with $n = 200$ and $p = 60$ columns, an intercept and 59
Gaussian covariates, and error standard deviation
$\exp(0.8x_{i1})$, the largest leverage is $0.44$. Over 4000 draws on the
fixed design, nominal 95% intervals for $\beta_1$ cover at rates $0.860$
for HC0, $0.927$ for HC2, $0.971$ for HC3, and $0.951$ for the
linear-system estimator. HC3 overcorrects and HC0 undercorrects. HC0's
shortfall reflects the average leverage $p/n$, so it does not shrink as $n$
grows with $p/n$ fixed.

The leave-out estimator of [Kline, Saggio, and Sølvsten](https://arxiv.org/abs/1806.01494)
uses $\hat\sigma_i^2 = y_i(y_i - \mathbf x_i^\top\hat{\boldsymbol\beta}_{-i})$,
which is unbiased whenever each leave-one-out fit exists, that is, whenever
every $h_{ii} < 1$. At $h_{ii} = 1$, $e_i$ is identically zero and
$\sigma_i^2$ cannot be estimated from the data at all. That is a hard limit,
not a gap in technique.

## The linear model inside transformers and probes

**One linear attention layer is one gradient step.** Give a transformer a
prompt of pairs $(\mathbf x_i, y_i)$, $i = 1, \dots, n$, and a query
$\mathbf x_q$. A linear self-attention layer without softmax outputs, at the
query position,

$$\frac1n\sum_{i=1}^n (W_V\mathbf z_i)(W_K\mathbf z_i)^\top(W_Q\mathbf z_q)$$

for tokens $\mathbf z_i = (\mathbf x_i, y_i)$ and $\mathbf z_q = (\mathbf x_q, 0)$.
Choose the matrices so that $W_V\mathbf z_i = y_i$ and
$(W_K\mathbf z_i)^\top(W_Q\mathbf z_q) = \eta\,\mathbf x_i^\top\mathbf x_q$.
The output is then

$$\frac{\eta}{n}\sum_{i=1}^n y_i\,\mathbf x_i^\top\mathbf x_q = \mathbf x_q^\top\mathbf w_1, \qquad \mathbf w_1 = \frac{\eta}{n}X^\top\mathbf y = \mathbf 0 - \eta\nabla L(\mathbf 0)$$

which is the prediction after one gradient step on
$L(\mathbf w) = \tfrac{1}{2n}\lVert\mathbf y - X\mathbf w\rVert^2$ from zero.
[von Oswald and colleagues](https://arxiv.org/abs/2212.07677) give the
general construction and show that stacked layers implement further steps.
[Akyürek and colleagues](https://arxiv.org/abs/2211.15661) find that trained
transformers match gradient descent, ridge regression, or exact least squares
depending on depth and noise. The classical object is the least-squares
estimator. The object it became is a forward pass.

**What a high-dimensional probe can show.** A linear probe regresses a label
on frozen activations of width $p$. Practical widths, such as $p = 4096$ with
a few thousand examples, put the probe past the interpolation threshold. By
the implicit-bias claim, a probe trained by gradient descent to convergence
fits any labels, including random ones, exactly. Training accuracy is
therefore uninformative there. The risk formula quantifies the held-out
side. With labels independent of isotropic features, so that $r = 0$ and
$\sigma^2 = 1$, the minimum-norm probe has test risk
$1 + n/(p - n - 1)$. At $n = 2000$ and $p = 4096$ that is $1.95$, nearly
double the risk of predicting zero. Real activations are anisotropic, so this
is a caution rather than a prediction, but the direction is right. That is why
[Hewitt and Liang](https://arxiv.org/abs/1909.03368) compare each probe
against a control task with random labels of matched structure, and why
ridge-regularised probes with held-out tuning are the defensible default.

## A map of the literature, and the open problems stated precisely

The following list sorts the literature by what each line of work
established.

- **Classical theory.** Gauss and Legendre for least squares, Fisher for
  analysis of variance, Scheffé for simultaneous inference, and Eicker,
  Huber, and White for the sandwich.
- **Growing dimension.** Huber (1973) posed regression asymptotics with $p$
  growing alongside $n$. Portnoy and later El Karoui and colleagues worked out
  M-estimation at fixed $p/n$. Cattaneo, Jansson, and Newey and Kline,
  Saggio, and Sølvsten built inference under heteroskedasticity.
- **Exact prediction risk.** Dobriban and Wager for ridge, Belkin, Hsu, and
  Xu and Hastie and colleagues for ridgeless interpolation, Bartlett and
  colleagues and Tsigler and Bartlett for benign overfitting, and Nakkiran
  and colleagues for monotone risk under optimal ridge.
- **Universality.** [Hu and Lu](https://arxiv.org/abs/2009.07669) and Goldt
  and colleagues showed that random-feature models behave, for these risks,
  like Gaussian models with matched covariance.
- **Machine learning.** Jacot and colleagues for the tangent-kernel
  linearisation, Garg, Akyürek, and von Oswald and colleagues for in-context
  regression, and Alain and Bengio and Hewitt and Liang for probes.

The open problems below are stated so you could write down a theorem.

1. **Gaussian equivalence for learned features.** Let
   $\mathbf x_i = \phi_{\hat{\boldsymbol\theta}}(\mathbf u_i)$, where
   $\phi_{\hat{\boldsymbol\theta}}$ is a representation trained on data that
   may overlap with the regression sample. Does the ridge or ridgeless risk of
   a linear readout converge to that of $N(\mathbf 0, \Sigma)$ features with
   $\Sigma = \operatorname{Cov}(\mathbf x_i)$? Equivalence is proved for random
   features, where $\phi$ does not depend on the data. Partial results cover
   features after one large gradient step, as in
   [Ba and colleagues (2022)](https://arxiv.org/abs/2205.01445), who compute
   the ridge risk on the updated features in the proportional limit. The dependence created
   by training breaks the proofs, and it is exactly the case of probes and
   last-layer fine-tuning.
2. **Benign overfitting past the linear case.** The effective-rank conditions
   characterise benign interpolation for linear and kernel regression.
   [Frei, Chatterji, and Bartlett](https://arxiv.org/abs/2202.05928) prove
   benign overfitting for two-layer networks trained by gradient descent on
   noisy linear classification data. A characterisation of comparable
   sharpness for networks outside the lazy regime, in terms of a
   data-dependent spectrum, is open.
3. **Studentised inference at fixed $p/n$ with heteroskedasticity.** The
   linear-system estimator gives an unbiased variance when $M \odot M$ is
   invertible. That does not yet give a valid test. The studentised
   statistic divides by a variance estimate whose own variability does not
   vanish at fixed $p/n$. Its limiting law, and the critical values that make
   a $t$ test exact to first order across heteroskedastic designs, are not
   settled in general.
4. **Where the second descent sits for anisotropic designs.** For
   isotropic designs the minimiser is $\gamma^* = r/(r - \sigma)$. For a
   general spectrum and a signal aligned with it, find $\gamma^*$ and the
   minimal risk as explicit functionals of the spectral measure and the
   signal's coordinates in its eigenbasis. Expressions exist as fixed-point
   equations. Closed forms, or conditions under which the ridgeless minimum
   matches the optimally tuned ridge risk, are known only in special cases.

## Further reading

- [Belkin, Hsu, and Xu (2020), Two models of double descent for weak features](https://arxiv.org/abs/1903.07571).
  The finite-sample isotropic formulas derived above, and a second model
  where features are added one at a time.
- [Hastie, Montanari, Rosset, and Tibshirani (2022)](https://arxiv.org/abs/1903.08560).
  The general-covariance limits, the random-features model, and the
  random-matrix tools that produce them.
- [Bartlett, Long, Lugosi, and Tsigler (2020), Benign overfitting in linear regression](https://arxiv.org/abs/1906.11300).
  The effective-rank characterisation, with matching upper and lower bounds.
- [Cattaneo, Jansson, and Newey (2018)](https://arxiv.org/abs/1507.02493).
  Why Eicker-White standard errors fail with many covariates, and the
  linear-system repair.
- [von Oswald and colleagues (2023), Transformers learn in-context by gradient descent](https://arxiv.org/abs/2212.07677).
  The weight construction behind the attention-as-gradient-step identity.
- [Hewitt and Liang (2019), Designing and interpreting probes with control tasks](https://arxiv.org/abs/1909.03368).
  The control-task method for telling a probe's capacity apart from what the
  representation encodes.
