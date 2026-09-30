---
tier: postgrad
minutes: 32
sources:
  - title: "Shalizi, The Truth About Linear Regression"
    url: "https://www.stat.cmu.edu/~cshalizi/TALR/TALR.pdf"
  - title: "Huber (1973), Robust regression: asymptotics, conjectures and Monte Carlo, Annals of Statistics"
    url: "https://doi.org/10.1214/aos/1176342503"
  - title: "Lai, Robbins, and Wei (1979), Strong consistency of least squares estimates in multiple regression II"
    url: "https://doi.org/10.1016/0047-259X(79)90093-9"
  - title: "StatLect, Gauss-Markov theorem"
    url: "https://www.statlect.com/fundamentals-of-statistics/Gauss-Markov-theorem"
---

## Gauss-Markov, proved, and three ways to beat it

Work in the model $Y = X\beta + \varepsilon$ with $X$ an $n \times p$ matrix of
full column rank, $\mathbb{E}[\varepsilon] = 0$, and
$\operatorname{Cov}(\varepsilon) = \sigma^2I_n$. Write $A = X^\top X$ and
$\hat\beta = A^{-1}X^\top Y$.

**Theorem 1 (Gauss-Markov).** If $\tilde\beta = CY$ is linear in $Y$ and
unbiased for $\beta$ at every $\beta \in \mathbb{R}^p$, then
$\operatorname{Cov}(\tilde\beta) - \operatorname{Cov}(\hat\beta)$ is positive
semi-definite, with equality only if $\tilde\beta = \hat\beta$.

*Proof.* Unbiasedness says $CX\beta = \beta$ for every $\beta$, so $CX = I_p$.
Write $C = A^{-1}X^\top + D$. Then $DX = CX - I_p = 0$. Hence

$$\operatorname{Cov}(\tilde\beta) = \sigma^2CC^\top = \sigma^2\big(A^{-1} + A^{-1}X^\top D^\top + DXA^{-1} + DD^\top\big) = \sigma^2A^{-1} + \sigma^2DD^\top,$$

because $DX = 0$ and $X^\top D^\top = (DX)^\top = 0$. The matrix $DD^\top$ is
positive semi-definite and vanishes only when $D = 0$. $\square$

For every $c \in \mathbb{R}^p$ it follows that
$\operatorname{Var}(c^\top\tilde\beta) \ge \operatorname{Var}(c^\top\hat\beta)$, so
every linear combination of the coefficients, including any fitted value, is
estimated best by least squares within the class. Each of the three conditions
in the theorem is essential, and each has a clean counterexample.

**Drop "unbiased": shrinkage wins.** In simple regression with centred $x$,
consider $\hat\beta_{1,\lambda} = S_{xy}/(S_{xx} + \lambda)$ for $\lambda \ge 0$.
It has mean $\beta_1S_{xx}/(S_{xx} + \lambda)$ and variance
$\sigma^2S_{xx}/(S_{xx} + \lambda)^2$, so its mean squared error is

$$m(\lambda) = \frac{\sigma^2S_{xx} + \lambda^2\beta_1^2}{(S_{xx} + \lambda)^2}.$$

Differentiating, $m'(0) = -2\sigma^2/S_{xx}^2 < 0$: some shrinkage always helps.
Setting $m'(\lambda) = 0$ gives $\lambda^\star = \sigma^2/\beta_1^2$, and

$$m(\lambda^\star) = \frac{\sigma^2}{S_{xx} + \sigma^2/\beta_1^2} < \frac{\sigma^2}{S_{xx}} = m(0).$$

The optimal amount depends on the unknown $\beta_1$, so this is an existence
argument, not an estimator. Turning it into one is the business of the
James-Stein estimator and of
[Model selection and regularisation](/book/25-model-selection-and-regularisation).

