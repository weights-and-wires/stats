---
tier: school
minutes: 14
sources:
  - title: "Meier, The biggest public health experiment ever: the 1954 field trial of the Salk poliomyelitis vaccine"
    url: "https://webpages.math.luc.edu/~mgb/courses/s203/MeierPolio.htm"
  - title: "Çetinkaya-Rundel and Hardin, Introduction to Modern Statistics, chapter 2 (study design)"
    url: "https://openintro-ims.netlify.app/"
  - title: "Hernán and Robins, Causal Inference: What If, chapters 1 to 3"
    url: "https://miguelhernan.org/whatifbook"
---

The core tier explained the kidney-stone reversal with weights and argued
that random assignment settles a causal question. This page shows how to fix
a misleading combined rate, works a second reversal and gives you a third to
try, sorts third variables into three shapes, and tells the story of a
vaccine trial where the sensible-looking design was biased and the
randomised one was not.

## Using the same weights for both groups

The kidney-stone reversal happened because the two treatments averaged
their subgroup rates with different weights. Treatment A's combined rate
used weights $87/350$ for small stones and $263/350$ for large stones.
Treatment B's used $270/350$ and $80/350$. Each treatment was scored on a
different mix of patients, so the combined rates compared the mixes as much
as the treatments.

The fix is to score both treatments on the **same** mix. The natural choice
is the mix of all 700 patients together: $87 + 270 = 357$ small stones and
$263 + 80 = 343$ large ones. The **standardised rate** for a treatment is

$$\text{standardised rate} = \frac{357}{700}\,\hat p_{\text{small}} + \frac{343}{700}\,\hat p_{\text{large}}$$

where $\hat p_{\text{small}}$ and $\hat p_{\text{large}}$ are that
treatment's own success rates in each subgroup, and the weights $357/700
\approx 0.51$ and $343/700 \approx 0.49$ are the same for both treatments.

For treatment A:

$$0.51 \times 0.931 + 0.49 \times 0.730 \approx 0.833$$

For treatment B:

$$0.51 \times 0.867 + 0.49 \times 0.688 \approx 0.779$$

With a common mix of patients, treatment A comes out ahead by about 5
percentage points, the same direction as both subgroup comparisons. The
standardised rates answer a specific question: what success rate would each
treatment have if it were given to all 700 patients? That is the question a
doctor choosing a policy actually has.

Why these weights and not others? Any fixed pair of weights, used for both
treatments, gives a fair comparison, because a treatment that wins in every
subgroup must then win overall. The weights only decide which population
the answer describes. What you must never do is let each treatment choose its
own weights, which is what the combined row does.

## A second reversal, from admissions data

A university has two departments. The first is easy to get into and the
second is hard. The following table shows applications and admissions,
invented for this example but with the same shape as real cases that have
been studied.

| | Men: applied | Men: admitted | Women: applied | Women: admitted |
|---|---|---|---|---|
| Easy department | 400 | 240 | 100 | 65 |
| Hard department | 100 | 20 | 400 | 100 |
| Total | 500 | 260 | 500 | 165 |

**Step 1.** Compute the admission rates within each department.

In the easy department, men are admitted at $240/400 = 60\%$ and women at
$65/100 = 65\%$. In the hard department, men are admitted at $20/100 = 20\%$
and women at $100/400 = 25\%$. Women do better in both departments.

**Step 2.** Compute the overall rates.

Men are admitted at $260/500 = 52\%$ and women at $165/500 = 33\%$. Overall,
men do far better.

**Step 3.** Explain the reversal. Most men applied to the easy department,
and most women applied to the hard one. The overall rate for men is pulled
towards the easy department's high rates, and the overall rate for women
towards the hard department's low rates. Department cannot cause a person's sex, so it
is not a confounder here. It sits on the route from sex to admission, sex →
department → admission, the chain shape of the next section. The reversal is
still the same weighting arithmetic as for kidney stones.

**Step 4.** Standardise. Across both sexes, 500 people applied to each
department, so the common weights are $0.5$ and $0.5$. The standardised
rate for men is $0.5(0.60) + 0.5(0.20) = 40\%$. For women it is
$0.5(0.65) + 0.5(0.25) = 45\%$. On a common mix of applications, women are
admitted more often.

