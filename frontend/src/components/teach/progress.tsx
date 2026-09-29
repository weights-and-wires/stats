/**
 * How the teacher's pages show progress: one bar per lesson that splits its
 * students into done, in progress, and not started, a mark per problem, and
 * the feed of what students did. The shapes come from the server already
 * counted, so these only draw them.
 */

import { Link } from "react-router-dom";

import type { ActivityItem, ProblemStatus, ProgressSummary } from "../../lib/api";
import { ProgressBar, plural, relativeTime } from "./kit";

/**
 * A lesson's students in one line: a bar for their average, then the counts.
 * A teacher reads "3 of 5 done" faster than an average, so that comes first.
 */
export function SummaryBar({ summary, className = "" }: { summary: ProgressSummary; className?: string }) {
  const { students, completed, in_progress, needs_help, average_percent } = summary;
  if (students === 0) {
    return <p className={`text-[12.5px] text-ink-4 ${className}`}>No students yet</p>;
  }
  return (
    <div className={`min-w-0 ${className}`}>
      <ProgressBar
        percent={average_percent}
        state={completed === students ? "completed" : completed + in_progress > 0 ? "in_progress" : "not_started"}
      />
      <p className="mt-0.5 flex flex-wrap gap-x-2 text-[12px] tabular-nums text-ink-3">
        <span>
          {completed} of {students} done
        </span>
        {in_progress > 0 && <span>{in_progress} in progress</span>}
        {needs_help > 0 && <span className="font-medium text-bad">{needHelp(needs_help)}</span>}
      </p>
    </div>
  );
}

const PROBLEM_LABEL: Record<ProblemStatus, string> = {
  solved: "Solved",
  attempted: "Attempted",
  stuck: "Needs help",
};

/** One problem's status as a small round mark, or an empty ring when unmarked. */
export function ProblemMark({ status, title }: { status: ProblemStatus | null | undefined; title?: string }) {
  const label = status ? PROBLEM_LABEL[status] : "Not marked";
  const tip = title ? `${title}: ${label}` : label;
  if (!status) {
    return (
      <span title={tip} className="inline-block size-5 rounded-full shadow-[inset_0_0_0_1.3px_var(--rule-strong)]">
        <span className="sr-only">{label}</span>
      </span>
    );
  }
  const colour = status === "solved" ? "var(--good)" : status === "stuck" ? "var(--bad)" : "var(--accent)";
  return (
    <span
      title={tip}
      className="inline-flex size-5 items-center justify-center rounded-full text-[11px] font-bold"
      style={{ color: colour, background: `color-mix(in oklab, ${colour} 16%, transparent)` }}
    >
      <span aria-hidden>{status === "solved" ? "✓" : status === "stuck" ? "!" : "·"}</span>
      <span className="sr-only">{label}</span>
    </span>
  );
}

export function problemLabel(status: ProblemStatus | null | undefined): string {
  return status ? PROBLEM_LABEL[status] : "Not marked";
}

/**
 * What happened, as the rest of a sentence that starts with the student's
 * name, and the word that joins it to the lesson's title, if one follows.
 */
function verb(item: ActivityItem): { text: string; joiner: string | null } {
  const detail = item.detail ? `"${item.detail}"` : "a problem";
  switch (item.kind) {
    case "joined":
      return item.lesson ? { text: "joined", joiner: "" } : { text: `joined ${item.class?.name ?? "a class"}`, joiner: null };
    case "opened":
      return { text: "opened", joiner: "" };
    case "completed":
      return { text: "finished", joiner: "" };
    case "section":
      return { text: `read ${item.detail ? `"${item.detail}"` : "a section"}`, joiner: "in" };
    case "solved":
      return { text: `solved ${detail}`, joiner: "in" };
    case "attempted":
      return { text: `tried ${detail}`, joiner: "in" };
    case "stuck":
      return { text: `asked for help with ${detail}`, joiner: "in" };
    default:
      return { text: "was active", joiner: "in" };
  }
}

/**
 * A feed of student activity, newest first. On a student's own page the name
 * is the same on every line, so `showStudent` leaves it out.
 */
export function ActivityFeed({
  items,
  showStudent = true,
  limit,
}: {
  items: ActivityItem[];
  showStudent?: boolean;
  limit?: number;
}) {
  const shown = limit ? items.slice(0, limit) : items;
  return (
    <ol className="border-t border-rule">
      {shown.map((item, index) => {
        const stuck = item.kind === "stuck";
        const { text, joiner } = verb(item);
        return (
          <li key={`${item.at}-${index}`} className="flex gap-3 border-b border-rule py-2.5 text-[13.5px] leading-snug">
            <span
              aria-hidden
              className={`mt-1.5 size-2 shrink-0 rounded-full ${
                stuck ? "bg-bad" : item.kind === "completed" || item.kind === "solved" ? "bg-good" : "bg-rule-strong"
              }`}
            />
            <p className="min-w-0 flex-1 text-ink-2">
              {showStudent && (
                <>
                  <Link to={`/teach/students/${item.student.id}`} className="font-medium text-ink hover:text-accent">
                    {item.student.name || item.student.username}
                  </Link>{" "}
                </>
              )}
              <span className={stuck ? "text-bad" : ""}>{showStudent ? text : capitalise(text)}</span>
              {joiner !== null && item.lesson && (
                <>
                  {joiner ? ` ${joiner} ` : " "}
                  <Link
                    to={`/teach/lessons/${item.lesson.id}`}
                    className="text-ink-2 underline decoration-rule-strong underline-offset-[3px] hover:text-accent"
                  >
                    {item.lesson.title}
                  </Link>
                </>
              )}
            </p>
            <span className="shrink-0 pt-0.5 text-[12px] text-ink-4">{relativeTime(item.at)}</span>
          </li>
        );
      })}
    </ol>
  );
}

function capitalise(text: string): string {
  return text.charAt(0).toUpperCase() + text.slice(1);
}

/** "3 of 5 lessons done", for a student's row. */
export function lessonsDone(done: number, assigned: number): string {
  return assigned === 0 ? "No lessons yet" : `${done} of ${plural(assigned, "lesson")} done`;
}

/** "1 needs help", "3 need help". */
export function needHelp(n: number): string {
  return `${n} ${n === 1 ? "needs" : "need"} help`;
}
