---
tier: undergrad
minutes: 20
sources:
  - title: "Shalizi, CMU 36-401 Modern Regression, lecture notes"
    url: "https://www.stat.cmu.edu/~cshalizi/mreg/15/"
  - title: "Penn State STAT 501 Regression Methods, course notes"
    url: "https://online.stat.psu.edu/stat501/"
  - title: "MIT OCW 18.650 Statistics for Applications, Fall 2016, lecture on linear regression"
    url: "https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/"
  - title: "White (1980), A heteroskedasticity-consistent covariance matrix estimator and a direct test for heteroskedasticity"
    url: "https://doi.org/10.2307/1912934"
---

The core tier derived the normal equations by differentiating, stated the
variance of $\hat{\boldsymbol\beta}$, and listed diagnostics. This page fills
the gaps a careful reader notices. It shows why the least-squares solution
is a global minimum without any calculus. It proves that $\text{RSS}/(n-p)$
is unbiased for $\sigma^2$ and derives the expected mean squares the ANOVA
table relies on. It makes "holding the other inputs fixed" precise with the
Frisch-Waugh-Lovell theorem, which also yields the exact omitted-variable
formula and the variance inflation factor. It then breaks two assumptions on
purpose and measures the damage. It closes with a complete two-predictor
analysis: estimates, standard errors, $t$ and $F$ tests, and a confidence
and prediction interval, all checked in code.

Notation follows the core tier: $X$ is $n \times p$ with full column rank,
its first column is all ones, $H = X(X^\top X)^{-1}X^\top$, and
$\mathbf e = (I - H)\mathbf y$ is the residual vector.

## Least squares by completing the square

Setting a derivative to zero finds a stationary point. It does not by itself
show the point is the global minimum, or that it is unique. A two-line
algebraic argument shows both.

The normal equations say $X^\top(\mathbf y - X\hat{\boldsymbol\beta}) = \mathbf 0$,
that is, $X^\top \mathbf e = \mathbf 0$: the residuals are orthogonal to every
column of $X$. For any $\boldsymbol\beta$, write
$\mathbf y - X\boldsymbol\beta = \mathbf e + X(\hat{\boldsymbol\beta} - \boldsymbol\beta)$
and expand:

$$\operatorname{RSS}(\boldsymbol\beta) = \mathbf e^\top \mathbf e + 2\,\mathbf e^\top X(\hat{\boldsymbol\beta} - \boldsymbol\beta) + (\hat{\boldsymbol\beta} - \boldsymbol\beta)^\top X^\top X (\hat{\boldsymbol\beta} - \boldsymbol\beta)$$

The middle term is zero because $X^\top \mathbf e = \mathbf 0$. So

$$\operatorname{RSS}(\boldsymbol\beta) = \operatorname{RSS}(\hat{\boldsymbol\beta}) + \lVert X(\hat{\boldsymbol\beta} - \boldsymbol\beta)\rVert^2$$

The second term is never negative, and it is zero only when
$X(\hat{\boldsymbol\beta} - \boldsymbol\beta) = \mathbf 0$. Full column rank
means that happens only when $\boldsymbol\beta = \hat{\boldsymbol\beta}$. So
$\hat{\boldsymbol\beta}$ is the unique global minimiser. Two by-products
follow at once. Because the intercept column is a column of $X$, the
residuals sum to zero. Because $\hat{\mathbf y} = X\hat{\boldsymbol\beta}$ is
also orthogonal to $\mathbf e$, the total sum of squares splits exactly,
$\text{SST} = \lVert\hat{\mathbf y} - \bar y\mathbf 1\rVert^2 + \text{RSS}$,
which is the ANOVA decomposition for any regression.

**The one-predictor case recovered.** With columns $\mathbf 1$ and $\mathbf x$,

$$X^\top X = \begin{bmatrix} n & \sum x_i \\ \sum x_i & \sum x_i^2 \end{bmatrix}, \qquad \det(X^\top X) = n\sum x_i^2 - \Big(\sum x_i\Big)^2 = n S_{xx}$$

where $S_{xx} = \sum (x_i - \bar x)^2$. Inverting the $2 \times 2$ matrix and
multiplying by $X^\top \mathbf y = (\sum y_i, \sum x_i y_i)^\top$ gives the
slope $b_1 = S_{xy}/S_{xx}$ from [fitting a line](/book/04-fitting-a-line).
The diagonal of $\sigma^2(X^\top X)^{-1}$ gives