Comparing within departments, or standardising, measures the part of the
gap that does not run through department choice: whether each department
treats applicants fairly. The overall rates measure the total gap, most of
which runs through where people applied. Both are real, and they answer
different questions.

## Three shapes a third variable can take

Draw each variable as a word and each direct effect as an arrow. There are
three ways a third variable $Z$ can sit between a possible cause $T$ and an
outcome $Y$, and they call for different handling.

- **Fork, $T \leftarrow Z \rightarrow Y$.** $Z$ causes both. This is the
  confounder: temperature, fire size, and stone size in the examples so
  far. It creates an association between $T$ and $Y$ even if
  $T$ has no effect. Comparing within levels of $Z$ removes it.
- **Chain, $T \rightarrow Z \rightarrow Y$.** $T$ affects $Z$, which affects
  $Y$. Here $Z$ is a **mediator**, part of the route by which $T$ works, like
  department in the admissions example. A
  fertiliser raises crop yield by raising soil nitrogen. If you compare only
  plots with the same nitrogen level, the fertiliser appears to do nothing,
  because you have held fixed the very thing it changes. Do not adjust for a
  mediator when you want the total effect.
- **Collider, $T \rightarrow Z \leftarrow Y$.** $T$ and $Y$ both affect $Z$.
  Here the danger runs the other way. $T$ and $Y$ may be unrelated, but
  looking only at cases selected by $Z$ creates a relationship between them.

A college gives a place to any student who is either strong in academics or
strong in sport. In a town of 1000 students, 30 per cent are strong in
academics and, separately, 30 per cent are strong in sport, with no link
between the two. The counts are therefore 90 strong in both, 210 strong in
academics only, 210 strong in sport only, and 490 strong in neither.

In the whole town, among students strong in academics, $90/300 = 30\%$ are
strong in sport, and among the rest, $210/700 = 30\%$ are too. No
association.

The college admits everyone except the 490 strong in neither, so it has 510
students. Inside the college, among students strong in academics, $90/300 =
30\%$ are strong in sport. Among students not strong in academics, all 210
are strong in sport, because that is the only way they got in. Inside the
college, being weak at academics goes with being strong at sport, perfectly.
Someone who studies only this college will conclude that sport and
academics trade off against each other, when in the town they have nothing
to do with each other.

This is why "control for everything you measured" is bad advice. Adjusting
for a fork removes bias. Adjusting for a chain removes part of the effect
you wanted. Adjusting for a collider, or studying a group selected by one,
manufactures a relationship out of nothing.

## Try it yourself

A coaching centre claims its course improves board-exam pass rates. Its
records for 400 students are in the following table, split by whether the
student was already strong, scoring above 60 per cent, in class 11.

| | Coached: students | Coached: passed | Not coached: students | Not coached: passed |
|---|---|---|---|---|
| Weak in class 11 | 120 | 60 | 40 | 16 |
| Strong in class 11 | 80 | 72 | 160 | 136 |

1. Find the pass rate for coached and uncoached students in each row.
2. Find the overall pass rate for coached and uncoached students.
3. Find the standardised pass rate for each group, using the mix of all 400
   students as the common weights.
4. Name the confounder, and say which comparison the coaching centre should
   report.

Work it through before reading on.

**Answer.**

1. Weak students: coached $60/120 = 50\%$, uncoached $16/40 = 40\%$. Strong
   students: coached $72/80 = 90\%$, uncoached $136/160 = 85\%$. Coaching is
   ahead by 10 points among weak students and 5 points among strong ones.
2. Overall: coached $132/200 = 66\%$, uncoached $152/200 = 76\%$. Coaching
   looks 10 points worse.
3. Of all 400 students, $160$ are weak and $240$ are strong, so the weights
   are $0.4$ and $0.6$. Coached: $0.4(0.50) + 0.6(0.90) = 74\%$. Uncoached:
   $0.4(0.40) + 0.6(0.85) = 67\%$. Coaching is ahead by 7 points.
4. Class 11 strength is the confounder. Weak students were more likely to
   enrol in coaching, and weak students are less likely to pass whatever
   they do. The centre should report the within-row or the standardised
   comparison. Even then, the comparison is only as good as the list of
   confounders: if students who chose coaching were also more motivated, the
   7 points mix the course's effect with motivation.

