/**
 * The numerical helpers the demos share.
 *
 * Nothing here needs to be fast or to the last digit: these functions drive
 * pictures a reader looks at, not results anyone reports. They do need to be
 * deterministic, so every demo draws from a seeded generator rather than
 * `Math.random`, and a reader who reloads sees the same picture.
 */

export type Rng = () => number;

/** A small, fast, seeded generator. Returns values in `[0, 1)`. */
export function mulberry32(seed: number): Rng {
  let a = seed >>> 0;
  return function next() {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Sampling ---------------------------------------------------------------

/** One standard normal draw, by the Box-Muller transform. */
export function randomNormal(rng: Rng, mu = 0, sigma = 1): number {
  const u = Math.max(rng(), Number.EPSILON);
  const v = rng();
  return mu + sigma * Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
}

export function randomUniform(rng: Rng, a = 0, b = 1): number {
  return a + (b - a) * rng();
}

export function randomExponential(rng: Rng, rate = 1): number {
  return -Math.log(Math.max(rng(), Number.EPSILON)) / rate;
}

export function randomBernoulli(rng: Rng, p: number): number {
  return rng() < p ? 1 : 0;
}

export function randomBinomial(rng: Rng, n: number, p: number): number {
  let total = 0;
  for (let i = 0; i < n; i += 1) total += randomBernoulli(rng, p);
  return total;
}

export function randomPoisson(rng: Rng, lambda: number): number {
  // Knuth's method. Fine for the small rates the demos use.
  const limit = Math.exp(-lambda);
  let k = 0;
  let product = rng();
  while (product > limit) {
    k += 1;
    product *= rng();
  }
  return k;
}

/** One draw from a Gamma with the given shape and rate, by Marsaglia-Tsang. */
export function randomGamma(rng: Rng, shape: number, rate = 1): number {
  if (shape < 1) {
    return randomGamma(rng, shape + 1, rate) * Math.pow(rng(), 1 / shape);
  }
  const d = shape - 1 / 3;
  const c = 1 / Math.sqrt(9 * d);
  for (;;) {
    const x = randomNormal(rng);
    const v = Math.pow(1 + c * x, 3);
    if (v <= 0) continue;
    const u = rng();
    if (u < 1 - 0.0331 * x * x * x * x) return (d * v) / rate;
    if (Math.log(u) < 0.5 * x * x + d * (1 - v + Math.log(v))) return (d * v) / rate;
  }
}

export function randomBeta(rng: Rng, a: number, b: number): number {
  const x = randomGamma(rng, a);
  const y = randomGamma(rng, b);
  return x / (x + y);
}

/** One element of `items`, uniformly. */
export function choice<T>(rng: Rng, items: readonly T[]): T {
  return items[Math.min(items.length - 1, Math.floor(rng() * items.length))];
}

// Summaries --------------------------------------------------------------

export function mean(xs: readonly number[]): number {
  if (xs.length === 0) return Number.NaN;
  let total = 0;
  for (const x of xs) total += x;
  return total / xs.length;
}

/** The sample variance, dividing by `n - 1`. */
export function variance(xs: readonly number[]): number {
  if (xs.length < 2) return Number.NaN;
  const m = mean(xs);
  let total = 0;
  for (const x of xs) total += (x - m) * (x - m);
  return total / (xs.length - 1);
}

export function sd(xs: readonly number[]): number {
  return Math.sqrt(variance(xs));
}

/** The type 7 quantile, which is what R and numpy return by default. */
export function quantile(xs: readonly number[], p: number): number {
  if (xs.length === 0) return Number.NaN;
  const sorted = [...xs].sort((a, b) => a - b);
  const h = (sorted.length - 1) * p;
  const lo = Math.floor(h);
  const hi = Math.min(sorted.length - 1, lo + 1);
  return sorted[lo] + (h - lo) * (sorted[hi] - sorted[lo]);
}

export function median(xs: readonly number[]): number {
  return quantile(xs, 0.5);
}

export function correlation(xs: readonly number[], ys: readonly number[]): number {
  const n = Math.min(xs.length, ys.length);
  if (n < 2) return Number.NaN;
  const mx = mean(xs.slice(0, n));
  const my = mean(ys.slice(0, n));
  let sxy = 0;
  let sxx = 0;
  let syy = 0;
  for (let i = 0; i < n; i += 1) {
    const dx = xs[i] - mx;
    const dy = ys[i] - my;
    sxy += dx * dy;
    sxx += dx * dx;
    syy += dy * dy;
  }
  if (sxx === 0 || syy === 0) return Number.NaN;
  return sxy / Math.sqrt(sxx * syy);
}

/** The least-squares line through the points, with its fit statistics. */
export function leastSquares(
  xs: readonly number[],
  ys: readonly number[],
): { slope: number; intercept: number; r2: number; residuals: number[] } {
  const n = Math.min(xs.length, ys.length);
  const blank = { slope: Number.NaN, intercept: Number.NaN, r2: Number.NaN, residuals: [] };
  if (n < 2) return blank;
  const mx = mean(xs.slice(0, n));
  const my = mean(ys.slice(0, n));
  let sxy = 0;
  let sxx = 0;
  for (let i = 0; i < n; i += 1) {
    sxy += (xs[i] - mx) * (ys[i] - my);
    sxx += (xs[i] - mx) * (xs[i] - mx);
  }
  if (sxx === 0) return blank;
  const slope = sxy / sxx;
  const intercept = my - slope * mx;
  const residuals: number[] = [];
  let ssRes = 0;
  let ssTot = 0;
  for (let i = 0; i < n; i += 1) {
    const fitted = intercept + slope * xs[i];
    const e = ys[i] - fitted;
    residuals.push(e);
    ssRes += e * e;
    ssTot += (ys[i] - my) * (ys[i] - my);
  }
  return { slope, intercept, r2: ssTot === 0 ? Number.NaN : 1 - ssRes / ssTot, residuals };
}

// Densities and tails ----------------------------------------------------

export function normalPdf(x: number, mu = 0, sigma = 1): number {
  const z = (x - mu) / sigma;
  return Math.exp(-0.5 * z * z) / (sigma * Math.sqrt(2 * Math.PI));
}

/** The standard normal distribution function, to about seven decimal places. */
export function normalCdf(x: number, mu = 0, sigma = 1): number {
  const z = (x - mu) / (sigma * Math.SQRT2);
  return 0.5 * (1 + erf(z));
}

function erf(x: number): number {
  // Abramowitz and Stegun 7.1.26.
  const sign = x < 0 ? -1 : 1;
  const a = Math.abs(x);
  const t = 1 / (1 + 0.3275911 * a);
  const y =
    1 -
    ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t +
      0.254829592) *
      t *
      Math.exp(-a * a);
  return sign * y;
}

/** The standard normal quantile, by the Acklam rational approximation. */
export function normalQuantile(p: number, mu = 0, sigma = 1): number {
  if (p <= 0) return Number.NEGATIVE_INFINITY;
  if (p >= 1) return Number.POSITIVE_INFINITY;
  const a = [
    -3.969683028665376e1, 2.209460984245205e2, -2.759285104469687e2,
    1.38357751867269e2, -3.066479806614716e1, 2.506628277459239,
  ];
  const b = [
    -5.447609879822406e1, 1.615858368580409e2, -1.556989798598866e2,
    6.680131188771972e1, -1.328068155288572e1,
  ];
  const c = [
    -7.784894002430293e-3, -3.223964580411365e-1, -2.400758277161838,
    -2.549732539343734, 4.374664141464968, 2.938163982698783,
  ];
  const d = [
    7.784695709041462e-3, 3.224671290700398e-1, 2.445134137142996,
    3.754408661907416,
  ];
  const lo = 0.02425;
  let q: number;
  let r: number;
  let x: number;
  if (p < lo) {
    q = Math.sqrt(-2 * Math.log(p));
    x =
      (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) /
      ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1);
  } else if (p <= 1 - lo) {
    q = p - 0.5;
    r = q * q;
    x =
      ((((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q) /
      (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1);
  } else {
    q = Math.sqrt(-2 * Math.log(1 - p));
    x =
      -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) /
      ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1);
  }
  return mu + sigma * x;
}

/** The log of the gamma function, by the Lanczos approximation. */
export function logGamma(x: number): number {
  const g = [
    676.5203681218851, -1259.1392167224028, 771.32342877765313,
    -176.61502916214059, 12.507343278686905, -0.13857109526572012,
    9.9843695780195716e-6, 1.5056327351493116e-7,
  ];
  if (x < 0.5) {
    return Math.log(Math.PI / Math.sin(Math.PI * x)) - logGamma(1 - x);
  }
  const z = x - 1;
  let a = 0.99999999999980993;
  const t = z + 7.5;
  for (let i = 0; i < g.length; i += 1) a += g[i] / (z + i + 1);
  return 0.5 * Math.log(2 * Math.PI) + (z + 0.5) * Math.log(t) - t + Math.log(a);
}

export function logBinomialCoefficient(n: number, k: number): number {
  return logGamma(n + 1) - logGamma(k + 1) - logGamma(n - k + 1);
}

export function binomialPmf(k: number, n: number, p: number): number {
  if (k < 0 || k > n) return 0;
  if (p <= 0) return k === 0 ? 1 : 0;
  if (p >= 1) return k === n ? 1 : 0;
  return Math.exp(
    logBinomialCoefficient(n, k) + k * Math.log(p) + (n - k) * Math.log(1 - p),
  );
}

export function poissonPmf(k: number, lambda: number): number {
  if (k < 0) return 0;
  return Math.exp(-lambda + k * Math.log(lambda) - logGamma(k + 1));
}

export function geometricPmf(k: number, p: number): number {
  if (k < 1) return 0;
  return p * Math.pow(1 - p, k - 1);
}

export function exponentialPdf(x: number, rate = 1): number {
  return x < 0 ? 0 : rate * Math.exp(-rate * x);
}

export function gammaPdf(x: number, shape: number, rate = 1): number {
  if (x <= 0) return 0;
  return Math.exp(
    shape * Math.log(rate) + (shape - 1) * Math.log(x) - rate * x - logGamma(shape),
  );
}

export function betaPdf(x: number, a: number, b: number): number {
  if (x <= 0 || x >= 1) return 0;
  return Math.exp(
    (a - 1) * Math.log(x) +
      (b - 1) * Math.log(1 - x) +
      logGamma(a + b) -
      logGamma(a) -
      logGamma(b),
  );
}

export function uniformPdf(x: number, a = 0, b = 1): number {
  return x < a || x > b ? 0 : 1 / (b - a);
}

export function chiSquarePdf(x: number, k: number): number {
  return gammaPdf(x, k / 2, 0.5);
}

export function tPdf(x: number, df: number): number {
  return Math.exp(
    logGamma((df + 1) / 2) -
      logGamma(df / 2) -
      0.5 * Math.log(df * Math.PI) -
      ((df + 1) / 2) * Math.log(1 + (x * x) / df),
  );
}

/** The two-sided p-value for a z statistic. */
export function twoSidedP(z: number): number {
  return 2 * (1 - normalCdf(Math.abs(z)));
}

// Shaping ----------------------------------------------------------------

export function linspace(a: number, b: number, n: number): number[] {
  if (n < 2) return [a];
  const out: number[] = [];
  for (let i = 0; i < n; i += 1) out.push(a + ((b - a) * i) / (n - 1));
  return out;
}

export type Bin = { x0: number; x1: number; count: number; density: number };

/** Equal-width bins over `[lo, hi]`, with densities that integrate to one. */
export function histogram(
  values: readonly number[],
  bins: number,
  lo?: number,
  hi?: number,
): Bin[] {
  const min = lo ?? Math.min(...values);
  const max = hi ?? Math.max(...values);
  const width = (max - min) / bins || 1;
  const counts = new Array<number>(bins).fill(0);
  for (const v of values) {
    if (v < min || v > max) continue;
    const index = Math.min(bins - 1, Math.floor((v - min) / width));
    counts[index] += 1;
  }
  return counts.map((count, i) => ({
    x0: min + i * width,
    x1: min + (i + 1) * width,
    count,
    density: values.length ? count / (values.length * width) : 0,
  }));
}

/** Rounds for display: three significant figures, without exponent noise. */
export function fmt(value: number, places = 2): string {
  if (!Number.isFinite(value)) return "—";
  if (Math.abs(value) >= 1000) return value.toFixed(0);
  if (Math.abs(value) < 0.001 && value !== 0) return value.toExponential(1);
  return value.toFixed(places);
}
