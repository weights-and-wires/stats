import { useMemo, useState } from "react";
import { DemoFrame, Slider, Action, Actions, Readout, Readouts, Plot, Curve, Rule, Legend } from "./kit";
import { mulberry32, betaPdf, linspace, fmt } from "./stats";
import type { Rng } from "./stats";
import type { DemoProps } from "./index";

// A fixed seed means the sequence of flips a reload replays is the same one
// you saw before it, and "Reset flips" starts that same sequence over again
// rather than drawing a new one from the clock.
const SEED = 20260921;
const GRID = linspace(0, 1, 200);

/**
 * The beta distribution has no elementary quantile function, so you build
 * its CDF by summing `betaPdf` over a fixed grid, then read a quantile off
 * by linear interpolation between the two grid points that bracket it. A
 * credible interval on a small plot only needs two or three significant
 * figures, and a few hundred grid points comfortably deliver that without
 * reaching for the incomplete beta function.
 */
function betaQuantiles(a: number, b: number, ps: readonly number[], steps = 500): number[] {
  const dx = 1 / steps;
  const cdf: number[] = [0];
  for (let i = 1; i <= steps; i += 1) {
    const x = Math.min(i * dx, 1 - 1e-6);
    cdf.push(cdf[i - 1] + betaPdf(x, a, b) * dx);
  }
  const total = cdf[steps];
  return ps.map((p) => {
    const target = p * total;
    let i = 0;
    while (i < steps && cdf[i] < target) i += 1;
    const c0 = cdf[Math.max(0, i - 1)];
    const c1 = cdf[i];
    const t = c1 === c0 ? 0 : (target - c0) / (c1 - c0);
    const x0 = Math.max(0, i - 1) * dx;
    const x1 = i * dx;
    return Math.max(0, Math.min(1, x0 + t * (x1 - x0)));
  });
}

export default function BayesUpdater({ caption }: DemoProps) {
  const [priorA, setPriorA] = useState(2);
  const [priorB, setPriorB] = useState(2);
  const [trueP, setTrueP] = useState(0.5);
  const [successes, setSuccesses] = useState(0);
  const [failures, setFailures] = useState(0);
  const [rng, setRng] = useState<Rng>(() => mulberry32(SEED));

  function flip(times: number) {
    let heads = 0;
    let tails = 0;
    for (let i = 0; i < times; i += 1) {
      if (rng() < trueP) heads += 1;
      else tails += 1;
    }
    setSuccesses((s) => s + heads);
    setFailures((f) => f + tails);
  }

  function reset() {
    setSuccesses(0);
    setFailures(0);
    setRng(() => mulberry32(SEED));
  }

  const postA = priorA + successes;
  const postB = priorB + failures;

  const priorCurve = useMemo(
    () => GRID.map((x) => [x, betaPdf(x, priorA, priorB)] as const),
    [priorA, priorB],
  );
  const postCurve = useMemo(
    () => GRID.map((x) => [x, betaPdf(x, postA, postB)] as const),
    [postA, postB],
  );
  const yMax = useMemo(() => {
    const peak = Math.max(...priorCurve.map(([, y]) => y), ...postCurve.map(([, y]) => y));
    return Math.max(1, peak * 1.15);
  }, [priorCurve, postCurve]);

  const postMean = postA / (postA + postB);
  const [lo, hi] = useMemo(() => betaQuantiles(postA, postB, [0.025, 0.975]), [postA, postB]);

  return (
    <DemoFrame
      title="A prior meeting its data"
      caption={caption}
      controls={
        <>
          <Slider label="Prior a" value={priorA} min={1} max={20} step={0.5} onChange={setPriorA} />
          <Slider label="Prior b" value={priorB} min={1} max={20} step={0.5} onChange={setPriorB} />
          <Slider
            label="True bias of the coin, p"
            value={trueP}
            min={0}
            max={1}
            step={0.01}
            format={(v) => fmt(v, 2)}
            onChange={setTrueP}
          />
          <Actions>
            <Action onClick={() => flip(1)}>Flip once</Action>
            <Action onClick={() => flip(10)}>Flip 10 times</Action>
            <Action onClick={() => flip(50)}>Flip 50 times</Action>
            <Action tone="quiet" onClick={reset}>
              Reset flips
            </Action>
          </Actions>
        </>
      }
    >
      <Plot xDomain={[0, 1]} yDomain={[0, yMax]} xLabel="bias, p" yLabel="density">
        {() => (
          <>
            <Curve points={priorCurve} stroke="var(--color-ink-400)" dashed width={1.6} />
            <Curve points={postCurve} stroke="var(--color-tier-500)" width={2.2} />
            <Rule x={trueP} label={`true p = ${fmt(trueP, 2)}`} colour="var(--color-bad-500)" />
          </>
        )}
      </Plot>
      <Legend
        items={[
          { label: "Prior", colour: "var(--color-ink-400)", dashed: true },
          { label: "Posterior", colour: "var(--color-tier-500)" },
          { label: "True bias", colour: "var(--color-bad-500)", dashed: true },
        ]}
      />
      <Readouts>
        <Readout label="Flips" value={successes + failures} />
        <Readout label="Heads" value={successes} />
        <Readout label="Posterior mean" value={fmt(postMean, 3)} tone="tier" />
        <Readout label="95% credible interval" value={`[${fmt(lo, 2)}, ${fmt(hi, 2)}]`} />
      </Readouts>
    </DemoFrame>
  );
}
