import { useState, type ReactNode } from "react";

import Markdown from "./Markdown";
import type { Problem, Problems as TierProblems } from "../lib/api";

const LETTERS = "ABCDE";

type Part = "hint" | "answer" | "solution";

/** Extra controls for one problem's card, such as a student's own status for it. */
export type ProblemFooter = (kind: "classwork" | "homework", index: number) => ReactNode;

/**
 * The classwork and homework at the end of a tier.
 *
 * Classwork is solved in full, the way a teacher works it at the board, so
 * each problem opens straight onto its answer and working. Homework is the
 * reader's to attempt first, so the hint, the answer, and the working open
 * one at a time: a reader can check a number without reading how to get it.
 */
export default function Problems({ problems, footer }: { problems: TierProblems; footer?: ProblemFooter }) {
  return (
    <>
      <ProblemSet
        id="classwork"
        title="Classwork"
        lead="Worked in full. Try each one on paper before you open the solution."
        problems={problems.classwork}
        parts={["solution"]}
        footer={footer && ((index) => footer("classwork", index))}
      />
      <ProblemSet
        id="homework"
        title="Homework"
        lead="Attempt each one on paper first. Check your answer, and read the working only if you need it."
        problems={problems.homework}
        parts={["hint", "answer", "solution"]}
        footer={footer && ((index) => footer("homework", index))}
      />
    </>
  );
}

function ProblemSet({
  id,
  title,
  lead,
  problems,
  parts,
  footer,
}: {
  id: string;
  title: string;
  lead: string;
  problems: Problem[];
  parts: Part[];
  footer?: (index: number) => ReactNode;
}) {
  if (problems.length === 0) return null;
  return (
    <section id={id} className="mt-14 scroll-mt-16 border-t border-rule pt-8" aria-labelledby={`${id}-title`}>
      <div className="mb-1 flex items-baseline gap-3">
        <h2 id={`${id}-title`} className="min-w-0 flex-1 font-serif text-[1.4rem] font-semibold text-ink">
          {title}
        </h2>
        <span className="text-[12.5px] tabular-nums text-ink-4">
          {problems.length} {problems.length === 1 ? "problem" : "problems"}
        </span>
      </div>
      <p className="mb-5 text-[14px] text-ink-3">{lead}</p>
      <ol className="space-y-4">
        {problems.map((problem, index) => (
          <ProblemCard key={index} n={index + 1} problem={problem} parts={parts} footer={footer?.(index)} />
        ))}
      </ol>
    </section>
  );
}

function ProblemCard({ n, problem, parts, footer }: { n: number; problem: Problem; parts: Part[]; footer?: ReactNode }) {
  const [open, setOpen] = useState<Set<Part>>(new Set());
  const offered = parts.filter((part) => part !== "hint" || problem.hint);

  function toggle(part: Part) {
    setOpen((current) => {
      const next = new Set(current);
      if (next.has(part)) next.delete(part);
      else next.add(part);
      return next;
    });
  }

  // Classwork's one control opens the answer and the working together.
  const showAnswer = open.has("answer") || (!parts.includes("answer") && open.has("solution"));

  return (
    <li className={`card px-4 py-4 sm:px-5 ${open.size > 0 ? "is-open" : ""}`}>
      <div className="flex items-baseline gap-3">
        <span className="w-5 shrink-0 text-[12.5px] tabular-nums text-ink-4">{n}</span>
        <h3 className="min-w-0 flex-1 font-serif text-[1.08rem] font-semibold leading-snug text-ink">
          <Markdown variant="inline">{problem.title}</Markdown>
        </h3>
      </div>

      <div className="mt-2 pl-8 text-[0.98rem] leading-relaxed text-ink-2">
        <Markdown variant="plain">{problem.problem}</Markdown>
        {problem.choices.length > 0 && (
          <ol className="mt-3 space-y-1.5">
            {problem.choices.map((choice, index) => (
              <li key={index} className="flex gap-2.5">
                <span className="w-4 shrink-0 font-sans text-[12.5px] font-semibold text-ink-3">
                  {LETTERS[index]}.
                </span>
                <span className="min-w-0 flex-1">
                  <Markdown variant="inline">{choice}</Markdown>
                </span>
              </li>
            ))}
          </ol>
        )}
      </div>

      <div className="mt-3 flex flex-wrap gap-2 pl-8">
        {offered.map((part) => (
          <button
            key={part}
            type="button"
            onClick={() => toggle(part)}
            aria-expanded={open.has(part)}
            className="btn btn-ghost min-h-8! px-2.5! shadow-[inset_0_0_0_1px_var(--rule-strong)]"
          >
            {open.has(part) ? "Hide" : "Show"} {part}
          </button>
        ))}
      </div>

      {open.has("hint") && problem.hint && (
        <Reveal label="Hint">
          <Markdown variant="plain">{problem.hint}</Markdown>
        </Reveal>
      )}
      {showAnswer && (
        <Reveal label="Answer">
          <Markdown variant="plain">{problem.answer}</Markdown>
        </Reveal>
      )}
      {open.has("solution") && (
        <Reveal label="Solution">
          <Markdown variant="plain">{problem.solution}</Markdown>
        </Reveal>
      )}
      {footer && <div className="mt-3 border-t border-rule pt-3 sm:pl-8">{footer}</div>}
    </li>
  );
}

function Reveal({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="fade-in mt-3 ml-8 border-t border-rule pt-3 text-[0.97rem] leading-relaxed text-ink-2">
      <p className="mb-1 font-sans text-[12px] font-semibold text-ink-3">{label}</p>
      {children}
    </div>
  );
}
