import { useState } from "react";
import {
  Action,
  Actions,
  Bars,
  Choice,
  Curve,
  DemoFrame,
  Legend,
  Plot,
  Readout,
  Readouts,
  useWhenPrinted,
} from "./kit";
import { fmt, mulberry32, type Rng } from "./stats";
import type { DemoProps } from "./index";

type DiceMode = "one" | "two";

// A fixed seed, so the sequence of rolls a reader gets after "Reset" is the
// same sequence they got on the last reload.
const SEED = 2026_09_21;

/** The faces a die (or a sum of two) can land on. */
function faces(mode: DiceMode): number[] {
  return mode === "one" ? [1, 2, 3, 4, 5, 6] : [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12];
}

/** The true probability of a face, exact, not estimated. */
function trueProbability(face: number, mode: DiceMode): number {
  if (mode === "one") return 1 / 6;
  // A sum of two dice is a triangle: there are 6 ways to make 7, and one
  // fewer way for each step you move away from it.
  return (6 - Math.abs(7 - face)) / 36;
}

function rollDie(rng: Rng): number {
  return 1 + Math.floor(rng() * 6);
}

export default function DiceAndFrequencies({ caption }: DemoProps) {
  const [mode, setMode] = useState<DiceMode>("one");
  const [rng, setRng] = useState<Rng>(() => mulberry32(SEED));
  const [counts, setCounts] = useState<number[]>(() => faces("one").map(() => 0));

  const faceList = faces(mode);
  const totalRolls = counts.reduce((a, b) => a + b, 0);

  function roll(times: number) {
    // A fresh array each time: the plot re-renders from a new reference, it
    // never finds out about a mutation to the old one.
    const next = [...counts];
    for (let i = 0; i < times; i += 1) {
      const value = mode === "one" ? rollDie(rng) : rollDie(rng) + rollDie(rng);
      next[faceList.indexOf(value)] += 1;
    }
    setCounts(next);
  }
  useWhenPrinted(() => roll(600));

  function reset(nextMode: DiceMode = mode) {
    setMode(nextMode);
    setRng(() => mulberry32(SEED));
    setCounts(faces(nextMode).map(() => 0));
  }

  const relFreq = faceList.map((_, i) => (totalRolls ? counts[i] / totalRolls : 0));
  const trueProbs = faceList.map((f) => trueProbability(f, mode));
  const maxGap = totalRolls
    ? Math.max(...relFreq.map((r, i) => Math.abs(r - trueProbs[i])))
    : Number.NaN;
  const yMax = Math.max(0.35, ...relFreq, ...trueProbs) * 1.15;

  return (
    <DemoFrame
      title="Rolling dice until the frequencies settle"
      caption={caption}
      controls={
        <>
          <Choice
            label="What you roll"
            value={mode}
            options={[
              { value: "one", label: "1 die" },
              { value: "two", label: "2 dice, summed" },
            ]}
            onChange={(value) => reset(value)}
          />
          <Actions>
            <Action onClick={() => roll(1)}>Roll 1</Action>
            <Action onClick={() => roll(10)}>Roll 10</Action>
            <Action onClick={() => roll(100)}>Roll 100</Action>
            <Action tone="quiet" onClick={() => reset()}>
              Reset
            </Action>
          </Actions>
        </>
      }
    >
      <Plot
        xDomain={[faceList[0] - 0.5, faceList[faceList.length - 1] + 0.5]}
        yDomain={[0, yMax]}
        xLabel={mode === "one" ? "face" : "sum of two faces"}
        yLabel="probability"
      >
        {() => (
          <>
            <Bars
              bins={faceList.map((f, i) => ({ x0: f - 0.4, x1: f + 0.4, y: relFreq[i] }))}
            />
            <Curve
              points={faceList.map((f): [number, number] => [f, trueProbability(f, mode)])}
              stroke="var(--ink-3)"
              dashed
            />
          </>
        )}
      </Plot>
      <Legend
        items={[
          { label: "relative frequency", colour: "var(--tier)" },
          { label: "true probability", colour: "var(--ink-3)", dashed: true },
        ]}
      />
      <Readouts>
        <Readout label="Rolls" value={totalRolls} />
        <Readout
          label="Largest gap"
          value={fmt(maxGap)}
          hint="biggest |frequency − true probability|"
          tone={totalRolls > 0 && maxGap < 0.02 ? "good" : "plain"}
        />
      </Readouts>
      <p className="mt-3 text-[13px] leading-snug text-ink-3">
        Roll more, and the bars creep toward the dashed line, but they never land on it. The gap
        shrinks on average, not on every roll, and it never quite reaches zero.
      </p>
    </DemoFrame>
  );
}
