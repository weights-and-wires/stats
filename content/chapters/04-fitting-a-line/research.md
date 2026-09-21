---
tier: research
minutes: 15
sources:
  - "Bartlett, Long, Lugosi, and Tsigler (2020), Benign overfitting in linear regression"
  - "Hastie, Montanari, Rosset, and Tibshirani (2022), Surprises in high-dimensional ridgeless least squares interpolation"
  - "Pearce and Song (2024), Reconciling Kaplan and Chinchilla scaling laws"
questions:
  - q: "Why does SST = SSR + SSE hold exactly, with no approximation, however the design matrix is chosen?"
    a: "The identity follows from a single fact: the normal equations force the residual vector $e$ to be orthogonal to the column space of $X$, which contains both the fitted values $\\hat y$ and the vector $\\bar y\\mathbf{1}$. Once $\\hat y - \\bar y\\mathbf{1}$ and $e$ are orthogonal legs of a right triangle whose hypotenuse is $y - \\bar y\\mathbf{1}$, the Pythagorean theorem in $\\mathbb{R}^n$ delivers the identity directly. It is geometry, not an approximation that happens to hold well, which is why it survives unchanged from two predictors to two thousand."
  - q: "Why does the classical Gauss-Markov guarantee stop being the relevant question once the number of predictors is comparable to the sample size?"
    a: "Gauss-Markov compares $\\hat\\beta$ to other linear unbiased estimators for a fixed, finite number of parameters as $n$ grows, and it says nothing about what happens as the parameter count $p$ grows alongside $n$. Once $p/n$ converges to a constant $\\gamma > 0$, $X^\\top X$ becomes ill-conditioned, the least squares solution can interpolate the training data exactly, and the object of interest shifts from \"is this estimator optimal among unbiased ones\" to \"what is its exact prediction risk,\" a question that needs random matrix theory rather than the classical finite-dimensional argument."
  - q: "State the attenuation result for a predictor measured with error, and explain in one sentence why collecting more data does not fix it."
    a: "With $W = X + U$ observed in place of $X$, where $U$ has mean zero, variance $\\sigma_u^2$, and is independent of $X$ and the regression error, the least squares slope converges to $\\beta_1 \\cdot \\sigma_X^2/(\\sigma_X^2 + \\sigma_u^2)$, strictly closer to zero than $\\beta_1$. More data shrinks the sampling variability around that limit but does nothing to the limit itself, because the attenuation is a bias term set by the measurement error's variance, exactly the bias-does-not-shrink-with-$n$ distinction the first chapter of this book introduced for sampling."
  - q: "A scaling-law paper fits $L(N) = aN^{-\\alpha}$ on a log-log plot and reports $\\alpha$ with no confidence interval. What is the concrete concern?"
    a: "The fit is an ordinary regression over a limited range of model sizes, and several power-law-like functional forms can track the observed points closely in-range while diverging sharply once extrapolated past them, the same extrapolation risk the school tier raised for a single fitted line. Without a confidence interval or a sensitivity check across functional forms, a reader cannot tell whether two papers' differing exponents reflect a genuine difference in scaling behaviour or an artefact of how each one fit its curve — which is exactly what Pearce and Song (2024) traced the Kaplan-versus-Chinchilla exponent disagreement to."
---

The classical theory of a fitted line is closed: Gauss-Markov, the
projection geometry, and the exact and asymptotic distributions of
$\hat\beta$ are settled results with textbook proofs, unchanged since the
mid-twentieth century. What is not settled is what happens to that same
least squares criterion once the assumptions the classical theory leans on
— a fixed, modest number of parameters, more observations than unknowns — no
longer hold, and once the same $\lVert y - X\beta\rVert^2$ minimisation is
run inside a neural network with far more parameters than data points.

## What is settled

