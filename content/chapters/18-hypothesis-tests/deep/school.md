---
tier: school
minutes: 16
sources:
  - title: "MIT OCW 18.05, Reading 17b: Null hypothesis significance testing I"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class17-prep-b_pdf/"
  - title: "Introduction to Modern Statistics (OpenIntro), chapter 14: Decision errors"
    url: "https://openintro-ims.netlify.app/foundations-errors"
  - title: "Introduction to Modern Statistics (OpenIntro), chapter 16: Inference for a single proportion"
    url: "https://openintro-ims.netlify.app/inference-one-prop"
  - title: "American Statistical Association (2016), Statement on statistical significance and p-values"
    url: "https://www.amstat.org/asa/files/pdfs/p-valuestatement.pdf"
  - title: "Stark, SticiGui, chapter on hypothesis testing"
    url: "https://www.stat.berkeley.edu/~stark/SticiGui/Text/testing.htm"
---

The core tier ran one $z$ test on a sample mean and one on a difference of
means. This page explains why the test statistic has the shape it has, runs a
second kind of test, on a proportion, with data from a delivery company,
puts numbers on the error the core tier only named, and gives you a problem
to try before reading its answer. It ends with the ways a $p$-value gets
misread in newspapers and reports, each with a calculation that shows the
mistake.

## Why divide by the standard error

The core example asked whether 36 students averaging $72.5$, against a usual
$68$, was surprising. The gap is $4.5$ marks. Whether $4.5$ marks is a lot
depends entirely on how much the average of a group wobbles by chance, and
that depends on how many students are in the group. The following table
keeps the gap and the spread ($\sigma = 12$) fixed and changes only $n$:

| Students $n$ | Standard error $12/\sqrt n$ | $z = 4.5/\text{SE}$ | One-tailed $p$-value |
|---|---|---|---|
| 4 | 6.0 | 0.75 | 0.23 |
| 36 | 2.0 | 2.25 | 0.012 |
| 400 | 0.6 | 7.5 | about $3 \times 10^{-14}$ |

With four students, a gap of $4.5$ marks happens by luck almost a quarter of
the time. With four hundred, it essentially never does. Dividing by the
standard error measures the gap in units of chance wobble, and that is the
only scale on which "surprising" means anything.

**Why $\sqrt n$ and not $n$.** Each score varies about its mean with variance
$\sigma^2$. The variance of a sum of $n$ independent scores is $n\sigma^2$,
because variances of independent quantities add. Dividing the sum by $n$ to
get the average divides the variance by $n^2$, which leaves $\sigma^2/n$. The
standard deviation is the square root, $\sigma/\sqrt n$. Averaging 36 scores
cancels noise, but only by a factor of 6, not 36. To halve the standard error
you need four times as many students.

**Why variances add in the two-sample test.** In the core tier's comparison of
two classes, the standard error was
$\sqrt{144/36 + 121/36} \approx 2.71$. It is tempting to add the two standard
errors instead, $12/6 + 11/6 \approx 3.83$, or even to subtract them. Neither
is right. A difference of two independent noisy averages is noisier than
either one, and the noise combines through the variances, the same rule as
above. Adding standard errors overstates the noise, which would make real
differences look like chance.

**Where 1.645 and 1.96 come from.** They are the points of the standard normal
curve that cut off the chosen error rate. $P(Z > 1.645) = 0.05$, which gives
the one-tailed 5% test, and $P(Z > 1.96) = 0.025$ in each tail, which gives
the two-tailed one. Standardising turns every test of this kind into one
question about one curve.

## A test for a proportion, from claim to conclusion

A courier company advertises that $90\%$ of its parcels arrive on time. A
consumer group tracks $n = 200$ parcels and finds $170$ on time, which is
$85\%$. Is that evidence the true rate is below $90\%$, or could a
fair company have a sample like this?

**Step 1. Hypotheses.** $H_0: p = 0.90$ and $H_1: p < 0.90$. The test is
one-tailed because the group's worry, stated before the data came in, is that
the company does worse than it claims.