$$\operatorname{Var}(b_1) = \frac{\sigma^2}{S_{xx}}, \qquad \operatorname{Var}(b_0) = \sigma^2\left(\frac{1}{n} + \frac{\bar x^2}{S_{xx}}\right)$$

using $\sum x_i^2 = S_{xx} + n\bar x^2$. Spreading the $x$ values out makes
$S_{xx}$ large and the slope precise, which is the design lesson inside the
formula.

## Why the variance estimate is unbiased, and what the mean squares estimate

The core tier set $\hat\sigma^2 = \text{RSS}/(n-p)$ without saying why $n - p$.
The reason is a trace identity. For any fixed $n \times n$ matrix $A$ and a
random vector $\mathbf y$ with mean $\boldsymbol\mu$ and covariance
$\sigma^2 I$,

$$\mathbb{E}[\mathbf y^\top A \mathbf y] = \sum_{i,j} A_{ij}\,\mathbb{E}[y_i y_j] = \sigma^2 \operatorname{tr}(A) + \boldsymbol\mu^\top A \boldsymbol\mu$$

since $\mathbb{E}[y_i y_j] = \sigma^2\mathbf 1\{i = j\} + \mu_i\mu_j$. Take
$A = I - H$ and $\boldsymbol\mu = X\boldsymbol\beta$. Then
$(I - H)X\boldsymbol\beta = \mathbf 0$, so the second term vanishes, and

$$\operatorname{tr}(I - H) = n - \operatorname{tr}\big(X(X^\top X)^{-1}X^\top\big) = n - \operatorname{tr}\big((X^\top X)^{-1}X^\top X\big) = n - p$$

using $\operatorname{tr}(AB) = \operatorname{tr}(BA)$. Hence
$\mathbb{E}[\text{RSS}] = (n - p)\sigma^2$, and dividing by $n - p$ removes the
bias. With $p = 1$, a column of ones only, this is the familiar $S^2$ with
its $n - 1$. Only the mean and covariance of $\boldsymbol\varepsilon$ entered.
Normality played no part.

**Adjusted $R^2$ from the same fact.** Ordinary $R^2 = 1 - \text{RSS}/\text{SST}$
never falls when you add a predictor, because the minimum of RSS over a
larger column space can only be smaller. Replacing both sums of squares by
their unbiased variance estimates gives

$$R^2_{\text{adj}} = 1 - \frac{\text{RSS}/(n-p)}{\text{SST}/(n-1)}$$

which can fall. A short calculation with the two residual sums of squares
shows that adding one predictor raises $R^2_{\text{adj}}$ exactly when that
predictor's $t$ statistic in the larger model exceeds 1 in absolute value.
That is a far weaker bar than significance, which is one reason adjusted
$R^2$ is a poor tool for choosing a model. The same decomposition also explains the name $R^2$.
Because $\sum_i e_i(\hat y_i - \bar y) = \mathbf e^\top\hat{\mathbf y} - \bar y\sum_i e_i = 0$,
the cross product $\sum(y_i - \bar y)(\hat y_i - \bar y)$ equals
$\sum(\hat y_i - \bar y)^2$. Substituting into the correlation between
$\mathbf y$ and $\hat{\mathbf y}$ gives

$$r_{y\hat y}^2 = \frac{\big[\sum(\hat y_i - \bar y)^2\big]^2}{\sum(y_i - \bar y)^2\,\sum(\hat y_i - \bar y)^2} = \frac{\text{SST} - \text{RSS}}{\text{SST}} = R^2$$

So $R^2$ is the squared correlation of [the correlation chapter](/book/03-correlation),
taken between the response and its fitted values.

**Expected mean squares in one-way ANOVA.** Let $H_0 = \frac1n\mathbf 1\mathbf 1^\top$
project onto the intercept alone. In the group-indicator model, $H$ replaces
each observation by its group mean, so
$\text{SSB} = \mathbf y^\top (H - H_0)\mathbf y$. The matrix $H - H_0$ is
symmetric and idempotent, because $HH_0 = H_0$ when $\mathbf 1$ lies in the
column space of $X$, and its trace is $k - 1$. The mean vector
$\boldsymbol\mu$ has entry $\mu_j$ for every observation in group $j$, so
$(H - H_0)\boldsymbol\mu = \boldsymbol\mu - \bar\mu\mathbf 1$, where
$\bar\mu = \sum_j n_j\mu_j/N$. The trace identity gives

$$\mathbb{E}[\text{SSB}] = (k-1)\sigma^2 + \sum_{j} n_j(\mu_j - \bar\mu)^2$$

