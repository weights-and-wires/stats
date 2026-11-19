/**
 * The teacher's home page. It answers the questions in the order a teacher
 * asks them: who needs me, what's coming up, how much of the book each class
 * has, and what has happened. The quick actions come first: a new lesson,
 * the teaching book, and presenting the next lesson.
 */

import { useState, type ReactNode } from "react";
import { Link } from "react-router-dom";

import {
  Empty,
  Page,
  RequireRole,
  StatusChip,
  TierTag,
  formatDate,
  plural,
  relativeTime,
  usePopover,
} from "../../components/teach/kit";
import { ActivityFeed, SummaryBar } from "../../components/teach/progress";
import { CopyAction, audienceText, classJoinUrl, copyText } from "../../components/teach/share";
import { duration } from "../../components/teach/StudentWork";
import type {
  AttentionItem,
  ClassSummary,
  Coverage,
  Part,
  StudentWeek,
  TeacherDashboard as TeacherDashboardData,
} from "../../lib/api";
import { splitPart } from "../../lib/parts";
import { useAuth } from "../../lib/auth";

export default function TeacherDashboard({
  data,
  reload,
  parts,
}: {
  data: TeacherDashboardData;
  reload: () => void;
  parts: Part[];
}) {
  return (
    <RequireRole role="teacher">
      <Body data={data} reload={reload} parts={parts} />
    </RequireRole>
  );
}

const ATTENTION_ORDER: Record<AttentionItem["kind"], number> = { stuck: 0, inactive: 1, not_started: 2 };

