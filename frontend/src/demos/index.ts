/**
 * The demo registry.
 *
 * A chapter places a demo with a fenced ```demo block holding `{"id": ...}`,
 * and `components/Markdown.tsx` looks the id up here. Every demo is loaded
 * lazily, so a chapter that uses none of them pays nothing for the ones it
 * does not use.
 *
 * `scripts/check_content.py` reads the ids out of this file, so a chapter can
 * never reference a demo that does not exist. Keep the `DEMOS` literal in a
 * shape the script can parse: one `id: { ... }` entry per line group, with the
 * id quoted.
 */

import { lazy, type ComponentType, type LazyExoticComponent } from "react";

export type DemoProps = { caption?: string };

type Entry = {
  /** The heading shown on the demo's frame. */
  title: string;
  Component: LazyExoticComponent<ComponentType<DemoProps>>;
};

export const DEMOS: Record<string, Entry> = {
  "dice-and-frequencies": {
    title: "Rolling dice until the frequencies settle",
    Component: lazy(() => import("./DiceAndFrequencies")),
  },
  "lln-running-mean": {
    title: "A running mean finding its way home",
    Component: lazy(() => import("./LlnRunningMean")),
  },
  "clt-sampler": {
    title: "The sampling distribution of the mean",
    Component: lazy(() => import("./CltSampler")),
  },
  "distribution-explorer": {
    title: "The standard families under parameter sliders",
    Component: lazy(() => import("./DistributionExplorer")),
  },
  "correlation-scatter": {
    title: "What a correlation of r actually looks like",
    Component: lazy(() => import("./CorrelationScatter")),
  },
  "least-squares-line": {
    title: "Least squares, one point at a time",
    Component: lazy(() => import("./LeastSquaresLine")),
  },
  "bayes-updater": {
    title: "A prior meeting its data",
    Component: lazy(() => import("./BayesUpdater")),
  },
  "power-and-p": {
    title: "The two distributions behind every test",
    Component: lazy(() => import("./PowerAndP")),
  },
  "confidence-coverage": {
    title: "What ninety-five per cent confidence counts",
    Component: lazy(() => import("./ConfidenceCoverage")),
  },
  "likelihood-curve": {
    title: "The log-likelihood and its curvature",
    Component: lazy(() => import("./LikelihoodCurve")),
  },
  "multiple-testing": {
    title: "A thousand tests, and two ways to survive them",
    Component: lazy(() => import("./MultipleTesting")),
  },
  "bootstrap-resampler": {
    title: "Resampling your own sample",
    Component: lazy(() => import("./BootstrapResampler")),
  },
  "bias-variance": {
    title: "Fitting harder until it stops helping",
    Component: lazy(() => import("./BiasVariance")),
  },
};

export function getDemo(id: string): Entry | undefined {
  return DEMOS[id];
}
