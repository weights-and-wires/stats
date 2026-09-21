---
tier: research
minutes: 18
sources:
  - "Sur and Candès (2019), A modern maximum-likelihood theory for high-dimensional logistic regression"
  - "Guo, Pleiss, Sun, and Weinberger (2017), On calibration of modern neural networks"
  - "Soudry, Hoffer, Nacson, Gunasekar, and Srebro (2018), The implicit bias of gradient descent on separable data"
  - "Firth (1993), Bias reduction of maximum likelihood estimates"
questions:
  - q: "In the proportional regime where $p/n \\to \\gamma > 0$, what specifically breaks in classical logistic regression theory, and who proved it?"
    a: "Sur and Candès (2019) show that the maximum likelihood estimator is asymptotically biased, its true variance is inflated over the classical $I(\\boldsymbol\\beta)^{-1}$ formula by a precise factor depending on $\\gamma$ and the signal strength, and the likelihood ratio statistic no longer converges to a $\\chi^2$ distribution. All three classical guarantees, unbiasedness, correct standard errors, and the chi-square approximation, fail simultaneously in the same regime."
  - q: "Why is a network's cross-entropy training loss the same object as a generalised linear model's deviance?"
    a: "A softmax output layer followed by cross-entropy loss is a multinomial logistic regression, fitted by maximising the same multinomial log-likelihood a generalised linear model would use. The deviance is defined as twice the difference between the saturated and fitted log-likelihoods, and for this loss function that difference, doubled, is exactly the cross-entropy loss summed over the training set, so training by minimising cross-entropy is minimising a deviance."
  - q: "What does temperature scaling do to a trained classifier, and why does it work without changing which class is predicted?"
    a: "Temperature scaling divides the logits, the linear predictor $\\eta$, by a single learned constant $T > 1$ before applying the softmax, which flattens the resulting probability distribution without changing which coordinate is largest. Guo and colleagues (2017) show this one-parameter correction, fitted on held-out data, restores good calibration for many networks, because a large part of the miscalibration is a uniform overconfidence that a single scale factor can absorb."
  - q: "How does the implicit bias of gradient descent relate to Firth's classical correction for separation?"
    a: "Both address the same failure: a logistic-loss maximum likelihood estimate diverging to infinity because the data is separable. Firth's correction repairs it by hand, penalising the score so a finite maximiser always exists. Soudry and colleagues (2018) show gradient descent on separable data does not need that repair, because it converges in direction to the max-margin classifier on its own; the optimisation algorithm supplies an implicit form of regularisation instead of an explicit penalty term."
---

Classical generalised linear model theory, the exponential dispersion
family, the canonical link's concavity, and the asymptotic normality behind
Wald, score, and likelihood ratio tests, was worked out decades ago and has
not moved since. What is open is what happens once that theory's central
assumption, a fixed number of parameters against a growing sample, no longer
describes the models people fit today. High-dimensional logistic regression,
and the enormous classifiers of modern machine learning that generalise it,
sit outside that assumption by construction, and the classical guarantees do
not degrade gracefully. As of 2026, exact replacements exist for some
special cases and not for others, and the gap between them is an active
research area on both the statistics and the machine learning side.

## What is settled

The exponential dispersion family unifies the linear, logistic, and Poisson
models under one mean-variance relationship,
$\operatorname{Var}(Y) = a(\phi)V(\mu)$, and the canonical link makes the
log-likelihood concave, guaranteeing a unique maximum whenever the score has
a zero. Fisher scoring, Wald, score, and likelihood ratio tests, and the
deviance as a likelihood ratio statistic between nested models, are settled
to the point of being the default output of any statistical software, in the
classical regime where the number of parameters $p$ is fixed and the sample
size $n$ grows.

## Open questions

**What the maximum likelihood estimator actually converges to when $p$
grows with $n$.** [A modern maximum-likelihood theory for high-dimensional
logistic regression](https://arxiv.org/abs/1803.06964) (Sur and Candès,
2019) shows that when $p/n$ converges to a fixed positive constant, the
logistic regression maximum likelihood estimator is asymptotically biased,
its coordinates have a variance inflated by a precise factor over the
classical formula, and the likelihood ratio statistic no longer converges to
$\chi^2$. The theory pins down these corrections exactly for Gaussian
designs, and extending the same precision to other design distributions and
to Poisson and other generalised linear models is open.