Divide by $k - 1$ and you get the formula the school deep dive quoted:
$\mathbb{E}[\text{MSB}] = \sigma^2 + \sum_j n_j(\mu_j - \bar\mu)^2/(k-1)$,
while $\mathbb{E}[\text{MSW}] = \sigma^2$. Under $H_0$ the extra term is zero,
which is why $F$ hovers near 1. The size of that term, relative to
$\sigma^2$, is exactly what drives the power of the $F$ test.

## What "holding the others fixed" means exactly

Split the design as $X = [X_1, \mathbf x_2]$, where $\mathbf x_2$ is one
predictor and $X_1$ holds the intercept and everything else. Let
$M_1 = I - X_1(X_1^\top X_1)^{-1}X_1^\top$ be the residual-maker for $X_1$,
and write $\tilde{\mathbf x}_2 = M_1\mathbf x_2$ and
$\tilde{\mathbf y} = M_1\mathbf y$ for the parts of $\mathbf x_2$ and
$\mathbf y$ that $X_1$ cannot explain.

**Frisch-Waugh-Lovell theorem.** The multiple-regression coefficient on
$\mathbf x_2$ equals the slope of $\tilde{\mathbf y}$ on $\tilde{\mathbf x}_2$:

$$\hat\beta_2 = \frac{\tilde{\mathbf x}_2^\top \tilde{\mathbf y}}{\tilde{\mathbf x}_2^\top \tilde{\mathbf x}_2}$$

*Proof.* Write the fit as
$\mathbf y = X_1\hat{\boldsymbol\beta}_1 + \mathbf x_2\hat\beta_2 + \mathbf e$
with $X_1^\top\mathbf e = \mathbf 0$ and $\mathbf x_2^\top\mathbf e = 0$.
Multiply by $M_1$. Since $M_1X_1 = 0$ and $M_1\mathbf e = \mathbf e$, this
gives $\tilde{\mathbf y} = \tilde{\mathbf x}_2\hat\beta_2 + \mathbf e$.
Multiply this by $\tilde{\mathbf x}_2^\top$. The last term is
$\mathbf x_2^\top M_1\mathbf e = \mathbf x_2^\top\mathbf e = 0$, and solving
gives the result. $\square$

So $\hat\beta_2$ uses only the variation in $\mathbf x_2$ that the other
predictors do not already account for. That is what "holding the others
fixed" means in a regression computed from observational data. No one held
anything fixed. The fit found the comparison inside the data.

**The omitted-variable formula, exactly.** Regress $\mathbf y$ on $X_1$
alone and call the result $\tilde{\boldsymbol\beta}_1$. Substituting the
long fit,

$$\tilde{\boldsymbol\beta}_1 = (X_1^\top X_1)^{-1}X_1^\top\mathbf y = \hat{\boldsymbol\beta}_1 + \hat{\boldsymbol\delta}\,\hat\beta_2, \qquad \hat{\boldsymbol\delta} = (X_1^\top X_1)^{-1}X_1^\top \mathbf x_2$$

because $X_1^\top\mathbf e = \mathbf 0$. Here $\hat{\boldsymbol\delta}$ holds
the coefficients from regressing the omitted $\mathbf x_2$ on $X_1$. This is
an identity for every dataset, not an approximation. The school deep dive's
rent data show it at work. Area rises by $\hat\delta = 9.82$ square metres
per kilometre of distance, the area coefficient is $0.263$, and the distance
coefficient is $-2.18$. So the short regression's distance slope is
$-2.18 + 9.82 \times 0.263 = 0.40$, which is what fitting rent on distance
alone returns.

**The variance inflation factor.** The theorem also writes $\hat\beta_2$ as
a linear combination of $\mathbf y$ with weights
$\tilde{\mathbf x}_2/\lVert\tilde{\mathbf x}_2\rVert^2$, so
$\operatorname{Var}(\hat\beta_2) = \sigma^2/\lVert\tilde{\mathbf x}_2\rVert^2$.
The squared length $\lVert\tilde{\mathbf x}_2\rVert^2$ is the residual sum of
squares from regressing $\mathbf x_2$ on the other predictors, which equals
$S_{22}(1 - R_2^2)$, where $S_{22} = \sum(x_{i2} - \bar x_2)^2$ and $R_2^2$ is
that regression's $R^2$. Hence

$$\operatorname{Var}(\hat\beta_2) = \frac{\sigma^2}{S_{22}}\cdot\frac{1}{1 - R_2^2}$$

