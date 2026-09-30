---
tier: research
minutes: 24
sources:
  - title: "Bhattacharya and Ghosh (1978), On the validity of the formal Edgeworth expansion, Annals of Statistics 6(2)"
    url: "https://doi.org/10.1214/aos/1176344134"
  - title: "Hall (1988), Theoretical comparison of bootstrap confidence intervals, Annals of Statistics 16(3)"
    url: "https://doi.org/10.1214/aos/1176350933"
  - title: "Singh (1981), On the asymptotic accuracy of Efron's bootstrap, Annals of Statistics 9(6)"
    url: "https://doi.org/10.1214/aos/1176345636"
  - title: "Sur, Chen, and Candès (2019), The likelihood ratio test in high-dimensional logistic regression is asymptotically a rescaled chi-square"
    url: "https://arxiv.org/abs/1706.01191"
  - title: "El Karoui and Purdom (2018), Can we trust the bootstrap in high-dimension?"
    url: "https://arxiv.org/abs/1608.00696"
  - title: "Miller (2024), Adding error bars to evals: a statistical approach to language model evaluations"
    url: "https://arxiv.org/abs/2411.00640"
  - title: "Card, Henderson, Khandelwal, Jia, Mahowald, and Jurafsky (2020), With little power comes great responsibility"
    url: "https://arxiv.org/abs/2010.06595"
  - title: "Bouthillier et al. (2021), Accounting for variance in machine learning benchmarks"
    url: "https://arxiv.org/abs/2103.03098"
---

The core tier named three routes for a statistic with no exact sampling distribution: the normal limit, the Edgeworth correction, and the bootstrap. It also named the proportional regime, where $p/n$ stays bounded away from zero, as the place where the chi-square counts of this chapter stop being right. This page works each route through on a concrete statistic, so you can see what "second-order accurate" and "rescaled chi-square" mean as numbers. It then writes the benchmark-evaluation problem as an explicit variance model and states the open problems against that model.

## The Edgeworth expansion, derived and tested

Let $W_n = \sqrt n(\bar X - \mu)/\sigma$ for i.i.d. data with standardised cumulants $\gamma_1 = \kappa_3/\sigma^3$ (skewness) and $\gamma_2 = \kappa_4/\sigma^4$ (excess kurtosis). Cumulants of independent sums add, and scaling by $n^{-1/2}$ multiplies the $r$th cumulant by $n^{-r/2}$, so the $r$th cumulant of $W_n$ is $n^{1 - r/2}$ times that of one standardised observation. The log characteristic function is therefore

$$\log \mathbb E\bigl[e^{itW_n}\bigr] = -\frac{t^2}{2} + \frac{\gamma_1(it)^3}{6\sqrt n} + \frac{\gamma_2(it)^4}{24n} + O\bigl(n^{-3/2}\bigr)$$

Exponentiate and expand in powers of $n^{-1/2}$. Each factor $(it)^r e^{-t^2/2}$ is the Fourier transform of $(-1)^r\phi^{(r)}(x)$, and $\phi^{(r)}(x) = (-1)^r \mathrm{He}_r(x)\phi(x)$ with Hermite polynomials $\mathrm{He}_r$. Integrating term by term gives the two-term expansion

$$P(W_n \le x) = \Phi(x) - \phi(x)\left[\frac{\gamma_1\,\mathrm{He}_2(x)}{6\sqrt n} + \frac{\gamma_2\,\mathrm{He}_3(x)}{24 n} + \frac{\gamma_1^2\,\mathrm{He}_5(x)}{72 n}\right] + o\bigl(n^{-1}\bigr)$$

with $\mathrm{He}_2 = x^2 - 1$, $\mathrm{He}_3 = x^3 - 3x$, and $\mathrm{He}_5 = x^5 - 10x^3 + 15x$. The derivation is formal. Making the remainder rigorous and uniform in $x$ needs Cramér's condition, $\limsup_{|t|\to\infty}|\varphi_X(t)| < 1$, plus enough moments. Bhattacharya and Ghosh (1978) proved the expansion for smooth functions of vector means under these conditions, which covers the studentised mean, the correlation coefficient, and most plug-in statistics. For those statistics, Cramér's condition is imposed on the joint characteristic function of the vector being averaged, which for the studentised mean is $(X, X^2)$, not on the characteristic function of $X$ alone. Lattice distributions fail Cramér's condition, and the binomial needs an extra discontinuous term, which is the continuity correction written as mathematics.

