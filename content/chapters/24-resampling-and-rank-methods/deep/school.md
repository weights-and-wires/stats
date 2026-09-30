---
tier: school
minutes: 13
sources:
  - title: "OpenIntro, Introduction to Modern Statistics (2e), chapter 11: Hypothesis testing with randomization"
    url: "https://openintro-ims.netlify.app/foundations-randomization"
  - title: "OpenIntro, Introduction to Modern Statistics (2e), chapter 12: Confidence intervals with bootstrapping"
    url: "https://openintro-ims.netlify.app/foundations-bootstrapping"
  - title: "Hesterberg (2015), What teachers should know about the bootstrap"
    url: "https://arxiv.org/abs/1411.5279"
  - title: "Lady tasting tea (Wikipedia)"
    url: "https://en.wikipedia.org/wiki/Lady_tasting_tea"
---

The core tier shuffled six plant labels and resampled five measurements. This
page adds the famous experiment that started the shuffling idea, a second
permutation test where the answer depends on a choice you have to make before
you look, a bootstrap small enough to work out exactly by hand, and a third
tool, ranks, that the core tier left for the undergraduate tier. It ends with
the questions a shuffle can and cannot answer.

## The lady tasting tea

In the 1920s, at an agricultural research station in England, a scientist
named Muriel Bristol claimed she could taste whether milk had been poured into
a cup before the tea or after it. The statistician Ronald Fisher designed a
test for her claim and later made it the opening example of his 1935 book on
experiments. His design is a permutation test.

Prepare 8 cups: 4 with milk first and 4 with tea first, in a random order. Tell
the taster there are 4 of each, and ask her to pick out the 4 milk-first cups.

**If she cannot taste the difference,** her choice of 4 cups is a random
selection from 8. The number of ways to choose 4 cups from 8 is

$$\binom{8}{4} = \frac{8!}{4!\,4!} = 70$$

and all 70 are equally likely. Exactly one of them is the correct set. So a
taster who is guessing gets all four right with probability
$1/70 \approx 0.014$.

**What about three right?** To get exactly 3 right, she picks 3 of the 4
milk-first cups and 1 of the 4 tea-first cups. That can happen in
$\binom{4}{3}\binom{4}{1} = 4 \times 4 = 16$ ways. So the chance of 3 or more
right by guessing is $(16 + 1)/70 = 17/70 \approx 0.243$.

**What it means.** With this design only a perfect score is convincing at the
5% level. Three out of four right happens about a quarter of the time by pure
luck, so it proves nothing. Fisher knew this before a single cup was poured,
which is the real lesson: work out what result would count as evidence before
you run the experiment. The story goes that she identified all 8 cups
correctly.

The counting is the same as the core tier's fertiliser experiment. There, 20
equally likely ways to split six plants into two groups of three played the
role of the 70 ways to choose four cups.

## A second permutation test: screens before bed

A student wants to know whether using a phone in the hour before bed shortens
sleep. Eight volunteers are randomly assigned, four to "no screens" and four to
"screens as usual", and each reports their hours of sleep that night. The
following table shows the results:

| No screens | Screens |
|---|---|
| 7.9 | 6.5 |
| 8.4 | 7.4 |
| 7.2 | 6.9 |
| 8.8 | 7.0 |

**Step 1: the observed gap.** The no-screens mean is
$(7.9 + 8.4 + 7.2 + 8.8)/4 = 8.075$ hours. The screens mean is
$(6.5 + 7.4 + 6.9 + 7.0)/4 = 6.95$ hours. The gap is $8.075 - 6.95 = 1.125$
hours.

**Step 2: the number of splits.** If screens make no difference, each person's
sleep would have been the same whichever group they were in. Then any 4 of the
8 numbers were equally likely to land in the "no screens" group. There are
$\binom{8}{4} = 70$ such splits.

**Step 3: the splits at least as extreme.** Work through them, or reason it out.
The gap is largest when the four biggest numbers, 8.8, 8.4, 7.9, and 7.4, are
all in the no-screens group. That split gives a gap of 1.225 hours, bigger than
the one observed, because 7.4 is bigger than 7.2. The observed split, with
7.2 in place of 7.4, comes second at 1.125. Every other split mixes in a
smaller number and gives a smaller gap. So 2 of the 70 splits give a gap of
1.125 or more.

