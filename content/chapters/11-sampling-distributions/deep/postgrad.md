---
tier: postgrad
minutes: 30
sources:
  - title: "Lukacs (1942), A characterization of the normal distribution, Annals of Mathematical Statistics 13(1)"
    url: "https://projecteuclid.org/journals/annals-of-mathematical-statistics/volume-13/issue-1/A-Characterization-of-the-Normal-Distribution/10.1214/aoms/1177731647.full"
  - title: "Kawata and Sakamoto (1949), On the characterisation of the normal population by the independence of the sample mean and the sample variance, Journal of the Mathematical Society of Japan 1(2)"
    url: "https://doi.org/10.2969/jmsj/00120111"
  - title: "Ogawa and Olkin (2008), A tale of two countries: the Craig-Sakamoto-Matusita theorem, Journal of Statistical Planning and Inference 138"
    url: "https://doi.org/10.1016/j.jspi.2005.09.010"
  - title: "MIT OCW 18.655 Mathematical Statistics, Spring 2016"
    url: "https://ocw.mit.edu/courses/18-655-mathematical-statistics-spring-2016/"
  - title: "Richard Weber, Statistics (Cambridge Part IB) lecture notes"
    url: "http://www.statslab.cam.ac.uk/~rrw1/stats/"
  - title: "Larry Wasserman, CMU 36-705 Intermediate Statistics course page"
    url: "https://www.stat.cmu.edu/~larry/=stat705/"
---

The core tier stated Cochran's theorem and gave the step that carries it. This page gives the whole proof, including the linear-algebra lemma that the rank condition hides, then proves the converse the core tier cited as a "classical characterization result": independence of $\bar X$ and $S^2$ forces normality, already at a single sample size. The remaining sections write out the Jacobians for $t$ and $F$, derive the Poisson-mixture form of the noncentral chi-square and use it for power, derive the order-statistic results that need no normality, and put a counterexample against each condition.

## A complete proof of Cochran's theorem

**Theorem.** Let $\mathbf Z \sim N(0, I_n)$ and let $A_1, \dots, A_k$ be symmetric $n \times n$ matrices with $\sum_j A_j = I_n$ and $\operatorname{rank}(A_j) = r_j$. If $\sum_j r_j = n$, then the quadratic forms $Q_j = \mathbf Z^\top A_j \mathbf Z$ are independent with $Q_j \sim \chi^2_{r_j}$.

The hypothesis $\lVert \mathbf z\rVert^2 = \sum_j \mathbf z^\top A_j \mathbf z$ for all $\mathbf z$ is equivalent to $\sum_j A_j = I_n$, because a quadratic form determines its symmetric matrix by polarisation. Everything then rests on the following lemma.

**Lemma.** Under $\sum_j A_j = I_n$ and $\sum_j r_j = n$, each $A_j$ is an orthogonal projection, and $A_i A_j = 0$ for $i \ne j$.

*Proof.* By the spectral theorem, write $A_j = U_j D_j U_j^\top$, where $U_j$ is $n \times r_j$ with orthonormal columns and $D_j$ is the $r_j \times r_j$ diagonal matrix of non-zero eigenvalues. Stack the blocks into the square matrix $U = [U_1 \mid \cdots \mid U_k]$, which is $n \times n$ because the ranks add to $n$, and set $D = \operatorname{diag}(D_1, \dots, D_k)$. Then

$$I_n = \sum_j A_j = U D U^\top$$

The left side has rank $n$, so $U$ and $D$ are invertible. Put $M = U^\top U$, which is invertible. Multiplying $I = UDU^\top$ on the left by $U^\top$ and on the right by $U$ gives $M = MDM$, so $DM = I$ and $M = D^{-1}$. The matrix $D^{-1}$ is diagonal. The diagonal blocks of $M$ are $U_j^\top U_j = I_{r_j}$, so every diagonal entry of $M$ is 1. Hence $D^{-1} = I$, so $D = I$ and $M = I$. The last identity says $U$ is orthogonal, so $U_i^\top U_j = 0$ for $i \ne j$, and $A_j = U_j U_j^\top$ is the orthogonal projection onto the column space of $U_j$. $\blacksquare$

