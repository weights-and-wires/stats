---
tier: research
minutes: 26
sources:
  - title: "Duchi, Lecture notes on statistics and information theory (Stanford STATS 311)"
    url: "https://web.stanford.edu/class/stats311/lecture-notes.pdf"
  - title: "Duchi, Jordan, and Wainwright (2013), Local privacy, data processing inequalities, and statistical minimax rates"
    url: "https://arxiv.org/abs/1302.3203"
  - title: "Kunisky, Wein, and Bandeira (2019), Notes on computational hardness of hypothesis testing: predictions using the low-degree likelihood ratio"
    url: "https://arxiv.org/abs/1907.11636"
  - title: "Hastie, Montanari, Rosset, and Tibshirani (2022), Surprises in high-dimensional ridgeless least squares interpolation"
    url: "https://arxiv.org/abs/1903.08560"
  - title: "Ma, Verchand, and Samworth (2024), High-probability minimax lower bounds"
    url: "https://arxiv.org/abs/2406.13447"
  - title: "Mohamed, Rosca, Figurnov, and Mnih (2020), Monte Carlo gradient estimation in machine learning"
    url: "https://arxiv.org/abs/1906.10652"
---

## Le Cam's two-point method, worked on a normal mean

Every minimax lower bound in the core tier's list starts from the same reduction to testing.
If two parameter values are far apart but their data distributions are close,
no estimator can be accurate at both. The worked instance below recovers the
$1/n$ rate for a normal mean with an explicit constant, which makes the method
concrete before it is generalised.

**Lemma (reduction to testing).** Let $\theta_0, \theta_1 \in \Theta$ with
$|\theta_1 - \theta_0| \ge 2\delta$. For any estimator $T$,

$$\max_{j \in \{0,1\}} P_{\theta_j}\big(|T - \theta_j| \ge \delta\big) \ge \frac{1 - \operatorname{TV}(P_{\theta_0}, P_{\theta_1})}{2}$$

*Proof.* Define the test $\psi = \mathbf 1\{|T - \theta_1| < |T - \theta_0|\}$. If
$\psi = 1$ under $\theta_0$, then $T$ is at least as close to $\theta_1$, so
$|T - \theta_0| \ge \delta$ by the triangle inequality; the same holds with the
roles swapped. So the maximum on the left is at least
$\tfrac12\big(P_{\theta_0}(\psi = 1) + P_{\theta_1}(\psi = 0)\big)$, and the sum of
the two error probabilities of any test is at least $1 - \operatorname{TV}$ by
the definition of total variation. $\square$

Markov's inequality turns this into a risk bound:
$\max_j \mathbb{E}_{\theta_j}(T - \theta_j)^2 \ge \delta^2\,(1 - \operatorname{TV})/2$.

Apply it to $X_1, \dots, X_n \sim N(\theta, 1)$ with $\theta_0 = 0$ and
$\theta_1 = h/\sqrt n$. The sample mean is sufficient, so the total variation
between the two product measures equals that between $N(0, 1/n)$ and
$N(h/\sqrt n, 1/n)$, which is $2\Phi(h/2) - 1$. With $\delta = h/(2\sqrt n)$ the
bound becomes

$$\inf_T \sup_\theta \mathbb{E}_\theta(T - \theta)^2 \ge \frac{h^2}{4n}\big(1 - \Phi(h/2)\big) = \frac{u^2\big(1 - \Phi(u)\big)}{n}, \qquad u = h/2$$

Maximising over $u$ gives $u \approx 1.19$ and a constant of about $0.166$. So
the minimax risk is at least $0.166/n$, against the exact value $1/n$ attained
by $\bar X$. The rate is right and the constant is off by a factor of six, which
is typical: two-point bounds are built for rates, not constants. The choice
$h \asymp 1$ is forced. A larger separation makes the hypotheses easy to tell
apart, and a smaller one makes $\delta$ negligible.

The same template covers any regular parametric family, with
$\operatorname{TV}$ controlled by Pinsker's inequality,
$\operatorname{TV} \le \sqrt{\operatorname{KL}/2}$, and
$\operatorname{KL}(P_{\theta_0}^n \,\|\, P_{\theta_1}^n) = n\operatorname{KL}(P_{\theta_0} \,\|\, P_{\theta_1}) \approx \tfrac12 n I(\theta_0)(\theta_1 - \theta_0)^2$.
Tensorisation of the Kullback-Leibler divergence, its additivity over
independent coordinates, is what makes $n$ appear as a multiplier, and it is the
step that breaks under dependence, adaptivity, and privacy.

## Assouad's lemma and the factor of dimension