**Step 4: one side or two?** Here you meet a choice.

- If the question was "do screens *reduce* sleep?", only gaps in that
  direction count, and the p-value is $2/70 \approx 0.029$.
- If the question was "do screens make *any* difference?", gaps of $-1.125$ or
  less count too. By symmetry there are 2 of those, so the p-value is
  $4/70 \approx 0.057$.

**What it means.** The one-sided test calls the result significant at 5% and
the two-sided test does not. Neither is wrong. What would be wrong is looking
at the data first and then choosing the version that gives the smaller
p-value. The student must decide the direction of the question before
collecting any data. Here the question came from a suspicion that screens
*shorten* sleep, so the one-sided test was the honest choice, stated in
advance.

## A bootstrap you can work out exactly

The core tier drew thousands of random resamples. With three data points you
can list every possible resample and get the bootstrap answer exactly, with no
randomness at all.

A student times three waits at a bus stop: 4, 7, and 15 minutes. The median is
7 minutes. How much would the median of three waits vary?

**Step 1: count the resamples.** A resample makes 3 draws, each one of the 3
values, with replacement. There are $3 \times 3 \times 3 = 27$ ordered
resamples, such as (4, 15, 4), and each is equally likely, with probability
$1/27$.

**Step 2: find when the median is 4.** The median of three numbers is the
middle one. It equals 4 exactly when at least two of the three draws are 4.
Exactly two 4s: choose which 2 of the 3 draws are 4 in $\binom{3}{2} = 3$ ways,
and the other draw is 7 or 15, so $3 \times 2 = 6$ resamples. Three 4s: 1
resample. That gives $7/27$. By the same argument the median is 15 with
probability $7/27$. It is 7 in the remaining $27 - 14 = 13$ resamples, so with
probability $13/27$.

**Step 3: the bootstrap standard error.** The average of the bootstrap medians
is

$$\frac{7 \times 4 + 13 \times 7 + 7 \times 15}{27} = \frac{224}{27} \approx 8.30$$

The average of their squares is $(7 \times 16 + 13 \times 49 + 7 \times 225)/27 = 2324/27 \approx 86.07$.
The variance is $86.07 - 8.30^2 \approx 17.25$, and the bootstrap standard
error is $\sqrt{17.25} \approx 4.15$ minutes.

**What it means.** With only three waits, the median could well have been 4
or 15 rather than 7, and the standard error of about 4 minutes says so. Because
you listed all 27 resamples, this is the exact bootstrap distribution. The
core tier's formula with $B - 1$ is for when you draw resamples at random and
have to estimate this distribution.

**A trap in the counting.** You might list the *different-looking* resamples
instead: {4, 4, 4}, {4, 4, 7}, {4, 7, 15}, and so on. There are 10 of them, but
they are not equally likely. The set {4, 7, 15} arises from 6 orderings, while
{4, 4, 4} arises from only 1. Always count ordered draws, since those are the
equally likely outcomes.

## Ranks: a third tool that ignores how big the numbers are

A permutation test on the gap between means still uses the size of every
number. A single wrong value, such as 18.8 hours typed for 8.8, would change the
no-screens mean by 2.5 hours and swamp everything else. A rank test uses only
the *order* of the numbers.

For the sleep data, count the pairs in which a no-screens person slept longer
than a screens person. There are $4 \times 4 = 16$ pairs:

- 7.9 beats all 4 screens values.
- 8.4 beats all 4.
- 7.2 beats 6.5, 6.9, and 7.0, but not 7.4, so 3.
- 8.8 beats all 4.

That makes 15 wins out of 16. This count is called the Mann-Whitney $U$
statistic. If screens make no difference, the same 70 equally likely splits
apply, and only 2 of them give 15 or more wins: the observed split and the
split with 7.4 in place of 7.2, which gives 16. The one-sided p-value is again
$2/70 \approx 0.029$.

