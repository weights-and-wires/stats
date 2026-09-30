---
tier: research
minutes: 22
sources:
  - title: "Candès and Sur (2020), The phase transition for the existence of the maximum likelihood estimate in high-dimensional logistic regression"
    url: "https://arxiv.org/abs/1804.09753"
  - title: "Sur, Chen, and Candès (2019), The likelihood ratio test in high-dimensional logistic regression is asymptotically a rescaled chi-square"
    url: "https://arxiv.org/abs/1706.01191"
  - title: "Sur and Candès (2019), A modern maximum-likelihood theory for high-dimensional logistic regression"
    url: "https://arxiv.org/abs/1803.06964"
  - title: "Zhao, Sur, and Candès (2022), The asymptotic distribution of the MLE in high-dimensional logistic models: arbitrary covariance"
    url: "https://arxiv.org/abs/2001.09351"
  - title: "Salehi, Abbasi, and Hassibi (2019), The impact of regularization on high-dimensional logistic regression"
    url: "https://arxiv.org/abs/1906.03761"
  - title: "Yadlowsky, Yun, McLean, and D'Amour (2021), SLOE: a faster method for statistical inference in high-dimensional logistic regression"
    url: "https://arxiv.org/abs/2103.12725"
  - title: "Amelunxen, Lotz, McCoy, and Tropp (2014), Living on the edge: phase transitions in convex programs with random data"
    url: "https://arxiv.org/abs/1303.6672"
  - title: "Bai, Mei, Wang, and Xiong (2021), Theoretical analysis of calibration in binary classification (arXiv 2102.07856)"
    url: "https://arxiv.org/abs/2102.07856"
  - title: "Montanari and Saeed (2022), Universality of empirical risk minimization"
    url: "https://arxiv.org/abs/2202.08832"
  - title: "Minderer and colleagues (2021), Revisiting the calibration of modern neural networks"
    url: "https://arxiv.org/abs/2106.07998"
---

The core tier named the proportional regime, the calibration puzzle, and the
implicit bias of gradient descent. This page works through the mathematics
underneath them. It proves the simplest phase transition in the subject from
scratch, by counting, and shows how the general result replaces the counting
with conic geometry. It checks the Sur-Candès bias prediction against a
simulation, maps the literature by what each line proved, sharpens the open
problems, and derives the facts about a softmax output layer that make
calibration a generalised-linear-model question.

## A worked proof technique: counting separable labellings

The postgraduate tier proved that the logistic maximum likelihood estimate
exists exactly when the data are not separable. In high dimensions that turns a
question about an estimator into a question about random geometry: how likely
is it that $n$ labelled points in $\mathbb{R}^p$ can be split by a hyperplane?
Under the global null the answer is exact at every finite $n$, and the proof is
a counting argument from 1965 due to Cover.

**Setting.** Take a logistic model with no intercept and $\boldsymbol\beta = \mathbf{0}$,
with $\mathbf{x}_i$ drawn from any continuous distribution on $\mathbb{R}^p$.
Almost surely the points are in general position: every $p$ of them are
linearly independent. The labels $s_i \in \{-1, 1\}$ are independent fair coin
flips, independent of $X$.

**First reduction.** Under general position, quasi-complete separation implies
complete separation. If $s_i\mathbf{x}_i^\top\mathbf{v} \ge 0$ for all $i$, at
most $p - 1$ points lie on the hyperplane $\mathbf{x}^\top\mathbf{v} = 0$, and
they are linearly independent. So some $\mathbf{w}$ has
$s_i\mathbf{x}_i^\top\mathbf{w} > 0$ on those points, and $\mathbf{v} + \varepsilon\mathbf{w}$
separates everything strictly for small $\varepsilon > 0$. The estimate fails to
exist exactly when the labelling is strictly separable.

**Counting.** Let $C(n, p)$ be the number of the $2^n$ labellings of $n$ points
in general position in $\mathbb{R}^p$ that some hyperplane through the origin
separates strictly. General position makes this number depend only on $n$ and
$p$. Add a point $\mathbf{x}_{n+1}$. Every separable labelling of the first $n$
points extends to at least one separable labelling of $n + 1$: tilt the
hyperplane away from the point and give it the label on its side. It extends
to both labels exactly when some separating hyperplane passes through
$\mathbf{x}_{n+1}$. Such hyperplanes correspond to separating hyperplanes for
the first $n$ points projected onto the $(p-1)$-dimensional complement of
$\mathbf{x}_{n+1}$, which are again in general position. Therefore

$$C(n+1, p) = C(n, p) + C(n, p-1), \qquad C(1, p) = 2$$

and induction gives

