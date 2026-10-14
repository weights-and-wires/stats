---
tier: school
minutes: 14
sources:
  - "Weiss ch. 1"
  - "NCERT Statistics for Economics XI ch. 2"
questions:
  - q: "A school has 20 sections of about 40 students each. One plan picks 2 students at random from every section. Another picks 2 whole sections at random and surveys every student in them. Name each method and say which one guarantees that every section is represented."
    a: "The first plan is stratified sampling: the sections are the strata, and a simple random sample is drawn from every one of them. The second is cluster sampling: the sections are the clusters, and a few whole clusters are chosen at random. Only the stratified plan guarantees every section appears in the sample. The cluster plan is cheaper to run, because you visit two classrooms instead of twenty, but its estimate depends heavily on which two sections the draw happens to pick."
  - q: "A survey of 5,000 households misses every household without a fixed address. Does surveying 50,000 households from the same list fix this? What kind of error is it?"
    a: "No. The list itself leaves those households out, so they have no chance of being chosen however large the sample gets. This is undercoverage, a non-sampling error. A larger sample shrinks the sampling error, the chance difference between sample and population, but it reproduces the same gap in the list ten times over. The fix is a better sampling frame, not a bigger sample."
  - q: "A researcher finds that students who take music lessons score higher in mathematics than students who do not. Can she conclude that music lessons raise mathematics scores? What study would let her?"
    a: "No. This is an observational study: the students chose their own activities. Families who pay for music lessons may also differ in income, time for homework, or encouragement, and any of these could explain the higher scores. To show cause and effect she needs an experiment: take a group of students, randomly assign some to music lessons and the rest to a comparable activity, and compare the two groups' mathematics scores afterwards."
  - q: "What is the difference between random sampling and random assignment, and what does each one let you conclude?"
    a: "Random sampling decides who is in the study: chance picks the members of the population you measure, so the results generalise to that population. Random assignment decides which treatment each member of the study receives, so the groups are alike on average except for the treatment, and a difference in outcomes can be put down to the treatment. A study can have either, both, or neither, and the conclusion it supports changes accordingly."
  - q: "In a stratified sample of 50 from a college of 1,000 students, 600 are in arts and 400 in science. How many should come from each stream under proportional allocation?"
    a: "Proportional allocation gives each stratum the same share of the sample as it has of the population. Arts gets $50 \\times 600/1000 = 30$ and science gets $50 \\times 400/1000 = 20$. Together they make the 50 the sample needs."
---

Your school's principal is thinking of starting a bus service and wants to
know how many of the 800 students would use it. You could ask all 800, or you
could ask 40, but which 40, and with what question? Ask 40 students waiting at
the town bus stop and the answer is settled before you start. No formula can
repair data that was collected badly.

## The idea

### Where data comes from

**Primary data** is data you collect yourself, for your own question.
**Secondary data** was collected by someone else, such as a school register
or a government report. In India the largest sources are the Census of India,
which counts every household about once a decade, and the National Sample
Survey Office (NSSO), which runs large sample surveys. Always check how
secondary data was collected and whether its definitions match your question.

You collect primary data by interview or questionnaire. A personal interview
gets the fullest answers but takes the most time. A posted or online
questionnaire is cheap, but many people never reply. A good question is short,
asks one thing, and does not hint at the answer you hope for. "Wouldn't a
school bus make your mornings easier?" leads the reader. "Would you use a
school bus? Yes / No / Not sure" does not. A **pilot survey** on a few people
catches confusing questions early.

### Census or sample

A **census** collects data from every member of the population. A **sample
survey** collects it from part. A sample is cheaper and faster, and as
[What statistics answers](/book/01-what-statistics-answers) showed, it can be
more accurate. To draw one you need a **sampling frame**, a list of the
population. Here it is the register of 800 names.

### Ways to draw a sample

**Simple random sampling** gives every possible group of 40 students the same
chance of being the sample. Number the students 001 to 800 and read
three-digit groups from a random-number table, skipping 000, anything above
800, and repeats. From the row `58273 91046 30815 72290` you take 582, 739,
104, and 630, skip 815, then take 722.

**Systematic sampling** takes a random start and then every $k$th name. It
goes wrong if the list repeats in a pattern that matches $k$.

**Stratified sampling** splits the population into groups called strata,
whose members are alike, and draws a simple random sample from every stratum.
With classes 9 to 12 as strata, every class gets a place.

**Cluster sampling** picks a few whole groups, called clusters, at random and
surveys everyone in them, such as two sections out of twenty. Stratified
sampling takes some members of every group. Cluster sampling takes every
member of some groups.