**Whether models fitted by maximum likelihood at scale are calibrated.** A
network's softmax output is fitted by the same cross-entropy criterion that
maximises a multinomial logistic likelihood, and yet
[On calibration of modern neural networks](https://arxiv.org/abs/1706.04599)
(Guo and colleagues, 2017) shows that confidence and accuracy diverge as
depth and width increase, in a direction classical asymptotic theory for a
well-specified generalised linear model does not predict. Whether this is a
high-dimensional maximum likelihood bias in the spirit of Sur and Candès's
result, an effect of model misspecification, or a genuinely distinct
phenomenon of overparameterised optimisation, is unresolved.

**What happens to Firth's penalty in the overparameterised regime.**
[Bias reduction of maximum likelihood estimates](https://doi.org/10.1093/biomet/80.1.27)
(Firth, 1993) repairs separation in a fixed-$p$ logistic regression by
penalising the score toward a finite maximiser. Overparameterised
classifiers train on data that is separable by construction, in a regime
where $p$ vastly exceeds $n$, and the training procedure does not add
Firth's penalty. What a penalised-likelihood correction designed for a
classical asymptotic regime would even mean, or buy you, once $p \gg n$ is a
question nobody has answered.

**Whether implicit regularisation substitutes for an explicit likelihood
correction.**
[The implicit bias of gradient descent on separable data](https://arxiv.org/abs/1710.10345)
(Soudry and colleagues, 2018) shows that gradient descent on the logistic
loss for separable data does not diverge to an arbitrary point at infinity;
it converges in direction to the max-margin classifier, with no explicit
penalty term at all. Whether this implicit selection plays the same role
Firth's correction plays for a classical logistic regression, picking out a
well-behaved answer from an otherwise ill-posed likelihood, or is a distinct
mechanism, is open.

## How to think about this

Ask what a classical formula assumes about the relationship between $p$ and
$n$, and then ask what changes if that relationship is dropped. Most
high-dimensional generalised linear model theory proceeds by fixing a ratio
$\gamma = p/n$ and asking for exact formulas as functions of $\gamma$ and
the signal strength, rather than settling for "the classical result holds up
to lower-order terms." An exact formula that recovers the classical one as
$\gamma \to 0$ is a stronger and more useful result than a statement that
the classical result is approximately right in high dimensions.

The proof techniques come from outside classical statistics. Sur and
Candès's analysis, like the broader proportional-regime literature, leans on
approximate message passing and Gaussian comparison inequalities, tools
built for random matrix theory and statistical physics rather than for the
exponential family calculations that prove the classical theorems. Reading
in this area means being willing to follow a proof that never mentions a
sufficient statistic.

A result becomes publishable here when it replaces a qualitative warning
with a quantitative correction: not "high-dimensional logistic regression is
biased," which was suspected, but the exact size of the bias as a function
of $\gamma$ and the signal strength, checked against simulation. A second
route to publishability is showing that a phenomenon believed to be a
model-fitting quirk, such as miscalibration, is a special case of a more
general high-dimensional estimation effect, which is the open bridge between
the Sur-Candès result and neural network calibration above.

## In modern machine learning

The exponential family reappears at the top of nearly every classifier
trained today. A network's final **softmax** layer, feeding into a
cross-entropy loss, is a **multinomial logistic regression** fitted on top
of learned features, and the loss itself is the negative log-likelihood, so
training by gradient descent on cross-entropy is maximum likelihood
estimation of that logistic model's parameters, with the deviance from the
postgraduate tier reappearing as twice the cross-entropy loss.

That connection makes miscalibration a genuinely statistical puzzle rather
than an engineering complaint.
[On calibration of modern neural networks](https://arxiv.org/abs/1706.04599)
(Guo and colleagues, 2017) documents that a well-fitted, low-loss network's
predicted probabilities systematically overstate its accuracy, and shows
that **temperature scaling**, dividing the logits by a single learned
constant before the softmax, restores good calibration on held-out data
without changing which class gets the highest score. A temperature-scaled
model is a one-parameter reweighting of the same multinomial logistic fit,
one of the smallest possible corrections available within the generalised
linear model framework itself.

Separation, the postgraduate tier's failure mode for a small logistic
regression, is close to the default condition for an overparameterised
classifier: with enough parameters, a network can drive its training loss on
separable data to zero.
[The implicit bias of gradient descent on separable data](https://arxiv.org/abs/1710.10345)
(Soudry and colleagues, 2018) shows what happens instead of a diverging,
arbitrary maximiser: gradient descent converges in direction to the
max-margin solution, so the optimisation algorithm itself supplies the kind
of regularisation Firth's penalty supplies by hand for a classical logistic
fit.

## Where to start reading

- Sur and Candès, [A modern maximum-likelihood theory for high-dimensional
  logistic regression](https://arxiv.org/abs/1803.06964) (2019). The exact
  bias and variance corrections to classical logistic regression theory when
  $p/n$ converges to a constant.
- Guo, Pleiss, Sun, and Weinberger,
  [On calibration of modern neural networks](https://arxiv.org/abs/1706.04599)
  (2017). The empirical case that a maximum-likelihood-fitted classifier's
  probabilities are not calibrated, and the one-parameter fix.
- Soudry, Hoffer, Nacson, Gunasekar, and Srebro,
  [The implicit bias of gradient descent on separable data](https://arxiv.org/abs/1710.10345)
  (2018). What gradient descent converges to on separable data, in place of
  the diverging maximum likelihood estimate.
- Firth, [Bias reduction of maximum likelihood estimates](https://doi.org/10.1093/biomet/80.1.27)
  (1993). The classical, fixed-$p$ repair for separation, and the baseline
  the overparameterised case has no equivalent of.
- Kaplan and colleagues,
  [Scaling laws for neural language models](https://arxiv.org/abs/2001.08361)
  (2020). Treats cross-entropy, a generalised linear model's deviance under
  a different name, as the object whose behaviour across model size and data
  is worth predicting exactly.