**Drop "linear": a non-linear unbiased estimator wins.** Take $p = 1$ and
$X = \mathbf 1$, so $Y_i = \beta_0 + \varepsilon_i$, with $\varepsilon_i$
uniform on $[-1, 1]$. Least squares gives $\bar Y$, with variance $1/(3n)$. The
midrange $(Y_{(1)} + Y_{(n)})/2$ is unbiased by symmetry and has variance
$2/((n+1)(n+2))$. At $n = 20$ these are $0.0167$ and $0.0043$, and a
simulation reproduces both. The midrange's variance falls like $n^{-2}$, not
$n^{-1}$. Under normal errors this cannot happen: $\hat\beta$ is then a function
of a complete sufficient statistic and is the minimum-variance unbiased
estimator among *all* unbiased estimators, linear or not, a result from
[Sufficiency and data reduction](/book/15-sufficiency-and-data-reduction).

**Drop "spherical errors": generalised least squares wins.** Suppose
$\operatorname{Cov}(\varepsilon) = \sigma^2V$ with $V$ known and positive
definite. Applying Theorem 1 to $V^{-1/2}Y = V^{-1/2}X\beta + V^{-1/2}\varepsilon$
shows that $(X^\top V^{-1}X)^{-1}X^\top V^{-1}Y$ is best, and ordinary least
squares is not unless $V$ has special structure. Two measurements of one mean
with variances 1 and 4 make the point. Their average has variance
$(1 + 4)/4 = 1.25$. The weights $4/5$ and $1/5$ give variance
$16/25 + 4/25 = 0.8$.

When $V$ is unknown, a common alternative keeps $\hat\beta$ and repairs its
standard errors instead. For $\operatorname{Cov}(\varepsilon) = \Sigma$ of any
form, $\operatorname{Cov}(\hat\beta) = A^{-1}X^\top\Sigma XA^{-1}$, the *sandwich*.
Replacing $\Sigma$ by $\operatorname{diag}(e_i^2)$ gives White's estimator,
consistent under heteroscedasticity of unknown form with independent errors.
You give up efficiency and keep valid inference, which is often the better
trade when $V$ would have to be guessed.

## Normal theory from the spectral decomposition

The core tier noted that exact $t$ and $F$ distributions need normal errors.
Here is where they come from, and what survives without normality.

**Lemma 2.** The hat matrix $H = XA^{-1}X^\top$ is symmetric and idempotent,
with $\operatorname{tr}H = p$. So $H$ has $p$ eigenvalues equal to 1 and
$n - p$ equal to 0, and $I - H$ is the orthogonal projection onto a subspace of
dimension $n - p$.

*Proof.* Symmetry and $H^2 = XA^{-1}(X^\top X)A^{-1}X^\top = H$ are direct. By
the cyclic property of the trace, $\operatorname{tr}H = \operatorname{tr}(A^{-1}X^\top X) = \operatorname{tr}I_p = p$.
A symmetric idempotent matrix has eigenvalues in $\{0, 1\}$, and its trace
counts the ones. $\square$

**Without normality.** Since $(I - H)X = 0$, the residual vector is
$e = (I - H)\varepsilon$, and

$$\mathbb{E}[\text{RSS}] = \mathbb{E}[\varepsilon^\top(I - H)\varepsilon] = \operatorname{tr}\big((I - H)\,\sigma^2I\big) = \sigma^2(n - p).$$

This is the whole proof that $\text{RSS}/(n - p)$ is unbiased, for any $p$. It
uses only the first two moments of $\varepsilon$.

**Theorem 3.** If $\varepsilon \sim N(0, \sigma^2I_n)$, then
$\hat\beta \sim N(\beta, \sigma^2A^{-1})$, $\text{RSS}/\sigma^2 \sim \chi^2_{n-p}$,
and $\hat\beta$ is independent of $\text{RSS}$.

