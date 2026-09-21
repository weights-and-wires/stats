/**
 * Power and the two error types behind a test of a normal mean.
 *
 * A test sets one sampling distribution of X̄ against another: the null,
 * centred at zero, and the alternative, centred at the true effect. The
 * critical value cuts both of them at the same point, and the two shaded
 * areas are exactly what the error rates mean — the null's own tail beyond
 * that point, and the alternative's mass that never reaches it. Nothing here
 * is simulated. Both curves and both areas come straight from the normal
 * formulas, so what you see is the arithmetic itself, not a picture of it.
 */
import { useState } from "react";
import {
  DemoFrame,
  Slider,
  Toggle,
  Readouts,
  Readout,
  Plot,
  Curve,
  Rule,
  Legend,
} from "./kit";
import { normalPdf, normalCdf, normalQuantile, linspace, fmt } from "./stats";
import type { DemoProps } from "./index";

const SIGMA = 1; // Population standard deviation, fixed so only n moves the standard error.

/** A normal density across `[lo, hi]`, as a curve or a shaded segment. */
function pdfPoints(lo: number, hi: number, mu: number, se: number, count = 120): [number, number][] {
  return linspace(lo, hi, count).map((x): [number, number] => [x, normalPdf(x, mu, se)]);
}

export default function PowerAndP({ caption }: DemoProps) {
  const [delta, setDelta] = useState(1);
  const [n, setN] = useState(20);
  const [alpha, setAlpha] = useState(0.05);
  const [twoSided, setTwoSided] = useState(false);

  const se = SIGMA / Math.sqrt(n);
  const crit = twoSided ? se * normalQuantile(1 - alpha / 2) : se * normalQuantile(1 - alpha);

  // β is the alternative's own mass inside the acceptance region: below the
  // critical value for a one-sided test, or between ±crit for a two-sided one.
  const beta = twoSided
    ? normalCdf(crit, delta, se) - normalCdf(-crit, delta, se)
    : normalCdf(crit, delta, se);
  const power = 1 - beta;

  const xMin = Math.min(-4 * se, delta - 4 * se);
  const xMax = Math.max(4 * se, delta + 4 * se);
  const peak = normalPdf(0, 0, se);

  const nullCurve = pdfPoints(xMin, xMax, 0, se);
  const altCurve = pdfPoints(xMin, xMax, delta, se);
  const typeIRight = pdfPoints(crit, xMax, 0, se);
  const typeILeft = twoSided ? pdfPoints(xMin, -crit, 0, se) : null;
  const typeII = twoSided ? pdfPoints(-crit, crit, delta, se) : pdfPoints(xMin, crit, delta, se);

  return (
    <DemoFrame
      title="The two distributions behind every test"
      caption={caption}
      controls={
        <>
          <Slider
            label="True effect size (δ)"
            value={delta}
            min={0}
            max={2}
            step={0.1}
            format={(v) => fmt(v, 1)}
            onChange={setDelta}
          />
          <Slider label="Sample size (n)" value={n} min={5} max={200} step={1} onChange={setN} />
          <Slider
            label="Significance level (α)"
            value={alpha}
            min={0.01}
            max={0.2}
            step={0.01}
            format={(v) => fmt(v, 2)}
            onChange={setAlpha}
          />
          <Toggle label="Two-sided test" checked={twoSided} onChange={setTwoSided} />
        </>
      }
    >
      <Plot xDomain={[xMin, xMax]} yDomain={[0, peak * 1.15]} xLabel="sample mean" yLabel="density">
        {() => (
          <>
            <Curve
              points={typeIRight}
              stroke="none"
              fill="color-mix(in oklab, var(--color-bad-500) 45%, transparent)"
            />
            {typeILeft && (
              <Curve
                points={typeILeft}
                stroke="none"
                fill="color-mix(in oklab, var(--color-bad-500) 45%, transparent)"
              />
            )}
            <Curve
              points={typeII}
              stroke="none"
              fill="color-mix(in oklab, var(--color-tier-500) 40%, transparent)"
            />
            <Curve points={nullCurve} stroke="var(--color-ink-300)" />
            <Curve points={altCurve} stroke="var(--color-tier-500)" />
            <Rule x={crit} label="crit" />
            {twoSided && <Rule x={-crit} label="crit" />}
          </>
        )}
      </Plot>
      <Legend
        items={[
          { label: "Null (μ = 0)", colour: "var(--color-ink-300)" },
          { label: "Alternative (μ = δ)", colour: "var(--color-tier-500)" },
          { label: "Type I error (α)", colour: "var(--color-bad-500)" },
          { label: "Type II error (β)", colour: "var(--color-tier-500)" },
        ]}
      />
      <Readouts>
        <Readout label="Critical value" value={twoSided ? `±${fmt(crit)}` : fmt(crit)} />
        <Readout label="α (shaded red)" value={fmt(alpha)} tone="bad" />
        <Readout label="β (Type II)" value={fmt(beta)} />
        <Readout label="Power (1 − β)" value={fmt(power)} tone="good" />
      </Readouts>
    </DemoFrame>
  );
}
