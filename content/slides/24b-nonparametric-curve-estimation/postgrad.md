---
title: Nonparametric curve estimation
subtitle: Smoothers, bandwidths, and the rate nobody can beat
notes: |
  Every estimator so far had a handful of parameters. Today the unknown is a whole function, and we ask how to estimate it from smoothness alone, how to tune the estimate, and how fast any method can possibly learn it.
---

# Introduction

From parameters to functions.

Note:
This section states the problem, recalls the five facts we build on, and lays out the route from densities to regression to the limits of the whole enterprise.

### Estimating a whole curve {#hook}

- Earlier estimators converged at rate $n^{-1/2}$ for finitely many numbers
- Here the unknown is a density $f$ or a regression function $m$
- The only assumption is **smoothness**
- Every estimator has a smoothing parameter trading bias against variance

> [!QUESTION] Why not fit a normal and be done?
> A normal has one peak and symmetric tails by construction, so it can't reveal a second mode or a skew you didn't expect.

Note:
Open with the hospital example from the chapter opening: ages at first symptom, and the question of whether there are one or two peaks. A parametric fit answers a different question from the one asked. The price of dropping the shape is that we learn more slowly than root-n, and the chapter is about exactly how much more slowly, and why no cleverness can fix it.

### What you already know {#already-know book=s-what-you-already-know}

- $\operatorname{MSE} = \operatorname{bias}^2 + \operatorname{Var}$
- Taylor's theorem with remainder, and dominated convergence
- Minimax risk $\inf_{\hat\theta}\sup_\theta R(\theta, \hat\theta)$
- Reusing the sample judges a procedure, as the bootstrap does
- $\mathrm{KL}(N(a,\sigma^2), N(b,\sigma^2)) = (a-b)^2/(2\sigma^2)$

Note:
Each of these returns. The bias-variance split drives every bandwidth calculation. Taylor expansion produces every bias formula. Minimax risk from chapter 13 becomes the benchmark at the end. Reusing the sample, as the bootstrap did, returns as leave-one-out cross-validation for choosing the bandwidth. The Gaussian divergence formula is the one computation inside the lower-bound proof.

### The road ahead {#roadmap}

The talk moves from building estimators to proving their limits.

```mermaid
flowchart LR
  A["Histograms and kernels"] --> B["Choosing the bandwidth"]
  B --> C["Local regression and splines"]
  C --> D["Curse of dimensionality"]
  D --> E["Minimax lower bounds"]
```

Note:
We start with density estimation because the algebra is cleanest. We then pick the bandwidth from data. Regression brings local linear fits and splines. Finally we see that dimension destroys the rate, and that over a smoothness class no estimator can beat the rate our kernels achieve.

# Density estimation

Note:
This section builds the histogram and the kernel density estimate, derives their risk, and compares them on one worked example.

## Histograms

### The histogram and its risk {#histogram book=s-histograms-and-their-risk}

- $\hat f(x) = \nu_j/(nh)$ on bin $B_j$ of width $h$
- Variance about $f(x)/(nh)$; bias of order $h f'(x)$

