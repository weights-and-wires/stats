---
tier: undergrad
minutes: 22
sources:
  - title: "MIT OCW 18.05 Introduction to Probability and Statistics, Spring 2022"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/"
  - title: "Blitzstein and Hwang, Introduction to Probability, chapters 7 to 9"
    url: "http://probabilitybook.net"
  - title: "Pishro-Nik, Introduction to Probability, Statistics, and Random Processes, chapter 5"
    url: "https://www.probabilitycourse.com/chapter5/5_1_0_joint_distributions.php"
  - title: "CMU 36-705 Intermediate Statistics (Wasserman)"
    url: "https://www.stat.cmu.edu/~larry/=stat705/"
---

The core tier defined joint, marginal, and conditional distributions, gave
the three methods for finding the distribution of a function of several
variables, and derived the densities of the maximum and the minimum. It
stated the law of total variance without proof and used the Jacobian
formula without an example. This page proves the two conditioning laws,
works the Jacobian through the most useful transformation in the subject,
extends order statistics past the extremes, builds the bivariate normal
from independent pieces, and shows each assumption failing on a concrete
case.

## Conditioning laws, proved

**The law of total expectation.** For continuous $X$ and $Y$, write the
conditional mean as an integral against the conditional density and
average it over $X$:

$$\mathbb{E}\big[\mathbb{E}[Y \mid X]\big] = \int\left(\int y\,\frac{f(x, y)}{f_X(x)}\,dy\right)f_X(x)\,dx = \int\!\!\int y\,f(x, y)\,dy\,dx = \mathbb{E}[Y]$$

The $f_X(x)$ cancels, and what remains is the definition of $\mathbb{E}[Y]$
computed from the joint density. The discrete case replaces integrals with
sums. The same computation with $g(Y)$ in place of $Y$ gives
$\mathbb{E}[\mathbb{E}[g(Y) \mid X]] = \mathbb{E}[g(Y)]$ for any function
$g$.

**The law of total variance.** Apply the previous identity with
$g(Y) = Y^2$, and inside it use $\mathbb{E}[Y^2 \mid X] = \operatorname{Var}(Y \mid X) + \mathbb{E}[Y \mid X]^2$:

$$\mathbb{E}[Y^2] = \mathbb{E}\big[\operatorname{Var}(Y \mid X)\big] + \mathbb{E}\big[\mathbb{E}[Y \mid X]^2\big]$$

Subtract $\mathbb{E}[Y]^2 = \mathbb{E}[\mathbb{E}[Y \mid X]]^2$ from both
sides. The last two terms on the right become the variance of the random
variable $\mathbb{E}[Y \mid X]$:

$$\operatorname{Var}(Y) = \mathbb{E}\big[\operatorname{Var}(Y \mid X)\big] + \operatorname{Var}\big(\mathbb{E}[Y \mid X]\big)$$

The first term is the average spread within each slice of $X$, and the
second is the spread of the slice centres. **A check on the running
example.** With $f(x, y) = 2$ on $0 < x < y < 1$, the core tier found that
$Y \mid X = x$ is uniform on $(x, 1)$, so $\operatorname{Var}(Y \mid X) = (1 - X)^2/12$
and $\mathbb{E}[Y \mid X] = (1 + X)/2$. Using $f_X(x) = 2(1 - x)$,

$$\mathbb{E}\left[\frac{(1-X)^2}{12}\right] = \frac{1}{12}\int_0^1 2(1-x)^3\,dx = \frac{1}{24}, \qquad \operatorname{Var}\left(\frac{1+X}{2}\right) = \frac{\operatorname{Var}(X)}{4} = \frac{1/18}{4} = \frac{1}{72}$$

where $\operatorname{Var}(X) = \mathbb{E}[X^2] - \mathbb{E}[X]^2 = \tfrac16 - \tfrac19 = \tfrac1{18}$.
The sum is $\tfrac1{24} + \tfrac1{72} = \tfrac1{18}$. Directly, $f_Y(y) = 2y$
gives $\operatorname{Var}(Y) = \tfrac12 - \tfrac49 = \tfrac1{18}$. The two
routes agree.