$$C(n, p) = 2\sum_{k=0}^{p-1}\binom{n-1}{k}$$

**The probability.** Since every labelling is equally likely,

$$P(\text{the estimate does not exist}) = \frac{C(n,p)}{2^n} = P\left(\text{Bin}\left(n-1, \tfrac12\right) \le p - 1\right)$$

At $n = 2p$ the symmetry of $\text{Bin}(2p-1, \frac12)$ makes this exactly
$\frac12$. For $n = 100$, the probability is $0.022$ at $p = 40$ and $0.978$ at
$p = 60$. For $n = 1000$ and $p = 400$ it is about $10^{-10}$. A simulation of
2,000 random designs with $n = 40$ and $p = 20$, testing separability by a
linear program, gave 0.512 against the exact 0.5. As $p/n \to \kappa$, the law of
large numbers for the binomial sends the probability to 0 when $\kappa < \frac12$
and to 1 when $\kappa > \frac12$. The maximum likelihood estimate of a null
logistic model in 300 dimensions from 500 observations fails to exist with
probability about $1 - 3.5 \times 10^{-6}$.

**How the general result replaces the counting.** With a signal present, the
labels are no longer independent of $X$, and the symmetry that made every
labelling equally likely is gone. Candès and Sur recast separability as the
event that a random $p$-dimensional subspace meets a convex cone independent
of that subspace nontrivially, and apply the approximate kinematic formula of Amelunxen, Lotz,
McCoy, and Tropp. That formula says a random subspace of dimension $p$ meets a
cone $C$ with probability near one when $p$ exceeds the cone's statistical
dimension $\delta(C)$, and near zero when it falls short, with a transition
window of width $O(\sqrt n)$. Computing $\delta(C)$ for the cone generated by
the labelled data gives the boundary curve $\kappa = h_{\text{MLE}}(\gamma)$,
where $\gamma^2 = \lim\operatorname{Var}(\mathbf{x}^\top\boldsymbol\beta)$ is the
signal strength, with $h_{\text{MLE}}(0) = \frac12$ recovering Cover. The move
generalises: to find a threshold for a random convex feasibility problem, write
it as a subspace meeting a cone and compute one scalar, the cone's statistical
dimension.

## What the proportional-regime theory predicts, checked by simulation

Inside the region where the estimate exists, Sur and Candès show that three
scalars $(\alpha_\star, \sigma_\star, \lambda_\star)$, solving a system of three
nonlinear equations in $(\kappa, \gamma)$ built from the proximal map of
$\rho(t) = \ln(1 + e^t)$, govern the estimator's behaviour for a Gaussian
design. Their average-coordinate theorem says that
$\frac1p\sum_j\psi(\hat\beta_j - \alpha_\star\beta_j, \beta_j)$ converges to
$\mathbb{E}\,\psi(\sigma_\star Z, \beta)$ for pseudo-Lipschitz $\psi$. In words:
each coordinate is inflated by the common factor $\alpha_\star > 1$ and carries
noise of size $\sigma_\star$, larger than the inverse Fisher information
predicts. For a null coordinate, twice the log-likelihood ratio converges to
$(\kappa\sigma_\star^2/\lambda_\star)\,\chi^2_1$ instead of $\chi^2_1$. At
$\kappa = 0.2$ and $\gamma^2 = 5$ they report $\alpha_\star = 1.499$.

You can check the prediction directly. Take $n = 4000$, $p = 800$, standard normal
covariates, and a coefficient vector with 400 equal nonzero entries and 400
zeros, scaled so that $\operatorname{Var}(\mathbf{x}^\top\boldsymbol\beta) = 5$.
Across six simulated datasets fitted by Newton's method, the average of
$\hat\beta_j/\beta_j$ over the nonzero coordinates was 1.52, with a Monte
Carlo standard error of about 0.02 from the spread across datasets, against
the predicted 1.499. Single datasets ranged from 1.43 to 1.59, so six of
them pin the factor down only to a few hundredths. On the
null coordinates, the empirical standard deviation of $\hat\beta_j$ was
0.076. The theory predicts $\sigma_\star = 4.744$ in Sur and Candès's scaling,
where covariates have variance $1/n$, which is $4.744/\sqrt{4000} \approx 0.075$
in this one. The classical standard error from $(X^\top\hat WX)^{-1}$
averaged 0.062. With $n = 5p$, a ratio that textbook
rules of thumb call safe, every coefficient is half again too large, and every
reported standard error is about 20% too small.

The bias has a direct consequence for prediction. The fitted linear predictor
$\mathbf{x}^\top\hat{\boldsymbol\beta}$ is inflated by roughly $\alpha_\star$,
so fitted probabilities are pushed towards 0 and 1. The model is overconfident
on fresh data, although it is correctly specified and fitted by exact maximum
likelihood. Miscalibration here needs no misspecification and no
overparameterisation, only a non-negligible ratio $p/n$.