*Proof.* The first claim holds because $\hat\beta - \beta = A^{-1}X^\top\varepsilon$
is linear in a Gaussian vector. For the second, write $I - H = Q_2Q_2^\top$ with
$Q_2$ an $n \times (n - p)$ matrix of orthonormal columns. Then
$\text{RSS} = \lVert Q_2^\top\varepsilon\rVert^2$, and
$Q_2^\top\varepsilon \sim N(0, \sigma^2I_{n-p})$ because $Q_2^\top Q_2 = I_{n-p}$.
For independence, $\hat\beta - \beta = A^{-1}X^\top H\varepsilon$ is a function of
$H\varepsilon$, and $\text{RSS}$ is a function of $(I - H)\varepsilon$. These two
vectors are jointly Gaussian with cross-covariance $\sigma^2H(I - H) = 0$, so
they are independent. $\square$

The $t$ statistic for $\beta_j$ follows at once: a standard normal divided by
an independent $\sqrt{\chi^2_{n-p}/(n-p)}$.

**Where independence fails.** Without normality, $\hat\beta$ and RSS need not
even be uncorrelated. For independent errors with third moment
$\mu_3$, any linear form $a^\top\varepsilon$ and quadratic form
$\varepsilon^\top M\varepsilon$ satisfy
$\operatorname{Cov}(a^\top\varepsilon, \varepsilon^\top M\varepsilon) = \mu_3\sum_ia_iM_{ii}$,
since only the terms with all three indices equal survive. With
$M = I - H$, the diagonal entries are $1 - h_{ii}$. For the slope, whose weights
$c_i$ sum to zero, the covariance is $-\mu_3\sum_ic_ih_{ii}$. It vanishes when
the errors have $\mu_3 = 0$, as symmetric errors do, or when the design makes
$\sum_ic_ih_{ii} = 0$. Even then, zero correlation is not independence:
independence of $\hat\beta$ and RSS for every design is a property that
characterises normal errors.
For the design $x = (0, 1, 2, 3, 10)$ and centred exponential errors
($\mu_3 = 2$), the formula gives $\operatorname{Cov}(\hat\beta_1, \text{RSS}) \approx -0.137$,
and a simulation with 400,000 replications gives $-0.134$. Skewed errors at an
uneven design make the slope and the variance estimate dependent, and the
exact $t$ distribution is lost.

## Conditional expectation as a Hilbert-space projection

The core tier showed that $\mathbb{E}[Y \mid X]$ minimises mean squared error.
The measure-theoretic statement makes the geometry of the whole chapter one
theorem.

Let $L^2 = L^2(\Omega, \mathcal F, P)$, a Hilbert space by the Riesz-Fischer
theorem. For $\mathcal G = \sigma(X)$, the subspace $L^2(\mathcal G)$ of
$\mathcal G$-measurable square-integrable variables is closed: an $L^2$ limit
has a subsequence converging almost surely, and an almost-sure limit of
$\mathcal G$-measurable functions is $\mathcal G$-measurable up to a null set.

**Theorem 4.** For $Y \in L^2$, the orthogonal projection $\hat Y$ of $Y$ onto
$L^2(\mathcal G)$ equals $\mathbb{E}[Y \mid \mathcal G]$ almost surely, and
$\hat Y = g(X)$ for some Borel function $g$.

*Proof.* The projection theorem in a Hilbert space gives a unique
$\hat Y \in L^2(\mathcal G)$ with $Y - \hat Y \perp L^2(\mathcal G)$. Taking the
test function $\mathbf 1_G$ for $G \in \mathcal G$ gives
$\mathbb{E}[Y\mathbf 1_G] = \mathbb{E}[\hat Y\mathbf 1_G]$, which is the defining
property of conditional expectation. The Doob-Dynkin lemma turns
$\sigma(X)$-measurability into $\hat Y = g(X)$. $\square$

Conditional expectation for $Y \in L^1$ needs the Radon-Nikodym theorem
instead. The projection picture, and the mean-squared-error optimality with
it, needs $Y \in L^2$.

