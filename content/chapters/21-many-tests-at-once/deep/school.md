---
tier: school
minutes: 13
sources:
  - title: "NCERT Mathematics Part II, class 12, chapter 13 (Probability)"
    url: "https://ncert.nic.in/textbook/pdf/lemh207.pdf"
  - title: "OpenIntro Statistics, section 7.5 (Comparing many means with ANOVA, multiple comparisons)"
    url: "https://www.openintro.org/book/os/"
  - title: "Penn State STAT 502 Analysis of Variance and Design of Experiments, course notes"
    url: "https://online.stat.psu.edu/stat502/"
  - title: "Gelman and Loken, The garden of forking paths"
    url: "http://www.stat.columbia.edu/~gelman/research/unpublished/p_hacking.pdf"
  - title: "Gross and Vitells, Trial factors for the look elsewhere effect in high energy physics"
    url: "https://arxiv.org/abs/1005.1891"
---

The core tier gave you one formula for the danger, $1-(1-\alpha)^m$, and one
formula for the fix, $\alpha/m$. This page explains why each has the shape it
has, so that you could rebuild both from the probability rules you already
know. It then works two more examples, one with a list of real-looking
p-values and one that asks a different question: of the results you call
discoveries, how many are false? It ends with a short exercise, answered in
full, and with the places in real science where this arithmetic decides what
gets announced.

## Why the chance of a false alarm climbs so fast

Start with the step the core tier took quickly. You want the chance that at
least one of $m$ tests raises a false alarm, when every null hypothesis is
true. "At least one" is awkward to count directly, because it covers exactly
one, exactly two, and so on up to $m$. Its opposite is simple: no false alarm
at all. So you use the complement rule, $P(A) = 1 - P(\text{not } A)$, which
you met in class 11.

A single test at level $\alpha = 0.05$ stays quiet with probability $0.95$. If
the tests are independent, the multiplication rule says all $m$ stay quiet
with probability $0.95 \times 0.95 \times \dots \times 0.95 = 0.95^m$. The
chance of at least one false alarm is what is left:

$$P(\text{at least one false alarm}) = 1 - 0.95^m$$

The following table shows how quickly that number grows.

| Number of tests $m$ | 1 | 2 | 5 | 10 | 14 | 20 | 50 | 100 |
|---|---|---|---|---|---|---|---|---|
| $1 - 0.95^m$ | 0.050 | 0.098 | 0.226 | 0.401 | 0.512 | 0.642 | 0.923 | 0.994 |

By fourteen tests a false alarm is more likely than not. By a hundred it is
close to certain.

**Why not $20 \times 5\% = 100\%$?** Adding the five-per-cent chances counts
some outcomes more than once. Take $m = 2$. Adding gives $0.05 + 0.05 = 0.10$.
The true answer is $1 - 0.95^2 = 0.0975$. The gap, $0.0025$, is the chance
that both tests raise a false alarm together, $0.05 \times 0.05$, which the
sum counted twice. With twenty tests the double counting piles up, and the sum
reaches an impossible 100%. The sum is always too big, never too small. Keep
that fact in mind, because the next section uses it.

**The number of false alarms has a distribution you know.** With $m = 20$
independent tests, each raising a false alarm with probability $0.05$, the
count of false alarms is binomial with $n = 20$ and $p = 0.05$, from your
class 12 probability chapter. Its mean is $np = 1$. The probabilities are:

$$P(0) = 0.95^{20} = 0.358, \qquad P(1) = 20(0.05)(0.95)^{19} = 0.377, \qquad P(2 \text{ or more}) = 0.264$$

So "about one false alarm on average" and "a 64% chance of at least one" are
two descriptions of the same binomial distribution. The first is its mean.
The second is $1 - P(0)$. More than a quarter of the time, a search of twenty
true nulls produces two or more "significant" results.

## Why dividing by the number of tests is safe

The addition theorem of probability says

$$P(A \text{ or } B) = P(A) + P(B) - P(A \text{ and } B)$$

