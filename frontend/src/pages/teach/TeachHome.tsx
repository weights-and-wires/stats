/**
 * The lessons hub: every lesson the teacher has made, with or without a
 * class, and how far its students have got. Each row carries the three things
 * a teacher does with a lesson, which are copy its link, present it, and open
 * it, as plain buttons. Classes and the library live here too, under the same
 * row of links at the top.
 */

import { useMemo, useState, type FormEvent, type ReactNode } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";

import Library from "../../components/teach/Library";
import TeachNav from "../../components/teach/TeachNav";
import {
  Empty,
  ErrorLine,
  Failure,
  Field,
  Loading,
  Page,
  RequireRole,
  STATUSES,
  StatusChip,
  TierSelect,
  TierTag,
  formatDate,
  plural,
  statusLabel,
  useLoad,
} from "../../components/teach/kit";
import { SummaryBar, needHelp } from "../../components/teach/progress";
import { CopyAction, audienceText, classJoinUrl } from "../../components/teach/share";
import {
  api,
  type ClassSummary,
  type LessonListItem,
  type LessonStatus,
  type StudentSummary,
  type Tier,
} from "../../lib/api";
import { useAuth } from "../../lib/auth";

type Tab = "lessons" | "classes" | "library";

export default function TeachHome() {
  return (
    <RequireRole role="teacher">
      <Hub />
    </RequireRole>
  );
}

function Hub() {
  const [params] = useSearchParams();
  const raw = params.get("tab");
  const tab: Tab = raw === "classes" || raw === "library" ? raw : "lessons";

  return (
    <Page wide>
      <TeachNav />
      {tab === "lessons" && <Lessons />}
      {tab === "classes" && <ClassesTab />}
      {tab === "library" && (
        <>
          <Heading
            title="Library"
            blurb="Every chapter at every level, with its reading time and what it holds. Open a chapter to create a lesson from it."
          />
          <div className="mt-6">
            <Library />
          </div>
        </>
      )}
    </Page>
  );
}

function Heading({ title, blurb, action }: { title: string; blurb: string; action?: ReactNode }) {
  return (
    <header className="flex flex-wrap items-end gap-3">
      <div className="min-w-0 flex-[1_1_16rem]">
        <h1 className="font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">{title}</h1>
        <p className="mt-1 max-w-[40rem] text-[14px] leading-snug text-ink-3">{blurb}</p>
      </div>
      {action}
    </header>
  );
}

/* ------------------------------------------------------------------------
   Lessons.
   ------------------------------------------------------------------------ */

/** `class:ID`, `none` for lessons without a class, or empty for every lesson. */
type Group = string;

