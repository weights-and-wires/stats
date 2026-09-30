---
tier: school
minutes: 14
sources:
  - title: "MIT 18.05 Introduction to Probability and Statistics, Spring 2022"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/"
  - title: "German tank problem (Wikipedia summary with the Ruggles and Brodie figures)"
    url: "https://en.wikipedia.org/wiki/German_tank_problem"
  - title: "Wasserman, All of Statistics, companion page"
    url: "https://www.stat.cmu.edu/~larry/all-of-statistics/"
  - title: "NCERT Class 11 Mathematics, Statistics chapter"
    url: "https://ncert.nic.in/textbook.php?kemh1=0-14"
---

## Bias you can count: every sample from a tiny population

The picture of "repeating the survey thousands of times" is easier to trust once
you have done it for real. You can, if the population is small enough to list
every possible sample.

Take a street with four households whose commute times, in minutes, are 10, 20,
30, and 40. The population mean is $\mu = 25$ minutes. The population variance,
the average squared distance from 25, is

$$\sigma^2 = \frac{(10-25)^2 + (20-25)^2 + (30-25)^2 + (40-25)^2}{4} = \frac{225 + 25 + 25 + 225}{4} = 125$$

Draw a sample of $n = 2$ households, picking each one at random from all
four, so the same household can turn up twice. There are $4 \times 4 = 16$
equally likely samples, from $(10, 10)$ to $(40, 40)$. Because every sample is
equally likely, the average of an estimator over all 16 samples is exactly what
the core tier called "the average of every repeated estimate".

**The sample mean.** Average the 16 sample means and you get exactly 25. The
recipe is unbiased, and you have checked it by counting rather than by taking it
on trust.

**The sample maximum as a guess for the largest commute.** Suppose you want the
longest commute on the street, which is 40. The largest value in your sample of
two is 40 in 7 of the 16 samples, 30 in 5, 20 in 3, and 10 in 1. Its average is

$$\frac{7 \times 40 + 5 \times 30 + 3 \times 20 + 1 \times 10}{16} = \frac{500}{16} = 31.25$$

This recipe is biased: it falls short of 40 on average, and it can never
overshoot. That makes sense. The largest value you saw cannot be larger than the
largest value that exists, so any error it makes is an error on the low side.

**Two ways to estimate the spread.** With only two values $x_1$ and $x_2$, the
sum of squared distances from their mean works out to $(x_1 - x_2)^2 / 2$. Divide
it by $n - 1 = 1$ and you get the sample variance $s^2$; divide it by $n = 2$
and you get the "divide by $n$" version. Both depend only on the gap between the
two values, so the 16 samples fall into four groups, shown in the following
table.

| Gap between the two values | Number of samples | Divide by $n-1$ | Divide by $n$ |
|---|---|---|---|
| 0 | 4 | 0 | 0 |
| 10 | 6 | 50 | 25 |
| 20 | 4 | 200 | 100 |
| 30 | 2 | 450 | 225 |

The average of the "divide by $n-1$" column, weighting each row by its count, is
$(4 \times 0 + 6 \times 50 + 4 \times 200 + 2 \times 450)/16 = 2000/16 = 125$,
which is exactly $\sigma^2$. The "divide by $n$" column averages $62.5$, only
half the truth. This is why statisticians divide by $n - 1$ when they estimate
a population's variance from a sample: it is the divisor that makes the recipe
centred on the right answer. Your NCERT formula divides by $n$ because it
describes the spread of the data in front of you, not of a larger population
the data were drawn from.

The reason the $n$ version falls short is worth holding on to. The sample mean
sits in the middle of your own data, so your data always looks a little closer
to its own mean than to the true $\mu$. Measuring spread around the sample mean
therefore understates the spread around $\mu$, and dividing by one fewer makes
up the shortfall.

## One number for "how far off": the average squared miss

Unbiasedness and precision are two separate questions, and you often want one
answer. A natural single score is the **average squared miss**: for every
possible sample, take the estimate minus the truth, square it, and average.
Squaring does two jobs. It makes a miss on the low side count as much as a miss
on the high side, and it punishes a large miss much more than a small one. The
undergraduate tier calls this number the mean squared error.

Score the two variance recipes from the table against the truth, 125.

For "divide by $n-1$", the misses are $-125$, $-75$, $75$, and $325$, so the
average squared miss is

$$\frac{4(125^2) + 6(75^2) + 4(75^2) + 2(325^2)}{16} = \frac{330\,000}{16} = 20\,625$$

For "divide by $n$", the misses are $-125$, $-100$, $-25$, and $100$, so the
average squared miss is

$$\frac{4(125^2) + 6(100^2) + 4(25^2) + 2(100^2)}{16} = \frac{145\,000}{16} = 9062.5$$

The biased recipe wins, and by a wide margin. It is aimed too low, but it wobbles
much less, because halving every estimate also halves every swing.

You can see both effects inside that 9062.5. The "divide by $n$" estimates have
average 62.5, so their bias is $62.5 - 125 = -62.5$. Their own variance, the
average squared distance from 62.5, is 5156.25. Add the square of the bias to
the variance:

$$5156.25 + (-62.5)^2 = 5156.25 + 3906.25 = 9062.5$$

That is the average squared miss again. This is no accident: average squared
miss always equals variance plus bias squared, and the undergraduate tier proves
it. For an unbiased recipe the bias term is zero, so its average squared miss is
its variance and nothing else.

