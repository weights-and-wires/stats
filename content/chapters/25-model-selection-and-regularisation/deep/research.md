---
tier: research
minutes: 26
sources:
  - title: "Hastie, Montanari, Rosset, and Tibshirani, Surprises in high-dimensional ridgeless least squares interpolation (2022)"
    url: "https://arxiv.org/abs/1903.08560"
  - title: "Bartlett, Long, Lugosi, and Tsigler, Benign overfitting in linear regression (2020)"
    url: "https://arxiv.org/abs/1906.11300"
  - title: "Lee, Sun, Sun, and Taylor, Exact post-selection inference, with application to the lasso (2016)"
    url: "https://arxiv.org/abs/1311.6238"
  - title: "Bates, Hastie, and Tibshirani, Cross-validation: what does it estimate and how well does it do it? (2021)"
    url: "https://arxiv.org/abs/2104.00673"
  - title: "Ali, Kolter, and Tibshirani, A continuous-time view of early stopping for least squares (2019)"
    url: "https://arxiv.org/abs/1810.10082"
  - title: "Hoffmann and colleagues, Training compute-optimal large language models (2022)"
    url: "https://arxiv.org/abs/2203.15556"
  - title: "Besiroglu, Erdil, Barnett, and You, Chinchilla scaling: a replication attempt (2024)"
    url: "https://arxiv.org/abs/2404.10102"
  - title: "Pearce and Song, Reconciling Kaplan and Chinchilla scaling laws (2024)"
    url: "https://arxiv.org/abs/2406.12907"
  - title: "Porian and colleagues, Resolving discrepancies in compute-optimal scaling of language models (2024)"
    url: "https://arxiv.org/abs/2406.19146"
  - title: "Hu and Lu, Universality laws for high-dimensional learning with random features (2020)"
    url: "https://arxiv.org/abs/2009.07669"
  - title: "Ba and colleagues, High-dimensional asymptotics of feature learning: how one gradient step improves the representation (2022)"
    url: "https://arxiv.org/abs/2205.01445"
  - title: "Loftus, Selective inference after cross-validation (2015)"
    url: "https://arxiv.org/abs/1511.08866"
  - title: "Razin and Cohen, Implicit regularization in deep learning may not be explainable by norms (2020)"
    url: "https://arxiv.org/abs/2005.06398"
---

The core tier named the open questions and the papers behind them. This page
works two of the field's proof techniques through a complete instance each,
maps what each line of work established, restates the open problems at the
level of a precise mathematical question, and writes the machine learning
connections as equations rather than analogies.

## Worked technique: exact risk through the spectrum

Most exact results about ridge and interpolation in high dimensions share
one argument. It has three moves, and ridge regression under an isotropic
design shows all of them.

Let the rows of $X \in \mathbb{R}^{n \times p}$ be independent $N(0, I_p)$,
let $y = X\beta + \varepsilon$ with $\varepsilon \sim N(0, \sigma^2 I_n)$
and $\lVert\beta\rVert = r$, and let
$\hat\beta_\lambda = (\hat\Sigma + \lambda I)^{-1}X^\top y/n$ with
$\hat\Sigma = X^\top X/n$. The error is

$$\hat\beta_\lambda - \beta = -\lambda(\hat\Sigma + \lambda I)^{-1}\beta + (\hat\Sigma + \lambda I)^{-1}X^\top\varepsilon/n$$

**Move 1, reduce to traces.** The law of $X$ is invariant under
$X \mapsto XO$ for orthogonal $O$, so the risk depends on $\beta$ only
through $r$, and you may average $\beta$ over the sphere. Then
$\mathbb{E}[\beta\beta^\top] = (r^2/p)I$ and

$$\mathbb{E}\lVert\hat\beta_\lambda - \beta\rVert^2 = r^2\lambda^2\,\frac1p\operatorname{tr}(\hat\Sigma + \lambda I)^{-2} + \sigma^2\frac{p}{n}\,\frac1p\operatorname{tr}\left[\hat\Sigma(\hat\Sigma + \lambda I)^{-2}\right]$$

in expectation over $X$. Both terms are integrals of a fixed function
against the empirical spectral distribution of $\hat\Sigma$.

**Move 2, pass to the limit spectrum.** As $p/n \to \gamma$, that empirical
distribution converges almost surely to the Marchenko-Pastur law $F_\gamma$.
Its Stieltjes transform $m(z) = \int (s - z)^{-1}\,dF_\gamma(s)$ solves the
quadratic $\gamma z\,m^2 + (z - 1 + \gamma)m + 1 = 0$. Since
$s/(s + \lambda)^2 = (s + \lambda)^{-1} - \lambda(s + \lambda)^{-2}$, both
traces are values of $m$ and its derivative at $z = -\lambda$:

