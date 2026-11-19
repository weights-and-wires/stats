/**
 * What one student opened: a table of their problems per chapter, by how
 * each one ended, and every problem whose answer or solution they opened,
 * with when. The backend's `solutions` module has the rules; a teacher's own
 * reveals are never recorded.
 */

import { Link } from "react-router-dom";

import Markdown from "../Markdown";
import { Empty } from "./kit";
import type { ProblemOutcome, SolutionReport } from "../../lib/api";

const OUTCOME_LABEL: Record<ProblemOutcome, string> = {
  own: "Solved on their own",
  hint: "Solved with the hint",
  viewed: "Solution viewed first",
  tried: "Not solved yet",
};

function credit(value: number): string {
  return Number.isInteger(value) ? String(value) : value.toFixed(1);
}

/** A time to the minute, in the teacher's own time zone. */
function moment(iso: string | null): string {
  if (!iso) return "";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString(undefined, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
}

export default function SolutionsReport({ report, name }: { report: SolutionReport; name: string }) {
  if (report.chapters.length === 0) {
    return <Empty title="No problems yet">What {name} checks, solves, and opens shows up here.</Empty>;
  }
  return (
    <div className="space-y-6">
      <div className="overflow-x-auto rounded-lg shadow-[inset_0_0_0_1px_var(--rule)]">
        <table className="w-full min-w-[34rem] text-left text-[13px]">
          <thead className="text-[11.5px] text-ink-3">
            <tr className="border-b border-rule">
              <th scope="col" className="px-3 py-2 font-medium">Chapter</th>
              <th scope="col" className="px-2 py-2 text-right font-medium">On their own</th>
              <th scope="col" className="px-2 py-2 text-right font-medium">With hint</th>
              <th scope="col" className="px-2 py-2 text-right font-medium">Solution viewed</th>
              <th scope="col" className="px-2 py-2 text-right font-medium">Not solved</th>
              <th scope="col" className="px-3 py-2 text-right font-medium">Credit</th>
            </tr>
          </thead>
          <tbody>
            {report.chapters.map((row) => (
              <tr key={row.slug} className="border-b border-rule last:border-0">
                <th scope="row" className="px-3 py-2 font-normal text-ink-2">
                  <Link to={`/book/${row.slug}`} className="hover:text-accent">
                    {row.title}
                  </Link>
                </th>
                <td className="px-2 py-2 text-right tabular-nums text-good">{row.own}</td>
                <td className="px-2 py-2 text-right tabular-nums text-warn">{row.hint}</td>
                <td className={`px-2 py-2 text-right tabular-nums ${row.viewed > 0 ? "font-semibold text-bad" : "text-ink-3"}`}>
                  {row.viewed}
                </td>
                <td className="px-2 py-2 text-right tabular-nums text-ink-3">{row.tried}</td>
                <td className="px-3 py-2 text-right tabular-nums text-ink">
                  {credit(row.credit)} / {row.touched}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div>
        <p className="text-[12px] font-semibold text-ink-3">Answers and solutions opened</p>
        {report.opened.length === 0 ? (
          <p className="mt-1 text-[13px] text-ink-4">{name} hasn't opened an answer or a solution.</p>
        ) : (
          <ul className="mt-1.5 divide-y divide-rule rounded-lg shadow-[inset_0_0_0_1px_var(--rule)]">
            {report.opened.map((entry) => (
              <li key={`${entry.chapter_slug}|${entry.ref}`} className="px-3 py-2 text-[13px] leading-snug">
                <div className="flex flex-wrap items-baseline gap-x-2">
                  <span className="min-w-0 flex-1 text-ink-2">
                    <Markdown variant="inline">{entry.title}</Markdown>
                    <span className="text-ink-4"> · {entry.chapter_title}</span>
                  </span>
                  <span className={`shrink-0 text-[11.5px] ${entry.outcome === "viewed" ? "font-medium text-bad" : "text-ink-3"}`}>
                    {entry.outcome ? OUTCOME_LABEL[entry.outcome] : ""}
                  </span>
                </div>
                <p className="mt-0.5 text-[12px] text-ink-3">
                  {entry.parts
                    .map((part) => `${part === "answer" ? "Answer" : "Solution"} ${moment(entry.revealed[part] ?? null)}`)
                    .join(" · ")}
                  {entry.revealed.hint && ` · hint ${moment(entry.revealed.hint)}`}
                  {entry.tried_at ? ` · first try ${moment(entry.tried_at)}` : " · no try first"}
                  {entry.solved_at && ` · solved ${moment(entry.solved_at)}`}
                  {entry.paper && " · worked on paper"}
                </p>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
