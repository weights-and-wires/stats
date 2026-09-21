import { useState } from "react";
import { Action, Actions, Bars, Choice, Curve, DemoFrame, Plot, Readout, Readouts, Slider } from "./kit";
import {
  exponentialPdf, fmt, histogram, linspace, mean as meanOf, mulberry32, normalPdf,
  randomBernoulli, randomExponential, randomNormal, randomUniform, sd as sdOf, uniformPdf,
  type Rng,
} from "./stats";
import type { DemoProps } from "./index";

type Population = "uniform" | "exponential" | "bimodal" | "bernoulli";

const SEED = 2026_09_21;
const BERNOULLI_P = 0.15;

const POPULATIONS: { value: Population; label: string }[] = [
  { value: "uniform", label: "Uniform(0, 1)" },
  { value: "exponential", label: "Exponential(1)" },
  { value: "bimodal", label: "Bimodal" },
  { value: "bernoulli", label: "Bernoulli(0.15)" },
];

function popDomain(population: Population): [number, number] {
  switch (population) {
    case "uniform": return [0, 1];
    case "exponential": return [0, 6];
    case "bimodal": return [-5, 5];
    case "bernoulli": return [-0.5, 1.5];
  }
}

/** The population's density, or 0 for Bernoulli, which is drawn as bars instead. */
function popDensity(x: number, population: Population): number {
  switch (population) {
    case "uniform": return uniformPdf(x, 0, 1);
    case "exponential": return exponentialPdf(x, 1);
    case "bimodal": return 0.5 * normalPdf(x, -2, 0.5) + 0.5 * normalPdf(x, 2, 0.5);
    case "bernoulli": return 0;
  }
}

function popMoments(population: Population): { mean: number; sigma: number } {
  switch (population) {
    case "uniform": return { mean: 0.5, sigma: Math.sqrt(1 / 12) };
    case "exponential": return { mean: 1, sigma: 1 };
    case "bimodal": return { mean: 0, sigma: Math.sqrt(4.25) };
    case "bernoulli": return { mean: BERNOULLI_P, sigma: Math.sqrt(BERNOULLI_P * (1 - BERNOULLI_P)) };
  }
}

/** One draw from the chosen population. */
function drawPop(rng: Rng, population: Population): number {
  switch (population) {
    case "uniform": return randomUniform(rng, 0, 1);
    case "exponential": return randomExponential(rng, 1);
    case "bimodal": return rng() < 0.5 ? randomNormal(rng, -2, 0.5) : randomNormal(rng, 2, 0.5);
    case "bernoulli": return randomBernoulli(rng, BERNOULLI_P);
  }
}

export default function CltSampler({ caption }: DemoProps) {
  const [population, setPopulation] = useState<Population>("exponential");
  const [n, setN] = useState(5);
  const [rng, setRng] = useState<Rng>(() => mulberry32(SEED));
  const [sampleMeans, setSampleMeans] = useState<number[]>([]);

  function drawSamples(count: number) {
    const added: number[] = [];
    for (let i = 0; i < count; i += 1) {
      let total = 0;
      for (let j = 0; j < n; j += 1) total += drawPop(rng, population);
      added.push(total / n);
    }
    setSampleMeans([...sampleMeans, ...added]);
  }

  function reset(nextPopulation: Population = population, nextN: number = n) {
    setPopulation(nextPopulation);
    setN(nextN);
    setRng(() => mulberry32(SEED));
    setSampleMeans([]);
  }

  const { mean: mu, sigma } = popMoments(population);
  const sigmaMean = sigma / Math.sqrt(n);
  const [popLo, popHi] = popDomain(population);
  const popMax =
    population === "bernoulli"
      ? Math.max(BERNOULLI_P, 1 - BERNOULLI_P) * 1.15
      : Math.max(...linspace(popLo, popHi, 200).map((x) => popDensity(x, population))) * 1.15;

  const dataLo = sampleMeans.length ? Math.min(...sampleMeans) : mu - sigmaMean;
  const dataHi = sampleMeans.length ? Math.max(...sampleMeans) : mu + sigmaMean;
  const lo = Math.min(mu - 4 * sigmaMean, dataLo);
  const hi = Math.max(mu + 4 * sigmaMean, dataHi);
  const bins = histogram(sampleMeans, 24, lo, hi).map((b) => ({ x0: b.x0, x1: b.x1, y: b.density }));
  const curve = linspace(lo, hi, 100).map((x): [number, number] => [x, normalPdf(x, mu, sigmaMean)]);
  const curveMax = Math.max(...curve.map(([, y]) => y), ...bins.map((b) => b.y)) * 1.15 || 1;

  const observedMean = sampleMeans.length ? meanOf(sampleMeans) : Number.NaN;
  const observedSd = sampleMeans.length > 1 ? sdOf(sampleMeans) : Number.NaN;

  return (
    <DemoFrame
      title="The sampling distribution of the mean"
      caption={caption}
      controls={
        <>
          <Choice
            label="Population"
            value={population}
            options={POPULATIONS}
            onChange={(value) => reset(value, n)}
          />
          <Slider
            label="Sample size n"
            value={n}
            min={1}
            max={50}
            onChange={(value) => reset(population, value)}
          />
          <Actions>
            <Action onClick={() => drawSamples(1)}>Draw 1 sample</Action>
            <Action onClick={() => drawSamples(100)}>Draw 100 samples</Action>
            <Action tone="quiet" onClick={() => reset()}>Reset</Action>
          </Actions>
        </>
      }
    >
      <p className="text-[11px] font-medium uppercase tracking-[0.1em] text-ink-500">Population</p>
      <Plot xDomain={[popLo, popHi]} yDomain={[0, popMax]} xLabel="x" yLabel="density">
        {() =>
          population === "bernoulli" ? (
            <Bars bins={[{ x0: -0.3, x1: 0.3, y: 1 - BERNOULLI_P }, { x0: 0.7, x1: 1.3, y: BERNOULLI_P }]} />
          ) : (
            <Curve
              points={linspace(popLo, popHi, 200).map((x): [number, number] => [x, popDensity(x, population)])}
              fill="color-mix(in oklab, var(--color-tier-500) 18%, transparent)"
            />
          )
        }
      </Plot>
      <p className="mt-4 text-[11px] font-medium uppercase tracking-[0.1em] text-ink-500">
        Sample means, n = {n}
      </p>
      <Plot xDomain={[lo, hi]} yDomain={[0, curveMax]} xLabel="sample mean" yLabel="density">
        {() => (
          <>
            <Bars bins={bins} />
            <Curve points={curve} stroke="var(--color-good-500)" width={2} />
          </>
        )}
      </Plot>

      <Readouts>
        <Readout label="Samples drawn" value={sampleMeans.length} />
        <Readout label="Mean of means" value={sampleMeans.length ? fmt(observedMean) : "—"} />
        <Readout label="SD of means" value={sampleMeans.length > 1 ? fmt(observedSd) : "—"} />
        <Readout label="Predicted σ/√n" value={fmt(sigmaMean)} tone="tier" />
      </Readouts>
      <p className="mt-3 text-[12px] leading-snug text-ink-400">
        The population above looks nothing like a bell curve, but as n grows, the histogram of
        sample means below pulls itself into one: the normal curve the central limit theorem
        predicts, centred at {fmt(mu)} with a spread of σ/√n.
      </p>
    </DemoFrame>
  );
}