The last term is never negative, so $P(A \text{ or } B) \le P(A) + P(B)$ for
any two events, whether or not they are independent. Applying the same step
again and again extends this to $m$ events: the chance that at least one
happens is at most the sum of their chances. This is the "sum is always too
big" fact from the previous section, turned into a guarantee.

Run every test at the stricter level $\alpha/m$. Each true null raises a
false alarm with probability at most $\alpha/m$. The chance of at least one
false alarm is at most the sum,

$$\underbrace{\frac{\alpha}{m} + \frac{\alpha}{m} + \dots + \frac{\alpha}{m}}_{m \text{ terms}} = \alpha$$

That is the whole proof of the Bonferroni fix. Notice what it did not use. It
never multiplied probabilities, so it never needed the tests to be
independent. If the twenty snack tests used the same students, so their
results moved together, the $1 - 0.95^{20}$ formula would be wrong, but the
Bonferroni guarantee would still hold.

**How much does the fix give away?** When the tests are independent, you can
compute the exact chance. With $m = 20$ and a per-test level of
$0.05/20 = 0.0025$:

$$1 - (1 - 0.0025)^{20} = 1 - 0.9975^{20} = 0.0488$$

So Bonferroni aims at 5% and lands at 4.88%. The loss is small. A slightly
looser per-test level, $1 - 0.95^{1/20} = 0.00256$, would hit 5% exactly for
independent tests. The undergraduate tier names that version and shows where
it breaks.

**A common confusion.** Some students think Bonferroni divides the p-value by
$m$. It does the opposite job: it divides the threshold by $m$, or,
equivalently, multiplies each p-value by $m$ and compares the result with
$\alpha$. A p-value of $0.004$ from a batch of 8 tests becomes $8 \times 0.004
= 0.032$, which is below $0.05$, so it survives.

## A second example: eight activities and sleep

A student council surveys the school and tests whether each of eight
after-school activities is linked to more hours of sleep. Each test is at the
5% level. The eight p-values, sorted from smallest to largest, are:

$$0.004, \quad 0.011, \quad 0.020, \quad 0.041, \quad 0.13, \quad 0.27, \quad 0.48, \quad 0.77$$

**Step 1: no correction.** Four p-values fall below $0.05$: yoga, chess,
music, and athletics, say. A report written this way lists four findings.

**Step 2: how surprising is that if nothing is real?** With all eight nulls
true and the tests independent, the chance of at least one false alarm is
$1 - 0.95^8 = 1 - 0.663 = 0.337$. The expected number of false alarms is
$8 \times 0.05 = 0.4$. Four is more than you would expect from luck alone, so
something may well be going on. The question is which results you can trust
one at a time.

**Step 3: Bonferroni.** The corrected threshold is $0.05/8 = 0.00625$. Only
the first p-value, $0.004$, falls below it. Under the corrected rule the
council reports one activity, not four.

**Step 4: read the result.** The other three are not proven false. They are
not strong enough, on their own, to survive a search of eight. A sensible
council reports the one survivor as a finding and the other three as leads
worth testing again with fresh students.

## A third example: what fraction of discoveries are false?

Bonferroni guards against even one false alarm. Scientists who run thousands
of tests often ask a different question, and a tree diagram of the kind you
drew for Bayes' theorem answers it.

Suppose a laboratory tests 1000 chemicals for an effect on a bacterium. In
truth, 900 do nothing and 100 work. Each test is at the 5% level. Suppose also
that when a chemical truly works, the test detects it 80% of the time.

**Step 1: the false alarms.** Of the 900 chemicals that do nothing,
$900 \times 0.05 = 45$ are expected to come back significant.

**Step 2: the true finds.** Of the 100 that work, $100 \times 0.80 = 80$ are
expected to come back significant.

**Step 3: the fraction.** The laboratory expects $45 + 80 = 125$
"discoveries", and 45 of them are false:

$$\frac{45}{125} = 0.36$$

More than a third of the announced discoveries are false, even though every
single test kept its own 5% promise.

