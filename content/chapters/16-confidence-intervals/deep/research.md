---
tier: research
minutes: 29
sources:
  - title: "Howard, Ramdas, McAuliffe, and Sekhon (2018), Time-uniform, nonparametric, nonasymptotic confidence sequences"
    url: "https://arxiv.org/abs/1810.08240"
  - title: "Waudby-Smith and Ramdas (2020), Estimating means of bounded random variables by betting"
    url: "https://arxiv.org/abs/2010.09686"
  - title: "Angelopoulos and Bates (2021), A gentle introduction to conformal prediction and distribution-free uncertainty quantification"
    url: "https://arxiv.org/abs/2107.07511"
  - title: "Barber, Candès, Ramdas, and Tibshirani (2019), The limits of distribution-free conditional predictive inference"
    url: "https://arxiv.org/abs/1903.04684"
  - title: "Gibbs, Cherian, and Candès (2023), Conformal prediction with conditional guarantees"
    url: "https://arxiv.org/abs/2305.12616"
  - title: "Lee, Sun, Sun, and Taylor (2013), Exact post-selection inference, with application to the lasso"
    url: "https://arxiv.org/abs/1311.6238"
  - title: "Fithian, Sun, and Taylor (2014), Optimal inference after model selection"
    url: "https://arxiv.org/abs/1410.2597"
  - title: "Kivaranovic and Leeb (2018), On the length of post-model-selection confidence intervals conditional on polyhedral constraints"
    url: "https://arxiv.org/abs/1803.01665"
  - title: "Berk, Brown, Buja, Zhang, and Zhao (2013), Valid post-selection inference, Annals of Statistics"
    url: "https://doi.org/10.1214/12-AOS1077"
  - title: "Leiner, Duan, Wasserman, and Ramdas (2021), Data fission: splitting a single data point"
    url: "https://arxiv.org/abs/2112.11079"
  - title: "Angelopoulos, Bates, Fannjiang, Jordan, and Zrnic (2023), Prediction-powered inference"
    url: "https://arxiv.org/abs/2301.09633"
  - title: "Angelopoulos, Duchi, and Zrnic (2023), PPI++: efficient prediction-powered inference"
    url: "https://arxiv.org/abs/2311.01453"
  - title: "Ramdas and Wang (2024), Hypothesis testing with e-values"
    url: "https://arxiv.org/abs/2410.23614"
  - title: "Waudby-Smith, Arbour, Sinha, Kennedy, and Ramdas (2021), Time-uniform central limit theory and asymptotic confidence sequences"
    url: "https://arxiv.org/abs/2103.06476"
  - title: "Tian and Taylor (2015), Selective inference with a randomized response"
    url: "https://arxiv.org/abs/1507.06739"
  - title: "Zrnic and Candès (2023), Cross-prediction-powered inference"
    url: "https://arxiv.org/abs/2309.16598"
---

The core research tier named three relaxations of the classical interval:
no fixed sample size, no parametric target, and no target fixed before the
data. This page works each one through with its proof technique and a
computed instance, then does the same for the machine learning use that
touches all three: building an interval for a population quantity from a
small labelled sample and a large pile of model predictions. It closes with a
map of who established what and the open problems stated precisely. Papers
linked to arXiv are dated by their arXiv year throughout.

## Ville's inequality and the normal-mixture confidence sequence

**Lemma (Ville).** If $(M_n)_{n \ge 0}$ is a nonnegative supermartingale
with $M_0 = 1$, then $P(\exists n : M_n \ge 1/\alpha) \le \alpha$.

*Proof.* Let $\tau$ be the first $n$ with $M_n \ge 1/\alpha$. Optional stopping
at the bounded time $\tau \wedge N$ gives
$1 \ge \mathbb{E}[M_{\tau \wedge N}] \ge \alpha^{-1}P(\tau \le N)$, and letting
$N \to \infty$ finishes it. $\square$