## How well a coin flip balances the groups

The core tier said randomisation makes the groups alike "on average". It
helps to see how quickly the average becomes the typical case. Suppose half
of a pool of people carry some trait, such as a gene nobody has measured, and
you split the pool into two equal groups by random draw. The following table
gives the chance that the share of carriers in the two groups differs by
10 percentage points or more, computed exactly from the counting rules of
[Probability as measure](/book/05-probability-as-measure).

| People in each group | Chance of a gap of 10 points or more |
|---|---|
| 10 | 0.66 |
| 20 | 0.75 |
| 100 | 0.20 |
| 500 | 0.002 |

With 10 per group, the only possible gaps are 0, 20, 40 points and so on,
and a gap of at least 20 points happens about two times in three. Small
randomised trials can be badly unbalanced by chance, and the statistical
test in the analysis is what accounts for that. With 500 per group, a gap
that large happens about twice in a thousand trials. The balance holds for
every trait at once, measured or not, because the coin never looked at any
of them.

Two confusions sit here. **Random sampling** decides who is in the study,
and it lets you generalise to the population sampled from. **Random
assignment** decides who gets the treatment, and it is what lets you read a
difference as an effect. A survey of a random sample of 10,000 adults,
comparing coffee drinkers with non-drinkers, has the first and not the
second, so it can estimate how coffee drinkers differ but not what coffee
does. And a larger observational study does not become more causal: it
estimates the confounded difference more precisely.

## The 1954 polio vaccine trial

In 1954 the United States tested Jonas Salk's polio vaccine on schoolchildren
in two designs at once, and the comparison between the designs is a lesson in
itself. Paul Meier's account gives the figures in the following table, as
cases of paralytic polio per 100,000 children.

| Design | Group | Children | Rate per 100,000 |
|---|---|---|---|
| Randomised, placebo-controlled | Vaccinated | 200,745 | 16 |
| | Placebo | 201,229 | 57 |
| | Not inoculated (mostly refusals) | 338,778 | 36 |
| Observed control | Grade 2, vaccinated | 221,998 | 17 |
| | Grades 1 and 3, not offered | 725,173 | 46 |
| | Grade 2, not inoculated | 123,605 | 35 |

In the randomised areas, children whose parents consented were assigned to
vaccine or to an identical-looking salt-water injection by a random code,
and neither the families nor the diagnosing doctors knew which. The
vaccinated rate is less than a third of the placebo rate.

The refusal row is the most instructive. Children whose parents refused
had a rate of 36, well below the placebo group's 57, although neither group
was vaccinated. Consent was a confounder. Families who consented tended to
have higher incomes and more hygienic homes, and children in such homes were
less often exposed to the virus as infants, which made them more
susceptible to paralytic polio later.

The observed-control design compared vaccinated second-graders with first-
and third-graders, who were not offered the vaccine. That control group
contained children of consenting and refusing families alike, so its rate
was diluted by the refusers' lower risk, and it came out at 46 against the
placebo group's 57. The vaccine still looked effective, but the design
understated its effect, and it had a second weakness: families and doctors
knew who was vaccinated, which can affect how a borderline case gets
diagnosed. Only the randomised, blinded comparison is free of both problems.

Observational studies of hormone replacement therapy after menopause found
less heart disease among users. The randomised Women's Health Initiative
reported in 2002 that the therapy did not protect the heart. The women who
chose it were healthier in ways the studies could not fully measure.

## Further reading

- Meier,
  [The biggest public health experiment ever](https://webpages.math.luc.edu/~mgb/courses/s203/MeierPolio.htm).
  The 1954 polio trial told by a statistician who worked on its analysis,
  with the full table and the reasoning behind each design.
- Çetinkaya-Rundel and Hardin,
  [*Introduction to Modern Statistics*](https://openintro-ims.netlify.app/),
  chapter 2. Observational studies, experiments, blinding, and blocking at
  school level, with exercises.
- Hernán and Robins,
  [*Causal Inference: What If*](https://miguelhernan.org/whatifbook),
  chapters 1 to 3. The free textbook the undergraduate tier builds on, whose
  first chapters need no more than the arithmetic on this page.