**Nested projections.** Let $\mathcal M = \operatorname{span}\{1, X\}$, a closed
subspace of $L^2(\mathcal G)$ when $X \in L^2$. Projecting onto $\mathcal M$ is
the population least squares line. Because
$\mathcal M \subset L^2(\mathcal G)$, projection onto $\mathcal M$ factors through
projection onto $L^2(\mathcal G)$: $P_{\mathcal M} = P_{\mathcal M}P_{\mathcal G}$.
With $m(X) = \mathbb{E}[Y \mid X]$, the best linear predictor of $Y$ is the best
linear predictor of $m(X)$, and the population slope is

$$\beta_1 = \frac{\operatorname{Cov}(X, Y)}{\operatorname{Var}(X)} = \frac{\operatorname{Cov}(X, m(X))}{\operatorname{Var}(X)}.$$

**Counterexamples that follow.** Two are worth carrying.

- *A zero slope with strong dependence.* With $X \sim \mathrm{U}(-1, 1)$ and
  $Y = X^2 + \varepsilon$, $\operatorname{Cov}(X, X^2) = \mathbb{E}[X^3] = 0$, so
  the population line is flat at $\mathbb{E}[Y] = 1/3$, although
  $\mathbb{E}[Y \mid X] = X^2$.
- *The target moves with the design.* Under misspecification, $\beta_1$ is a
  property of the distribution of $X$, not of the regression function alone.
  With $m(x) = x^2$ and $X \sim \mathrm{U}(0, 1)$, $\beta_1 = (1/12)/(1/12) = 1$.
  With $X \sim \mathrm{Exp}(1)$, $\beta_1 = (\mathbb{E}X^3 - \mathbb{E}X\,\mathbb{E}X^2)/\operatorname{Var}X = (6 - 2)/1 = 4$.
  A linear fit learned on one population and deployed on another changes its
  meaning, which is the regression form of covariate shift.

**How much the line leaves on the table.** Pythagoras in $L^2$ splits the
variance of $Y$ twice. Projection onto $L^2(\mathcal G)$ gives
$\operatorname{Var}(Y) = \operatorname{Var}(m(X)) + \mathbb{E}[\operatorname{Var}(Y \mid X)]$,
and the fraction $\eta^2 = \operatorname{Var}(m(X))/\operatorname{Var}(Y)$ is
Pearson's *correlation ratio*, the population $R^2$ of the best predictor of
any shape. Projection onto $\mathcal M$ gives the population $R^2$ of the line,
which is $\rho^2$.

**Lemma.** $\rho^2 \le \eta^2$, with equality if and only if $m$ is affine
almost surely on the support of $X$.

*Proof.* By the nested-projection identity,
$\rho^2 = \operatorname{Cov}(X, m(X))^2/\big(\operatorname{Var}(X)\operatorname{Var}(Y)\big)$.
Cauchy-Schwarz gives
$\operatorname{Cov}(X, m(X))^2 \le \operatorname{Var}(X)\operatorname{Var}(m(X))$, so
$\rho^2 \le \eta^2$. Equality in Cauchy-Schwarz holds exactly when
$m(X) - \mathbb{E}[m(X)]$ is a multiple of $X - \mathbb{E}[X]$ almost surely. $\square$

The gap $\eta^2 - \rho^2$ is the share of variance a nonlinear predictor could
recover and the line cannot. In the first counterexample, with
$\operatorname{Var}(\varepsilon) = \sigma^2$, $\rho^2 = 0$ while
$\operatorname{Var}(X^2) = \mathbb{E}[X^4] - (\mathbb{E}[X^2])^2 = 1/5 - 1/9 = 4/45$,
so $\eta^2 = (4/45)/(4/45 + \sigma^2)$. At $\sigma = 0.1$ that is about 0.90. A
linear fit reports $R^2$ near zero on data where nine tenths of the variance is
predictable. Comparing a flexible fit's $R^2$ with the line's is a direct
estimate of $\eta^2 - \rho^2$, and it is the honest version of the core
tier's advice to check whether $\mathbb{E}[Y \mid X]$ is linear.

## Frisch-Waugh-Lovell and partial regression