That is Markov's inequality made time-uniform, and it is the whole engine.
To build a confidence sequence, find for each candidate $\mu$ a nonnegative
martingale that has mean one when $\mu$ is true, and keep the $\mu$ whose
martingale has not crossed $1/\alpha$.

A worked instance: $X_i \sim N(\mu, 1)$ i.i.d. with
$S_n(\mu) = \sum_{i \le n}(X_i - \mu)$. For each $\lambda$,
$\exp(\lambda S_n - n\lambda^2/2)$ is a mean-one martingale under $\mu$.
Averaging over $\lambda \sim N(0, 1/\rho)$ keeps that property and gives a
closed form:

$$M_n(\mu) = \int e^{\lambda S_n - n\lambda^2/2}\sqrt{\frac{\rho}{2\pi}}\,e^{-\rho\lambda^2/2}\,d\lambda = \sqrt{\frac{\rho}{n + \rho}}\exp\!\left(\frac{S_n(\mu)^2}{2(n + \rho)}\right)$$

Solving $M_n(\mu) < 1/\alpha$ for $\mu$ gives the sequence

$$\bar X_n \pm \frac{1}{n}\sqrt{(n + \rho)\Big(2\log\frac{1}{\alpha} + \log\frac{n + \rho}{\rho}\Big)}$$

which contains $\mu$ at every $n$ simultaneously with probability at least
$1 - \alpha$. With $\rho = 10$ and $\alpha = 0.05$, the half-widths against
the fixed-$n$ value $1.96/\sqrt n$ are these:

| $n$ | Confidence sequence | Fixed-$n$ interval | Ratio |
|---|---|---|---|
| 100 | 0.304 | 0.196 | 1.55 |
| 1,000 | 0.104 | 0.062 | 1.67 |
| 10,000 | 0.036 | 0.020 | 1.83 |

The price of the fixed-$n$ interval's narrowness shows up under monitoring.
In 20,000 simulated paths of length 1,000, checking the fixed-$n$ 95% interval
after every observation excluded the true mean at some point on 53% of
paths. The confidence sequence did so on 3.2%, within its 5% guarantee.

The ratio grows like $\sqrt{\log n}$, and that is not the best possible. By
the law of the iterated logarithm, $|\bar X_n - \mu|$ exceeds
$(1 - \epsilon)\sqrt{2\log\log n/n}$ infinitely often, so no confidence
sequence can shrink faster than that rate. Howard and colleagues attain it
by stitching boundaries across geometric epochs. Their paper also removes
normality, using sub-Gaussian, sub-exponential, and self-normalised
martingales, and the betting construction of Waudby-Smith and Ramdas gives
some of the tightest sequences available for bounded data by letting the
bet adapt to the data.

## The conformal rank argument, both bounds

**Theorem.** Let scores $S_1, \ldots, S_{n+1}$ be exchangeable and almost
surely distinct, let $k = \lceil (n+1)(1-\alpha) \rceil \le n$, and let
$\hat q$ be the $k$-th smallest of $S_1, \ldots, S_n$. Then

$$P(S_{n+1} \le \hat q) = \frac{k}{n+1} \in \Big[1 - \alpha,\ 1 - \alpha + \frac{1}{n+1}\Big)$$

*Proof.* By exchangeability, the rank of $S_{n+1}$ among all $n+1$ scores is
uniform on $\{1, \ldots, n+1\}$. The event $S_{n+1} \le \hat q$ is the event
that this rank is at most $k$. $\square$

In split conformal prediction, $S_i = |Y_i - \hat f(X_i)|$ on a calibration
set held out from fitting $\hat f$, and the prediction set is
$\hat f(x) \pm \hat q$. The model $\hat f$ can be anything, and wrong. With
$n = 100$ calibration points and $\alpha = 0.05$, $\hat q$ is the 96th
smallest score and coverage is $96/101 \approx 0.9505$ exactly, for every
distribution. A simulation with Student $t_3$ noise and $n = 99$ gave 0.949
against the theoretical 0.95.