Two points cannot see dimension. For $X_1, \dots, X_n \sim N_d(\theta, I_d)$ the
exact minimax risk under $\lVert\cdot\rVert^2$ is $d/n$, and any two-point bound
stays at order $1/n$. The fix is to test many coordinates at once.

**Lemma (Assouad, in the form needed here).** Index parameters by the hypercube,
$\theta_v = \delta v$ for $v \in \{-1, +1\}^d$. Then for any estimator $T$,

$$\max_v \mathbb{E}_{\theta_v}\lVert T - \theta_v\rVert^2 \ge \frac{d\,\delta^2}{2}\Big(1 - \max_{v \sim v'} \operatorname{TV}(P_{\theta_v}, P_{\theta_{v'}})\Big)$$

where $v \sim v'$ means the two vertices differ in one coordinate.

*Proof.* Let $\hat v_j = +1$ if $T_j \ge 0$ and $-1$ otherwise. If
$\hat v_j \ne v_j$, then $|T_j - \delta v_j| \ge \delta$, so
$\lVert T - \theta_v\rVert^2 \ge \delta^2 \sum_j \mathbf 1\{\hat v_j \ne v_j\}$.
Bound the maximum over $v$ by the average over all $2^d$ vertices, and pair each
$v$ with the neighbour $v^{(j)}$ that flips coordinate $j$. The events
$\{\hat v_j \ne v_j\}$ and $\{\hat v_j \ne v^{(j)}_j\}$ are complements, so
$P_v(\hat v_j \ne v_j) + P_{v^{(j)}}(\hat v_j \ne v^{(j)}_j) \ge 1 - \operatorname{TV}(P_v, P_{v^{(j)}})$.
Averaging over pairs gives at least $(1 - \max \operatorname{TV})/2$ for each of
the $d$ coordinates. $\square$

For the Gaussian, neighbours differ in one coordinate by $2\delta$, so
$\operatorname{TV} = 2\Phi(\delta\sqrt n) - 1$. With $u = \delta\sqrt n$ the
bound is $(d/n)\,u^2\big(1 - \Phi(u)\big)$, and the same maximisation gives
$0.166\,d/n$. The dimension enters because Assouad decomposes the loss into $d$
separate two-point problems, each costing $\delta^2$.

Fano's method, the third tool, handles parameter sets without product
structure, such as sparse vectors. It states that for $M$ hypotheses with
pairwise separation $2\delta$ and $V$ uniform on them,
$\inf_T \max_j P_j(d(T, \theta_j) \ge \delta) \ge 1 - \big(I(V; X) + \log 2\big)/\log M$,
with the mutual information bounded by the largest pairwise Kullback-Leibler
divergence. A packing of $\{\lVert\theta\rVert_0 \le s\}$ with
$\log M \asymp s\log(d/s)$ is what produces the $s\log(d/s)/n$ rate of sparse
regression.

## Where nonparametric exponents come from

Minimax rates over function classes are the research-level form of this
chapter's bias-variance trade-off. The lower bound and the upper bound choose
the same bandwidth, and that coincidence is the whole story.

Let $\mathcal F$ be the densities on $[0,1]$ that are Hölder smooth of order
$\beta$ with constant $L$ and bounded below near a point $x_0$. The target is
$f(x_0)$.

**Lower bound.** Take $f_0 \in \mathcal F$ in the interior of the class and
$f_1 = f_0 + L h^\beta K\big((x - x_0)/h\big)$, where $K$ is a smooth bump with
$\int K = 0$, small enough that $f_1 \ge 0$ and $f_1 \in \mathcal F$. The
separation is $|f_1(x_0) - f_0(x_0)| = L h^\beta K(0)$. The divergence is
controlled by the $\chi^2$ bound,
$\operatorname{KL}(f_1 \,\|\, f_0) \le \int (f_1 - f_0)^2/f_0 \le C L^2 h^{2\beta + 1}$,
so $\operatorname{KL}(f_1^n \,\|\, f_0^n) \le C n L^2 h^{2\beta+1}$. Choose
$h = n^{-1/(2\beta+1)}$ to hold this at a constant. Le Cam's lemma then gives
squared-error risk at least $c\,h^{2\beta} = c\,n^{-2\beta/(2\beta+1)}$.

**Upper bound.** A kernel estimator with bandwidth $h$ and a kernel of order
$\lfloor\beta\rfloor$ has bias at most $C h^\beta$ and variance at most
$C/(nh)$. Its mean squared error is minimised at $h \asymp n^{-1/(2\beta+1)}$,
where it is of order $n^{-2\beta/(2\beta+1)}$.

The perturbation that fools every test is exactly the bias that a kernel of
bandwidth $h$ cannot resolve. So the exponent $2\beta/(2\beta+1)$ is not a
property of kernels. It belongs to the class. Setting $\beta \to \infty$ recovers
the parametric $n^{-1}$, and the gap between the two is the price of not knowing
a finite-dimensional form.

