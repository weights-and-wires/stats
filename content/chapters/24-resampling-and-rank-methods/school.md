---
tier: school
minutes: 12
sources:
  - "Weiss ch. 9"
questions:
  - q: "Six plants are split into two groups of three: three get a fertiliser, three get none. The fertilised group grows 11 cm on average and the untreated group grows 2 cm. Why can a permutation test never call this result significant at the usual 5% level, no matter how large the gap looks?"
    a: "With three plants in each group there are only 20 ways to split six numbers into a group of three and a group of three, so the smallest possible two-sided p-value is 2 out of 20, which is 0.10. That is the p-value you get from the most extreme split there is, the one where the two groups do not overlap at all, which is exactly what happened here. A result this small can never beat 0.05, because the arithmetic of the split does not allow it. You would need more plants before the method could ever report a smaller p-value."
  - q: "Why does shuffling the group labels tell you something about whether the fertiliser worked, when the shuffle uses the same six numbers you already measured?"
    a: "If the fertiliser did nothing, then which three of the six growth numbers happened to end up labelled 'fertilised' was down to chance, and any of the 20 ways of splitting the six numbers into two groups of three was equally likely. Shuffling the labels and recomputing the difference in means shows you exactly how big a gap chance alone tends to produce. If the gap you actually measured turns out to be unusually large compared to the shuffled versions, that is evidence the label was not chance alone."
  - q: "You have five measurements and want a spread for their median without assuming any particular shape for the data. What does the bootstrap do that a formula such as $\\sigma/\\sqrt n$ cannot?"
    a: "There is no simple formula for the standard error of a median, because the median is not a sum or an average that the usual algebra applies to. The bootstrap sidesteps this by drawing many resamples of size five, with replacement, from your five measurements, computing the median of each resample, and looking at how much those medians vary. That spread stands in for the spread the true median would show across repeated experiments, without ever assuming a distribution shape."
  - q: "A bootstrap resample of five measurements is drawn with replacement. Can it contain the same original measurement three times and miss two of the originals entirely?"
    a: "Yes. Sampling with replacement means each of the five slots in the resample is filled by picking one of the original five values at random, independently, and putting it back before the next pick. It is entirely possible, and expected to happen often, for one value to be picked more than once and for another to be left out of a particular resample. That variability from resample to resample is the whole point: it is what generates the spread you are trying to measure."
---

A researcher tests whether a fertiliser helps plants grow. Six plants are
available: three get the fertiliser, three do not, and a month later the
fertilised group has grown noticeably more. With only six plants there is no
room for the normal-based formulas from earlier chapters, which assume a
large sample and a known shape. This chapter asks what you can still say with
almost nothing to lean on beyond the numbers you measured.

## The idea

Start with the fertiliser experiment. The growth in centimetres for the three
fertilised plants is 10, 11, and 12. For the three untreated plants it is 1,
2, and 3. The fertilised group averages 11 cm and the untreated group
averages 2 cm, a gap of 9 cm. The question is whether a gap that size could
plausibly happen by chance alone, or whether it is evidence the fertiliser
did something.

Here is the trick. If the fertiliser truly changed nothing, then the six
growth numbers you measured would have come out the same regardless of which
three plants happened to get the label "fertilised". The label would be
irrelevant to the numbers, and any way of splitting the six numbers into a
group of three and a group of three would have been as likely as the one
you actually saw. So take the six numbers, forget which plant got which
treatment, and list every possible way to choose three of them for the
"fertilised" group. For six numbers split three and three, there are 20 such
ways.

For each of the 20 splits, work out the gap between the two group averages.
Most splits mix the small numbers and the large numbers together, so most
gaps are small. Only one split puts all three large numbers on one side and
all three small numbers on the other: the split you actually observed. That
split gives the largest possible gap, 9 cm, and its mirror image, putting the
small numbers as "fertilised" instead, gives the largest gap in the other
direction, minus 9 cm. Every other split gives something in between.

This list of 20 gaps, one for each way of relabelling the plants, is called
the **randomisation distribution**. It is not a formula from a table. It is
built entirely from the six numbers you already have, by asking what would
happen under every possible relabelling. The **p-value** is the fraction of
those 20 gaps that are at least as extreme as the one you observed. Here,
only the observed split and its mirror image are that extreme, so the
p-value is $2/20 = 0.10$.

### Sampling from your own sample

A different kind of gap shows up with a statistic that has no simple formula
at all. Suppose five researchers each measure the same plant's height, and
you want to know how much the *median* of five such measurements would vary
if you repeated the measuring. There is a formula for the spread of a mean,
$\sigma/\sqrt n$, but no equally simple formula for the spread of a median.

