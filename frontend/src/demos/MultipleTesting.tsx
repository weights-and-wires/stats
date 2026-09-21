/**
 * A thousand tests, and what "significant" stops meaning once you run them.
 *
 * Run one test at the 5% level and a false alarm is a one-in-twenty
 * misfortune. Run a thousand, all truly null, and roughly fifty clear that
 * same bar by chance alone. Bonferroni and Benjamini-Hochberg answer that in
 * different currencies — a bound on the chance of any false alarm, against a
 * bound on the share of your discoveries that are false — and this demo lets
 * you watch both against the plain, uncorrected count.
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
  Curve,
  Points,
  Legend,
} from "./kit";
import { mulberry32, randomNormal, twoSidedP, fmt, type Rng } from "./stats";
import type { DemoProps } from "./index";

type Test = { p: number; isNonNull: boolean };
type Correction = "none" | "bonferroni" | "bh";

const RULES = [
  { value: "none", label: "No correction" },
  { value: "bonferroni", label: "Bonferroni" },
  { value: "bh", label: "Benjamini-Hochberg" },
] as const;

/** A straight segment from `(x0, y0)` to `(x1, y1)`, for a threshold line. */
function seg(x0: number, y0: number, x1: number, y1: number): [number, number][] {
  return [
    [x0, y0],
    [x1, y1],
  ];
}

function generateTests(rng: Rng, m: number, pi1: number, delta: number): Test[] {
  return Array.from({ length: m }, () => {
    const isNonNull = rng() < pi1;
    const z = randomNormal(rng, isNonNull ? delta : 0, 1);
    return { p: twoSidedP(z), isNonNull };
  });
}

/** The largest rank whose p-value clears the Benjamini-Hochberg line, or zero. */
function bhCutoffRank(sortedP: readonly number[], alpha: number): number {
  const m = sortedP.length;
  for (let rank = m; rank >= 1; rank -= 1) {
    if (sortedP[rank - 1] <= (rank / m) * alpha) return rank;
  }
  return 0;
}

export default function MultipleTesting({ caption }: DemoProps) {
  const [rng] = useState<Rng>(() => mulberry32(99));
  const [m, setM] = useState(200);
  const [pi1, setPi1] = useState(0.1);
  const [delta, setDelta] = useState(2);
  const [alpha, setAlpha] = useState(0.05);
  const [rule, setRule] = useState<Correction>("none");
  const [tests, setTests] = useState<Test[]>(() => generateTests(rng, 200, 0.1, 2));

  function regen(nextM = m, nextPi1 = pi1, nextDelta = delta) {
    setTests(generateTests(rng, nextM, nextPi1, nextDelta));
  }

  const sorted = [...tests].sort((a, b) => a.p - b.p);
  const sortedP = sorted.map((t) => t.p);
  const bonferroniThreshold = alpha / m;
  const bhRank = bhCutoffRank(sortedP, alpha);

  const rejected =
    rule === "none"
      ? sortedP.filter((p) => p <= alpha).length
      : rule === "bonferroni"
        ? sortedP.filter((p) => p <= bonferroniThreshold).length
        : bhRank;

  const discovered = sorted.slice(0, rejected);
  const trueDiscoveries = discovered.filter((t) => t.isNonNull).length;
  const falseDiscoveries = rejected - trueDiscoveries;
  const fdp = rejected ? falseDiscoveries / rejected : 0;

  const ranked = sorted.map((t, i) => ({ rank: i + 1, p: t.p, isNonNull: t.isNonNull }));
  const missed = ranked.slice(rejected).map((t): [number, number] => [t.rank, t.p]);
  const trueHits = ranked
    .slice(0, rejected)
    .filter((t) => t.isNonNull)
    .map((t): [number, number] => [t.rank, t.p]);
  const falseHits = ranked
    .slice(0, rejected)
    .filter((t) => !t.isNonNull)
    .map((t): [number, number] => [t.rank, t.p]);

  return (
    <DemoFrame
      title="A thousand tests, and two ways to survive them"
      caption={caption}
      controls={
        <>
          <Slider
            label="Number of tests (m)"
            value={m}
            min={20}
            max={1000}
            step={20}
            onChange={(v) => {
              setM(v);
              regen(v, pi1, delta);
            }}
          />
          <Slider
            label="Fraction truly non-null"
            value={pi1}
            min={0}
            max={0.5}
            step={0.05}
            format={(v) => fmt(v, 2)}
            onChange={(v) => {
              setPi1(v);
              regen(m, v, delta);
            }}
          />
          <Slider
            label="Effect size for non-null tests"
            value={delta}
            min={0.5}
            max={4}
            step={0.25}
            format={(v) => fmt(v, 2)}
            onChange={(v) => {
              setDelta(v);
              regen(m, pi1, v);
            }}
          />
          <Slider
            label="Significance level (α)"
            value={alpha}
            min={0.01}
            max={0.2}
            step={0.01}
            format={(v) => fmt(v, 2)}
            onChange={setAlpha}
          />
          <Choice label="Correction rule" value={rule} options={RULES} onChange={setRule} />
          <Actions>
            <Action tone="quiet" onClick={() => regen()}>
              Draw a new set of tests
            </Action>
          </Actions>
        </>
      }
    >
      <Plot xDomain={[0, m]} yDomain={[0, 1]} xLabel="rank" yLabel="p-value">
        {() => (
          <>
            <Curve points={seg(0, alpha, m, alpha)} stroke="var(--color-ink-400)" dashed />
            <Curve
              points={seg(0, bonferroniThreshold, m, bonferroniThreshold)}
              stroke="var(--color-bad-500)"
              dashed
            />
            <Curve points={seg(0, 0, m, alpha)} stroke="var(--color-tier-500)" width={1.6} />
            <Points points={missed} r={2} fill="var(--color-ink-600)" />
            <Points points={falseHits} r={2.8} fill="var(--color-bad-500)" />
            <Points points={trueHits} r={2.8} fill="var(--color-good-500)" />
          </>
        )}
      </Plot>
      <Legend
        items={[
          { label: "No correction (α)", colour: "var(--color-ink-400)", dashed: true },
          { label: "Bonferroni (α/m)", colour: "var(--color-bad-500)", dashed: true },
          { label: "Benjamini-Hochberg", colour: "var(--color-tier-500)" },
          { label: "True discovery", colour: "var(--color-good-500)" },
          { label: "False discovery", colour: "var(--color-bad-500)" },
        ]}
      />
      <Readouts>
        <Readout label="Discoveries" value={rejected} tone="tier" />
        <Readout label="True discoveries" value={trueDiscoveries} tone="good" />
        <Readout label="False discoveries" value={falseDiscoveries} tone="bad" />
        <Readout label="False discovery proportion" value={fmt(fdp, 3)} />
      </Readouts>
    </DemoFrame>
  );
}
