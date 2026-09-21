/**
 * Fitting harder until it stops helping.
 *
 * A polynomial of high enough degree can thread every training point, and
 * its training error keeps falling as the degree rises. Its test error does
 * not: past some degree it turns back up, because the extra flexibility now
 * fits the training sample's noise rather than the function underneath it.
 * This demo fits every degree from 0 to 12 on the same training draw and
 * plots both errors side by side, so the turn is something you see.
 */
import { useState } from "react";
import { DemoFrame, Slider, Readouts, Readout, Plot, Curve, Points, Rule, Legend } from "./kit";
import { mulberry32, randomNormal, randomUniform, linspace, fmt, type Rng } from "./stats";
import type { DemoProps } from "./index";

const MAX_DEGREE = 12;
const TEST_SIZE = 120;
// A degree-12 fit from a dozen points has nearly as many parameters as rows,
// so XᵀX is singular or close to it. This tiny ridge keeps it invertible
// without visibly pulling any coefficient away from the least-squares answer.
const RIDGE = 1e-6;

function trueFunction(x: number): number {
  return Math.sin(2 * Math.PI * x);
}

function polyRow(x: number, degree: number): number[] {
  const row: number[] = new Array(degree + 1);
  let power = 1;
  for (let j = 0; j <= degree; j += 1) {
    row[j] = power;
    power *= x;
  }
  return row;
}

/** Gaussian elimination with partial pivoting, for the small systems a ridge fit needs. */
function solveSymmetric(matrix: number[][], rhs: number[]): number[] {
  const n = rhs.length;
  const augmented = matrix.map((row, i) => [...row, rhs[i]]);
  for (let col = 0; col < n; col += 1) {
    let pivot = col;
    for (let r = col + 1; r < n; r += 1) {
      if (Math.abs(augmented[r][col]) > Math.abs(augmented[pivot][col])) pivot = r;
    }
    [augmented[col], augmented[pivot]] = [augmented[pivot], augmented[col]];
    const divisor = augmented[col][col] || 1e-9;
    for (let c = col; c <= n; c += 1) augmented[col][c] /= divisor;
    for (let r = 0; r < n; r += 1) {
      if (r === col) continue;
      const factor = augmented[r][col];
      for (let c = col; c <= n; c += 1) augmented[r][c] -= factor * augmented[col][c];
    }
  }
  return augmented.map((row) => row[n]);
}

/** A ridge-regularised polynomial fit, solved through the normal equations. */
function fitPolynomial(xs: number[], ys: number[], degree: number): number[] {
  const k = degree + 1;
  const rows = xs.map((x) => polyRow(x, degree));
  const A: number[][] = Array.from({ length: k }, () => new Array(k).fill(0));
  const b: number[] = new Array(k).fill(0);
  for (let i = 0; i < xs.length; i += 1) {
    for (let r = 0; r < k; r += 1) {
      b[r] += rows[i][r] * ys[i];
      for (let c = 0; c < k; c += 1) A[r][c] += rows[i][r] * rows[i][c];
    }
  }
  for (let r = 0; r < k; r += 1) A[r][r] += RIDGE;
  return solveSymmetric(A, b);
}

function predict(beta: readonly number[], x: number): number {
  let total = 0;
  let power = 1;
  for (const coefficient of beta) {
    total += coefficient * power;
    power *= x;
  }
  return total;
}

function meanSquaredError(beta: readonly number[], xs: number[], ys: number[]): number {
  let total = 0;
  for (let i = 0; i < xs.length; i += 1) {
    const e = ys[i] - predict(beta, xs[i]);
    total += e * e;
  }
  return total / xs.length;
}

function makeSet(rng: Rng, count: number, noise: number, evenlySpaced: boolean) {
  const xs = evenlySpaced
    ? linspace(0, 1, count)
    : Array.from({ length: count }, () => randomUniform(rng, 0, 1));
  const ys = xs.map((x) => trueFunction(x) + noise * randomNormal(rng, 0, 1));
  return { xs, ys };
}

