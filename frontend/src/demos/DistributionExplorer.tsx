import { useState } from "react";
import { Bars, Choice, Curve, DemoFrame, Legend, Plot, Readout, Readouts, Rule, Slider } from "./kit";
import {
  betaPdf, binomialPmf, exponentialPdf, fmt, gammaPdf, geometricPmf, linspace, normalPdf,
  poissonPmf, uniformPdf,
} from "./stats";
import type { DemoProps } from "./index";

type Family =
  | "binomial" | "poisson" | "geometric" | "uniform" | "exponential" | "gamma" | "beta" | "normal";

type ParamSpec = { key: "p1" | "p2"; label: string; min: number; max: number; step: number; default: number };
type Stats = { mean: number; variance: number; support: string };

type FamilyConfig = {
  label: string;
  kind: "discrete" | "continuous";
  params: ParamSpec[];
  /** The mean, variance and a human-readable support, together, since the same numbers feed all three. */
  stats: (p1: number, p2: number) => Stats;
  domain: (p1: number, p2: number) => [number, number];
  /** The mass at an integer, or the density at a real, depending on `kind`. */
  value: (x: number, p1: number, p2: number) => number;
};

// Eight families under one shape, so the component below never has to ask
// "which distribution is this" — it only ever asks the config for numbers.
const FAMILIES: Record<Family, FamilyConfig> = {
  binomial: {
    label: "Binomial", kind: "discrete",
    params: [
      { key: "p1", label: "n (trials)", min: 1, max: 40, step: 1, default: 10 },
      { key: "p2", label: "p (success)", min: 0.01, max: 0.99, step: 0.01, default: 0.5 },
    ],
    stats: (n, p) => ({ mean: n * p, variance: n * p * (1 - p), support: `0, 1, …, ${n}` }),
    domain: (n) => [-0.5, n + 0.5],
    value: (x, n, p) => binomialPmf(Math.round(x), n, p),
  },
  poisson: {
    label: "Poisson", kind: "discrete",
    params: [{ key: "p1", label: "λ (rate)", min: 0.2, max: 20, step: 0.2, default: 4 }],
    stats: (lambda) => ({ mean: lambda, variance: lambda, support: "0, 1, 2, …" }),
    domain: (lambda) => [-0.5, Math.max(10, Math.ceil(lambda + 4 * Math.sqrt(lambda))) + 0.5],
    value: (x, lambda) => poissonPmf(Math.round(x), lambda),
  },
  geometric: {
    label: "Geometric", kind: "discrete",
    params: [{ key: "p1", label: "p (success)", min: 0.02, max: 0.95, step: 0.01, default: 0.3 }],
    stats: (p) => ({ mean: 1 / p, variance: (1 - p) / (p * p), support: "1, 2, 3, …" }),
    domain: (p) => [0.5, Math.max(10, Math.ceil(1 / p + 4 * Math.sqrt((1 - p) / (p * p)))) + 0.5],
    value: (x, p) => geometricPmf(Math.round(x), p),
  },
  uniform: {
    label: "Uniform", kind: "continuous",
    params: [
      { key: "p1", label: "a (min)", min: -10, max: 8, step: 0.5, default: 0 },
      { key: "p2", label: "width", min: 0.5, max: 12, step: 0.5, default: 4 },
    ],
    stats: (a, width) => ({ mean: a + width / 2, variance: (width * width) / 12, support: `[${fmt(a)}, ${fmt(a + width)}]` }),
    domain: (a, width) => [a - width * 0.15, a + width * 1.15],
    value: (x, a, width) => uniformPdf(x, a, a + width),
  },
  exponential: {
    label: "Exponential", kind: "continuous",
    params: [{ key: "p1", label: "rate", min: 0.1, max: 5, step: 0.1, default: 1 }],
    stats: (rate) => ({ mean: 1 / rate, variance: 1 / (rate * rate), support: "[0, ∞)" }),
    domain: (rate) => [0, 6 / rate],
    value: (x, rate) => exponentialPdf(x, rate),
  },
  gamma: {
    label: "Gamma", kind: "continuous",
    params: [
      { key: "p1", label: "shape", min: 0.2, max: 10, step: 0.2, default: 2 },
      { key: "p2", label: "rate", min: 0.2, max: 5, step: 0.2, default: 1 },
    ],
    stats: (shape, rate) => ({ mean: shape / rate, variance: shape / (rate * rate), support: "(0, ∞)" }),
    domain: (shape, rate) => [0, shape / rate + (5 * Math.sqrt(shape)) / rate],
    value: (x, shape, rate) => gammaPdf(x, shape, rate),
  },
  beta: {
    label: "Beta", kind: "continuous",
    params: [
      { key: "p1", label: "a", min: 0.2, max: 10, step: 0.2, default: 2 },
      { key: "p2", label: "b", min: 0.2, max: 10, step: 0.2, default: 2 },
    ],
    stats: (a, b) => ({ mean: a / (a + b), variance: (a * b) / ((a + b) * (a + b) * (a + b + 1)), support: "(0, 1)" }),
    domain: () => [0, 1],
    value: (x, a, b) => betaPdf(x, a, b),
  },
  normal: {
    label: "Normal", kind: "continuous",
    params: [
      { key: "p1", label: "μ (mean)", min: -10, max: 10, step: 0.5, default: 0 },
      { key: "p2", label: "σ (sd)", min: 0.2, max: 5, step: 0.2, default: 1 },
    ],
    stats: (mu, sigma) => ({ mean: mu, variance: sigma * sigma, support: "(−∞, ∞)" }),
    domain: (mu, sigma) => [mu - 4 * sigma, mu + 4 * sigma],
    value: (x, mu, sigma) => normalPdf(x, mu, sigma),
  },
};

