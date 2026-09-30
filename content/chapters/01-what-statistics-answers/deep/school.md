---
tier: school
minutes: 14
sources:
  - title: "NCERT Class 11, Statistics for Economics, chapter 2: Collection of data"
    url: "https://ncert.nic.in/textbook/pdf/kest102.pdf"
  - title: "OpenIntro Statistics, 4th edition, chapter 1: Introduction to data (free PDF and source)"
    url: "https://github.com/OpenIntroStat/openintro-statistics"
  - title: "P. B. Stark, SticiGui, chapter on sampling and the Literary Digest poll"
    url: "https://www.stat.berkeley.edu/~stark/SticiGui/Text/sampling.htm"
  - title: "Lusinchi (2012), 'President' Landon and the 1936 Literary Digest poll, Social Science History"
    url: "https://doi.org/10.1017/S014555320001035X"
---

## Every possible sample, written out

The core tier claimed that a random sample makes your error predictable. The
cleanest way to see why is to take a population so small that you can list
every sample it could give you.

Suppose a group has four students, and their weekly sport hours are 2, 4, 6,
and 8. The population mean is $\mu = (2 + 4 + 6 + 8)/4 = 5$ hours. You draw two
names from a hat, without putting the first name back. There are six possible
pairs, and each is equally likely. The following table lists them with the
sample mean of each:

| Sample | Sample mean $\bar x$ | Distance from $\mu = 5$ |
|---|---|---|
| 2, 4 | 3 | 2 |
| 2, 6 | 4 | 1 |
| 2, 8 | 5 | 0 |
| 4, 6 | 5 | 0 |
| 4, 8 | 6 | 1 |
| 6, 8 | 7 | 2 |

Read the table in three ways.

First, the six sample means average to $(3 + 4 + 5 + 5 + 6 + 7)/6 = 5$, which is
exactly $\mu$. No single sample is guaranteed to be right, but the method is
right on average. That property has a name in later chapters: the sample mean
is *unbiased*.

Second, the sample means are bunched more tightly than the individual values.
The individual hours run from 2 to 8. The sample means run from 3 to 7, and a
third of them hit 5 exactly. Averaging two values lets a high value and a low
value cancel, so extreme averages are rarer than extreme individuals.

Third, you can answer a question before drawing anything: "How likely is
my estimate to be off by 2 hours or more?" Two of the six samples do that, so
the chance is $2/6 = 1/3$. This is what "the error is predictable" means. You
do not know which pair you will draw, but you know the full list of what could
happen and how often.

The sample means are also a little less spread out than the formula
$\sigma/\sqrt{n}$ predicts. The population standard deviation is
$\sigma = \sqrt{5} \approx 2.24$, so $\sigma/\sqrt{2} \approx 1.58$, while
the six means actually have standard deviation $\sqrt{10/6} \approx 1.29$.
The formula assumes the population is much larger than the sample, and here
you drew half of it. When the sample is a sizeable share of the population, a
correction is needed, and the undergraduate tier derives it.

For a school of 1,200 students and a sample of 50, the list of possible samples
is far too long to write out. The standard error $\sigma/\sqrt{n}$ is a
shortcut that summarises how spread out that enormous list of sample means is.
The square root appears because averaging cancels errors only partly: doubling
the sample does not halve the typical error, because the extra students bring
their own ups and downs along with the cancelling.

## A second worked example: a yes-or-no question

Many surveys ask a question with two answers. Code "yes" as 1 and "no" as 0.
Then the sample proportion $\hat p$ is the sample mean of those 1s and 0s, and
the standard error formula still applies. For a population in which a fraction
$p$ would say yes, the standard deviation of the 0-and-1 values works out to
$\sqrt{p(1-p)}$, so

$$\operatorname{SE}(\hat p) = \sqrt{\frac{p(1-p)}{n}}$$

where $p$ is the population proportion and $n$ is the sample size. As with
$\sigma$, you do not know $p$, so you put $\hat p$ in its place.

