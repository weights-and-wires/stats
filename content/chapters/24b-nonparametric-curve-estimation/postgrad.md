---
tier: postgrad
minutes: 28
sources:
  - "Wasserman, All of Nonparametric Statistics, ch. 4–6"
  - "Tsybakov, Introduction to Nonparametric Estimation, ch. 1–2"
  - "Silverman, Density Estimation for Statistics and Data Analysis, ch. 3–4"
  - "Green & Silverman, Nonparametric Regression and Generalized Linear Models, ch. 2"
questions:
  - q: "Derive the order of the bias and the variance of a kernel density estimate at an interior point, and use them to find the order of the AMISE-optimal bandwidth and the resulting rate."
    a: "Write $\\mathbb{E}\\hat f_h(x) = \\int K(u) f(x - hu)\\,du$ and expand $f$ to second order. The zeroth-order term gives $f(x)$ because $K$ integrates to 1, the first-order term vanishes because $K$ is symmetric, and the second-order term gives a bias of $\\tfrac12 h^2 \\mu_2(K) f''(x)$. The estimate is an average of $n$ independent terms each with variance of order $1/h$, so its variance is $f(x)R(K)/(nh)$ to first order. Squared bias of order $h^4$ plus variance of order $1/(nh)$ is minimised at $h \\asymp n^{-1/5}$, where both are of order $n^{-4/5}$."
  - q: "Why does the Nadaraya–Watson estimator have bias of order $h$ at the edge of the design, and why doesn't local linear regression?"
    a: "At a boundary point such as $x = 0$ with design on $[0, 1]$, every observation in the window lies on one side of $x$. Nadaraya–Watson fits a local constant, so the weighted average of $m(X_i)$ picks up $m'(0)$ times the average of $X_i - x$, which is of order $h$ and no longer cancels. Local linear regression fits a line, and its weights satisfy $\\sum_i \\ell_i(x)(X_i - x) = 0$ by construction, so the first-order term vanishes on both sides and at the boundary alike, leaving bias of order $h^2$."
  - q: "What does the curse of dimensionality say about kernel density estimation in $d$ dimensions, and how large is the effect?"
    a: "With bandwidth $h$ in every coordinate, the bias stays of order $h^2$ but the variance grows to order $1/(nh^d)$, because a window of side $h$ holds a fraction $h^d$ of the data. Balancing gives $h \\asymp n^{-1/(d+4)}$ and a mean integrated squared error of order $n^{-4/(d+4)}$. For a standard normal density and a Gaussian kernel, keeping the relative mean squared error at the origin below 0.1 needs 4 observations in one dimension, 768 in five, and about 842,000 in ten."
  - q: "State the minimax rate for estimating a function in the Hölder class $\\Sigma(\\beta, L)$ on $[0,1]^d$, and name the two ingredients of the lower-bound proof."
    a: "The minimax mean squared error, at a point or integrated, is of order $n^{-2\\beta/(2\\beta+d)}$. The lower bound perturbs a base function by a bump of width $h$ and height $L h^\\beta$, which stays in the class. The first ingredient is that the two functions differ by order $h^\\beta$ at the point of interest. The second is that their data distributions have Kullback–Leibler divergence of order $n h^{2\\beta+d}$, so with $h = n^{-1/(2\\beta+d)}$ no test separates them with small error, and no estimator can then have error below order $h^{2\\beta}$."
  - q: "Why is least-squares cross-validation an unbiased guide to the MISE, and what is its weakness?"
    a: "The MISE equals $\\mathbb{E}\\int \\hat f_h^2 - 2\\,\\mathbb{E}\\int \\hat f_h f + \\int f^2$. The last term doesn't depend on $h$, and the leave-one-out average $n^{-1}\\sum_i \\hat f_{h,-i}(X_i)$ has the same expectation as $\\int \\hat f_h f$, so the criterion $\\int \\hat f_h^2 - 2n^{-1}\\sum_i \\hat f_{h,-i}(X_i)$ is unbiased for the MISE minus a constant. Its weakness is variability: the selected bandwidth converges to the optimal one only at relative rate $n^{-1/10}$, so in a given sample it can land far from the optimum, often undersmoothing."
---

The earlier chapters estimated finite-dimensional parameters, and the
estimators converged at rate $n^{-1/2}$. This tier estimates a density $f$
or a regression function $m$ under smoothness assumptions alone. You'll see
that every estimator has a smoothing parameter that trades bias against
variance, that the best trade gives a rate slower than $n^{-1/2}$, that the
rate collapses as the dimension grows, and that no estimator of any kind can
do better over a smoothness class.

## What you already know