## A map of the literature

The following list groups the main lines of work by what each one established:

- **Foundations, fixed $p$.** Nelder and Wedderburn (1972) unify the family and
  the fitting algorithm. Wedderburn (1974) and McCullagh (1983) build
  quasi-likelihood. Albert and Anderson (1984) settle existence. Liang and
  Zeger (1986) introduce generalised estimating equations. Firth (1993) gives
  the bias-reducing penalty.
- **Slowly growing $p$.** Portnoy (1988) shows, for exponential families, that
  the normal approximation to the maximum likelihood estimator survives when
  $p^2/n \to 0$ and Wilks' theorem survives when $p^{3/2}/n \to 0$. These are
  the conditions under which the classical formulas stay correct as $p$ grows.
- **Sparse high dimensions, $p \gg n$.** Van de Geer (2008) proves oracle
  inequalities for the lasso-penalised generalised linear model, and van de
  Geer, Bühlmann, Ritov, and Dezeure (2014) desparsify it to get confidence
  intervals. This line needs a sparse $\boldsymbol\beta$ and does not describe
  the unpenalised estimator.
- **Proportional regime, $p/n \to \kappa$.** Sur, Chen, and Candès (2019)
  derive the rescaled chi-square under the global null. Sur and Candès (2019)
  handle a general signal. Candès and Sur (2020) give the existence boundary.
  Zhao, Sur, and Candès (2022) extend the theory to Gaussian designs with
  arbitrary covariance. Salehi, Abbasi, and Hassibi (2019) treat penalised
  logistic regression through the convex Gaussian min-max theorem, obtaining
  a six-equation system that covers the region where the plain estimate does
  not exist.
- **Making the corrections usable.** The corrections depend on the unknown
  $\gamma$. Sur and Candès estimate it by a resampling heuristic,
  ProbeFrontier. Yadlowsky, Yun, McLean, and D'Amour (2021) reparametrise the
  correction in terms of a quantity computable from $\hat{\boldsymbol\beta}$
  and estimate it consistently from leave-one-out quantities, in a method
  called SLOE.
- **Calibration theory.** Bai, Mei, Wang, and Xiong (2021) prove that
  well-specified logistic regression is overconfident even in the
  under-parametrised regime, and that the direction of miscalibration depends
  on the activation. Minderer and colleagues (2021) find that image
  classifiers built without convolutions are among the best calibrated they
  test, and that architecture matters more than size, so miscalibration is not
  a fixed property of large networks.
- **Separable data and algorithms.** Soudry and colleagues (2018) show gradient
  descent converges in direction to the maximum-margin separator. Montanari,
  Ruan, Sohn, and Yan (2019) compute that separator's exact generalisation
  error in the proportional regime for Gaussian features.

## Open problems at a finer grain

**Universality of the inferential quantities.** Every exact formula in the
proportional line assumes Gaussian covariates. Montanari and Saeed (2022)
prove that the minimum value of a broad class of empirical risks is universal
for subgaussian designs under a delocalisation condition: it depends on the
design only through its mean and covariance. The quantities inference needs
are the joint law of individual coordinates of $\hat{\boldsymbol\beta}$ and the
null distribution of the likelihood ratio statistic, not the minimum value.
Whether $(\alpha_\star, \sigma_\star, \lambda_\star)$ govern those for discrete
covariates, for heavy-tailed covariates, or for the dependent features a
network's hidden layer produces, is the question an applied user needs
answered before trusting a corrected p-value.

**Inference past the existence boundary.** When $\kappa > h_{\text{MLE}}(\gamma)$
the estimate does not exist, and the corrected tests have nothing to correct.
Penalised estimators exist there and their risk is characterised, but a
confidence interval for a single $\beta_j$ with exact asymptotic coverage,
uniformly over the penalty level chosen from the data, is not available in the
generality that the unpenalised theory reached.

**Multiclass calibration in the proportional regime.** The binary theory
predicts overconfidence through $\alpha_\star > 1$. For a softmax model with $K$
classes the estimator is a $p \times K$ matrix, the inflation need not be a
scalar, and temperature scaling corrects only a scalar. Characterising the
limiting calibration error of the multinomial maximum likelihood estimator, and
deciding whether one temperature is asymptotically the right recalibration
family or whether a matrix correction is needed, would turn the empirical
calibration literature into a theorem.

