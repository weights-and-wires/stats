---
tier: postgrad
minutes: 30
sources:
  - title: "Rick Durrett, Probability: Theory and Examples, 5th edition (author's PDF)"
    url: "https://services.math.duke.edu/~rtd/PTE/PTE5_011119.pdf"
  - title: "Terence Tao, 254A Notes 2: the central limit theorem"
    url: "https://terrytao.wordpress.com/2010/01/05/254a-notes-2-the-central-limit-theorem/"
  - title: "MIT OCW 18.175 Theory of Probability, Spring 2014"
    url: "https://ocw.mit.edu/courses/18-175-theory-of-probability-spring-2014/"
  - title: "Giné, Götze, and Mason (1997), When is the Student t-statistic asymptotically standard normal? Annals of Probability 25(3)"
    url: "https://doi.org/10.1214/aop/1024404523"
  - title: "Brown, Cai, and DasGupta (2001), Interval estimation for a binomial proportion, Statistical Science 16(2)"
    url: "https://doi.org/10.1214/ss/1009213286"
---

The core tier stated the Lindeberg-Feller theorem, Kolmogorov's strong law, and the Berry-Esseen bound, and pointed to the literature for the proofs. This page proves the Lindeberg-Feller theorem by the replacement method, which needs no characteristic functions, and uses it to settle when a least squares slope is asymptotically normal. It then proves the strong law under four moments together with the converse, separates the weak law from the strong law by an example, shows the Berry-Esseen rate cannot be improved, maps the boundary between normal and stable limits, and ends with the failure of uniformity that makes a textbook interval unreliable.

## The Lindeberg replacement proof

**Setup.** For each $n$, let $X_{n,1}, \dots, X_{n,n}$ be independent with mean 0 and variances $\sigma_{n,i}^2$ normalised so that $\sum_i \sigma_{n,i}^2 = 1$. Write $S_n = \sum_i X_{n,i}$ and

$$L_n(\varepsilon) = \sum_{i=1}^n \mathbb E\bigl[X_{n,i}^2\,\mathbb 1\{|X_{n,i}| > \varepsilon\}\bigr]$$

**Theorem.** If $L_n(\varepsilon) \to 0$ for every $\varepsilon > 0$, then $S_n \xrightarrow{d} N(0,1)$.

*Step 0: no single variance survives.* For each $i$, $\sigma_{n,i}^2 \le \varepsilon^2 + \mathbb E[X_{n,i}^2\mathbb 1\{|X_{n,i}| > \varepsilon\}] \le \varepsilon^2 + L_n(\varepsilon)$. So $\max_i\sigma_{n,i}^2 \to 0$.

*Step 1: smooth test functions.* Let $f$ be bounded with bounded continuous derivatives up to order three. Let $Z_{n,1}, \dots, Z_{n,n}$ be independent $N(0, \sigma_{n,i}^2)$ variables, independent of the $X$s, so $T_n = \sum_i Z_{n,i} \sim N(0,1)$ exactly. Define the hybrids

$$U_i = \sum_{j<i} X_{n,j} + \sum_{j>i} Z_{n,j}$$

Then $U_i + X_{n,i} = U_{i+1} + Z_{n,i+1}$, so the sum telescopes:

$$f(S_n) - f(T_n) = \sum_{i=1}^n \bigl[f(U_i + X_{n,i}) - f(U_i + Z_{n,i})\bigr]$$

Taylor's theorem gives $f(u + x) = f(u) + xf'(u) + \tfrac12x^2f''(u) + R(u, x)$ with

