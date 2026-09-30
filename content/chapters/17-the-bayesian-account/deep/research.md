---
tier: research
minutes: 25
sources:
  - title: "Ghosal, Ghosh, and van der Vaart (2000), Convergence rates of posterior distributions"
    url: "https://doi.org/10.1214/aos/1016218228"
  - title: "Germain, Bach, Lacoste, and Lacoste-Julien (2016), PAC-Bayesian theory meets Bayesian inference"
    url: "https://arxiv.org/abs/1605.08636"
  - title: "Catoni (2007), PAC-Bayesian supervised classification: the thermodynamics of statistical learning"
    url: "https://arxiv.org/abs/0712.0248"
  - title: "Wang and Blei (2019), Frequentist consistency of variational Bayes"
    url: "https://arxiv.org/abs/1705.03439"
  - title: "Syring and Martin (2019), Calibrating general posterior credible regions"
    url: "https://arxiv.org/abs/1509.00922"
  - title: "Szabó, van der Vaart, and van Zanten (2015), Frequentist coverage of adaptive nonparametric Bayesian credible sets"
    url: "https://arxiv.org/abs/1310.4489"
  - title: "Müller, Hollmann, Pineda Arango, Grabocka, and Hutter (2022), Transformers can do Bayesian inference"
    url: "https://arxiv.org/abs/2112.10510"
  - title: "Falck, Wang, and Holmes (2024), Is in-context learning in large language models Bayesian? A martingale perspective"
    url: "https://arxiv.org/abs/2406.00793"
  - title: "Raventós, Paul, Chen, and Ganguli (2023), Pretraining task diversity and the emergence of non-Bayesian in-context learning for regression"
    url: "https://arxiv.org/abs/2306.15063"
  - title: "Wenzel and coauthors (2020), How good is the Bayes posterior in deep neural networks really?"
    url: "https://arxiv.org/abs/2002.02405"
  - title: "Kristiadi, Hein, and Hennig (2020), Being Bayesian, even just a bit, fixes overconfidence in ReLU networks"
    url: "https://arxiv.org/abs/2002.10118"
---

The core tier named the open problems: silent failure of approximate
posteriors, the learning rate of generalised Bayes, vacuous PAC-Bayes bounds,
and the Bayesian reading of in-context learning. This page supplies the
machinery for working on them. One identity, the Gibbs variational principle,
produces the Bayes posterior, variational inference, generalised Bayes, and
the PAC-Bayes bound together, and the first two sections prove it and use
it. The third works the testing proof of posterior contraction on a model
small enough to check every constant. The fourth computes exactly how
mean-field inference understates uncertainty. The fifth derives the
statistical content of three machine learning results, and the sixth maps the
literature and states the open problems more sharply than the core tier had
room to.

## One identity behind four methods

**Lemma (Gibbs variational principle).** Let $\pi$ be a probability measure on
$\Theta$ and $h$ a measurable function with $Z = \int e^{h}\,d\pi < \infty$.
Define the Gibbs measure $\rho^\ast(d\theta) = e^{h(\theta)}\pi(d\theta)/Z$.
Then for every probability measure $\rho \ll \pi$ with
$\operatorname{KL}(\rho \,\|\, \pi) < \infty$,

$$\mathbb{E}_\rho[h] - \operatorname{KL}(\rho \,\|\, \pi) = \log Z - \operatorname{KL}(\rho \,\|\, \rho^\ast)$$

*Proof.* Since $d\rho^\ast/d\pi = e^{h}/Z$, expand
$\operatorname{KL}(\rho\,\|\,\rho^\ast) = \mathbb{E}_\rho[\log(d\rho/d\pi) - h + \log Z]$
and rearrange. $\square$

The left side is therefore at most $\log Z$, with equality exactly at
$\rho = \rho^\ast$. This is the Donsker-Varadhan formula, and four methods are
instances of it.

1. **Bayes.** With $h = \ell_n(\theta)$, the log-likelihood, $\rho^\ast$ is the
   posterior and $Z$ is the marginal likelihood $m(x)$. The posterior is the
   unique minimiser of $\mathbb{E}_\rho[-\ell_n] + \operatorname{KL}(\rho\,\|\,\pi)$,
   and the minimum value is $-\log m(x)$. Bayes' theorem is an optimisation
   problem whose objective trades fit against distance from the prior.