*Proof of the theorem.* Let $\mathbf W = U^\top \mathbf Z$. Since $U$ is orthogonal, $\mathbf W \sim N(0, U^\top U) = N(0, I_n)$. Partition $\mathbf W$ into blocks $\mathbf W_{(j)} = U_j^\top \mathbf Z$ of sizes $r_1, \dots, r_k$. Then $Q_j = \mathbf Z^\top U_j U_j^\top \mathbf Z = \lVert \mathbf W_{(j)}\rVert^2$. The blocks use disjoint coordinates of an i.i.d. standard normal vector, so they are independent, and each $Q_j$ is a sum of $r_j$ squared standard normals. $\blacksquare$

The lemma deserves a remark. Nothing in the hypothesis said the $A_j$ were positive semidefinite, or idempotent. Rank additivity alone forces both.

The same argument with $\mathbf Z \sim N(\boldsymbol\mu, I_n)$ gives $\mathbf W_{(j)} \sim N(U_j^\top\boldsymbol\mu, I_{r_j})$, so the $Q_j$ are still independent, and $Q_j$ is noncentral chi-square with $r_j$ degrees of freedom and noncentrality $\lVert U_j^\top \boldsymbol\mu\rVert^2 = \boldsymbol\mu^\top A_j \boldsymbol\mu$.

**The one-way analysis of variance as a corollary.** Take $G$ groups with $n_g$ observations each, $N = \sum_g n_g$, and $X_{gi} \sim N(\mu_g, \sigma^2)$ independently. Write $\bar X_{g\cdot}$ for the group means and $\bar X$ for the grand mean. The identity

$$\sum_{g,i}(X_{gi} - \bar X)^2 = \sum_g n_g(\bar X_{g\cdot} - \bar X)^2 + \sum_{g,i}(X_{gi} - \bar X_{g\cdot})^2$$

is a decomposition of $\lVert \mathbf X - \bar X\mathbf 1\rVert^2$ by projections onto the group-indicator space with the constant removed, of rank $G-1$, and onto its orthogonal complement, of rank $N - G$. Adding the rank-1 projection onto $\mathbf 1$ completes a decomposition of $I_N$ with ranks $1 + (G-1) + (N-G) = N$. Cochran's theorem then gives

$$F = \frac{\sum_g n_g(\bar X_{g\cdot} - \bar X)^2/(G-1)}{\sum_{g,i}(X_{gi} - \bar X_{g\cdot})^2/(N-G)} \sim F_{G-1,\,N-G}\bigl(\lambda\bigr), \qquad \lambda = \frac{\sum_g n_g(\mu_g - \bar\mu)^2}{\sigma^2}$$

where $\bar\mu = N^{-1}\sum_g n_g \mu_g$, and the numerator is noncentral while the denominator stays central. Under $H_0: \mu_1 = \cdots = \mu_G$, $\lambda = 0$ and the ratio is central $F$.

