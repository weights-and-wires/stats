import { useState } from "react";
import { Action, Actions, Choice, Curve, DemoFrame, Legend, Plot, Readout, Readouts, useWhenPrinted } from "./kit";
import {
  fmt,
  mulberry32,
  randomBernoulli,
  randomExponential,
  randomNormal,
  type Rng,
} from "./stats";
import type { DemoProps } from "./index";

type Population = "normal" | "exponential" | "bernoulli" | "cauchy";

const SEED = 2026_09_21;
const BERNOULLI_P = 0.3;

const POPULATIONS: { value: Population; label: string }[] = [
  { value: "normal", label: "Normal(0, 1)" },
  { value: "exponential", label: "Exponential(1)" },
  { value: "bernoulli", label: "Bernoulli(0.3)" },
  { value: "cauchy", label: "Cauchy" },
];

/** One draw from the chosen population. The Cauchy case is the tangent of a uniformly random angle. */
function draw(rng: Rng, population: Population): number {
  switch (population) {
    case "normal": return randomNormal(rng, 0, 1);
    case "exponential": return randomExponential(rng, 1);
    case "bernoulli": return randomBernoulli(rng, BERNOULLI_P);
    case "cauchy": return Math.tan(Math.PI * (rng() - 0.5));
  }
}

/** The population's true mean and standard deviation, or `null` when neither exists. */
function moments(population: Population): { mean: number; sigma: number } | null {
  switch (population) {
    case "normal": return { mean: 0, sigma: 1 };
    case "exponential": return { mean: 1, sigma: 1 };
    case "bernoulli": return { mean: BERNOULLI_P, sigma: Math.sqrt(BERNOULLI_P * (1 - BERNOULLI_P)) };
    case "cauchy": return null;
  }
}

type Point = { n: number; mean: number };

export default function LlnRunningMean({ caption }: DemoProps) {
  const [population, setPopulation] = useState<Population>("normal");
  const [rng, setRng] = useState<Rng>(() => mulberry32(SEED));
  const [sum, setSum] = useState(0);
  const [path, setPath] = useState<Point[]>([]);

  function addSamples(count: number) {
    let runningSum = sum;
    const added: Point[] = [];
    for (let i = 0; i < count; i += 1) {
      runningSum += draw(rng, population);
      added.push({ n: path.length + i + 1, mean: runningSum / (path.length + i + 1) });
    }
    setSum(runningSum);
    setPath([...path, ...added]);
  }
  useWhenPrinted(() => addSamples(500));

  function reset(nextPopulation: Population = population) {
    setPopulation(nextPopulation);
    setRng(() => mulberry32(SEED));
    setSum(0);
    setPath([]);
  }

  const stats = moments(population);
  const n = path.length;
  const last = path[n - 1] as Point | undefined;
  const xMax = Math.max(n, 10);

  const values = path.map((p) => p.mean);
  let lo = stats ? stats.mean : (values[0] ?? -1);
  let hi = stats ? stats.mean : (values[0] ?? 1);
  for (const v of values) {
    lo = Math.min(lo, v);
    hi = Math.max(hi, v);
  }
  if (population === "cauchy") {
    // The running mean can swing arbitrarily far. Cap the display so one
    // wild draw doesn't flatten everything else into a straight line.
    lo = Math.max(lo, -12);
    hi = Math.min(hi, 12);
  }
  if (hi - lo < 1) {
    const mid = (hi + lo) / 2;
    lo = mid - 0.5;
    hi = mid + 0.5;
  }
  const padY = (hi - lo) * 0.15;

  const legendItems: { label: string; colour: string; dashed?: boolean }[] = [
    { label: "running mean", colour: "var(--tier)" },
  ];
  if (stats) {
    legendItems.push(
      { label: "true mean", colour: "var(--ink-3)", dashed: true },
      { label: "±2σ/√n", colour: "var(--ink-3)", dashed: true },
    );
  }

  return (
    <DemoFrame
      title="A running mean finding its way home"
      caption={caption}
      controls={
        <>
          <Choice
            label="Population"
            value={population}
            options={POPULATIONS}
            onChange={(value) => reset(value)}
          />
          <Actions>
            <Action onClick={() => addSamples(1)}>Add 1</Action>
            <Action onClick={() => addSamples(25)}>Add 25</Action>
            <Action onClick={() => addSamples(250)}>Add 250</Action>
            <Action tone="quiet" onClick={() => reset()}>Reset</Action>
          </Actions>
        </>
      }
    >
      <Plot xDomain={[1, xMax]} yDomain={[lo - padY, hi + padY]} xLabel="n" yLabel="running mean">
        {() =>
          n === 0 ? null : (
            <>
              {stats && (
                <>
                  {[1, -1].map((sign) => (
                    <Curve
                      key={sign}
                      points={path.map((p): [number, number] => [
                        p.n,
                        stats.mean + (sign * 2 * stats.sigma) / Math.sqrt(p.n),
                      ])}
                      stroke="var(--ink-3)"
                      dashed
                      width={1}
                    />
                  ))}
                  <Curve
                    points={[[1, stats.mean], [xMax, stats.mean]]}
                    stroke="var(--ink-3)"
                    dashed
                  />
                </>
              )}
              <Curve
                points={path.map((p): [number, number] => [p.n, p.mean])}
                stroke="var(--tier)"
                width={1.6}
              />
            </>
          )
        }
      </Plot>
      <Legend items={legendItems} />
      <Readouts>
        <Readout label="Samples" value={n} />
        <Readout label="Running mean" value={last ? fmt(last.mean) : "—"} />
        <Readout label="True mean" value={stats ? fmt(stats.mean) : "undefined"} tone={stats ? "plain" : "bad"} />
        <Readout label="Distance" value={stats && last ? fmt(Math.abs(last.mean - stats.mean)) : "—"} />
      </Readouts>
      {population === "cauchy" && (
        <p className="mt-3 text-[13px] leading-snug text-ink-3">
          The Cauchy distribution has no mean: its tails are so heavy that the defining sum never
          converges. Add more samples and the line keeps lurching, because there is no true mean
          for it to settle towards.
        </p>
      )}
    </DemoFrame>
  );
}