**A worked instance.** For exponential data, $\gamma_1 = 2$ and $\gamma_2 = 6$, and the exact law of $\bar X$ is Gamma. The following table compares the exact value of $P(W_{10} \le x)$ with the three approximations:

| $x$ | exact | normal | one term | two terms |
|---|---|---|---|---|
| $-1.645$ | 0.0251 | 0.0500 | 0.0314 | 0.0257 |
| $0$ | 0.5421 | 0.5000 | 0.5421 | 0.5421 |
| $1.645$ | 0.9364 | 0.9500 | 0.9315 | 0.9372 |
| $1.960$ | 0.9607 | 0.9750 | 0.9575 | 0.9606 |

At the lower 5% point, the normal approximation doubles the true tail probability. One term removes three quarters of that error, and two terms leave an error of $0.0006$. One and two terms coincide at $x = 0$ because $\mathrm{He}_3(0) = \mathrm{He}_5(0) = 0$, and both are within $2 \times 10^{-5}$ of the exact value, 0.54207 against 0.54205. Two warnings go with the table. The series is asymptotic, not convergent, so adding terms at fixed $n$ eventually makes things worse. And a truncated expansion can fall outside $[0,1]$ far in the tails, where a saddlepoint approximation, with its relative rather than absolute error, is the better tool.

## Why the bootstrap-t is second-order correct

In practice $\sigma$ is unknown, and the statistic is the studentised mean $T_n = \sqrt n(\bar X - \mu)/S$. Its expansion has a different first-order polynomial:

$$P(T_n \le x) = \Phi(x) + \frac{\gamma_1(2x^2 + 1)}{6\sqrt n}\,\phi(x) + O\bigl(n^{-1}\bigr)$$

The sign is the opposite of the standardised case, because a low sample mean from a right-skewed population tends to come with a small $S$, which pushes $T_n$ further down. A simulation with exponential data and $n = 20$ gives $P(T_{20} \le -1.645) \approx 0.119$, against $0.050$ from the normal and $0.099$ from the one-term formula.

Next, apply the bootstrap. Resample the data, compute $T_n^* = \sqrt n(\bar X^* - \bar X)/S^*$, and read off its quantiles. Conditional on the data, $T_n^*$ has the same expansion with the sample skewness $\hat\gamma_1$ in place of $\gamma_1$. Since $\hat\gamma_1 - \gamma_1 = O_p(n^{-1/2})$, the bootstrap distribution matches the true one to $O_p(n^{-1})$:

$$\sup_x\bigl|P^*(T_n^* \le x) - P(T_n \le x)\bigr| = O_p\bigl(n^{-1}\bigr), \qquad \sup_x\bigl|\Phi(x) - P(T_n \le x)\bigr| \asymp n^{-1/2}$$

The bootstrap estimates the $n^{-1/2}$ correction term automatically, without anyone writing it down. The argument needs a pivot. For a non-studentised statistic such as $\sqrt n(\bar X - \mu)$, the leading term of the distribution depends on $\sigma$, the bootstrap substitutes $\hat\sigma$, and the error is back to $O_p(n^{-1/2})$. Hall (1988) worked out this comparison for every standard bootstrap interval. For the standardised mean with known $\sigma$, Singh (1981) had shown the same $o(n^{-1/2})$ improvement earlier.

Coverage follows the same orders. A one-sided interval from the normal or t approximation has coverage error of order $n^{-1/2}$. The bootstrap-t one-sided interval has error of order $n^{-1}$. A symmetric two-sided normal interval already has error of order $n^{-1}$, because $2x^2 + 1$ is even and the $n^{-1/2}$ terms cancel between the tails. That is why two-sided t-intervals look better calibrated than one-sided ones on skewed data. For exponential data with $n = 20$, a nominal 95% upper confidence bound for $\mu$ covers about 88.0% of the time with the normal quantile and 89.0% with the t quantile, from 2 million simulated samples. The bootstrap-t quantile, with 999 resamples each time, covers about 93.3% of the time, from 20,000 simulated samples with a Monte Carlo standard error of 0.2 points. The normal figure matches the tail probability of 0.119 found earlier.

