---
tier: school
minutes: 12
sources:
  - title: "MIT 18.05 Introduction to Probability and Statistics, reading 17b: null hypothesis significance testing"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class17-prep-b_pdf/"
  - title: "MIT 18.05 Introduction to Probability and Statistics, reading 18: null hypothesis significance testing II"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class18-prep_pdf/"
  - title: "OpenIntro Statistics, chapter 5 (foundations for inference) and section 7.4 (power)"
    url: "https://www.openintro.org/book/os/"
  - title: "Penn State STAT 415 Introduction to Mathematical Statistics, lesson 10: power functions and sample size"
    url: "https://online.stat.psu.edu/stat415/Lesson10.html"
---

## Spending a false-alarm budget wisely

The core of this chapter compared two rules with the same false-alarm rate
and found that one caught a real effect more often. This section shows why
the likelihood ratio is the right way to choose a rule, using an example small
enough to check by hand.

A factory microphone listens to a motor and sorts each sound into one of five
types. Records from past years give the chance of each sound for a healthy
motor and for a motor with a worn bearing.

| Sound | Healthy motor | Worn bearing | Ratio (worn ÷ healthy) |
|---|---|---|---|
| Hum | 0.60 | 0.10 | 0.17 |
| Click | 0.20 | 0.15 | 0.75 |
| Rattle | 0.10 | 0.50 | 5.00 |
| Whine | 0.05 | 0.20 | 4.00 |
| Squeal | 0.05 | 0.05 | 1.00 |

The null hypothesis is "the motor is healthy". The engineers accept a false
alarm, stopping a healthy motor, at most 10% of the time. A rule is a list of
sounds that trigger a stop. The false-alarm rate of a rule is the total of the
"healthy" column over the sounds on the list. Its power is the total of the
"worn" column over the same sounds.

Think of the 10% as money. Every sound you put on the list costs its
healthy-motor probability and buys its worn-bearing probability. You want the
most power for your money, so you buy the sounds with the best exchange rate
first. That exchange rate is the ratio in the last column, the likelihood
ratio.

**Rule A: stop on the rarest sounds.** A tempting idea is to stop the motor
whenever it makes a sound a healthy motor rarely makes. Whine and squeal are
the two rarest healthy sounds, at 0.05 each.

- False-alarm rate: $0.05 + 0.05 = 0.10$.
- Power: $0.20 + 0.05 = 0.25$.

**Rule B: stop on the best ratio.** Rattle has the highest ratio, 5.00, and it
costs exactly 0.10.

- False-alarm rate: $0.10$.
- Power: $0.50$.

Both rules spend the whole 10% budget. Rule B catches a worn bearing half the
time, and rule A catches it a quarter of the time. Rule A wasted part of its
budget on squeal, which is rare for a healthy motor but no more common for a
worn one. A sound being surprising under the null story is not enough. It has
to be more probable under the rival story, and the ratio measures exactly
that.

If the budget were 15%, you would buy rattle and then whine, the next best
ratio, for a rate of $0.10 + 0.05 = 0.15$ and power $0.50 + 0.20 = 0.70$. No
other list costing 15% or less does better, and you can check that by trying
every list. The undergraduate tier proves that a list bought in order of
ratio beats every other list that costs no more than it does. That result is
the Neyman-Pearson lemma.

Budgets need care, because a sound cannot be split. With a 35% budget,
buying by ratio gives rattle, whine, and squeal, which cost 0.20 and have
power 0.75. The next sound in ratio order is click, and it would take the cost
to 0.40, over budget. Yet click, rattle, and whine together cost exactly 0.35
and have power 0.85. The ratio list is still the best of all lists costing
0.20 or less. It is not the best use of the full 35%, because it leaves 15
points of the budget unspent. The undergraduate and postgraduate tiers fix
this by allowing a rule to stop the motor on the boundary sound only some of
the time, which lets the rule spend its budget exactly.

## Power changes with the size of the effect

A test does not have one power. It has a power for every possible true value.
Here is the fertiliser trial from the core tier again, with
$\sigma/\sqrt n = 2$ kilograms and a 5% false-alarm rate. The one-sided rule
rejects when $\bar x > 103.29$. The two-sided rule rejects when
$\bar x > 103.92$ or $\bar x < 96.08$. The table gives each rule's chance of
rejecting at several true mean yields.

| True mean yield (kg) | 98 | 100 | 102 | 104 | 106 | 108 |
|---|---|---|---|---|---|---|
| One-sided power | 0.004 | 0.05 | 0.26 | 0.64 | 0.91 | 0.99 |
| Two-sided power | 0.17 | 0.05 | 0.17 | 0.52 | 0.85 | 0.98 |

Each entry comes from the same calculation as the core example. For a true
mean of 102, the one-sided cutoff sits $(103.29 - 102)/2 = 0.645$ standard
errors above the true mean, and $P(Z > 0.645) \approx 0.26$.

Three things stand out in the table:

- At the null value of 100, both rules reject 5% of the time. That is what
  "the same false-alarm rate" means.
- For every true mean above 100, the one-sided rule has the higher power. The
  gap is largest for middle-sized effects and shrinks for very large ones,
  where both rules almost always reject.
- At 98, below the null value, the one-sided rule almost never rejects. It
  pays for its extra power by being blind in the direction it gave up. If
  chemistry did allow a drop, the one-sided rule would be the wrong choice.

```demo
{ "id": "power-and-p", "caption": "Move the effect size slider and watch the power change while the false-alarm rate stays fixed." }
```

