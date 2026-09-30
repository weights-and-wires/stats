---
tier: research
minutes: 26
sources:
  - title: "Ross (2011), Fundamentals of Stein's method"
    url: "https://arxiv.org/abs/1109.1880"
  - title: "Goldstein (2010), Bounds on the constant in the mean central limit theorem"
    url: "https://arxiv.org/abs/0906.5145"
  - title: "Chernozhukov, Chetverikov, and Kato (2013), Gaussian approximations and multiplier bootstrap for maxima of sums of high-dimensional random vectors"
    url: "https://arxiv.org/abs/1212.6906"
  - title: "Chernozhukov, Chetverikov, and Kato (2017), Central limit theorems and bootstrap in high dimensions"
    url: "https://arxiv.org/abs/1412.3661"
  - title: "Chernozhukov, Chetverikov, Kato, and Koike (2022), Improved central limit theorem and bootstrap approximations in high dimensions"
    url: "https://arxiv.org/abs/1912.10529"
  - title: "Chernozhukov, Chetverikov, and Koike (2020), Nearly optimal central limit theorem and bootstrap approximations in high dimensions"
    url: "https://arxiv.org/abs/2012.09513"
  - title: "Chernozhukov, Chetverikov, and Kato (2017), Detailed proof of Nazarov's inequality"
    url: "https://arxiv.org/abs/1711.10696"
  - title: "Robbins (1970), Statistical methods related to the law of the iterated logarithm, Annals of Mathematical Statistics 41(5)"
    url: "https://doi.org/10.1214/aoms/1177696786"
  - title: "Howard, Ramdas, McAuliffe, and Sekhon (2021), Time-uniform, nonparametric, nonasymptotic confidence sequences"
    url: "https://arxiv.org/abs/1810.08240"
  - title: "Waudby-Smith, Arbour, Sinha, Kennedy, and Ramdas (2021), Time-uniform central limit theory and asymptotic confidence sequences"
    url: "https://arxiv.org/abs/2103.06476"
  - title: "Waudby-Smith and Ramdas (2020), Estimating means of bounded random variables by betting"
    url: "https://arxiv.org/abs/2010.09686"
  - title: "Zhang, Bengio, Hardt, Recht, and Vinyals (2017), Understanding deep learning requires rethinking generalization"
    url: "https://arxiv.org/abs/1611.03530"
  - title: "Nagarajan and Kolter (2019), Uniform convergence may be unable to explain generalization in deep learning"
    url: "https://arxiv.org/abs/1902.04742"
  - title: "Dziugaite and Roy (2017), Computing nonvacuous generalization bounds for deep (stochastic) neural networks with many more parameters than training data"
    url: "https://arxiv.org/abs/1703.11008"
---

The core tier named three research programmes: Stein's method for rates under dependence, high-dimensional central limit theorems over rectangles, and time-uniform inference. It also named concentration as the engine of generalisation bounds. This page works one instance of each technique to the end: a complete Stein bound, the balancing argument that produced the first high-dimensional rate, the mixture martingale behind a confidence sequence, and the union-bound calculation that makes a generalisation bound vacuous for a large network. The open problems at the end are stated against those calculations.

## Stein's method, worked for a sum of independent terms

**The characterisation.** For $Z \sim N(0,1)$ and any absolutely continuous $f$ with $\mathbb E|f'(Z)| < \infty$, integration by parts with $\phi'(z) = -z\phi(z)$ gives

