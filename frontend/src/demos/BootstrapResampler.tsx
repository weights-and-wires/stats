import { useMemo, useState } from "react";
import { DemoFrame, Choice, Action, Actions, Readout, Readouts, Plot, Points, Bars, Rule, useWhenPrinted } from "./kit";
import { mulberry32, choice, mean, median, quantile, sd, histogram, fmt } from "./stats";
import type { Rng } from "./stats";
import type { DemoProps } from "./index";

// A fixed, literal sample rather than a generated one: the point of this
// demo is a single dataset the reader keeps returning to, not a fresh draw
// each time. It is visibly skewed, with one large value pulling a long
// right tail, which is exactly the case where "spread of the median" has no
// textbook formula.
const SAMPLE: readonly number[] = [2, 3, 3, 4, 4, 5, 5, 6, 7, 8, 10, 13, 18, 27, 52];

// A fixed seed so the bootstrap draws a reload replays match the ones you
// saw before it, and "Clear distribution" restarts that same sequence.
const SEED = 20260921;

type Stat = "mean" | "median" | "p90";

const STAT_LABELS: Record<Stat, string> = {
  mean: "sample mean",
  median: "sample median",
  p90: "90th percentile",
};

function computeStat(values: readonly number[], stat: Stat): number {
  if (stat === "mean") return mean(values);
  if (stat === "median") return median(values);
  return quantile(values, 0.9);
}

/** A deterministic vertical offset so identical values don't sit on top of one another in the strip. */
function stripJitter(i: number): number {
  return ((i % 5) - 2) * 0.3;
}

export default function BootstrapResampler({ caption }: DemoProps) {
  const [stat, setStat] = useState<Stat>("median");
  const [bootStats, setBootStats] = useState<number[]>([]);
  const [rng, setRng] = useState<Rng>(() => mulberry32(SEED));

  function resample(times: number) {
    const draws: number[] = [];
    for (let t = 0; t < times; t += 1) {
      const sample: number[] = [];
      for (let i = 0; i < SAMPLE.length; i += 1) sample.push(choice(rng, SAMPLE));
      draws.push(computeStat(sample, stat));
    }
    setBootStats((prev) => [...prev, ...draws]);
  }
  useWhenPrinted(() => resample(1000));

  function clear() {
    setBootStats([]);
    setRng(() => mulberry32(SEED));
  }

  function changeStat(next: Stat) {
    // Mixing bootstrap draws of two different statistics in one histogram
    // would misrepresent both of them, so switching resets the run.
    setStat(next);
    setBootStats([]);
  }

  const observed = computeStat(SAMPLE, stat);

  const sampleDomain = useMemo<[number, number]>(() => {
    const lo = Math.min(...SAMPLE);
    const hi = Math.max(...SAMPLE);
    const pad = (hi - lo) * 0.12;
    return [lo - pad, hi + pad];
  }, []);

  const stripPoints = SAMPLE.map((v, i) => [v, stripJitter(i)] as const);

  const bins = useMemo(
    () =>
      histogram(bootStats, 24, sampleDomain[0], sampleDomain[1]).map((b) => ({
        x0: b.x0,
        x1: b.x1,
        y: b.density,
      })),
    [bootStats, sampleDomain],
  );
  const densityMax = useMemo(() => {
    const peak = bins.length ? Math.max(...bins.map((b) => b.y)) : 0;
    return Math.max(0.05, peak * 1.2);
  }, [bins]);

  const bootstrapSe = sd(bootStats);
  const hasInterval = bootStats.length > 1;

  return (
    <DemoFrame
      title="Resampling your own sample"
      caption={caption}
      controls={
        <>
          <Choice
            label="Statistic to bootstrap"
            value={stat}
            options={[
              { value: "mean", label: "Mean" },
              { value: "median", label: "Median" },
              { value: "p90", label: "90th percentile" },
            ]}
            onChange={changeStat}
          />
          <Actions>
            <Action onClick={() => resample(1)}>Resample once</Action>
            <Action onClick={() => resample(100)}>Resample 100 times</Action>
            <Action onClick={() => resample(1000)}>Resample 1,000 times</Action>
            <Action tone="quiet" onClick={clear}>
              Clear distribution
            </Action>
          </Actions>
        </>
      }
    >
      <p className="mb-1 text-[12px] font-medium text-ink-3">Your sample (n = 15)</p>
      <Plot width={560} height={90} xDomain={sampleDomain} yDomain={[-1, 1]} xLabel="value" yTicks={0}>
        {() => <Points points={stripPoints} />}
      </Plot>

      <p className="mb-1 mt-4 text-[12px] font-medium text-ink-3">
        Bootstrap distribution of the {STAT_LABELS[stat]}
      </p>
      <Plot xDomain={sampleDomain} yDomain={[0, densityMax]} xLabel={STAT_LABELS[stat]} yLabel="density">
        {() => (
          <>
            <Bars bins={bins} />
            <Rule x={observed} label="observed" colour="var(--ink-3)" />
          </>
        )}
      </Plot>

      <Readouts>
        <Readout label="Resamples" value={bootStats.length} />
        <Readout label="Observed statistic" value={fmt(observed, 2)} />
        <Readout label="Bootstrap SE" value={fmt(bootstrapSe, 2)} tone="tier" />
        <Readout
          label="95% percentile interval"
          value={hasInterval ? `[${fmt(quantile(bootStats, 0.025), 2)}, ${fmt(quantile(bootStats, 0.975), 2)}]` : "—"}
        />
      </Readouts>
    </DemoFrame>
  );
}