Type 18.8 in place of 8.8 instead. The gap between means jumps from 1.125 to
3.625 hours, but 18.8 still beats all four screens values, so the count of wins
is still 15. The rank test gives exactly the same answer. However wrong one
value is, it can change the count of wins by at most 4, the number of values in
the other group. Making the largest value larger changes nothing at all.

## Try it yourself

Work these out before you read the answers.

1. Ten people are split randomly into two groups of 5. How many splits are
   there, and what is the smallest one-sided p-value a permutation test could
   ever give?
2. A tea-tasting test uses 6 cups, 3 of each kind. What is the chance of a
   perfect score by guessing?
3. The data are 2 and 9. List all ordered bootstrap resamples of size 2, and
   find the bootstrap standard error of the mean.
4. Group A is {12, 15, 30} and group B is {10, 11, 14}. How many of the 9 pairs
   does A win?

**Answers.**

1. There are $\binom{10}{5} = 252$ splits. Only the single most extreme split
   can reach the observed gap, so the smallest one-sided p-value is
   $1/252 \approx 0.004$. Two-sided, it is $2/252 \approx 0.008$.
2. There are $\binom{6}{3} = 20$ ways to pick 3 cups, and one is right, so the
   chance is $1/20 = 0.05$. A perfect score barely reaches 5%, which is why
   Fisher used 8 cups.
3. The four resamples are (2, 2), (2, 9), (9, 2), and (9, 9), with means 2,
   5.5, 5.5, and 9. Their average is 5.5, and their variance is
   $(3.5^2 + 0 + 0 + 3.5^2)/4 = 6.125$, so the bootstrap standard error is
   $\sqrt{6.125} \approx 2.47$.
4. 12 beats 10 and 11, which is 2. 15 beats all three, which is 3. 30 beats all
   three, which is 3. So A wins $2 + 3 + 3 = 8$ of the 9 pairs.

## What a shuffle does and does not tell you

**The p-value is not the chance that the null hypothesis is true.** A
permutation p-value of 0.029 says that if screens made no difference, a gap
this large would turn up in 2.9% of equally likely splits. It does not say
there is a 2.9% chance that screens make no difference. That second number
needs the prior beliefs of [the Bayesian account](/book/17-the-bayesian-account).

**The shuffle is justified by the random assignment.** In the sleep study the
student assigned people to groups at random, so under "no difference" every
split really was equally likely. The shuffle copies what the random assignment
could have done. If the data came from people who chose for themselves whether
to use screens, a shuffle still tests whether the two groups differ, but a
small p-value no longer shows that screens *cause* the difference. The people
who choose screens may differ in other ways, which the chapter on
[causal questions](/book/26-causal-questions) takes up.

**A bootstrap spread is about the statistic, not the data.** The bootstrap
standard error of 4.15 minutes describes how much the median of three waits
would vary from one set of three waits to another. It does not describe how
much a single wait varies. A bootstrap can only reflect the data you have: if
the three waits all happened to be at a quiet time of day, no amount of
resampling will reveal the long waits at rush hour.

This logic runs every day in real systems. When a website tests two versions
of a page, it assigns each visitor at random to one version. The comparison of
the two groups' click rates is then justified by the same argument as the
sleep study, with millions of visitors in place of eight.

## Further reading

- [OpenIntro, Hypothesis testing with randomization](https://openintro-ims.netlify.app/foundations-randomization).
  A free textbook chapter that builds p-values from shuffling, with several
  real studies worked in full.
- [OpenIntro, Confidence intervals with bootstrapping](https://openintro-ims.netlify.app/foundations-bootstrapping).
  The bootstrap at the level of this page, carried on to confidence intervals.
- [Hesterberg, What teachers should know about the bootstrap](https://arxiv.org/abs/1411.5279).
  Written for teachers but readable by a strong student. The first sections
  explain with pictures why resampling works and when it misleads.
- [The lady tasting tea](https://en.wikipedia.org/wiki/Lady_tasting_tea). The
  history of Fisher's experiment, with the same counting as this page and a
  note on how the design could be improved.