$$|R(u,x)| \le \min\!\left(\lVert f''\rVert_\infty\,x^2,\ \tfrac16\lVert f'''\rVert_\infty\,|x|^3\right)$$

The first bound comes from the mean-value form of the second-order remainder. The variable $U_i$ is independent of both $X_{n,i}$ and $Z_{n,i}$, which share their first two moments, so the zeroth-, first-, and second-order terms cancel in expectation. Only the remainders remain:

$$\bigl|\mathbb E f(S_n) - \mathbb E f(T_n)\bigr| \le \sum_i \mathbb E|R(U_i, X_{n,i})| + \sum_i \mathbb E|R(U_i, Z_{n,i})|$$

For the $X$ terms, use the cubic bound on $\{|X_{n,i}| \le \varepsilon\}$ and the quadratic bound on its complement:

$$\sum_i \mathbb E|R(U_i, X_{n,i})| \le \frac{\varepsilon\lVert f'''\rVert_\infty}{6}\sum_i\sigma_{n,i}^2 + \lVert f''\rVert_\infty L_n(\varepsilon) = \frac{\varepsilon\lVert f'''\rVert_\infty}{6} + \lVert f''\rVert_\infty L_n(\varepsilon)$$

For the Gaussian terms, $\mathbb E|Z_{n,i}|^3 = 2\sqrt{2/\pi}\,\sigma_{n,i}^3 \le 1.6\,\sigma_{n,i}^2\max_j\sigma_{n,j}$, so their sum is at most $0.27\lVert f'''\rVert_\infty\max_j\sigma_{n,j}$, which tends to 0 by step 0. Hence $\limsup_n|\mathbb E f(S_n) - \mathbb E f(Z)| \le \varepsilon\lVert f'''\rVert_\infty/6$ for every $\varepsilon$, and the limit is 0.

*Step 2: from smooth functions to distribution functions.* Fix $x$ and $\delta > 0$. Choose smooth $f$ and $g$ of the kind in step 1 with $\mathbb 1\{t \le x\} \le f(t) \le \mathbb 1\{t \le x + \delta\}$ and $\mathbb 1\{t \le x - \delta\} \le g(t) \le \mathbb 1\{t \le x\}$. Then

$$\Phi(x - \delta) \le \lim_n \mathbb E g(S_n) \le \liminf_n P(S_n \le x) \le \limsup_n P(S_n \le x) \le \lim_n \mathbb E f(S_n) \le \Phi(x + \delta)$$

and letting $\delta \to 0$ gives $P(S_n \le x) \to \Phi(x)$. $\blacksquare$

The proof shows what the Lindeberg condition controls. Each swap of one $X_{n,i}$ for a Gaussian costs a third-order term, and the total cost is small exactly when no single term is large relative to the scale of the sum.

**Corollaries and the converse.** Lyapunov's condition, $\sum_i\mathbb E|X_{n,i}|^{2+\delta} \to 0$ for some $\delta > 0$, implies Lindeberg's, since $\mathbb E[X^2\mathbb 1\{|X| > \varepsilon\}] \le \varepsilon^{-\delta}\mathbb E|X|^{2+\delta}$. In the i.i.d. case, with $X_{n,i} = X_i/(\sigma\sqrt n)$, $L_n(\varepsilon) = \mathbb E[(X_1^2/\sigma^2)\mathbb 1\{|X_1| > \varepsilon\sigma\sqrt n\}] \to 0$ by dominated convergence. Feller's converse says that if $\max_i\sigma_{n,i}^2 \to 0$ and $S_n \xrightarrow{d} N(0,1)$, then the Lindeberg condition holds, so under asymptotic negligibility the condition is necessary as well as sufficient. For random vectors, the Cramér-Wold device reduces everything to this case. $\mathbf X_n \xrightarrow{d} \mathbf X$ if and only if $\mathbf a^\top\mathbf X_n \xrightarrow{d} \mathbf a^\top\mathbf X$ for every fixed $\mathbf a$, because $\mathbb E[e^{is\mathbf a^\top\mathbf X_n}]$ is the characteristic function of $\mathbf X_n$ evaluated at $s\mathbf a$.

**A worked instance: counting records.** Observe i.i.d. continuous variables and call observation $i$ a record if it exceeds all earlier ones. Its indicator $B_i$ is Bernoulli with $p_i = 1/i$, since each of the first $i$ values is equally likely to be the largest, and a classical result of Rényi says the indicators are independent. The number of records $R_n = \sum_{i \le n}B_i$ has mean $H_n = \sum_{i\le n}1/i \sim \log n$ and variance $s_n^2 = \sum_{i \le n}(1/i)(1 - 1/i) \sim \log n$. The centred summands are bounded by 1 in absolute value, so once $\varepsilon s_n > 1$ every indicator in $L_n(\varepsilon)$ is zero, and the Lindeberg condition holds because $s_n \to \infty$. Hence

$$\frac{R_n - \log n}{\sqrt{\log n}} \xrightarrow{d} N(0,1)$$

after replacing $H_n$ and $s_n$ by $\log n$, which changes the centring by $O(1)$ and is absorbed by Slutsky's theorem since $\sqrt{\log n} \to \infty$. The summands are far from identically distributed, and the rate is $\sqrt{\log n}$ instead of $\sqrt n$. In a million observations, the record count has mean about 14.4 and standard deviation about 3.6. The same argument shows that a sum of independent, uniformly bounded, non-degenerate variables is asymptotically normal exactly when its variance diverges. The "only if" half needs one more tool. If the variance stays bounded, the centred sum converges almost surely to an infinite sum of independent bounded terms. Cramér's decomposition theorem says that if a sum of independent variables is normal, every summand is normal, and a bounded non-degenerate variable is not.

## When is a least squares slope asymptotically normal?

Take the regression through the origin $Y_i = \beta x_i + u_i$ with fixed design points $x_i$ and i.i.d. errors of mean 0 and finite variance $\sigma^2$. The least squares estimate satisfies

$$\frac{\hat\beta_n - \beta}{\sigma/\sqrt{\sum_j x_j^2}} = \sum_{i=1}^n c_{n,i}\,\frac{u_i}{\sigma}, \qquad c_{n,i} = \frac{x_i}{\sqrt{\sum_j x_j^2}}, \quad \sum_i c_{n,i}^2 = 1$$

This is a triangular array with $X_{n,i} = c_{n,i}u_i/\sigma$. For a threshold $\varepsilon > 0$, its Lindeberg sum is at most $\mathbb E\bigl[(u_1^2/\sigma^2)\mathbb 1\{|u_1| > \varepsilon\sigma/\max_i|c_{n,i}|\}\bigr]$, which tends to 0 by dominated convergence whenever

$$\max_{i \le n}\frac{x_i^2}{\sum_{j \le n}x_j^2} \to 0$$

This is the condition usually credited to Eicker and to Hájek and Šidák. It says no single design point carries a fixed share of the information. No assumption on the error distribution beyond a finite variance is needed.

**A design where it fails.** Let $x_i = 2^i$. The last point's share of $\sum_j x_j^2$ tends to $3/4$, and the $k$th from last has share tending to $\tfrac34 4^{-k}$, so $c_{n,n-k} \to (\sqrt3/2)2^{-k}$. Take Rademacher errors, $u_i = \pm1$ with probability $1/2$ each. Then the standardised estimate converges in distribution to

$$\frac{\sqrt3}{2}\sum_{k \ge 0}2^{-k}r_k = \sqrt3\sum_{k\ge0}2^{-(k+1)}r_k \sim \sqrt3\cdot\operatorname{Uniform}(-1,1)$$

where $r_0, r_1, \dots$ are independent fair signs, and a binary expansion with independent fair signs is uniform on $[-1,1]$. The limit has variance 1, as it must, but it is uniform on $[-\sqrt3, \sqrt3]$, not normal. A nominal 90% normal interval, $\pm1.645$ standard errors, has limiting coverage $1.645/\sqrt3 \approx 0.950$, and a nominal 95% interval covers with probability 1. Had the errors been normal, the estimate would be exactly normal for every design. Lindeberg is sufficient, and it becomes necessary only once the terms are negligible.

## The strong law: a four-moment proof and the converse

**Theorem.** If $X_1, X_2, \dots$ are i.i.d. with $\mathbb E[X_1^4] < \infty$, then $\bar X_n \to \mu$ almost surely.

*Proof.* Put $Y_i = X_i - \mu$. Expanding $(\sum_i Y_i)^4$, every term containing some index exactly once has expectation 0. What remains is $n$ terms $\mathbb E[Y^4]$ and $3n(n-1)$ terms $\sigma^4$:

$$\mathbb E\Bigl[\Bigl(\sum_{i=1}^n Y_i\Bigr)^4\Bigr] = n\,\mathbb E[Y^4] + 3n(n-1)\sigma^4 \le Cn^2$$

Markov's inequality gives $P(|\bar Y_n| > \varepsilon) \le Cn^2/(n^4\varepsilon^4) = C/(n^2\varepsilon^4)$, which is summable in $n$. By the first Borel-Cantelli lemma, $|\bar Y_n| > \varepsilon$ happens only finitely often, almost surely. Intersecting over $\varepsilon = 1/m$ for $m = 1, 2, \dots$ gives $\bar Y_n \to 0$ almost surely. $\blacksquare$

Etemadi's proof reaches the sharp hypothesis $\mathbb E|X_1| < \infty$, and needs only pairwise independence. It truncates at level $i$, proves convergence along the geometric subsequence $\lfloor\alpha^k\rfloor$ by Chebyshev and Borel-Cantelli, and fills the gaps between subsequence terms by monotonicity after splitting into positive and negative parts.

**The converse is short.** Suppose $\mathbb E|X_1| = \infty$. Since $\mathbb E|X_1| = \int_0^\infty P(|X_1| > t)\,dt \le 1 + \sum_{n\ge1}P(|X_1| > n)$, the series $\sum_n P(|X_n| > n)$ diverges. The events $\{|X_n| > n\}$ are independent, so the second Borel-Cantelli lemma says $|X_n| > n$ infinitely often, almost surely. But if $\bar X_n$ converged almost surely to a finite limit $c$, then $X_n/n = \bar X_n - \tfrac{n-1}{n}\bar X_{n-1} \to c - c = 0$, which is impossible. This proves the "only if" half of the core tier's statement of Kolmogorov's law.

**The weak law can hold when the strong law fails.** The following example is a symmetric version of Durrett's Exercise 2.2.5 (see also his Exercise 2.2.4). Let $X$ be symmetric with $P(|X| > x) = e/(x\log x)$ for $x \ge e$. Then $\mathbb E|X| \ge \int_e^\infty e/(x\log x)\,dx = \infty$, so by the converse $\bar X_n$ does not converge almost surely. But $xP(|X| > x) = e/\log x \to 0$, which is Feller's condition for the weak law. With symmetric truncated means equal to 0, it gives $\bar X_n \xrightarrow{p} 0$. The failure of the strong law is dramatic. For every $C > 0$, $\sum_nP(|X| > Cn) = \sum_n e/\bigl(Cn\log(Cn)\bigr) = \infty$, so $|X_n| > Cn$ infinitely often by the second Borel-Cantelli lemma. Since $X_n/n = \bar X_n - \tfrac{n-1}{n}\bar X_{n-1}$, one of $|\bar X_n|$ and $|\bar X_{n-1}|$ exceeds $C/2$ each time, so $\limsup_n|\bar X_n| = \infty$ almost surely. The sample mean is close to 0 with high probability at each large $n$, yet along almost every sample path it makes excursions of unbounded size. The difference between the two laws is the difference between "at each time" and "eventually always".

## Berry-Esseen: the rate is sharp, and so nearly is the constant

**The rate $n^{-1/2}$ cannot be improved.** Let $X_i$ be Bernoulli with $p = 1/2$ and $n$ even. The standardised sum has an atom at 0 of mass $\binom{n}{n/2}2^{-n} \sim \sqrt{2/(\pi n)}$. A continuous $\Phi$ cannot follow a jump, so

$$\sup_x\bigl|F_n(x) - \Phi(x)\bigr| \ge \tfrac12\binom{n}{n/2}2^{-n} \sim \frac{1}{\sqrt{2\pi n}}$$

For this distribution $\rho/\sigma^3 = 1$, since $\mathbb E|X - \tfrac12|^3 = \sigma^3 = 1/8$. At $n = 100$ the exact supremum is $0.0398$, against Shevtsova's upper bound $0.4748/\sqrt{100} = 0.0475$. At $n = 1000$ the figures are $0.0126$ and $0.0150$. The bound is within 20% of the truth. Esseen showed that no constant below $(\sqrt{10} + 3)/(6\sqrt{2\pi}) \approx 0.4097$ can work for all distributions, so the best constant lies in $[0.4097, 0.4748]$.

**Why a supremum is the right target.** Pólya's theorem says that if $F_n \to F$ pointwise and $F$ is continuous, the convergence is uniform. For $\varepsilon > 0$, choose $x_0 < x_1 < \cdots < x_k$ with $F(x_j) = j/k$ and $1/k < \varepsilon$. Monotonicity of $F_n$ and $F$ traps every $x$ between neighbouring grid points, which gives $\sup_x|F_n(x) - F(x)| \le \max_j|F_n(x_j) - F(x_j)| + 1/k$. So the central limit theorem already gives uniform convergence, and Berry-Esseen supplies its rate.

**How the proof goes.** Esseen's smoothing inequality bounds the Kolmogorov distance by characteristic functions. If $G$ has density bounded by $m$, then for every $T > 0$,

$$\sup_x|F(x) - G(x)| \le \frac1\pi\int_{-T}^T\left|\frac{\varphi_F(t) - \varphi_G(t)}{t}\right|dt + \frac{24m}{\pi T}$$

For the standardised sum, a third-order expansion gives $|\varphi_n(t) - e^{-t^2/2}| \le C\rho|t|^3e^{-t^2/4}/(\sigma^3\sqrt n)$ over a range $|t| \le c\sigma^3\sqrt n/\rho$. Taking $T$ at the end of that range makes both terms of order $\rho/(\sigma^3\sqrt n)$.

## Between normal and stable limits

**The normal domain of attraction is larger than finite variance.** A distribution lies in the domain of attraction of the normal, meaning $(S_n - b_n)/a_n \xrightarrow{d} N(0,1)$ for some constants, exactly when the truncated second moment $\mu(x) = \mathbb E[X^2\mathbb 1\{|X| \le x\}]$ is slowly varying. Finite variance is the case where $\mu(x)$ has a finite limit. Take the symmetric density $|x|^{-3}$ on $|x| \ge 1$. Then $P(|X| > x) = x^{-2}$, $\mathbb E[X^2] = \infty$, and $\mu(x) = 2\log x$, which is slowly varying. The scale $a_n$ solves $n\,\mu(a_n) \approx a_n^2$, giving $a_n \sim \sqrt{n\log n}$ and

$$\frac{S_n}{\sqrt{n\log n}} \xrightarrow{d} N(0,1)$$

The limit is normal, but the rate is not $\sqrt n$, and no standard error of the form $\sigma/\sqrt n$ exists, because there is no finite $\sigma$. The t-interval nevertheless survives. The sample standard deviation $S$ grows too, like $\sqrt{\log n}$, and it grows at exactly the rate needed: $\sqrt n\,\bar X/S \xrightarrow{d} N(0,1)$ because the Student statistic normalises itself. [Giné, Götze, and Mason (1997)](https://doi.org/10.1214/aop/1024404523) proved that the Student statistic is asymptotically standard normal exactly when $X$ lies in the domain of attraction of the normal, so this example is covered. In simulation with this density, the nominal 95% t-interval covers about 95% to 96% of the time at $n = 100$, 1000, and 10,000. What fails is any formula built on $\sigma$, and the $\sqrt n$ rate, not the self-normalised interval.

**Below $\alpha = 2$, the limit is stable.** If $P(|X| > x) = x^{-\alpha}L(x)$ with $L$ slowly varying and $0 < \alpha < 2$, and the tails balance, meaning $P(X > x)/P(|X| > x)$ converges, then $(S_n - b_n)/a_n$ converges to an $\alpha$-stable law with $a_n = n^{1/\alpha}\tilde L(n)$ for a slowly varying $\tilde L$. A symmetric $\alpha$-stable variable has characteristic function $e^{-c|t|^\alpha}$. For i.i.d. copies, the mean has characteristic function $\bigl[e^{-c|t/n|^\alpha}\bigr]^n = e^{-cn^{1-\alpha}|t|^\alpha}$, so $\bar X$ has the law of $n^{1/\alpha - 1}X$. For $\alpha = 1$, the Cauchy case, the mean does not move, as the undergraduate tier showed.

**What this does to inference.** Pareto data with shape $\alpha = 1.5$ and scale 1 have mean 3 and infinite variance. The strong law holds, since $\mathbb E|X| < \infty$, but $\bar X - \mu$ shrinks like $n^{-1/3}$, not $n^{-1/2}$, and its fluctuations are skewed stable. In simulation, the nominal 95% t-interval covers the true mean about 70% of the time at $n = 100$, 76% at $n = 1000$, and 79% at $n = 10{,}000$. More data does not bring the coverage back to 95%. Self-normalisation fails here because this Pareto law lies outside the domain of attraction of the normal, which is the other half of the Giné-Götze-Mason characterisation: the Student statistic then has a non-normal limit.

## Uniformity in the parameter

Every limit theorem on this page is stated for a fixed distribution. Statistical procedures are used over a whole family of distributions, and pointwise convergence can hide a failure that no sample size cures.

The binomial proportion is the standard example. For fixed $p \in (0,1)$, $\sqrt n(\hat p - p)/\sqrt{\hat p(1-\hat p)} \xrightarrow{d} N(0,1)$ by the central limit theorem and Slutsky's theorem, so the Wald interval $\hat p \pm 1.96\sqrt{\hat p(1-\hat p)/n}$ has asymptotic coverage 95% at every $p$. The following exact coverages at $n = 100$, computed by summing binomial probabilities, show how that promise behaves:

| $p$ | 0.5 | 0.2 | 0.05 | 0.01 | 0.005 |
|---|---|---|---|---|---|
| Wald coverage | 0.943 | 0.933 | 0.877 | 0.633 | 0.394 |

As $p \to 0$ with $n$ fixed, $\hat p = 0$ with probability tending to 1, the interval collapses to the single point $\{0\}$, and it excludes $p$. So $\inf_p$ coverage equals 0 for every $n$. The interval's confidence coefficient is zero, even though its pointwise asymptotic coverage is correct everywhere.

The Berry-Esseen bound explains where the uniformity fails. For a Bernoulli variable,

$$\frac{\rho}{\sigma^3} = \frac{p^2 + (1-p)^2}{\sqrt{p(1-p)}}$$

which is about $9.85$ at $p = 0.01$ and grows without bound as $p \to 0$. The normal approximation needs $n$ large compared with $1/p$, which is the regime $np \to \infty$. When $np$ stays bounded, the correct limit is Poisson, and a uniformly valid method has to use it, or use an interval such as Wilson's, which inverts a test instead of plugging in $\hat p$. Brown, Cai, and DasGupta (2001) document the Wald interval's erratic coverage even at moderate $p$, and [Confidence intervals](/book/16-confidence-intervals) takes up the alternatives. The general lesson is that a uniform statement over a family needs uniform control of the Lindeberg or Lyapunov quantity over that family, and a pointwise theorem does not provide it.

## Further reading

- [Rick Durrett, Probability: Theory and Examples](https://services.math.duke.edu/~rtd/PTE/PTE5_011119.pdf). Chapters 2 and 3 give Etemadi's strong law, Feller's weak law, the Lindeberg-Feller theorem with its converse, Berry-Esseen, and stable laws with domains of attraction.
- [Terence Tao, 254A Notes 2: the central limit theorem](https://terrytao.wordpress.com/2010/01/05/254a-notes-2-the-central-limit-theorem/). Proves the central limit theorem three ways, moment method, Fourier method, and Lindeberg swapping, and compares what each gives.
- [MIT OCW 18.175, Theory of Probability](https://ocw.mit.edu/courses/18-175-theory-of-probability-spring-2014/). Graduate lecture notes following Durrett, useful for the Borel-Cantelli arguments and characteristic-function proofs.
- [Brown, Cai, and DasGupta (2001), Interval estimation for a binomial proportion](https://doi.org/10.1214/ss/1009213286). The case study behind the uniformity section, with exact coverage plots and the recommended replacements.