**Generalisation to a general covariance.** Let $\mathbf X \sim N(0, \Sigma)$ with $\Sigma$ positive definite, and write $\mathbf X = \Sigma^{1/2}\mathbf Z$. Then $\mathbf X^\top A\mathbf X = \mathbf Z^\top C\mathbf Z$ with $C = \Sigma^{1/2}A\Sigma^{1/2}$ symmetric. The MGF of $\mathbf Z^\top C\mathbf Z$ is $\prod_i(1 - 2s\lambda_i)^{-1/2}$ over the eigenvalues $\lambda_i$ of $C$. If it equals $(1-2s)^{-r/2}$ near $s = 0$, squaring and inverting both sides gives $\prod_i(1 - 2s\lambda_i) = (1-2s)^r$ on an interval, hence as polynomials in $s$. Unique factorisation of polynomials then forces exactly $r$ eigenvalues to equal 1 and the rest to equal 0. So $\mathbf X^\top A\mathbf X \sim \chi^2_r$ exactly when $C$ is a rank-$r$ projection, and $C^2 = C$ unwinds to the condition $A\Sigma A = A$. For independence, suppose $A\Sigma B = 0$, so that $CD = 0$ with $D = \Sigma^{1/2}B\Sigma^{1/2}$. For symmetric matrices, $CD = 0$ puts the range of $D$ inside the null space of $C$, which is the orthogonal complement of the range of $C$. Each quadratic form depends on $\mathbf Z$ only through its projection onto its own range, and projections of a standard normal vector onto orthogonal subspaces are independent. So $A\Sigma B = 0$ implies $\mathbf X^\top A\mathbf X$ and $\mathbf X^\top B\mathbf X$ are independent. This is the easy half of the Craig-Sakamoto theorem. The other half, necessity, says that independence forces $A\Sigma B = 0$. It is true, but it is the hard direction: Craig's 1943 argument for it was flawed, and several later published proofs also had gaps. Driscoll and Gundberg (1986, *The American Statistician* 40, 65-70) trace that history, and [Ogawa and Olkin (2008)](https://doi.org/10.1016/j.jspi.2005.09.010) tell the parallel story of Sakamoto's and Matusita's work in Japan. Generalised least squares, and any model with a known error covariance, uses these two conditions in place of the identity-covariance statement.

## Independence of the mean and variance, and its converse

**A second proof, by Basu's theorem.** Fix $\sigma^2$ and consider the family $N(\mu, \sigma^2)$ with $\mu \in \mathbb R$. The statistic $\bar X$ is complete and sufficient for $\mu$. The vector of residuals $(X_1 - \bar X, \dots, X_n - \bar X)$ has a distribution free of $\mu$, because shifting every $X_i$ by a constant leaves it unchanged, so $S^2$ is ancillary. Basu's theorem, treated in [Sufficiency and data reduction](/book/15-sufficiency-and-data-reduction), says a complete sufficient statistic is independent of every ancillary statistic. So $\bar X$ and $S^2$ are independent for this $\sigma^2$, and $\sigma^2$ was arbitrary. This proof explains *why* the fact holds: $S^2$ carries no information about the location, and $\bar X$ carries all of it.

**The converse (Lukacs, 1942).** Let $X_1, \dots, X_n$, with $n \ge 2$, be i.i.d. with finite variance $\sigma^2 > 0$. If $\bar X$ and $S^2$ are independent, then the $X_i$ are normal.

*Proof.* Let $\varphi(t) = \mathbb E[e^{itX_1}]$. A finite second moment makes $\varphi$ twice continuously differentiable, with $\mathbb E[X e^{itX}] = -i\varphi'(t)$ and $\mathbb E[X^2 e^{itX}] = -\varphi''(t)$. Expand

$$(n-1)S^2 = \frac{n-1}{n}\sum_i X_i^2 - \frac1n\sum_{i \ne j} X_i X_j$$

and multiply by $e^{it\sum_l X_l}$. Taking expectations term by term, and using independence across observations,