## Constraints that move the rate

The core tier listed privacy and computation as open fronts. The precise
statements show how each one enters the proof.

**Local privacy.** Under $\alpha$-local differential privacy, each observation
passes through a randomised channel before the statistician sees it. Duchi,
Jordan, and Wainwright prove a strong data-processing inequality: the channel
contracts the Kullback-Leibler divergence between the two induced output laws
to order $\alpha^2\operatorname{TV}^2$ between the input laws. Substituted into
Le Cam's and Assouad's arguments, this reduces the effective sample size from
$n$ to roughly $n\alpha^2/d$ in many $d$-dimensional problems. For estimating
$\mathbb{E}[X]$ when only $\operatorname{Var}(X) \le 1$ is known, the rate drops
from $1/n$ to $1/\sqrt{n\alpha^2}$, a change in exponent and not only in
constant. The same proof template applies with tensorisation replaced by a
contraction.

**Central privacy.** The core tier cited Cai, Wang, and Zhang for $(\varepsilon, \delta)$
differential privacy with a trusted curator. For a $d$-dimensional Gaussian
mean, their bound adds a privacy term of order
$d^2\log(1/\delta)/(n^2\varepsilon^2)$ to the usual $d/n$. The lower bound comes
from a reduction to fingerprinting codes, a different kind of argument from the
divergence bounds in the preceding sections.