**The conditional mean is the best predictor.** Among all functions $g$,
the one that minimises the mean squared error $\mathbb{E}[(Y - g(X))^2]$ is
$g(X) = \mathbb{E}[Y \mid X]$. Write $m(X) = \mathbb{E}[Y \mid X]$ and
expand around it:

$$\mathbb{E}[(Y - g(X))^2] = \mathbb{E}[(Y - m(X))^2] + \mathbb{E}[(m(X) - g(X))^2] + 2\,\mathbb{E}\big[(Y - m(X))(m(X) - g(X))\big]$$

Condition the cross term on $X$. Given $X$, the factor $m(X) - g(X)$ is a
constant and $\mathbb{E}[Y - m(X) \mid X] = 0$, so the cross term is zero.
The middle term is non-negative and vanishes only when $g = m$. This is
the reason regression, in [fitting a line](/book/04-fitting-a-line) and
[the linear model](/book/22-the-linear-model), estimates a conditional mean:
it is the target that squared error defines.

## The Jacobian at work: gamma and beta together

Let $X \sim \text{Gamma}(a, 1)$ and $Y \sim \text{Gamma}(b, 1)$ be
independent, and set $U = X + Y$ and $V = X/(X + Y)$. The map from
$(x, y) \in (0, \infty)^2$ to $(u, v) \in (0, \infty) \times (0, 1)$ is
one-to-one with inverse $x = uv$ and $y = u(1 - v)$. Its Jacobian is

$$J = \det\begin{bmatrix} \partial x/\partial u & \partial x/\partial v \\ \partial y/\partial u & \partial y/\partial v \end{bmatrix} = \det\begin{bmatrix} v & u \\ 1 - v & -u \end{bmatrix} = -uv - u(1 - v) = -u$$

so $|J| = u$. Substituting into the product of the two gamma densities,

$$f_{U,V}(u, v) = \frac{(uv)^{a-1}e^{-uv}}{\Gamma(a)}\cdot\frac{(u(1-v))^{b-1}e^{-u(1-v)}}{\Gamma(b)}\cdot u = \underbrace{\frac{u^{a+b-1}e^{-u}}{\Gamma(a+b)}}_{\text{Gamma}(a+b,\,1)}\cdot\underbrace{\frac{\Gamma(a+b)}{\Gamma(a)\Gamma(b)}\,v^{a-1}(1-v)^{b-1}}_{\text{Beta}(a,\,b)}$$

Three results fall out at once. The joint density factors on a rectangle,
so $U$ and $V$ are independent. $U$ is Gamma($a + b$), which the core tier
of [the standard families](/book/09-the-standard-families) found by moment
generating functions. And $V$ is Beta($a$, $b$), and since its density must
integrate to 1, the calculation proves
$B(a, b) = \Gamma(a)\Gamma(b)/\Gamma(a + b)$, the identity that chapter
used without proof.

The independence is surprising the first time. The proportion of the total
that comes from $X$ carries no information about the size of the total. It
is the reason the Dirichlet distribution, the multivariate beta, can be
built by normalising independent gammas.

**The convolution formula.** For a plain sum with no second coordinate,
the cdf method gives the density directly. For independent $X$ and $Y$,
$P(X + Y \le z) = \int F_Y(z - x)\,f_X(x)\,dx$, and differentiating in $z$,

$$f_{X+Y}(z) = \int_{-\infty}^{\infty} f_X(x)\,f_Y(z - x)\,dx$$

For two Uniform$(0, 1)$ variables, the integrand is 1 when both $x$ and
$z - x$ lie in $(0, 1)$, which is an interval of length $z$ for
$0 < z \le 1$ and $2 - z$ for $1 < z < 2$. The sum has the triangular
density peaking at 1, which is why two dice make 7 the likeliest total.

## Order statistics beyond the extremes