**Step 2. The standard error under $H_0$.** A sample proportion $\hat p$ from
$n$ trials has standard deviation $\sqrt{p(1-p)/n}$. Use $p_0 = 0.90$, the
value $H_0$ claims, and not the observed $0.85$, because the whole calculation
takes place in the world where $H_0$ is true:

$$\text{SE} = \sqrt{\frac{0.90 \times 0.10}{200}} = \sqrt{0.00045} \approx 0.0212$$

**Step 3. The test statistic.**

$$z = \frac{\hat p - p_0}{\text{SE}} = \frac{0.85 - 0.90}{0.0212} \approx -2.36$$

**Step 4. The $p$-value.** For a lower-tailed test,
$p = P(Z \le -2.36) \approx 0.009$.

**Step 5. Decide and say what it means.** At $\alpha = 0.05$, and even at
$\alpha = 0.01$, the normal calculation rejects $H_0$. If the company really
delivered $90\%$ on time, a sample of 200 with 170 or fewer on time would turn
up less than $1\%$ of the time.

**Step 6. Check the approximation.** The normal curve stands in for the
binomial distribution here. The usual check is that $np_0 = 180$ and
$n(1-p_0) = 20$ both exceed 10, and they do. The exact binomial probability
of 170 or fewer on time when $p = 0.9$ is about $0.016$. The normal curve
understated it, because a binomial distribution with $p$ near 1 is lopsided.
The conclusion at $5\%$ stands. At $1\%$ it does not, since $0.016 > 0.01$.
When a normal approximation and the exact answer fall on opposite sides of
your cutoff, trust the exact one and report it.

## What a Type II error costs, in numbers

The core tier named the Type II error, failing to detect a method that works,
without saying how likely it is. Go back to the tutor's 36 students with
$\sigma = 12$ and $\alpha = 0.05$, one-tailed. The test rejects when
$z > 1.645$, which is the same as

$$\bar x > 68 + 1.645 \times 2 = 71.29$$

Suppose the method really raises the average to $72$. The sample mean then
wobbles around $72$ with standard error $2$, and the chance it clears $71.29$
is

$$P\left(Z > \frac{71.29 - 72}{2}\right) = P(Z > -0.355) \approx 0.64$$

This chance of catching a real effect is called the **power** of the test.
Here it is $64\%$, so the Type II error probability is $\beta \approx 36\%$.
More than a third of studies like this one would miss a real 4-mark gain.

If the method raises the average by only 2 marks, to $70$, the power falls to
$P(Z > 0.645) \approx 0.26$. Three studies in four would miss the effect.

Two choices move the power: the level you set and the sample size you
collect.

- **A stricter $\alpha$ lowers power.** At $\alpha = 0.01$ the cutoff rises to
  $68 + 2.326 \times 2 \approx 72.65$, and the power against a true mean of
  $72$ drops from $0.64$ to about $0.37$.
- **A larger sample raises power.** With 144 students the standard error is
  1, the $5\%$ cutoff is $69.645$, and the power against a true mean of $70$
  rises from $0.26$ to about $0.64$.

So a study that finds nothing may have been too small to find
anything, and a well-planned study decides $n$ in advance by asking how large
an effect it needs to catch, and with what power.

## Try it yourself

Work this before reading the answer below it.

A juice company states that its bottles hold a mean of $500$ ml, and its
filling machine has a known standard deviation of $4$ ml. An inspector
measures 25 bottles and finds a mean of $498.2$ ml.

1. Test at the $5\%$ level whether the mean differs from $500$ ml, in either
   direction.
2. Repeat the test at the $1\%$ level.
3. The inspector says she only cares about under-filling. Redo both tests
   one-tailed. Does anything change?

**Answer.** Here is the working for each part.

1. $\text{SE} = 4/\sqrt{25} = 0.8$ and $z = (498.2 - 500)/0.8 = -2.25$. For a
   two-tailed test the critical values are $\pm 1.96$, and $|{-2.25}| > 1.96$,
   so reject $H_0$. The two-tailed $p$-value is
   $2 \times P(Z \le -2.25) \approx 2 \times 0.0122 = 0.0244$.
