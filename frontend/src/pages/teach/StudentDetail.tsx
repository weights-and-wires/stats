/**
 * One student, as their teacher sees them: how far they've got overall, each
 * lesson they have, and inside each lesson every section they read and every
 * problem they marked, with the ones they're stuck on picked out. The page
 * opens the lessons with a problem marked stuck, since that's usually why the
 * teacher came.
 *
 * The page is also where the teacher decides what the student may read: the
 * account's approval, and the chapters granted to them. A student reads a
 * granted chapter, and the chapter of any lesson they see, and nothing else.
 */

import { useEffect, useMemo, useState, type ReactNode } from "react";
import { Link, useParams } from "react-router-dom";

import Markdown from "../../components/Markdown";
import TeachNav from "../../components/teach/TeachNav";
import {
  Chevron,
  ConfirmButton,
  Empty,
  ErrorLine,
  Failure,
  Loading,
  Page,
  ProgressBar,
  ProgressChip,
  RequireRole,
  StatusChip,
  TierTag,
  Tick,
  formatDate,
  relativeTime,
  useLoad,
} from "../../components/teach/kit";
import { ActivityFeed, ProblemMark, lessonsDone, problemLabel } from "../../components/teach/progress";
import { CopyAction } from "../../components/teach/share";
import { api, chapterNumber, type AccountStatus, type Part, type StudentDetail as Detail } from "../../lib/api";
import { splitPart } from "../../lib/parts";

export default function StudentDetail() {
  return (
    <RequireRole role="teacher">
      <Body />
    </RequireRole>
  );
}

function Body() {
  const { id = "" } = useParams();
  const student = useLoad(() => api.student(id), [id]);

  if (student.error && !student.data) return <Failure error={student.error} onRetry={student.reload} />;
  if (!student.data) return <Loading label="Loading the student…" />;
  const data = student.data;
  const name = data.name || data.username;

  return (
    <Page wide>
      <TeachNav />
      <nav aria-label="Breadcrumb" className="text-[13px] text-ink-3">
        <Link to="/teach/students" className="hover:text-ink">
          Students
        </Link>
        <span className="mx-1.5 text-ink-4">/</span>
        <span className="text-ink-2">{name}</span>
      </nav>

      <header className="mt-2 flex flex-wrap items-start gap-x-6 gap-y-4">
        <div className="min-w-0 flex-[1_1_16rem]">
          <h1 className="font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">{name}</h1>
          <p className="mt-1 text-[13px] text-ink-3">
            {[data.username, data.email].filter(Boolean).join(" · ")}
          </p>
          {data.classes.length > 0 && (
            <p className="mt-1 flex flex-wrap gap-x-2 text-[13px] text-ink-3">
              {data.classes.map((entry) => (
                <Link key={entry.id} to={`/teach/classes/${entry.id}`} className="hover:text-ink">
                  {entry.name}
                </Link>
              ))}
            </p>
          )}
        </div>
        <div className="flex w-full flex-wrap gap-2 sm:w-auto">
          <Link to={`/teach/lessons/new?student=${data.id}`} className="btn btn-primary">
            Create lesson for {data.name ? data.name.split(" ")[0] : "this student"}
          </Link>
          {data.local_account && <ResetPassword id={data.id} name={name} />}
        </div>
      </header>

      <Access id={data.id} name={name} status={data.status} onChange={student.reload} />

      <dl className="mt-5 grid grid-cols-2 gap-px overflow-hidden rounded-lg bg-rule shadow-[inset_0_0_0_1px_var(--rule)] sm:grid-cols-4">
        <Stat label="Overall">
          <span className="font-serif text-[1.5rem] font-semibold tabular-nums text-ink">{Math.round(data.average_percent)}%</span>
        </Stat>
        <Stat label="Lessons">
          <span className="text-[14px] text-ink">{lessonsDone(data.lessons_completed, data.lessons_assigned)}</span>
        </Stat>
        <Stat label="Needs help">
          <span className={`font-serif text-[1.5rem] font-semibold tabular-nums ${data.needs_help > 0 ? "text-bad" : "text-ink"}`}>
            {data.needs_help}
          </span>
        </Stat>
        <Stat label="Last active">
          <span className="text-[14px] text-ink">{relativeTime(data.last_activity_at)}</span>
        </Stat>
      </dl>

      <Chapters id={data.id} name={name} />

      <section aria-labelledby="lessons-title" className="mt-8">
        <h2 id="lessons-title" className="font-serif text-[1.25rem] font-semibold text-ink">
          Lessons
        </h2>
        {data.lessons.length === 0 ? (
          <div className="mt-3">
            <Empty title={`${name} has no lessons yet`}>
              Create a lesson for them and send them the link.
            </Empty>
          </div>
        ) : (
          <ul className="mt-3 space-y-2.5">
            {data.lessons.map((entry) => (
              <LessonCard key={entry.lesson.id} entry={entry} />
            ))}
          </ul>
        )}
      </section>

      <section aria-labelledby="activity-title" className="mt-10">
        <h2 id="activity-title" className="mb-3 font-serif text-[1.25rem] font-semibold text-ink">
          Activity
        </h2>
        {data.activity.length === 0 ? (
          <Empty title="Nothing yet">What {name} reads and solves shows up here.</Empty>
        ) : (
          <ActivityFeed items={data.activity} showStudent={false} />
        )}
      </section>
    </Page>
  );
}