$$R(\lambda) = r^2\lambda^2\,m'(-\lambda) + \sigma^2\gamma\left[m(-\lambda) - \lambda\,m'(-\lambda)\right]$$

The functions being integrated are bounded and continuous for $\lambda > 0$,
which justifies exchanging limit and integral. At $\lambda = 0$ they are
not, which is why the ridgeless case needs the separate argument in the
postgraduate deep dive.

**Move 3, find the optimum without the formula.** Under the averaged prior
$\beta \sim N(0, (r^2/p)I)$, ridge with $\lambda = \sigma^2 p/(n r^2)$ is the
posterior mean, which minimises Bayes risk for every $n$. The risk of any
linear estimator is quadratic in $\beta$, so its average over the sphere of
radius $r$ equals its Bayes risk under this Gaussian prior, and the Bayes
optimum is also the optimum for fixed $\lVert\beta\rVert = r$. So
$\lambda^\ast = \sigma^2\gamma/r^2$, and substituting $r^2 = \sigma^2\gamma/\lambda^\ast$
into $R$ cancels the $m'$ terms:

$$R(\lambda^\ast) = \sigma^2\gamma\,m\!\left(-\frac{\sigma^2\gamma}{r^2}\right)$$

With $\gamma = 1/2$ and $r = \sigma = 1$, this gives $\lambda^\ast = 1/2$ and
$R = \tfrac12 m(-\tfrac12) = \sqrt2 - 1 \approx 0.414$. Simulations with
$n = 400$, $p = 200$ agree to two decimal places, and a grid search over
$\lambda$ in the limit formula puts the minimum at 0.500.

The same three moves drive the general theory. For anisotropic covariance,
move 2 uses a deterministic equivalent in place of the Marchenko-Pastur law,
and the resulting formula shows what isotropy hid. Bartlett, Long, Lugosi,
and Tsigler define, for the eigenvalues $\lambda_1 \ge \lambda_2 \ge \dots$
of the population covariance, the effective ranks

$$r_k(\Sigma) = \frac{\sum_{i>k}\lambda_i}{\lambda_{k+1}}, \qquad R_k(\Sigma) = \frac{\left(\sum_{i>k}\lambda_i\right)^2}{\sum_{i>k}\lambda_i^2}$$

and $k^\ast = \min\{k \ge 0 : r_k(\Sigma) \ge bn\}$ for a constant $b$. The
variance of the minimum-norm interpolator is of order $\sigma^2(k^\ast/n +
n/R_{k^\ast}(\Sigma))$, and overfitting is benign when $r_0(\Sigma)/n$,
$k^\ast/n$, and $n/R_{k^\ast}(\Sigma)$ all tend to zero. A concrete benign
spectrum: $k$ eigenvalues equal to 1 carrying the signal, followed by
$p - k$ eigenvalues equal to $\epsilon$, with $k/n \to 0$, $p/n \to \infty$,
and $\epsilon p/n \to 0$. Then $k^\ast = k$ and $R_{k^\ast} = p - k$, so the
variance vanishes. The long flat tail absorbs the noise, and its small total
variance $\epsilon p$ keeps that noise out of predictions. The isotropic case
fails the first condition, since $r_0(I_p) = p$.

## Worked technique: conditioning on a polyhedron

The second technique turns a selection event into a truncation. Let $y \sim
N(\mu, \sigma^2 I_n)$, let the selection event be $\{Ay \le b\}$, and let the
target be $\eta^\top\mu$ for a fixed $\eta$. Decompose $y$ into the
statistic and an independent remainder:

$$c = \frac{\eta}{\lVert\eta\rVert^2}, \qquad z = y - c\,\eta^\top y$$

Then $\eta^\top y$ and $z$ are jointly Gaussian and uncorrelated, hence
independent. Since $Ay = (Ac)\,\eta^\top y + Az$, the event $Ay \le b$
constrains $\eta^\top y$ row by row, $(Ac)_j\,\eta^\top y \le b_j - (Az)_j$.
Rows with $(Ac)_j > 0$ give upper bounds, and rows with $(Ac)_j < 0$ give
lower bounds:

$$\mathcal{V}^- = \max_{j:(Ac)_j<0}\frac{b_j - (Az)_j}{(Ac)_j}, \qquad \mathcal{V}^+ = \min_{j:(Ac)_j>0}\frac{b_j - (Az)_j}{(Ac)_j}$$