**The $k$th order statistic.** For an i.i.d. sample from a continuous $F$
with density $f$, the event that $X_{(k)}$ lands in a small interval
$[x, x + dx]$ requires $k - 1$ observations below $x$, one in the interval,
and $n - k$ above. Counting the ways to assign observations to the three
groups gives a multinomial coefficient, and

$$f_{X_{(k)}}(x) = \frac{n!}{(k-1)!\,1!\,(n-k)!}\,F(x)^{k-1}\,f(x)\,[1 - F(x)]^{n-k}$$

With $k = n$ and $k = 1$ it reduces to the core tier's maximum and minimum.
For Uniform$(0, 1)$ samples it is the Beta($k$, $n - k + 1$) density, with
mean $k/(n + 1)$: five uniforms split $(0, 1)$ into six pieces of equal
expected length. The median of those five is the third order statistic,
Beta($3$, $3$), with standard deviation $1/\sqrt{28} \approx 0.189$, and it
lands in $(0.3, 0.7)$ with probability 0.674. That is the exact sampling
distribution of a sample median, available here without any large-sample
approximation, and [sampling distributions](/book/11-sampling-distributions)
builds the same kind of result for the sample mean.

**The joint density of the minimum and maximum** follows from the same
counting with two special points: for $x < y$,

$$f_{X_{(1)}, X_{(n)}}(x, y) = n(n-1)\,[F(y) - F(x)]^{n-2}\,f(x)\,f(y)$$

The support $x < y$ is a triangle, so the two are dependent. **The range**
$R = X_{(n)} - X_{(1)}$ of $n$ uniforms has, integrating the joint density
along lines of constant $y - x = r$,

$$f_R(r) = \int_0^{1-r} n(n-1)\,r^{n-2}\,dx = n(n-1)\,r^{n-2}(1-r), \qquad \mathbb{E}[R] = \frac{n-1}{n+1}$$

With $n = 5$, the expected range is $2/3$. Quality control charts use the
range of small samples to estimate spread for exactly this reason: its
distribution is known and cheap to compute.

## The bivariate normal, built from independent pieces

Take independent $Z_1, Z_2 \sim N(0, 1)$ and a correlation $\rho$ with
$|\rho| < 1$, and define

$$X = \mu_X + \sigma_X Z_1, \qquad Y = \mu_Y + \sigma_Y\left(\rho Z_1 + \sqrt{1 - \rho^2}\,Z_2\right)$$

Each of $X$ and $Y$ is normal, as a linear combination of independent
normals. $\operatorname{Var}(Y) = \sigma_Y^2(\rho^2 + 1 - \rho^2) = \sigma_Y^2$,
and $\operatorname{Cov}(X, Y) = \sigma_X\sigma_Y\rho$, so the correlation
is $\rho$. This pair is the **bivariate normal**. The construction needs
$|\rho| \le 1$ for $\sqrt{1 - \rho^2}$ to be real, and that is no
restriction: the Cauchy-Schwarz inequality
$\operatorname{Cov}(X, Y)^2 \le \operatorname{Var}(X)\operatorname{Var}(Y)$
forces $|\rho| \le 1$ for every pair with finite variances, with equality
only when $Y$ is an exact linear function of $X$, as
[correlation](/book/03-correlation) proves. At $|\rho| = 1$ the
construction drops $Z_2$ and the pair lies on a line. Conditioning is
transparent in this form. Fixing $X = x$ fixes $Z_1 = (x - \mu_X)/\sigma_X$
and leaves $Z_2$ untouched, so

$$Y \mid X = x \;\sim\; N\!\left(\mu_Y + \rho\,\frac{\sigma_Y}{\sigma_X}(x - \mu_X),\; \sigma_Y^2(1 - \rho^2)\right)$$

The conditional mean is a straight line with slope $\rho\sigma_Y/\sigma_X$,
the regression line of [fitting a line](/book/04-fitting-a-line). The
conditional variance is smaller than $\sigma_Y^2$ by the factor
$1 - \rho^2$, and it does not depend on $x$.

