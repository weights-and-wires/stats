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
    <section className="mt-14 border-t border-rule pt-8" aria-labelledby="check-yourself">
      <div className="mb-4 flex items-baseline gap-3">
        <h2 id="check-yourself" className="min-w-0 flex-1 font-serif text-[1.4rem] font-semibold text-ink">
          Check yourself
        </h2>
        <span className="text-[12.5px] tabular-nums text-ink-4">
          {open.size} of {questions.length} checked
        </span>
      </div>
      <div className="-mt-2 mb-4 flex flex-wrap items-center justify-between gap-2">
        <p className="text-[14px] text-ink-3">Answer each one in your head before you open it.</p>
        <button
          type="button"
          onClick={() => setOpen(allOpen ? new Set() : new Set(questions.map((_, i) => i)))}
          className="btn btn-ghost min-h-8! px-2!"
        >
          {allOpen ? "Hide all answers" : "Show all answers"}
        </button>
      </div>

      <ol className="space-y-2.5">
        {questions.map((question, index) => {
          const shown = open.has(index);
          return (
            <li key={index} className={`card ${shown ? "is-open" : ""}`}>
              <button
                type="button"
                onClick={() => toggle(index)}
                aria-expanded={shown}
                className="flex w-full items-start gap-3 rounded-lg px-4 py-3.5 text-left"
              >
                <span className="w-5 shrink-0 pt-0.5 text-[12.5px] tabular-nums text-ink-4">{index + 1}</span>
                <span className="min-w-0 flex-1 font-serif text-[1.02rem] leading-snug text-ink">
                  <Markdown variant="inline">{question.q}</Markdown>
                </span>
                <span className="shrink-0 pt-0.5 text-[12px] text-ink-4">{shown ? "Hide" : "Answer"}</span>
              </button>
              {shown && (
                <div className="fade-in border-t border-rule px-4 pb-4 pt-3 pl-12 text-[0.97rem] leading-relaxed text-ink-2">
                  <Markdown variant="plain">{question.a}</Markdown>
                </div>
              )}
            </li>
          );
        })}
      </ol>
    </section>
  );
}