function Stat({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="bg-raise px-3.5 py-3">
      <dt className="text-[11.5px] text-ink-3">{label}</dt>
      <dd className="mt-0.5 leading-tight">{children}</dd>
    </div>
  );
}

function LessonCard({ entry }: { entry: Detail["lessons"][number] }) {
  const { lesson, progress, items, tier } = entry;
  const [open, setOpen] = useState(progress.needs_help);
  const done = new Set(progress.sections_done);
  const stuck = items.problems.filter((problem) => progress.problems[problem.ref] === "stuck");

  return (
    <li className={`rounded-xl border bg-raise ${progress.needs_help ? "border-[color-mix(in_oklab,var(--bad)_40%,var(--rule))]" : "border-rule"}`}>
      <div className="p-3.5 sm:p-4">
        <div className="flex flex-wrap items-start gap-x-3 gap-y-1">
          <Link to={`/teach/lessons/${lesson.id}?tab=progress`} className="min-w-0 flex-1 text-[15px] font-medium leading-snug text-ink hover:text-accent">
            {lesson.title}
          </Link>
          <ProgressChip state={progress.state} needsHelp={progress.needs_help} />
        </div>
        <p className="mt-0.5 flex flex-wrap items-center gap-x-2 gap-y-0.5 text-[12.5px] text-ink-3">
          {lesson.chapter_title !== lesson.title && <span>{lesson.chapter_title}</span>}
          <TierTag tier={tier} />
          {lesson.class_name && (
            <>
              <span className="text-ink-4">·</span>
              <span>{lesson.class_name}</span>
            </>
          )}
          {lesson.scheduled_on && (
            <>
              <span className="text-ink-4">·</span>
              <span>{formatDate(lesson.scheduled_on)}</span>
            </>
          )}
          {lesson.status === "draft" && <StatusChip status="draft" />}
        </p>
        <div className="mt-2.5 flex flex-wrap items-center gap-x-4 gap-y-1">
          <ProgressBar percent={progress.percent} state={progress.state} className="min-w-40 flex-1" />
          <span className="text-[12px] text-ink-3">
            {progress.sections_done.length}/{progress.sections_total} sections ·{" "}
            {Object.values(progress.problems).filter((status) => status === "solved" || status === "attempted").length}/
            {progress.problems_total} problems
            {progress.slides_total > 0 && ` · slide ${progress.slides_seen} of ${progress.slides_total}`}
          </span>
        </div>
        {stuck.length > 0 && !open && (
          <p className="mt-2 text-[12.5px] text-bad">
            Stuck on: {stuck.map((problem) => problem.title).join(", ")}
          </p>
        )}
        <div className="mt-2 flex flex-wrap items-center gap-2 text-[12px] text-ink-4">
          <button
            type="button"
            aria-expanded={open}
            onClick={() => setOpen((v) => !v)}
            className="btn btn-ghost -ml-2 min-h-7! px-2! text-[12.5px]!"
          >
            {open ? "Hide details" : "Show sections and problems"}
            <Chevron open={open} />
          </button>
          <span className="flex-1" />
          <span>Last active {relativeTime(progress.last_activity_at)}</span>
        </div>
      </div>

      {open && (
        <div className="grid gap-5 border-t border-rule px-3.5 pb-4 pt-3 sm:grid-cols-2 sm:px-4">
          <div>
            <p className="text-[12px] font-semibold text-ink-3">Sections</p>
            {items.sections.length === 0 ? (
              <p className="mt-1 text-[13px] text-ink-4">None in this lesson.</p>
            ) : (
              <ul className="mt-1 space-y-1">
                {items.sections.map((section) => {
                  const read = done.has(section.id);
                  return (
                    <li key={section.id} className="flex items-start gap-2 text-[13px] leading-snug">
                      <span
                        className={`mt-px inline-flex size-4 shrink-0 items-center justify-center rounded-full ${
                          read ? "bg-[color-mix(in_oklab,var(--good)_16%,transparent)] text-good" : "shadow-[inset_0_0_0_1.3px_var(--rule-strong)]"
                        }`}
                      >
                        {read && <Tick />}
                      </span>
                      <span className={`min-w-0 flex-1 ${read ? "text-ink-2" : "text-ink-3"}`}>
                        <Markdown variant="inline">{section.title}</Markdown>
                        <span className="sr-only">{read ? ", read" : ", not read"}</span>
                      </span>
                    </li>
                  );
                })}
              </ul>
            )}
          </div>
          <div>
            <p className="text-[12px] font-semibold text-ink-3">Problems</p>
            {items.problems.length === 0 ? (
              <p className="mt-1 text-[13px] text-ink-4">None in this lesson.</p>
            ) : (
              <ul className="mt-1 space-y-1">
                {items.problems.map((problem) => {
                  const status = progress.problems[problem.ref];
                  return (
                    <li
                      key={problem.ref}
                      className={`-mx-1.5 flex items-start gap-2 rounded-md px-1.5 py-0.5 text-[13px] leading-snug ${
                        status === "stuck" ? "bg-[color-mix(in_oklab,var(--bad)_9%,transparent)]" : ""
                      }`}
                    >
                      <ProblemMark status={status} />
                      <span className="min-w-0 flex-1 text-ink-2">
                        <Markdown variant="inline">{problem.title}</Markdown>
                      </span>
                      <span className={`shrink-0 text-[11.5px] ${status === "stuck" ? "font-medium text-bad" : "text-ink-4"}`}>
                        {problemLabel(status)}
                      </span>
                    </li>
                  );
                })}
              </ul>
            )}
          </div>
        </div>
      )}
    </li>
  );
}

