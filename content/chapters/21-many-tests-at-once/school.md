---
tier: school
minutes: 12
sources:
  - "Weiss ch. 9"
questions:
  - q: "A biology class tests whether 15 different fertilisers affect plant growth, running one hypothesis test per fertiliser at the 5% level. If none of the fertilisers actually does anything, what is the approximate chance that at least one test comes back significant by chance alone?"
    a: "Using $1-(1-\\alpha)^m$ with $\\alpha = 0.05$ and $m = 15$: $(0.95)^{15} \\approx 0.463$, so the chance of at least one false alarm is about $1 - 0.463 = 0.537$, or roughly 54%. Even with no real effect anywhere, running 15 independent tests makes a 'significant' result more likely than not."
  - q: "A researcher tests 10 unrelated hypotheses and wants the chance of even one false alarm across the whole set to stay at 5%. What significance level should she use for each individual test under the Bonferroni fix?"
    a: "$\\alpha^* = \\alpha/m = 0.05/10 = 0.005$. She should treat a result as significant only if its own p-value falls below 0.005, rather than the usual 0.05, so that the combined risk across all ten tests stays at about 5%."
  - q: "A newspaper tests 30 different foods against 30 different diseases, which is 900 comparisons, at the usual 5% level, and reports the one pairing that came back significant as a finding. What is wrong with this?"
    a: "Testing 900 unrelated pairings at the 5% level means that, even if no food is truly linked to any disease, a large number of pairings are expected to cross the 5% line by chance alone: roughly 45 of them, on average. Reporting the single pairing that happened to come back significant, while ignoring the hundreds that did not, is exactly the failure this chapter describes. A result like this is close to guaranteed to turn up even when there is nothing real to find."
  - q: "Why doesn't running more tests fix the problem of a false alarm?"
    a: "Running more tests increases, rather than decreases, the chance that at least one of them shows a false alarm by chance, because each additional test is another opportunity for a one-in-twenty fluke. More tests without a correction such as Bonferroni make the batch's overall error worse, not better."
---

Suppose your school canteen sells 20 different snacks, and a curious teacher
wonders whether eating any one of them is linked to doing well in the board
exams. She tests all 20 snacks, one at a time, each at the usual 5%
significance level you have used all year. Eating extra-spicy chips comes back
significant. Before anyone prints that on the noticeboard, it is worth asking
what happens to a 5%-error rule when you use it 20 times instead of once.

## The idea

Recall a single hypothesis test's promise from earlier chapters: if there is
truly no link between a snack and exam performance, a test at the 5% level
wrongly rejects that true "no link" claim 5% of the time. One test in 20 gives
a false alarm by pure chance. Run only one test, and that is a small,
tolerable risk.

Now run 20 tests, one for each snack, and suppose none of the 20 snacks is
truly linked to exam performance at all. What is the chance that at least one
of the 20 tests still comes back "significant," purely by chance?

The answer is not 20 times 5%. Work it out the other way round. The chance
that a single test does *not* give a false alarm is 95%. If the 20 tests are
independent of one another, the chance that none of them gives a false alarm
is $0.95$ multiplied by itself 20 times, written $(0.95)^{20}$. The chance that
at least one gives a false alarm is whatever is left over: one minus that
number. Worked out, this comes to about 0.64, a 64% chance that at least one
snack "wins" purely by chance, despite there being no real link for any of
them.

This is the same failure as a well-known story about testing enough colours of
jelly bean against acne until one colour lines up with the 5% threshold by
chance, and gets the headline while the other colours, which showed nothing,
get ignored. Different snacks, different sample sizes, identical arithmetic.

The fix this chapter builds is to make each individual test harder to pass, so
that the chance of any false alarm across the whole batch of 20 stays at the
level you actually wanted: five per cent for the whole search, not five per
cent for each snack tested on its own.

## The formulas you need

Write $\alpha$ for the significance level used on a single test, usually 0.05,
meaning five chances in a hundred. Write $m$ for the number of independent
tests in the batch, where every one of the $m$ null hypotheses is actually
true (each is a "true null").

The chance of at least one false alarm across $m$ independent tests, each run
at level $\alpha$, with no fix applied:

$$P(\text{at least one false alarm}) = 1 - (1 - \alpha)^m$$

The Bonferroni fix: rather than testing each hypothesis at level $\alpha$,
test each one at the stricter level

$$\alpha^* = \frac{\alpha}{m}$$

Using $\alpha^*$ in place of $\alpha$ for every one of the $m$ tests keeps the
chance of even one false alarm across the whole batch at or below $\alpha$.

## A worked example

Return to the canteen, with $m = 20$ snacks and $\alpha = 0.05$.

**Step 1.** Find the chance of at least one false alarm with no correction.

$$1 - (0.95)^{20} = 1 - 0.358 = 0.642$$

About a 64% chance that one of the 20 snacks looks linked to exam scores by
pure chance, even if none of them actually is.

**Step 2.** Apply the Bonferroni fix.

$$\alpha^* = \frac{0.05}{20} = 0.0025$$

**Step 3.** Suppose the extra-spicy chips test actually returned a p-value of
0.03. Compare it against the corrected threshold: $0.03 > 0.0025$, so under the
corrected bar, this result is no longer significant.

**Step 4.** Read what that means. Without correction, a p-value of 0.03 looks
like solid evidence. Once the search covered 20 snacks, that same p-value no
longer clears the bar set for the whole search, because a 3% chance of seeing
this by luck alone is not surprising when chance was given 20 separate tries
at it.

## Common mistakes

- **Testing many things and reporting only the one that "worked."** Silently
  dropping the 19 snacks that showed nothing turns a search into a manufactured
  discovery. The one snack that stood out was one candidate among 20, and
  about two out of every three searches this size will produce a "winner" out
  of pure chance.
- **Treating a small p-value from a large batch of tests as strong evidence,**
  without asking how many other tests were run alongside it.
- **Believing the fix is to keep testing until one comes back significant.**
  Repeating the same test on the same data until a low p-value turns up, then
  stopping, is exactly the failure this chapter describes, not a way around
  it.
- **Forgetting that the 5% rule applies per test** unless deliberately changed,
  so ten separate tests at the plain 5% cutoff already carry a far higher
  combined risk than 5%.
- **Applying the Bonferroni fix without knowing the true size of the batch.**
  Dividing by $m$ only controls the whole search's error when $m$ is the
  actual number of tests being judged together, including the ones that never
  made it into the final report.

## Stepping up

This tier gave you the Bonferroni fix and the arithmetic behind why many tests
break a single test's 5% promise, treating the 20 snack tests as independent
without saying why that mattered or what happens when it does not hold. The
undergraduate tier names the exact property this rule protects, called the
family-wise error rate, proves that the Bonferroni fix works whether or not
the tests are independent, and shows a sharper procedure, due to Holm, that
finds more real effects while keeping the same guarantee. It also introduces a
second target: instead of guarding against any false alarm at all, you can
guard against a controlled fraction of your reported findings being wrong,
which serves better when you expect several of your many tests to be real.