Conditional on the event and on $z$, $\eta^\top y$ is
$N(\eta^\top\mu, \sigma^2\lVert\eta\rVert^2)$ truncated to
$[\mathcal{V}^-, \mathcal{V}^+]$. The truncated-normal distribution function
evaluated at the observed $\eta^\top y$ is a pivot, uniform under the null,
and so gives exact selective p-values and intervals. For the lasso at a
fixed $\lambda$, the event "these variables were selected with these signs"
is exactly such a polyhedron.

**A worked instance.** Two arms, $y_1, y_2$ independent $N(\mu_j, 1)$. You
report the arm with the larger observation and test whether its mean is
zero. Selecting arm 1 is the event $y_2 - y_1 \le 0$, so $A = (-1, 1)$ and
$b = 0$. With $\eta = (1, 0)$, $c = \eta$, $z = (0, y_2)$, $Ac = -1$, and the
single lower bound is $\mathcal{V}^- = (0 - y_2)/(-1) = y_2$. The selective
null distribution of $y_1$ is $N(0, 1)$ truncated to $[y_2, \infty)$. With
$y_1 = 2.5$ and $y_2 = 2.0$, the naive one-sided p-value is
$1 - \Phi(2.5) = 0.0062$, and the selective p-value is
$(1 - \Phi(2.5))/(1 - \Phi(2.0)) = 0.273$. The evidence nearly vanishes,
because the runner-up at 2.0 shows that large values were available to
select from. A single arm reported only when it exceeds 1.96 gives
$0.0062/0.025 = 0.248$ by the same computation.

## A map of the literature

Each line of work below established something specific, and the open
problems sit at their edges.

- **Criteria and their asymptotics.** Akaike, Mallows, and Schwarz fixed the
  penalties in the 1970s. Stone showed AIC and leave-one-out agree
  asymptotically. Shao showed leave-one-out is inconsistent for nested
  linear models and that consistency needs the validation fraction to tend
  to one. Arlot and Celisse's survey organises these results by what each
  procedure estimates.
- **What cross-validation estimates.** Bates, Hastie, and Tibshirani prove
  that for least squares, cross-validation estimates the average error of
  models fitted to other training sets, not the error of the model in hand,
  and that the standard error across folds is too small. Their nested scheme
  gives intervals with close to nominal coverage.
- **Sparsity.** Bickel, Ritov, and Tsybakov proved the lasso's oracle
  inequalities under restricted eigenvalues. Raskutti, Wainwright, and Yu
  proved that $s\log(p/s)/n$ is the minimax rate over sparse vectors, so the
  lasso is rate-optimal up to the logarithm's argument. Zhang and Zhang, and
  van de Geer and colleagues, debiased the lasso for inference.
- **Inference after selection.** Berk and colleagues gave
  simultaneous intervals valid over every model a selection rule could
  choose (PoSI). Lee, Sun, Sun, and Taylor gave the conditional approach
  above. Data fission and data thinning split one observation into two
  independent pieces, trading power for simplicity.
- **Interpolation.** Belkin and colleagues documented double descent across
  model classes. Bartlett and colleagues characterised benign overfitting
  for minimum-norm interpolation. Hastie, Montanari, Rosset, and Tibshirani
  derived exact proportional risk curves, Mei and Montanari did the same for
  random features, and Tsigler and Bartlett extended the effective-rank
  analysis to ridge.
- **Implicit regularisation.** Soudry and colleagues proved gradient descent
  on separable data converges in direction to the maximum-margin solution.
  Gunasekar and colleagues characterised the implicit norm by optimiser
  geometry, and conjectured nuclear-norm minimisation for factorised
  matrices, a conjecture Razin and Cohen later challenged with examples
  where no norm explains the solution found. Ali, Kolter, and Tibshirani bounded the gap between gradient
  flow and ridge.
- **Scaling laws.** Kaplan and colleagues fitted power laws in parameters,
  data, and compute. Hoffmann and colleagues refitted them and moved the
  compute-optimal allocation towards far more data per parameter.

## Open problems, stated precisely

