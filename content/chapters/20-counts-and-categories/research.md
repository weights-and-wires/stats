---
tier: research
minutes: 16
sources:
  - "Mehta and Patel (1983), A network algorithm for performing Fisher's exact test in r × c contingency tables"
  - "Balakrishnan and Wasserman (2017), Hypothesis testing for high-dimensional multinomials: a selective review"
  - "Dietterich (1998), Approximate statistical tests for comparing supervised classification learning algorithms"
  - "McNemar (1947), Note on the sampling error of the difference between correlated proportions or percentages"
  - "Guo, Pleiss, Sun, and Weinberger (2017), On calibration of modern neural networks"
  - "Pillutla and colleagues (2021), MAUVE: measuring the gap between neural text and human text using divergence frontiers"
questions:
  - q: "Why does the classical chi-square testing theory not simply carry over when the number of categories grows with the sample size?"
    a: "The score-test and likelihood-ratio derivations behind Pearson's X² and G² fix the number of categories k and send the sample size n to infinity, using a central limit theorem that needs each expected count to grow without bound. When k grows alongside n, expected counts can stay small no matter how large n gets, so the averaging the central limit theorem relies on never kicks in. Balakrishnan and Wasserman's survey shows the classical statistic's null distribution can depart from chi-square in this regime, and that minimax-motivated alternatives can have far better power than the traditional test."
  - q: "Why is comparing two classifiers' confusion matrices with an ordinary two-sample chi-square test usually wrong?"
    a: "An ordinary two-sample test for categorical proportions assumes the two samples are independent, but two classifiers evaluated on the same test set produce correlated errors, since both see the same items. Dietterich's analysis of this exact setup shows that ignoring the pairing gets the variance of the comparison wrong: the test can reject a true null far too often when the classifiers err on different items, and it is conservative, losing power, when their errors are positively correlated, as they usually are. McNemar's test, which conditions on the pairs of items where the two classifiers disagree, is the correct paired analogue, structurally the same conditioning move that makes Fisher's exact test exact."
  - q: "In what sense is testing whether a language model's output distribution matches human text a goodness-of-fit problem, and why can't Pearson's statistic answer it directly?"
    a: "Both are comparisons between an observed categorical distribution, here the distribution over possible generated texts, and a reference distribution, here the distribution of human-written text, which is exactly the goodness-of-fit question this chapter opened with. Pearson's statistic needs expected counts large enough for its chi-square approximation to hold, but the space of possible texts is vast enough that almost every category has an expected count near zero for any realistic sample size. MAUVE substitutes a divergence computed after projecting both distributions into a lower-dimensional quantized space, trading the chi-square machinery for a measure built to survive that scale."
  - q: "Why is Guo and colleagues' finding about neural network calibration a hypothesis-testing problem even though the paper does not frame it as a formal test?"
    a: "A reliability diagram bins predictions by confidence and compares the observed accuracy in each bin to the accuracy a well-calibrated model would produce, the same observed-versus-expected structure across categories that Pearson's statistic was built to measure. Guo and colleagues report the gap qualitatively, through expected calibration error, rather than as a formal test statistic with a reference distribution, which leaves open exactly the kind of question this chapter's machinery was built to settle: what null distribution should expected calibration error be compared against, and at what sample size does the comparison become trustworthy."
---

The apparatus for testing counts against categories is not in dispute:
Pearson's statistic, the likelihood ratio statistic, and Fisher's exact test
are taught identically everywhere and agree with each other exactly where
theory says they should. What is open is what happens once the number of
categories stops being a small, fixed number, which is the ordinary
situation once a table's categories are diagnosis codes, vocabulary tokens,
or the millions of items a recommendation system can return, and whether the
same conditioning logic that makes Fisher's test exact for a $2\times2$ table
scales to a table with that many categories at all.

## What is settled

Pearson's $X^2$ is the score test for the multinomial model, and the
likelihood ratio statistic $G^2$ is its asymptotic twin; both converge to
$\chi^2_{k-1-m}$ as the sample size grows with the number of categories $k$
held fixed. Conditioning on both margins of a $2\times2$ table gives the
hypergeometric distribution behind Fisher's exact test, valid at any sample
size with no approximation. None of this moves.

## Open questions