2. At $1\%$ the two-tailed critical values are $\pm 2.576$. Since
   $2.25 < 2.576$, do not reject. The same data can be significant at one level
   and not at another. That is why the level is fixed before the data are
   seen.
3. One-tailed, the $p$-value halves to $0.0122$. At $5\%$ the critical value is
   $-1.645$, so the test rejects, as before. At $1\%$ it is $-2.326$, and
   $-2.25$ does not reach it, so the test still does not reject. The
   one-tailed test is only legitimate if under-filling was the stated worry
   before the bottles were measured. Choosing it afterwards, because the data
   pointed that way, is the mistake the last section of this page puts a
   number on.

## Reading a p-value in the wild

**"$p < 0.05$" does not mean "95% sure".** Picture a field that tests 1,000
ideas in a year, of which 100 are real effects. Every test uses
$\alpha = 0.05$ and has power $0.8$. The real effects produce about
$0.8 \times 100 = 80$ significant results. The 900 dead ends produce about
$0.05 \times 900 = 45$ significant results by chance. Of the 125 significant
results, 45 are false alarms, which is $36\%$. The $p$-value controls how often
a true null is rejected, and says nothing directly about how often a
rejected null was true. That second number needs the share of real effects,
which is a prior, and the chapter on [the Bayesian account](/book/17-the-bayesian-account)
is where that calculation lives.

**Significant is not the same as important.** A national study of 10,000
students finds a method raises scores by $0.3$ marks, with $\sigma = 12$. The
standard error is $12/\sqrt{10000} = 0.12$, so $z = 2.5$ and the two-tailed
$p$-value is about $0.012$. The effect is real and too small for any teacher
to notice. Always ask for the size of the effect, not only its $p$-value.

**Not significant is not the same as no effect.** In the power section, a real
2-mark gain went undetected in three studies out of four. A $p$-value of
$0.3$ from a small study is a statement about the study's weakness as much as
about the method.

**$0.049$ and $0.051$ are the same evidence.** The $5\%$ line is a convention
for making a yes-or-no decision. Two studies with $p = 0.049$ and $p = 0.051$
found almost identical results, and describing one as a discovery and the
other as a failure misreports both.

**Choosing the tail after seeing the data doubles the error rate.** Suppose a
researcher always runs a one-tailed $5\%$ test in whichever direction the data
happen to lean. That researcher rejects whenever $|z| > 1.645$, and under
$H_0$ this happens with probability $2 \times 0.05 = 0.10$. The stated error
rate is $5\%$, and the real one is $10\%$.

**The $p$-value cannot be the probability that $H_0$ is true.** It is computed
by assuming $H_0$ is true from the first line of the calculation. A number
calculated inside that assumption cannot measure how likely the assumption is.

## Further reading

- [MIT OCW 18.05, Reading 17b](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class17-prep-b_pdf/).
  The frequentist setting of a test, with the rejection region, significance
  level, and power for binomial and normal data.
- [Introduction to Modern Statistics, chapter 14](https://openintro-ims.netlify.app/foundations-errors).
  A free textbook chapter on the two kinds of error, one- and two-sided
  tests, and power, including why switching tails after seeing data is
  unsafe.
- [Introduction to Modern Statistics, chapter 16](https://openintro-ims.netlify.app/inference-one-prop).
  Tests and intervals for a single proportion, with the conditions for the
  normal approximation.
- [ASA statement on p-values](https://www.amstat.org/asa/files/pdfs/p-valuestatement.pdf).
  Six short principles from the American Statistical Association on what a
  $p$-value does and does not tell you.
- [Stark, SticiGui: hypothesis testing](https://www.stat.berkeley.edu/~stark/SticiGui/Text/testing.htm).
  An online chapter that builds tests from the null distribution up, with
  interactive examples and a careful treatment of the errors.