**Convenience sampling** asks whoever is easy to reach. **Quota sampling**
fills a fixed number per group but lets the interviewer choose who. A
**voluntary response** sample lets people decide whether to answer. None uses
chance, so the sample tilts towards people who are handy, willing, or angry,
and nothing tells you how large the tilt is.

### Sampling and non-sampling errors

**Sampling error** is the gap between sample and population that comes from
chance alone. It shrinks as the sample grows, and a census has none.
**Non-sampling errors** come from how the data was collected, and a census can
have them too:

- **Undercoverage:** the frame misses part of the population.
- **Non-response:** chosen people do not answer.
- **Response bias:** people answer untruthfully, to look good or to please.
- **Wording:** the question pushes people towards one answer.

A bigger sample fixes none of them.

### Watching or intervening

An **observational study** records what people already do. An **experiment**
assigns a treatment and measures the response. To test whether a daily maths
drill raises scores, comparing students who chose the drill with those who did
not mixes the drill with motivation, a confounder in the sense of
[Causal questions](/book/26-causal-questions). An experiment uses these
principles:

- **Control group:** students without the drill, to compare against.
- **Random assignment:** chance decides who gets the drill, so the groups are
  alike on average in everything else.
- **Replication:** enough students per group for chance differences to
  average out.
- **Placebo and blinding:** the control group does a similar-looking activity,
  and the marker does not know who was in which group.
- **Blocking:** randomise separately within similar groups, such as Class 9
  and Class 10, so class differences drop out.
- **Matched pairs:** pair students with similar past scores and toss a coin
  within each pair.

## The formulas you need

Write $N$ for the population size and $n$ for the sample size.

The chance that a given member is chosen in a simple random sample:

$$P(\text{chosen}) = \frac{n}{N}$$

The **sampling interval** of a systematic sample, which starts at a random
number from 1 to $k$:

$$k = \frac{N}{n}$$

The **proportional allocation**, where stratum $h$ has $N_h$ members and you
draw $n_h$ of them:

$$n_h = n \times \frac{N_h}{N}$$

The **stratified estimate** of a proportion, where $\hat p_h$ is the
proportion saying yes in stratum $h$:

$$\hat p = \sum_h \frac{N_h}{N}\,\hat p_h$$

The **response rate**, where $r$ of the $n$ people chosen answered:

$$\text{Response rate} = \frac{r}{n}$$

## A worked example

The school has 240 students in Class 9, 200 in Class 10, 200 in Class 11, and
160 in Class 12. You want $n = 40$.

**Step 1.** A systematic sample has interval $k = 800/40 = 20$. With random
start 13, the sample is students 13, 33, 53, and so on up to
$13 + 39 \times 20 = 793$.

**Step 2.** A stratified sample with proportional allocation instead:

$$n_9 = 40 \times \tfrac{240}{800} = 12, \quad n_{10} = n_{11} = 40 \times \tfrac{200}{800} = 10, \quad n_{12} = 40 \times \tfrac{160}{800} = 8$$

**Step 3.** In the four classes, 9 of 12, 6 of 10, 4 of 10, and 2 of 8 say they
would use the bus, so the stratum proportions are 0.75, 0.60, 0.40, and 0.25.

$$\hat p = 0.30 \times 0.75 + 0.25 \times 0.60 + 0.25 \times 0.40 + 0.20 \times 0.25 = 0.525$$

That predicts $0.525 \times 800 = 420$ riders. Under proportional allocation
this equals the plain sample proportion, $21/40$.

**Step 4.** At the bus stop, 34 of 40 students say yes, a proportion of 0.85.
A gap of 0.325 is far too large to be chance. It is bias, and asking 400
students there would not shrink it.

About 420 students, roughly half the school, would use the bus, give or take
the sampling error.

## Common mistakes

- **Swapping stratified and cluster sampling.** Every stratum is sampled
  from; most clusters are left out entirely.
- **Calling a quota sample random.** If a person chose whom to ask, it is not
  random, however balanced the quotas look.
- **Expecting size to fix non-sampling errors.** A larger sample reduces
  sampling error only.
- **Believing a census is error-free.** It has no sampling error, but it can
  still have non-response and response bias.
- **Mixing up random sampling and random assignment.** Random sampling lets you
  generalise to the population. Random assignment lets you claim cause.

## Stepping up

This tier named the sampling designs but never measured how precise each one
is. At undergraduate level, [Survey sampling](/book/16a-survey-sampling) writes down the variance of the
estimate under simple random sampling without replacement, including the
finite population correction $1 - n/N$. It shows when stratifying helps and
how much a cluster sample loses. [Design of experiments](/book/22b-design-of-experiments) turns random
assignment and blocking into
[analysis of variance](/book/22a-analysis-of-variance), which tests whether
treatment groups differ by more than chance. Both turn this chapter's advice
into numbers you can compare.