The **bootstrap** answers this by treating your five measurements as a
stand-in for the entire population of possible measurements. Draw five
values from your five measurements, one at a time, putting each value back
before the next draw, so the same measurement can be picked more than once.
This is called **resampling with replacement**. Compute the median of this
resample. Do it again, many times, and you get many resampled medians. How
much those resampled medians spread out is your estimate of how much the
true median would spread out if you had measured a fresh set of five plants.

Nothing about this needed a distribution shape. It needed only the ability
to draw repeatedly from the data you already collected.

```demo
{ "id": "bootstrap-resampler", "caption": "Resample a small dataset with replacement and watch the bootstrap distribution of the median build up." }
```

## The formulas you need

Write $n_1$ and $n_2$ for the two group sizes in a permutation test, with
$n = n_1 + n_2$ measurements in total.

The number of ways to split $n$ labelled measurements into a group of size
$n_1$ and a group of size $n_2$:

$$\binom{n}{n_1} = \frac{n!}{n_1!\,(n-n_1)!}$$

The **permutation p-value**, where $T$ is the gap between group means, $T_{\text{obs}}$ is the gap you measured, and the sum runs over all $\binom{n}{n_1}$ splits:

$$p = \frac{\text{number of splits with } |T| \ge |T_{\text{obs}}|}{\binom{n}{n_1}}$$

The **bootstrap standard error** of a statistic $\hat\theta$, where
$\hat\theta_1^*,\dots,\hat\theta_B^*$ are the values of the statistic
computed on $B$ resamples and $\bar\theta^*$ is their average:

$$\operatorname{SE}_{\text{boot}} = \sqrt{\frac{1}{B-1}\sum_{b=1}^{B}\left(\hat\theta_b^* - \bar\theta^*\right)^2}$$

## A worked example

Take the fertiliser data again: fertilised growth 10, 11, 12; untreated
growth 1, 2, 3.

**Step 1.** Compute the observed gap. The fertilised mean is
$(10+11+12)/3 = 11$. The untreated mean is $(1+2+3)/3 = 2$. The gap is
$11 - 2 = 9$ cm.

**Step 2.** Count the splits. Six numbers split into two groups of three
gives $\binom{6}{3} = 20$ possible splits.

**Step 3.** Find the extreme splits. The split you observed puts every large
number (10, 11, 12) on one side, which is the only way to get a gap of
exactly 9. Swapping which side is called "fertilised" gives a gap of $-9$.
No other split reaches 9 in either direction, because any other split mixes
at least one large number with the small ones, pulling the gap toward zero.
So exactly 2 of the 20 splits are at least as extreme as what you observed.

**Step 4.** Compute the p-value.

$$p = \frac{2}{20} = 0.10$$

**What it means.** A gap this large would appear 10% of the time from
chance relabelling alone, even if the fertiliser did nothing. That is not
small enough to call the result significant at the usual 5% threshold, so
this experiment cannot rule out chance as the explanation, however striking
the 9 cm gap looks. The result is a limit of the experiment's size, not of
the method.

## Common mistakes

- **Treating a striking gap as proof.** A large difference in a tiny sample
  can still be the most extreme split available and still fail to reach
  5%. Look at the p-value, not at how big the gap feels.
- **Forgetting that the smallest possible p-value depends on group size.**
  With three plants per group, no relabelling test can ever report a
  p-value below 0.10. Checking whether your design can even reach 0.05
  matters before you collect the data.
- **Confusing a bootstrap resample with a new experiment.** A resample
  reuses your existing measurements; it teaches you about the spread of
  your estimate, not about plants you never measured. It cannot fix a
  biased original sample.
- **Resampling without replacement.** Drawing five values from five
  measurements without replacement always gives back the same five numbers
  in a different order, which is useless. Replacement is what lets the
  resample differ from the original.
- **Using too few resamples.** A bootstrap built from ten resamples is too
  noisy to trust. Real bootstraps use thousands of resamples, because more
  resamples only cost computer time, not new data.

## Stepping up

This tier built a permutation test for a two-group difference and a
bootstrap for a median, both by brute enumeration or repeated resampling on
tiny examples. It never said why either procedure is trustworthy in
general, why a rank-based test exists as a third option, or what happens
when the statistic being resampled is badly behaved. The undergraduate tier
states the permutation test's guarantee precisely, in terms of a property
called exchangeability, introduces the Wilcoxon rank tests as an
alternative that trades some sensitivity for freedom from distributional
assumptions, and shows a case where the bootstrap's answer is wrong however
many resamples you draw.