2. **Variational inference.** Restrict $\rho$ to a family $\mathcal{Q}$. The
   identity says the evidence lower bound
   $\mathbb{E}_q[\ell_n] - \operatorname{KL}(q\,\|\,\pi)$ equals
   $\log m(x) - \operatorname{KL}(q\,\|\,\pi(\cdot \mid x))$, so maximising it
   minimises the divergence from $q$ to the posterior, in that direction.
   Everything the fourth section computes follows from the direction.
3. **Generalised Bayes.** With $h = -\eta\sum_i \mathcal{L}(\theta, x_i)$ for a
   loss $\mathcal{L}$ and learning rate $\eta > 0$, $\rho^\ast$ is the Gibbs
   posterior of Bissiri, Holmes, and Walker. The optimisation view is what
   makes it a coherent update when no likelihood is trusted.
4. **PAC-Bayes.** With $h = \lambda(R - \hat R)$, the gap between population
   and empirical risk, the identity turns one exponential moment bound into a
   bound that holds for every $\rho$ at once. The next section does this.

**Why no scalar learning rate calibrates a misspecified posterior.** Let
$\theta^\ast$ minimise the population loss, and let $V$ be its Hessian and $W$
the variance of its gradient at $\theta^\ast$. Under the regularity that gives
Bernstein-von Mises, the Gibbs posterior is asymptotically
$N(\hat\theta_n, (\eta nV)^{-1})$, while the minimum-loss estimator
$\hat\theta_n$ has sampling distribution close to
$N(\theta^\ast, V^{-1}WV^{-1}/n)$. Credible sets have the right coverage for
every direction only if $(\eta V)^{-1} = V^{-1}WV^{-1}$, that is, $W = V/\eta$.
For a correct log-likelihood, $W = V$ by the information identity and
$\eta = 1$ works. Under misspecification, a scalar $\eta$ succeeds only when
$W$ happens to be proportional to $V$. In dimension one it always is, which
is why calibration methods such as Syring and Martin's work well there. In
higher dimensions, tuning $\eta$ can fix coverage for one chosen functional
or region, and never for all of them at once.

## A PAC-Bayes bound, proved and evaluated

Let the loss take values in $[0,1]$, let $S = (Z_1,\dots,Z_n)$ be i.i.d., and
write $R(\theta)$ and $\hat R(\theta)$ for the population and empirical risk.
Fix a prior $\pi$ and a $\lambda > 0$ before seeing $S$.

**Theorem.** With probability at least $1-\delta$ over $S$, for every $\rho$
simultaneously,

$$\mathbb{E}_\rho[R] \le \mathbb{E}_\rho[\hat R] + \frac{\lambda}{8n} + \frac{\operatorname{KL}(\rho\,\|\,\pi) + \log(1/\delta)}{\lambda}$$

*Proof.* For fixed $\theta$, $R(\theta) - \hat R(\theta)$ is an average of $n$
independent centred terms, each confined to an interval of length $1/n$ after
dividing by $n$. Hoeffding's lemma gives
$\mathbb{E}_S\, e^{\lambda(R(\theta)-\hat R(\theta))} \le e^{\lambda^2/(8n)}$.
Integrate over $\pi$ and use Fubini, which is allowed because $\pi$ does not
depend on $S$:
$\mathbb{E}_S\,\mathbb{E}_\pi\, e^{\lambda(R-\hat R)} \le e^{\lambda^2/(8n)}$.
By Markov's inequality, with probability at least $1-\delta$,
$\mathbb{E}_\pi\, e^{\lambda(R-\hat R)} \le e^{\lambda^2/(8n)}/\delta$. On that
event, the Gibbs principle with $h = \lambda(R-\hat R)$ gives, for every
$\rho$, $\lambda\,\mathbb{E}_\rho[R-\hat R] - \operatorname{KL}(\rho\,\|\,\pi) \le \lambda^2/(8n) + \log(1/\delta)$.
Divide by $\lambda$. $\square$

The only probabilistic step concerns the single random variable
$\mathbb{E}_\pi e^{\lambda(R-\hat R)}$. Uniformity over all posteriors then comes
free from a deterministic inequality, with no union bound over hypotheses.
That is the whole technique, and it is why the complexity term is a KL
divergence rather than a covering number.