$$\mathbb E\bigl[f'(Z) - Zf(Z)\bigr] = 0$$

Conversely, a random variable satisfying this identity for enough test functions is standard normal. Stein's idea is to measure how far $W$ is from normal by how badly it fails the identity.

**The Stein equation.** For a test function $h$, let $f_h$ solve $f'(w) - wf(w) = h(w) - \mathbb E h(Z)$. Substituting $W$ and taking expectations,

$$\mathbb E h(W) - \mathbb E h(Z) = \mathbb E\bigl[f_h'(W) - Wf_h(W)\bigr]$$

The Wasserstein distance is $d_W(W, Z) = \sup_h|\mathbb E h(W) - \mathbb E h(Z)|$ over 1-Lipschitz $h$. For such $h$ the solution satisfies $\lVert f_h''\rVert_\infty \le 2$, which is Lemma 2.5 in Ross (2011). The problem becomes a bound on $\mathbb E[f'(W) - Wf(W)]$ uniformly over $f$ with $\lVert f''\rVert_\infty \le 2$. The normal distribution has disappeared from it.

**The leave-one-out calculation.** Let $W = \sum_i\xi_i$ with independent mean-zero $\xi_i$ and $\sum_i\mathbb E\xi_i^2 = 1$, and let $W_i = W - \xi_i$, which is independent of $\xi_i$. Since $\mathbb E[\xi_i f(W_i)] = 0$,

$$\mathbb E[Wf(W)] = \sum_i\mathbb E\bigl[\xi_i\bigl(f(W_i + \xi_i) - f(W_i)\bigr)\bigr] = \sum_i\mathbb E\xi_i^2\,\mathbb E f'(W_i) + \sum_i\mathbb E[\xi_iR_i]$$

where $f(W_i + \xi_i) - f(W_i) = \xi_if'(W_i) + R_i$ and $|R_i| \le \tfrac12\lVert f''\rVert_\infty\xi_i^2$. Writing $\mathbb E f'(W) = \sum_i\mathbb E\xi_i^2\,\mathbb E f'(W)$ and subtracting,

$$\bigl|\mathbb E[f'(W) - Wf(W)]\bigr| \le \sum_i\mathbb E\xi_i^2\,\mathbb E|f'(W) - f'(W_i)| + \sum_i\mathbb E|\xi_iR_i| \le \lVert f''\rVert_\infty\sum_i\left(\mathbb E\xi_i^2\,\mathbb E|\xi_i| + \tfrac12\mathbb E|\xi_i|^3\right)$$

Lyapunov's inequality gives $\mathbb E\xi_i^2\,\mathbb E|\xi_i| \le \mathbb E|\xi_i|^3$, and $\lVert f''\rVert_\infty \le 2$, so

$$d_W(W, Z) \le 3\sum_i\mathbb E|\xi_i|^3 = \frac{3\,\mathbb E|X_1 - \mu|^3}{\sigma^3\sqrt n} \quad\text{in the i.i.d. case}$$

**The instance in numbers.** For exponential data, $\mathbb E|X - 1|^3 = 12/e - 2 \approx 2.415$. The table compares this bound with Goldstein's (2010) improved bound, which shows that constant 1 can replace 3, and with the true distance computed from the exact Gamma law:

| $n$ | bound, constant 3 | Goldstein, constant 1 | true $d_W$ |
|---|---|---|---|
| 100 | 0.724 | 0.241 | 0.032 |
| 1000 | 0.229 | 0.076 | 0.010 |

The rate is right, and the constants are loose by a factor of about 7 even with the improved constant, because the bound must hold for every distribution with the same third moment. The best possible constant is not known: Goldstein shows it is at most 1 and at least about 0.535. Two more lessons come from this instance. First, the Kolmogorov distance follows only at a cost, $d_K \le (2/\pi)^{1/4}\sqrt{d_W}$, which turns $n^{-1/2}$ into $n^{-1/4}$. Getting $n^{-1/2}$ in Kolmogorov distance needs a separate smoothing or concentration argument, because the Stein solution for an indicator has no bounded second derivative. Second, the proof used independence in one place only: $W_i$ independent of $\xi_i$. Replace $W_i$ by $W$ minus a *neighbourhood* of $\xi_i$, and the same calculation goes through for dependency graphs. Ross's Theorem 3.5 gives, for maximal neighbourhood size $D$,

$$d_W(W, Z) \le \frac{D^2}{\sigma^3}\sum_i\mathbb E|X_i|^3 + \frac{\sqrt{26}\,D^{3/2}}{\sqrt\pi\,\sigma^2}\sqrt{\sum_i\mathbb E X_i^4}$$

with $W = \sum_iX_i/\sigma$. A moving-window statistic with fixed window $w$ has $D = 2w - 1$ and $\sigma^2$ of order $n$, so the bound is of order $n^{-1/2}$. How far $D$ can grow depends on how $\sigma^2$ scales. With bounded summands and $\sigma^2 \asymp n$, the two terms are of order $D^2/\sqrt n$ and $D^{3/2}/\sqrt n$, so the bound becomes vacuous once $D$ reaches order $n^{1/4}$. If the neighbours are positively correlated enough that $\sigma^2 \asymp nD$, both terms are of order $\sqrt{D/n}$, and the bound survives for any $D = o(n)$. The open problems return to the first regime.

## High-dimensional central limit theorems: ingredients and rates

The target is

$$\rho_n = \sup_{A \in \mathcal A^{\mathrm{re}}}\bigl|P(S_n \in A) - P(G \in A)\bigr|, \qquad S_n = \frac{1}{\sqrt n}\sum_{i=1}^n\mathbf X_i \in \mathbb R^p$$

over the hyperrectangles $\mathcal A^{\mathrm{re}}$, where $G$ is Gaussian with the same covariance as $S_n$. The case $A = \{x : \max_jx_j \le t\}$ carries the difficulty, and three ingredients handle it.

- **A smooth maximum.** $F_\beta(x) = \beta^{-1}\log\sum_{j=1}^pe^{\beta x_j}$ satisfies $\max_jx_j \le F_\beta(x) \le \max_jx_j + (\log p)/\beta$. Its derivatives, summed over coordinates, grow like powers of $\beta$ and do not grow with $p$.
- **Interpolation.** Apply the Lindeberg swap of the postgraduate tier to $m(x) = g_\delta(F_\beta(x) - t)$, where $g_\delta$ smooths an indicator over width $\delta$. The summed third derivatives of $m$ are of order $\delta^{-3} + \beta\delta^{-2} + \beta^2\delta^{-1}$.
- **Anti-concentration.** Nazarov's inequality: if $Y$ is a centred Gaussian vector with $\mathbb E Y_j^2 \ge \sigma^2$ for all $j$, then for every $y$ and $\delta > 0$, $P(Y \le y + \delta) - P(Y \le y) \le (\delta/\sigma)(\sqrt{2\log p} + 2)$. This converts an error in the *argument* of the maximum into an error in *probability*, at a cost of only $\sqrt{\log p}$.

**A scaling heuristic for the balancing.** The following calculation tracks only the leading powers. It ignores the truncation needed for unbounded $\mathbf X_i$, the difference between $\log p$ and $\log(pn)$, the lower-order terms, and the constant in the variance lower bound that Nazarov's inequality needs. Take $\beta = (\log p)/\delta$, so the smoothing shifts the threshold by at most $2\delta$. All three derivative terms become of order $(\log p)^2\delta^{-3}$. Write $M^3 = n^{-1}\sum_i\mathbb E\max_j|X_{ij}|^3$. The swap costs $(\log p)^2M^3/(\delta^3\sqrt n)$, and the smoothing costs $\delta\sqrt{\log p}$ through Nazarov's inequality. Balancing the two gives $\delta^4 \asymp (\log p)^{3/2}M^3/\sqrt n$, and the total error

$$\rho_n \lesssim \left(\frac{M^6(\log p)^7}{n}\right)^{1/8}$$

This matches the first result, Chernozhukov, Chetverikov, and Kato (2013). Their equation (11), proved by exactly this Lindeberg route, is $C(\log^7(pn)/n)^{1/8}\bigl(\bar{\mathbb E}[S_i^3]\bigr)^{1/4}$ with $S_i$ a coordinatewise maximum. The leading term of their Theorem 2.2, $n^{-1/8}M_3^{3/4}(\log(pn))^{7/8}$, where $M_3$ is their third-moment constant and a fourth-moment alternative enters through a maximum, has the same powers of $n$ and of the logarithm. The dimension enters only through $\log p$, so $p$ can grow like $e^{n^c}$.

The following list gives the line of work that sharpened the exponent, each result stated for hyperrectangles with a moment or boundedness constant $B_n$:

- Chernozhukov, Chetverikov, and Kato (2017): $(B_n^2\log^7(pn)/n)^{1/6}$, through a refined Slepian-Stein interpolation.
- Chernozhukov, Chetverikov, Kato, and Koike (2022): $(B_n^2\log^5(pn)/n)^{1/4}$, through an iterative randomised Lindeberg method.
- Chernozhukov, Chetverikov, and Koike (2020): $(B_n^2\log^3 p/n)^{1/2}\log n$ for bounded vectors with non-degenerate covariance, which matches the one-dimensional $n^{-1/2}$ rate up to logarithms.

The non-degeneracy condition is where Nazarov's inequality enters: it needs every coordinate variance bounded below. The multiplier and empirical bootstraps inherit these rates, which is why they are the practical tools for simultaneous inference on many coordinates.

## Time-uniform limit theory: why peeking fails and what replaces it

**Peeking fails with probability one.** For i.i.d. data with variance $\sigma^2$, the law of the iterated logarithm says $\limsup_n S_n/\sqrt{2n\log\log n} = \sigma$ almost surely, where $S_n$ is the centred partial sum. Since $\sqrt{2\log\log n} \to \infty$, for any fixed $z$ the event $|S_n| > z\sigma\sqrt n$ happens infinitely often. An analyst who recomputes a fixed-$n$ 95% interval after every observation, and stops when it excludes the true mean, will eventually stop, almost surely. In a simulation of 40,000 Gaussian paths, checking at every $n$ from 10 to 10,000 excluded the true mean at some point on about 59.5% of paths.

**The mixture martingale.** For standard Gaussian increments, $M_n(\lambda) = \exp(\lambda S_n - \lambda^2n/2)$ is a nonnegative martingale with mean 1 for each $\lambda$. Mixing over $\lambda \sim N(0, r^2)$ preserves both properties and gives, by completing the square,

$$M_n = \frac{1}{\sqrt{1 + nr^2}}\exp\!\left(\frac{r^2S_n^2}{2(1 + nr^2)}\right)$$

Ville's inequality for nonnegative supermartingales says $P(\exists n : M_n \ge 1/\alpha) \le \alpha$. Solving $M_n \ge 1/\alpha$ for $S_n$ gives Robbins's boundary: with probability at least $1 - \alpha$, simultaneously for all $n$,

$$\left|\bar X_n - \mu\right| \le \sigma\sqrt{\frac{2(nr^2 + 1)}{n^2r^2}\log\!\left(\frac{\sqrt{nr^2 + 1}}{\alpha}\right)}$$

With $\alpha = 0.05$ and $r^2 \approx 0.0082$, the value that minimises the width at $n = 1000$, the half-width at $n = 1000$ is $0.096\sigma$, against $0.062\sigma$ for the fixed-$n$ interval, a factor of about $1.55$. The factor grows slowly, to about $1.82$ at $n = 10^5$, because the boundary scales like $\sqrt{\log n/n}$. In the same simulation, the sequence was ever violated on about 3.7% of paths, with a Monte Carlo standard error of 0.1 points, inside the promised 5%. Stitching boundaries over geometric epochs, as in Howard and colleagues (2021), brings the width down to the iterated-logarithm rate $\sqrt{\log\log n/n}$, which the law of the iterated logarithm shows no valid sequence can beat.

**From Gaussian to general data.** Robbins's argument needs sub-Gaussian increments and a known $\sigma$. Waudby-Smith and colleagues (2021) remove both, asymptotically. A strong approximation in the sense of Strassen couples the whole partial-sum process with a Brownian motion, up to an error of $o(\sqrt{n\log\log n})$ almost surely, so the Gaussian boundary applies with $\hat\sigma_n$ plugged in. This is the time-uniform analogue of using the central limit theorem with Slutsky's theorem. For bounded data, the betting confidence sequences of Waudby-Smith and Ramdas are valid at every finite $n$ and adapt to the unknown variance.

## Concentration in generalisation bounds, derived

**Hoeffding and the union bound.** If $a \le X \le b$, Hoeffding's lemma gives $\mathbb E e^{s(X - \mathbb EX)} \le e^{s^2(b-a)^2/8}$. A Chernoff bound for the mean of $n$ independent copies then gives $P(\bar X_n - \mu \ge t) \le e^{-2nt^2/(b-a)^2}$. For a loss in $[0,1]$ and a finite class $\mathcal H$ of predictors, with empirical risk $\hat R(h)$ and true risk $R(h)$, a union bound over $\mathcal H$ and both tails gives

$$P\Bigl(\sup_{h\in\mathcal H}|\hat R(h) - R(h)| > t\Bigr) \le 2|\mathcal H|e^{-2nt^2}$$

so with probability at least $1 - \delta$, every $h$ satisfies $|\hat R(h) - R(h)| \le \sqrt{\log(2|\mathcal H|/\delta)/(2n)}$. This is the law of large numbers made uniform over a class, and the price of uniformity is $\log|\mathcal H|$.

**The numbers that make it vacuous.** With $|\mathcal H| = 10^6$, $n = 10^4$, and $\delta = 0.05$, the bound is $0.030$, a useful statement. Next, count a network with $10^7$ parameters stored at 32 bits as a finite class. Then $\log|\mathcal H| = 3.2 \times 10^8 \times \log 2 \approx 2.2 \times 10^8$, and the bound is about 105 for a risk that lies in $[0,1]$. Replacing $\log|\mathcal H|$ by a Rademacher complexity does not rescue it. Zhang and colleagues (2017) showed that standard networks fit random labels, so the complexity of the class they can reach is close to maximal. Nagarajan and Kolter (2019) went further and showed that even bounds restricted to the hypotheses gradient descent reaches can fail. Dziugaite and Roy (2017) obtained non-vacuous bounds by a different route. They bounded the risk of a *distribution* over weights near the trained network, with a PAC-Bayes argument whose complexity term is a divergence from a prior, not a count of the class.

**Back to evaluation.** The same inequalities give intervals for a benchmark score. With $n = 500$ items and observed accuracy $0.70$, the central limit theorem gives a 95% half-width of $1.96\sqrt{0.21/500} \approx 0.040$, and Hoeffding gives $\sqrt{\log(40)/1000} \approx 0.061$. Hoeffding's interval is valid at every $n$ but pays for the worst-case variance $1/4$. The central limit theorem interval uses the estimated variance but is only asymptotically valid. Empirical-Bernstein and betting intervals close most of the gap while keeping finite-sample validity.

## Open problems, stated against the calculations

Each of the following problems names the step in the calculations on this page that has no satisfactory replacement:

- **The best rate under weak moment conditions.** [Chernozhukov, Chetverikov, and Koike](https://arxiv.org/abs/2012.09513) reach the nearly $n^{-1/2}$ rate over rectangles for bounded vectors and give moment-based versions for unbounded ones, all under a non-degenerate covariance. What rate is achievable when the coordinates have only a few polynomial moments, and whether any dimension-free rate survives a degenerate covariance where Nazarov's inequality is unavailable, are open, as is the right analogue for classes richer than rectangles, such as sparsely convex sets.
- **Stein bounds under large, weak dependence.** With $\sigma^2 \asymp n$, the $D^2$ factor in [Ross's dependency-graph bound](https://arxiv.org/abs/1109.1880) makes it vacuous once neighbourhoods reach order $n^{1/4}$, which is the case for statistics built on long-range structure such as attention weights or overlapping evaluation templates. A bound that depends on the *strength* of dependence rather than the *count* of dependent pairs, with explicit constants, would cover these cases.
- **Finite-sample confidence sequences under a variance assumption only.** Nonasymptotic sequences at the iterated-logarithm rate exist for bounded and sub-Gaussian data. Under only a finite variance, the available sequences are asymptotic, through strong approximation, whose rate needs more moments to be quantitative. Closing the gap between the two is open.
- **A limit theory for generalisation where uniform convergence fails.** The union-bound calculation shows why counting fails. PAC-Bayes shows a divergence can replace the count. What is missing is a theory that predicts, before training, which divergence will be small for a given architecture and data distribution.

## Further reading

- [Ross (2011), Fundamentals of Stein's method](https://arxiv.org/abs/1109.1880). The survey behind the first section, with the Stein solution bounds, the dependency-graph theorem, and the exchangeable-pair method.
- [Goldstein (2010), Bounds on the constant in the mean central limit theorem](https://arxiv.org/abs/0906.5145). The zero-bias proof that the best Wasserstein constant for i.i.d. sums is at most 1, against a lower bound of about 0.535.
- [Chernozhukov, Chetverikov, and Kato (2017), Central limit theorems and bootstrap in high dimensions](https://arxiv.org/abs/1412.3661). The hyperrectangle result and its bootstrap, the paper most applications cite.
- [Waudby-Smith and colleagues (2021), Time-uniform central limit theory and asymptotic confidence sequences](https://arxiv.org/abs/2103.06476). How strong approximation turns Robbins's Gaussian boundary into a time-uniform analogue of the central limit theorem interval.
- [Howard, Ramdas, McAuliffe, and Sekhon (2021), Time-uniform, nonparametric, nonasymptotic confidence sequences](https://arxiv.org/abs/1810.08240). The unified supermartingale framework, including the stitching construction that reaches the iterated-logarithm rate.
- [Dziugaite and Roy (2017), Computing nonvacuous generalization bounds for deep (stochastic) neural networks](https://arxiv.org/abs/1703.11008). The PAC-Bayes computation that gives a non-vacuous bound where the counting argument of the fourth section gives 105.