$$\mathbb E\!\left[(n-1)S^2 e^{it\sum_l X_l}\right] = (n-1)\left[-\varphi''(t)\varphi(t)^{n-1} + \varphi'(t)^2\varphi(t)^{n-2}\right]$$

Independence of $S^2$ from $\bar X$, and hence from $\sum_l X_l$, makes the same expectation equal to $\mathbb E[(n-1)S^2]\,\varphi(t)^n = (n-1)\sigma^2\varphi(t)^n$. On any interval around 0 where $\varphi \ne 0$, dividing by $(n-1)\varphi^n$ gives

$$\frac{\varphi''}{\varphi} - \left(\frac{\varphi'}{\varphi}\right)^2 = -\sigma^2, \qquad\text{that is,}\qquad \frac{d^2}{dt^2}\log\varphi(t) = -\sigma^2$$

With $\log\varphi(0) = 0$ and $(\log\varphi)'(0) = i\mu$, integration gives $\varphi(t) = \exp(i\mu t - \sigma^2 t^2/2)$ on that interval. This function never vanishes. Take the largest interval around 0 on which $\varphi \ne 0$. If it had a finite endpoint, continuity would give $\varphi = \exp(i\mu t - \sigma^2t^2/2) \ne 0$ at the endpoint, contradicting maximality. So the identity holds on all of $\mathbb R$, and $X_1 \sim N(\mu, \sigma^2)$ by uniqueness of characteristic functions. $\blacksquare$

The core tier stated the characterisation for all sample sizes together. The proof shows one sample size $n \ge 2$ is enough. [Kawata and Sakamoto (1949)](https://doi.org/10.2969/jmsj/00120111) removed the finite-variance assumption, at the cost of a harder argument, and Zinger (1951) reached the same conclusion independently. The practical message is unchanged: the exact t-distribution is a property of the normal family, not a device that extends to other populations.

## The t and F densities, with the Jacobians written out

**The t density.** Let $Z \sim N(0,1)$ be independent of $V \sim \chi^2_\nu$, and change variables from $(z, v)$ to $(t, v)$ with $z = t\sqrt{v/\nu}$. The Jacobian is $\partial z/\partial t = \sqrt{v/\nu}$, so

$$f_T(t) = \int_0^\infty \frac{e^{-t^2 v/(2\nu)}}{\sqrt{2\pi}}\cdot\frac{v^{\nu/2 - 1}e^{-v/2}}{2^{\nu/2}\Gamma(\nu/2)}\cdot\sqrt{\frac v\nu}\;dv = \frac{1}{\sqrt{2\pi\nu}\,2^{\nu/2}\Gamma(\nu/2)}\int_0^\infty v^{\frac{\nu+1}{2}-1}e^{-\frac v2\left(1 + \frac{t^2}{\nu}\right)}dv$$

The remaining integral is $\Gamma\bigl(\tfrac{\nu+1}{2}\bigr)\bigl(2/(1 + t^2/\nu)\bigr)^{(\nu+1)/2}$. The powers of 2 combine to $2^{1/2}$, and $2^{1/2}/\sqrt{2\pi} = 1/\sqrt\pi$, which leaves the density the core tier stated.

**The F density through the Beta distribution.** Let $U \sim \chi^2_{d_1}$ and $V \sim \chi^2_{d_2}$ be independent, and write $a = d_1/2$, $c = d_2/2$. Change variables to $s = u + v$ and $b = u/(u+v)$, so $u = bs$ and $v = (1-b)s$ with Jacobian $s$. The joint density becomes

$$\propto (bs)^{a-1}\bigl((1-b)s\bigr)^{c-1}e^{-s/2}\,s = b^{a-1}(1-b)^{c-1}\cdot s^{a+c-1}e^{-s/2}$$

which factorises. So $B = U/(U+V) \sim \operatorname{Beta}(a, c)$, independent of $U + V \sim \chi^2_{d_1+d_2}$. Since $F = (U/d_1)/(V/d_2) = (d_2/d_1)\,B/(1-B)$, a one-dimensional change of variables with $b = d_1x/(d_2 + d_1x)$ and $db/dx = d_1d_2/(d_2+d_1x)^2$ gives

$$f_F(x) = \frac{1}{\mathrm B(a,c)}\left(\frac{d_1}{d_2}\right)^{a}\frac{x^{a-1}}{(1 + d_1x/d_2)^{a+c}}, \qquad x > 0$$

which is the core tier's formula with $\mathrm B(a,c) = \Gamma(a)\Gamma(c)/\Gamma(a+c)$. The Beta route gives more than the density. It shows that F-tests and Beta tail probabilities are the same computation, and that $\mathbb E[F] = d_2\,\mathbb E[1/V] = d_2/(d_2 - 2)$ for $d_2 > 2$.

## The noncentral chi-square as a Poisson mixture

Let $\mathbf Z \sim N(\boldsymbol\mu, I_\nu)$ and $Q = \lVert \mathbf Z\rVert^2$. Rotational invariance means the law of $Q$ depends on $\boldsymbol\mu$ only through $\lambda = \lVert\boldsymbol\mu\rVert^2$, so take $\boldsymbol\mu = (\sqrt\lambda, 0, \dots, 0)$. Then $Q = (Z_1 + \sqrt\lambda)^2 + \chi^2_{\nu-1}$, with the two terms independent. Completing the square in a Gaussian integral gives $\mathbb E[e^{s(Z_1 + \delta)^2}] = (1-2s)^{-1/2}\exp\bigl(\delta^2 s/(1-2s)\bigr)$ for $s < 1/2$, so

$$M_Q(s) = (1-2s)^{-\nu/2}\exp\!\left(\frac{\lambda s}{1-2s}\right) = \sum_{m=0}^\infty e^{-\lambda/2}\frac{(\lambda/2)^m}{m!}(1-2s)^{-(\nu+2m)/2}$$

using $\lambda s/(1-2s) = -\lambda/2 + (\lambda/2)/(1-2s)$ and the exponential series. Each term is a Poisson weight times the MGF of $\chi^2_{\nu+2m}$. So $\chi^2_\nu(\lambda)$ is a $\chi^2_{\nu + 2M}$ variable with $M \sim \operatorname{Poisson}(\lambda/2)$. The mean $\nu + \lambda$ and variance $2\nu + 4\lambda$ follow from the MGF.

The mixture form proves something a power analysis needs. The family $\chi^2_{\nu+2m}$ is stochastically increasing in $m$, and $\operatorname{Poisson}(\lambda/2)$ is stochastically increasing in $\lambda$. So $\chi^2_\nu(\lambda)$ is stochastically increasing in $\lambda$, and the power $P(\chi^2_\nu(\lambda) > \chi^2_{\nu,\alpha})$ of any chi-square test increases with the noncentrality. The same holds for noncentral $F$ in its numerator noncentrality.

**A power calculation.** A one-sample two-sided t-test at $\alpha = 0.05$ with $n = 16$ faces the alternative $\mu - \mu_0 = 0.75\sigma$. The statistic is noncentral $t_{15}$ with noncentrality $\delta\sqrt n/\sigma = 0.75 \times 4 = 3$. The critical value is $t_{15,0.025} \approx 2.131$, and the exact power is

$$P\bigl(|t_{15}(3)| > 2.131\bigr) \approx 0.801$$

The normal approximation $\Phi(3 - 1.96) + \Phi(-3 - 1.96) \approx 0.851$ overstates it by five points, because it ignores the variability of $S$. The smallest $n$ giving $90\%$ power for the same effect is $n = 21$, with power about $0.905$.

**A power calculation through the mixture.** Take the one-way analysis of variance from the first section with $G = 3$ groups of $n_g = 10$ observations, and group means $\bar\mu - 0.5\sigma$, $\bar\mu$, and $\bar\mu + 0.5\sigma$. The noncentrality is $\lambda = 10(0.25 + 0 + 0.25) = 5$, and the $5\%$ critical value is $F_{2,27,0.05} \approx 3.354$. The statistic is $\bigl[\chi^2_2(\lambda)/2\bigr]/\bigl[\chi^2_{27}/27\bigr]$ with independent numerator and denominator. Conditional on $M = m$, the numerator is $\chi^2_{2+2m}/2$, so the statistic equals $\tfrac{2+2m}{2}F_{2+2m,27}$. Averaging over $M \sim \operatorname{Poisson}(2.5)$ gives

$$\text{power} = \sum_{m=0}^\infty e^{-2.5}\frac{2.5^m}{m!}\,P\!\left(F_{2+2m,27} > \frac{2 \times 3.354}{2+2m}\right) \approx 0.458$$

Every term is a central $F$ tail, which any table or library evaluates. The $m = 0$ term contributes $0.082 \times 0.050$, the size of the test, and the terms from $m = 0$ to $5$, which carry $96\%$ of the Poisson weight, already sum to $0.419$. The result agrees with a direct noncentral-$F$ routine. Raising the design to $n_g = 21$ per group gives $\lambda = 10.5$, critical value $F_{2,60,0.05} \approx 3.150$, and power about $0.815$. That is the smallest group size reaching $80\%$ power for this configuration of means.

## Order statistics without normality

**The Beta representation.** Let $X_1, \dots, X_n$ be i.i.d. with continuous distribution function $F$. Then $U_i = F(X_i)$ are i.i.d. uniform on $(0,1)$, and $F$ is non-decreasing, so $F(X_{(k)}) = U_{(k)}$. For uniforms, $U_{(k)} \le u$ exactly when at least $k$ of the $U_i$ fall below $u$:

$$P(U_{(k)} \le u) = \sum_{j=k}^n \binom nj u^j(1-u)^{n-j}$$

Differentiating in $u$, the terms telescope and leave only $\frac{n!}{(k-1)!(n-k)!}u^{k-1}(1-u)^{n-k}$. So $F(X_{(k)}) \sim \operatorname{Beta}(k, n-k+1)$ for every continuous population, with mean $k/(n+1)$. The core tier's density for $X_{(k)}$ follows by the change of variables $u = F(x)$.

**A distribution-free interval for the median.** Let $m$ be the population median. The event $X_{(j)} \le m < X_{(k)}$ says that between $j$ and $k-1$ observations fall below $m$, and each observation does so with probability $1/2$. So

$$P\bigl(X_{(j)} \le m < X_{(k)}\bigr) = \sum_{i=j}^{k-1}\binom ni 2^{-n}$$

exactly, whatever the continuous population. With $n = 15$, $j = 4$, and $k = 12$, the coverage is $0.9648$. This is the exactness that survives without normality: it comes from counting, not from the shape of $F$.

**Exponential spacings (the Rényi representation).** For i.i.d. exponential data with rate 1, the ordered sample has density $n!\,e^{-\sum_i x_{(i)}}$ on $0 < x_{(1)} < \cdots < x_{(n)}$. Using $\sum_i x_{(i)} = \sum_{i=1}^n (n-i+1)(x_{(i)} - x_{(i-1)})$ with $x_{(0)} = 0$, the normalised spacings $D_i = (n-i+1)(X_{(i)} - X_{(i-1)})$ come from a linear map with Jacobian determinant $n!$. Their density is $e^{-\sum_i d_i}$ on $d_i > 0$, so $D_1, \dots, D_n$ are i.i.d. exponential with rate 1. Every linear combination of exponential order statistics then has an exact and computable law. The main application is life testing under Type II censoring: put $n$ items on test and stop at the $r$th failure. The total time on test, $\sum_{i \le r}X_{(i)} + (n-r)X_{(r)}$, telescopes to $D_1 + \cdots + D_r$. For lifetimes with rate $\theta$, twice $\theta$ times the total time on test is therefore exactly $\chi^2_{2r}$, which gives an exact confidence interval for the mean lifetime from a test that never waits for the last failures.

## Counterexamples at each condition

**Rank additivity cannot be dropped.** Take $A_1 = A_2 = \tfrac12 I_n$, so $A_1 + A_2 = I_n$ but the ranks add to $2n$. Then $Q_1 = Q_2 = \lVert\mathbf Z\rVert^2/2$. These are identical, so not independent. Each has mean $n/2$ and variance $n/2$, while a $\chi^2_{n/2}$ variable would have variance $n$, so neither is chi-square.

**Zero correlation is not independence.** For a symmetric population, $\mu_3 = 0$ and $\operatorname{Cov}(\bar X, S^2) = \mu_3/n = 0$. Lukacs's theorem still says $\bar X$ and $S^2$ are dependent unless the population is normal. For uniform data on $(0,1)$ with $n = 2$, $\bar X = (X_1 + X_2)/2$ and $S^2 = (X_1 - X_2)^2/2$. If $\bar X < 1/4$, then both observations are below $1/2$, so $|X_1 - X_2| < 1/2$ and $S^2 < 1/8$. So $P(S^2 > 1/8,\ \bar X < 1/4) = 0$, while $P(S^2 > 1/8)\,P(\bar X < 1/4) = \tfrac14 \cdot \tfrac18 = \tfrac1{32}$.

**Independence of the observations matters, and Cochran shows exactly how much.** Let $\mathbf X \sim N\bigl(\mu\mathbf 1, \sigma^2[(1-\rho)I + \rho J]\bigr)$, an equicorrelated normal sample, as arises when every observation shares one random batch effect. With $P = I - J/n$, a direct computation gives $P\Sigma P = \sigma^2(1-\rho)P$ and $P\Sigma\mathbf 1 = 0$. So $(n-1)S^2/\bigl(\sigma^2(1-\rho)\bigr) \sim \chi^2_{n-1}$, still independent of $\bar X \sim N\bigl(\mu, \sigma^2(1 + (n-1)\rho)/n\bigr)$. The t-statistic is therefore an exact multiple of a t variable:

$$\frac{\sqrt n(\bar X - \mu)}{S} \sim \sqrt{\frac{1 + (n-1)\rho}{1-\rho}}\; t_{n-1}$$

With $n = 20$ and $\rho = 0.1$, the factor is about $1.795$, and a nominal $5\%$ t-test rejects a true null with probability $P(|t_{19}| > 2.093/1.795) \approx 0.258$. A correlation of $0.1$, too small to see in a scatter plot, multiplies the error rate by five.

**Equal variances matter for the pooled two-sample test.** With unequal variances there is no exact pivot for $\mu_1 - \mu_2$. This is the Behrens-Fisher problem. The pooled t-statistic is then not $t$-distributed, and its size depends on which group has the larger variance. By simulation, with $n_1 = 5$, $\sigma_1 = 3$, $n_2 = 20$, and $\sigma_2 = 1$, the nominal $5\%$ pooled test rejects about $27\%$ of the time. Swap the variances between the groups and it rejects about $0.2\%$ of the time. Welch's approximation holds the size near $5.4\%$ in the first case, but it is an approximation, not an exact result.

## Further reading

- [Lukacs (1942), A characterization of the normal distribution](https://projecteuclid.org/journals/annals-of-mathematical-statistics/volume-13/issue-1/A-Characterization-of-the-Normal-Distribution/10.1214/aoms/1177731647.full). The three-page original of the converse proved on this page, with the characteristic-function argument in its first form.
- [MIT OCW 18.655, Mathematical Statistics](https://ocw.mit.edu/courses/18-655-mathematical-statistics-spring-2016/). Graduate lecture notes whose session on Gaussian linear models puts the chi-square and F results of this page to work, next to sessions on sufficiency and asymptotics.
- [Richard Weber's Cambridge Part IB Statistics notes](http://www.statslab.cam.ac.uk/~rrw1/stats/). Short, rigorous chapters on normal sample theory and the analysis of variance, useful for seeing Cochran's theorem applied to designed experiments.
- [Larry Wasserman's CMU 36-705 course page](https://www.stat.cmu.edu/~larry/=stat705/). Lecture notes that place these exact results next to the concentration and asymptotic tools that replace them outside the normal family.