## When the degree-of-freedom counts themselves fail

Every chi-square in this chapter counts dimensions of a subspace that does not change with $n$. For the Gaussian linear model that count survives any $p < n$: the residual sum of squares is exactly $\sigma^2\chi^2_{n-p}$ by Cochran's theorem, and the F-test stays exact. The failures come from models where the chi-square is only a large-sample limit, Wilks's theorem being the main example.

**Logistic regression.** Sur, Chen, and Candès (2019) take a Gaussian design with $p/n \to \gamma \in (0, 1/2)$ and a global null. Their paper writes $\kappa$ for this ratio, and this page keeps the core tier's $\gamma$. For a fixed number $k$ of tested coefficients, the likelihood ratio statistic satisfies $2\Lambda \xrightarrow{d} \alpha(\gamma)\chi^2_k$. The factor $\alpha(\gamma) > 1$ solves a system of nonlinear equations and is about $1.5$ at $\gamma = 0.3$. The practical cost is simple to compute. A nominal 5% test of one coefficient rejects a true null with probability $P(\chi^2_1 > 3.841/1.5) \approx 0.11$. The classical count is correct only in the limit $\gamma \to 0$.

**Sample covariance spectra.** For $n$ observations of an isotropic $p$-dimensional vector with $p/n \to \gamma \le 1$, the eigenvalues of the sample covariance fill the Marchenko-Pastur support $[(1 - \sqrt\gamma)^2, (1 + \sqrt\gamma)^2]$, although every population eigenvalue equals 1. At $\gamma = 1/4$ that support is $[0.25, 2.25]$. The largest eigenvalue fluctuates on the scale $n^{-2/3}$ with a Tracy-Widom limit, not on the $n^{-1/2}$ scale with a normal limit.

**Resampling.** El Karoui and Purdom (2018) show that the residual bootstrap for regression coefficients is anti-conservative and the pairs bootstrap is conservative once $p/n$ is non-negligible. They also show that the corrections they construct depend on the data-generating model. The second-order argument of the previous section fails here because the plug-in distribution does not converge to the right limit at all.

## Evaluation scores as sampling distributions, worked through

Write a benchmark as $N$ items drawn from a population of possible items. Item $i$ has a probability $p_i$ that the model answers correctly, and the evaluation draws $k$ independent generations per item, from different seeds or sampling temperatures. The reported score is the average of all $Nk$ correctness indicators. Conditioning on the items, the law of total variance gives

$$\operatorname{Var}(\text{score}) = \frac{\sigma_b^2}{N} + \frac{\sigma_w^2}{Nk}, \qquad \sigma_b^2 = \operatorname{Var}(p_i), \quad \sigma_w^2 = \mathbb E\bigl[p_i(1-p_i)\bigr]$$

with $\sigma_b^2 + \sigma_w^2 = \bar p(1 - \bar p)$. Take $\bar p = 0.7$, $\sigma_b^2 = 0.15$, $\sigma_w^2 = 0.06$, and $N = 500$. The standard error is $0.0205$ with one generation per item, $0.0182$ with four, and it can never fall below the item floor $\sqrt{0.15/500} = 0.0173$. More seeds cannot remove the variance that comes from which items were written. This is the formal content behind the seed-variance findings the core tier cited: on a 30-item benchmark the floor alone is about seven points.

**Allocation when both cost something.** Suppose each item costs $c_1$ to include and each generation costs $c_2$. At fixed total budget $C = N(c_1 + kc_2)$, the product $C \cdot \operatorname{Var}$ equals $(c_1 + kc_2)(\sigma_b^2 + \sigma_w^2/k)$. Setting its derivative in $k$ to zero gives the classical two-stage sampling optimum

$$k^\star = \sqrt{\frac{c_1\,\sigma_w^2}{c_2\,\sigma_b^2}}$$

For a fixed public benchmark, $N$ is capped and extra items cannot be bought, so the only lever is $k$, and its value is bounded by the floor.