A newspaper asks 1,000 randomly chosen voters in a constituency whether they
plan to vote for candidate A. Of them, 540 say yes.

**Step 1.** Compute the sample proportion.

$$\hat p = \frac{540}{1000} = 0.54$$

**Step 2.** Estimate the standard error.

$$\operatorname{SE}(\hat p) \approx \sqrt{\frac{0.54 \times 0.46}{1000}} = \sqrt{0.0002484} \approx 0.0158$$

That is about 1.6 percentage points.

**Step 3.** Read it. A typical random sample of 1,000 lands about 1.6 points
from the truth. For samples this large, landing more than two standard errors
away, about 3.2 points, is rare. So 54% is good evidence that candidate A is
ahead, though not overwhelming evidence, since 54% minus 3.2 points is still
above 50% by less than a point.

**Step 4.** Ask how many voters you would need for a standard error of 1.5
points in the worst case. The product $p(1-p)$ is largest at $p = 0.5$, where
it equals 0.25. Solve

$$\sqrt{\frac{0.25}{n}} = 0.015 \quad\Longrightarrow\quad n = \frac{0.25}{0.015^2} = 1111.1$$

so about 1,112 voters. That number does not depend on how many voters live in
the constituency, which is the most surprising fact in this chapter, and the
section on confusions returns to it.

## A third worked example: 2.4 million replies that got it wrong

In 1936 the American magazine *Literary Digest* mailed about 10 million ballot
cards before the US presidential election and got back about 2.38 million. On
that enormous sample it predicted that Alf Landon would beat Franklin
Roosevelt with about 57% of the vote. Roosevelt won with about 61%, and Landon
received about 37%. George Gallup, polling about 50,000 people, predicted a
Roosevelt win with 55.7%.

Put the standard error formula to work on the *Digest*'s numbers:

$$\operatorname{SE}(\hat p) = \sqrt{\frac{0.57 \times 0.43}{2{,}380{,}000}} \approx 0.00032$$

That is 0.03 percentage points. The actual miss on Landon's share was about 57
minus 37, which is 20 points: more than 600 standard errors. No amount of bad
luck produces a miss like that. The error was bias.

Why was it so wrong? Most textbooks blame the mailing list. It drew heavily on
telephone directories and car registrations, alongside club rosters, voter
rolls, and city directories, and in 1936 owning a car or a telephone went with being
better off, which went with voting for Landon. That is a problem with the
**sampling frame**, the list you draw from.

Researchers still argue about how much of the miss the list explains. In 1988
the political scientist Peverill Squire studied a 1937 Gallup survey that asked
people whether they had received a *Digest* ballot and whether they had sent it
back. The people who sent ballots back leaned towards Landon, and the people who
did not leaned towards Roosevelt. That is **non-response bias**, and Squire
found that if everyone had replied, the *Digest* would at least have named the
right winner. Yet his rough split of the error still gave the larger share to
the list, about 11 points against 7 for non-response. In 2012 Dominic Lusinchi
reweighted the same survey to match known population figures and argued the
opposite: most car and telephone owners favoured Roosevelt too, so the list
tilted towards Landon but not by enough to flip the result, and non-response
did most of the damage. The 1937 survey is itself imperfect, since it was a
quota poll that over-represented owners, so the question is not closed.

For this chapter the disagreement does not change the lesson. Both mechanisms
are bias, and neither shrinks as the sample grows.

Gallup's poll was not perfect either. It was a quota sample, in which
interviewers chose whom to ask so as to fill set numbers of each kind of
person, so a standard error computed as if the sample were random is only a
rough guide. Even so, his miss of about 5 points is more than 20 of those
nominal standard errors of 0.22 points, so it carried bias as well. The lesson
is not that small samples are good. It is that the standard error only
measures luck, and a sample that is drawn badly is wrong by an amount the
standard error does not see.

## Three confusions the formulas do not fix