function Body({ data, reload, parts }: { data: TeacherDashboardData; reload: () => void; parts: Part[] }) {
  const { user } = useAuth();
  const { counts } = data;
  const attention = [...data.needs_attention].sort((a, b) => ATTENTION_ORDER[a.kind] - ATTENTION_ORDER[b.kind]);
  const firstName = user?.name?.split(" ")[0];
  const next = data.next_lesson;

  return (
    <Page wide>

        <header className="flex flex-wrap items-end gap-3">
          <div className="min-w-0 flex-[1_1_16rem]">
            <h1 className="font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">
              {firstName ? `Hello, ${firstName}` : "Your teaching"}
            </h1>
            <p className="mt-1 text-[14px] text-ink-3">
              {counts.needs_help > 0
                ? `${plural(counts.needs_help, "student")} asked for help.`
                : attention.length > 0
                  ? "A few students could use a nudge."
                  : "Everyone is on track."}
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <InviteButton classes={data.classes} />
          </div>
        </header>

        <nav aria-label="Quick actions" className="mt-5 grid gap-2.5 sm:grid-cols-3">
          <QuickAction to="/teach/lessons/new" primary title="New lesson" detail="Pick a chapter, a level, and who it's for." />
          <QuickAction to="/teach/book" title="Open the teaching book" detail="Choose what each class covers, chapter by chapter." />
          <QuickAction
            to={next ? `/teach/present/${next.id}` : null}
            title="Present next lesson"
            detail={
              next
                ? `${next.title}${next.scheduled_on ? `, ${formatDate(next.scheduled_on)}` : ""}`
                : "Plan a lesson to present it here."
            }
          />
        </nav>
        <div className="-mx-2 mt-2 flex flex-wrap items-center">
          <Link to="/teach" className="btn btn-ghost">
            Lessons
          </Link>
          <Link to="/teach/students" className="btn btn-ghost">
            Students
          </Link>
          <Link to="/teach?tab=classes" className="btn btn-ghost">
            Classes
          </Link>
          <Link to="/teach?tab=library" className="btn btn-ghost">
            Library
          </Link>
          <Link to="/lectures" className="btn btn-ghost">
            Lectures
          </Link>
          <span className="flex-1" />
          <button type="button" className="btn btn-ghost" onClick={reload} title="Load the latest progress">
            Refresh
          </button>
        </div>

        <dl className="mt-5 grid grid-cols-2 gap-px overflow-hidden rounded-lg bg-rule shadow-[inset_0_0_0_1px_var(--rule)] sm:grid-cols-4">
          <Count label="Students" value={counts.students} to="/teach/students" />
          <Count
            label="Live lessons"
            value={counts.lessons_live}
            note={counts.lessons_draft > 0 ? `${counts.lessons_draft} draft` : undefined}
            to="/teach"
          />
          <Count label="Need help" value={counts.needs_help} bad={counts.needs_help > 0} />
          <Count label="Average progress" value={`${Math.round(counts.average_percent)}%`} />
        </dl>

        {data.coverage.length > 0 && <CoverageSection coverage={data.coverage} parts={parts} />}

        <div className="mt-8 grid gap-x-10 gap-y-8 lg:grid-cols-[minmax(0,1.35fr)_minmax(0,1fr)]">
          <div className="min-w-0 space-y-8">
            <section aria-labelledby="attention-title">
              <SectionTitle id="attention-title" title="Needs attention" count={attention.length} />
              {attention.length === 0 ? (
                <Empty title="Nobody is stuck or falling behind">
                  Students who ask for help, or haven't opened a lesson in a week, show up here.
                </Empty>
              ) : (
                <ul className="border-t border-rule">
                  {attention.slice(0, 10).map((item, index) => (
                    <AttentionRow key={`${item.kind}-${item.student.id}-${item.lesson?.id ?? 0}-${index}`} item={item} />
                  ))}
                </ul>
              )}
              {attention.length > 10 && (
                <Link to="/teach/students" className="mt-2 inline-block text-[13px] text-accent">
                  See all students
                </Link>
              )}
            </section>

            <section aria-labelledby="upcoming-title">
              <SectionTitle
                id="upcoming-title"
                title="Upcoming lessons"
                count={data.upcoming.length}
                action={
                  <Link to="/teach" className="text-[13px] text-ink-3 hover:text-ink">
                    All lessons
                  </Link>
                }
              />
              {data.upcoming.length === 0 ? (
                <Empty title="No lessons coming up">
                  Create a lesson, then send its link to your students.
                  <div className="mt-3">
                    <Link to="/teach/lessons/new" className="btn btn-primary">
                      New lesson
                    </Link>
                  </div>
                </Empty>
              ) : (
                <ul className="space-y-2.5">
                  {data.upcoming.map((lesson) => (
                    <li key={lesson.id} className="rounded-xl border border-rule bg-raise p-3.5 sm:p-4">
                      <div className="flex flex-wrap items-start gap-x-3 gap-y-1">
                        <Link
                          to={`/teach/lessons/${lesson.id}`}
                          className="min-w-0 flex-1 text-[15px] font-medium leading-snug text-ink hover:text-accent"
                        >
                          {lesson.title}
                        </Link>
                        <span className="text-[12.5px] text-ink-3">
                          {lesson.scheduled_on
                            ? formatDate(lesson.scheduled_on)
                            : lesson.due_on
                              ? `Homework due ${formatDate(lesson.due_on)}`
                              : "No date"}
                        </span>
                      </div>
                      <p className="mt-0.5 flex flex-wrap items-center gap-x-2 gap-y-0.5 text-[12.5px] text-ink-3">
                        <TierTag tier={lesson.tier} />
                        <span className="text-ink-4">·</span>
                        <span className="min-w-0 truncate">{audienceText(lesson)}</span>
                        {lesson.status === "draft" && <StatusChip status="draft" />}
                      </p>
                      <SummaryBar summary={lesson.progress_summary} className="mt-2.5" />
                      <div className="mt-3 flex flex-wrap gap-2">
                        <Link to={`/teach/present/${lesson.id}`} className="btn btn-secondary">
                          Present
                        </Link>
                        <CopyAction value={lesson.share_url} className="btn btn-secondary" />
                        <Link to={`/teach/lessons/${lesson.id}?tab=progress`} className="btn btn-ghost">
                          Progress
                        </Link>
                      </div>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          </div>

          <div className="min-w-0 space-y-8">
            {data.week && data.week.length > 0 && <WeekSection week={data.week} />}

            <section aria-labelledby="activity-title">
              <SectionTitle id="activity-title" title="Recent activity" />
              {data.activity.length === 0 ? (
                <Empty title="Nothing yet">When students join, read, and solve problems, you see it here.</Empty>
              ) : (
                <ActivityFeed items={data.activity} limit={15} />
              )}
            </section>

            <section aria-labelledby="classes-title">
              <SectionTitle
                id="classes-title"
                title="Classes"
                count={data.classes.length}
                action={
                  <Link to="/teach?tab=classes" className="text-[13px] text-ink-3 hover:text-ink">
                    Manage
                  </Link>
                }
              />
              {data.classes.length === 0 ? (
                <Empty title="No classes">
                  You don't need one: a lesson's link works on its own. Create a class to share a whole course at once.
                </Empty>
              ) : (
                <ul className="border-t border-rule">
                  {data.classes.map((entry) => (
                    <li key={entry.id} className="flex flex-wrap items-center gap-x-3 gap-y-1 border-b border-rule py-2.5">
                      <div className="min-w-0 flex-1">
                        <Link to={`/teach/classes/${entry.id}`} className="text-[14px] font-medium text-ink hover:text-accent">
                          {entry.name}
                        </Link>
                        <p className="text-[12px] text-ink-3">
                          {plural(entry.students, "student")} · {plural(entry.lessons, "lesson")}
                          {entry.next_lesson?.scheduled_on ? ` · next ${formatDate(entry.next_lesson.scheduled_on)}` : ""}
                        </p>
                      </div>
                      {entry.join_code && (
                        <CopyAction
                          value={classJoinUrl(entry.join_code)}
                          label="Copy invite"
                          className="btn btn-ghost min-h-8! px-2!"
                        />
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </section>
          </div>
        </div>
    </Page>
  );
}

function QuickAction({
  to,
  title,
  detail,
  primary = false,
}: {
  to: string | null;
  title: string;
  detail: string;
  primary?: boolean;
}) {
  const body = (
    <>
      <span className={`flex items-center gap-1.5 text-[14.5px] font-semibold ${primary ? "text-on-primary" : "text-ink"}`}>
        {title}
        {to && (
          <span aria-hidden className="transition-transform group-hover:translate-x-0.5">
            →
          </span>
        )}
      </span>
      <span className={`mt-0.5 block truncate text-[12.5px] ${primary ? "text-on-primary/75" : "text-ink-3"}`}>{detail}</span>
    </>
  );
  const shape = "group block min-w-0 rounded-xl px-4 py-3.5 transition-[box-shadow,background-color]";
  if (!to) {
    return (
      <div aria-disabled className={`${shape} cursor-default bg-chrome opacity-70 shadow-[inset_0_0_0_1px_var(--rule)]`}>
        {body}
      </div>
    );
  }
  return (
    <Link
      to={to}
      className={`${shape} ${
        primary
          ? "bg-primary shadow-[var(--shadow)] hover:opacity-95"
          : "bg-raise shadow-[inset_0_0_0_1px_var(--rule-strong)] hover:shadow-[inset_0_0_0_1px_var(--ink-4),var(--shadow)]"
      }`}
    >
      {body}
    </Link>
  );
}

/**
 * Each class's reach into the book: a strip of every chapter, grouped by
 * part, filled where a lesson covers it. A live lesson fills the cell, and a
 * draft only outlines it.
 */
function CoverageSection({ coverage, parts }: { coverage: Coverage[]; parts: Part[] }) {
  return (
    <section aria-labelledby="coverage-title" className="mt-8">
      <SectionTitle
        id="coverage-title"
        title="Your classes in the book"
        action={
          <Link to="/teach/book" className="text-[13px] text-ink-3 hover:text-ink">
            Teaching book
          </Link>
        }
      />
      <ul className="grid gap-3 md:grid-cols-2">
        {coverage.map((entry) => (
          <li key={entry.class_id ?? "standalone"}>
            <CoverageCard entry={entry} parts={parts} />
          </li>
        ))}
      </ul>
      <p className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1 text-[12px] text-ink-4">
        <span className="inline-flex items-center gap-1.5">
          <span className="inline-block h-3 w-2 rounded-[2px] bg-accent" /> Live lesson
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="inline-block h-3 w-2 rounded-[2px] shadow-[inset_0_0_0_1.5px_var(--accent)]" /> Draft only
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="inline-block h-3 w-2 rounded-[2px] bg-rule" /> Not covered
        </span>
      </p>
    </section>
  );
}

function CoverageCard({ entry, parts }: { entry: Coverage; parts: Part[] }) {
  const status = new Map(entry.chapters.map((chapter) => [chapter.slug, chapter.status]));
  const drafts = entry.chapters.length - entry.live;
  const bookLink = entry.class_id === null ? "/teach/book" : `/teach/book?class=${entry.class_id}`;
  return (
    <div className="rounded-xl border border-rule bg-raise p-4">
      <div className="flex flex-wrap items-baseline gap-x-3 gap-y-0.5">
        {entry.class_id === null ? (
          <span className="min-w-0 flex-1 text-[14.5px] font-medium text-ink">{entry.name}</span>
        ) : (
          <Link to={`/teach/classes/${entry.class_id}`} className="min-w-0 flex-1 text-[14.5px] font-medium text-ink hover:text-accent">
            {entry.name}
          </Link>
        )}
        <span className="text-[12.5px] tabular-nums text-ink-3">
          {entry.live} of {entry.total} chapters
          {drafts > 0 ? ` · ${drafts} in draft` : ""}
        </span>
      </div>
      <div className="mt-3 flex gap-1.5" role="img" aria-label={`${entry.name} covers ${entry.live} of ${entry.total} chapters with live lessons`}>
        {parts.map((part) => {
          const { number, name } = splitPart(part.part);
          return (
            <div key={part.part} className="flex min-w-0 flex-1 gap-[2px]" title={`Part ${number}: ${name}`}>
              {part.chapters.map((chapter) => {
                const state = status.get(chapter.slug);
                return (
                  <span
                    key={chapter.slug}
                    title={`${chapter.title}${state === "live" ? "" : state === "draft" ? " (draft)" : " (not covered)"}`}
                    className={`h-5 min-w-0 flex-1 rounded-[2px] ${
                      state === "live" ? "bg-accent" : state === "draft" ? "shadow-[inset_0_0_0_1.5px_var(--accent)]" : "bg-rule"
                    }`}
                  />
                );
              })}
            </div>
          );
        })}
      </div>
      <div className="mt-1 flex gap-1.5 text-[10.5px] tabular-nums text-ink-4" aria-hidden>
        {parts.map((part) => (
          <span key={part.part} className="min-w-0 flex-1 truncate">
            {splitPart(part.part).number}
          </span>
        ))}
      </div>
      <div className="mt-3 flex flex-wrap gap-2">
        <Link to={bookLink} className="btn btn-secondary min-h-8!">
          Open in the teaching book
        </Link>
        {entry.class_id !== null && (
          <Link to={`/teach/classes/${entry.class_id}`} className="btn btn-ghost min-h-8!">
            Plan the class
          </Link>
        )}
      </div>
    </div>
  );
}

/** Each student's last seven days: active time reading and on problems, solves, and solutions opened as help. */
function WeekSection({ week }: { week: StudentWeek[] }) {
  return (
    <section aria-labelledby="week-title">
      <SectionTitle id="week-title" title="The last 7 days" />
      <ul className="border-t border-rule">
        {week.map((row) => (
          <li key={row.student.id} className="flex flex-wrap items-baseline gap-x-3 gap-y-0.5 border-b border-rule py-2">
            <Link to={`/teach/students/${row.student.id}`} className="min-w-0 flex-1 text-[14px] font-medium text-ink hover:text-accent">
              {row.student.name || row.student.username}
            </Link>
            <span className="text-[12px] tabular-nums text-ink-3">
              {row.reading_seconds + row.question_seconds > 0
                ? `${duration(row.reading_seconds)} reading · ${duration(row.question_seconds)} on problems · ${row.solved} solved`
                : "No time in the book"}
              {row.solutions > 0 && <span className="font-medium text-bad"> · {plural(row.solutions, "solution")} viewed</span>}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}

function SectionTitle({
  id,
  title,
  count,
  action,
}: {
  id: string;
  title: string;
  count?: number;
  action?: ReactNode;
}) {
  return (
    <div className="mb-2.5 flex items-baseline gap-2">
      <h2 id={id} className="font-serif text-[1.2rem] font-semibold text-ink">
        {title}
      </h2>
      {count !== undefined && count > 0 && <span className="text-[12.5px] tabular-nums text-ink-4">{count}</span>}
      <span className="flex-1" />
      {action}
    </div>
  );
}

function Count({
  label,
  value,
  note,
  bad = false,
  to,
}: {
  label: string;
  value: number | string;
  note?: string;
  bad?: boolean;
  to?: string;
}) {
  const inner = (
    <>
      <dt className="text-[11.5px] text-ink-3">{label}</dt>
      <dd className={`mt-0.5 font-serif text-[1.5rem] font-semibold tabular-nums leading-tight ${bad ? "text-bad" : "text-ink"}`}>
        {value}
        {note && <span className="ml-2 font-sans text-[12px] font-normal text-ink-4">{note}</span>}
      </dd>
    </>
  );
  return to ? (
    <Link to={to} className="block bg-raise px-3.5 py-3 transition-colors hover:bg-chrome">
      {inner}
    </Link>
  ) : (
    <div className="bg-raise px-3.5 py-3">{inner}</div>
  );
}

const ATTENTION_LABEL: Record<AttentionItem["kind"], string> = {
  stuck: "Needs help",
  inactive: "Inactive",
  not_started: "Not started",
};
const ATTENTION_COLOUR: Record<AttentionItem["kind"], string> = {
  stuck: "var(--bad)",
  inactive: "var(--warn)",
  not_started: "var(--ink-4)",
};

function AttentionRow({ item }: { item: AttentionItem }) {
  const colour = ATTENTION_COLOUR[item.kind];
  return (
    <li className="flex flex-wrap items-start gap-x-3 gap-y-1 border-b border-rule py-2.5">
      <span
        className="mt-0.5 inline-flex h-5 shrink-0 items-center rounded-full px-2 text-[11.5px] font-medium"
        style={{
          color: colour,
          background: `color-mix(in oklab, ${colour} 10%, transparent)`,
          boxShadow: `inset 0 0 0 1px color-mix(in oklab, ${colour} 30%, transparent)`,
        }}
      >
        {ATTENTION_LABEL[item.kind]}
      </span>
      <div className="min-w-0 flex-1 text-[13.5px] leading-snug">
        <p>
          <Link to={`/teach/students/${item.student.id}`} className="font-medium text-ink hover:text-accent">
            {item.student.name || item.student.username}
          </Link>
          {item.lesson && (
            <>
              <span className="text-ink-4"> · </span>
              <Link to={`/teach/lessons/${item.lesson.id}?tab=progress`} className="text-ink-2 hover:text-accent">
                {item.lesson.title}
              </Link>
            </>
          )}
        </p>
        {item.detail && <p className="mt-0.5 text-[12.5px] text-ink-3">{item.detail}</p>}
      </div>
      {item.since && <span className="shrink-0 pt-0.5 text-[12px] text-ink-4">{relativeTime(item.since)}</span>}
    </li>
  );
}

/**
 * Copies a class's invite link. With one class it copies straight away; with
 * several it asks which, since a wrong link enrolls a student in the wrong
 * class.
 */
function InviteButton({ classes }: { classes: ClassSummary[] }) {
  const { open, setOpen, box } = usePopover();
  const [copied, setCopied] = useState<number | null>(null);
  const withCode = classes.filter((entry) => entry.join_code);

  if (withCode.length === 0) {
    return (
      <Link to="/teach?tab=classes" className="btn btn-secondary" title="Create a class to get an invite link">
        Invite students
      </Link>
    );
  }
  if (withCode.length === 1) {
    return <CopyAction value={classJoinUrl(withCode[0].join_code!)} label="Invite students" className="btn btn-secondary" />;
  }

  return (
    <div ref={box} className="relative">
      <button
        type="button"
        className="btn btn-secondary"
        aria-haspopup="menu"
        aria-expanded={open}
        onClick={() => {
          setCopied(null);
          setOpen((v) => !v);
        }}
      >
        Invite students
      </button>
      {open && (
        <div role="menu" className="menu fade-in absolute right-0 top-[calc(100%+6px)] z-30 w-64 max-w-[calc(100vw-2rem)]">
          <p className="px-2.5 pb-1 pt-1.5 text-[11.5px] font-medium text-ink-3">Copy the invite link for</p>
          {withCode.map((entry) => (
            <button
              key={entry.id}
              type="button"
              role="menuitem"
              className="menu-item"
              onClick={async () => {
                if (await copyText(classJoinUrl(entry.join_code!))) {
                  setCopied(entry.id);
                  window.setTimeout(() => setOpen(false), 900);
                }
              }}
            >
              <span className="min-w-0 flex-1 truncate">{entry.name}</span>
              <span className="text-[12px] text-ink-4">{copied === entry.id ? "Copied" : plural(entry.students, "student")}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