**Regression to the mean, with numbers.** Suppose the heights of fathers
and adult sons are both $N(175, 7^2)$ in centimetres, with $\rho = 0.5$. A
father of 189 cm is two standard deviations above the mean. His son's
expected height is $175 + 0.5 \times (189 - 175) = 182$ cm, one standard
deviation above, and the conditional standard deviation is
$7\sqrt{0.75} \approx 6.06$ cm. The chance that the son is taller than his
father is

$$P(Y > 189 \mid X = 189) = P\left(Z > \frac{189 - 182}{6.06}\right) = P(Z > 1.155) \approx 0.124$$

Tall fathers tend to have tall sons, but less extreme ones. Nothing in the
model pulls anyone toward the mean. The effect comes entirely from
$|\rho| < 1$: the part of a son's height not shared with his father is
centred on the population mean. Run the calculation backwards and it holds
in reverse too: tall sons have fathers who are, on average, less tall than
they are. A test score, a sports season, or a clinical measurement taken
twice shows the same pattern, and a study that selects people for extreme
first readings and then reports that their second readings improved has
often measured nothing but this effect. The postgraduate tier writes the
same construction in any number of dimensions, as an affine image of a
vector of independent standard normals.

## Assumptions, and a concrete failure for each

**A density that factors on a triangle is not independent.** Take
$f(x, y) = 8xy$ on $0 < x < y < 1$. The formula looks like a function of
$x$ times a function of $y$, and that tempts a reader into declaring
independence. The marginals are

$$f_X(x) = \int_x^1 8xy\,dy = 4x(1 - x^2), \qquad f_Y(y) = \int_0^y 8xy\,dx = 4y^3$$

and their product $16xy^3(1 - x^2)$ is not $8xy$. The factorisation test
needs the formula and the support to factor: $f(x, y) = g(x)h(y)$ on a
product set. Here the indicator $\mathbf{1}\{x < y\}$ is part of the
density, and it couples the variables.

**Three strengths of "unrelated", and examples separating them.** The
implications run one way:

$$X, Y \text{ independent} \;\Longrightarrow\; \mathbb{E}[Y \mid X] = \mathbb{E}[Y] \;\Longrightarrow\; \operatorname{Cov}(X, Y) = 0$$

The second implication holds because
$\mathbb{E}[XY] = \mathbb{E}[X\,\mathbb{E}[Y \mid X]] = \mathbb{E}[X]\mathbb{E}[Y]$.
Neither converse holds. With $X$ uniform on $\{-1, 0, 1\}$ and $Y = X^2$,
the covariance is $\mathbb{E}[X^3] = 0$, yet $\mathbb{E}[Y \mid X] = X^2$
varies. With $X \sim N(0, 1)$, an independent random sign $S = \pm 1$, and
$Y = SX$, the conditional mean $\mathbb{E}[Y \mid X] = 0$ is constant, yet
$|Y| = |X|$, so the variables are dependent. Regression models assume the
middle condition, not independence, and the gap matters when the variance
of the errors changes with $X$.

**The moment generating function method needs a moment generating
function.** The ratio of two independent standard normals is Cauchy, and
the Cauchy has no moment generating function. The average of $n$
independent Cauchy variables is again standard Cauchy, a fact
[large samples](/book/12-large-samples) returns to, and which the
characteristic function, a transform that always exists, proves in a line. The average never settles, however large $n$ is, and no mgf
calculation could have revealed it.

## An extended example: a random number of random amounts

A shop serves $N$ customers a day, with $N \sim \text{Poisson}(40)$. Each
customer spends an amount $X_i$ in rupees, independent of $N$ and of each
other, with mean $m = 250$ and standard deviation $100$. A gamma
distribution with shape 6.25 and scale 40 has exactly these moments and,
unlike a normal, never produces a negative purchase. The day's takings
are $S = X_1 + \dots + X_N$, a sum whose number of terms is itself random.
None of the core tier's methods applies directly, because the core tier's
sums had a fixed number of terms. Conditioning on $N$ fixes that.