Optimising $\lambda$ gives the familiar
$\mathbb{E}_\rho[\hat R] + \sqrt{(\operatorname{KL} + \log(1/\delta))/(2n)}$.
The optimal $\lambda$ depends on $\rho$, which the theorem forbids, so in
practice one takes a finite grid of $\lambda$ values and pays the log of its
size in a union bound.

**A worked instance.** Take $n = 10{,}000$, $\delta = 0.05$, and a posterior
with empirical risk $0.05$. With $\operatorname{KL} = 50$ nats, the linear
bound is $0.05 + 0.051 = 0.101$. The sharper bound of Seeger and Maurer,
$\operatorname{kl}(\mathbb{E}_\rho\hat R \,\|\, \mathbb{E}_\rho R) \le (\operatorname{KL} + \log(2\sqrt n/\delta))/n$
with $\operatorname{kl}$ the Bernoulli divergence, inverts to $0.077$. With
$\operatorname{KL} = 500$ the two bounds are $0.21$ and $0.15$, and with
$\operatorname{KL} = 5{,}000$ they are $0.55$ and $0.50$. With
$\operatorname{KL} = 50{,}000$ the linear bound exceeds 1 and the other is
$0.996$. The linear figures use the optimal $\lambda$ and so ignore the cost of
the grid. With a grid of 20 values $\lambda = 2^j$ and the union bound over
it, the first becomes $0.103$. An isotropic Gaussian posterior over a network with a million
weights reaches that last regime with a per-weight divergence of $0.05$ nats,
which is why Dziugaite and Roy optimise the bound directly: the posterior has
to be chosen to keep the KL small, not only to fit.

**The Bayesian reading.** For fixed $\lambda$, the right side is minimised
over $\rho$ by the Gibbs measure $\rho \propto \pi e^{-\lambda\hat R}$. With the
negative log-likelihood as loss and $\lambda = n$, that measure is the Bayes
posterior, and the minimised value of
$\mathbb{E}_\rho[\hat R] + \operatorname{KL}(\rho\,\|\,\pi)/n$ is $-\log m(x)/n$.
Germain and coauthors extend the bound to unbounded losses of this kind and
conclude that minimising the PAC-Bayes bound is maximising the marginal
likelihood. The Bayesian Occam factor and the generalisation bound are one
quantity.

## Posterior contraction by testing, on a model you can check

Ghosal, Ghosh, and van der Vaart (2000) prove that the posterior contracts at
rate $\varepsilon_n$, with $n\varepsilon_n^2 \to \infty$, when three conditions
hold for sieves $\Theta_n$. The prior puts mass at least $e^{-Cn\varepsilon_n^2}$
on a Kullback-Leibler neighbourhood $B_n$ of the truth. The metric entropy
satisfies $\log N(\varepsilon_n, \Theta_n, d) \le n\varepsilon_n^2$. And the
prior mass outside $\Theta_n$ is at most $e^{-(C+4)n\varepsilon_n^2}$. The proof
has three moves, and a Bernoulli model with a uniform prior shows each one
with explicit constants.

Let $X_i$ be i.i.d. Bernoulli($\theta_0$) with $\theta_0 \in (0,1)$, let
$U = \{|\theta - \theta_0| \le M\varepsilon\}$, and write the posterior mass
outside $U$ as $N_n/D_n$, with
$N_n = \int_{U^c}\prod_i \frac{p_\theta}{p_{\theta_0}}(X_i)\,\pi(d\theta)$ and
$D_n$ the same integral over all of $\Theta$.

1. **Tests handle the numerator.** For any test $\phi_n$,
   $\Pi(U^c \mid X) \le \phi_n + (1-\phi_n)N_n/D_n$. A change of measure gives
   $\mathbb{E}_{\theta_0}[(1-\phi_n)N_n] = \int_{U^c}\mathbb{E}_\theta(1-\phi_n)\,\pi(d\theta)$.
   Take $\phi_n = 1\{|\bar X - \theta_0| > M\varepsilon/2\}$. Hoeffding's
   inequality gives $\mathbb{E}_{\theta_0}\phi_n \le 2e^{-nM^2\varepsilon^2/2}$,
   and for $|\theta - \theta_0| > M\varepsilon$, accepting forces
   $|\bar X - \theta| > M\varepsilon/2$, so
   $\mathbb{E}_\theta(1-\phi_n) \le 2e^{-nM^2\varepsilon^2/2}$ as well.