**"A sample of 1,000 cannot describe a country of 140 crore."** It can,
provided it is random. The standard error $\sqrt{p(1-p)/n}$ contains the sample
size $n$ and not the population size $N$. A spoonful of well-stirred soup tells
you how salty the pot is whether the pot holds one litre or a hundred. What
matters is the stirring, which is the randomness, and the size of the spoon.
The population size starts to matter only when the sample is a sizeable
fraction of the population, and the undergraduate tier gives the correction.

**"Random means haphazard."** Stopping whoever walks past the school gate feels
random, but you tend to stop people who look approachable, who are not in a
hurry, and who happen to be at that gate at that time. A random sample needs a
chance mechanism you did not control: a lottery of names, random numbers, or a
computer draw from a full list. The NCERT text calls the lottery version the
lottery method, and it is the right picture.

**"The margin of error covers every kind of error."** The "give or take" that
surveys report is a multiple of the standard error. It measures sampling error
only. It says nothing about a bad frame, people refusing to answer, a leading
question, or people telling the interviewer what they think the interviewer
wants to hear. A poll can report a margin of 1 point and be wrong by 10.

## Try it yourself

A college canteen serves 1,500 students. The manager picks 60 students by
drawing roll numbers at random and asks each how many rupees they spent in the
canteen last week. The 60 answers add up to ₹5,400, and their standard
deviation is ₹36.

1. Name the population, the parameter, the sample, and the statistic.
2. Estimate the average weekly spend and its standard error.
3. How many students would the manager need for a standard error of ₹3?
4. A colleague suggests a cheaper plan: ask the first 60 students in the lunch
   queue. What goes wrong?

Work it through before you read on.

**Answers.**

1. The population is all 1,500 students. The parameter is their average weekly
   canteen spend, $\mu$. The sample is the 60 students drawn. The statistic is
   the average spend of those 60, $\bar x$.
2. The average spend is $\bar x = 5400/60 = 90$ rupees. The standard error is
   about $36/\sqrt{60} = 36/7.746 \approx 4.65$ rupees.
3. Solve $36/\sqrt{n} = 3$, so $\sqrt{n} = 12$ and $n = 144$.
4. Students in the lunch queue are, by definition, students who eat at the
   canteen that day. They spend more than students who bring food from home, so
   the estimate leans high. That is bias from the frame, and asking 600 people
   in the queue would not remove it.

## Where India uses samples instead of a census

The Census of India tries to count every person in the country, once every ten
years. It is enormous, slow, and expensive, and it asks a short list of
questions. Between censuses, the country learns about employment, spending,
and health mostly from sample surveys run by the National Statistical Office,
formerly the National Sample Survey Office.
These surveys visit a random selection of households chosen in stages, first
villages and urban blocks, then households within them, and they ask far more
detailed questions than a census could.

This is the core tier's point about a census being worse than a sample, at
national scale. Because the survey is smaller, its interviewers can be better
trained and its questions more detailed. Because it is random, its error can be
calculated. Exit polls on election day use the same idea, and when they fail,
the cause is usually the one the *Literary Digest* showed: who agrees to answer.

## Further reading

- [NCERT Class 11, *Statistics for Economics*, chapter 2](https://ncert.nic.in/textbook/pdf/kest102.pdf).
  The school-level treatment of census versus sample, random and non-random
  sampling, and sampling versus non-sampling errors, with Indian examples.
- [OpenIntro Statistics, chapter 1](https://github.com/OpenIntroStat/openintro-statistics).
  A free textbook whose first chapter covers sampling principles, bias, and
  study design with many short exercises.
- [SticiGui, the chapter on sampling](https://www.stat.berkeley.edu/~stark/SticiGui/Text/sampling.htm).
  An online text from Berkeley that walks through the *Literary Digest* poll
  and the difference between a random sample and a convenience sample.
- [Lusinchi, "'President' Landon and the 1936 Literary Digest poll"](https://doi.org/10.1017/S014555320001035X)
  (2012). A research article that reviews the earlier analyses, including
  Squire's 1988 study, and reweights the 1937 follow-up survey to argue that
  non-response, rather than the mailing list, sank the poll.