## How many plots does the one-sided test save?

In practice, researchers use power to plan a study before it runs. The usual
target is a power of 80%: a real effect of the size you care about should be
caught four times in five.

The fertiliser company cares about a real increase of 4 kilograms, with
$\sigma = 10$ kilograms. For a one-sided test at 5%, the power reaches 80%
when the cutoff sits 0.842 standard errors below the true mean, since
$P(Z > -0.842) = 0.80$. The cutoff also sits 1.645 standard errors above the
null mean. So the distance from the null mean to the true mean, 4 kilograms,
must equal $1.645 + 0.842 = 2.487$ standard errors:

$$2.487 \times \frac{10}{\sqrt n} = 4 \quad\Longrightarrow\quad \sqrt n = \frac{2.487 \times 10}{4} = 6.22 \quad\Longrightarrow\quad n = 38.7$$

Round up to $n = 39$ plots. A check at $n = 39$ gives a power of 0.803.

For the two-sided test, replace 1.645 by 1.96:

$$\sqrt n = \frac{(1.96 + 0.842) \times 10}{4} = 7.005 \quad\Longrightarrow\quad n = 49.1$$

Rounding up to a whole plot gives $n = 50$, with a power of 0.807. At $n = 49$
the power is 0.7996, a hair short of the target.

The two-sided test needs 11 more plots, about 28% more land, to reach the same
power. When the direction of an effect is settled by science before the data
arrive, the one-sided test is not a trick. It is the cheaper experiment.

The same calculation plans clinical trials. A drug company proposing a trial
to a regulator states the smallest effect worth detecting, the false-alarm
rate, and the power it wants, and the sample size follows from them. Too few
patients and a working drug may be missed. Too many and patients receive a
treatment for no reason. Getting the power calculation right is an ethical
matter as well as a statistical one.

## Try it yourself

A teacher suspects that a student who scored well on a short quiz was
guessing. The quiz has 8 questions, each with 4 options. If the student
guesses, the number correct, $X$, is binomial with $n = 8$ and $p = 0.25$. If
the student knows the material, suppose each answer is right with chance
$0.7$. The teacher tests "the student is guessing" at a false-alarm rate of at
most 5%.

1. Why should the rule have the form "conclude the student knows the material
   when $X$ is at least some number $c$"?
2. Find $c$ and the actual false-alarm rate.
3. Find the power when $p = 0.7$.

Work it out before you read on. These binomial tail chances will help.

| $c$ | 4 | 5 | 6 |
|---|---|---|---|
| $P(X \ge c)$ when $p = 0.25$ | 0.114 | 0.027 | 0.004 |
| $P(X \ge c)$ when $p = 0.7$ | 0.942 | 0.806 | 0.552 |

**Answers.**

1. The likelihood ratio for $x$ correct answers is
   $$\frac{\binom{8}{x}(0.7)^x(0.3)^{8-x}}{\binom{8}{x}(0.25)^x(0.75)^{8-x}} = 2.8^x \times 0.4^{8-x}$$
   Each extra correct answer multiplies this ratio by $2.8 / 0.4 = 7$. So the
   ratio grows with $x$, and buying outcomes in order of ratio means buying
   the highest scores first.
2. $c = 4$ costs 0.114, which is over budget. $c = 5$ costs 0.027, which fits.
   So the rule is "at least 5 correct", with a false-alarm rate of about 2.7%.
   With whole-number scores you cannot land on exactly 5%.
3. The power is $P(X \ge 5 \mid p = 0.7) \approx 0.81$. A student who knows the
   material is recognised about 81 times in 100.

## Mix-ups worth untangling

These confusions go beyond the core tier's list, and each has cost real
studies.

**The significance level is not the chance the null hypothesis is true.** A
5% false-alarm rate means that if the motor is healthy, the rule stops it 5%
of the time. It does not mean that after a stop there is a 5% chance the motor
is healthy. That second number depends on how common worn bearings are in the
first place, which the test never uses. The chapter on
[conditioning and Bayes](/book/06-conditioning-and-bayes) shows how to compute
it.

**Failing to reject is not evidence of no effect when the power is low.** A
trial with 30% power against a real benefit misses that benefit 70% of the
time. A result of "no significant difference" from such a trial says almost
nothing. Always ask what the power was against an effect that matters.

**Power belongs to a rule and a true value, not to a result.** Power is a
property of the test before the data arrive. Once you have rejected or not,
the data have spoken, and plugging your observed effect back into a power
formula only restates the $p$-value in other words.

**The rarest outcome is not automatically the most convincing one.** Rule A in
the motor example chose sounds that were rare for a healthy motor and lost
half its power. Evidence against a story always means evidence for some other
story, and the likelihood ratio keeps both stories in view.

## Further reading

- [MIT 18.05, reading 17b](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class17-prep-b_pdf/)
  sets up rejection regions, significance, and power with small tables of
  outcomes, much like the motor example here.
- [MIT 18.05, reading 18](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class18-prep_pdf/)
  carries the same ideas into one-sided and two-sided tests of a mean, with
  pictures of the power as the area under the alternative curve.
- [OpenIntro Statistics](https://www.openintro.org/book/os/), free to
  download, treats power and sample-size planning for comparing two means in
  section 7.4, with worked examples from medicine.
- [Penn State STAT 415, lesson 10](https://online.stat.psu.edu/stat415/Lesson10.html)
  defines power functions and works through sample-size calculations like
  the fertiliser one above, one level up in notation.