Do not take the wrong lesson from this. With samples of two, halving is a huge
change and the bias is severe. With samples of forty, dividing by 39 or by 40
barely differs. The point is that "unbiased" is not the same as "closest on
average", and you only find out which recipe is closer by scoring both.

## The German tank problem: three recipes for one unknown

During the Second World War, Allied statisticians wanted to know how many tanks
German factories were producing. Tanks carried serial numbers that ran 1, 2, 3,
and so on, and captured or destroyed tanks revealed some of those numbers. The
question became: if the serial numbers go from 1 to $N$ and you have seen a few
of them at random, what is your best guess for $N$?

Here is a version with made-up numbers. Suppose four captured tanks carry the
serial numbers 19, 40, 42, and 60 (four different tanks, so no serial repeats,
unlike the households in the first section). Write $k = 4$ for how many you saw and
$m = 60$ for the largest one. Three recipes suggest themselves.

**Recipe 1: the largest serial seen.** Guess $N = m = 60$. This is the "sample
maximum" recipe from the first section, and it has the same flaw: it can never
overshoot, so on average it undershoots.

**Recipe 2: double the average.** The serial numbers 1 to $N$ have average
$(N+1)/2$. Setting the sample average equal to this is the method of moments
from the core tier:

$$\bar x = \frac{N+1}{2} \quad\Longrightarrow\quad \hat N = 2\bar x - 1$$

Here $\bar x = (19 + 40 + 42 + 60)/4 = 40.25$, so $\hat N = 79.5$. This recipe
is unbiased. It also has a strange weakness: it can report fewer tanks than you
have already seen. If the captured serials were 5, 6, and 90, then
$\bar x = 33.67$ and $\hat N = 66.3$, which is impossible, because tank number 90
exists.

**Recipe 3: the largest serial plus the average gap.** Your $k$ serial numbers
split the range from 1 to $m$ into gaps. On average there are $(m - k)/k$ unseen
numbers per gap, and there is no reason the stretch above $m$ should be any
different from the gaps below it. Add one average gap to the maximum:

$$\hat N = m + \frac{m - k}{k} = m\left(1 + \frac{1}{k}\right) - 1$$

Here $\hat N = 60 + 56/4 = 74$. This recipe is unbiased too, and it can never
fall below $m$.

To compare recipes 2 and 3 fairly, you need them on many samples, not one. A
computer simulation with $N = 250$ tanks and $k = 10$ captured each time, repeated
200 000 times, gives the following results. Both unbiased recipes average about
250. Recipe 2 has a typical spread of about 45 tanks, and recipe 3 a typical
spread of about 22, half as much. Recipe 2 also reports a number smaller than a
serial already seen in about 29% of the samples. Recipe 3 uses the data far more
sharply, because the largest serial carries most of the information about where
the range ends.

The real history supports the statistics. For June 1941, the serial-number
method estimated 244 tanks produced that month, conventional intelligence
reports suggested about 1550, and German records examined after the war showed
271. For August 1942 the figures were 327, 1550, and 342. Ruggles and Brodie
reported these comparisons in 1947, and they are why this problem appears in
statistics courses to this day.

## Try it yourself

A small factory numbers its machines 1 to $N = 5$. An inspector picks two
different machines at random and records their numbers. Answer the following
four questions:

1. List all the possible pairs. How many are there?
2. For each pair, find the larger number $m$. What is the average of $m$ over
   all pairs?
3. Compute recipe 3, $m(1 + 1/2) - 1 = 1.5m - 1$, for each pair and average it.
   Is recipe 3 unbiased here?
4. Compute recipe 2, $2\bar x - 1$, for each pair. Is it unbiased? Which recipe
   has the smaller spread?

Work it out before you read on.

**Answer.** There are 10 pairs: $\{1,2\}, \{1,3\}, \dots, \{4,5\}$. The larger
number is 2 in one pair, 3 in two pairs, 4 in three pairs, and 5 in four pairs,
so the average of $m$ is $(2 + 6 + 12 + 20)/10 = 4$. That is less than $N = 5$,
as the first section predicts.

Recipe 3 gives $1.5m - 1$, which averages $1.5 \times 4 - 1 = 5$. It is
unbiased. Recipe 2 also averages exactly 5 over the ten pairs, so both are
unbiased. Their spreads differ. The variance of recipe 3 across the ten pairs is
2.25, and the variance of recipe 2 is 3. Even in this tiny example, the recipe
built on the maximum is the more precise of the two unbiased options, which is
the same verdict the wartime simulation gave.

## Further reading

- [Wikipedia, German tank problem](https://en.wikipedia.org/wiki/German_tank_problem).
  A readable account of the wartime estimates, with the table of statistical,
  intelligence, and recorded figures and the derivation of recipe 3.
- [MIT 18.05, Introduction to Probability and Statistics](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/).
  The class notes on estimation and on the spread of estimators use the same
  "compute it over many samples" approach at a slightly higher level.
- [NCERT Class 11 Mathematics, Statistics](https://ncert.nic.in/textbook.php?kemh1=0-14).
  The chapter on measures of dispersion. Its variance divides by $n$, because
  it describes the data in hand, which is the "divide by $n$" column of the
  first section. Dividing by $n - 1$ is the choice for estimating a population.
- [Wasserman, All of Statistics](https://www.stat.cmu.edu/~larry/all-of-statistics/).
  For the reader ready to step up: chapter 6 defines bias, standard error, and
  mean squared error in two pages.
