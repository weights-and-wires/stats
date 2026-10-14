---
tier: research
minutes: 24
sources:
  - "Sur and Candès (2019), A modern maximum-likelihood theory for high-dimensional logistic regression, https://arxiv.org/abs/1803.06964"
  - "Bayati and Montanari (2011), The dynamics of message passing on dense graphs, with applications to compressed sensing, https://arxiv.org/abs/1001.3448"
  - "van de Geer, Bühlmann, Ritov, and Dezeure (2014), On asymptotically optimal confidence regions and tests for high-dimensional models, https://arxiv.org/abs/1303.0518"
  - "Javanmard and Montanari (2014), Confidence intervals and hypothesis testing for high-dimensional regression, https://arxiv.org/abs/1306.3171"
  - "Cai and Guo (2017), Confidence intervals for high-dimensional linear regression: minimax rates and adaptivity, https://arxiv.org/abs/1506.05539"
  - "Berk, Brown, Buja, Zhang, and Zhao (2013), Valid post-selection inference, https://arxiv.org/abs/1306.1059"
  - "Mei and Montanari (2022), The generalization error of random features regression, https://arxiv.org/abs/1908.05355"
  - "Chernozhukov and colleagues (2018), Double/debiased machine learning for treatment and structural parameters, https://arxiv.org/abs/1608.00060"
questions:
  - q: "In logistic regression with p/n fixed at a positive constant and Gaussian features, what goes wrong with the maximum likelihood estimator, and what does the Sur and Candès theory need from the data to correct it?"
    a: "The estimator is biased away from zero, so each nonzero coefficient is inflated by a factor greater than one; its spread is larger than the inverse Fisher information predicts; and the likelihood ratio statistic converges to a rescaled chi-square rather than the chi-square of Wilks' theorem. With 4,000 observations, 800 features, half of them null, and signal strength 5, the equations give an inflation of 1.50, which simulation confirms, and a nominal 5% Wald test rejects about 10% of the null coefficients. The corrected theory depends on the true coefficients only through one scalar, the signal strength, so estimating that scalar from data, as the ProbeFrontier and SLOE methods do, is enough to fix the bias, the standard errors, and the test."
  - q: "Why does approximate message passing need the Onsager term, and what does state evolution say about its iterates?"
    a: "Without the Onsager term, the residual at each step is correlated with the current estimate through the design matrix, so the pseudo-data fed to the denoiser is no longer the truth plus independent Gaussian noise. The Onsager term subtracts that correlation exactly in the large-system limit. State evolution then says that, coordinate by coordinate, the pseudo-data behaves like the true coefficient plus Gaussian noise of variance tau_t squared, where tau_t squared follows a scalar recursion involving the noise variance, the ratio p/n, and the mean squared error of the denoiser. Every limiting quantity of the high-dimensional iteration is computed from that one-dimensional recursion."
  - q: "Write the debiased lasso and say what sparsity condition makes its remainder negligible on the root-n scale."
    a: "The estimator adds a one-step correction to the lasso: beta-hat-d equals beta-hat plus M X-transpose times the residual y minus X beta-hat, divided by n, where M approximates the inverse of the sample Gram matrix, for example through nodewise lasso regressions. Then root-n times beta-hat-d minus beta equals a Gaussian term with covariance sigma squared M Sigma-hat M-transpose plus a remainder bounded by root-n times the maximum entry of M Sigma-hat minus the identity times the l1 error of the lasso. Under the usual conditions those factors are of order root log p over n and s root log p over n, so the remainder is of order s log p over root n and vanishes when s is of smaller order than root n over log p. Cai and Guo show that adaptive intervals of parametric length are impossible much beyond this range."
  - q: "Why is the debiased lasso a special case of double machine learning?"
    a: "To test coefficient j, both methods remove from x_j the part predictable from the other covariates and correlate that residual with the outcome residual. In the debiased lasso the predictable part comes from a nodewise lasso regression of x_j on the rest, and in double machine learning it comes from any learner of E[D given X]. The resulting score is Neyman orthogonal: its derivative with respect to the nuisance is zero at the truth, so errors in the two nuisance fits enter the bias only through their product. That product structure is what makes a slowly converging nuisance fit harmless, in the sparse linear case and in the general one."