**Testing a multinomial when the number of categories grows with the
sample.** Genomic count data, text vocabularies, and confusion matrices over
thousands of classes all put $k$ on the same order as $n$ or larger, a regime
the fixed-$k$ central limit argument never covered.
[Hypothesis testing for high-dimensional multinomials: a selective review](https://arxiv.org/abs/1712.06120)
(Balakrishnan and Wasserman, 2017) shows the classical chi-square and
likelihood ratio tests can have poor power here, and argues that a minimax
perspective, rather than a search for a test with a normal limit, is the more
productive way to design a replacement. The question is hard because the
usual proof technique, a central limit theorem for a fixed-dimensional
vector, has no direct analogue when the dimension itself is not fixed.

**Exact inference at the scale sparse tables demand.**
[A network algorithm for performing Fisher's exact test in r × c contingency tables](https://doi.org/10.1080/01621459.1983.10477989)
(Mehta and Patel, 1983) made exact permutation p-values computable for
tables beyond $2\times2$ by searching a network of partial column sums rather
than enumerating every table with the same margins. The approach still needs
to traverse a space that grows combinatorially with the table's size, and
making exact or near-exact inference tractable for the very large, very
sparse tables that arise from thousands of categories remains a live
computational problem rather than a solved one.

**Goodness of fit for a generative model's discrete output space.** Judging
whether a language model's distribution over generated text resembles human
text is the goodness-of-fit question of this chapter, asked over a category
space too large for any expected count to be reliably estimated.
[MAUVE: measuring the gap between neural text and human text using divergence frontiers](https://arxiv.org/abs/2102.01454)
(Pillutla and colleagues, 2021) answers a version of this by quantizing both
distributions into a shared, much smaller space before comparing them, which
sidesteps rather than solves the underlying question of what a principled
goodness-of-fit test looks like once the classical minimum-expected-count
condition cannot be met at any practical sample size.

**A hypothesis-testing foundation for calibration.**
[On calibration of modern neural networks](https://arxiv.org/abs/1706.04599)
(Guo, Pleiss, Sun, and Weinberger, 2017) documents, through binned
reliability diagrams, that modern networks' confidence scores depart
systematically from the true probability of being correct, but reports the
gap as a descriptive statistic rather than a test with a stated null
distribution and error rate. Building expected calibration error, or a
replacement for it, into a test with known size and power against
meaningful alternatives is open, and the binning choice that both defines the
categories and drives the bias-variance trade-off in the estimate is exactly
this chapter's expected-count problem in a new setting.

## How to think about this

The recurring move in this area is to ask which asymptotic regime a result
actually needs, rather than trusting that a classical theorem transfers once
its formula still typewrites correctly. Pearson's statistic and $G^2$ were
proved for fixed $k$; every modern failure mode in this chapter's territory
comes from an application where $k$ silently stopped being fixed, and the
honest first step in any of these open questions is naming what grows with
the sample size and what does not.

The second move is to look for the conditioning argument that made Fisher's
test exact, and ask whether an analogue exists in the harder setting.
Conditioning on a sufficient statistic is what turned an approximate test
into an exact one for a $2\times2$ table; the search for exact or
finite-sample-valid tests in sparse or high-dimensional tables is, at bottom,
a search for the right object to condition on, or the right permutation or
randomisation scheme to substitute when no such object is available.

A result becomes publishable in this area when it either produces a test
with a provable guarantee in a regime where the classical test has none, or
proves a matching lower bound showing no test can do better, the same
minimax logic that structures the high-dimensional testing literature more
broadly. A paper that merely reports a new heuristic without either kind of
guarantee, however well it performs empirically, is read by this community
as a starting point rather than an answer.

## In modern machine learning

Every structural idea in this chapter reappears in evaluating machine
learning systems, usually without the vocabulary that would make the
comparison to classical testing explicit.

**A confusion matrix is a contingency table, and comparing two of them needs
the paired test, not the two-sample one.**
[Approximate statistical tests for comparing supervised classification learning algorithms](https://doi.org/10.1162/089976698300017197)
(Dietterich, 1998) shows that the ordinary test for two independent
proportions, applied to two classifiers scored on the same test set, ignores
the pairing: it can reject a true null far too often when the classifiers err
on different items, and it is conservative when their errors are positively
correlated, as they usually are.
[Note on the sampling error of the difference between correlated proportions or percentages](https://doi.org/10.1007/BF02295996)
(McNemar, 1947) supplies the correct paired test, conditioning on the
discordant pairs exactly the way Fisher's exact test conditions on a table's
margins.

**Calibration diagnostics are binned goodness-of-fit tables wearing different
names.**
[On calibration of modern neural networks](https://arxiv.org/abs/1706.04599)
(Guo, Pleiss, Sun, and Weinberger, 2017) bins predictions by confidence and
compares observed accuracy in each bin to the confidence the model reported,
the identical observed-versus-expected structure Pearson built his statistic
to measure, applied to a model's outputs instead of a population's
categories.

**Goodness of fit for text is the same question at a category count no
classical test was built for.**
[MAUVE: measuring the gap between neural text and human text using divergence frontiers](https://arxiv.org/abs/2102.01454)
(Pillutla and colleagues, 2021) names the classical object explicitly: a
comparison between two distributions over a discrete outcome space, with the
outcome space here being every possible string, forcing a divergence measure
built for that scale in place of a chi-square statistic that could never see
enough of each category to be trustworthy.

**Sparse, high-dimensional categorical testing is the theoretical home for
all of the above.**
[Hypothesis testing for high-dimensional multinomials: a selective review](https://arxiv.org/abs/1712.06120)
(Balakrishnan and Wasserman, 2017) is the survey that treats the common
thread, testing a categorical distribution when the category count rivals
or exceeds the sample size, as one problem rather than a separate puzzle in
each application.

## Where to start reading

- Mehta and Patel, [A network algorithm for performing Fisher's exact test in r × c contingency tables](https://doi.org/10.1080/01621459.1983.10477989)
  (1983). The algorithm that made exact inference for tables beyond
  $2\times2$ computationally real.
- Balakrishnan and Wasserman, [Hypothesis testing for high-dimensional multinomials: a selective review](https://arxiv.org/abs/1712.06120)
  (2017). Why the classical chi-square test loses power as the category
  count grows, and what a minimax-motivated replacement looks like.
- McNemar, [Note on the sampling error of the difference between correlated proportions or percentages](https://doi.org/10.1007/BF02295996)
  (1947). The paired test that conditioning on a table's structure produces,
  seventy years before machine learning needed it to compare classifiers.
- Dietterich, [Approximate statistical tests for comparing supervised classification learning algorithms](https://doi.org/10.1162/089976698300017197)
  (1998). Why an unpaired comparison of two classifiers on one test set
  gives the wrong answer, and which paired tests fix it.
- Guo, Pleiss, Sun, and Weinberger, [On calibration of modern neural networks](https://arxiv.org/abs/1706.04599)
  (2017). The reliability diagram as a binned goodness-of-fit table, and the
  empirical case that modern networks fail it.
- Pillutla and colleagues, [MAUVE: measuring the gap between neural text and human text using divergence frontiers](https://arxiv.org/abs/2102.01454)
  (2021). Goodness of fit over a discrete output space too large for
  Pearson's statistic to see.