**Theorem 5.** Partition $X = [X_1\ X_2]$ and let $M_1 = I - H_1$, with $H_1$ the
projection onto $\operatorname{col}(X_1)$. The coefficient $\hat\beta_2$ from the
full regression equals the least squares coefficient from regressing $M_1Y$ on
$M_1X_2$, and the residuals of the two regressions coincide.

*Proof.* Write $Y = X_1\hat\beta_1 + X_2\hat\beta_2 + e$ with
$e \perp \operatorname{col}(X)$. Apply $M_1$, which annihilates $X_1$ and fixes
$e$ because $e \perp \operatorname{col}(X_1)$:
$M_1Y = M_1X_2\hat\beta_2 + e$. Moreover
$(M_1X_2)^\top e = X_2^\top M_1e = X_2^\top e = 0$. So $e$ is orthogonal to
$\operatorname{col}(M_1X_2)$, which is exactly the normal equation for
regressing $M_1Y$ on $M_1X_2$. By uniqueness under full rank, that
regression returns $\hat\beta_2$ with residual $e$. $\square$

Three familiar facts are special cases. With $X_1 = \mathbf 1$, $M_1$ centres,
and the theorem says the slope of simple regression is $S_{xy}/S_{xx}$, the
slope through the origin of centred data. With one extra variable $Z$ in
$X_1$, the coefficient on $x$ is the slope of the residuals of $y$ on $Z$
against the residuals of $x$ on $Z$, which is why
[Correlation](/book/03-correlation) defines partial correlation through those
same residuals. And the plot of $M_1Y$ against $M_1X_2$, the added-variable
plot, shows exactly the data that determine $\hat\beta_2$.

## Leverage, deletion, and influence

**Lemma 6.** The leverages $h_{ii} = x_i^\top A^{-1}x_i$ satisfy
$0 \le h_{ii} \le 1$ and $\sum_ih_{ii} = p$, and with an intercept in the model,
$h_{ii} \ge 1/n$.

*Proof.* Idempotence and symmetry give $h_{ii} = (H^2)_{ii} = \sum_jh_{ij}^2 \ge h_{ii}^2$,
so $h_{ii} \in [0, 1]$. The sum is $\operatorname{tr}H = p$. With an intercept,
$H - \mathbf 1\mathbf 1^\top/n$ is the projection onto the centred part of
$\operatorname{col}(X)$, so its diagonal is non-negative. $\square$

**Proposition 7 (deletion).** Let $\hat\beta_{(i)}$ be the fit without
observation $i$, and suppose $h_{ii} < 1$. Then

$$\hat\beta - \hat\beta_{(i)} = \frac{A^{-1}x_i\,e_i}{1 - h_{ii}}, \qquad y_i - x_i^\top\hat\beta_{(i)} = \frac{e_i}{1 - h_{ii}}.$$

*Proof.* The Sherman-Morrison formula gives
$(A - x_ix_i^\top)^{-1} = A^{-1} + A^{-1}x_ix_i^\top A^{-1}/(1 - h_{ii})$. Apply it to
$X^\top Y - x_iy_i$. The two pieces are
$\hat\beta + A^{-1}x_i\hat y_i/(1 - h_{ii})$ and $A^{-1}x_iy_i/(1 - h_{ii})$, and
their difference is $\hat\beta - A^{-1}x_ie_i/(1 - h_{ii})$. For the deleted
residual, $x_i^\top\hat\beta_{(i)} = \hat y_i - h_{ii}e_i/(1 - h_{ii})$. $\square$

Two consequences follow. Leave-one-out cross-validation for least squares
needs no refitting: it equals $\frac1n\sum_i\big(e_i/(1 - h_{ii})\big)^2$. And
Cook's distance, the shift in fitted values from deleting point $i$ measured
in the metric $A/(p\hat\sigma^2)$, is

$$D_i = \frac{(\hat\beta - \hat\beta_{(i)})^\top A\,(\hat\beta - \hat\beta_{(i)})}{p\hat\sigma^2} = \frac{e_i^2}{p\hat\sigma^2}\cdot\frac{h_{ii}}{(1 - h_{ii})^2}.$$

