/**
 * What ninety-five per cent confidence actually counts.
 *
 * A confidence interval is random; the parameter it tries to trap is not.
 * Each click draws fresh samples, builds an interval from each at the chosen
 * level, and stacks them as horizontal bars against a true mean that never
 * moves. Watch the bars jump from draw to draw while the rule stays put, and
 * watch the running coverage settle near the nominal level over many draws —
 * that convergence, not any single interval, is what "95% confidence" means.
 */
import { useState } from "react";
import {
  DemoFrame,
  Slider,
  Choice,
  Actions,
  Action,
  Readouts,
  Readout,
  Plot,
  Rule,
  useScales,
  useWhenPrinted,
} from "./kit";
import { mulberry32, randomNormal, mean, normalQuantile, fmt, type Rng } from "./stats";
import type { DemoProps } from "./index";

const TRUE_MU = 0; // The parameter every interval tries, and mostly fails, to miss.
const SIGMA = 1; // Known population standard deviation, so the margin needs no estimated variance.
const MAX_SHOWN = 60; // Older draws still count toward the running coverage; they just scroll off the picture.

type Interval = { lo: number; hi: number; sampleMean: number; covers: boolean };

const LEVELS = [
  { value: "0.8", label: "80%" },
  { value: "0.9", label: "90%" },
  { value: "0.95", label: "95%" },
  { value: "0.99", label: "99%" },
] as const;

function IntervalRow({ interval, y }: { interval: Interval; y: number }) {
  const { sx, sy } = useScales();
  const colour = interval.covers ? "var(--good)" : "var(--bad)";
  return (
    <g>
      <line
        x1={sx(interval.lo)}
        x2={sx(interval.hi)}
        y1={sy(y)}
        y2={sy(y)}
        stroke={colour}
        strokeWidth={2}
      />
      <circle cx={sx(interval.sampleMean)} cy={sy(y)} r={2} fill={colour} />
    </g>
  );
}

export default function ConfidenceCoverage({ caption }: DemoProps) {
  const [rng] = useState<Rng>(() => mulberry32(2024));
  const [n, setN] = useState(20);
  const [level, setLevel] = useState<"0.8" | "0.9" | "0.95" | "0.99">("0.95");
  const [intervals, setIntervals] = useState<Interval[]>([]);
  const [totalDrawn, setTotalDrawn] = useState(0);
  const [totalCovering, setTotalCovering] = useState(0);

  const confidenceLevel = Number(level);

  function reset() {
    setIntervals([]);
    setTotalDrawn(0);
    setTotalCovering(0);
  }

  function drawMore(count: number) {
    const margin = (SIGMA / Math.sqrt(n)) * normalQuantile(1 - (1 - confidenceLevel) / 2);
    const fresh: Interval[] = [];
    for (let i = 0; i < count; i += 1) {
      const sample = Array.from({ length: n }, () => randomNormal(rng, TRUE_MU, SIGMA));
      const sampleMean = mean(sample);
      const lo = sampleMean - margin;
      const hi = sampleMean + margin;
      fresh.push({ lo, hi, sampleMean, covers: lo <= TRUE_MU && TRUE_MU <= hi });
    }
    setIntervals((prev) => [...prev, ...fresh].slice(-MAX_SHOWN));
    setTotalDrawn((prev) => prev + count);
    setTotalCovering((prev) => prev + fresh.filter((iv) => iv.covers).length);
  }
  useWhenPrinted(() => drawMore(100));

  const lo = intervals.length
    ? Math.min(...intervals.map((iv) => iv.lo), TRUE_MU)
    : TRUE_MU - 1;
  const hi = intervals.length
    ? Math.max(...intervals.map((iv) => iv.hi), TRUE_MU)
    : TRUE_MU + 1;
  const pad = (hi - lo) * 0.1 || 0.5;
  const coveragePct = totalDrawn ? (100 * totalCovering) / totalDrawn : Number.NaN;
  const nominalPct = confidenceLevel * 100;

  return (
    <DemoFrame
      title="What ninety-five per cent confidence counts"
      caption={caption}
      controls={
        <>
          <Slider
            label="Sample size (n)"
            value={n}
            min={5}
            max={100}
            step={1}
            onChange={(v) => {
              setN(v);
              reset();
            }}
          />
          <Choice
            label="Confidence level"
            value={level}
            options={LEVELS}
            onChange={(v) => {
              setLevel(v);
              reset();
            }}
          />
          <Actions>
            <Action onClick={() => drawMore(1)}>Draw 1 more sample</Action>
            <Action onClick={() => drawMore(20)}>Draw 20 more samples</Action>
            <Action onClick={() => drawMore(100)}>Draw 100 more samples</Action>
            <Action tone="quiet" onClick={reset}>
              Reset
            </Action>
          </Actions>
        </>
      }
    >
      <Plot
        xDomain={[lo - pad, hi + pad]}
        yDomain={[0, Math.max(intervals.length, 10)]}
        xLabel="sample mean"
        yLabel="draw order"
        yTicks={2}
        tickFormat={(v, axis) => (axis === "y" ? String(Math.round(v)) : fmt(v, 2))}
      >
        {() => (
          <>
            {intervals.map((interval, i) => (
              <IntervalRow key={i} interval={interval} y={i + 0.5} />
            ))}
            <Rule x={TRUE_MU} label="true μ" colour="var(--tier)" dashed={false} />
          </>
        )}
      </Plot>
      <Readouts>
        <Readout label="Intervals drawn" value={totalDrawn} />
        <Readout label="Covering true μ" value={totalCovering} />
        <Readout
          label="Running coverage"
          value={Number.isNaN(coveragePct) ? "—" : `${fmt(coveragePct, 1)}%`}
          tone={
            Number.isNaN(coveragePct)
              ? "plain"
              : Math.abs(coveragePct - nominalPct) < 10
                ? "good"
                : "bad"
          }
        />
        <Readout label="Nominal level" value={`${fmt(nominalPct, 0)}%`} tone="tier" />
      </Readouts>
    </DemoFrame>
  );
}
