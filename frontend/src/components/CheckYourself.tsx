import { useState } from "react";

import Markdown from "./Markdown";
import type { Question } from "../lib/api";

/**
 * The self-check questions at the end of a tier.
 *
 * Each answer stays hidden until the reader asks for it, because a visible
 * answer is one a reader reads instead of thinking. The answers are complete
 * rather than hints, so a reader who gets one wrong learns the right answer
 * here and does not have to hunt back through the chapter.
 */
export default function CheckYourself({ questions }: { questions: Question[] }) {
  const [open, setOpen] = useState<Set<number>>(new Set());

  if (questions.length === 0) return null;

  function toggle(index: number) {
    setOpen((current) => {
      const next = new Set(current);
      if (next.has(index)) next.delete(index);
      else next.add(index);
      return next;
    });
  }

  const allOpen = open.size === questions.length;

  return (
    <section className="mt-12 border-t border-ink-800 pt-8">
      <div className="mb-4 flex items-center justify-between gap-3">
        <h2 className="text-[13px] font-medium uppercase tracking-[0.14em] text-ink-400">
          Check yourself
        </h2>
        <button
          type="button"
          onClick={() =>
            setOpen(allOpen ? new Set() : new Set(questions.map((_, i) => i)))
          }
          className="rounded-md border border-ink-800 px-2.5 py-1 text-[11.5px] text-ink-400 transition hover:border-ink-700 hover:text-ink-200"
        >
          {allOpen ? "Hide all answers" : "Show all answers"}
        </button>
      </div>

      <ol className="space-y-2">
        {questions.map((question, index) => {
          const shown = open.has(index);
          return (
            <li
              key={index}
              className="overflow-hidden rounded-lg border border-ink-800 bg-ink-900/60"
            >
              <button
                type="button"
                onClick={() => toggle(index)}
                aria-expanded={shown}
                className="flex w-full items-start gap-3 px-4 py-3 text-left transition hover:bg-ink-850"
              >
                <span className="mt-0.5 font-mono text-[11px] tabular-nums text-tier-400">
                  {index + 1}
                </span>
                <span className="min-w-0 flex-1 text-[14.5px] leading-snug text-ink-100">
                  <Markdown variant="inline">{question.q}</Markdown>
                </span>
                <span
                  className={`mt-1 shrink-0 text-ink-500 transition-transform duration-200 ${
                    shown ? "rotate-90" : ""
                  }`}
                  aria-hidden
                >
                  <svg width="10" height="10" viewBox="0 0 10 10">
                    <path
                      d="M3 1.5 7 5 3 8.5"
                      stroke="currentColor"
                      strokeWidth="1.5"
                      fill="none"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  </svg>
                </span>
              </button>
              {shown && (
                <div className="appear border-t border-ink-800 bg-ink-950/40 px-4 py-3 pl-[3.1rem]">
                  <div className="text-[14px] leading-relaxed text-ink-300">
                    <Markdown>{question.a}</Markdown>
                  </div>
                </div>
              )}
            </li>
          );
        })}
      </ol>
    </section>
  );
}