const STATUS_TEXT: Record<AccountStatus, string> = {
  pending: "is waiting for your approval, and sees nothing until you approve them.",
  approved: "is approved, and reads the chapters below.",
  rejected: "was turned away, and sees nothing.",
};

/** The account's approval, and the one button that changes it. */
function Access({
  id,
  name,
  status = "approved",
  onChange,
}: {
  id: number;
  name: string;
  status?: AccountStatus;
  onChange: () => void;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

  async function review(next: AccountStatus) {
    setBusy(true);
    setError(null);
    try {
      await api.review(id, next);
      onChange();
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(false);
    }
  }

  const waiting = status !== "approved";
  return (
    <div
      className={`mt-5 flex flex-wrap items-center gap-x-4 gap-y-2 rounded-lg px-4 py-3 ${
        waiting
          ? "bg-[color-mix(in_oklab,var(--warn)_8%,var(--raise))] shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--warn)_35%,var(--rule))]"
          : "bg-chrome shadow-[inset_0_0_0_1px_var(--rule)]"
      }`}
    >
      <p className="min-w-0 flex-[1_1_16rem] text-[13.5px] leading-snug text-ink-2">
        {name} {STATUS_TEXT[status]}
      </p>
      <div className="flex flex-wrap gap-1.5">
        {waiting ? (
          <button type="button" className="btn btn-primary" disabled={busy} onClick={() => void review("approved")}>
            Approve
          </button>
        ) : (
          <ConfirmButton
            label="Take access away"
            confirm="Take access away? They'll see nothing until you approve them again."
            onConfirm={() => review("rejected")}
            busy={busy}
            className="btn btn-ghost"
          />
        )}
        {status === "pending" && (
          <button type="button" className="btn btn-ghost" disabled={busy} onClick={() => void review("rejected")}>
            Reject
          </button>
        )}
      </div>
      <div className="w-full empty:hidden">
        <ErrorLine error={error} />
      </div>
    </div>
  );
}

/**
 * The chapters the student may read, as a checklist grouped by part. A
 * chapter a lesson already opens is marked, since unticking it there changes
 * nothing while the lesson is live.
 */
function Chapters({ id, name }: { id: number; name: string }) {
  const contents = useLoad(() => api.chapters(), []);
  const grants = useLoad(() => api.grants(id), [id]);
  const [chosen, setChosen] = useState<Set<string>>(new Set());
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    if (grants.data) setChosen(new Set(grants.data.granted));
  }, [grants.data]);

  const granted = useMemo(() => new Set(grants.data?.granted ?? []), [grants.data]);
  const viaLesson = useMemo(() => new Set(grants.data?.from_lessons ?? []), [grants.data]);
  const dirty = chosen.size !== granted.size || [...chosen].some((slug) => !granted.has(slug));

  function toggle(slugs: string[], on: boolean) {
    setSaved(false);
    setChosen((current) => {
      const next = new Set(current);
      for (const slug of slugs) {
        if (on) next.add(slug);
        else next.delete(slug);
      }
      return next;
    });
  }

  async function save() {
    setBusy(true);
    setError(null);
    try {
      const order = (contents.data?.parts ?? []).flatMap((part) => part.chapters.map((chapter) => chapter.slug));
      grants.setData(await api.setGrants(id, order.filter((slug) => chosen.has(slug))));
      setSaved(true);
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(false);
    }
  }

  const failed = contents.error ?? grants.error;
  return (
    <section aria-labelledby="chapters-title" className="mt-8">
      <div className="flex flex-wrap items-end gap-3">
        <div className="min-w-0 flex-[1_1_16rem]">
          <h2 id="chapters-title" className="font-serif text-[1.25rem] font-semibold text-ink">
            Chapters
          </h2>
          <p className="mt-0.5 text-[13px] leading-snug text-ink-3">
            {name} reads the chapters you tick, every level of each, and the chapter of any lesson they have.
          </p>
        </div>
        {contents.data && grants.data && (
          <div className="flex items-center gap-2">
            {saved && !dirty && (
              <span role="status" className="text-[12.5px] text-good">
                Saved
              </span>
            )}
            <span className="text-[12.5px] text-ink-3">{chosen.size} ticked</span>
            <button type="button" className="btn btn-primary" disabled={busy || !dirty} onClick={() => void save()}>
              {busy ? "Saving…" : "Save chapters"}
            </button>
          </div>
        )}
      </div>
      <ErrorLine error={error} />
      {failed && !(contents.data && grants.data) ? (
        <Failure
          error={failed}
          onRetry={() => {
            contents.reload();
            grants.reload();
          }}
        />
      ) : !(contents.data && grants.data) ? (
        <Loading label="Loading the chapters…" />
      ) : (
        <div className="mt-3 grid gap-3 md:grid-cols-2">
          {contents.data.parts.map((part) => (
            <PartChecklist key={part.part} part={part} chosen={chosen} viaLesson={viaLesson} onToggle={toggle} />
          ))}
        </div>
      )}
    </section>
  );
}