The guarantee is marginal: an average over $X$. The limit of what can be
said conditionally is sharp. As Barber and colleagues review, a procedure
with $P(Y \in C(X) \mid X = x) \ge 1 - \alpha$ for every distribution must, at
any non-atom $x$ of the covariate distribution, produce sets of infinite
expected length. Between the two extremes, Gibbs, Cherian, and Candès ask
for $\mathbb{E}\big[g(X)\big(\mathbf 1\{Y \in C(X)\} - (1-\alpha)\big)\big] = 0$
for every $g$ in a class $\mathcal G$. Marginal coverage is $\mathcal G$ equal
to the constants. Group-conditional coverage is $\mathcal G$ spanned by group
indicators. For a finite-dimensional $\mathcal G$ of dimension $d$, a
quantile regression on the calibration set augmented with the test point
gives the lower bound for every nonnegative $g$, with an upper slack of
order $d/(n+1)$. Their randomised version makes the equality exact in finite
samples.

## Selection breaks coverage: a computed instance

Observe $Z \sim N(\theta, 1)$ and report the interval $Z \pm 1.96$ only when
$|Z| > 1.96$, the significance filter every literature applies. The
table gives the probability of selection and the conditional coverage given
selection, both computed exactly from the normal distribution:

| $\theta$ | $P(\text{selected})$ | Coverage given selected |
|---|---|---|
| 0 | 0.050 | 0.000 |
| 0.5 | 0.079 | 0.596 |
| 1 | 0.170 | 0.844 |
| 2 | 0.516 | 0.951 |
| 4 | 0.979 | 0.970 |

At $\theta = 0$ every reported interval misses, because selection guarantees
$|Z| > 1.96$. Small true effects are the ones reported with the most
overconfidence.

**The repair by conditioning.** Given selection, $Z$ has the $N(\theta, 1)$
law truncated to $|z| > 1.96$. Its distribution function
$F_\theta^{\text{tr}}(z)$ is a pivot, uniform given selection, and decreasing
in $\theta$. Inverting $\{\theta : 0.025 \le F_\theta^{\text{tr}}(Z) \le 0.975\}$
gives an interval with exact conditional coverage. For an observed
$Z = 2.3$ it is $(-0.56, 3.99)$, against the naive $(0.34, 4.26)$. It crosses
zero: the observation that looked significant is, once selection is
accounted for, compatible with no effect. Simulated conditional coverage at
$\theta = 0$, 0.5, and 2 was 0.946, 0.951, and 0.950.

The same construction drives the lasso work of Lee and colleagues, where the
selection event is a polyhedron in $y$ and the pivot is a truncated normal
along one direction. Fithian, Sun, and Taylor place it inside exponential
family theory: condition on the selection event and on the sufficient
statistics for nuisance parameters, then use the uniformly most powerful
unbiased test of the remaining conditional family. The cost can be severe.
Kivaranovic and Leeb prove that one of the two polyhedral lasso intervals
always has infinite expected length, and give a condition for the other.

Two other repairs avoid conditioning. Berk and colleagues widen the interval
to cover every model the selection rule might pick, which is valid for any
rule and conservative. Data fission, from Leiner and colleagues, splits each
observation: for $X \sim N(\mu, \sigma^2)$ with $\sigma^2$ known and an
independent $W \sim N(0, \sigma^2)$, the parts $X + \tau W$ and $X - W/\tau$ are
independent, so one part can select and the other can infer with no
correction at all. For reporting many selected intervals, Benjamini and
Yekutieli control the false coverage-statement rate: the expected fraction of
reported intervals that miss.

## Prediction-powered inference: an interval that uses a model's guesses

The classical object is the interval for a population mean
$\theta = \mathbb{E}[Y]$. The machine learning object is the same interval
when labels are scarce and predictions are plentiful: $n$ labelled pairs
$(X_i, Y_i)$, $N \gg n$ unlabelled $\tilde X_j$, and a fixed model $f$.