**The mean.** Given $N = k$, the takings are a sum of $k$ amounts, so
$\mathbb{E}[S \mid N] = Nm$. The law of total expectation gives
$\mathbb{E}[S] = \mathbb{E}[N]\,m = 40 \times 250 = 10{,}000$ rupees.

**The variance.** Given $N$, the amounts are independent, so
$\operatorname{Var}(S \mid N) = N \times 100^2$. The law of total variance
adds the two sources of spread:

$$\operatorname{Var}(S) = \mathbb{E}[N]\,\sigma_X^2 + \operatorname{Var}(N)\,m^2 = 40 \times 10{,}000 + 40 \times 62{,}500 = 2{,}900{,}000$$

using $\operatorname{Var}(N) = \mathbb{E}[N] = 40$ for the Poisson. The
standard deviation is about 1,703 rupees.

**What goes wrong if you ignore the randomness of $N$.** Treating the day
as exactly 40 customers gives a standard deviation of
$\sqrt{40} \times 100 \approx 632$ rupees, less than half the truth. Most of
the day-to-day variation comes from how many customers arrive, not from how
much each one spends: the second term, $\operatorname{Var}(N)\,m^2$, is more
than six times the first. A shopkeeper who plans cash reserves from the
smaller figure runs short on busy days far more often than planned.

**A tail probability.** $S$ is a sum of many roughly independent pieces,
so a normal approximation with the moments above is reasonable. It gives
$P(S > 13{,}000) \approx P(Z > 3000/1703) = P(Z > 1.76) \approx 0.039$.
A simulation of 400,000 days puts the probability nearer 0.044, because
the true distribution of $S$ is slightly skewed to the right, a reminder
that matching two moments does not match a tail. The same compound
structure underlies insurance claim totals, and the undergraduate deep page
of [the standard families](/book/09-the-standard-families) showed the
related gamma-Poisson mixture.

### Checking the page by simulation

The following code checks four results from this page: the independence of
$U$ and $V$ in the gamma-beta calculation, the mean of $V$, the expected
range of five uniforms, and the standard deviation of the shop's takings.

```python
import numpy as np

rng = np.random.default_rng(0)
a, b, n = 2.0, 3.0, 10**6
x, y = rng.gamma(a, size=n), rng.gamma(b, size=n)
u, v = x + y, x / (x + y)
print(np.corrcoef(u, v)[0, 1])        # near 0: U and V uncorrelated
print(np.corrcoef(u**2, v**2)[0, 1])  # near 0 again, as independence requires
print(v.mean(), a / (a + b))          # both 0.4, the Beta(2, 3) mean

r = np.ptp(rng.random((n, 5)), axis=1)  # range of five uniforms
print(r.mean(), 4 / 6)                # both about 0.667

counts = rng.poisson(40, size=100_000)
takings = [rng.gamma(6.25, 40, k).sum() for k in counts]
print(np.std(takings))                # about 1,703, not 632
```

A zero correlation alone could not show independence. Checking that
functions of $U$ and $V$, such as their squares, are also uncorrelated is a
quick empirical probe of the stronger property the Jacobian proved. It is a
probe and not a proof: a finite list of uncorrelated functions can never
establish independence, while the factorised density does so exactly.

## Further reading

- [MIT OCW 18.05, Spring 2022](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/).
  The class notes on joint distributions, covariance, and correlation, with
  problem sets that practise marginalising over triangular regions.
- [Blitzstein and Hwang, Introduction to Probability](http://probabilitybook.net).
  Chapter 7 treats joint distributions, chapter 8 the Jacobian, the
  beta-gamma relationship, and order statistics, and chapter 9 conditional
  expectation as a predictor.
- [Pishro-Nik, Introduction to Probability, chapter 5](https://www.probabilitycourse.com/chapter5/5_1_0_joint_distributions.php).
  A free online text with many worked examples on joint densities,
  conditioning, and functions of two random variables.
- [CMU 36-705 Intermediate Statistics](https://www.stat.cmu.edu/~larry/=stat705/).
  Wasserman's course notes, which move from these tools to the inequalities
  and limit theorems of the later chapters.