function PartChecklist({
  part,
  chosen,
  viaLesson,
  onToggle,
}: {
  part: Part;
  chosen: Set<string>;
  viaLesson: Set<string>;
  onToggle: (slugs: string[], on: boolean) => void;
}) {
  const { number, name } = splitPart(part.part);
  const slugs = part.chapters.map((chapter) => chapter.slug);
  const all = slugs.every((slug) => chosen.has(slug));
  return (
    <fieldset className="rounded-xl border border-rule bg-raise p-3.5">
      <legend className="sr-only">{part.part}</legend>
      <div className="flex items-center gap-2">
        <p className="min-w-0 flex-1 text-[13px] font-semibold text-ink">
          {number && <span className="text-ink-4">Part {number} · </span>}
          {name}
        </p>
        <button type="button" className="btn btn-ghost min-h-7! px-2! text-[12.5px]!" onClick={() => onToggle(slugs, !all)}>
          {all ? "Untick all" : "Tick all"}
        </button>
      </div>
      <ul className="mt-1.5 space-y-0.5">
        {part.chapters.map((chapter) => (
          <li key={chapter.slug}>
            <label className="-mx-1.5 flex cursor-pointer items-start gap-2 rounded-md px-1.5 py-1 text-[13.5px] leading-snug hover:bg-[color-mix(in_oklab,var(--ink)_4%,transparent)]">
              <input
                type="checkbox"
                className="mt-0.5 size-4 shrink-0 accent-[var(--accent)]"
                checked={chosen.has(chapter.slug)}
                onChange={(event) => onToggle([chapter.slug], event.target.checked)}
              />
              <span className="min-w-0 flex-1 text-ink-2">
                <span className="tabular-nums text-ink-4">{chapterNumber(chapter.slug)}</span> {chapter.title}
              </span>
              {viaLesson.has(chapter.slug) && (
                <span className="shrink-0 text-[11.5px] text-ink-4" title="A lesson they have opens this chapter">
                  in a lesson
                </span>
              )}
            </label>
          </li>
        ))}
      </ul>
    </fieldset>
  );
}

