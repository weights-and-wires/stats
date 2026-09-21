import { useMemo, useState } from "react";
import { DemoFrame, Slider, Choice, Readout, Readouts, Plot, Points, Legend } from "./kit";
import { mulberry32, randomNormal, randomUniform, correlation, fmt } from "./stats";
import type { DemoProps } from "./index";

type Shape = "linear" | "parabola" | "outlier" | "clusters";

const SHAPES: readonly { value: Shape; label: string }[] = [
  { value: "linear", label: "Straight cloud" },
  { value: "parabola", label: "Parabola" },
  { value: "outlier", label: "Line + outlier" },
  { value: "clusters", label: "Two clusters" },
];

// A fixed seed, not a fresh one from the clock, is what makes a reload show
// the same cloud you left behind. Every builder below starts a new generator
// from this seed, so the picture depends only on the controls, not on how
// many times you have nudged them.
const SEED = 20260921;
const N = 40;

type ScatterData = {
  xs: number[];
  ys: number[];
  /** A single point drawn apart from the rest, for the outlier shape. */
  highlight?: { x: number; y: number };
  /** Coloured subsets, for the clusters shape. */
  groups?: { xs: number[]; ys: number[]; colour: string }[];
};

function buildLinear(r: number): ScatterData {
  const rng = mulberry32(SEED);
  const xs: number[] = [];
  const ys: number[] = [];
  for (let i = 0; i < N; i += 1) {
    const x = randomNormal(rng);
    const y = r * x + Math.sqrt(Math.max(0, 1 - r * r)) * randomNormal(rng);
    xs.push(x);
    ys.push(y);
  }
  return { xs, ys };
}

function buildParabola(r: number): ScatterData {
  const rng = mulberry32(SEED);
  const xs: number[] = [];
  const ys: number[] = [];
  for (let i = 0; i < N; i += 1) {
    const x = randomUniform(rng, -1, 1);
    // The curvature term dominates the linear term at every setting of r, so
    // the sample r stays small across the whole slider. The relationship is
    // total dependence — y is almost exactly a function of x — yet Pearson's
    // r, which only sees straight-line association, barely notices it.
    const y = x * x + 0.18 * r * x + randomNormal(rng, 0, 0.05);
    xs.push(x);
    ys.push(y);
  }
  return { xs, ys };
}

function buildOutlier(r: number): ScatterData {
  const rng = mulberry32(SEED);
  const xs: number[] = [];
  const ys: number[] = [];
  for (let i = 0; i < N - 1; i += 1) {
    const x = randomNormal(rng);
    const y = r * x + Math.sqrt(Math.max(0, 1 - r * r)) * randomNormal(rng, 0, 0.4);
    xs.push(x);
    ys.push(y);
  }
  // One leverage point, fixed in place, far along the positive diagonal. It
  // reinforces a positive trend and works against a negative one, so as you
  // slide r from -1 to 1 the same point switches from inflating the
  // correlation to collapsing it.
  xs.push(2.6);
  ys.push(2.6);
  return { xs, ys, highlight: { x: 2.6, y: 2.6 } };
}

function buildClusters(r: number): ScatterData {
  const rng = mulberry32(SEED);
  const perCluster = 15;
  // The separation between the two clusters grows with the size of the
  // target, and its direction follows the target's sign. Inside each
  // cluster the noise is independent in x and y, so there is no genuine
  // relationship there at all — any correlation you read off is an artefact
  // of the grouping, not of anything happening within a group.
  const distance = 0.8 + 1.6 * Math.abs(r);
  const direction = r >= 0 ? 1 : -1;
  const a = { xs: [] as number[], ys: [] as number[], colour: "var(--color-tier-500)" };
  const b = { xs: [] as number[], ys: [] as number[], colour: "var(--color-ink-300)" };
  for (let i = 0; i < perCluster; i += 1) {
    a.xs.push(-distance + randomNormal(rng, 0, 0.35));
    a.ys.push(-direction * distance + randomNormal(rng, 0, 0.35));
    b.xs.push(distance + randomNormal(rng, 0, 0.35));
    b.ys.push(direction * distance + randomNormal(rng, 0, 0.35));
  }
  return { xs: [...a.xs, ...b.xs], ys: [...a.ys, ...b.ys], groups: [a, b] };
}

function paddedDomain(values: readonly number[]): [number, number] {
  const lo = Math.min(...values);
  const hi = Math.max(...values);
  const span = Math.max(hi - lo, 0.6);
  return [lo - span * 0.15, hi + span * 0.15];
}

const LESSON: Record<Shape, string> = {
  linear: "Nothing to catch — the cloud really is straight.",
  parabola: "The whole curve. r only reads the flat, linear part of it.",
  outlier: "One point is steering r for the entire sample.",
  clusters: "Two blobs with no relationship inside either one.",
};

export default function CorrelationScatter({ caption }: DemoProps) {
  const [r, setR] = useState(0.7);
  const [shape, setShape] = useState<Shape>("linear");

  const data = useMemo<ScatterData>(() => {
    if (shape === "linear") return buildLinear(r);
    if (shape === "parabola") return buildParabola(r);
    if (shape === "outlier") return buildOutlier(r);
    return buildClusters(r);
  }, [shape, r]);

  const sampleR = correlation(data.xs, data.ys);
  const xDomain = useMemo(() => paddedDomain(data.xs), [data]);
  const yDomain = useMemo(() => paddedDomain(data.ys), [data]);
  const points = data.xs.map((x, i) => [x, data.ys[i]] as const);

  return (
    <DemoFrame
      title="What a correlation of r actually looks like"
      caption={caption}
      controls={
        <>
          <Slider
            label="Target correlation r"
            value={r}
            min={-1}
            max={1}
            step={0.05}
            format={(v) => fmt(v, 2)}
            onChange={setR}
          />
          <Choice label="Shape" value={shape} options={SHAPES} onChange={setShape} />
        </>
      }
    >
      <Plot xDomain={xDomain} yDomain={yDomain} xLabel="x" yLabel="y">
        {() => (
          <>
            {data.groups ? (
              data.groups.map((g, i) => (
                <Points key={i} points={g.xs.map((x, j) => [x, g.ys[j]] as const)} fill={g.colour} />
              ))
            ) : (
              <Points points={points} />
            )}
            {data.highlight && (
              <Points
                points={[[data.highlight.x, data.highlight.y]]}
                r={5.5}
                fill="var(--color-bad-500)"
              />
            )}
          </>
        )}
      </Plot>
      {shape === "clusters" && (
        <Legend
          items={[
            { label: "Cluster A", colour: "var(--color-tier-500)" },
            { label: "Cluster B", colour: "var(--color-ink-300)" },
          ]}
        />
      )}
      {shape === "outlier" && (
        <Legend
          items={[
            { label: "The rest of the sample", colour: "var(--color-tier-400)" },
            { label: "The one far point", colour: "var(--color-bad-500)" },
          ]}
        />
      )}
      <Readouts>
        <Readout label="Target r" value={fmt(r, 2)} />
        <Readout label="Sample r" value={fmt(sampleR, 2)} tone="tier" />
        <Readout label="Points" value={data.xs.length} />
        <Readout label="What r misses here" value={LESSON[shape]} />
      </Readouts>
    </DemoFrame>
  );
}