The first factor is the one-predictor variance. The second, the **variance
inflation factor**, is the price of correlation with the other inputs. In
the rent data, regressing area on distance gives $R^2 = 0.623$, so the
factor is $2.65$. The core tier's warning about near-collinearity is this
factor growing without bound as $R_2^2 \to 1$.

## Breaking two assumptions on purpose

**Unequal variances.** Keep $\mathbb{E}[\boldsymbol\varepsilon] = \mathbf 0$
but let $\operatorname{Var}(\boldsymbol\varepsilon) = \Omega = \operatorname{diag}(\sigma_1^2, \dots, \sigma_n^2)$.
Then $\hat{\boldsymbol\beta}$ is still unbiased, and the linear-transformation
rule gives

$$\operatorname{Var}(\hat{\boldsymbol\beta}) = (X^\top X)^{-1}X^\top \Omega X (X^\top X)^{-1}$$

This is not $\sigma^2(X^\top X)^{-1}$ for any single $\sigma^2$. White's
**sandwich** estimator replaces the unknown $\sigma_i^2$ in the middle by the
squared residuals $e_i^2$. That version is called HC0. When the
variances are equal, $\mathbb{E}[e_i^2] = \sigma^2(1 - h_{ii})$, so a residual
understates its own error's spread. HC2 divides $e_i^2$ by $1 - h_{ii}$,
which removes that bias exactly when the variances are equal. HC3 divides by
$(1 - h_{ii})^2$, a jackknife approximation that errs on the conservative
side. The following
simulation fits a line to 50 points whose error standard deviation grows as
$0.3x^2$. It records how often the nominal 95% interval for the slope covers
the true slope, using each variance estimate.

```python
import numpy as np
from scipy import stats
rng = np.random.default_rng(1)
n, reps, beta = 50, 20000, 2.0
x = np.linspace(0.5, 10, n); X = np.c_[np.ones(n), x]
XtXi = np.linalg.inv(X.T @ X); h = np.einsum("ij,jk,ik->i", X, XtXi, X)
tc = stats.t.isf(0.025, n - 2); hits = np.zeros(3)
for _ in range(reps):
    y = 1 + beta * x + rng.normal(0, 0.3 * x**2)     # spread grows with x
    b = XtXi @ X.T @ y; e = y - X @ b
    classic = e @ e / (n - 2) * XtXi[1, 1]
    meat = lambda w: XtXi @ (X.T * w) @ X @ XtXi      # sandwich (X'X)^-1 X'WX (X'X)^-1
    hc0, hc3 = meat(e**2)[1, 1], meat(e**2 / (1 - h)**2)[1, 1]
    hits += [abs(b[1] - beta) <= tc * np.sqrt(v) for v in (classic, hc0, hc3)]
print("coverage: classical %.3f  HC0 %.3f  HC3 %.3f" % tuple(hits / reps))
```

The run reports coverage of about $0.885$ for the classical interval,
$0.927$ for HC0, and $0.942$ for HC3. The classical formula fails because the
largest errors sit at the largest $x$, exactly where the points have the
most pull on the slope, and a single pooled $\hat\sigma^2$ averages that
away. The sandwich estimator repairs most of the damage. The leverage
correction repairs most of the rest at this sample size.

**One influential point.** Take $x = 1, 2, 3, 4, 5$ with
$y = 2.1, 3.9, 6.2, 7.8, 10.1$, which sit close to $y = 2x$. The fitted slope
is $1.99$. Add a sixth point at $(15, 12)$, far to the right and well below
the line's prediction of about 30. In simple regression the leverage has the
closed form

$$h_{ii} = \frac{1}{n} + \frac{(x_i - \bar x)^2}{S_{xx}}$$

and the sixth point has $h_{66} = 0.936$: it sits so far from $\bar x = 5$
that it nearly decides the slope alone. The slope falls to $0.61$. The
point's own residual is only $-1.15$, smaller than four of the other five,
because the line has moved to meet it. A residual plot would not flag it.
Cook's distance,

$$D_i = \frac{e_i^2}{p\,\hat\sigma^2}\cdot\frac{h_{ii}}{(1 - h_{ii})^2}$$

combines the two and returns $D_6 = 29.0$, against at most $0.34$ for the
others. The factor $(1 - h_{ii})^{-2}$ is what exposes a point that hides
its own residual.

## A complete two-predictor analysis

Return to the ten flats of the school deep dive: rent $y$ in thousands of
rupees, area $x_1$ in square metres, and distance to the metro $x_2$ in
kilometres. The following code fits the model with $p = 3$ columns, prints
each coefficient with its standard error and $t$ statistic, and computes the
overall $F$ test and the two intervals at $x_1 = 70$, $x_2 = 1$.