function Lessons() {
  const lessons = useLoad(() => api.allLessons(), []);
  const students = useLoad(() => api.students().catch(() => [] as StudentSummary[]), []);
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState<LessonStatus | "">("");
  const [group, setGroup] = useState<Group>("");
  const [studentId, setStudentId] = useState<number | null>(null);

  const all = lessons.data ?? [];
  const classOptions = useMemo(() => {
    const seen = new Map<number, string>();
    for (const lesson of all) if (lesson.class_id !== null) seen.set(lesson.class_id, lesson.class_name ?? "Class");
    return [...seen.entries()].sort((a, b) => a[1].localeCompare(b[1]));
  }, [all]);
  const student = (students.data ?? []).find((entry) => entry.id === studentId) ?? null;

  const term = query.trim().toLowerCase();
  const shown = all.filter((lesson) => {
    if (status && lesson.status !== status) return false;
    if (group === "none" && lesson.class_id !== null) return false;
    if (group.startsWith("class:") && lesson.class_id !== Number(group.slice(6))) return false;
    if (student) {
      const member = lesson.members.some((entry) => entry.id === student.id);
      const inClass =
        lesson.audience === "class" && student.classes.some((entry) => entry.id === lesson.class_id);
      if (!member && !inClass) return false;
    }
    if (!term) return true;
    return (
      lesson.title.toLowerCase().includes(term) ||
      lesson.chapter_title.toLowerCase().includes(term) ||
      (lesson.class_name ?? "").toLowerCase().includes(term) ||
      lesson.members.some((entry) => `${entry.name} ${entry.username}`.toLowerCase().includes(term))
    );
  });
  const filtered = !!(term || status || group || student);

  return (
    <div>
      <Heading
        title="Lessons"
        blurb="Each lesson has its own link. Send it to a student, and the lesson appears on their dashboard."
        action={
          <div className="flex flex-wrap gap-2">
            <Link to="/teach/book" className="btn btn-secondary">
              Open the teaching book
            </Link>
            <Link to="/teach/lessons/new" className="btn btn-primary">
              New lesson
            </Link>
          </div>
        }
      />

      {lessons.error && !lessons.data ? (
        <Failure error={lessons.error} onRetry={lessons.reload} />
      ) : !lessons.data ? (
        <Loading label="Loading your lessons…" />
      ) : all.length === 0 ? (
        <div className="mt-6">
          <Empty title="You have no lessons yet">
            Create a lesson from any chapter, pick who it's for, and send the link.
            <div className="mt-3 flex flex-wrap justify-center gap-2">
              <Link to="/teach/lessons/new" className="btn btn-primary">
                New lesson
              </Link>
              <Link to="/teach?tab=library" className="btn btn-secondary">
                Browse the library
              </Link>
            </div>
          </Empty>
        </div>
      ) : (
        <>
          <div className="mt-6 flex flex-wrap items-center gap-2">
            <input
              type="search"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Find a lesson, chapter, or student"
              aria-label="Find a lesson, chapter, or student"
              className="field min-w-0 flex-[1_1_14rem] py-1.5! sm:max-w-72"
            />
            <select
              aria-label="Status"
              value={status}
              onChange={(event) => setStatus(event.target.value as LessonStatus | "")}
              className="field w-auto! py-1.5!"
            >
              <option value="">Any status</option>
              {STATUSES.map((entry) => (
                <option key={entry} value={entry}>
                  {statusLabel(entry)}
                </option>
              ))}
            </select>
            <select
              aria-label="Class"
              value={group}
              onChange={(event) => setGroup(event.target.value)}
              className="field w-auto! max-w-full py-1.5!"
            >
              <option value="">Every class</option>
              <option value="none">Without a class</option>
              {classOptions.map(([id, name]) => (
                <option key={id} value={`class:${id}`}>
                  {name}
                </option>
              ))}
            </select>
            {(students.data?.length ?? 0) > 0 && (
              <select
                aria-label="Student"
                value={studentId ?? ""}
                onChange={(event) => setStudentId(Number(event.target.value) || null)}
                className="field w-auto! max-w-full py-1.5!"
              >
                <option value="">Every student</option>
                {students.data!.map((entry) => (
                  <option key={entry.id} value={entry.id}>
                    {entry.name || entry.username}
                  </option>
                ))}
              </select>
            )}
            {filtered && (
              <button
                type="button"
                className="btn btn-ghost"
                onClick={() => {
                  setQuery("");
                  setStatus("");
                  setGroup("");
                  setStudentId(null);
                }}
              >
                Clear filters
              </button>
            )}
          </div>
          <p className="mt-2 text-[12.5px] text-ink-3">
            {filtered ? `${shown.length} of ${plural(all.length, "lesson")}` : plural(all.length, "lesson")}
          </p>

          {shown.length === 0 ? (
            <p className="py-10 text-center text-[13.5px] text-ink-3">No lesson matches those filters.</p>
          ) : (
            <ul className="mt-3 border-t border-rule">
              {shown.map((lesson) => (
                <LessonRow key={lesson.id} lesson={lesson} />
              ))}
            </ul>
          )}
        </>
      )}
    </div>
  );
}

function LessonRow({ lesson }: { lesson: LessonListItem }) {
  const help = lesson.progress_summary.needs_help;
  return (
    <li className="grid gap-x-5 gap-y-2.5 border-b border-rule py-3.5 md:grid-cols-[minmax(0,1fr)_13rem_auto] md:items-center">
      <div className="min-w-0">
        <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
          <Link
            to={`/teach/lessons/${lesson.id}`}
            className="min-w-0 text-[15px] font-medium leading-snug text-ink hover:text-accent"
          >
            {lesson.title}
          </Link>
          <StatusChip status={lesson.status} />
          {help > 0 && (
            <span className="inline-flex h-5 items-center rounded-full bg-[color-mix(in_oklab,var(--bad)_10%,transparent)] px-2 text-[11.5px] font-medium text-bad">
              {needHelp(help)}
            </span>
          )}
        </div>
        <p className="mt-0.5 flex flex-wrap items-center gap-x-2 gap-y-0.5 text-[12.5px] text-ink-3">
          {lesson.chapter_title !== lesson.title && <span className="min-w-0 truncate">{lesson.chapter_title}</span>}
          <TierTag tier={lesson.tier} />
          <span className="text-ink-4">·</span>
          <span>{audienceText(lesson)}</span>
          {lesson.scheduled_on && (
            <>
              <span className="text-ink-4">·</span>
              <span>{formatDate(lesson.scheduled_on)}</span>
            </>
          )}
        </p>
      </div>
      <SummaryBar summary={lesson.progress_summary} />
      <div className="flex flex-wrap gap-1.5">
        <CopyAction value={lesson.share_url} className="btn btn-secondary" />
        <Link to={`/teach/present/${lesson.id}`} className="btn btn-secondary">
          Present
        </Link>
        <Link to={`/teach/lessons/${lesson.id}`} className="btn btn-ghost">
          Open
        </Link>
      </div>
    </li>
  );
}

/* ------------------------------------------------------------------------
   Classes.
   ------------------------------------------------------------------------ */