/**
 * Makes a new password for a student who signed up on this site, such as one
 * who forgot theirs. The password shows once, because the server keeps only
 * its hash.
 */
function ResetPassword({ id, name }: { id: number; name: string }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [password, setPassword] = useState<string | null>(null);

  async function reset() {
    setBusy(true);
    setError(null);
    try {
      setPassword((await api.resetPassword(id)).password);
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(false);
    }
  }

  if (password) {
    return (
      <div role="status" className="w-full rounded-xl border border-rule-strong bg-raise p-4 sm:w-auto sm:max-w-md">
        <p className="text-[13px] font-medium text-ink">New password for {name}</p>
        <div className="mt-2 flex flex-wrap items-center gap-2">
          <code className="rounded-md bg-sunk px-2.5 py-1.5 font-mono text-[16px] font-semibold tracking-[0.06em] text-ink">
            {password}
          </code>
          <CopyAction value={password} label="Copy" />
        </div>
        <p className="mt-2 text-[12.5px] leading-snug text-warn">
          Copy it now: you can't see it again. {name} is signed out everywhere and signs in with this password.
        </p>
        <button type="button" className="btn btn-ghost mt-2 -ml-2" onClick={() => setPassword(null)}>
          Done
        </button>
      </div>
    );
  }

  return (
    <div className="flex flex-col items-start gap-1">
      <ConfirmButton
        label="Reset password"
        confirm="Reset? Their old password stops working."
        onConfirm={reset}
        busy={busy}
        className="btn btn-secondary"
      />
      <ErrorLine error={error} />
    </div>
  );
}