$$\operatorname{MISE}(h) \approx \frac{1}{nh} + \frac{h^2}{12}R(f'), \qquad R(g) = \int g^2$$

- Optimum $h^* \asymp n^{-1/3}$, MISE of order $n^{-2/3}$
- Normal reference: $h^* = 3.49\,\sigma n^{-1/3}$

Note:
The count in a bin is binomial, which gives the variance. The bias comes from the histogram being flat across a bin while the density tilts, so it is first order in h. Squared, that gives h squared, and balancing against one over n h gives the cube root. Keep this n to the minus two thirds in mind; the kernel estimate beats it.

## Kernels

### The kernel density estimator {#kde book=s-kernel-density-estimation}

Centre a bump on each observation instead of fixing bins:

$$\hat f_h(x) = \frac{1}{nh}\sum_{i=1}^n K\!\left(\frac{x - X_i}{h}\right)$$

- $K$ a symmetric density, $\mu_2(K) = \int u^2K$, $R(K) = \int K^2$
- $h$ is the bandwidth

> [!QUESTION] Does the shape of $K$ matter?
> Little. Gaussian needs about 5% more data than the optimal Epanechnikov kernel. The bandwidth matters far more.

Note:
The histogram's trouble is that bin edges sit at arbitrary places. Centring a bump at each data point removes that arbitrariness, and symmetry of the bump will kill the first-order bias term. The kernel efficiency number comes from comparing the constant square root of mu two times R of K across kernels.

### Bias and variance {#kde-bias-variance book=s-kernel-density-estimation}

If $f''$ is continuous and square-integrable, $h \to 0$, $nh \to \infty$:

$$\mathbb{E}\hat f_h(x) - f(x) = \tfrac12h^2\mu_2 f''(x) + o(h^2)$$

$$\operatorname{Var}\hat f_h(x) = \frac{f(x)R(K)}{nh} + o\!\left(\frac{1}{nh}\right)$$

- The proof: $\mathbb{E}\hat f_h(x) = \int K(u)f(x - hu)\,du$, then Taylor-expand
- Symmetry of $K$ kills the first-order term

Note:
Do the substitution on the board. The zeroth-order term gives f of x because K integrates to one. The first-order term is minus h f prime times the integral of u K, which is zero by symmetry. The second-order term is the bias. For the variance, one term has second moment of order one over h, and averaging n of them divides by n. Bias is driven by curvature, and variance is high where the density is high.

### The bias-variance balance {#amise book=s-kernel-density-estimation}

$$\operatorname{AMISE}(h) = \frac{h^4}{4}\mu_2^2R(f'') + \frac{R(K)}{nh}, \qquad h^* = \left\{\frac{R(K)}{\mu_2^2R(f'')n}\right\}^{1/5}$$

```mermaid
xychart-beta
  title "N(0,1), n = 1000, Gaussian kernel (×10⁻⁴)"
  x-axis "h" [0.10, 0.15, 0.20, 0.266, 0.35, 0.45, 0.60]
  y-axis "AMISE ×10⁻⁴" 0 --> 75
  line [28.26, 19.07, 14.95, 13.25, 16.00, 27.96, 73.25]
  line [0.05, 0.27, 0.85, 2.65, 7.94, 21.69, 68.55]
```

Note:
The upper curve is the total, the lower one is the integrated squared bias, and the gap between them is the variance. The total bottoms out near h equals 0.266, where the variance is four times the squared bias, which is a general fact at the optimum. To the left, variance dominates and the estimate is wiggly. To the right, bias dominates and real features blur. The minimum AMISE is of order n to the minus four fifths.

### A worked example {#worked-example book=s-a-worked-example}

The following table compares the two estimators for $n = 1000$ draws from $N(0,1)$.

| | Kernel, Gaussian | Histogram |
|---|---|---|
| Optimal width | $h^* = 0.266$ | $h^* = 0.349$ |
| AMISE | 0.00133 | 0.00430 |
| Exact MISE at $h^*$ | 0.00103 | |

- $R(K) = 0.2821$, $R(f'') = 0.2116$, $h^* = (4/(3n))^{1/5}$

Note:
Walk through the inputs: mu two is one for the Gaussian kernel, R of K is one over two root pi, R of f double prime for a standard normal is three over eight root pi. The exact MISE, available in closed form for normal mixtures, is smaller than the asymptotic value, so the formula is conservative at this sample size.

### What the rate buys {#rate-buys book=s-a-worked-example}

- Kernel AMISE at $n = 1000$: 0.00133
- The histogram needs about **5,840** observations to match it
- The gap is the difference between $n^{-4/5}$ and $n^{-2/3}$

> [!QUESTION] Is a histogram ever the right choice?
> For a quick look, yes. For estimation, the kernel estimate wastes far less data.

> [!KEY]
> Centring a symmetric bump removes first-order bias and buys a faster rate.

Note:
The 5,840 comes from solving for the sample size at which the optimal histogram's AMISE equals 0.00133. Nearly six times the data for the same accuracy is the practical meaning of the rate difference. Histograms survive as exploratory displays because they are easy to read, not because they estimate well.

## The bandwidth

### Normal reference rules {#normal-reference book=s-choosing-the-bandwidth}

$h^*$ needs $R(f'')$, which is unknown. Substitute a normal:

- Gaussian kernel: $h = 1.06\,\hat\sigma n^{-1/5}$
- Silverman: $h = 0.9\min(S, \mathrm{IQR}/1.34)\,n^{-1/5}$, robust to heavy tails

> [!QUESTION] When does the rule fail?
> On multimodal data. Two peaks give a much larger $R(f'')$ than a normal of the same spread, so the rule oversmooths and can merge the peaks.

Note:
The 1.06 is four thirds to the one fifth. Silverman's version takes the smaller of two scale estimates, because heavy tails inflate the standard deviation without widening the bulk. Both are good starting points and both are biased towards too much smoothing whenever the density has more structure than a normal.

### Cross-validation {#lscv book=s-choosing-the-bandwidth}

$$\operatorname{CV}(h) = \int\hat f_h^2 - \frac2n\sum_{i=1}^n\hat f_{h,-i}(X_i)$$

- $\mathbb{E}\operatorname{CV}(h) = \operatorname{MISE}(h) - R(f)$ exactly
- The leave-one-out makes the cross term unbiased
- But $\hat h/h^* - 1 = O_p(n^{-1/10})$: slow and noisy

> [!WARNING]
> Unbiased is not the same as accurate. Cross-validated bandwidths vary a lot from sample to sample.

Note:
Expand the integrated squared error into three terms. The last is free of h, the first is observable, and the middle one is estimated without bias by the leave-one-out average because each X i is independent of the estimate built from the others. Hall and Marron's relative rate of n to the minus one tenth is very slow, which shows up as frequent undersmoothing.

### Plug-in {#plug-in book=s-choosing-the-bandwidth}

Estimate $R(f'')$ with a pilot estimate, then substitute.

```mermaid
flowchart LR
  A["Normal reference for pilot bandwidth"] --> B["Pilot estimate of f''"]
  B --> C["Estimate R(f'')"]
  C --> D["Plug into h* formula"]
```

- Sheather–Jones: relative rate $n^{-5/14}$, far faster than $n^{-1/10}$

Note:
The plug-in idea pushes the normal assumption one level deeper. You need a bandwidth to estimate f double prime, and you get it from a normal reference rule, but errors at that level affect the final bandwidth only weakly. That is why Sheather–Jones is far more stable than cross-validation. It is a sound default.

# Regression

Note:
This section moves from densities to regression functions, compares local constant and local linear fits, and recasts smoothing as penalised least squares.

### Nadaraya–Watson {#nw book=s-local-regression-and-boundary-bias}

$Y_i = m(X_i) + \varepsilon_i$, design density $f_X$, noise variance $\sigma^2$.

$$\hat m_{\mathrm{NW}}(x) = \frac{\sum_iK_h(x - X_i)Y_i}{\sum_iK_h(x - X_i)}$$

- A locally weighted mean: a local constant fit
- Interior variance $\sigma^2R(K)/(nhf_X(x))$
- Bias $h^2\mu_2\{\tfrac12m''(x) + m'(x)f_X'(x)/f_X(x)\}$

Note:
The variance has the same shape as for the density estimate, with f X in the denominator: fewer design points nearby means more noise. The bias has a second term that depends on the design. Where the design density slopes, more points sit on one side of x, and a local mean drifts towards that side whenever m has a slope.

### Local linear regression {#local-linear book=s-local-regression-and-boundary-bias}

Fit $a + b(X_i - x)$ by weighted least squares, return $\hat a$.

- Same interior variance as Nadaraya–Watson
- Bias $\tfrac12h^2\mu_2m''(x)$: **design-adaptive**, no $f_X$
- Weights satisfy $\sum_i\ell_i(x) = 1$ and $\sum_i\ell_i(x)(X_i - x) = 0$

> [!QUESTION] Why do the weights matter so much?
> They make the fit reproduce any straight line exactly, so only $m''$ can create bias.

Note:
The two identities follow from the fact that weighted least squares returns a line exactly when the data lie on it. Feed in m of X i equal to a line, and the estimate is exact, so the linear part of m contributes nothing. What remains is the curvature term. Local linear removes a bias term at no first-order cost in variance, which is why it is the standard choice.

### Boundary bias {#boundary book=s-local-regression-and-boundary-bias}

Design on $[0,1]$, estimate at $x = 0$: every point in the window lies on one side.

- Nadaraya–Watson bias: $h\,m'(0)\dfrac{\int_0^\infty uK}{\int_0^\infty K} + O(h^2)$
- Epanechnikov: $0.375\,h\,m'(0)$, order $h$
- Local linear: the two identities still hold, so bias stays order $h^2$

Note:
In the interior, the integral of u K over a symmetric window is zero. At the edge, only the positive half survives, so the first-order term returns, multiplied by the slope of m. For the Epanechnikov kernel the ratio is 0.1875 over 0.5, which is 0.375. Local linear weights don't rely on symmetry, so they keep the order h squared bias right up to the edge.

### Smoothing splines {#splines book=s-smoothing-splines}

$$\min_g \sum_{i=1}^n\{Y_i - g(x_i)\}^2 + \lambda\int g''(t)^2\,dt$$

- Minimiser: a natural cubic spline with knots at the distinct $x_i$
- Fitted values $\hat{\mathbf g} = S_\lambda\mathbf Y$, $S_\lambda = (I + \lambda\Omega)^{-1}$
- A ridge regression in disguise

> [!QUESTION] Why a cubic spline, of all functions?
> The natural cubic spline through any candidate's values at the knots fits equally well and has no larger penalty.

Note:
Penalising roughness is a second route to smoothness. The interpolation argument reduces an infinite-dimensional problem to a finite one. Omega is nonnegative definite and its null space holds the straight lines, which the penalty can't see. So lambda zero interpolates and lambda infinity returns the least squares line.

### Degrees of freedom and the equivalent kernel {#spline-df book=s-smoothing-splines}

- Effective degrees of freedom $\operatorname{tr}S_\lambda$ falls from $n$ to 2
- Choose $\lambda$ by GCV: $\dfrac{n^{-1}\lVert\mathbf Y - S_\lambda\mathbf Y\rVert^2}{(1 - \operatorname{tr}S_\lambda/n)^2}$
- Silverman (1984): a kernel smoother with bandwidth $\{\lambda/(nf_X(x))\}^{1/4}$
- The bandwidth widens where the design is sparse

Note:
The trace plays the role of the number of parameters in least squares, which is why GCV divides by one minus the trace over n, squared. Silverman's equivalent kernel result ties the spline back to kernel smoothing: the spline is a kernel smoother whose bandwidth adapts to the local density of design points. The penalised view also lives in a reproducing kernel Hilbert space, which the research tier picks up.

# Limits

Note:
This section asks how the rate degrades with dimension and proves that, over a smoothness class, no estimator does better than the kernel rate.

### The curse of dimensionality {#curse book=s-the-curse-of-dimensionality}

In $\mathbb{R}^d$: bias still $h^2$, variance $1/(nh^d)$, so MISE $\asymp n^{-4/(d+4)}$.

The following table gives Silverman's sample sizes for relative MSE below 0.1 at the origin, for $N(0, I_d)$ and a Gaussian kernel.

| $d$ | 1 | 2 | 3 | 5 | 7 | 10 |
|---|---|---|---|---|---|---|
| $n$ | 4 | 19 | 67 | 768 | 10,730 | 841,566 |

Note:
A window of side h holds a fraction h to the d of the data, so to keep enough points you must widen the window, and the bias grows. The table makes this concrete: a task that needs four observations in one dimension needs over eight hundred thousand in ten. The numbers come from the exact bias and variance of a Gaussian kernel estimate at the origin, minimised over the bandwidth.

### Structure is the only escape {#additive book=s-the-curse-of-dimensionality}

- Additive model: $m(\mathbf x) = \alpha + \sum_j m_j(x_j)$
- Estimated at the one-dimensional rate $n^{-4/5}$, whatever $d$ is
- The price: interactions are assumed away

> [!QUESTION] Isn't that a parametric assumption again?
> It is a structural assumption, weaker than a shape. Each $m_j$ is still a free smooth function.

Note:
The way out of the curse is always the same: assume structure that reduces the effective dimension. Additive models are the classical example, estimated by backfitting one-dimensional smoothers. The research tier shows deep networks exploiting a richer kind of structure, compositions of low-dimensional functions, for the same purpose.

### Hölder classes and the minimax rate {#minimax-rate book=s-minimax-lower-bounds-over-h-lder-classes}

$\Sigma(\beta, L)$: derivatives of order $\ell = \lceil\beta\rceil - 1$, Hölder with exponent $\beta - \ell$.

$$\inf_{\hat m}\sup_{m\in\Sigma(\beta,L)}\mathbb{E}\{\hat m(x_0) - m(x_0)\}^2 \asymp n^{-2\beta/(2\beta+d)}$$

- Upper bound: a kernel of order $\ell$ with $h \asymp n^{-1/(2\beta+d)}$
- $\beta = 2$, $d = 1$ gives $n^{-4/5}$
- Stone (1982); Ibragimov and Has'minskii

Note:
The upper bound is the bias-variance balance we already did, with bias h to the beta from a kernel whose moments vanish up to order ell. The surprise is the lower bound: no estimator of any kind, however clever, beats this rate uniformly over the class. Our kernel estimate is rate-optimal.

### Estimation is at least as hard as testing {#le-cam book=s-minimax-lower-bounds-over-h-lder-classes}

$m_0 = 0$, $m_1(x) = Lh^\beta\varphi((x - x_0)/h)$, gap $2\delta = Lh^\beta\varphi(0)$.

```mermaid
flowchart LR
  A["Bump of width h, height h^β"] --> B["Gap at x₀ ≈ h^β"]
  A --> C["KL ≈ n·h^(2β+d)"]
  C --> D["h = n^(-1/(2β+d)): KL bounded"]
  B --> E["Risk ≥ δ²·¼e^(-KL)"]
  D --> E
```

Note:
Le Cam's two-point method. The bump stays in the class because scaling width by h and height by h to the beta preserves the Hölder constant. It changes the value at x zero by order h to the beta, but it touches only about n h to the d observations, each by h to the beta, so the divergence is order n h to the 2 beta plus d. Choose h to keep that bounded, and no test separates the hypotheses. Any estimator gives a test, so its risk is at least delta squared times a constant.

### Many hypotheses for integrated risk {#assouad book=s-minimax-lower-bounds-over-h-lder-classes}

- Two hypotheses suffice for a single point
- Integrated risk: place $h^{-d}$ bumps, one per cell
- Assouad's lemma over the hypercube, or Fano over a packing
- Same rate $n^{-2\beta/(2\beta+d)}$

> [!KEY]
> Kernel smoothers with the right bandwidth are rate-optimal. Nobody beats $n^{-2\beta/(2\beta+d)}$ over the class.

Note:
For integrated loss, one bump only changes a vanishing part of the function, so you need many bumps switched on and off independently. Assouad's lemma turns that hypercube into a lower bound by summing the per-cell testing errors. Fano's inequality does the same with a well-separated subset of the hypercube. Both give the same rate as the pointwise argument.

### Where the conditions bite {#conditions-bite book=s-where-the-conditions-bite}

- A kink: Laplace density at 0 has bias $-h/\sqrt{2\pi}$, rate drops to $n^{-2/3}$
- A boundary: $\mathbb{E}\hat f_h(0) \to f(0)/2$ for a density on $[0, \infty)$
- Higher-order kernels cut bias but allow $\hat f_h < 0$
- The minimax rate is about the class, and you rarely know $\beta$

> [!WARNING]
> The $h^2$ bias needs $f''$ to exist at the point you estimate.

Note:
Each bullet is a condition from the theorems failing. The kink removes the symmetry argument because f isn't differentiable at zero. The boundary puts half the kernel's mass where there is no data, so the estimate is inconsistent at the edge; reflection or boundary kernels fix it. Higher-order kernels take negative values. And a bandwidth tuned for beta equals two wastes accuracy when the truth is smoother, which is the opening for adaptive methods.

# Summary

Note:
This section collects the ideas, the formulas, and a decision guide, and points to what comes next.

### What to remember {#summary-ideas book=s-stepping-up}

- Smoothness replaces shape; the bandwidth replaces model choice
- Kernel estimates reach $n^{-4/5}$; histograms only $n^{-2/3}$
- Local linear beats Nadaraya–Watson at boundaries and on uneven designs
- Splines are penalised least squares and adaptive kernel smoothers
- Dimension destroys the rate; structure restores it
- $n^{-2\beta/(2\beta+d)}$ is the minimax rate, and kernels attain it

Note:
These six lines are the chapter. If the audience keeps one, it should be the first: every nonparametric method has a knob that trades bias against variance, and the theory is mostly about how to turn it. The research tier asks what happens when you don't know beta, how to prove lower bounds in general, and how neural networks and diffusion models fit this picture.

### Formulas to keep {#summary-formulas}

$$h^* = \left\{\frac{R(K)}{\mu_2^2R(f'')n}\right\}^{1/5}, \qquad \operatorname{AMISE}^* = \tfrac54\{\mu_2^2R(K)^4R(f'')\}^{1/5}n^{-4/5}$$

$$\text{NW bias} = h^2\mu_2\left(\tfrac12m'' + \frac{m'f_X'}{f_X}\right), \qquad \text{local linear bias} = \tfrac12h^2\mu_2m''$$

- Normal reference: $h = 1.06\,\hat\sigma n^{-1/5}$

Note:
The first line gives the bandwidth and the risk for density estimation. The second line is the whole argument for local linear regression: one fewer bias term, at no cost in variance. The normal reference rule is the number most software prints by default.

### Choosing a smoother {#decision-guide}

The following diagram is a rough guide to picking a method.

```mermaid
flowchart TD
  A{"Density or regression?"} -->|Density| B["Kernel estimate, Sheather–Jones bandwidth"]
  A -->|Regression| C{"Boundary or uneven design?"}
  C -->|Yes| D["Local linear"]
  C -->|No| E["Local linear or smoothing spline with GCV"]
  B --> F{"d > 3?"}
  D --> F
  E --> F
  F -->|Yes| G["Impose structure: additive model"]
```

Note:
This is a default path, not a law. For densities, a kernel estimate with a plug-in bandwidth is the robust default, with reflection near a known boundary. For regression, local linear handles boundaries and uneven designs, and splines are a good alternative with GCV. Above a handful of dimensions, no unstructured smoother has enough data, so impose structure.

### What comes next {#next}

- A kernel estimate is an average of functions indexed by $h$
- Controlling such averages **uniformly** over a class is empirical process theory
- The next chapter builds that tool and uses it for M-estimators

> [!QUESTION] Why do we need uniform control?
> A data-chosen bandwidth means the estimate's behaviour must hold for every $h$ at once, not one fixed $h$.

Note:
The handover: cross-validation and plug-in pick h from the data, so any guarantee must hold simultaneously over a range of bandwidths. Uniform laws of large numbers and maximal inequalities are exactly what the next chapter on empirical processes and M-estimation develops.