**Computation.** An information-theoretic lower bound rules out every
estimator. A computational lower bound must rule out efficient ones, and no
unconditional technique does this for average-case statistical problems. The
field proceeds by reductions from the planted clique problem, where a clique of
size slightly above $2\log_2 n$ in a random graph on $n$ vertices is detectable
by exhaustive search while the best known polynomial-time algorithms need size of
order $\sqrt n$. [Brennan, Bresler, and Huleihel](https://arxiv.org/abs/1806.07508) map this gap onto sparse PCA,
submatrix detection, and other problems. The complementary heuristic is the
low-degree method: compute the projection $L_n^{\le D}$ of the likelihood ratio
onto polynomials of degree at most $D$. If $\lVert L_n^{\le D}\rVert$ stays
bounded for $D$ of order $\log^{1+\epsilon} n$, the problem is predicted to be
hard for polynomial-time algorithms.

## Bias and variance in an overparameterised model, derived

The core tier's machine learning section cited double descent. The simplest
exact model shows what happened to the bias-variance decomposition.

Let $y = X\beta + \varepsilon$ with $X \in \mathbb{R}^{n \times p}$ having i.i.d.
$N(0,1)$ entries, $\varepsilon \sim N(0, \sigma^2 I_n)$, and
$\lVert\beta\rVert^2 = r^2$ fixed as $p$ varies. The estimator is the
minimum-norm least-squares solution $\hat\beta = X^{+}y$, and the risk is
$\mathbb{E}\lVert\hat\beta - \beta\rVert^2$, which is also the excess prediction
risk for an isotropic test point.

For $p < n - 1$, $\hat\beta$ is ordinary least squares, unbiased, with risk
$\sigma^2\,\mathbb{E}\operatorname{tr}\big((X^\top X)^{-1}\big) = \sigma^2 p/(n - p - 1)$
by the mean of an inverse Wishart matrix.

For $p > n + 1$, write $\hat\beta = X^{+}X\beta + X^{+}\varepsilon$, where
$X^{+}X = P$ projects onto the row space of $X$, a uniformly random
$n$-dimensional subspace of $\mathbb{R}^p$. The squared bias is
$\mathbb{E}\lVert(I - P)\beta\rVert^2 = r^2(1 - n/p)$ by rotational invariance.
The variance is
$\sigma^2\,\mathbb{E}\operatorname{tr}\big((XX^\top)^{-1}\big) = \sigma^2 n/(p - n - 1)$.
So

$$R(p) = \begin{cases} \sigma^2\dfrac{p}{n - p - 1}, & p < n - 1 \\[8pt] r^2\Big(1 - \dfrac{n}{p}\Big) + \sigma^2\dfrac{n}{p - n - 1}, & p > n + 1 \end{cases}$$

With $n = 100$ and $r^2 = \sigma^2 = 1$, the risk is 1.02 at $p = 50$, 10.0 at
$p = 90$, 11.2 at $p = 110$, 1.51 at $p = 200$, and 1.01 at $p = 1000$. A
simulation of 300 draws at $p = 50, 200, 400$ gives 1.05, 1.52, and 1.08
against the formula's 1.02, 1.51, and 1.08.

Two features break the classical picture. The variance is not monotone in
complexity: it explodes at the interpolation threshold $p = n$ and then falls,
because among many interpolating solutions the minimum-norm one spreads the
noise over more directions. And beyond $p = n$ the estimator is biased although
nothing was regularised explicitly, because the pseudoinverse shrinks towards
zero in the directions it cannot see. That is a shrinkage effect, like
James-Stein's, produced by an algorithm rather than by a penalty. In this isotropic model the
second descent approaches $r^2$ from above and never beats the best
underparameterised fit. Hastie and colleagues show that it can win when
features are only proxies for a latent signal, and Bartlett, Long, Lugosi, and
Tsigler characterise through two effective ranks of the covariance when the
interpolator is consistent.

Estimator choice also happens inside the training loop. Adam's moment estimate, with
decay rate $\gamma \in (0,1)$ and $m_0 = 0$, is
$m_t = (1 - \gamma)\sum_{s \le t}\gamma^{t-s}g_s$. It has
$\mathbb{E}[m_t] = (1 - \gamma^t)\,\mathbb{E}[g]$ when gradients are
stationary, so the published update divides by $1 - \gamma^t$, an exact
unbiasedness correction. Gradient estimators for discrete or stochastic
computation face the trade-off of this chapter directly. The score-function
estimator is unbiased with high variance. The reparameterisation estimator is
also unbiased and usually far less variable, but it needs a differentiable
sampling path. For discrete variables, continuous relaxations and the
straight-through estimator buy lower variance with bias. Mohamed and colleagues
survey these estimators and compare their bias and variance.

## Open problems, stated precisely

Four problems sit one level below the core tier's list.

- **The low-degree conjecture.** Show that bounded $\lVert L_n^{\le D}\rVert$
  for $D = \log^{1+\epsilon} n$ implies failure of every polynomial-time test,
  for a class of noise-robust problems. The unrestricted statement is false.
  [Holmgren and Wein](https://arxiv.org/abs/2004.08454) construct direct
  counterexamples, and Zadik, Song, Wein, and Bruna exhibit a natural
  clustering problem where lattice-reduction algorithms succeed below the
  low-degree threshold. The open
  question is which robustness hypothesis makes it true.
- **High-probability minimax rates.** Classical bounds control expected risk.
  Ma, Verchand, and Samworth define minimax quantiles and prove
  high-probability versions of Le Cam and Fano. The sharp joint dependence on
  the confidence level $1 - \delta$ and on $n$ is open for most
  high-dimensional problems, including robust covariance estimation.
- **Sharp constants.** Pinsker's theorem, proved in chapter 5 of
  [Johnstone's *Gaussian Estimation*](https://imjohnstone.su.domains/GE_08_09_17.pdf),
  gives the exact asymptotic minimax constant for quadratic loss over ellipsoids in the Gaussian sequence model.
  For most other function classes and losses, only the rate is known, and the
  gap of a constant factor between the best lower and upper bounds is
  unresolved.
- **Double descent beyond linear models.** Exact risk curves are known for
  linear, random-features, and kernel models in proportional asymptotics. No
  comparable exact theory predicts the location of the risk minimum for
  trained deep networks, where the optimiser, not a closed-form estimator,
  selects the interpolating solution.

## Further reading

- [Duchi, Lecture notes on statistics and information theory](https://web.stanford.edu/class/stats311/lecture-notes.pdf).
  Le Cam, Assouad, and Fano with full proofs, strong data-processing
  inequalities, and private estimation, in one consistent notation.
- [Duchi, Jordan, and Wainwright, Local privacy, data processing inequalities, and statistical minimax rates](https://arxiv.org/abs/1302.3203).
  The contraction argument behind the effective sample size $n\alpha^2/d$.
- [Kunisky, Wein, and Bandeira, Notes on computational hardness of hypothesis testing](https://arxiv.org/abs/1907.11636).
  The low-degree likelihood ratio, its calculations for spiked models, and the
  precise conjecture.
- [Zadik, Song, Wein, and Bruna, Lattice-based methods surpass sum-of-squares in clustering](https://arxiv.org/abs/2112.03898).
  The counterexample that forces a robustness hypothesis into the low-degree
  conjecture.
- [Hastie, Montanari, Rosset, and Tibshirani, Surprises in high-dimensional ridgeless least squares interpolation](https://arxiv.org/abs/1903.08560).
  The asymptotic versions of the risk formulas derived in this section, with
  latent-feature and ridge extensions.
- [Bartlett, Long, Lugosi, and Tsigler, Benign overfitting in linear regression](https://arxiv.org/abs/1906.11300).
  Necessary and sufficient conditions, through effective ranks, for a
  minimum-norm interpolator to predict well.