**Step 4: what Bonferroni does here.** With $\alpha/m = 0.05/1000 = 0.00005$,
the expected number of false alarms falls to $900 \times 0.00005 = 0.045$,
almost none. But the bar is so high that a working chemical is detected far
less often. A power calculation of the kind in
[hypothesis tests](/book/18-hypothesis-tests) puts the detection rate near
10% for two-sided tests of effects this size (8% for one-sided tests), so
only about 10 of the 100 working chemicals are found. You trade a third of your discoveries being
false for missing nine in ten of the real ones.

This is why the undergraduate tier introduces a second target, the **false
discovery rate**: the expected fraction of your discoveries that are false.
It sits between the two extremes. It does not insist on zero false alarms,
and it does not let a third of the list be wrong.

**A common confusion.** A p-value of $0.03$ does not mean "a 3% chance this
finding is false". The p-value is computed assuming the null is true. The
fraction of false findings depends also on how many real effects there were
to find, which is what the tree diagram brought in. With 900 of 1000 nulls
true, 36% of the significant results were false, not 5%.

## Try it yourself

A cricket academy tries twelve training drills and tests each one, at the 5%
level, for a link to batting average. Suppose none of the drills works.

1. What is the chance that at least one test comes back significant, if the
   tests are independent?
2. What per-test threshold does Bonferroni use?
3. The four smallest p-values are $0.001$, $0.006$, $0.03$, and $0.2$. Which
   drills survive the Bonferroni threshold?
4. A larger academy runs 200 such tests, all on drills that do nothing. About
   how many significant results should it expect?

Work them out before reading on.

**Answers.**

1. $1 - 0.95^{12} = 1 - 0.540 = 0.460$, about a 46% chance.
2. $0.05/12 = 0.00417$.
3. Only the drill with $p = 0.001$ survives, because $0.006 > 0.00417$.
4. $200 \times 0.05 = 10$ significant results, every one of them a false
   alarm.

If your answer to part 1 was $12 \times 0.05 = 0.60$, look again at the
section on why adding overcounts.

## Where this shows up in real science

**Genetics.** A genome-wide association study tests around a million
positions along the genome for a link to a disease. The field's standard
threshold for calling a result significant is $p < 5 \times 10^{-8}$. That
number is the Bonferroni threshold $0.05/1{,}000{,}000$: a 5% error budget
shared across about a million effectively independent tests.

**Physics.** Particle physicists announce a discovery only at "five sigma",
a p-value of about $2.9 \times 10^{-7}$. One reason is what they call the
look-elsewhere effect. A search scans many possible masses for a new
particle, and a bump at some mass is far more likely than a bump at one
chosen mass. The 2012 Higgs boson announcement reported both the local
significance at one mass and a global one corrected for looking elsewhere.

**Medicine.** A drug trial must name its main outcome before the trial
starts. A trial that measures twenty outcomes and reports whichever one
improved would be running the canteen experiment on patients. Naming the
outcome in advance fixes $m$ at one.

**Research practice.** Gelman and Loken call the quieter version of this the
garden of forking paths. A researcher who never runs twenty tests on purpose
still makes many choices, such as which students to exclude or which
subgroup to report, and each choice is another chance for luck to look like a
finding.

## Further reading

- [NCERT Mathematics Part II, class 12, chapter 13](https://ncert.nic.in/textbook/pdf/lemh207.pdf).
  The multiplication rule, the complement rule, Bayes' theorem, and the
  binomial distribution that this page leans on.
- [OpenIntro Statistics](https://www.openintro.org/book/os/), section 7.5.
  Uses the Bonferroni correction for the pairwise comparisons that follow an
  analysis of variance, with worked data.
- [Penn State STAT 502, Analysis of Variance and Design of Experiments](https://online.stat.psu.edu/stat502/).
  Free course notes whose early lessons cover the one-way $F$ test and the
  pairwise comparisons that follow it, including Tukey's procedure.
- [Gelman and Loken, The garden of forking paths](http://www.stat.columbia.edu/~gelman/research/unpublished/p_hacking.pdf).
  A readable essay on how honest researchers end up testing many hypotheses
  without meaning to.
- [Gross and Vitells, Trial factors for the look elsewhere effect in high energy physics](https://arxiv.org/abs/1005.1891).
  How physicists correct a p-value for having searched many masses. The
  opening pages are readable without the later mathematics.