2. **Prior mass handles the denominator.** Lemma 8.1 of the paper gives
   $P_{\theta_0}\big(D_n < \pi(B_n)e^{-2n\varepsilon^2}\big) \le 1/(n\varepsilon^2)$,
   where $B_n$ bounds both the KL divergence and the second moment of the
   log-ratio by $\varepsilon^2$. For Bernoulli, $\operatorname{KL} \le \chi^2 = (\theta-\theta_0)^2/\{\theta(1-\theta)\}$,
   and the second moment has a bound of the same order, so $B_n$ contains an
   interval of half-width $c\varepsilon$ for a constant $c$ that depends on
   $\theta_0$. Then $\pi(B_n) \ge 2c\varepsilon$.
3. **Combine.** On the event of step 2,
   $\mathbb{E}\,\Pi(U^c \mid X) \le 2e^{-nM^2\varepsilon^2/2}\big(1 + e^{2n\varepsilon^2}/(2c\varepsilon)\big)$.
   Put $\varepsilon_n^2 = \log n/n$. The second term is of order
   $n^{1/2 - (M^2/2 - 2)}/\sqrt{\log n}$, which tends to zero once
   $M \ge \sqrt5$. The excluded event has probability at most $1/\log n$.

So the posterior puts vanishing mass outside
$|\theta - \theta_0| \le \sqrt{5}\sqrt{\log n/n}$. The $\sqrt{\log n}$ is an
artefact of using one test for all of $U^c$. Splitting $U^c$ into shells
$\{jM\varepsilon < |\theta-\theta_0| \le (j+1)M\varepsilon\}$, with a test and
a prior-mass estimate for each, recovers $M_n/\sqrt n$ for any $M_n \to \infty$.
In an infinite-dimensional model the tests come from covering $\Theta_n$ with
Hellinger balls and combining the Le Cam-Birgé tests for each, which is where
the entropy condition enters. Most contraction theorems in the literature are
some version of these three moves, and an unfamiliar model is usually hard at exactly
one of them: tests for a nonstandard metric, or prior mass for a prior with
awkward small-ball behaviour.

## What mean-field inference gets wrong, computed

Take the target $p = N(0,\Sigma)$ with unit variances and correlation $\rho$,
and precision $\Lambda = \Sigma^{-1}$, so
$\Lambda_{11} = \Lambda_{22} = 1/(1-\rho^2)$. Fit a product $q_1(z_1)q_2(z_2)$
by minimising $\operatorname{KL}(q\,\|\,p)$. The coordinate update is
$\log q_1(z_1) = \mathbb{E}_{q_2}[\log p(z_1,z_2)] + \text{const} = -\tfrac12\Lambda_{11}z_1^2 - \Lambda_{12}z_1\mathbb{E}_{q_2}[z_2] + \text{const}$,
a normal with variance $1/\Lambda_{11}$. At the fixed point both means are
zero and both variances are $1-\rho^2$. With $\rho = 0.9$, the variational
variance is $0.19$ against a true marginal variance of 1, so the standard
deviation is too small by a factor of $0.44$. Minimising the other direction,
$\operatorname{KL}(p\,\|\,q)$, matches moments and returns the true marginals.

The general statement is a one-line lemma. For any positive definite
$\Sigma$ and any $i$, $1/\Lambda_{ii} \le \Sigma_{ii}$, by Cauchy-Schwarz:

$$1 = \big(e_i^\top\Sigma^{1/2}\,\Sigma^{-1/2}e_i\big)^2 \le \big(e_i^\top\Sigma e_i\big)\big(e_i^\top\Sigma^{-1}e_i\big) = \Sigma_{ii}\Lambda_{ii}$$

with equality only when coordinate $i$ is uncorrelated with the rest. Mean-field
Gaussian inference on a Gaussian target never overstates a marginal variance,
and understates it whenever there is correlation.

Combined with Bernstein-von Mises, this becomes a frequentist statement. Wang
and Blei (2019) show that the variational posterior converges to the
Kullback-Leibler projection of the limiting normal posterior onto the
variational family. For the mean-field family, the limit therefore has
marginal variances $1/(nI_{ii})$ in place of $[(nI)^{-1}]_{ii}$, and nominal 95%
intervals have asymptotic coverage $2\Phi\big(1.96/\sqrt{\Sigma_{ii}\Lambda_{ii}}\big) - 1$.
In the two-dimensional example that is $2\Phi(1.96 \times 0.436) - 1 \approx 0.61$
at $\rho = 0.9$, and $0.22$ at $\rho = 0.99$. The point estimates are
consistent and the intervals are wrong by a fixed factor that no sample size
repairs. This is the "silent failure" of the core tier, stated as a theorem.