Using the predictions as if they were labels gives the imputed mean
$N^{-1}\sum_j f(\tilde X_j)$, which estimates $\mathbb{E}[f(X)]$, not
$\theta$. Its interval shrinks like $1/\sqrt N$ around the wrong value.
Prediction-powered inference corrects the bias with the labelled data:

$$\hat\theta_{\text{PP}} = \frac1N\sum_{j=1}^N f(\tilde X_j) - \frac1n\sum_{i=1}^n\big(f(X_i) - Y_i\big), \qquad \operatorname{Var}(\hat\theta_{\text{PP}}) = \frac{\sigma_f^2}{N} + \frac{\sigma_{f-Y}^2}{n}$$

It is unbiased for $\theta$ whatever $f$ is, since the second term estimates
the bias $\mathbb{E}[f(X) - Y]$ exactly. With $n = 500$, $N = 50{,}000$,
$\operatorname{Var}(Y) = 1$, $\sigma_f^2 = 0.8$, and $\sigma_{f-Y}^2 = 0.25$:

| Method | 95% half-width | Coverage |
|---|---|---|
| Labelled data only | $1.96\sqrt{1/500} \approx 0.088$ | 95% |
| Prediction-powered | $1.96\sqrt{0.8/50{,}000 + 0.25/500} \approx 0.045$ | 95% |
| Imputed predictions, bias 0.05 | $1.96\sqrt{0.8/50{,}000} \approx 0.008$ | about 0% |

The prediction-powered interval is as narrow as a labelled-only interval
with about 1,940 labels. The imputed interval is more than five times narrower
again and useless, since its bias is 12.5 standard errors. In simulation the
prediction-powered interval covered 94.7% of the time and the imputed one
never. PPI++ adds a tuned weight on the prediction terms, so that,
asymptotically, a poor model cannot make the interval wider than the
labelled-only one.

This is the bridge the core tier's evaluation example needs. A benchmark
score graded by a language model judge is an imputed mean, and a few hundred
human grades turn it into a prediction-powered interval with a valid
guarantee. Calibration of a classifier's confidence, which asks that
$P(Y = \hat y \mid \hat p = c) = c$, is a different statement again: a
property of the model's scores, conditional on the score, which says nothing
about coverage of any population quantity.

## A map of the literature

Each line of work below established one piece of the picture.

- **Wilson (1927), Clopper and Pearson (1934), Neyman (1937).** The score and
  exact binomial intervals, and the general theory of confidence sets.
- **Fieller (1954), Bahadur and Savage (1956), Gleser and Hwang (1987).**
  Exact intervals for ratios, and the impossibility results that force
  unbounded or infinitely long sets.
- **Darling and Robbins (1967), Robbins (1970), Lai (1976).** Confidence
  sequences and mixture martingales, the first anytime-valid intervals.
- **Howard and colleagues (2018), Waudby-Smith and Ramdas (2020), Ramdas and
  Wang (2024).** Nonparametric, nonasymptotic sequences at the iterated
  logarithm rate, betting constructions, and the e-value framework that
  unifies them.
- **Vovk, Gammerman, and Shafer (2005), Lei and colleagues (2018).**
  Conformal prediction and its split form with distribution-free coverage.
- **Barber and colleagues (2019, 2022), Gibbs, Cherian, and Candès (2023).**
  The limits of conditional coverage, coverage without exchangeability, and
  coverage over classes of covariate shifts.
- **Benjamini and Yekutieli (2005), Berk and colleagues (2013), Lee and
  colleagues (2013), Fithian, Sun, and Taylor (2014), Tian and Taylor (2015),
  Leiner and colleagues (2021).** False coverage-statement control,
  simultaneous post-selection intervals, conditional intervals, randomised
  selection, and data fission.
- **Angelopoulos and colleagues (2023), Zrnic and Candès (2023).**
  Prediction-powered inference, its efficient form, and its cross-fitted
  form for models trained on the labelled data.