```python
import numpy as np
from scipy import stats
area = np.array([40, 65, 50, 70, 55, 85, 60, 90, 75, 100.])
dist = np.arange(1, 11) * 0.5
rent = np.array([13, 18, 14, 18, 12, 19, 12, 19, 13, 19.])
X = np.c_[np.ones(10), area, dist]; n, p = X.shape
XtXi = np.linalg.inv(X.T @ X); b = XtXi @ X.T @ rent
e = rent - X @ b; s2 = e @ e / (n - p); se = np.sqrt(s2 * np.diag(XtXi))
print("b", b.round(3), "se", se.round(4), "t", (b / se).round(2))
sst = ((rent - rent.mean())**2).sum()
F = ((sst - e @ e) / (p - 1)) / s2
print("F", round(F, 1), "p-value", stats.f.sf(F, p - 1, n - p))
x0 = np.array([1, 70, 1.0]); h0 = x0 @ XtXi @ x0; tc = stats.t.isf(0.025, n - p)
print("fit", x0 @ b, "CI half", tc * np.sqrt(s2 * h0), "PI half", tc * np.sqrt(s2 * (1 + h0)))
```

The output, rounded, is collected in the following table.

| Term | Estimate | Standard error | $t$ on 7 df | Two-sided p-value |
|---|---|---|---|---|
| Intercept | 3.557 | 0.688 | 5.17 | 0.0013 |
| Area | 0.263 | 0.0143 | 18.43 | $3 \times 10^{-7}$ |
| Distance | $-2.182$ | 0.177 | $-12.29$ | $5 \times 10^{-6}$ |

Here $\text{RSS} = 1.713$ on $7$ degrees of freedom, so $\hat\sigma = 0.495$,
and $\text{SST} = 88.1$, so $R^2 = 0.981$ and $R^2_{\text{adj}} = 0.975$. The
overall test of
$H_0: \beta_1 = \beta_2 = 0$ has

$$F = \frac{(88.1 - 1.713)/2}{1.713/7} = 176.6 \quad \text{on } (2, 7) \text{ degrees of freedom}$$

far beyond the 5% critical value of $4.74$.

**The intervals.** At $\mathbf x_0 = (1, 70, 1)^\top$ the fitted rent is
$19.78$. The quadratic form is
$h_0 = \mathbf x_0^\top (X^\top X)^{-1}\mathbf x_0 = 0.524$, and
$t_{7, 0.025} = 2.365$. So

$$\text{CI: } 19.78 \pm 2.365 \times 0.495\sqrt{0.524} = 19.78 \pm 0.85, \qquad \text{PI: } 19.78 \pm 2.365 \times 0.495\sqrt{1.524} = 19.78 \pm 1.44$$

The confidence interval for the mean rent of such flats runs from about
₹18,900 to ₹20,600. The prediction interval for one such flat runs from about
₹18,300 to ₹21,200.

**Why $h_0$ is so large here.** Neither 70 square metres nor 1 kilometre is
unusual on its own. Both lie inside the observed ranges. But in these data,
flats near the metro are small, so a 70 square metre flat at 1 kilometre sits
away from the cloud of $(x_1, x_2)$ pairs. At the centre of the data,
$(69, 2.75)$, the same quadratic form is $0.10 = 1/n$, and the confidence
half-width shrinks to $0.37$. Extrapolation in a multiple regression is a
question about the joint pattern of the inputs, not about each one
separately, and $h_0$ is the number that measures it.

This model returns in [generalised linear models](/book/23-generalised-linear-models),
where each fitting step is a weighted version of this least-squares problem.
The variance inflation factor returns in
[model selection and regularisation](/book/25-model-selection-and-regularisation),
where ridge regression trades a little bias for a smaller one.

## Further reading

- [Shalizi, CMU 36-401 Modern Regression](https://www.stat.cmu.edu/~cshalizi/mreg/15/).
  Lecture notes that derive every result on this page in matrix form, with
  a long treatment of diagnostics and what regression coefficients do and do
  not mean.
- [Penn State STAT 501, Regression Methods](https://online.stat.psu.edu/stat501/).
  Worked examples of the general linear $F$ test, variance inflation
  factors, leverage, and Cook's distance.
- [MIT OCW 18.650 Statistics for Applications](https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/).
  The linear regression lectures give the matrix derivation and the
  distribution theory at a first-course level.
- [White (1980)](https://doi.org/10.2307/1912934). The paper that introduced
  the sandwich estimator for unequal error variances, and a test for them.
