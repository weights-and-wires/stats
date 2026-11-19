/**
 * What one student has done in the book, as their teacher sees it: totals,
 * a row per chapter with how much they've seen, how long they've read, and
 * how their problems went, a chapter opened up to every section and every
 * answer, and a timeline of what they did. The backend's `tracking` and
 * `solutions` modules have the rules; nothing a teacher does is counted.
 *
 * Times are the viewer's own; durations count active time only.
 */

import { Fragment, useState, type ReactNode } from "react";
import { Link } from "react-router-dom";

import Markdown from "../Markdown";
import { Chevron, Empty, Failure, Loading, TierTag, relativeTime, useLoad } from "./kit";
import {
  chapterNumber,
  studyApi,
  type ChapterWork,
  type ChapterWorkRow,
  type ProblemOutcome,
  type StudentWork as Work,
  type WorkAnswer,
  type WorkEvent,
} from "../../lib/api";

/** A duration in seconds, as a person would say it. */
export function duration(seconds: number): string {
  if (seconds < 1) return "0 min";
  if (seconds < 60) return `${Math.round(seconds)} s`;
  const minutes = Math.round(seconds / 60);
  if (minutes < 60) return `${minutes} min`;
  const hours = Math.floor(minutes / 60);
  return minutes % 60 ? `${hours} h ${minutes % 60} min` : `${hours} h`;
}