**Inference for the max-margin limit.** Gradient descent on separable data
selects the max-margin direction, whose risk Montanari and colleagues compute.
Its coordinates have no likelihood theory behind them. A distributional theory
for individual coordinates of the max-margin classifier in the proportional
regime, the analogue of Sur and Candès past the existence boundary, would
answer what the coefficients of an interpolating classifier mean.

## The classifier's output layer, worked through

A softmax output layer takes a feature vector $\mathbf{h}$ and produces logits
$\mathbf{z} = W\mathbf{h} + \mathbf{c}$ and probabilities
$p_k = e^{z_k}/\sum_j e^{z_j}$. The multinomial distribution is an exponential
family with natural parameter $\mathbf{z}$, identified up to a common shift, so
the softmax is its canonical inverse link, and cross-entropy is its negative
log-likelihood. Three consequences follow from the canonical-link calculus of
the undergraduate and postgraduate tiers.

**The gradient is the score.** For one example with label $y$, the loss
$-z_y + \ln\sum_j e^{z_j}$ has gradient $\mathbf{p} - \mathbf{e}_y$ with
respect to $\mathbf{z}$. This is $\boldsymbol\mu - \mathbf{y}$, the negative
canonical score, which is why back-propagation through a softmax is so tidy.

**Calibration in the large holds on the training set, at a stationary point.**
Setting the gradient with respect to the bias $c_k$ to zero gives
$\sum_i(p_{ik} - y_{ik}) = 0$: the average predicted probability of class $k$
equals its training frequency. Setting the gradient with respect to $W$ to zero
gives $\sum_i(p_{ik} - y_{ik})h_{ij} = 0$ for every feature. These are the
score equations of a multinomial logistic regression, and they are moment
conditions on training data. They say nothing about fresh data, and on
separable training data there is no stationary point at all, since the loss
decreases towards zero as the weights grow.

**Temperature scaling is a one-parameter logistic regression.** Replace
$\mathbf{z}$ by $s\mathbf{z}$ with $s = 1/T$. The held-out negative
log-likelihood $\sum_i[-sz_{i,y_i} + \ln\sum_k e^{sz_{ik}}]$ is convex in $s$,
since a log-sum-exp of functions linear in $s$ is convex, so the fitted
temperature is unique. Its stationarity condition,
$\sum_i z_{i,y_i} = \sum_i\sum_k p_{ik}(s)z_{ik}$, matches the observed logit of
the true class to its model-expected value. With two classes and logit gap
$d_i = z_{i1} - z_{i0}$, the model is $P(Y_i = 1) = 1/(1+e^{-sd_i})$: a logistic
regression through the origin with the gap as its only covariate.

A small instance shows the scale of the effect. Eight held-out examples have
gaps $d = (4.0, 3.5, 5.0, -3.0, 2.5, -4.5, 3.0, -2.0)$ and labels
$y = (1, 0, 1, 0, 1, 1, 1, 0)$. The classifier is right on 6 of 8, an accuracy
of 0.75, but its average confidence in its chosen class is 0.956. Solving the
one-dimensional score equation gives $\hat s \approx 0.244$, a temperature of
about 4.1. The held-out negative log-likelihood falls from 8.37 to 4.87, the
average confidence falls to 0.70, and no prediction changes class. In the binary
proportional model the logits are inflated by a common factor $\alpha_\star$,
and a fitted temperature shrinks them back by one common factor. That match
between one scalar of inflation and one scalar of correction is a plausible
reason temperature scaling works as well as it does, and it is also why a
single temperature cannot fix miscalibration that differs across classes.

## Further reading

- [Candès and Sur, The phase transition for the existence of the MLE](https://arxiv.org/abs/1804.09753).
  Cover's counting argument generalised to a signal through conic geometry.
  Section 3 is a self-contained introduction to the kinematic-formula technique.
- [Sur and Candès, A modern maximum-likelihood theory for high-dimensional logistic regression](https://arxiv.org/abs/1803.06964).
  The three-equation system, the bias and variance inflation, and the rescaled
  likelihood ratio test, with simulations that match the check on this page.
- [Amelunxen, Lotz, McCoy, and Tropp, Living on the edge](https://arxiv.org/abs/1303.6672).
  The statistical dimension and the approximate kinematic formula, the tools to
  learn if you want to prove thresholds of your own.
- [Yadlowsky, Yun, McLean, and D'Amour, SLOE](https://arxiv.org/abs/2103.12725).
  How to make the proportional-regime correction usable on real data, with an
  application to the UK Biobank.
- [Bai, Mei, Wang, and Xiong, Theoretical analysis of calibration in binary classification](https://arxiv.org/abs/2102.07856).
  A proof that correctly specified logistic regression is overconfident, the
  bridge between this chapter's theory and neural network calibration.
