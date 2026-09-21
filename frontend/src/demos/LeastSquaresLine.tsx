import { useMemo, useState } from "react";
import { DemoFrame, Toggle, Action, Actions, Readout, Readouts, Plot, Curve, Points, Legend } from "./kit";
import { mulberry32, randomUniform, randomNormal, leastSquares, mean, fmt } from "./stats";
import type { DemoProps } from "./index";

// A fixed seed keeps the starting sample identical after a reload, and
// "Reset" below rebuilds it the same way rather than reusing a stored
// reference, so the picture never depends on how many times you have reset.
const SEED = 20260921;

const X_DOMAIN: [number, number] = [-1, 11];
const Y_DOMAIN: [number, number] = [-6, 16];

function buildStartingSample(): [number, number][] {
  const rng = mulberry32(SEED);
  const points: [number, number][] = [];
  for (let i = 0; i < 9; i += 1) {
    const x = randomUniform(rng, 0.5, 9.5);
    const y = 0.7 * x + 1.5 + randomNormal(rng, 0, 1.4);
    points.push([x, y]);
  }
  return points;
}

function clamp(value: number, lo: number, hi: number): number {
  return Math.min(hi, Math.max(lo, value));
}

/** The index of the point nearest `(x, y)`, in domain-normalised distance, or null past a fixed threshold. */
function nearestIndex(points: readonly (readonly [number, number])[], x: number, y: number): number | null {
  const xSpan = X_DOMAIN[1] - X_DOMAIN[0];
  const ySpan = Y_DOMAIN[1] - Y_DOMAIN[0];
  let best: number | null = null;
  let bestDist = Infinity;
  points.forEach(([px, py], i) => {
    const dist = Math.hypot((px - x) / xSpan, (py - y) / ySpan);
    if (dist < bestDist) {
      bestDist = dist;
      best = i;
    }
  });
  return bestDist < 0.06 ? best : null;
}

/**
 * An iteratively reweighted least squares fit, which converges to the line
 * minimising the sum of absolute residuals (the LAD line). Each pass
 * downweights points with a large residual and refits; twenty passes are
 * plenty, because the weights settle well before then and a demo only needs
 * a line that lands in the right place on screen, not to machine precision.
 */
function fitLad(xs: readonly number[], ys: readonly number[]): { slope: number; intercept: number } {
  if (xs.length < 2) return { slope: Number.NaN, intercept: Number.NaN };
  let slope = 0;
  let intercept = mean(ys);
  for (let pass = 0; pass < 20; pass += 1) {
    let sw = 0, swx = 0, swy = 0, swxx = 0, swxy = 0;
    for (let i = 0; i < xs.length; i += 1) {
      const residual = ys[i] - (intercept + slope * xs[i]);
      const w = 1 / Math.max(Math.abs(residual), 1e-3);
      sw += w;
      swx += w * xs[i];
      swy += w * ys[i];
      swxx += w * xs[i] * xs[i];
      swxy += w * xs[i] * ys[i];
    }
    const denom = sw * swxx - swx * swx;
    if (Math.abs(denom) < 1e-9) break;
    slope = (sw * swxy - swx * swy) / denom;
    intercept = (swy - slope * swx) / sw;
  }
  return { slope, intercept };
}

export default function LeastSquaresLine({ caption }: DemoProps) {
  const [points, setPoints] = useState<[number, number][]>(() => buildStartingSample());
  const [dragIndex, setDragIndex] = useState<number | null>(null);
  const [cursor, setCursor] = useState<{ x: number; y: number } | null>(null);
  const [showResiduals, setShowResiduals] = useState(true);
  const [showLad, setShowLad] = useState(false);

  const xs = points.map((p) => p[0]);
  const ys = points.map((p) => p[1]);
  const fit = leastSquares(xs, ys);
  const rss = fit.residuals.reduce((total, e) => total + e * e, 0);
  const ladFit = useMemo(() => (showLad ? fitLad(xs, ys) : null), [showLad, xs, ys]);

  function handlePointer(event: { x: number; y: number; type: "down" | "move" | "up" }) {
    const x = clamp(event.x, X_DOMAIN[0], X_DOMAIN[1]);
    const y = clamp(event.y, Y_DOMAIN[0], Y_DOMAIN[1]);
    setCursor({ x, y });
    if (event.type === "down") {
      setDragIndex(nearestIndex(points, x, y));
    } else if (event.type === "up") {
      setDragIndex(null);
    } else if (event.type === "move" && dragIndex !== null) {
      setPoints(points.map((p, i) => (i === dragIndex ? [x, y] : p)));
    }
  }

  function addPoint() {
    const at = cursor ?? { x: (X_DOMAIN[0] + X_DOMAIN[1]) / 2, y: (Y_DOMAIN[0] + Y_DOMAIN[1]) / 2 };
    setPoints([...points, [at.x, at.y]]);
  }

  function removeLast() {
    if (points.length > 2) setPoints(points.slice(0, -1));
  }

  return (
    <DemoFrame
      title="Least squares, one point at a time"
      caption={caption}
      controls={
        <>
          <Toggle label="Show residual segments" checked={showResiduals} onChange={setShowResiduals} />
          <Toggle
            label="Show the least-absolute-deviations line, for contrast"
            checked={showLad}
            onChange={setShowLad}
          />
          <Actions>
            <Action onClick={addPoint}>Add a point at the pointer</Action>
            <Action tone="quiet" onClick={removeLast}>Remove last point</Action>
            <Action tone="quiet" onClick={() => setPoints(buildStartingSample())}>
              Reset to starting sample
            </Action>
          </Actions>
        </>
      }
    >
      <Plot xDomain={X_DOMAIN} yDomain={Y_DOMAIN} xLabel="x" yLabel="y" onPointer={handlePointer}>
        {(scales) => (
          <>
            {showResiduals &&
              points.map(([x, y], i) => {
                const fitted = fit.intercept + fit.slope * x;
                return (
                  <line
                    key={i}
                    x1={scales.sx(x)}
                    x2={scales.sx(x)}
                    y1={scales.sy(y)}
                    y2={scales.sy(fitted)}
                    stroke="var(--color-bad-500)"
                    strokeWidth={1.3}
                    strokeDasharray="3 2"
                  />
                );
              })}
            <Curve
              points={[
                [X_DOMAIN[0], fit.intercept + fit.slope * X_DOMAIN[0]],
                [X_DOMAIN[1], fit.intercept + fit.slope * X_DOMAIN[1]],
              ]}
              stroke="var(--color-tier-500)"
              width={2.2}
            />
            {ladFit && (
              <Curve
                points={[
                  [X_DOMAIN[0], ladFit.intercept + ladFit.slope * X_DOMAIN[0]],
                  [X_DOMAIN[1], ladFit.intercept + ladFit.slope * X_DOMAIN[1]],
                ]}
                stroke="var(--color-ink-300)"
                dashed
                width={1.6}
              />
            )}
            <Points points={points} />
          </>
        )}
      </Plot>
      {showLad && (
        <Legend
          items={[
            { label: "Least squares", colour: "var(--color-tier-500)" },
            { label: "Least absolute deviations", colour: "var(--color-ink-300)", dashed: true },
          ]}
        />
      )}
      <Readouts>
        <Readout label="Slope" value={fmt(fit.slope, 2)} />
        <Readout label="Intercept" value={fmt(fit.intercept, 2)} />
        <Readout label="R²" value={fmt(fit.r2, 3)} tone="tier" />
        <Readout label="Residual sum of squares" value={fmt(rss, 2)} />
      </Readouts>
    </DemoFrame>
  );
}