## Three machine learning results, derived

**Training on simulated tasks produces the posterior predictive.** Draw a
task $\theta \sim \pi$, a context $D = \{(x_i,y_i)\}_{i \le k}$ and a query
$(x,y)$ from $p_\theta$, with the inputs drawn from a distribution that does
not depend on $\theta$, as in prior-fitted networks, and train a network $q_\phi(y \mid x, D)$ to minimise
$\mathbb{E}[-\log q_\phi(y \mid x, D)]$. For any distributions,
$\mathbb{E}_{y\sim p}[-\log q(y)] = H(p) + \operatorname{KL}(p\,\|\,q)$.
Conditioning on $(x, D)$,

$$\mathbb{E}[-\log q_\phi(y \mid x,D)] = \mathbb{E}\big[-\log p(y \mid x,D)\big] + \mathbb{E}_{x,D}\,\operatorname{KL}\big(p(\cdot \mid x,D)\,\big\|\,q_\phi(\cdot \mid x,D)\big)$$

where $p(y \mid x, D) = \int p_\theta(y \mid x)\,\pi(d\theta \mid D)$ is the
posterior predictive. The first term does not involve $\phi$, so the
population minimiser over all functions is exactly the posterior predictive.
Müller and coauthors use this to train transformers as amortised Bayesian
predictors, and it is the formal core of the account in which next-token
training on a mixture of latent tasks yields in-context learning. The
argument says what the minimiser is. It does not say that a finite network
trained on finite data reaches it, and that gap is where the empirical work
lives.

**A test that a Bayesian predictor must pass.** For exchangeable data, let
$P_n(A) = P(Y_{n+1} \in A \mid Y_{1:n})$. Then

$$\mathbb{E}\big[P_{n+1}(A) \mid Y_{1:n}\big] = P(Y_{n+2} \in A \mid Y_{1:n}) = P(Y_{n+1} \in A \mid Y_{1:n}) = P_n(A)$$

by the tower property and then exchangeability. The predictive sequence of
any Bayesian model is a martingale. A language model's in-context predictions
can be checked against this identity by sampling continuations and
re-predicting, and Falck, Wang, and Holmes (2024) report violations. Raventós
and coauthors find a complementary result for regression: beyond a threshold
of pretraining task diversity, transformers depart from the Bayes predictor
for the pretraining task distribution and behave like ridge regression, the
Bayes predictor for a Gaussian prior over all tasks. Both results turn "is it
Bayesian?" into a checkable property of the predictive distribution.

**Why a little Bayes fixes ReLU overconfidence.** Place a Gaussian
$N(\hat w, \Sigma)$ over the last-layer weights of a binary classifier with
features $\varphi(x)$. The logit is then $N(m, s^2)$ with
$m = \hat w^\top\varphi(x)$ and $s^2 = \varphi(x)^\top\Sigma\varphi(x)$, and the
probit approximation to the predictive probability is
$\sigma\big(m/\sqrt{1 + \pi s^2/8}\big)$. For a ReLU network the features grow
asymptotically linearly along a ray, $\varphi(tx) \approx t\tilde\varphi(x)$, so
$m$ grows like $t$ and $s^2$ like $t^2$. The MAP confidence $\sigma(m)$ tends to
1, while the Laplace confidence tends to $\sigma\big(\tilde m/\sqrt{\pi\tilde s^2/8}\big) < 1$.
With $\tilde m = 2$ and $\tilde s^2 = 1$, the MAP and Laplace confidences are
$0.881$ and $0.845$ at $t = 1$, $0.982$ and $0.924$ at $t = 2$, and
$0.9999999$ and $0.958$ at $t = 8$, with a limit of $0.961$. The effect needs
only the last layer, because only the last layer's uncertainty multiplies the
growing features. That is the mechanism behind Kristiadi, Hein, and Hennig's
theorem.

## A map of the literature, and the open problems it leaves

The field divides into six lines, each with a result that fixed its
direction.