**Universality for learned features.** Move 2 above needs the spectrum of a
design whose rows are independent with a fixed covariance. Gaussian
equivalence results, such as those of
[Hu and Lu](https://arxiv.org/abs/2009.07669), show that many random-feature designs $x_i =
\phi(Wz_i)$ with $W$ random and independent of the data give the same
limiting ridge risk as a Gaussian design with matched first two moments.
The open question is the same statement when $W$ is itself trained on the
sample: for a two-layer network after a fixed number of gradient steps, is
the test risk of a ridge fit on the learned features asymptotically equal
to that of a Gaussian design with the same covariance? The difficulty is
that training makes the feature map depend on the responses, so the rows are
no longer independent of $\varepsilon$. Partial results, such as
[Ba and colleagues' analysis of one gradient step](https://arxiv.org/abs/2205.01445),
cover a single large step in specific scalings, and the general case is
open.

**Selective inference at a cross-validated penalty.** The polyhedral lemma
applies at a fixed $\lambda$. The lasso fitted at a $\lambda$ chosen by
cross-validation, which [Loftus](https://arxiv.org/abs/1511.08866) first
treated, has a selection event that is a union of polyhedra indexed
by fold assignments and the $\lambda$ grid, and its conditional law is far
harder to compute. The question is whether there is an inference procedure,
exact or asymptotically valid, whose intervals for the selected
coefficients have length within a constant factor of the oracle intervals
that know the support, uniformly over the sparse class. Randomised
selection and data fission give validity. Whether either loses only a
constant factor of efficiency is the open part.

**When is an extrapolated scaling-law argmin reliable?** Compute-optimal
allocation is model selection by curve fitting: fit $L(N, D)$ on small
runs, then minimise the fitted curve at a budget far beyond the data. Kaplan
and colleagues' fit implied model size growing like $C^{0.73}$ in compute.
Hoffmann and colleagues' fits implied exponents near $0.5$, and Besiroglu and
colleagues' replication found that one of Hoffmann's three estimation
approaches produced parameter estimates inconsistent with the other two and
with implausibly narrow intervals. Much of the Kaplan-Hoffmann gap has since
been explained: [Pearce and Song](https://arxiv.org/abs/2406.12907) trace it
to counting non-embedding rather than total parameters at small scale, and
[Porian and colleagues](https://arxiv.org/abs/2406.19146) to last-layer
compute, warm-up length, and optimiser tuning. Each explanation is a
systematic error found after the fact. The general statistical question is
still open: bound the error of the $\operatorname*{arg\,min}$ of a fitted
parametric surface, extrapolated by several orders of magnitude, in terms of
the fitting error and the curvature at the optimum, so that errors of this
kind are caught before the budget is spent.

## Regularisation inside training, in equations

**Early stopping is a spectral filter.** Gradient flow on
$\frac{1}{2n}\lVert y - X\beta\rVert^2$ from $\beta(0) = 0$ solves
$\dot\beta = X^\top(y - X\beta)/n$, so

$$\beta(t) = \hat\Sigma^{+}\left(I - e^{-t\hat\Sigma}\right)X^\top y/n$$

In an eigendirection of $\hat\Sigma$ with eigenvalue $s$, the least-squares
coefficient is multiplied by $1 - e^{-ts}$. Ridge with penalty
$\tfrac{\lambda}{2}\lVert\beta\rVert^2$ on the same scale, the estimator
$\hat\beta_\lambda$ of the first section, multiplies it by $s/(s + \lambda)$. With $\lambda = 1/t$ both are functions of $x = ts$
alone, $1 - e^{-x}$ against $x/(1 + x)$, and their ratio stays between 1 and
1.30 for all $x > 0$. Ali, Kolter, and Tibshirani's first theorem turns
this into a risk bound: the estimation risk of gradient flow at time $t$ is
at most $1.6862$ times that of ridge at $\lambda = 1/t$, for every $X$,
every $\beta$, and every $t$. The page already holds the proof. The bias
factors are $e^{-x}$ against $1/(1 + x)$, and $e^{-x} \le 1/(1 + x)$, so
gradient flow's bias is never larger. The variance factors are the squares
of the two shrinkage factors, whose ratio peaks at about $1.2984$ near $x = 1.79$. Its square,
$1.6859$, sits slightly below the theorem's stated constant. Their out-of-sample version holds only for Bayes risk
under a prior on $\beta$. The paper's abstract says "no less than", which is
a slip in the abstract, not in the theorem.

**Weight decay and Adam.** For plain gradient descent, adding
$\tfrac{\lambda}{2}\lVert w\rVert^2$ to the loss and multiplying weights by
$1 - \eta\lambda$ each step are the same update, $w \leftarrow (1 -
\eta\lambda)w - \eta\nabla L$. Adam divides the gradient coordinatewise by
$\sqrt{\hat v} + \epsilon$. If the penalty's gradient $\lambda w$ enters the
gradient, it is divided too, so coordinate $i$ decays at a rate of approximately
$\eta\lambda/(\sqrt{\hat v_i} + \epsilon)$, approximate because $\lambda w$
also enters the moment estimates $\hat m$ and $\hat v$, and weights with large gradient
history are barely shrunk. Decoupled weight decay applies
$w \leftarrow w - \eta\left(\hat m/(\sqrt{\hat v} + \epsilon) + \lambda w\right)$,
restoring a uniform ridge-type shrinkage that no longer depends on the
preconditioner.

**Low-rank adaptation with weight decay is a nuclear-norm penalty.** A LoRA
update is $\Delta W = BA$ with $B \in \mathbb{R}^{d \times r}$ and
$A \in \mathbb{R}^{r \times k}$. For any matrix $M$ of rank at most $r$,

$$\lVert M\rVert_\ast = \min_{BA = M}\tfrac12\left(\lVert B\rVert_F^2 + \lVert A\rVert_F^2\right)$$

The lower bound follows from $\lVert BA\rVert_\ast \le \lVert B\rVert_F
\lVert A\rVert_F \le \tfrac12(\lVert B\rVert_F^2 + \lVert A\rVert_F^2)$, and
the singular value decomposition $M = U\Sigma V^\top$ with $B = U\Sigma^{1/2}$,
$A = \Sigma^{1/2}V^\top$ attains it. So training LoRA factors with weight
decay $\tfrac{\lambda}{2}(\lVert B\rVert_F^2 + \lVert A\rVert_F^2)$ has the
same minimisers, in $\Delta W$, as minimising the loss plus
$\lambda\lVert\Delta W\rVert_\ast$ over matrices of rank at most $r$. The
rank constraint is the lasso's hard cousin, best subset, on singular values,
and the weight decay adds the lasso itself on singular values.

**Compute-optimal allocation is a constrained optimisation.** Hoffmann and
colleagues fit $L(N, D) = E + AN^{-\alpha} + BD^{-\beta}$ in parameters $N$
and training tokens $D$, and approximate compute by $C \approx 6ND$.
Substituting $D = C/(6N)$ and setting the derivative in $N$ to zero,

$$\alpha AN^{-\alpha-1} = \beta B\left(\frac{6}{C}\right)^{\beta}N^{\beta-1} \quad\Longrightarrow\quad N_{\text{opt}} = \left(\frac{\alpha A}{\beta B}\right)^{\frac{1}{\alpha+\beta}}\left(\frac{C}{6}\right)^{\frac{\beta}{\alpha+\beta}}$$

With their fitted exponents $\alpha = 0.3392$ and $\beta = 0.2849$,
$N_{\text{opt}} \propto C^{0.46}$ and $D_{\text{opt}} \propto C^{0.54}$.
These come from Hoffmann's third approach, the one the replication
disputes. Refitting the same functional form to data reconstructed from
Hoffmann's figures, Besiroglu and colleagues get $\alpha \approx 0.348$ and
$\beta \approx 0.366$, so $N_{\text{opt}} \propto C^{0.51}$, in line with
Hoffmann's first two approaches. The
choice of capacity, the question AIC and BIC answer for a fixed dataset, is
here answered by a fitted risk surface in which the dataset size is also a
decision variable.

## Further reading

- Hastie, Montanari, Rosset, and Tibshirani,
  [Surprises in high-dimensional ridgeless least squares interpolation](https://arxiv.org/abs/1903.08560)
  (2022). The spectral technique of the first section in full generality,
  with the anisotropic formulas.
- Bartlett, Long, Lugosi, and Tsigler,
  [Benign overfitting in linear regression](https://arxiv.org/abs/1906.11300)
  (2020). The effective-rank characterisation and its matching lower bound.
- Lee, Sun, Sun, and Taylor,
  [Exact post-selection inference, with application to the lasso](https://arxiv.org/abs/1311.6238)
  (2016). The polyhedral lemma and its application to the lasso's selection
  event.
- Bates, Hastie, and Tibshirani,
  [Cross-validation: what does it estimate and how well does it do it?](https://arxiv.org/abs/2104.00673)
  (2021). The estimand of cross-validation and nested intervals that cover.
- Ali, Kolter, and Tibshirani,
  [A continuous-time view of early stopping for least squares](https://arxiv.org/abs/1810.10082)
  (2019). The gradient-flow and ridge comparison with its 1.69 constant.
- Besiroglu, Erdil, Barnett, and You,
  [Chinchilla scaling: a replication attempt](https://arxiv.org/abs/2404.10102)
  (2024). A worked example of how fragile a fitted scaling law is as a
  model-selection device.