function ClassesTab() {
  const { user } = useAuth();
  const classes = useLoad(() => api.classes(), []);
  const [creating, setCreating] = useState(false);

  return (
    <div>
      <Heading
        title="Classes"
        blurb="A class groups students who take the same lessons. Send its invite link once, and every lesson you give the class reaches them."
        action={
          !creating && (
            <button type="button" className="btn btn-primary" onClick={() => setCreating(true)}>
              New class
            </button>
          )
        }
      />

      {creating && (
        <div className="mt-5">
          <NewClass onCancel={() => setCreating(false)} />
        </div>
      )}

      <div className="mt-6">
        {classes.error && !classes.data ? (
          <Failure error={classes.error} onRetry={classes.reload} />
        ) : !classes.data ? (
          <Loading label="Loading your classes…" />
        ) : classes.data.length === 0 ? (
          !creating && (
            <Empty title="You have no classes yet">
              You don't need one to share a lesson. Create a class when several students take the same course.
            </Empty>
          )
        ) : (
          <ul className="grid gap-3 sm:grid-cols-2">
            {classes.data.map((entry) => (
              <li key={entry.id}>
                <ClassCard entry={entry} showTeacher={!!user?.is_admin && entry.teacher.id !== user.id} />
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

function ClassCard({ entry, showTeacher }: { entry: ClassSummary; showTeacher: boolean }) {
  return (
    <div className="flex h-full flex-col rounded-xl border border-rule bg-raise p-4 transition-colors hover:border-rule-strong sm:p-5">
      <Link to={`/teach/classes/${entry.id}`} className="group block">
        <span className="block font-serif text-[1.2rem] font-semibold leading-snug text-ink group-hover:text-accent">
          {entry.name}
        </span>
        {entry.description && (
          <span className="mt-0.5 line-clamp-2 block text-[13.5px] leading-snug text-ink-3">{entry.description}</span>
        )}
      </Link>

      <p className="mt-3 flex flex-wrap items-center gap-x-2 gap-y-1 text-[12.5px] text-ink-3">
        <span>{plural(entry.students, "student")}</span>
        <span className="text-ink-4">·</span>
        <span>{plural(entry.lessons, "lesson")}</span>
        {entry.default_tier && (
          <>
            <span className="text-ink-4">·</span>
            <TierTag tier={entry.default_tier} />
          </>
        )}
        {showTeacher && (
          <>
            <span className="text-ink-4">·</span>
            <span>{entry.teacher.name}</span>
          </>
        )}
      </p>

      <p className="mt-2 flex-1 text-[13px] leading-snug text-ink-2">
        {entry.next_lesson ? (
          <>
            <span className="text-ink-3">Next: </span>
            {entry.next_lesson.title}
            {entry.next_lesson.scheduled_on && (
              <span className="text-ink-3"> · {formatDate(entry.next_lesson.scheduled_on)}</span>
            )}
          </>
        ) : (
          <span className="text-ink-3">Nothing planned yet.</span>
        )}
      </p>

      <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-rule pt-3">
        {entry.join_code && (
          <>
            <CopyAction value={classJoinUrl(entry.join_code)} label="Copy invite link" className="btn btn-secondary" />
            <span className="font-mono text-[13px] font-semibold tracking-[0.12em] text-ink-3">{entry.join_code}</span>
          </>
        )}
        <span className="flex-1" />
        <Link to={`/teach/classes/${entry.id}`} className="btn btn-ghost">
          Open
        </Link>
      </div>
    </div>
  );
}

function NewClass({ onCancel }: { onCancel: () => void }) {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [tier, setTier] = useState<Tier | null>("undergrad");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!name.trim()) return;
    setBusy(true);
    setError(null);
    try {
      const created = await api.createClass({
        name: name.trim(),
        description: description.trim(),
        default_tier: tier,
      });
      navigate(`/teach/classes/${created.id}?tab=roster`);
    } catch (caught) {
      setError(caught);
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="rounded-xl border border-rule-strong bg-raise p-4 sm:p-5">
      <p className="text-[14px] font-semibold text-ink">New class</p>
      <div className="mt-3 grid gap-3 sm:grid-cols-[1fr_12rem]">
        <Field label="Name" htmlFor="class-name">
          <input
            id="class-name"
            autoFocus
            required
            maxLength={120}
            value={name}
            onChange={(event) => setName(event.target.value)}
            placeholder="Year 12 statistics"
            className="field py-1.5!"
          />
        </Field>
        <Field label="Default level" htmlFor="class-tier">
          <TierSelect id="class-tier" value={tier} onChange={setTier} none="No default" />
        </Field>
        <Field label="Description" htmlFor="class-description" className="sm:col-span-2">
          <input
            id="class-description"
            maxLength={500}
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            placeholder="Optional"
            className="field py-1.5!"
          />
        </Field>
      </div>
      <div className="mt-3">
        <ErrorLine error={error} />
      </div>
      <div className="mt-3 flex gap-2">
        <button type="submit" className="btn btn-primary" disabled={busy || !name.trim()}>
          {busy ? "Creating…" : "Create class"}
        </button>
        <button type="button" className="btn btn-ghost" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </form>
  );
}