const FAMILY_ORDER = Object.keys(FAMILIES) as Family[];

function defaultParams(family: Family): { p1: number; p2: number } {
  const specs = FAMILIES[family].params;
  return { p1: specs[0]?.default ?? 0, p2: specs[1]?.default ?? 0 };
}

export default function DistributionExplorer({ caption }: DemoProps) {
  const [family, setFamily] = useState<Family>("normal");
  const [params, setParams] = useState(() => defaultParams("normal"));

  function chooseFamily(next: Family) {
    setFamily(next);
    setParams(defaultParams(next));
  }

  const config = FAMILIES[family];
  const { p1, p2 } = params;
  const domain = config.domain(p1, p2);
  const { mean, variance, support } = config.stats(p1, p2);
  const discrete = config.kind === "discrete";

  let yMax: number;
  let bins: { x0: number; x1: number; y: number }[] = [];
  let curve: [number, number][] = [];
  if (discrete) {
    const lo = Math.ceil(domain[0]);
    const hi = Math.floor(domain[1]);
    const ks: number[] = [];
    for (let k = lo; k <= hi; k += 1) ks.push(k);
    bins = ks.map((k) => ({ x0: k - 0.4, x1: k + 0.4, y: config.value(k, p1, p2) }));
    yMax = Math.max(...bins.map((b) => b.y), 0.01) * 1.2;
  } else {
    curve = linspace(domain[0], domain[1], 200).map((x): [number, number] => [x, config.value(x, p1, p2)]);
    yMax = Math.max(...curve.map(([, y]) => y), 0.01) * 1.2;
  }

  return (
    <DemoFrame
      title="The standard families under parameter sliders"
      caption={caption}
      controls={
        <>
          <Choice
            label="Family"
            value={family}
            options={FAMILY_ORDER.map((value) => ({ value, label: FAMILIES[value].label }))}
            onChange={chooseFamily}
          />
          <div className="flex flex-col gap-3">
            {config.params.map((spec) => (
              <Slider
                key={spec.key}
                label={spec.label}
                value={params[spec.key]}
                min={spec.min}
                max={spec.max}
                step={spec.step}
                onChange={(value) => setParams({ ...params, [spec.key]: value })}
              />
            ))}
          </div>
        </>
      }
    >
      <p className="text-[11px] font-medium uppercase tracking-[0.1em] text-ink-500">
        {discrete ? "Probability mass" : "Probability density"}
      </p>
      <Plot xDomain={domain} yDomain={[0, yMax]} xLabel="x" yLabel={discrete ? "P(X = x)" : "f(x)"}>
        {() => (
          <>
            {discrete ? (
              <Bars bins={bins} />
            ) : (
              <Curve points={curve} fill="color-mix(in oklab, var(--color-tier-500) 18%, transparent)" />
            )}
            <Rule x={mean} label={`μ=${fmt(mean)}`} colour="var(--color-ink-300)" />
          </>
        )}
      </Plot>
      <Legend
        items={[
          { label: discrete ? "mass function (bars)" : "density (curve)", colour: "var(--color-tier-500)" },
          { label: "mean", colour: "var(--color-ink-300)", dashed: true },
        ]}
      />
      <Readouts>
        <Readout label="Mean" value={fmt(mean)} />
        <Readout label="Variance" value={fmt(variance)} />
        <Readout label="SD" value={fmt(Math.sqrt(variance))} />
        <Readout label="Support" value={support} />
      </Readouts>
      <p className="mt-3 text-[12px] leading-snug text-ink-400">
        {discrete
          ? "A discrete family only ever lands on whole values, so its bars sit at isolated points with gaps between them."
          : "A continuous family can land anywhere in its support, so it draws as an unbroken curve rather than separate bars."}
      </p>
    </DemoFrame>
  );
}