export default function BiasVariance({ caption }: DemoProps) {
  const [rng] = useState<Rng>(() => mulberry32(11));
  const [noise, setNoise] = useState(0.3);
  const [nTrain, setNTrain] = useState(20);
  const [degree, setDegree] = useState(3);
  const [train, setTrain] = useState(() => makeSet(rng, nTrain, noise, false));
  const [test, setTest] = useState(() => makeSet(rng, TEST_SIZE, noise, true));

  function regen(nextNoise: number, nextN: number) {
    setTrain(makeSet(rng, nextN, nextNoise, false));
    setTest(makeSet(rng, TEST_SIZE, nextNoise, true));
  }

  const degrees = Array.from({ length: MAX_DEGREE + 1 }, (_, d) => d);
  const fits = degrees.map((d) => {
    const beta = fitPolynomial(train.xs, train.ys, d);
    return {
      degree: d,
      beta,
      trainMse: meanSquaredError(beta, train.xs, train.ys),
      testMse: meanSquaredError(beta, test.xs, test.ys),
    };
  });
  const current = fits[degree];
  const best = fits.reduce((a, b) => (b.testMse < a.testMse ? b : a));

  const fittedCurve = linspace(0, 1, 100).map((x): [number, number] => [x, predict(current.beta, x)]);
  const trueCurve = linspace(0, 1, 100).map((x): [number, number] => [x, trueFunction(x)]);
  const trainingPoints = train.xs.map((x, i): [number, number] => [x, train.ys[i]]);
  const trainErrorCurve = fits.map((f): [number, number] => [f.degree, f.trainMse]);
  const testErrorCurve = fits.map((f): [number, number] => [f.degree, f.testMse]);

  // The test error can spike hard at a high degree with a small sample; capping
  // the frame keeps the U-shape's interesting part readable instead of a sliver.
  const cap = Math.max(1.5, 6 * noise * noise + 1.5);
  const rawMax = Math.max(...fits.map((f) => f.trainMse), ...fits.map((f) => f.testMse));
  const errorYMax = Math.min(rawMax, cap) * 1.15;

  return (
    <DemoFrame
      title="Fitting harder until it stops helping"
      caption={caption}
      controls={
        <>
          <Slider
            label="Noise level (σ)"
            value={noise} min={0} max={1} step={0.05}
            format={(v) => fmt(v, 2)}
            onChange={(v) => { setNoise(v); regen(v, nTrain); }}
          />
          <Slider
            label="Training sample size"
            value={nTrain} min={8} max={60} step={2}
            onChange={(v) => { setNTrain(v); regen(noise, v); }}
          />
          <Slider
            label="Polynomial degree shown"
            value={degree} min={0} max={MAX_DEGREE} step={1}
            onChange={setDegree}
          />
        </>
      }
    >
      <Plot xDomain={[0, 1]} yDomain={[-2.5, 2.5]} xLabel="x" yLabel="y">
        {() => (
          <>
            <Points points={trainingPoints} r={2.6} />
            <Curve points={trueCurve} stroke="var(--color-ink-300)" dashed />
            <Curve points={fittedCurve} stroke="var(--color-tier-500)" width={2} />
          </>
        )}
      </Plot>
      <Legend
        items={[
          { label: "Training data", colour: "var(--color-tier-400)" },
          { label: "True function", colour: "var(--color-ink-300)", dashed: true },
          { label: `Fitted degree ${degree}`, colour: "var(--color-tier-500)" },
        ]}
      />
      <Plot
        xDomain={[0, MAX_DEGREE]}
        yDomain={[0, errorYMax]}
        xLabel="polynomial degree"
        yLabel="mean squared error"
      >
        {() => (
          <>
            <Curve points={trainErrorCurve} stroke="var(--color-good-500)" />
            <Curve points={testErrorCurve} stroke="var(--color-bad-500)" />
            <Rule x={degree} colour="var(--color-tier-500)" />
          </>
        )}
      </Plot>
      <Legend
        items={[
          { label: "Training error", colour: "var(--color-good-500)" },
          { label: "Test error", colour: "var(--color-bad-500)" },
        ]}
      />
      <Readouts>
        <Readout label="Training error" value={fmt(current.trainMse, 3)} tone="good" />
        <Readout label="Test error" value={fmt(current.testMse, 3)} tone="bad" />
        <Readout label="Best degree by test error" value={best.degree} tone="tier" />
        <Readout label="Overfit gap" value={fmt(current.testMse - current.trainMse, 3)} />
      </Readouts>
    </DemoFrame>
  );
}