---

The floor of this subject was built between 2008 and 2018: oracle
inequalities for the lasso, confidence intervals from a debiased lasso,
exact asymptotics from approximate message passing, and orthogonal scores
that let a machine learning fit stand in for a nuisance function. What is
not settled is how far these results reach past their assumptions of
Gaussian designs, small sparsity, and a selection rule the analyst can
write down. The proportional regime, where $p/n \to \gamma \in (0, \infty)$,
is where the answers change most, and where theory and machine learning
practice meet, as of 2026.

## What is settled

With $p$ fixed, the maximum likelihood estimator is $\sqrt n$-normal with
covariance $I(\theta)^{-1}$ and the likelihood ratio statistic is
$\chi^2$. With $p \gg n$ and $s$ nonzero coefficients, the lasso's
prediction and $\ell_1$ errors are of order $s\log p/n$ and
$s\sqrt{\log p/n}$ under a restricted eigenvalue condition, as
[model selection and regularisation](/book/25-model-selection-and-regularisation)
states. Exact inference after a lasso selection, by conditioning on a
polyhedron, is settled, and
[many tests at once](/book/21-many-tests-at-once) covers it.

## Open questions

**Which proportional-regime formulas survive non-Gaussian, correlated
data?** For logistic regression with $p/n \to \gamma$,
[Sur and Candès (2019)](https://arxiv.org/abs/1803.06964) show the maximum
likelihood estimator satisfies $\hat\beta_j \approx \alpha_\star\beta_j +
\sigma_\star Z_j$ with $\alpha_\star > 1$, its spread exceeds the inverse
Fisher information, and the likelihood ratio statistic converges to a
rescaled $\chi^2_1$. The constants solve three nonlinear equations that
depend on the coefficients only through the signal strength
$\operatorname{Var}(\mathbf{X}^\top\beta)$. With $n = 4000$, $p = 800$,
half the coefficients null, and signal strength 5, the equations give
$\alpha_\star \approx 1.50$, and a simulation shows a nominal 5% Wald
test rejecting about 10% of the nulls. The estimator exists only below a phase-transition
curve in $\gamma$ and the signal strength, at $\gamma = 1/2$ when
$\beta = 0$ ([Candès and Sur, 2020](https://arxiv.org/abs/1804.09753)).
[Zhao, Sur, and Candès (2022)](https://arxiv.org/abs/2001.09351) extend
the theory to Gaussian features with arbitrary covariance, and
[SLOE](https://arxiv.org/abs/2103.12725) estimates the signal strength
cheaply. Heavy tails, discrete features, and dependent rows are open,
because the proofs compare against a Gaussian design.

**Intervals when the sparsity is not small.** The debiased lasso of
[van de Geer and colleagues (2014)](https://arxiv.org/abs/1303.0518),
[Zhang and Zhang (2014)](https://arxiv.org/abs/1110.2563), and
[Javanmard and Montanari (2014)](https://arxiv.org/abs/1306.3171) needs
$s = o(\sqrt n/\log p)$. [Cai and Guo (2017)](https://arxiv.org/abs/1506.05539)
show the minimax interval length is of order $1/\sqrt n + s\log p/n$, and
that an interval cannot adapt to unknown sparsity much beyond
$\sqrt n/\log p$, because the bias cannot be learned.
[Bellec and Zhang (2022)](https://arxiv.org/abs/1902.08885) show the
correction needs a degrees-of-freedom adjustment once $s \gg n^{2/3}$, and
[Celentano, Montanari, and Wei (2023)](https://arxiv.org/abs/2007.13716)
analyse the proportional case. Which structural assumptions, short of known
sparsity, restore adaptive intervals is open.

**Selective inference whose validity holds when $p$ grows with $n$.**
[Berk and colleagues (2013)](https://arxiv.org/abs/1306.1059) make an
interval valid after any selection rule by covering every coefficient of
every submodel at once, which is conservative.
[Tian and Taylor (2018)](https://arxiv.org/abs/1507.06739) add noise to the
selection step, gaining power and a selective central limit theorem, and
leave the high-dimensional asymptotics explicitly open. For Gaussian $X$
with known covariance $\Sigma$, data fission
([Leiner and colleagues](https://arxiv.org/abs/2112.11079)) draws
$Z \sim N(0, \Sigma)$ and uses $X + \tau Z$ to select and $X - Z/\tau$ to
infer, two independent copies;
[data thinning](https://arxiv.org/abs/2301.07276) extends this to
convolution-closed families. Their guarantees assume a known noise law,
which is hardest to justify in the proportional regime, where even the
noise variance is hard to estimate.

**Orthogonal scores when the nuisance is itself proportional-dimensional.**
Double machine learning
([Chernozhukov and colleagues, 2018](https://arxiv.org/abs/1608.00060))
needs the product of nuisance errors to be $o(n^{-1/2})$.
[Jiang, Mukherjee, Sen, and Sur (2022)](https://arxiv.org/abs/2205.10198)
show that when $p/n$ is fixed and no sparsity holds, cross-fit augmented
inverse probability weighting stays asymptotically normal, with inflated
variance and a non-negligible covariance between folds. A general variance
formula for orthogonal estimators in this regime does not exist.

## How to think about this

The working tool is the scalar reduction. Approximate message passing for
$y = A\beta + w$, with $A$ an $n \times p$ matrix of independent $N(0,1/n)$
entries and $\delta = n/p$, iterates

$$\beta^{t+1} = \eta_t(\beta^t + A^\top z^t), \qquad z^t = y - A\beta^t + \tfrac{1}{\delta}\, z^{t-1}\,\big\langle \eta_{t-1}'(\beta^{t-1} + A^\top z^{t-1}) \big\rangle,$$

where $\eta_t$ is a coordinatewise denoiser and $\langle\cdot\rangle$ is the
average over coordinates. The last term, the Onsager correction, cancels
the correlation between the residual and the estimate. Then
[Bayati and Montanari (2011)](https://arxiv.org/abs/1001.3448) prove that
$\beta^t + A^\top z^t$ behaves coordinatewise like $\beta + \tau_t Z$, with

$$\tau_{t+1}^2 = \sigma^2 + \tfrac{1}{\delta}\,\mathbb{E}\big[(\eta_t(B + \tau_t Z) - B)^2\big],$$

$B$ drawn from the empirical law of $\beta$ and $Z \sim N(0,1)$. With soft
thresholding at a calibrated threshold, the fixed points of this iteration
are lasso solutions, so its exact
risk follows from a one-dimensional equation, and the Sur and Candès
equations come from the same reduction. A good question names an
estimator, guesses its scalar channel, and asks which quantity of interest
the channel predicts. Proofs pair message passing with leave-one-out
arguments, Gaussian comparison, and random matrix theory.

The second move is to write the error as noise plus bias and ask which
vanishes faster. The debiased lasso
$\hat\beta^{d} = \hat\beta + \tfrac1n M X^\top(y - X\hat\beta)$, with $M$
an approximate inverse of $\hat\Sigma = X^\top X/n$, gives

$$\sqrt n(\hat\beta^{d} - \beta) = \underbrace{\tfrac{1}{\sqrt n} M X^\top w}_{N(0,\ \sigma^2 M\hat\Sigma M^\top)} + \underbrace{\sqrt n\,(M\hat\Sigma - I)(\beta - \hat\beta)}_{\Delta},$$

and $\lVert\Delta\rVert_\infty \lesssim \sqrt n \cdot \sqrt{\log p/n}
\cdot s\sqrt{\log p/n} = s\log p/\sqrt n$. Double machine learning makes the
same move with a Neyman-orthogonal score, whose bias is a product of two
nuisance errors. The debiased lasso is the case of linear nuisances, as
[Belloni, Chernozhukov, and Hansen (2014)](https://arxiv.org/abs/1201.0224)
show for treatment effects; the causal reading belongs to
[causal questions](/book/26-causal-questions).

A result is publishable when it gives an exact constant where earlier work
gave a rate, or a lower bound that retires a family of methods, as Cai and
Guo's does for adaptive intervals.

## In modern machine learning

**Double descent is the minimum-norm least-squares risk curve.** With
isotropic features, signal norm $r^2$, and noise $\sigma^2$,
[Hastie and colleagues (2022)](https://arxiv.org/abs/1903.08560) give the
risk $\sigma^2\gamma/(1-\gamma)$ for $\gamma < 1$ and
$r^2(1 - 1/\gamma) + \sigma^2/(\gamma - 1)$ for $\gamma > 1$, which blows up
at the interpolation threshold. [Nakkiran and colleagues (2019)](https://arxiv.org/abs/1912.02292)
found the same peak in deep networks as width or training time grows.
[Mei and Montanari (2022)](https://arxiv.org/abs/1908.05355) derive it
exactly for random features, a two-layer network with a frozen first layer,
and [Montanari and Saeed (2022)](https://arxiv.org/abs/2202.08832) prove
those formulas universal: they depend on the features only through their
mean and covariance. The classical object, a regression risk as a function
of $p/n$, became a test-loss curve against model size. Benign overfitting
itself is in [model selection and regularisation](/book/25-model-selection-and-regularisation).

**Prediction-powered inference is a debiasing correction.**
[Angelopoulos and colleagues (2023)](https://arxiv.org/abs/2301.09633)
estimate a mean, quantile, or regression coefficient from a large pool of
model predictions plus a small labelled set, adding the labelled set's mean
prediction error as a rectifier. That rectifier is the one-step correction
behind the debiased lasso and double machine learning, with the model's
predictions as the nuisance. [PPI++](https://arxiv.org/abs/2311.01453) adds
a tuned weight on the predictions, a control-variate coefficient.

**A linear probe is a proportional-regime logistic regression.** A probe
fitted to 4,096-dimensional hidden states from a few thousand labelled
examples has $p/n$ of order 1. Past the existence threshold the
unpenalised maximum likelihood estimator does not exist, and below it the
Sur and Candès inflation applies, so a probe's coefficients and p-values
need the corrected theory. Hidden states are not Gaussian, which is the
first open question above.

## Where to start reading

- Sur and Candès, [A modern maximum-likelihood theory for high-dimensional logistic regression](https://arxiv.org/abs/1803.06964)
  (2019). The clearest account of how classical likelihood theory fails
  when $p/n$ is fixed.
- Feng, Venkataramanan, Rush, and Samworth,
  [A unifying tutorial on approximate message passing](https://arxiv.org/abs/2105.02180)
  (2022). State evolution derived once and applied across models.
- van de Geer, Bühlmann, Ritov, and Dezeure,
  [On asymptotically optimal confidence regions and tests for high-dimensional models](https://arxiv.org/abs/1303.0518)
  (2014). The desparsified lasso via nodewise regression, with its
  efficiency theory.
- Javanmard and Montanari,
  [Confidence intervals and hypothesis testing for high-dimensional regression](https://arxiv.org/abs/1306.3171)
  (2014). Debiasing with $M$ chosen by a convex program.
- Cai and Guo,
  [Confidence intervals for high-dimensional linear regression: minimax rates and adaptivity](https://arxiv.org/abs/1506.05539)
  (2017). The lower bound that limits every debiasing method.
- Berk, Brown, Buja, Zhang, and Zhao,
  [Valid post-selection inference](https://arxiv.org/abs/1306.1059) (2013).
  Simultaneous intervals valid after any selection rule.
- Chernozhukov and colleagues,
  [Double/debiased machine learning for treatment and structural parameters](https://arxiv.org/abs/1608.00060)
  (2018). Orthogonal scores and cross-fitting in general form.
- Mei and Montanari,
  [The generalization error of random features regression](https://arxiv.org/abs/1908.05355)
  (2022). An exactly solvable model of double descent in a network.