- The mean squared error splits as $\operatorname{MSE} = \operatorname{bias}^2 + \operatorname{Var}$.
- Taylor's theorem with remainder, and dominated convergence.
- Minimax risk, $\inf_{\hat\theta}\sup_{\theta}R(\theta,\hat\theta)$, from [What makes an estimator good](/book/13-what-makes-an-estimator-good).
- Reusing the sample can judge a procedure without a model, as the bootstrap does in [Resampling and rank methods](/book/24-resampling-and-rank-methods).
- The Kullback–Leibler divergence between $N(a, \sigma^2)$ and $N(b, \sigma^2)$ is $(a-b)^2/(2\sigma^2)$.

## Histograms and their risk

Fix a bin width $h$ and bins $B_j$ of that width. The histogram is
$\hat f(x) = \nu_j/(nh)$ for $x \in B_j$, where $\nu_j$ counts the
observations in $B_j$. The count is binomial with success probability
$p_j = \int_{B_j} f$, so the variance at $x$ is about $f(x)/(nh)$. The bias
is $p_j/h - f(x)$, which is of order $h f'(x)$, because the histogram is flat
across a bin while $f$ tilts. Integrating over bins gives the following
expansion:

$$\operatorname{MISE}(h) = \mathbb{E}\int(\hat f - f)^2 \approx \frac{1}{nh} + \frac{h^2}{12}R(f'), \qquad R(g) = \int g^2.$$

The optimum is $h^* = \{6/(nR(f'))\}^{1/3}$, and the MISE there is of order
$n^{-2/3}$. For a normal density, $h^* = 3.49\,\sigma n^{-1/3}$.

## Kernel density estimation

A histogram's bias comes from centring bins at fixed places. The kernel
density estimator centres a bump on each observation instead:

$$\hat f_h(x) = \frac{1}{nh}\sum_{i=1}^n K\!\left(\frac{x - X_i}{h}\right).$$

Take $K$ to be a symmetric density with $\mu_2(K) = \int u^2 K(u)\,du$ and
$R(K)$ finite.

**Theorem.** Let $f''$ be continuous and square-integrable, $h \to 0$, and
$nh \to \infty$. At each $x$,

$$\mathbb{E}\hat f_h(x) - f(x) = \tfrac12 h^2\mu_2(K) f''(x) + o(h^2), \qquad \operatorname{Var}\hat f_h(x) = \frac{f(x)R(K)}{nh} + o\!\left(\frac{1}{nh}\right).$$

The proof is one substitution. Write
$\mathbb{E}\hat f_h(x) = \int K(u) f(x-hu)\,du$ and expand $f$ to second
order. Symmetry of $K$ kills the first-order term. The variance is
$n^{-1}\operatorname{Var}$ of one term, whose second moment is
$h^{-1}\int K^2(u) f(x-hu)\,du$. Integrating the squared bias and the
variance gives the asymptotic MISE, which is minimised in closed form:

$$\operatorname{AMISE}(h) = \frac{h^4}{4}\mu_2^2 R(f'') + \frac{R(K)}{nh}, \qquad h^* = \left\{\frac{R(K)}{\mu_2^2 R(f'')\,n}\right\}^{1/5}.$$

At $h^*$ the AMISE equals
$\tfrac54\{\mu_2^2 R(K)^4 R(f'')\}^{1/5}n^{-4/5}$. The rate $n^{-4/5}$ beats
the histogram's $n^{-2/3}$. The kernel matters little. The Epanechnikov
kernel $K(u) = \tfrac34(1-u^2)$ on $[-1,1]$ minimises the constant, and the
Gaussian kernel needs only about 5% more data for the same AMISE.

## A worked example

Take $n = 1000$ draws from $N(0,1)$ and a Gaussian kernel, so
$\mu_2 = 1$, $R(K) = 1/(2\sqrt\pi) = 0.2821$, and
$R(f'') = 3/(8\sqrt\pi) = 0.2116$. The formula gives
$h^* = (4/(3n))^{1/5} = 0.266$ and an AMISE of 0.00133. The exact MISE at
that bandwidth, computable in closed form for normal mixtures, is 0.00103,
so the asymptotic formula is conservative here. The best histogram has
$h^* = 0.349$ and an AMISE of 0.00430. To match the kernel estimate's AMISE,
the histogram needs about 5,840 observations instead of 1,000.

## Choosing the bandwidth

$h^*$ depends on $R(f'')$, which is unknown. Three answers are standard.

**The normal reference rule.** Substitute a normal $f$ with scale $\sigma$.
For a Gaussian kernel this gives $h = 1.06\,\hat\sigma n^{-1/5}$. Silverman's
rule of thumb, $h = 0.9\min(S, \mathrm{IQR}/1.34)\,n^{-1/5}$, guards against
heavy tails. Both oversmooth multimodal densities, because a density with
two peaks has a much larger $R(f'')$ than a normal of the same spread.

**Least-squares cross-validation.** Expand the integrated squared error and
drop $\int f^2$, which doesn't depend on $h$. Minimise

$$\operatorname{CV}(h) = \int \hat f_h^2 - \frac{2}{n}\sum_{i=1}^n \hat f_{h,-i}(X_i),$$

where $\hat f_{h,-i}$ leaves out $X_i$. $\mathbb{E}\operatorname{CV}(h)$
equals $\operatorname{MISE}(h) - R(f)$ exactly. Hall and Marron showed the
selected $\hat h$ satisfies $\hat h/h^* - 1 = O_p(n^{-1/10})$, which is a
slow rate and is visible as large sample-to-sample variation.

**Plug-in.** Estimate $R(f'')$ with a pilot kernel estimate of $f''$, whose
own bandwidth is chosen by a normal reference one level deeper. The
Sheather–Jones selector does this and attains relative rate $n^{-5/14}$.

## Local regression and boundary bias

Now observe $Y_i = m(X_i) + \varepsilon_i$ with $X_i$ drawn from a design
density $f_X$ and $\operatorname{Var}(\varepsilon_i \mid X_i) = \sigma^2$.
The **Nadaraya–Watson** estimator is a locally weighted mean:

$$\hat m_{\mathrm{NW}}(x) = \frac{\sum_i K_h(x - X_i)\,Y_i}{\sum_i K_h(x - X_i)}, \qquad K_h(u) = h^{-1}K(u/h).$$

**Local linear** regression fits $a + b(X_i - x)$ by weighted least squares
with weights $K_h(x - X_i)$ and returns $\hat m(x) = \hat a$. At an interior
point both have variance $\sigma^2 R(K)/(nhf_X(x))$, but their biases differ:

$$\text{NW: } h^2\mu_2\left(\tfrac12 m''(x) + \frac{m'(x)f_X'(x)}{f_X(x)}\right), \qquad \text{local linear: } \tfrac12 h^2\mu_2\, m''(x).$$

Local linear bias is **design-adaptive**: it doesn't depend on $f_X$. The
reason is algebraic. Local linear is a linear smoother,
$\hat m(x) = \sum_i \ell_i(x) Y_i$, with weights satisfying
$\sum_i \ell_i(x) = 1$ and $\sum_i \ell_i(x)(X_i - x) = 0$. It reproduces
straight lines exactly, so only $m''$ contributes bias. At a boundary the
NW weights lose their symmetry. With design on $[0,1]$ and $x = 0$, the NW
bias is $h\,m'(0)\int_0^\infty uK/\int_0^\infty K + O(h^2)$, which is
$0.375\,h\,m'(0)$ for the Epanechnikov kernel. The local linear weights
still satisfy both identities, so its boundary bias stays of order $h^2$.

## Smoothing splines

A different route to smoothness penalises roughness directly. Minimise

$$\sum_{i=1}^n \{Y_i - g(x_i)\}^2 + \lambda\int g''(t)^2\,dt$$

over twice-differentiable $g$. The minimiser is a natural cubic spline with
knots at the distinct $x_i$. The proof replaces any candidate $g$ by the
natural cubic spline interpolating its values at the knots, which has the
same fit and no larger penalty. When the $x_i$ are distinct, the problem then becomes finite-dimensional
and has the ridge-type solution $\hat{\mathbf g} = S_\lambda \mathbf Y$,
with $S_\lambda = (I + \lambda \Omega)^{-1}$ for a fixed nonnegative
definite $\Omega$ whose null space holds the straight lines. The **effective
degrees of freedom** $\operatorname{tr}S_\lambda$ falls from $n$ at
$\lambda = 0$ to 2 as $\lambda \to \infty$. Choose $\lambda$ by generalised
cross-validation,
$\operatorname{GCV}(\lambda) = n^{-1}\lVert \mathbf Y - S_\lambda \mathbf Y\rVert^2/(1 - \operatorname{tr}S_\lambda/n)^2$.

Silverman (1984) showed the spline is asymptotically a kernel smoother with
local bandwidth $h(x) = \{\lambda/(nf_X(x))\}^{1/4}$. The spline therefore
adapts its bandwidth to the design density. The objective is also a
regularised least-squares problem in a reproducing kernel Hilbert space,
which is the bridge the research tier uses.

## The curse of dimensionality

In $\mathbb{R}^d$ with bandwidth $h$ in each coordinate, a window holds a
fraction of order $h^d$ of the data. The bias stays of order $h^2$, the
variance grows to order $1/(nh^d)$, and the balance gives
$h \asymp n^{-1/(d+4)}$ and $\operatorname{MISE} \asymp n^{-4/(d+4)}$. The
following table holds Silverman's calculation for a standard normal density
and a Gaussian kernel. It gives the sample size needed to bring the
relative mean squared error at the origin below 0.1:

| $d$ | 1 | 2 | 3 | 5 | 7 | 10 |
|---|---|---|---|---|---|---|
| $n$ | 4 | 19 | 67 | 768 | 10,730 | 841,566 |

Structure is the only escape. An additive model
$m(\mathbf x) = \alpha + \sum_j m_j(x_j)$ is estimated at the
one-dimensional rate $n^{-4/5}$ whatever $d$ is.

## Minimax lower bounds over Hölder classes

Let $\Sigma(\beta, L)$ hold the functions on $[0,1]^d$ whose partial
derivatives of order $\ell = \lceil\beta\rceil - 1$ exist and are Hölder
with exponent $\beta - \ell$ and constant $L$.

**Theorem (Stone, 1982; Ibragimov and Has'minskii).** In regression with
Gaussian noise, or in density estimation, the minimax risk over
$\Sigma(\beta, L)$ satisfies

$$\inf_{\hat m}\sup_{m \in \Sigma(\beta,L)}\mathbb{E}\{\hat m(x_0) - m(x_0)\}^2 \asymp n^{-2\beta/(2\beta+d)},$$

and the same rate holds for the integrated squared error. A kernel of order
$\ell$ with $h \asymp n^{-1/(2\beta+d)}$ attains the rate, so the upper bound
is the bias-variance balance from earlier. For $\beta = 2$ and $d = 1$, the
rate is the familiar $n^{-4/5}$.

The lower bound reduces estimation to testing, Le Cam's two-point method.
Take $m_0 = 0$ and $m_1(x) = Lh^\beta\varphi((x-x_0)/h)$ for a fixed smooth
bump $\varphi$, which lies in the class. The two values at $x_0$ differ by
$2\delta = Lh^\beta\varphi(0)$. With noise variance $\sigma^2$, the
divergence between the two data distributions is
$K = \sum_i m_1(x_i)^2/(2\sigma^2) \asymp nh^{2\beta+d}$. Any estimator
defines a test that picks the closer hypothesis, so

$$\max_{j=0,1}\mathbb{E}_j\{\hat m(x_0) - m_j(x_0)\}^2 \ge \delta^2\cdot\tfrac14 e^{-K}.$$

Choosing $h = n^{-1/(2\beta+d)}$ keeps $K$ bounded and gives
$\delta^2 \asymp n^{-2\beta/(2\beta+d)}$. The integrated bound needs many
hypotheses at once: place $h^{-d}$ bumps and apply Assouad's lemma, or Fano's
inequality to a large well-separated subset of the hypercube.

## Where the conditions bite

**A kink costs a power of $h$.** The $h^2$ bias needs $f''$ to exist. For
the Laplace density $\tfrac12 e^{-|x|}$, the bias at 0 with a Gaussian
kernel is $-h/\sqrt{2\pi} + O(h^2)$, so the pointwise rate there drops to
$n^{-2/3}$.

**Boundaries break the kernel density estimate.** For a density on
$[0,\infty)$ with $f(0) > 0$, a symmetric kernel puts half its mass below
zero, and $\mathbb{E}\hat f_h(0) \to f(0)/2$. The estimate is inconsistent
at the edge. Reflection, boundary kernels, or local polynomial density
estimates fix this.

**Higher-order kernels trade one problem for another.** A kernel with
vanishing second moment reduces bias to $O(h^4)$ when $f$ has four
derivatives, but it takes negative values, so $\hat f_h$ can be negative.

**The minimax rate is about a class, not your function.** The $n^{-4/5}$
rate is the worst case over $\Sigma(2, L)$. A bandwidth tuned for $\beta = 2$
is suboptimal when the truth is smoother, and you rarely know $\beta$.

## Stepping up

Everything here assumed the smoothness $\beta$ was known when you chose $h$.
The research tier asks what happens when it isn't. Lepski's method picks
the bandwidth from the data and loses at most a logarithmic factor. Le Cam,
Fano, and Assouad become general tools for proving that no method can do
better. Gaussian processes and reproducing kernel Hilbert spaces recast
smoothing splines as Bayesian and kernel methods. Deep networks become
nonparametric estimators with rates that escape the curse of dimensionality
under compositional structure. Score estimation for diffusion models turns
out to be density estimation in disguise.
