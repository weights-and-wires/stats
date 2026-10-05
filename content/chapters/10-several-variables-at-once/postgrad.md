---
tier: postgrad
minutes: 24
sources:
  - "Casella & Berger §4.1–4.3"
  - "Casella & Berger §4.6"
  - "Marden ch. 3"
  - "Marden ch. 7"
questions:
  - q: "Why is Fubini's theorem, rather than Tonelli's, the one that needs an integrability hypothesis?"
    a: "Tonelli's theorem applies to non-negative integrands and always permits swapping the order of integration, or of a sum and an integral, because a non-negative double integral cannot be rescued by cancellation. Fubini's theorem applies to integrands that can be negative or complex, such as X Y for a signed random variable, and cancellation between positive and negative parts can make the two iterated integrals genuinely disagree unless E[|XY|] < infinity. That finiteness is what rules out the cancellation and licenses the swap."
  - q: "Give an example of two random variables, each marginally normal, whose joint distribution is not bivariate normal, and explain why this does not contradict the zero-covariance-implies-independence theorem for the normal family."
    a: "Let X be standard normal and let W be an independent Rademacher variable taking values +1 and -1 with equal probability, and set Y = WX. Then Y is also standard normal, and Cov(X,Y) = E[WX^2] = E[W]E[X^2] = 0, yet Y is a deterministic function of X up to sign, so X and Y are strongly dependent. The theorem that zero covariance implies independence requires the pair (X,Y) to be jointly normal, not merely each coordinate marginally normal, and (X,Y) here is not jointly normal: its joint distribution puts mass along two lines rather than spreading over the plane the way a genuine bivariate normal density would."
  - q: "State the theorem that gives the conditional distribution of a jointly normal vector, and identify the one property of the normal family that makes the conditional mean linear."
    a: "If (X,Y) is jointly normal with mean (mu_X, mu_Y) and covariance blocks Sigma_XX, Sigma_XY, Sigma_YY, with Sigma_XX invertible, then Y given X = x is normal with mean mu_Y + Sigma_YX Sigma_XX^{-1}(x - mu_X) and covariance Sigma_YY - Sigma_YX Sigma_XX^{-1} Sigma_XY, a covariance that does not depend on x. Linearity of the conditional mean follows from the normal family being closed under affine transformation: conditioning on X = x can be realised as an affine transformation of the joint vector, and affine transformations of normal vectors stay normal with means that are affine in whatever was fixed."
  - q: "In the proof that X-bar and S^2 are independent for a normal sample, what property of the matrix O is used twice, and for two different purposes?"
    a: "O is orthogonal, meaning O O^T is the identity. It is used once to show that Y = OZ has covariance O I O^T = I, so the transformed coordinates Y_1, ..., Y_n stay uncorrelated and, because Y is still jointly normal, become independent. It is used a second time to show that the transformation preserves total squared length, sum Y_i^2 = sum Z_i^2, which is what turns sum_{i=2}^n Y_i^2 into exactly (n-1)S^2 / sigma^2. The same orthogonality delivers both the independence and the algebraic identity the proof needs."
---

The undergraduate tier treated a joint density as a given object: write it
down, integrate out a coordinate for a marginal, divide by a marginal for a
conditional, and check a support by eye for independence. Two things were left
unexamined. Nothing justified the freedom to swap a sum, an integral, or the
order of a double integral, a freedom the previous tier used constantly.
Nothing was said about what happens when the object of interest, the
multivariate normal, has a covariance matrix too degenerate to have a density
at all. This tier supplies both, and proves the result the next chapter is
built on.

## What you already know

- A joint density integrates to 1, and a marginal comes from integrating the
  other coordinates out.
- Independence is factorisation of the joint density into the product of the
  marginals, and it requires the support to be a rectangle.
- $\operatorname{Cov}(X,Y) = \mathbb{E}[XY] - \mu_X \mu_Y$; independence forces
  zero covariance, but zero covariance does not force independence in general.
