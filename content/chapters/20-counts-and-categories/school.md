---
tier: school
minutes: 14
sources:
  - "12.pdf ch. 9"
  - "Weiss ch. 13"
questions:
  - q: "In a test of independence, what would it mean if the chi-square statistic came out very close to zero?"
    a: "A statistic near zero means every observed count in the table sits close to the count you would expect if the two labels had nothing to do with each other. That is evidence consistent with the two labels being unrelated in this sample. It does not prove they are unrelated in general — a small sample can hide a real relationship just as easily as it can fail to find one that is not there."
  - q: "Why is the expected count under independence R_i C_j / n, and not some other combination of the totals?"
    a: "Independence means P(row i and column j) equals P(row i) times P(column j). You estimate those two probabilities from the data as R_i/n and C_j/n, so the estimated joint probability is (R_i/n)(C_j/n). Multiplying that probability by the total number of observations, n, gives the count you would expect in that cell, which is R_i C_j / n."
  - q: "A researcher tests whether a die is fair by rolling it 12 times and getting the counts 4, 4, 1, 1, 1, 1 for the six faces. Why is running the chi-square goodness of fit test here a bad idea?"
    a: "A fair die predicts 12/6 = 2 rolls per face, so every expected count is 2, well under the rule that expected counts should be at least 5. With expected counts this small, the chi-square statistic does not behave like a chi-square distribution even if the die really is fair, so the cutoff you would compare it to is not trustworthy. The fix is to roll the die many more times, not to run the same test on too little data."
  - q: "Why is the degrees of freedom for a test of independence (r-1)(c-1), rather than the total number of cells r times c?"
    a: "Every expected count in the table is built from the row totals and the column totals, which are fixed once you know the data. Filling in any (r-1) rows and (c-1) columns of the table uses up all the freedom the totals allow, because the last row and the last column of cells are then forced to make the totals come out right. Only (r-1)(c-1) cells are free to vary, and that count is the degrees of freedom."
---

Suppose your school wants to know whether the stream a student chooses in
Class 11, Science, Commerce, or Arts, has anything to do with whether the
student is a boy or a girl. The school surveys 180 incoming students and
sorts each one into one of three streams and one of two groups. The result
is a table of six counts. This chapter is about the arithmetic that turns a
table like that into an answer: does stream choice look related to gender,
or does the pattern in this table look like nothing more than the ordinary
scatter you would expect if the two had nothing to do with each other?

## The idea

Every categorical variable, eye colour, exam grade, favourite subject, sorts
each person into exactly one of a fixed set of boxes. The whole method in
this chapter starts from a table of counts, one number per box, and asks
whether that table looks like it came from a stated story about the boxes,
or looks different enough from that story to doubt it.

Picture a die you suspect is loaded. You roll it 60 times, hoping each face
turns up equally often. A fair die predicts 10 rolls per face: the
**expected count**. Your actual rolls, the **observed count**, come out 6,
13, 11, 7, 15, 8. Some faces land above 10 and some below, and the question
is whether that spread is the ordinary wobble of 60 rolls of a fair die, or
evidence that the die is not fair.

Pearson's answer is to measure, for every face, how far the observed count
sits from the expected count, square that gap so a shortfall and an excess
count the same way, divide by the expected count so a gap of 3 on a small
expected count matters more than a gap of 3 on a large one, and add the
results across every face. A big total disagrees with the story you tested; a
small total agrees with it. What counts as big comes from comparing the
total to a **chi-square distribution**, a family of distributions built for
exactly this kind of squared-and-summed disagreement.

The same measuring stick answers a different question. Suppose you sort
every student in a survey by two labels at once: which stream they chose,
and whether they are a boy or a girl. If stream choice has nothing to do
with gender, the row and column totals alone tell you how many boys and how
many girls you should expect in each stream. Comparing those expected counts
to the actual counts, with the identical observed-minus-expected-squared-
over-expected arithmetic, tells you whether the two labels are related. This
is a **test of independence**, and it is the version this chapter's worked
example carries through in full.

One practical rule keeps this arithmetic trustworthy: every expected count
should be at least 5. Below that, the chi-square distribution stops being a
good stand-in for how the statistic actually behaves, and the test's
conclusion cannot be trusted.

## The formulas you need

Write $O$ for an observed count and $E$ for the expected count the tested
story predicts for the same box.

The **chi-square statistic**, summed over every category or every cell of a
table:

$$\chi^2 = \sum \frac{(O - E)^2}{E}$$

For a **goodness of fit** test against a stated set of probabilities
$p_1,\dots,p_k$ across $k$ categories, with $n$ the total number of
observations, the expected count in category $i$ is:

$$E_i = n p_i$$

Its degrees of freedom is the number of categories minus one:

$$df = k - 1$$

For a **test of independence** in a table with $r$ rows and $c$ columns,
write $R_i$ for the total of row $i$, $C_j$ for the total of column $j$, and
$n$ for the grand total. The expected count in row $i$, column $j$ is:

$$E_{ij} = \frac{R_i C_j}{n}$$

Its degrees of freedom is:

$$df = (r-1)(c-1)$$

## A worked example

A school surveys 180 incoming Class 11 students, recording their chosen
stream and their gender.

| Stream | Boys | Girls | Row total |
|---|---|---|---|
| Science | 40 | 20 | 60 |
| Commerce | 30 | 35 | 65 |
| Arts | 20 | 35 | 55 |
| Column total | 90 | 90 | 180 |

**Step 1.** Compute the expected count in each cell using
$E_{ij} = R_i C_j / n$.

$$E_{\text{Science, Boys}} = \frac{60 \times 90}{180} = 30, \qquad
E_{\text{Science, Girls}} = \frac{60 \times 90}{180} = 30$$

$$E_{\text{Commerce, Boys}} = \frac{65 \times 90}{180} = 32.5, \qquad
E_{\text{Commerce, Girls}} = \frac{65 \times 90}{180} = 32.5$$

$$E_{\text{Arts, Boys}} = \frac{55 \times 90}{180} = 27.5, \qquad
E_{\text{Arts, Girls}} = \frac{55 \times 90}{180} = 27.5$$

Every expected count is above 5, so the rule from the idea section holds and
the test is trustworthy.

**Step 2.** Compute $(O-E)^2/E$ for each cell.

$$\frac{(40-30)^2}{30} = 3.33, \quad \frac{(20-30)^2}{30} = 3.33$$

$$\frac{(30-32.5)^2}{32.5} = 0.19, \quad \frac{(35-32.5)^2}{32.5} = 0.19$$

$$\frac{(20-27.5)^2}{27.5} = 2.05, \quad \frac{(35-27.5)^2}{27.5} = 2.05$$

**Step 3.** Add the six values.

$$\chi^2 = 3.33 + 3.33 + 0.19 + 0.19 + 2.05 + 2.05 = 11.14$$

**Step 4.** Find the degrees of freedom and compare.

$$df = (3-1)(2-1) = 2$$

A chi-square table gives a cutoff of 5.99 at this degrees of freedom for a
5% significance level. Since $11.14 > 5.99$, the disagreement between the
observed and expected counts is too large to blame on chance.

The answer to give the school: stream choice and gender look related in this
sample, and the pattern is unlikely to be nothing more than the ordinary
scatter of a random 180 students.

## Common mistakes

- **Running the arithmetic on percentages instead of counts.** The formula
  $(O-E)^2/E$ needs actual counts. Converting to percentages first and
  plugging those in gives a meaningless number.
- **Skipping the rule that expected counts should be at least 5.** A test run
  on a table with tiny expected counts can give a large or small statistic
  that means nothing, because the chi-square distribution no longer describes
  it well.
- **Reading a significant result as proof of cause.** The test says stream
  choice and gender are related in this sample. It says nothing about which
  one, if either, causes the other.
- **Getting the degrees of freedom wrong.** A common error is using the
  number of cells, $rc$, instead of $(r-1)(c-1)$, or forgetting to subtract 1
  from the number of categories in a goodness of fit test.
- **Forgetting that "not independent" is not the same as "not equal."** A
  significant chi-square statistic says the pattern across categories differs
  from what independence predicts. It does not say which group has the
  higher rate of anything, and that has to be read off the table separately.

## Stepping up

This tier gave you the chi-square statistic and told you to compare it to a
chi-square distribution, without saying why that particular sum follows that
particular distribution. The undergraduate tier answers that by treating the
counts in a table as a random vector governed by the multinomial
distribution, and showing, using the same tools that gave you the sample
mean's distribution earlier in this book, why the sum of squared,
standardised gaps settles into a chi-square shape as the sample grows. It
also separates two designs this tier has treated as one: testing whether one
population's categories are independent, and testing whether several
populations share the same category proportions.