Take the school data with a ninth student at 20 hours and 60 marks. That point
has $h \approx 0.837$, ordinary residual $-9.59$, deleted residual
$-9.59/0.163 \approx -58.8$, and $D \approx 17.7$. No other point has $D$ above
0.31. The factor $h/(1 - h)^2 \approx 31$ is what turns a modest residual into
the dominant influence.

## When is the slope consistent?

**Proposition 8.** In simple regression with independent, identically
distributed errors of variance $\sigma^2 > 0$, $\hat\beta_1 \xrightarrow{p} \beta_1$
whenever $S_{xx} \to \infty$. With normal errors, $S_{xx} \to \infty$ is also
necessary.

*Proof.* $\operatorname{Var}(\hat\beta_1) = \sigma^2/S_{xx} \to 0$, and Chebyshev's
inequality gives sufficiency. Adding a point never decreases $S_{xx}$, since
$S_{xx}^{(n+1)} = S_{xx}^{(n)} + \frac{n}{n+1}(x_{n+1} - \bar x_n)^2$. So if $S_{xx}$ does
not diverge, it converges to a finite $S$. Under normality,
$\hat\beta_1 \sim N(\beta_1, \sigma^2/S_{xx}^{(n)})$ then has variance bounded
below by $\sigma^2/S$ and cannot concentrate. $\square$

The counterexample is a design that crowds together. With $x_i = 1/i$,
$S_{xx}$ increases to $\pi^2/6 \approx 1.645$; it is about 1.37 at $n = 100$ and
1.64 at $n = 10^6$. The standard deviation of $\hat\beta_1$ decreases towards
$\sigma/\sqrt{\pi^2/6} \approx 0.7797\sigma$ and never falls below it, however
many observations you take. Lai, Robbins, and Wei extend
the sufficiency direction to multiple regression: the smallest eigenvalue of
$X^\top X$ tending to infinity is enough for strong consistency.

**Asymptotic normality needs vanishing leverage.** Write
$(\hat\beta_1 - \beta_1)\sqrt{S_{xx}}/\sigma = \sum_iw_i\varepsilon_i/\sigma$ with
$w_i = (x_i - \bar x)/\sqrt{S_{xx}}$ and $\sum_iw_i^2 = 1$. The Lindeberg-Feller
theorem gives a standard normal limit for any error law with finite variance
when $\max_iw_i^2 \to 0$. Since $w_i^2 = h_{ii} - 1/n$, the condition is that the
largest leverage vanishes, the condition Huber (1973) identified for robust
and least squares regression alike. Without it, normality can fail. With
$x_i = 2^i$, the last point's weight tends slowly to $w_n^2 \to 3/4$, being 0.685, 0.715,
and 0.732 at $n = 10$, 20, and 40, so a fixed
share of the standardised slope is the single error $\varepsilon_n$. If the
errors are exponential, Cramér's decomposition theorem forbids a normal limit:
a normal law cannot be the sum of independent parts one of which is a scaled
non-normal variable. The $t$ interval for the slope is then wrong at every
sample size, and a larger sample does not repair it.

## Further reading

- [Shalizi, *The Truth About Linear Regression*](https://www.stat.cmu.edu/~cshalizi/TALR/TALR.pdf).
  A book-length treatment of what least squares estimates under
  misspecification, including the design-dependence of the population slope.
- [Huber, "Robust regression: asymptotics, conjectures and Monte Carlo" (1973)](https://doi.org/10.1214/aos/1176342503).
  The source of the maximum-leverage condition and an early look at regression
  when the number of parameters grows with $n$.
- [Lai, Robbins, and Wei, "Strong consistency of least squares estimates in multiple regression II" (1979)](<https://doi.org/10.1016/0047-259X(79)90093-9>).
  The eigenvalue condition for consistency in multiple regression.
- [StatLect, "Gauss-Markov theorem"](https://www.statlect.com/fundamentals-of-statistics/Gauss-Markov-theorem).
  A compact restatement of Theorem 1 with its matrix algebra in full.