- **Decision theory and shrinkage.** Stein (1956) and James and Stein (1961)
  established inadmissibility in three dimensions, Brown (1971) explained it
  through recurrence, and Efron and Morris made shrinkage an empirical Bayes
  method. The postgraduate tier proves the core of this line.
- **Consistency and contraction.** Doob gave consistency almost everywhere
  under the prior, and Schwartz (1965) gave conditions at a fixed truth.
  Freedman, and Diaconis and Freedman (1986), showed the failures.
  Ghosal, Ghosh, and van der Vaart (2000) turned consistency into rates, the
  method of the third section.
- **Bernstein-von Mises beyond the regular case.** Kleijn and van der Vaart
  (2012) handled misspecification. Castillo and Nickl (2014) proved
  nonparametric versions in weaker norms, and Szabó, van der Vaart, and van
  Zanten (2015) showed that adaptive credible sets have honest coverage only
  under conditions such as self-similarity of the truth.
- **Computation.** Hamiltonian Monte Carlo made exact sampling practical in
  moderate dimension, variational inference traded exactness for scale, and
  Wang and Blei (2019) gave the variational method its asymptotic theory.
- **Generalised Bayes.** Bissiri, Holmes, and Walker (2016) axiomatised the
  Gibbs posterior, Grünwald and van Ommen (2017) showed ordinary Bayes can be
  inconsistent under misspecification and proposed SafeBayes, and Syring and
  Martin (2019) calibrated the learning rate by bootstrap.
- **PAC-Bayes and Bayesian deep learning.** Catoni (2007) developed the
  thermodynamic form of the bounds, Germain and coauthors (2016) tied them to
  the marginal likelihood, and Dziugaite and Roy (2017) made them non-vacuous
  for networks. Wenzel and coauthors (2020) documented the cold-posterior
  effect, in which tempering the posterior as $\pi(\theta \mid x)^{1/T}$ with
  $T < 1$ improves prediction.

The open problems, stated at the level a thesis chapter could attack:

1. **Calibration under misspecification in several dimensions.** The first
   section showed no scalar $\eta$ calibrates every direction. Find an update
   that remains an optimisation over measures, in the sense of the Gibbs
   principle, and whose credible sets for every smooth functional have
   asymptotically correct coverage under misspecification. Curvature-adjusted
   and matrix-tempered posteriors are candidates without a general theory.
2. **Coverage of richer variational families.** Mean-field under-coverage is
   structural, by the lemma above. For normalising-flow families, no general
   result says when the Kullback-Leibler projection of the limiting posterior
   has correct marginal variances, and the high-dimensional regime in which
   Bernstein-von Mises itself fails is largely unexplored.
3. **The cold-posterior effect.** Explanations include data curation, as in
   Aitchison's model of curated labels, prior misspecification, and data
   augmentation that breaks the likelihood. The open task is a generative
   model under which the tempered posterior is the exact Bayes posterior,
   together with an experiment that distinguishes it from the alternatives.
4. **When is a sequence model a posterior predictive?** The martingale
   identity is necessary. Characterise sufficient conditions on a trained
   model's predictive distributions for them to be the posterior predictive
   of some prior, and determine how pretraining task diversity selects that
   prior, which the Raventós result shows is not always the pretraining
   distribution.

## Further reading

- [Ghosal, Ghosh, and van der Vaart (2000)](https://doi.org/10.1214/aos/1016218228).
  The contraction-rate theorem and its proof, with the denominator lemma used
  in the third section.
- [Germain and coauthors (2016)](https://arxiv.org/abs/1605.08636). Shows
  that the PAC-Bayes bound and the marginal likelihood coincide for log loss,
  building on Catoni's development of the bounds through the Gibbs
  variational principle.
- [Wang and Blei (2019)](https://arxiv.org/abs/1705.03439). Consistency and
  asymptotic normality of variational Bayes, with the Kullback-Leibler
  projection limit behind the coverage calculation.
- [Szabó, van der Vaart, and van Zanten (2015)](https://arxiv.org/abs/1310.4489).
  Why adaptive nonparametric credible sets can fail to cover, and the
  self-similarity condition that repairs them.
- [Müller and coauthors (2022)](https://arxiv.org/abs/2112.10510) and
  [Falck, Wang, and Holmes (2024)](https://arxiv.org/abs/2406.00793). Training
  networks to output the posterior predictive, and the martingale test of
  whether in-context learning does so.
