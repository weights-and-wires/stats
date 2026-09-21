/**
 * The log-likelihood, and how sharply it bends at its peak.
 *
 * A bigger sample does not just move the maximum closer to the truth: it
 * narrows the curve around that maximum, because every extra observation
 * adds its own curvature. The two families below have log-likelihoods you
 * can differentiate by hand, so this demo compares the curve's own second
 * derivative at the maximum against the Fisher information the theory
 * predicts for a sample of that size, rather than asking you to trust either
 * number on its own.
 */
import { useState } from "react";
import { DemoFrame, Slider, Choice, Readouts, Readout, Plot, Curve, Rule } from "./kit";
import { mulberry32, randomBernoulli, randomExponential, linspace, fmt, type Rng } from "./stats";
import type { DemoProps } from "./index";

const FAMILIES = [
  { value: "bernoulli", label: "Bernoulli (coin bias)" },
  { value: "exponential", label: "Exponential (rate)" },
] as const;
type Family = (typeof FAMILIES)[number]["value"];

// The true parameter each family draws from, fixed so the picture is about n
// sharpening the curve, not about wherever the reader last left a slider.
const TRUE_THETA: Record<Family, number> = { bernoulli: 0.3, exponential: 1.5 };

function drawSample(rng: Rng, family: Family, n: number): number[] {
  const theta = TRUE_THETA[family];
  return Array.from({ length: n }, () =>
    family === "bernoulli" ? randomBernoulli(rng, theta) : randomExponential(rng, theta),
  );
}

type Fit = {
  mle: number;
  logLik: (theta: number) => number;
  curvature: number;
  fisherInfo: number;
  domain: [number, number];
};

/**
 * The log-likelihood and its curvature for one family.
 *
 * Bernoulli(θ): ℓ(θ) = k·log θ + (n − k)·log(1 − θ), where k counts the
 * successes. Its maximum sits at θ̂ = k/n, and substituting k = nθ̂ collapses
 * the second derivative to −ℓ''(θ̂) = n / (θ̂(1 − θ̂)).
 *
 * Exponential(θ): ℓ(θ) = n·log θ − θ·Σxᵢ. Its maximum sits at θ̂ = n/Σxᵢ, and
 * −ℓ''(θ̂) = n / θ̂².
 *
 * Both curvatures below are that algebra, not a numerical derivative, so
 * they are exact for the sample drawn.
 */
function fit(family: Family, sample: readonly number[]): Fit {
  const n = sample.length;
  if (family === "bernoulli") {
    const k = sample.reduce((total, x) => total + x, 0);
    const mle = Math.min(0.999, Math.max(0.001, k / n));
    return {
      mle,
      logLik: (theta) => k * Math.log(theta) + (n - k) * Math.log(1 - theta),
      curvature: n / (mle * (1 - mle)),
      fisherInfo: n / (TRUE_THETA.bernoulli * (1 - TRUE_THETA.bernoulli)),
      domain: [0.001, 0.999],
    };
  }
  const sumX = sample.reduce((total, x) => total + x, 0);
  const mle = n / sumX;
  const domainMax = Math.max(mle, TRUE_THETA.exponential) * 2.5;
  return {
    mle,
    logLik: (theta) => n * Math.log(theta) - theta * sumX,
    curvature: n / (mle * mle),
    fisherInfo: n / (TRUE_THETA.exponential * TRUE_THETA.exponential),
    domain: [0.01, domainMax],
  };
}

export default function LikelihoodCurve({ caption }: DemoProps) {
  const [rng] = useState<Rng>(() => mulberry32(7));
  const [family, setFamily] = useState<Family>("bernoulli");
  const [n, setN] = useState(20);
  const [sample, setSample] = useState<number[]>(() => drawSample(rng, "bernoulli", 20));

  function handleFamily(next: Family) {
    setFamily(next);
    setSample(drawSample(rng, next, n));
  }
  function handleN(next: number) {
    setN(next);
    setSample(drawSample(rng, family, next));
  }

  const { mle, logLik, curvature, fisherInfo, domain } = fit(family, sample);
  const peak = logLik(mle);
  const curve = linspace(domain[0], domain[1], 160).map(
    (theta): [number, number] => [theta, logLik(theta) - peak],
  );

  return (
    <DemoFrame
      title="The log-likelihood and its curvature"
      caption={caption}
      controls={
        <>
          <Choice label="Family" value={family} options={FAMILIES} onChange={handleFamily} />
          <Slider
            label="Sample size (n)"
            value={n}
            min={5}
            max={500}
            step={5}
            onChange={handleN}
          />
        </>
      }
    >
      <Plot xDomain={domain} yDomain={[-10, 0.6]} xLabel="θ" yLabel="log-likelihood − max">
        {() => (
          <>
            <Curve points={curve} stroke="var(--color-tier-500)" />
            <Rule x={mle} label="θ̂" colour="var(--color-tier-500)" dashed={false} />
            <Rule x={TRUE_THETA[family]} label="true θ" colour="var(--color-ink-300)" />
          </>
        )}
      </Plot>
      <Readouts>
        <Readout label="MLE (θ̂)" value={fmt(mle, 3)} tone="tier" />
        <Readout label="True θ" value={fmt(TRUE_THETA[family], 3)} />
        <Readout label="Observed curvature" value={fmt(curvature, 1)} hint="−ℓ''(θ̂)" />
        <Readout label="Fisher information" value={fmt(fisherInfo, 1)} hint="n · I(true θ)" />
      </Readouts>
    </DemoFrame>
  );
}