## Open problems, stated precisely

**Nonasymptotic confidence sequences for dependent data.** Let
$X_1, X_2, \ldots$ be stationary, bounded in $[0, 1]$, with mean $\mu$ and
$\beta$-mixing coefficients below a known envelope $B(k)$. Among sequences
that contain $\mu$ at every $n$ with probability at least $1-\alpha$ for every
such process, find the smallest worst-case value of
$\limsup_n \text{half-width}_n / \sqrt{\log\log n / n}$, and a construction
that attains it. What is known: the law of the iterated logarithm for mixing
sequences gives a lower bound in terms of the long-run variance
$\sigma_\infty^2$. Strong invariance principles, the route Waudby-Smith and
colleagues take to asymptotic confidence sequences, give sequences valid only
in the limit. Blocking the data into nearly independent stretches gives valid
nonasymptotic sequences, but loose ones. The obstacle is structural: Ville's
inequality needs a nonnegative supermartingale under the null, and a mixing
process with mean $\mu$ does not supply one, so the betting constructions do
not apply directly.

**Conditional coverage over infinite classes.** For $\mathcal G$ an infinite
class, such as a ball in a reproducing kernel Hilbert space, characterise the
trade-off between how small the coverage error
$\sup_{g \in \mathcal G}\big|\mathbb{E}[g(X)(\mathbf 1\{Y \in C(X)\} - (1-\alpha))]\big|$
can be made in finite samples and how large the sets must become. The
finite-dimensional case is exact. The infinite case needs regularisation, and
the optimal rate is the open part. Gibbs, Cherian, and Candès quantify the
coverage error of their method for such classes, and whether that error is
the best possible is not settled.

**Conditioning, carving, and randomisation.** Fithian, Sun, and Taylor show
that data carving, which conditions on the selection event while using all
the data, is more powerful than data splitting, and Tian and Taylor show that
adding randomisation to the selection step restores power and consistent
estimation. For a stated selection rule, such as the lasso at a fixed
penalty, the open question is the trade-off between the amount of
randomisation and the expected length of the resulting interval, as a
function of signal strength, and which point on that curve dominates. The
unrandomised end is known to be bad: Kivaranovic and Leeb show the
polyhedral conditional interval can have infinite expected length.

**Prediction-powered inference with reused data.** The guarantee above needs
$f$ fixed before the labelled data are seen. When the same labels train or
select $f$, as they do in practice, the cross-prediction method of Zrnic and
Candès restores validity by cross-fitting, at a cost in width. The minimal
cost, and whether it can be avoided for smooth model classes, is
unresolved.

## Further reading

- [Howard and colleagues, Time-uniform, nonparametric, nonasymptotic confidence sequences](https://arxiv.org/abs/1810.08240).
  The general construction of confidence sequences from exponential
  supermartingales, including stitching to the iterated logarithm rate.
- [Angelopoulos and Bates, A gentle introduction to conformal prediction](https://arxiv.org/abs/2107.07511).
  The practical entry point, with code, for split conformal, conformal risk
  control, and conditional coverage diagnostics.
- [Barber and colleagues, The limits of distribution-free conditional predictive inference](https://arxiv.org/abs/1903.04684).
  The impossibility of exact conditional coverage and the relaxations that
  survive it.
- [Fithian, Sun, and Taylor, Optimal inference after model selection](https://arxiv.org/abs/1410.2597).
  Selective inference as exponential family conditioning, the cleanest
  theoretical frame for the post-selection section.
- [Kivaranovic and Leeb, On the length of post-model-selection confidence intervals](https://arxiv.org/abs/1803.01665).
  The result that conditional lasso intervals can be infinitely long on
  average, and a model for the kind of negative result this area needs.
- [Angelopoulos and colleagues, Prediction-powered inference](https://arxiv.org/abs/2301.09633).
  The estimator and intervals of the last section, with applications across
  the sciences.