**Paired comparisons.** Two models scored on the same $N$ items differ by $\bar D = \bar A - \bar B$ with $\operatorname{Var}(\bar D) = (\sigma_A^2 + \sigma_B^2 - 2\sigma_{AB})/N$. With one generation per item, let $b$ be the number of items only model A gets right and $c$ the number only model B gets right. The paired standard error is then $\sqrt{b + c - (b - c)^2/N}\,/N$. Take $N = 500$, scores of $72.0\%$ and $70.4\%$, and $b = 38$, $c = 30$. The paired standard error is $0.0165$, against $0.0286$ for an unpaired calculation, and $z \approx 0.97$. Neither analysis detects the gap. The minimum detectable difference at 80% power and $\alpha = 0.05$ is about $2.8$ standard errors, which is 4.6 points paired and 8.0 points unpaired. Card and colleagues (2020) make the same power argument across NLP benchmarks. Bouthillier and colleagues (2021) measure how data sampling, initialisation, and hyperparameter choice each contribute in trained models. Sampling of the test set is item-level variance, the $\sigma_b^2$ term, while initialisation and hyperparameters act like seeds, the $\sigma_w^2$ term, so their measurements feed both levels of the variance model.

## Open problems, stated against the models

Each of the following problems names the step in the arguments on this page that has no rigorous replacement:

- **Resampling in the proportional regime.** Find a resampling scheme that estimates the sampling distribution of a general M-estimator consistently when $p/n \to \gamma > 0$, without the model-specific corrections [El Karoui and Purdom](https://arxiv.org/abs/1608.00696) need. The second-order argument breaks at its first step, because the plug-in law does not converge, so no Edgeworth-style repair is available.
- **Universality of the rescaled chi-square.** The $\alpha(\gamma)\chi^2_k$ limit of [Sur, Chen, and Candès](https://arxiv.org/abs/1706.01191) is proved for Gaussian designs. Which non-Gaussian designs, and which alternatives away from the global null, share the same limit is the question. The proofs rely on Gaussian rotational symmetry, which is the same property that made Cochran's theorem work.
- **Variance models for crossed evaluation factors.** Extend the two-level model to crossed items, prompts, and seeds with interactions, the sources [Bouthillier and colleagues](https://arxiv.org/abs/2103.03098) measure separately, then find the allocation that minimises the probability of mis-ranking $M$ models, not the variance of one score. The ranking objective is a non-smooth function of $M$ correlated means, so the classical allocation formulas do not apply.
- **Finite-sample intervals under item dependence.** Items generated from shared templates are dependent in ways a cluster structure only partly captures. [Miller (2024)](https://arxiv.org/abs/2411.00640) gives clustered standard errors, but a finite-sample-valid interval for a 30- to 100-item benchmark with unknown dependence has no settled construction. The Edgeworth and bootstrap arguments on this page both assume independent items.

## Further reading

- [Bhattacharya and Ghosh (1978), On the validity of the formal Edgeworth expansion](https://doi.org/10.1214/aos/1176344134). The theorem that makes the expansion on this page rigorous for smooth functions of means, and the conditions it needs.
- [Hall (1988), Theoretical comparison of bootstrap confidence intervals](https://doi.org/10.1214/aos/1176350933). The Edgeworth-based accounting of coverage errors for percentile, bootstrap-t, and corrected intervals, which the second section follows.
- [Sur, Chen, and Candès (2019), The likelihood ratio test in high-dimensional logistic regression is asymptotically a rescaled chi-square](https://arxiv.org/abs/1706.01191). The result that replaces Wilks's degrees of freedom by $\alpha(\gamma)\chi^2_k$, with the equations for $\alpha(\gamma)$.
- [El Karoui and Purdom (2018), Can we trust the bootstrap in high-dimension?](https://arxiv.org/abs/1608.00696). A careful account of how the residual and pairs bootstraps fail in regression once $p/n$ is non-negligible.
- [Miller (2024), Adding error bars to evals](https://arxiv.org/abs/2411.00640). The super-population view of a benchmark, with clustered and paired standard errors and the formulas behind the variance model used here.
- [Card and colleagues (2020), With little power comes great responsibility](https://arxiv.org/abs/2010.06595). Power calculations for NLP benchmark comparisons, showing how often a reported improvement is below the detectable size.