- $\operatorname{Var}(X+Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\operatorname{Cov}(X,Y)$.
- The Jacobian change-of-variables formula for a one-to-one, differentiable
  transformation.

## Product measures and Fubini-Tonelli

For independent $X$ and $Y$ with laws $P_X$ and $P_Y$ on a common measurable
space, the joint law is the **product measure** $P_X \times P_Y$, defined on
the product $\sigma$-field by
$(P_X \times P_Y)(A \times B) = P_X(A) P_Y(B)$ and extended uniquely to every
measurable set. This is the formal statement behind writing
$f(x,y) = f_X(x) f_Y(y)$: the product density is the density of the product
measure with respect to the product of the two reference measures.

Computing $\mathbb{E}[XY]$ or a marginal by an iterated integral silently
assumes the order does not matter. **Tonelli's theorem** grants this for
non-negative integrands with no further condition, because a non-negative
double integral cannot hide a cancellation between the two orders. **Fubini's
theorem** grants it for signed or complex integrands, provided
$\mathbb{E}[|XY|] < \infty$; without that integrability, the two iterated
integrals can genuinely disagree. Every "sum out the other variable" step used
casually since the undergraduate tier is Tonelli's theorem, applied to a
non-negative density.

## The multivariate normal

Define a random vector $\mathbf{X}$ on $\mathbb{R}^k$ to have a
**multivariate normal distribution** with mean $\mu$ and covariance $\Sigma$
when

$$\mathbf{X} = \mu + A\mathbf{Z}, \qquad \mathbf{Z} = (Z_1,\dots,Z_m) \text{ i.i.d. } N(0,1), \qquad AA^\top = \Sigma$$

for some $k \times m$ matrix $A$. This is equivalent to defining $\mathbf{X}$
by its characteristic function,
$\varphi(t) = \exp\!\big(it^\top\mu - \tfrac12 t^\top \Sigma t\big)$, and both
definitions cover the case where $\Sigma$ is singular, meaning $A$ is not full
rank. In that case $\mathbf{X}$ places all its mass on a lower-dimensional
affine subspace of $\mathbb{R}^k$ and has no density with respect to Lebesgue
measure on $\mathbb{R}^k$. The familiar density formula
$f(x) = (2\pi)^{-k/2}|\Sigma|^{-1/2}\exp\big(-\tfrac12(x-\mu)^\top\Sigma^{-1}(x-\mu)\big)$
is only the special case where $\Sigma$ is invertible, which is why it cannot
serve as the general definition.

### Properties

**Affine images stay normal.** If $\mathbf{X} \sim N(\mu, \Sigma)$ and $B$ is a
matrix with $c$ a vector, then $B\mathbf{X} + c \sim N(B\mu + c, B\Sigma B^\top)$.
The proof is one line from the affine definition:
$B\mathbf{X} + c = (B\mu + c) + (BA)\mathbf{Z}$ is itself an affine image of $\mathbf{Z}$. Marginals of a
normal vector are normal because selecting a subset of coordinates is an
affine map given by a selection matrix.

**Zero covariance is independence, but only jointly.** If $\mathbf{X} \sim
N(\mu, \Sigma)$ and $\Sigma$ is block-diagonal, the coordinate blocks are
independent. The proof step: a block-diagonal $\Sigma$ makes the characteristic
function $\varphi(t)$ factor into a product over the blocks, and a joint
characteristic function that factors into a product of functions, each
depending on only one block's coordinates, characterises independence
uniquely. This is a stronger statement than "zero covariance implies
independence" in general, which is false, and it depends on the *whole vector*
being jointly normal rather than each coordinate merely having a normal
marginal.

**Conditionals are normal with a linear mean.** Partition $\mathbf{X} = (X, Y)$
jointly normal with $\Sigma_{XX}$ invertible. Then $Y \mid X = x$ is normal
with mean $\mu_Y + \Sigma_{YX}\Sigma_{XX}^{-1}(x - \mu_X)$ and covariance
$\Sigma_{YY} - \Sigma_{YX}\Sigma_{XX}^{-1}\Sigma_{XY}$, a covariance that does
not depend on $x$. The mean is linear in $x$ because conditioning here can be
realised as an affine transformation of the jointly normal vector, and affine
transformations of normal vectors are normal with affine means.

## Spectral decomposition, whitening, and a Jacobian in two dimensions

Every covariance matrix $\Sigma$ admits a spectral decomposition
$\Sigma = Q\Lambda Q^\top$, with $Q$ orthogonal and $\Lambda$ diagonal and
non-negative. When $\Sigma$ is invertible, $\Sigma^{-1/2} = Q\Lambda^{-1/2}Q^\top$
defines the **whitening transform** $\mathbf{Z} = \Sigma^{-1/2}(\mathbf{X} - \mu)$,
which turns any $N(\mu,\Sigma)$ vector into a standard normal one by an affine
map, the same property that made the properties above one-line arguments.

The Jacobian change-of-variables formula gives a second route to a fact used
throughout this book: for independent standard normal $Z_1, Z_2$, switch to
polar coordinates: $R^2 = Z_1^2 + Z_2^2$, and $\Theta$ is the angle of the
point $(Z_1, Z_2)$, measured anticlockwise from the positive $z_1$-axis and
taking values in $[0, 2\pi)$. The
Jacobian of $(z_1,z_2) \to (r,\theta)$ satisfies $dz_1\,dz_2 = r\,dr\,d\theta$,
so the joint density transforms as

$$f(r,\theta) = \frac{1}{2\pi}e^{-r^2/2} \cdot r, \qquad r > 0,\ \theta \in [0, 2\pi)$$

This factors into $\big(re^{-r^2/2}\big) \times \big(1/2\pi\big)$, so $R$ and
$\Theta$ are independent, $\Theta$ is uniform on $[0, 2\pi)$, and substituting
$s = r^2$ shows $R^2$ has density $\tfrac12 e^{-s/2}$: an exponential with rate
$1/2$, which is $\chi^2_2$. Running the transformation backward, from two
independent uniforms to $R$ and $\Theta$ and then to $Z_1 = R\cos\Theta$,
$Z_2 = R\sin\Theta$, is the Box-Muller method for generating normal variates
from uniform ones, and it is nothing more than this Jacobian read in reverse.

## Independence of the sample mean and sample variance

For $X_1,\dots,X_n$ i.i.d. $N(\mu,\sigma^2)$, the next chapter needs
$\bar X$ and $S^2$ to be independent, not merely uncorrelated. Write
$Z_i = (X_i - \mu)/\sigma$, so $\mathbf{Z} = (Z_1,\dots,Z_n)$ is a standard
normal vector. Choose an orthogonal matrix $O$ whose first row is
$(1/\sqrt n,\dots,1/\sqrt n)$, and set $\mathbf{Y} = O\mathbf{Z}$.

The proof rests on one step: $O$ being orthogonal does two jobs at once.
First, $\operatorname{Cov}(\mathbf{Y}) = O\,I\,O^\top = I$, and since
$\mathbf{Y}$ is an affine (here linear) image of a normal vector, it is
jointly normal with a diagonal covariance, hence its coordinates
$Y_1,\dots,Y_n$ are independent, by the property proved above. Second,
orthogonal transformations preserve length, so
$\sum_i Y_i^2 = \sum_i Z_i^2$. Since $Y_1 = \sqrt n\, \bar Z = \sqrt n(\bar X -
\mu)/\sigma$,

$$\sum_{i=2}^n Y_i^2 = \sum_{i=1}^n Z_i^2 - Y_1^2 = \sum_i \left(\frac{X_i-\mu}{\sigma}\right)^2 - n\left(\frac{\bar X - \mu}{\sigma}\right)^2 = \frac{(n-1)S^2}{\sigma^2}$$

using the identity $\sum_i (X_i - \mu)^2 - n(\bar X - \mu)^2 = \sum_i (X_i -
\bar X)^2$. So $(n-1)S^2/\sigma^2$ is a function of $Y_2,\dots,Y_n$ alone,
$\bar X$ is a function of $Y_1$ alone, and $Y_1$ is independent of
$(Y_2,\dots,Y_n)$. Independence of $\bar X$ and $S^2$ follows, a fact with no
counterpart for a non-normal population.

## Where the conditions bite

**Jointly normal is stronger than marginally normal.** $X \sim N(0,1)$ and
$Y = WX$ for an independent sign $W = \pm 1$ gives $Y \sim N(0,1)$ and
$\operatorname{Cov}(X,Y) = 0$, yet $X$ and $Y$ are far from independent,
because $(X,Y)$ is not jointly normal. The zero-covariance theorem needs the
whole vector's characteristic function to factor, and a pair of normal
marginals glued together this way does not produce that factorisation.

**Fubini needs integrability, and Tonelli does not save you from a sign
change.** A signed double integral such as $\int_0^1\int_0^1
\frac{x^2-y^2}{(x^2+y^2)^2}\,dx\,dy$ gives different answers depending on the
order of integration, because the integrand is not absolutely integrable over
the square; Tonelli does not apply because the integrand changes sign, and
Fubini does not apply because $\mathbb{E}[|XY|]$-type integrability fails.

**A singular $\Sigma$ has no ordinary density.** Writing down
$|\Sigma|^{-1/2}$ or $\Sigma^{-1}$ for a singular covariance matrix is not a
computational inconvenience; the quantities do not exist, and the affine or
characteristic-function definition is the only one that still describes the
distribution correctly.

**Normality is what makes $\bar X$ and $S^2$ independent.** For a non-normal
population with finite fourth moment, $\operatorname{Cov}(\bar X, S^2) =
\mu_3/n$, where $\mu_3$ is the third central moment. So the two are
uncorrelated only when $\mu_3 = 0$, and even then generally dependent. The
exact $t$ and $\chi^2$ sampling distributions the next chapter derives from
this independence do not hold exactly outside the normal family.

## Stepping up

This tier treated $\{N(\mu,\Sigma)\}$ and its handful of companion families as
finished objects with known closure properties. Research treats the dimension
$k$ itself as a parameter that can grow, at which point $\Sigma$ has more
entries than there is data to estimate them from, and the closed-form
conditional and marginal distributions above stop being computable without
extra structure. It also asks what "joint distribution" should mean when the
Gaussian assumption is the thing in doubt, which is where copulas and
graphical models take over, and it follows the same question of dependence
among many quantities into machine learning, where a transformer's attention
weights are themselves a learned conditional distribution over positions.