/** A moment to the minute, in the viewer's own time zone. */
export function moment(iso: string | null | undefined): string {
  if (!iso) return "";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString(undefined, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
}

function ordinal(n: number): string {
  const tail = n % 100 >= 11 && n % 100 <= 13 ? "th" : ({ 1: "st", 2: "nd", 3: "rd" } as Record<number, string>)[n % 10] ?? "th";
  return `${n}${tail}`;
}

function credit(value: number): string {
  return Number.isInteger(value) ? String(value) : value.toFixed(2).replace(/0$/, "");
}

const OUTCOME: Record<ProblemOutcome, [string, string]> = {
  own: ["On their own", "text-good"],
  hint: ["With the hint", "text-warn"],
  answer: ["After the answer", "text-warn"],
  solution: ["Solution viewed first", "text-bad"],
  tried: ["Not solved yet", "text-ink-3"],
};

function chapterName(slug: string, title: string): string {
  const number = chapterNumber(slug);
  return number ? `${number} ${title}` : title;
}

export default function StudentWork({ studentId, work, name }: { studentId: number; work: Work; name: string }) {
  const [open, setOpen] = useState<string | null>(null);
  const { totals } = work;
  if (work.chapters.length === 0) {
    return (
      <Empty title="Nothing yet">
        The time {name} spends reading and on problems, and every answer they give, shows up here.
      </Empty>
    );
  }
  return (
    <div className="space-y-6">
      <dl className="grid grid-cols-2 gap-px overflow-hidden rounded-lg bg-rule shadow-[inset_0_0_0_1px_var(--rule)] sm:grid-cols-3 lg:grid-cols-6">
        <Tile label="Reading">{duration(totals.reading_seconds)}</Tile>
        <Tile label="On problems">{duration(totals.question_seconds)}</Tile>
        <Tile label="Solved">
          {totals.solved}
          <span className="text-[12px] font-normal text-ink-3"> of {totals.attempted} tried</span>
        </Tile>
        <Tile label="First try">{totals.first_try}</Tile>
        <Tile label="Solutions viewed" tone={totals.solutions > 0 ? "text-bad" : undefined}>
          {totals.solutions}
        </Tile>
        <Tile label="Active days">{totals.active_days}</Tile>
      </dl>

      <div className="overflow-x-auto rounded-lg shadow-[inset_0_0_0_1px_var(--rule)]">
        <table className="w-full min-w-[46rem] text-left text-[13px]">
          <thead className="text-[11.5px] text-ink-3">
            <tr className="border-b border-rule">
              <th scope="col" className="px-3 py-2 font-medium">Chapter</th>
              <th scope="col" className="px-2 py-2 text-right font-medium">Seen</th>
              <th scope="col" className="px-2 py-2 text-right font-medium">Reading</th>
              <th scope="col" className="px-2 py-2 text-right font-medium">Tried · solved · 1st try</th>
              <th scope="col" className="px-2 py-2 text-right font-medium">Hints · answers · solutions</th>
              <th scope="col" className="px-2 py-2 text-right font-medium">On problems</th>
              <th scope="col" className="px-3 py-2 text-right font-medium">Last active</th>
            </tr>
          </thead>
          <tbody>
            {work.chapters.map((row) => (
              <Fragment key={row.slug}>
                <ChapterRow row={row} open={open === row.slug} onToggle={() => setOpen(open === row.slug ? null : row.slug)} />
                {open === row.slug && (
                  <tr className="border-b border-rule last:border-0">
                    <td colSpan={7} className="bg-chrome px-3 py-3">
                      <ChapterDetail studentId={studentId} slug={row.slug} />
                    </td>
                  </tr>
                )}
              </Fragment>
            ))}
          </tbody>
        </table>
      </div>

      <div>
        <p className="text-[12px] font-semibold text-ink-3">Recent activity</p>
        <ul className="mt-1.5 divide-y divide-rule rounded-lg shadow-[inset_0_0_0_1px_var(--rule)]">
          {work.timeline.map((event, index) => (
            <li key={index} className="flex flex-wrap items-baseline gap-x-3 px-3 py-1.5 text-[13px] leading-snug">
              <span className="w-28 shrink-0 text-[12px] tabular-nums text-ink-4">{moment(event.at)}</span>
              <span className="min-w-0 flex-1 text-ink-2">{describe(event)}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

function Tile({ label, tone, children }: { label: string; tone?: string; children: ReactNode }) {
  return (
    <div className="bg-raise px-3.5 py-3">
      <dt className="text-[11.5px] text-ink-3">{label}</dt>
      <dd className={`mt-0.5 font-serif text-[1.25rem] font-semibold leading-tight tabular-nums ${tone ?? "text-ink"}`}>{children}</dd>
    </div>
  );
}

function ChapterRow({ row, open, onToggle }: { row: ChapterWorkRow; open: boolean; onToggle: () => void }) {
  return (
    <tr className={`${open ? "" : "border-b border-rule last:border-0"}`}>
      <th scope="row" className="px-3 py-2 font-normal">
        <button type="button" aria-expanded={open} onClick={onToggle} className="flex items-center gap-1.5 text-left text-ink-2 hover:text-accent">
          <Chevron open={open} />
          <span>{chapterName(row.slug, row.title)}</span>
        </button>
        <span className="ml-5 flex flex-wrap gap-1">
          {row.tiers.map((tier) => (
            <TierTag key={tier} tier={tier} />
          ))}
        </span>
      </th>
      <td className="px-2 py-2 text-right tabular-nums">
        <span className="text-ink">{row.percent}%</span>
        <span className="block text-[11.5px] text-ink-4">
          {row.sections_seen}/{row.sections_total}
          {row.deep_total > 0 && ` · deeper ${row.deep_seen}/${row.deep_total}`}
        </span>
      </td>
      <td className="px-2 py-2 text-right tabular-nums text-ink-2">{duration(row.reading_seconds)}</td>
      <td className="px-2 py-2 text-right tabular-nums text-ink-2">
        {row.attempted} · <span className="text-good">{row.solved}</span> · {row.first_try}
      </td>
      <td className="px-2 py-2 text-right tabular-nums text-ink-2">
        {row.hints} · {row.answers} · <span className={row.solutions > 0 ? "font-semibold text-bad" : ""}>{row.solutions}</span>
      </td>
      <td className="px-2 py-2 text-right tabular-nums text-ink-2">{duration(row.question_seconds)}</td>
      <td className="px-3 py-2 text-right text-ink-3">{relativeTime(row.last_active)}</td>
    </tr>
  );
}

/** One line of the timeline, such as "Solved Practice 3 on the 2nd try · 5 Probability". */
function describe(event: WorkEvent): ReactNode {
  const chapter = <span className="text-ink-4"> · {chapterName(event.chapter_slug, event.chapter_title)}</span>;
  switch (event.kind) {
    case "read":
      return <>Read for {duration(event.seconds)}{chapter}</>;
    case "worked":
      return <>Worked on problems for {duration(event.seconds)}{chapter}</>;
    case "started":
      return <>Started {event.label}{chapter}</>;
    case "solved":
      return (
        <>
          Solved {event.label}
          {event.try ? ` on the ${ordinal(event.try)} try` : ""}
          {event.outcome && event.outcome !== "own" && (
            <span className={OUTCOME[event.outcome][1]}> ({OUTCOME[event.outcome][0].toLowerCase()})</span>
          )}
          {chapter}
        </>
      );
    case "revealed":
      return (
        <>
          <span className={event.part === "solution" && !event.after_solving ? "font-medium text-bad" : undefined}>
            Viewed the {event.part} of {event.label}
          </span>
          {event.after_solving && <span className="text-ink-4"> after solving it</span>}
          {chapter}
        </>
      );
    case "marked_wrong":
      return <>Marked {event.label} wrong{chapter}</>;
  }
}

function ChapterDetail({ studentId, slug }: { studentId: number; slug: string }) {
  const found = useLoad(() => studyApi.chapterWork(studentId, slug), [studentId, slug]);
  if (found.error && !found.data) return <Failure error={found.error} onRetry={found.reload} />;
  if (!found.data) return <Loading label="Loading the chapter…" />;
  return <ChapterBody work={found.data} />;
}

function ChapterBody({ work }: { work: ChapterWork }) {
  return (
    <div className="space-y-4">
      <p className="text-[12.5px] text-ink-3">
        <Link to={`/book/${work.slug}`} className="text-accent hover:underline">
          Open the chapter
        </Link>
        {work.days.length > 0 && (
          <>
            {" · "}By day:{" "}
            {work.days
              .slice(0, 10)
              .map((day) => `${new Date(`${day.day}T12:00:00`).toLocaleDateString(undefined, { day: "numeric", month: "short" })} ${duration(day.reading_seconds + day.question_seconds)}`)
              .join(", ")}
          </>
        )}
      </p>

      <div>
        <p className="text-[12px] font-semibold text-ink-3">Problems</p>
        {work.problems.length === 0 ? (
          <p className="mt-1 text-[13px] text-ink-4">No problem opened yet.</p>
        ) : (
          <ul className="mt-1 space-y-2">
            {work.problems.map((problem) => {
              const record = problem.record;
              return (
                <li key={problem.ref} className="rounded-md bg-raise px-3 py-2 text-[13px] shadow-[inset_0_0_0_1px_var(--rule)]">
                  <div className="flex flex-wrap items-baseline gap-x-2">
                    <span className="font-medium text-ink">{problem.label}</span>
                    <span className="min-w-0 flex-1 text-ink-2">
                      <Markdown variant="inline">{problem.title}</Markdown>
                    </span>
                    {record?.outcome && (
                      <span className={`shrink-0 text-[12px] font-medium ${OUTCOME[record.outcome][1]}`}>
                        {OUTCOME[record.outcome][0]} · credit {credit(record.credit)}
                      </span>
                    )}
                  </div>
                  <p className="mt-0.5 text-[12px] text-ink-3">
                    {[
                      problem.tier !== work.levels[0]?.tier || work.levels.length > 1 ? problem.tier : null,
                      `${duration(problem.seconds)} on it`,
                      problem.opened_at ? `opened ${moment(problem.opened_at)}` : null,
                      record?.tried_at ? `first answer ${moment(record.tried_at)}` : null,
                      record?.solved_at ? `solved ${moment(record.solved_at)}${record.solved_try ? ` on the ${ordinal(record.solved_try)} try` : ""}` : null,
                      ...(["hint", "answer", "solution"] as const)
                        .filter((part) => record?.revealed[part])
                        .map((part) => {
                          const at = record!.revealed[part]!;
                          const after = !!record!.solved_at && at > record!.solved_at;
                          return `${part} ${moment(at)}${after ? " (after solving)" : ""}`;
                        }),
                    ]
                      .filter(Boolean)
                      .join(" · ")}
                  </p>
                  {problem.answers.length > 0 && (
                    <ol className="mt-1.5 space-y-1 border-l-2 border-rule pl-2.5">
                      {problem.answers.map((answer) => (
                        <AnswerLine key={answer.n} answer={answer} />
                      ))}
                    </ol>
                  )}
                </li>
              );
            })}
          </ul>
        )}
      </div>

      {work.levels.map((level) => (
        <div key={level.tier}>
          <p className="flex items-center gap-2 text-[12px] font-semibold text-ink-3">
            Sections <TierTag tier={level.tier} /> <span className="font-normal">read for {duration(level.reading_seconds)}</span>
          </p>
          <ul className="mt-1 grid gap-x-4 gap-y-0.5 sm:grid-cols-2">
            {level.sections.map((section) => (
              <li key={section.id} className="flex items-baseline gap-2 text-[12.5px] leading-snug">
                <span className={section.seen_at ? "text-good" : "text-ink-4"} aria-hidden>
                  {section.seen_at ? "●" : "○"}
                </span>
                <span className={`min-w-0 flex-1 ${section.seen_at ? "text-ink-2" : "text-ink-4"}`}>
                  {section.deep && <span className="text-ink-4">Deeper: </span>}
                  <Markdown variant="inline">{section.title}</Markdown>
                  <span className="sr-only">{section.seen_at ? ", seen" : ", not seen"}</span>
                </span>
                {section.seen_at && <span className="shrink-0 text-[11.5px] text-ink-4">{moment(section.seen_at)}</span>}
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}

function AnswerLine({ answer }: { answer: WorkAnswer }) {
  const text = Array.isArray(answer.answer) ? answer.answer.join(", ") || "(nothing picked)" : answer.answer;
  const [verdict, tone] =
    answer.correct === true
      ? ["right", "text-good"]
      : answer.correct === false
        ? ["wrong", "text-bad"]
        : answer.self_mark
          ? [`marked ${answer.self_mark}`, answer.self_mark === "right" ? "text-good" : "text-bad"]
          : ["written", "text-ink-4"];
  return (
    <li className="text-[12.5px] leading-snug">
      <span className="text-ink-4 tabular-nums">{answer.n}. </span>
      <span className="whitespace-pre-wrap break-words text-ink-2">{text}</span>
      <span className={`ml-2 text-[11.5px] font-medium ${tone}`}>{verdict}</span>
      <span className="ml-2 text-[11.5px] text-ink-4">{moment(answer.at)}</span>
    </li>
  );
}
