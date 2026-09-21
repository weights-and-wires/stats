# Theoretical frontiers in statistics

This note maps eight active areas of theoretical statistics as they stand in September
2026. Each section names the open question, points to specific papers you can read, and
describes the mental moves a researcher makes when working in the area. Use it as a
starting map, not a substitute for reading the papers.

## High-dimensional asymptotics and random matrix theory

### The open question

Classical asymptotics fix the number of parameters and let the sample size $n$ grow. In
the proportional regime, the parameter count $p$ and $n$ grow together so that $p/n$
converges to a constant. Under this regime, sample covariance matrices don't converge to
the population covariance, and empirical risk curves stop looking like textbook
parabolas. The open question is how to characterize prediction risk, generalization, and
model selection exactly (not just up to rates) when $p$ and $n$ are comparable, and to
determine which of these exact formulas survive when the data stop being Gaussian.

### Work to read

- Bartlett, Long, Lugosi, and Tsigler, ["Benign overfitting in linear regression,"](https://www.pnas.org/doi/10.1073/pnas.1907378117) PNAS 117(48), 2020. This paper characterizes exactly which covariance spectra let a minimum-norm interpolator fit noisy training data perfectly and still generalize well, using two notions of effective rank.
- Hastie, Montanari, Rosset, and Tibshirani, ["Surprises in high-dimensional ridgeless least squares interpolation,"](https://arxiv.org/abs/1903.08560) Annals of Statistics 50(2):949-986, 2022. This paper derives exact asymptotic risk curves for minimum-norm least squares as $p/n$ crosses 1, showing the double-descent peak at the interpolation threshold and linking it to random matrix limits of the sample covariance spectrum.
- Green and Romanov, ["The high-dimensional asymptotics of principal component regression,"](https://arxiv.org/abs/2405.11676) 2024 (Annals of Statistics, 2025). The paper shows that sample principal components can fail to recover the population's latent low-dimensional structure once $p/n$ stays bounded away from 0, and computes the exact prediction risk of PCR using multi-resolvent trace methods from random matrix theory.
- Chen, Foster, Han, Qian, Rakhlin, and Xu, ["Assouad, Fano, and Le Cam with interaction: a unifying lower bound framework and characterization for bandit learnability,"](https://arxiv.org/abs/2410.05117) 2024. Although framed for interactive decision-making, this paper's "interactive Fano method" and decision-dimension complexity measure connect directly to the spectral and information-theoretic tools used in high-dimensional risk analysis.

### How researchers think about it

You start from a linear or kernel model and ask what happens to the resolvent
$(\hat\Sigma - zI)^{-1}$ of the sample covariance $\hat\Sigma$ as $p/n \to \gamma$. The
Marchenko-Pastur law and its generalizations tell you the limiting spectral distribution;
deterministic equivalents (matrices that behave like $\hat\Sigma$'s resolvent in
expectation, up to vanishing error) let you replace a random quantity with a
non-random one you can differentiate and integrate. A good research question in this
area names a specific estimator (ridge, PCR, random features, a two-layer network's
first layer) and asks for its exact asymptotic risk as a function of $\gamma = p/n$, the
signal strength, and the covariance spectrum, then checks whether the formula is
*universal* — whether it survives swapping Gaussian covariates for sub-Gaussian or
heavy-tailed ones. Proofs lean on Stieltjes transforms, leave-one-out arguments, Gaussian
comparison inequalities (Lindeberg swapping), and, increasingly, techniques borrowed from
statistical physics such as the replica method and approximate message passing, used as
heuristics to guess the answer before a rigorous random matrix argument confirms it.

## Empirical process theory and minimax rates

### The open question

Minimax theory asks how well any estimator can possibly do, in the worst case, over a
class of distributions. The classical toolkit (Fano's inequality, Le Cam's two-point and
mixture methods, Assouad's lemma) delivers rates in expectation. The current gap is that
these tools say little about tail behavior of the risk, about adaptive procedures that
need not know the smoothness or sparsity level in advance, and about the tighter
constants and interactive settings that arise once data collection is itself adaptive
(bandits, active learning, differential privacy).

### Work to read

- Ma, Verchand, and Samworth, ["High-probability minimax lower bounds,"](https://arxiv.org/abs/2406.13447) 2024. This paper introduces minimax quantiles and builds high-probability versions of Le Cam's and Fano's methods, applying them to robust mean estimation, sparse regression, and covariance estimation.
- Chen, Foster, Han, Qian, Rakhlin, and Xu, ["Assouad, Fano, and Le Cam with interaction,"](https://arxiv.org/abs/2410.05117) NeurIPS 2024. The paper's interactive Fano method extends classical lower bounds to settings where the statistician chooses each data point adaptively, closing gaps that the static versions of Assouad and Fano cannot reach.
- Wainwright, Raskutti, and Yu's line of work on minimax rates for sparse linear regression over $\ell_q$-balls remains the reference point that newer papers, such as the September 2025 preprint on ["minimax and adaptive estimation of general linear functionals under sparsity,"](https://arxiv.org/abs/2509.25595) build on and refine.
- Ren and Barber's ["High-probability minimax lower bounds"](https://arxiv.org/abs/2406.13447) companion literature on sparse change-point detection (Annals of Statistics, "Minimax rates in sparse, high-dimensional change point detection") establishes the exact minimax testing rate across every sparsity regime, a template for how a full "phase diagram" paper is structured.

### How researchers think about it

A minimax lower bound argument reduces estimation to testing. You pick a finite or
continuous family of "worst-case" distributions that are hard to tell apart yet have
estimands that are far apart, then bound how well any test can distinguish them using
Kullback-Leibler divergence, total variation, or chi-squared divergence between the
induced data distributions. Le Cam's two-point method compares just two distributions;
Assouad's lemma sums many nearly-orthogonal two-point comparisons over the coordinates of
a hypercube, which is why it's the tool of choice for coordinate-wise problems like
sparse regression; Fano's method uses a large packing set and controls the mutual
information between the data and the (index of the) selected hypothesis, which is why it
suits functional estimation and testing. A good research question fixes the class of
distributions precisely (bounded density, restricted eigenvalue, structured sparsity, a
manifold constraint) and asks whether the known upper bound (from an explicit estimator)
matches the lower bound up to constants; a genuine gap between the two, not just an
unproven conjecture that they match, is the signal of open territory. The current push
toward high-probability and interactive lower bounds exists because expectation-based
minimax risk hides rare bad events and can't account for a statistician who adapts the
next measurement to the last one.

## Selective and post-selection inference

### The open question

Once you use the data to choose which hypothesis to test, which variables to include in
a model, or which subgroup to report on, classical p-values and confidence intervals lose
their guarantees, because you implicitly ran many implicit tests before reporting the one
that looked interesting. The open question is how to build confidence statements that
condition correctly on the selection event without discarding so much information that
the resulting intervals become useless.

### Work to read

- Neufeld, Perry, and Witten, ["Inference conditional on selection: a review,"](https://arxiv.org/abs/2604.09779) 2026. This review organizes the field around three running examples — inference on the winner of a comparison, inference on the mean within a regression-tree leaf, and inference on the difference between cluster means — and compares conditioning-based methods against data-splitting and data-thinning alternatives.
- Guan, Ren, and Apley, ["One-at-a-time knockoffs: controlled false discovery rate with higher power,"](https://arxiv.org/abs/2502.18750) 2025. Instead of generating an entire knockoff matrix up front, this paper constructs knockoff variables sequentially, giving a false-discovery-rate-controlling variable selection procedure with higher power than the original knockoff filter.
- Barber and Candès, ["A knockoff filter for high-dimensional selective inference,"](https://arxiv.org/abs/1602.03574) Annals of Statistics 47(5), 2019. The foundational result: split screening from inference, then construct "fake" knockoff copies of each screened variable so that, under the null, a variable and its knockoff are exchangeable, which lets you control the false discovery rate exactly in finite samples.
- Neufeld, Dharamshi, Gao, and Witten's data-thinning line of work, alongside Leiner, Duan, Wasserman, and Ramdas, ["Data fission: splitting a single data point,"](https://arxiv.org/abs/2112.11079) JASA, 2023. Data fission decomposes a single observation into two independent pieces you can use for selection and for inference, respectively, which sidesteps conditioning altogether for many exponential-family models.

### How researchers think about it

The central move is to condition on the selection event: you write the inferential
target as a function of the data, then derive the *conditional* distribution of a test
statistic given that a specific model, variable, or hypothesis was the one selected. For
methods derived from the lasso and related M-estimators, that conditional distribution
often turns out to be a truncated Gaussian or a union of intervals on the real line,
because the selection event is a polyhedron in observation space. A good research
question in this area asks whether a selection procedure's event has a tractable
geometric description (polyhedral, a finite union of polyhedra, or something that
requires Markov chain Monte Carlo to sample from), and whether conditioning throws away
so much power that a sample-splitting or data-thinning alternative dominates it. Proofs
combine convex geometry (describing selection events as polyhedra or ellipsoids), exact
distributional results for Gaussian and exponential-family conditionals, and, for
knockoffs, a symmetry argument: swapping a null variable with its knockoff leaves the
joint law unchanged, which is exactly the property that makes finite-sample
false-discovery-rate control possible without asymptotics.

## E-values, confidence sequences, and anytime-valid inference

### The open question

Classical hypothesis tests and confidence intervals assume you fix the sample size in
advance. In practice, experimenters peek at data as it arrives and decide whether to stop,
which invalidates a fixed-$n$ p-value. The open question is how to build tests and
intervals that stay valid at every stopping time, under continuous monitoring, without
sacrificing the power you'd get from a test designed for one fixed sample size.

### Work to read

- Ramdas and Wang, ["Hypothesis testing with e-values,"](https://arxiv.org/abs/2410.23614) Foundations and Trends in Statistics, 2025. This monograph unifies e-values, e-processes, and betting-based tests, and shows that an e-value (a nonnegative statistic with expectation at most 1 under the null) composes across tests and time by simple multiplication, which is what makes anytime-valid inference possible.
- Waudby-Smith and Ramdas, "Estimating means of bounded random variables by betting," JRSS-B, 2024. The paper treats a confidence sequence as a betting strategy against an adversarial data-generating process, and derives the tightest known anytime-valid confidence sequences for bounded means.
- Grünwald, de Heide, and Koolen, "Safe testing," JRSS-B discussion paper, and the related game-theoretic probability program summarized in Ramdas and Wang's monograph, connect e-values to Ville's inequality and Shafer and Vovk's game-theoretic foundations of probability.
- Csillag, ["Differentially private e-values,"](https://arxiv.org/abs/2510.18654) 2025, and Wasserman, Ramdas, and collaborators' ["Prediction-powered e-values,"](https://arxiv.org/abs/2502.04294) 2025, extend the e-value framework to privacy-constrained and prediction-assisted settings, showing every e-value-based procedure has both a private and a prediction-powered analogue.

### How researchers think about it

An e-value replaces the p-value as the unit of evidence: under the null, its expectation
is at most 1, so Markov's inequality gives you a valid test at any fixed threshold, and
because you can multiply e-values from sequential experiments, you get a test that
remains valid no matter when you stop looking. The betting interpretation makes this
concrete: you imagine a gambler who starts with one unit of wealth and bets on the
outcome of each new observation under a null-hypothesis model; the gambler's wealth
process is an e-process, and Ville's maximal inequality for nonnegative supermartingales
guarantees that this wealth almost surely can't grow large unless the null is false. A
good research question in this area asks for the *optimal* betting strategy for a given
alternative (this is where "GRO" — growth-rate optimal — e-values come from), or asks how
to merge e-values from different, dependent data sources without losing validity. Proofs
lean on martingale theory (Ville's inequality, optional stopping), convex duality (to find
the growth-optimal bet), and, increasingly, connections to online convex optimization and
regret bounds, since a good betting strategy is exactly a low-regret online learner.

## Conformal prediction and distribution-free inference

### The open question

Conformal prediction builds prediction sets with finite-sample, distribution-free
coverage guarantees, using only the assumption that data are exchangeable. Real
deployments break exchangeability: the test distribution shifts from the training
distribution, data arrive as a time series, or the model itself was fit and updated
adaptively. The open question is how much of the marginal coverage guarantee survives
under each kind of departure from exchangeability, and how to recover as much conditional
(as opposed to merely marginal) coverage as possible.

### Work to read

- Lei, G'Sell, Rinaldo, Tibshirani, and Wasserman, ["Distribution-free predictive inference for regression,"](https://arxiv.org/abs/1604.04173) JASA, 2018. This paper is the standard reference for full and split conformal prediction in regression, and for the finite-sample coverage guarantee that depends only on exchangeability, not on correctness of the underlying regression model.
- Tibshirani, Barber, Candès, and Ramdas, ["Conformal prediction under covariate shift,"](https://arxiv.org/abs/1904.06019) NeurIPS 2019. The paper introduces weighted exchangeability: when the likelihood ratio between the training and test covariate distributions is known, reweighting the conformal quantile by that ratio restores valid coverage under covariate shift.
- Barber, Candès, Ramdas, and Tibshirani, ["Conformal prediction beyond exchangeability,"](https://arxiv.org/abs/2202.13415) Annals of Statistics 51(2), 2023. This paper bounds the coverage gap of conformal prediction under arbitrary distribution shift or dependence, in terms of a total-variation-style distance between the true joint law and the nearest exchangeable one.
- Barber and Tibshirani, ["Unifying different theories of conformal prediction,"](https://arxiv.org/abs/2504.02292) 2025. The paper shows that split conformal, full conformal, jackknife+, and weighted variants all instantiate a single template of revealing partial information about the data and specifying a conditional law given that information.
- Angelopoulos, Barber, and Bates, ["Theoretical foundations of conformal prediction,"](https://arxiv.org/abs/2411.11824) 2024 (Cambridge University Press, forthcoming). A textbook-length treatment that works through the exchangeability argument, weighted and full conformal variants, and conditional coverage results from first principles.

### How researchers think about it

The proof machinery is almost entirely a symmetry argument: if you can show that the
data points (or an appropriately reweighted or thinned version of them) are exchangeable
— their joint distribution is invariant under permutation — then the rank of a new test
point's conformity score among the calibration scores is uniformly distributed, which
delivers coverage for free, no matter what score function or model you used to construct
it. A good research question in this area starts from a real deployment problem (a
model that's periodically refit, covariates that drift, labels that arrive with delay)
and asks precisely which exchangeability-like property the resulting data still satisfy,
then either reweights to restore an exact guarantee or bounds the coverage gap when no
exact fix exists. The harder, more active direction asks for conditional coverage
(correct coverage given $X = x$, not just on average over $X$), which exchangeability
alone can't deliver in general, and researchers here trade off interval width against
how finely the conditioning set can be specified.

## Optimal transport and Wasserstein methods

### The open question

Optimal transport gives a metric — the Wasserstein distance — for comparing entire
probability distributions, and it produces a map that transports one distribution onto
another. Estimating either the distance or the map from finite samples suffers from the
curse of dimensionality: naive empirical plug-in estimators converge at a rate that
degrades exponentially with dimension. The open question is which regularity or
structural assumptions (smoothness of the transport map, low intrinsic dimension,
entropic regularization) let you estimate transport maps or distances at a rate close to
parametric, and what the limiting distribution of the resulting estimator looks like for
inference.

### Work to read

- Chewi, Niles-Weed, and Rigollet, ["Statistical optimal transport,"](https://arxiv.org/abs/2407.18163) 2024, lecture notes from the École d'Été de Probabilités de Saint-Flour, published by Springer in 2025. This is the standard entry point: it develops the dual (Kantorovich) formulation, entropic regularization, and the statistical rates for estimating transport maps and Wasserstein distances from samples.
- A 2025 survey, ["Statistical inference for optimal transport maps: recent advances and perspectives,"](https://arxiv.org/abs/2506.19025) collects central limit theorems, bootstrap procedures, and confidence bands for estimated transport maps, and lays out where distributional limit theory is still incomplete for maps that aren't smooth.
- Hundrieser, Klein, and Munk's line of work on ["distributional limit theory for optimal transport"](https://arxiv.org/abs/2505.19104) derives a central limit theorem for the empirical sliced Wasserstein distance, sidestepping the curse of dimensionality by projecting to one dimension before comparing.
- Work on semidiscrete optimal transport maps (comparing a continuous distribution to a discrete one) establishes stability and statistical inference results in the regime that arises naturally in clustering and quantization problems.

### How researchers think about it

You start from the Kantorovich duality, which turns the transport problem into an
optimization over pairs of functions (potentials) linked by a conjugacy relation; this
dual view is what makes the problem tractable for statistical analysis, because the
empirical transport cost is a smooth functional of the empirical potentials. A good
research question asks for the rate at which the empirical Wasserstein distance, or the
empirical transport map (Brenier map), converges to its population counterpart, as a
function of the dimension $d$ and any structural assumption you're willing to impose —
smoothness of the map, a low-dimensional latent structure, or entropic regularization
with a decaying regularization parameter. Proofs draw on empirical process theory
(bracketing and chaining arguments applied to the space of convex potentials), stability
estimates for the Monge-Ampère equation that the optimal map satisfies, and, for entropic
optimal transport, tools from convex duality and Sinkhorn's algorithm's fixed-point
theory. Because exact transport maps are geometric objects rather than real numbers, a
recurring theme is choosing the right notion of distance between estimated and true maps
(pointwise, $L^2$, or Wasserstein-over-maps) before you can even state a rate.

## Nonparametric Bayes and posterior contraction rates

### The open question

A nonparametric Bayesian model puts a prior on an infinite-dimensional object — a
density, a regression function, a graphon — and the question is whether the posterior
concentrates around the true object as data accumulate, and at what rate. Getting this
wrong is easy: a prior that looks reasonable can produce a posterior that's inconsistent
or that contracts at a suboptimal rate. The open question spans finding priors that
adapt automatically to an unknown smoothness or sparsity level, weakening the
assumptions under which contraction-rate theorems apply, and handling models where the
posterior isn't available in closed form because the model isn't dominated by a common
reference measure.

### Work to read

- Ghosal and van der Vaart's general theory, most accessibly organized in their book
  *Fundamentals of Nonparametric Bayesian Inference* (Cambridge University Press, 2017),
  remains the reference framework: contraction rate theorems reduce to checking prior
  concentration around the truth, existence of suitable tests, and control of the prior
  mass on a sieve.
- Camerlenghi, Dolera, Favaro, and Mainini, ["Wasserstein posterior contraction rates in non-dominated Bayesian nonparametric models,"](https://arxiv.org/abs/2201.12225). This paper extends contraction-rate theory to models such as certain species-sampling and normalized random measure priors, where the posterior isn't defined through a Bayes-formula density, by measuring contraction in Wasserstein distance instead of total variation or Hellinger distance.
- A 2025 preprint on [$L^2$ posterior contraction rates for Gaussian process and random series priors](https://arxiv.org/abs/2512.20503) in nonparametric regression relaxes the smoothness and boundedness conditions that earlier contraction-rate proofs required, widening the class of priors the theory covers.
- Yoo and Ghosal's work on supremum-norm posterior contraction and credible sets for nonparametric multivariate regression, in the Annals of Statistics, addresses the harder problem of stating contraction in the sup norm, which is what you need for honest, visually interpretable credible bands rather than just an averaged distance to the truth.

### How researchers think about it

The standard proof recipe, due to Ghosal, Ghosh, and van der Vaart, checks three
conditions: the prior places enough mass in a shrinking neighborhood of the truth (the
prior concentration condition), there's a sequence of tests that can reliably
distinguish the truth from anything far away (the testing condition), and the prior's
mass outside a well-chosen "sieve" of models is negligible (the sieve/entropy condition).
A good research question in this area either weakens one of these three conditions for a
prior people already use in practice (Gaussian processes, Dirichlet process mixtures,
horseshoe-type shrinkage priors), or asks the contraction question in a stronger metric
(sup-norm instead of $L^2$, Wasserstein instead of total variation) because that stronger
metric is what a downstream application (credible bands, transport-based comparison of
posteriors) actually needs. Proofs combine metric entropy calculations (bounding how many
small balls are needed to cover the sieve), testing constructions built from likelihood
ratios or from the entropy bound directly, and, for adaptive rate results, a
prior-hierarchy argument: put a prior on the smoothness or sparsity level itself, then
show the posterior for that hyperparameter concentrates near the truth too.

## Semiparametric efficiency and double/debiased machine learning

### The open question

Semiparametric models mix a finite-dimensional parameter of interest (a treatment effect,
a policy value) with an infinite-dimensional nuisance function (a regression surface, a
propensity score) that you estimate flexibly, often with machine learning. Plugging a
flexible nuisance estimator directly into a naive moment equation biases the target
parameter, because machine learning estimators have a slower-than-$\sqrt n$ convergence
rate and a nonzero bias that doesn't average out. The open question is how to construct
estimating equations that are insensitive to this nuisance estimation error to first
order, and how to push that insensitivity to higher orders when a single round of
orthogonalization still leaves too much bias.

### Work to read

- Ahrens, Chernozhukov, Hansen, Kozbur, Schaffer, and Wiemann, ["An introduction to double/debiased machine learning,"](https://arxiv.org/abs/2504.08324) 2025. This tutorial paper lays out the two components of DML — Neyman-orthogonal moment conditions and cross-fitting — and works through why each is necessary: orthogonality controls the first-order bias from the nuisance estimate, and cross-fitting controls the overfitting bias from reusing the same data to fit the nuisance and evaluate the moment.
- Van der Laan, Bibaut, Kallus, and Luedtke, ["Automatic debiased machine learning for smooth functionals of nonparametric M-estimands,"](https://arxiv.org/abs/2501.11868) 2025. The paper automates the construction of the efficient influence function for a broad class of parameters, requiring only the loss function's gradient and Hessian and a linear approximation of the target functional, which removes the need to derive a new influence function by hand for every new estimand.
- A 2025 preprint on ["higher-order Neyman orthogonality in moment-condition models"](https://arxiv.org/abs/2605.10842) and the companion paper on ["higher-order debiased estimators for general treatment models"](https://arxiv.org/abs/2606.01706) extend first-order orthogonality to second and higher order, shrinking the nuisance-estimation-rate requirement needed for $\sqrt n$-consistency of the target parameter.
- Chernozhukov and coauthors' original double/debiased machine learning framework (the paper commonly cited as Chernozhukov, Chetverikov, Demirer, Duflo, Hansen, Newey, and Robins, "Double/debiased machine learning for treatment and structural parameters," Econometrics Journal, 2018) remains the anchor result that the 2025 tutorial and its extensions build on.

### How researchers think about it

You start from the semiparametric efficiency bound: the smallest possible asymptotic
variance any regular estimator of your target parameter can achieve, characterized by
the efficient influence function. Constructing an estimator that achieves this bound
while using flexible, black-box nuisance estimators requires two separate fixes. First,
you replace the naive moment condition with a Neyman-orthogonal one, whose derivative
with respect to the nuisance function is zero at the truth, so that a nuisance estimation
error of order $r_n$ contributes only $O(r_n^2)$ error to the target parameter instead of
$O(r_n)$ — this is why a nuisance estimated at the slow nonparametric rate
$n^{-1/4}$ still supports a $\sqrt n$-consistent, asymptotically normal estimator of the
target. Second, you cross-fit: split the sample, estimate the nuisance function on one
fold, and evaluate the orthogonal moment on a held-out fold, which removes the
correlation between the nuisance estimator's overfitting and the moment's evaluation. A
good research question in this area either derives the efficient influence function for
a new estimand no one has orthogonalized before, asks whether a given estimating
equation is the *unique* orthogonal one or just one of a family (which matters for
efficiency, not just for validity), or pushes the orthogonality property to higher order
so that a slower nuisance-estimation rate still suffices. Proofs rely on functional
derivatives (Gateaux derivatives of the moment with respect to the nuisance), empirical
process conditions (Donsker-class or cross-fitting arguments to control the empirical
process term), and convergence-rate assumptions on the machine learning nuisance
estimators that are imported as black-box inputs from the machine learning literature
rather than derived from scratch.