Under $\mathbb{E}[\varepsilon] = 0$, $\operatorname{Cov}(\varepsilon) = \sigma^2 I$,
and $X$ of full column rank, $\hat\beta = (X^\top X)^{-1}X^\top y$ is the
best linear unbiased estimator of $\beta$, and this holds without assuming
$\varepsilon$ is normal. The identity SST = SSR + SSE is exact geometry, a
Pythagorean theorem for the fitted and residual vectors, not an
approximation. $R^2$ is the squared cosine of the angle between the centred
response and its projection. A predictor measured with error attenuates the
fitted slope towards zero by a factor that depends only on the noise
variance, and no amount of additional data removes that attenuation. None of
this moves.

## Open questions

**The exact prediction risk of least squares once $p$ is comparable to $n$.**
Classical asymptotics fix $p$ and send $n \to \infty$. In the proportional
regime, where the parameter count $p$ and sample size $n$ grow together so
that $p/n \to \gamma$, the minimum-norm least squares solution can
interpolate the training data exactly, and its risk as a function of
$\gamma$ traces a double-descent curve rather than the textbook U-shape.
Hastie, Montanari, Rosset, and Tibshirani's
["Surprises in high-dimensional ridgeless least squares interpolation"](https://arxiv.org/abs/1903.08560)
(2022) derives the exact asymptotic risk across this regime using random
matrix theory, and open work asks how much of the exact formula survives
once the covariates stop being Gaussian.

**Which covariance geometry makes an interpolating fit benign.** A least
squares fit with zero training error should, by the classical
bias-variance trade-off, generalise badly. It frequently does not.
Bartlett, Long, Lugosi, and Tsigler's
["Benign overfitting in linear regression"](https://www.pnas.org/doi/10.1073/pnas.1907378117)
(2020) characterises exactly which covariance spectra let an interpolating
solution still generalise well, using an effective-rank condition rather
than a raw parameter count, and the open question is how far that
characterisation extends beyond linear and kernel models.

**Extending exact high-dimensional risk theory beyond plain least squares.**
The random matrix tools that deliver an exact risk formula for ordinary
least squares do not automatically transfer to structured variants. Green
and Romanov's
["The high-dimensional asymptotics of principal component regression"](https://arxiv.org/abs/2405.11676)
(2024) shows that sample principal components can fail to recover a
population's low-dimensional structure once $p/n$ stays bounded away from
zero, and computes the exact risk of PCR in that regime using
multi-resolvent trace methods. Each structured estimator — ridge, PCR,
random features — needs its own bespoke derivation today.

**Whether published scaling-law regressions carry honest uncertainty.**
A scaling law is a regression of loss on model size and data size, fit on a
log-log plot from a modest number of training runs. Kaplan and
colleagues' ["Scaling laws for neural language models"](https://arxiv.org/abs/2001.08361)
(2020) and Hoffmann and colleagues' ["Training compute-optimal large
language models"](https://arxiv.org/abs/2203.15556) (2022) fit different
exponents from similar data, and Pearce and Song's
["Reconciling Kaplan and Chinchilla scaling laws"](https://arxiv.org/abs/2406.12907)
(2024) traces the disagreement to a specific methodological choice in how
each paper fit its curve, rather than to a real difference in how language
models scale. Whether the field's published exponents would survive
standard regression diagnostics — confidence intervals, residual checks,
out-of-range validation — is open, because almost nobody reports them.

## How to think about this

The recurring move in this area is to name one specific estimator — plain
least squares, ridge, principal component regression, the first layer of a
two-layer network — and ask for its exact asymptotic risk as a function of
the aspect ratio $\gamma = p/n$, the signal strength, and the covariance
spectrum of the design, rather than settling for a rate. You start from the
resolvent $(\hat\Sigma - zI)^{-1}$ of the sample covariance $\hat\Sigma$ and
replace it with a deterministic equivalent, a non-random matrix that
behaves like the resolvent in expectation up to vanishing error, which turns
a random optimisation problem into calculus. A formula earns its place in
the literature only after you check whether it is universal: does it survive
swapping Gaussian design for sub-Gaussian or heavy-tailed covariates, or was
the Gaussian assumption load-bearing.

Outside the high-dimensional-asymptotics literature, the discipline is
plainer and equally absent from most applied work: treat a fitted curve,
including a scaling law, as an ordinary regression with a functional form
that was chosen, not derived, and ask what a different plausible form would
have predicted over the same range and beyond it. A result becomes
publishable in this area when it delivers an exact formula rather than a
rate, or when it proves a matching lower bound showing no estimator, however
clever, can do better — a statement that retires an entire line of proposed
fixes rather than adding one more to the pile.

## In modern machine learning

The least squares problem this chapter built from eight data points is the
one setting in which several deep learning phenomena were first proved
rather than only observed.

**Interpolation and double descent.** Belkin, Hsu, Ma, and Mandal's
["Reconciling modern machine-learning practice and the classical
bias-variance trade-off"](https://arxiv.org/abs/1812.11118) (2019)
documents that test error, plotted against model capacity, rises near the
point where a model first fits its training data exactly and falls again
beyond it — the double-descent curve. Linear least squares is the case
where this curve, and the covariance condition that makes the descent
benign rather than catastrophic, has an exact proof rather than an
empirical plot, in Bartlett and colleagues (2020) and Hastie and colleagues
(2022) above.

**A hard rank constraint as classical shrinkage.** Hu and colleagues'
["LoRA: low-rank adaptation of large language models"](https://arxiv.org/abs/2106.09685)
(2021) restricts a fine-tuning weight update to a low-rank factorisation.
The classical object behind the technique is the same one this chapter
built: a linear model, here on the update rather than on the original
weights, with a constraint imposed to control variance at the cost of a
little bias, in the spirit of ridge regression's shrinkage rather than its
literal formula.

**Linear probes as regression on frozen features.** Alain and Bengio's
["Understanding intermediate layers using linear classifier probes"](https://arxiv.org/abs/1610.01644)
(2016) fits a linear model from a network's intermediate representation to
the label of interest, holding the network fixed, and reads the fit quality
as a measure of how linearly separable the representation already is at
that depth. A probe is a least squares or logistic regression problem, and
its $R^2$ or accuracy answers the same question this chapter's $R^2$
answers: how much of the target's variation is captured by a linear
function of what you have.

**Scaling laws as regression with a chosen functional form.** Kaplan and
colleagues (2020) and Hoffmann and colleagues (2022), discussed above,
turn training runs at different sizes into a log-log regression, and the
functional form $L(N) = aN^{-\alpha} + c$ is a modelling choice rather than
a derived law, which is exactly why two careful papers can fit different
exponents from related data.

## Where to start reading

- Bartlett, Long, Lugosi, and Tsigler,
  ["Benign overfitting in linear regression"](https://www.pnas.org/doi/10.1073/pnas.1907378117)
  (2020). The covariance condition that separates benign interpolation from
  catastrophic overfitting, proved for the linear case.
- Hastie, Montanari, Rosset, and Tibshirani,
  ["Surprises in high-dimensional ridgeless least squares interpolation"](https://arxiv.org/abs/1903.08560)
  (2022). The exact risk curve for least squares as $p/n$ crosses the
  interpolation threshold.
- Belkin, Hsu, Ma, and Mandal,
  ["Reconciling modern machine-learning practice and the classical bias-variance trade-off"](https://arxiv.org/abs/1812.11118)
  (2019). Where double descent enters the literature as an empirical curve
  that the linear case would later let researchers prove.
- Green and Romanov,
  ["The high-dimensional asymptotics of principal component regression"](https://arxiv.org/abs/2405.11676)
  (2024). What the proportional regime does to a structured variant of
  least squares.
- Hu, Shen, Wallis, Allen-Zhu, Li, Wang, Wang, and Chen,
  ["LoRA: low-rank adaptation of large language models"](https://arxiv.org/abs/2106.09685)
  (2021). A rank constraint on a linear update, playing the role ridge
  regression plays here.
- Alain and Bengio,
  ["Understanding intermediate layers using linear classifier probes"](https://arxiv.org/abs/1610.01644)
  (2016). Fitting this chapter's regression on top of a frozen network to
  read off what it has learned.
- Pearce and Song,
  ["Reconciling Kaplan and Chinchilla scaling laws"](https://arxiv.org/abs/2406.12907)
  (2024). A case study in how sensitive a published regression fit is to
  the fitting procedure behind it.
