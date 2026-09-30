import { useDeferredValue, useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";

import Markdown from "../../components/Markdown";
import Problems from "../../components/Problems";
import { TIER_LABEL } from "../../components/TierSwitch";
import MemberPicker from "../../components/teach/MemberPicker";
import TeachNav from "../../components/teach/TeachNav";
import {
  ConfirmButton,
  Empty,
  ErrorLine,
  Failure,
  Field,
  Loading,
  Page,
  ProgressBar,
  ProgressChip,
  RequireRole,
  STATUSES,
  StatusChip,
  Tabs,
  TierSelect,
  TierTag,
  formatDate,
  loadChapter,
  plural,
  relativeTime,
  statusLabel,
  useLoad,
} from "../../components/teach/kit";
import { ProblemMark, needHelp } from "../../components/teach/progress";
import { ShareCard, audienceText } from "../../components/teach/share";
import {
  api,
  TIERS,
  type Chapter,
  type ClassSummary,
  type ExtraSlide,
  type Lesson,
  type LessonEdit,
  type MemberRef,
  type Slide,
  type StudentSummary,
  type Tailoring,
  type Tier,
} from "../../lib/api";
import { deckOrder, pickSections, problemRef, problemsFor, type ProblemKind } from "../../lib/lessons";
import { KIND_LABEL, sections as readSections } from "../../lib/outline";

type Tab = "progress" | "plan" | "slides" | "students";

/**
 * The parts of a lesson this page edits and saves together. Who the lesson is
 * for saves as soon as it changes, the way tailoring does, so it isn't here.
 */
type Draft = Required<Omit<LessonEdit, "class_id" | "audience" | "practice" | "practice_visible" | "practice_more">>;

function draftOf(lesson: Lesson): Draft {
  return {
    title: lesson.title,
    tier: lesson.tier,
    scheduled_on: lesson.scheduled_on,
    duration_minutes: lesson.duration_minutes,
    status: lesson.status,
    objectives: lesson.objectives ?? "",
    teacher_notes: lesson.teacher_notes ?? "",
    student_notes: lesson.student_notes ?? "",
    sections: lesson.sections,
    problems: lesson.problems,
    hidden_slides: lesson.hidden_slides ?? [],
    extra_slides: lesson.extra_slides ?? [],
  };
}

/** Only the fields that differ, so a save never overwrites what it didn't touch. */
function changes(base: Draft, draft: Draft): LessonEdit {
  const out: Record<string, unknown> = {};
  for (const key of Object.keys(draft) as (keyof Draft)[]) {
    if (JSON.stringify(base[key]) !== JSON.stringify(draft[key])) out[key] = draft[key];
  }
  return out as LessonEdit;
}

/**
 * One lesson. The top of the page is what a teacher does most: share the
 * link, publish a draft, and present. Below it, four tabs: how each student
 * is doing, what the lesson teaches, its slides, and who it's for, including
 * how it differs for particular students.
 */
export default function LessonEditor() {
  return (
    <RequireRole role="teacher">
      <Editor />
    </RequireRole>
  );
}

function Editor() {
  const { id = "" } = useParams();
  const lesson = useLoad(() => api.lesson(id), [id]);
  if (lesson.error && !lesson.data) return <Failure error={lesson.error} onRetry={lesson.reload} />;
  if (!lesson.data) return <Loading label="Loading the lesson…" />;
  return <EditorBody key={lesson.data.id} lesson={lesson.data} setLesson={lesson.setData} />;
}

function EditorBody({
  lesson,
  setLesson,
}: {
  lesson: Lesson;
  setLesson: (update: Lesson | ((current: Lesson) => Lesson)) => void;
}) {
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const raw = params.get("tab");
  const tab: Tab = raw === "plan" || raw === "slides" || raw === "students" ? raw : "progress";
  const previewing = params.get("view") === "preview";

  const [base, setBase] = useState<Draft>(() => draftOf(lesson));
  const [draft, setDraft] = useState<Draft>(base);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [savedAt, setSavedAt] = useState(0);
  const [sharing, setSharing] = useState<"rotate" | "publish" | null>(null);
  const [shareError, setShareError] = useState<unknown>(null);

  const chapter = useLoad(() => loadChapter(lesson.chapter_slug), [lesson.chapter_slug]);
  const deck = useLoad(() => api.slides(lesson.chapter_slug, draft.tier), [lesson.chapter_slug, draft.tier]);

  const edit = changes(base, draft);
  const dirty = Object.keys(edit).length > 0;

  // A reload or a closed tab would lose the edits, so the browser asks first.
  useEffect(() => {
    if (!dirty) return;
    function onUnload(event: BeforeUnloadEvent) {
      event.preventDefault();
    }
    window.addEventListener("beforeunload", onUnload);
    return () => window.removeEventListener("beforeunload", onUnload);
  }, [dirty]);

  function set<K extends keyof Draft>(key: K, value: Draft[K]) {
    setDraft((current) => ({ ...current, [key]: value }));
  }

  function show(next: Tab, view?: "preview") {
    const out: Record<string, string> = {};
    if (next !== "progress") out.tab = next;
    if (view) out.view = view;
    setParams(out, { replace: true });
  }

  async function save() {
    setSaving(true);
    setError(null);
    try {
      const saved = await api.updateLesson(lesson.id, edit);
      setLesson(saved);
      const next = draftOf(saved);
      setBase(next);
      setDraft(next);
      setSavedAt(Date.now());
    } catch (caught) {
      setError(caught);
    } finally {
      setSaving(false);
    }
  }

  /** Publishing saves the status alone and leaves any other unsaved edit as it is. */
  async function publish() {
    setSharing("publish");
    setShareError(null);
    try {
      const saved = await api.updateLesson(lesson.id, { status: "planned" });
      setLesson(saved);
      setBase((current) => ({ ...current, status: saved.status }));
      setDraft((current) => ({ ...current, status: saved.status }));
    } catch (caught) {
      setShareError(caught);
    } finally {
      setSharing(null);
    }
  }

  async function rotate() {
    setSharing("rotate");
    setShareError(null);
    try {
      setLesson(await api.rotateShareCode(lesson.id));
    } catch (caught) {
      setShareError(caught);
    } finally {
      setSharing(null);
    }
  }

  async function remove() {
    try {
      await api.deleteLesson(lesson.id);
      navigate(lesson.class_id === null ? "/teach" : `/teach/classes/${lesson.class_id}`, { replace: true });
    } catch (caught) {
      setError(caught);
    }
  }

  const available = chapter.data?.available ?? [lesson.tier];
  const body = chapter.data?.tiers[draft.tier];
  const isDraft = lesson.status === "draft";

  return (
    <Page wide>
      <TeachNav />
      <nav aria-label="Breadcrumb" className="flex flex-wrap text-[13px] text-ink-3">
        <Link to="/teach" className="hover:text-ink">
          Lessons
        </Link>
        {lesson.class_id !== null && (
          <>
            <span className="mx-1.5 text-ink-4">/</span>
            <Link to={`/teach/classes/${lesson.class_id}`} className="hover:text-ink">
              {lesson.class_name ?? "Class"}
            </Link>
          </>
        )}
      </nav>

      <header className="mt-2 flex flex-wrap items-start gap-3">
        <div className="min-w-0 flex-[1_1_16rem]">
          <h1 className="font-serif text-[1.8rem] font-semibold leading-tight tracking-[-0.015em] text-ink">
            {draft.title || lesson.chapter_title}
          </h1>
          <p className="mt-1.5 flex flex-wrap items-center gap-x-2 gap-y-1 text-[12.5px] text-ink-3">
            <StatusChip status={lesson.status} />
            <Link to={`/chapters/${lesson.chapter_slug}`} className="hover:text-ink">
              {lesson.chapter_title}
            </Link>
            <span className="text-ink-4">·</span>
            <TierTag tier={draft.tier} />
            <span className="text-ink-4">·</span>
            <span>{audienceText(lesson)}</span>
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link
            to={`/teach/lessons/${lesson.id}/present`}
            className="btn btn-secondary"
            title={dirty ? "Presents the saved lesson. Save first to include your changes." : undefined}
          >
            Present
          </Link>
          <button
            type="button"
            className="btn btn-secondary"
            aria-pressed={previewing}
            onClick={() => show(tab, previewing ? undefined : "preview")}
          >
            {previewing ? "Back to editing" : "Preview as student"}
          </button>
        </div>
      </header>

      {isDraft && (
        <div className="mt-4 flex flex-wrap items-center gap-3 rounded-xl bg-[color-mix(in_oklab,var(--warn)_9%,var(--raise))] px-4 py-3 shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--warn)_30%,transparent)]">
          <p className="min-w-0 flex-1 text-[13.5px] leading-snug text-ink-2">
            <span className="font-medium text-ink">This lesson is a draft.</span> Students who open the link join it, but
            they see it only after you publish it.
          </p>
          <button type="button" className="btn btn-primary" onClick={publish} disabled={sharing !== null}>
            {sharing === "publish" ? "Publishing…" : "Publish"}
          </button>
        </div>
      )}

      <div className="mt-4">
        <ShareCard
          url={lesson.share_url}
          code={lesson.share_code}
          title={lesson.title}
          onRotate={rotate}
          rotating={sharing === "rotate"}
          error={shareError}
        />
      </div>

      {previewing ? (
        <div className="mt-6 pb-20">
          <Preview lesson={lesson} draft={draft} chapter={chapter.data} dirty={dirty} />
        </div>
      ) : (
        <>
          <div className="mt-6">
            <Tabs
              label="Lesson"
              value={tab}
              onChange={(next) => show(next)}
              tabs={[
                { id: "progress", label: "Progress", count: lesson.progress_summary.students || undefined },
                { id: "plan", label: "Plan" },
                { id: "slides", label: "Slides" },
                { id: "students", label: "Who it's for" },
              ]}
            />
          </div>

          <div className="mt-5 pb-20">
            {tab === "progress" && <ProgressTab lesson={lesson} onShowStudents={() => show("students")} />}
            {tab === "plan" && (
              <div className="space-y-10">
                <Details
                  draft={draft}
                  set={set}
                  setDraft={setDraft}
                  available={available}
                  lesson={lesson}
                  chapter={chapter.data}
                />
                {chapter.error && !chapter.data ? (
                  <Failure error={chapter.error} onRetry={chapter.reload} />
                ) : !chapter.data ? (
                  <Loading label="Loading the chapter…" />
                ) : !body ? (
                  <Empty title={`This chapter isn't written at the ${TIER_LABEL[draft.tier].toLowerCase()} level`}>
                    Pick another level.
                  </Empty>
                ) : (
                  <Content chapter={chapter.data} tier={draft.tier} draft={draft} set={set} />
                )}
                <div className="border-t border-rule pt-5">
                  <ConfirmButton label="Delete lesson" confirm="Delete it, with all its progress?" onConfirm={remove} />
                </div>
              </div>
            )}
            {tab === "slides" &&
              (deck.error && !deck.data ? (
                <Failure error={deck.error} onRetry={deck.reload} />
              ) : !deck.data ? (
                <Loading label="Loading the slides…" />
              ) : (
                <Slides derived={deck.data.slides} draft={draft} set={set} lessonId={lesson.id} dirty={dirty} />
              ))}
            {tab === "students" && <Audience lesson={lesson} chapter={chapter.data} setLesson={setLesson} />}
          </div>
        </>
      )}

      {/* The save bar covers the page's bottom edge only while there is something to save. */}
      {(dirty || error || savedAt > 0) && (
        <SaveBar
          dirty={dirty}
          saving={saving}
          error={error}
          savedAt={savedAt}
          onSave={save}
          onDiscard={() => {
            setDraft(base);
            setError(null);
          }}
        />
      )}
    </Page>
  );
}

function SaveBar({
  dirty,
  saving,
  error,
  savedAt,
  onSave,
  onDiscard,
}: {
  dirty: boolean;
  saving: boolean;
  error: unknown;
  savedAt: number;
  onSave: () => void;
  onDiscard: () => void;
}) {
  const [justSaved, setJustSaved] = useState(false);
  useEffect(() => {
    if (!savedAt) return;
    setJustSaved(true);
    const timer = window.setTimeout(() => setJustSaved(false), 2000);
    return () => window.clearTimeout(timer);
  }, [savedAt]);

  if (!dirty && !error && !justSaved) return null;

  return (
    <div className="pointer-events-none fixed inset-x-0 bottom-0 z-30 flex justify-center px-3 pb-3">
      <div className="menu fade-in pointer-events-auto flex w-full max-w-xl flex-wrap items-center gap-2 px-3! py-2!">
        <div className="min-w-0 flex-1 text-[13px]" aria-live="polite">
          {error ? <ErrorLine error={error} /> : dirty ? <span className="text-ink-2">Unsaved changes</span> : <span className="text-good">Saved</span>}
        </div>
        {dirty && (
          <>
            <button type="button" className="btn btn-ghost" onClick={onDiscard} disabled={saving}>
              Discard
            </button>
            <button type="button" className="btn btn-primary" onClick={onSave} disabled={saving}>
              {saving ? "Saving…" : "Save changes"}
            </button>
          </>
        )}
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------------
   Progress.
   ------------------------------------------------------------------------ */

/**
 * Every student against every section and problem. On a phone the table
 * scrolls sideways with the names pinned, rather than squeezing the columns.
 */
function ProgressTab({ lesson, onShowStudents }: { lesson: Lesson; onShowStudents: () => void }) {
  const report = useLoad(() => api.lessonProgress(lesson.id), [lesson.id]);

  if (report.error && !report.data) return <Failure error={report.error} onRetry={report.reload} />;
  if (!report.data) return <Loading label="Loading progress…" />;
  const { items, students } = report.data;

  if (students.length === 0) {
    return (
      <Empty title="No one has joined yet">
        Send the share link. Students appear here as soon as they open it.
        {lesson.class_id === null && (
          <div className="mt-3">
            <button type="button" className="btn btn-secondary" onClick={onShowStudents}>
              Add students by name
            </button>
          </div>
        )}
      </Empty>
    );
  }

  const rows = [...students].sort(
    (a, b) =>
      Number(b.progress.needs_help) - Number(a.progress.needs_help) ||
      (a.student.name || a.student.username).localeCompare(b.student.name || b.student.username),
  );
  const count = (state: string) => students.filter((row) => row.progress.state === state).length;
  const help = students.filter((row) => row.progress.needs_help).length;
  const average = Math.round(students.reduce((sum, row) => sum + row.progress.percent, 0) / students.length);

  return (
    <div>
      <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-[13px] text-ink-3">
        <span>
          <span className="font-medium text-ink">{count("completed")}</span> of {plural(students.length, "student")} done
        </span>
        <span>{count("in_progress")} in progress</span>
        <span>{count("not_started")} not started</span>
        {help > 0 && <span className="font-medium text-bad">{needHelp(help)}</span>}
        <span>Average {average}%</span>
        <span className="flex-1" />
        <button type="button" className="btn btn-ghost" onClick={report.reload} disabled={report.loading}>
          {report.loading ? "Refreshing…" : "Refresh"}
        </button>
      </div>

      <div className="mt-3 overflow-x-auto overscroll-x-contain rounded-lg shadow-[inset_0_0_0_1px_var(--rule)]">
        <table className="w-full border-collapse text-[12.5px]">
          <thead>
            <tr className="border-b border-rule-strong align-bottom">
              <th scope="col" className="sticky left-0 z-10 min-w-36 bg-raise px-3 py-2 text-left font-medium text-ink-3">
                Student
              </th>
              <th scope="col" className="min-w-32 px-2 py-2 text-left font-medium text-ink-3">
                Progress
              </th>
              <th scope="col" className="px-2 py-2 text-left font-medium text-ink-3">
                Last active
              </th>
              {items.sections.map((section, index) => (
                <th
                  key={section.id}
                  scope="col"
                  title={section.title}
                  className={`w-16 min-w-16 px-1.5 py-2 text-left font-medium text-ink-3 ${index === 0 ? "border-l border-rule" : ""}`}
                >
                  <span className="block tabular-nums text-ink-4">§{index + 1}</span>
                  <span className="line-clamp-2 text-[11px] font-normal leading-snug">
                    <Markdown variant="inline">{section.title}</Markdown>
                  </span>
                </th>
              ))}
              {items.problems.map((problem, index) => (
                <th
                  key={problem.ref}
                  scope="col"
                  title={problem.title}
                  className={`w-16 min-w-16 px-1.5 py-2 text-left font-medium text-ink-3 ${index === 0 ? "border-l border-rule" : ""}`}
                >
                  <span className="block tabular-nums text-ink-4">P{index + 1}</span>
                  <span className="line-clamp-2 text-[11px] font-normal leading-snug">
                    <Markdown variant="inline">{problem.title}</Markdown>
                  </span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map(({ student, progress }) => {
              const read = new Set(progress.sections_done);
              return (
                <tr
                  key={student.id}
                  className={`border-b border-rule ${progress.needs_help ? "bg-[color-mix(in_oklab,var(--bad)_5%,transparent)]" : ""}`}
                >
                  <th scope="row" className="sticky left-0 z-10 max-w-48 bg-raise px-3 py-2 text-left font-medium">
                    <Link to={`/teach/students/${student.id}`} className="block truncate text-ink hover:text-accent">
                      {student.name || student.username}
                    </Link>
                    <span className="mt-0.5 block">
                      <ProgressChip state={progress.state} needsHelp={progress.needs_help} />
                    </span>
                  </th>
                  <td className="px-2 py-2">
                    <ProgressBar percent={progress.percent} state={progress.state} />
                    {progress.slides_total > 0 && (
                      <span className="mt-0.5 block text-[11px] text-ink-4">
                        Slide {progress.slides_seen} of {progress.slides_total}
                      </span>
                    )}
                  </td>
                  <td className="whitespace-nowrap px-2 py-2 text-ink-3">{relativeTime(progress.last_activity_at)}</td>
                  {items.sections.map((section, index) => (
                    <td key={section.id} className={`px-1.5 py-2 ${index === 0 ? "border-l border-rule" : ""}`}>
                      {read.has(section.id) ? (
                        <span
                          title={`${section.title}: read`}
                          className="inline-flex size-5 items-center justify-center rounded-full bg-[color-mix(in_oklab,var(--good)_16%,transparent)] text-[11px] font-bold text-good"
                        >
                          <span aria-hidden>✓</span>
                          <span className="sr-only">Read</span>
                        </span>
                      ) : (
                        <ProblemMark status={null} title={`${section.title}: not read`} />
                      )}
                    </td>
                  ))}
                  {items.problems.map((problem, index) => (
                    <td key={problem.ref} className={`px-1.5 py-2 ${index === 0 ? "border-l border-rule" : ""}`}>
                      <ProblemMark status={progress.problems[problem.ref]} title={problem.title} />
                    </td>
                  ))}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <p className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-[12px] text-ink-4">
        <span className="inline-flex items-center gap-1">
          <ProblemMark status="solved" /> Solved or read
        </span>
        <span className="inline-flex items-center gap-1">
          <ProblemMark status="attempted" /> Attempted
        </span>
        <span className="inline-flex items-center gap-1">
          <ProblemMark status="stuck" /> Needs help
        </span>
        <span className="inline-flex items-center gap-1">
          <ProblemMark status={null} /> Not yet
        </span>
      </p>
    </div>
  );
}

/* ------------------------------------------------------------------------
   Preview.
   ------------------------------------------------------------------------ */

/** The lesson as a student at the lesson's own level sees it, unsaved edits included. */
function Preview({
  lesson,
  draft,
  chapter,
  dirty,
}: {
  lesson: Lesson;
  draft: Draft;
  chapter: Chapter | null;
  dirty: boolean;
}) {
  const body = chapter?.tiers[draft.tier];
  const text = useMemo(() => (body ? pickSections(body.body, draft.sections) : ""), [body, draft.sections]);
  const problems = useMemo(
    () => (chapter ? problemsFor(chapter, draft.tier, draft.problems) : null),
    [chapter, draft.tier, draft.problems],
  );

  if (!chapter) return <Loading label="Loading the chapter…" />;

  return (
    <div>
      <p className="rounded-lg bg-chrome px-3.5 py-2.5 text-[13px] leading-snug text-ink-3 shadow-[inset_0_0_0_1px_var(--rule)]">
        This is what a student sees at the {TIER_LABEL[draft.tier].toLowerCase()} level
        {dirty ? ", with your unsaved changes" : ""}. A student you tailored the lesson for sees their own level and
        note, and their slides leave out your speaker notes.
      </p>

      <article className="mx-auto mt-6 max-w-[42rem]">
        <p className="text-[12.5px] text-ink-3">
          {lesson.class_name ?? "Your lesson"}
          {draft.scheduled_on ? ` · ${formatDate(draft.scheduled_on)}` : ""}
        </p>
        <h2 className="mt-1 font-serif text-[1.9rem] font-semibold leading-tight text-ink">
          {draft.title || lesson.chapter_title}
        </h2>
        {draft.objectives.trim() && (
          <div className="mt-4">
            <p className="text-[12.5px] font-semibold text-ink-3">Objectives</p>
            <Markdown variant="plain">{draft.objectives}</Markdown>
          </div>
        )}
        {draft.student_notes.trim() && (
          <div className="mt-4 rounded-lg bg-chrome px-4 py-3 shadow-[inset_0_0_0_1px_var(--rule)]">
            <p className="text-[12.5px] font-semibold text-ink-3">From your teacher</p>
            <Markdown variant="plain">{draft.student_notes}</Markdown>
          </div>
        )}
        {!body ? (
          <p className="mt-6 text-[14px] text-ink-3">This chapter isn't written at this level.</p>
        ) : (
          <div className="mt-6">
            {draft.sections === null && chapter.opening && <Markdown variant="opening">{chapter.opening}</Markdown>}
            <Markdown>{text}</Markdown>
            {problems && (problems.classwork.length > 0 || problems.homework.length > 0) && <Problems problems={problems} />}
          </div>
        )}
      </article>
    </div>
  );
}

/* ------------------------------------------------------------------------
   Who it's for: the class, the members, and tailoring.
   ------------------------------------------------------------------------ */

/** A student the lesson reaches, with the default level their class gives them, if any. */
type Target = { id: number; name: string; username: string; tier: Tier | null; member: boolean };

function Audience({
  lesson,
  chapter,
  setLesson,
}: {
  lesson: Lesson;
  chapter: Chapter | null;
  setLesson: (update: Lesson | ((current: Lesson) => Lesson)) => void;
}) {
  const classes = useLoad(() => api.classes().catch(() => [] as ClassSummary[]), []);
  const students = useLoad(() => api.students().catch(() => [] as StudentSummary[]), []);
  const cls = useLoad(
    () => (lesson.class_id === null ? Promise.resolve(null) : api.teacherClass(lesson.class_id)),
    [lesson.class_id],
  );
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [adding, setAdding] = useState(false);

  async function run(action: () => Promise<Lesson>) {
    setBusy(true);
    setError(null);
    try {
      setLesson(await action());
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(false);
    }
  }

  const candidates = useMemo(() => {
    const byId = new Map<number, MemberRef & { classes?: { id: number; name: string }[] }>();
    for (const student of students.data ?? []) byId.set(student.id, student);
    for (const member of lesson.members) if (!byId.has(member.id)) byId.set(member.id, member);
    return [...byId.values()].sort((a, b) => (a.name || a.username).localeCompare(b.name || b.username));
  }, [students.data, lesson.members]);

  const memberIds = lesson.members.map((member) => member.id);
  const classStudents = lesson.audience === "class" ? (cls.data?.students ?? []) : [];
  const targets: Target[] = [];
  for (const student of classStudents) {
    targets.push({
      id: student.id,
      name: student.name,
      username: student.username,
      tier: student.tier,
      member: memberIds.includes(student.id),
    });
  }
  for (const member of lesson.members) {
    if (!targets.some((target) => target.id === member.id)) {
      const inClass = cls.data?.students.find((student) => student.id === member.id);
      targets.push({ ...member, tier: inClass?.tier ?? null, member: true });
    }
  }

  return (
    <div className="space-y-10">
      <section aria-labelledby="audience-title">
        <h2 id="audience-title" className="font-serif text-[1.2rem] font-semibold text-ink">
          Who sees it
        </h2>
        <div className="mt-3 grid gap-3 sm:grid-cols-[minmax(0,18rem)_minmax(0,1fr)] sm:items-start">
          <Field label="Class" htmlFor="lesson-class" hint="A lesson without a class reaches only the students you add.">
            <select
              id="lesson-class"
              value={lesson.class_id ?? ""}
              disabled={busy || !classes.data}
              onChange={(event) => {
                const next = event.target.value ? Number(event.target.value) : null;
                void run(() =>
                  api.updateLesson(lesson.id, next === null ? { class_id: null, audience: "selected" } : { class_id: next }),
                );
              }}
              className="field py-1.5!"
            >
              <option value="">No class</option>
              {(classes.data ?? []).map((entry) => (
                <option key={entry.id} value={entry.id}>
                  {entry.name}
                </option>
              ))}
            </select>
          </Field>
          {lesson.class_id !== null && (
            <fieldset>
              <legend className="text-[12.5px] font-medium text-ink-3">In the class</legend>
              <div className="mt-1 space-y-1.5">
                {(
                  [
                    ["class", `Everyone in ${lesson.class_name ?? "the class"}`],
                    ["selected", "Only the students listed below"],
                  ] as const
                ).map(([value, label]) => (
                  <label key={value} className="flex min-h-9 cursor-pointer items-center gap-2.5 text-[14px] text-ink-2">
                    <input
                      type="radio"
                      name="audience"
                      checked={lesson.audience === value}
                      disabled={busy}
                      onChange={() => void run(() => api.updateLesson(lesson.id, { audience: value }))}
                      className="size-4 accent-[var(--accent)]"
                    />
                    {label}
                  </label>
                ))}
              </div>
            </fieldset>
          )}
        </div>
      </section>

      <section aria-labelledby="members-title">
        <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
          <h2 id="members-title" className="font-serif text-[1.2rem] font-semibold text-ink">
            {lesson.audience === "class" ? "Also shared with" : "Students"}
          </h2>
          <span className="text-[12.5px] tabular-nums text-ink-4">{lesson.members.length}</span>
          <span className="flex-1" />
          {candidates.length > 0 && (
            <button type="button" className="btn btn-secondary" aria-expanded={adding} onClick={() => setAdding((v) => !v)}>
              {adding ? "Done" : "Add or remove students"}
            </button>
          )}
        </div>
        <p className="mt-1 text-[12.5px] leading-snug text-ink-3">
          Anyone who opens the share link is added here. They see the lesson even if they aren't in its class.
        </p>
        {adding ? (
          <div className="mt-3">
            <MemberPicker
              students={candidates}
              selected={memberIds}
              disabled={busy}
              onChange={(ids) => void run(() => api.setMembers(lesson.id, ids))}
            />
          </div>
        ) : lesson.members.length === 0 ? (
          <p className="mt-3 text-[13.5px] text-ink-3">
            {candidates.length === 0 ? "No one yet. Send the share link to get started." : "No one yet."}
          </p>
        ) : (
          <ul className="mt-3 flex flex-wrap gap-1.5">
            {lesson.members.map((member) => (
              <li
                key={member.id}
                className="inline-flex items-center gap-1 rounded-full bg-chrome py-0.5 pl-3 pr-1 text-[13px] text-ink-2 shadow-[inset_0_0_0_1px_var(--rule)]"
              >
                <Link to={`/teach/students/${member.id}`} className="hover:text-accent">
                  {member.name || member.username}
                </Link>
                <button
                  type="button"
                  disabled={busy}
                  aria-label={`Remove ${member.name || member.username}`}
                  title="Remove"
                  onClick={() => void run(() => api.setMembers(lesson.id, memberIds.filter((id) => id !== member.id)))}
                  className="inline-flex size-6 items-center justify-center rounded-full text-ink-4 hover:bg-[color-mix(in_oklab,var(--ink)_8%,transparent)] hover:text-ink"
                >
                  <span aria-hidden>×</span>
                </button>
              </li>
            ))}
          </ul>
        )}
        {error ? (
          <div className="mt-2">
            <ErrorLine error={error} />
          </div>
        ) : null}
      </section>

      <section aria-labelledby="tailoring-title">
        <h2 id="tailoring-title" className="font-serif text-[1.2rem] font-semibold text-ink">
          Tailoring
        </h2>
        {cls.error && !cls.data ? (
          <Failure error={cls.error} onRetry={cls.reload} />
        ) : lesson.class_id !== null && !cls.data ? (
          <Loading label="Loading the students…" />
        ) : (
          <TailoringList
            lesson={lesson}
            students={targets}
            chapter={chapter}
            onChange={(tailoring) => setLesson((current) => ({ ...current, tailoring }))}
          />
        )}
      </section>
    </div>
  );
}

function TailoringList({
  lesson,
  students,
  chapter,
  onChange,
}: {
  lesson: Lesson;
  students: Target[];
  chapter: Chapter | null;
  onChange: (tailoring: Tailoring[]) => void;
}) {
  if (students.length === 0) {
    return (
      <p className="mt-2 text-[13.5px] leading-snug text-ink-3">
        Once students join, you can give any of them a different level, a note, or extra problems.
      </p>
    );
  }
  return (
    <div>
      <p className="mt-1 text-[12.5px] leading-snug text-ink-3">
        Give a student a different level, a note of their own, extra problems, or leave the lesson out for them.
        Changes here save as you make them.
      </p>
      <ul className="mt-3 border-t border-rule">
        {students.map((student) => (
          <TailoringRow
            key={student.id}
            lesson={lesson}
            student={student}
            chapter={chapter}
            current={lesson.tailoring.find((entry) => entry.user_id === student.id) ?? null}
            onSaved={(next) => {
              const rest = lesson.tailoring.filter((entry) => entry.user_id !== student.id);
              onChange(next ? [...rest, next] : rest);
            }}
          />
        ))}
      </ul>
    </div>
  );
}

/* ------------------------------------------------------------------------
   Details.
   ------------------------------------------------------------------------ */

function Details({
  draft,
  set,
  setDraft,
  available,
  lesson,
  chapter,
}: {
  draft: Draft;
  set: <K extends keyof Draft>(key: K, value: Draft[K]) => void;
  setDraft: (update: (current: Draft) => Draft) => void;
  available: Tier[];
  lesson: Lesson;
  chapter: Chapter | null;
}) {
  return (
    <div className="grid gap-4 sm:grid-cols-2">
      <Field label="Title" htmlFor="lesson-title" className="sm:col-span-2">
        <input
          id="lesson-title"
          value={draft.title}
          maxLength={200}
          onChange={(event) => set("title", event.target.value)}
          placeholder={lesson.chapter_title}
          className="field"
        />
      </Field>

      <Field label="Date" htmlFor="lesson-date">
        <input
          id="lesson-date"
          type="date"
          value={draft.scheduled_on ?? ""}
          onChange={(event) => set("scheduled_on", event.target.value || null)}
          className="field"
        />
      </Field>
      <Field label="Duration, in minutes" htmlFor="lesson-duration">
        <input
          id="lesson-duration"
          type="number"
          min={1}
          max={600}
          inputMode="numeric"
          value={draft.duration_minutes ?? ""}
          onChange={(event) => set("duration_minutes", event.target.value ? Number(event.target.value) : null)}
          className="field"
        />
      </Field>

      <fieldset>
        <legend className="text-[12.5px] font-medium text-ink-3">Status</legend>
        <div
          role="radiogroup"
          aria-label="Status"
          className="mt-1 inline-flex gap-0.5 rounded-lg bg-chrome p-[3px] shadow-[inset_0_0_0_1px_var(--rule)]"
        >
          {STATUSES.map((status) => (
            <button
              key={status}
              type="button"
              role="radio"
              aria-checked={draft.status === status}
              onClick={() => set("status", status)}
              className={`min-h-8 rounded-md px-3 text-[13px] font-medium transition-colors ${
                draft.status === status
                  ? "bg-raise text-ink shadow-[inset_0_0_0_1px_var(--rule-strong)]"
                  : "text-ink-3 hover:text-ink"
              }`}
            >
              {statusLabel(status)}
            </button>
          ))}
        </div>
        <p className="mt-1 text-[12px] leading-snug text-ink-4">Students see planned and taught lessons, never drafts.</p>
      </fieldset>

      <Field
        label="Level"
        htmlFor="lesson-tier"
        hint="Sections the new level shares stay picked. Problems go back to the whole set."
      >
        <TierSelect
          id="lesson-tier"
          value={draft.tier}
          available={available}
          onChange={(tier) => {
            if (!tier || tier === draft.tier) return;
            // Section ids are headings, and most are shared between levels, so
            // the picked ones that the new level also has stay picked. Problem
            // refs name a level, so they go back to the whole set.
            const next = chapter ? readSections(chapter.tiers[tier]?.body ?? "").map((section) => section.id) : [];
            const kept = draft.sections?.filter((id) => next.includes(id)) ?? null;
            setDraft((current) => ({
              ...current,
              tier,
              sections: kept && kept.length < next.length ? kept : null,
              problems: null,
            }));
          }}
        />
      </Field>

      <Field label="Objectives" htmlFor="lesson-objectives" hint="Students see these." className="sm:col-span-2">
        <textarea
          id="lesson-objectives"
          rows={3}
          value={draft.objectives}
          maxLength={4000}
          onChange={(event) => set("objectives", event.target.value)}
          placeholder="By the end of the lesson, students can…"
          className="field resize-y"
        />
      </Field>
      <Field label="Notes for students" htmlFor="lesson-student-notes" hint="Shown to every student on the lesson." className="sm:col-span-2">
        <textarea
          id="lesson-student-notes"
          rows={3}
          value={draft.student_notes}
          maxLength={4000}
          onChange={(event) => set("student_notes", event.target.value)}
          className="field resize-y"
        />
      </Field>
      <Field label="Teacher notes" htmlFor="lesson-teacher-notes" hint="Only you see these." className="sm:col-span-2">
        <textarea
          id="lesson-teacher-notes"
          rows={4}
          value={draft.teacher_notes}
          maxLength={8000}
          onChange={(event) => set("teacher_notes", event.target.value)}
          className="field resize-y"
        />
      </Field>
    </div>
  );
}

/* ------------------------------------------------------------------------
   Content: sections and problems.
   ------------------------------------------------------------------------ */

function Content({
  chapter,
  tier,
  draft,
  set,
}: {
  chapter: Chapter;
  tier: Tier;
  draft: Draft;
  set: <K extends keyof Draft>(key: K, value: Draft[K]) => void;
}) {
  const body = chapter.tiers[tier]!;
  const outline = useMemo(() => readSections(body.body), [body]);
  const allSections = outline.map((section) => section.id);
  const chosenSections = draft.sections ?? allSections;

  const allProblems = [
    ...body.problems.classwork.map((_, i) => problemRef(tier, "classwork", i)),
    ...body.problems.homework.map((_, i) => problemRef(tier, "homework", i)),
  ];
  const chosenProblems = draft.problems ?? allProblems;

  // Everything ticked is stored as null, which also follows the chapter if
  // its sections or problems change later.
  function pickSections(next: string[]) {
    set("sections", next.length === allSections.length && allSections.every((id) => next.includes(id)) ? null : next);
  }
  function pickProblems(next: string[]) {
    set("problems", next.length === allProblems.length && allProblems.every((ref) => next.includes(ref)) ? null : next);
  }
  function toggle(list: string[], value: string, order: string[]) {
    const next = list.includes(value) ? list.filter((entry) => entry !== value) : [...list, value];
    return order.filter((entry) => next.includes(entry));
  }

  return (
    <div className="grid gap-8 lg:grid-cols-2">
      <section aria-labelledby="sections-title">
        <ListHeader
          id="sections-title"
          title="Sections"
          summary={`${chosenSections.length} of ${allSections.length}`}
          onAll={() => pickSections(allSections)}
          onNone={() => pickSections([])}
        />
        <ul className="mt-2 border-t border-rule">
          {outline.map((section, index) => (
            <li key={section.id} className="border-b border-rule">
              <label className="flex cursor-pointer items-start gap-3 py-2.5 text-[13.5px] leading-snug">
                <input
                  type="checkbox"
                  checked={chosenSections.includes(section.id)}
                  onChange={() => pickSections(toggle(chosenSections, section.id, allSections))}
                  className="mt-0.5 accent-[var(--accent)]"
                />
                <span className="w-6 shrink-0 tabular-nums text-ink-4">§{index + 1}</span>
                <span className="min-w-0 flex-1 text-ink-2">
                  <Markdown variant="inline">{section.title}</Markdown>
                </span>
                {section.kind !== "concept" && <span className="shrink-0 text-[11.5px] text-ink-4">{KIND_LABEL[section.kind]}</span>}
              </label>
            </li>
          ))}
        </ul>
        <p className="mt-2 text-[12.5px] text-ink-3">
          <Link to={`/chapters/${chapter.slug}`} className="text-accent underline decoration-1 underline-offset-[3px]">
            Read the chapter
          </Link>{" "}
          to see what each section covers.
        </p>
      </section>

      <section aria-labelledby="problems-title">
        <ListHeader
          id="problems-title"
          title="Problems"
          summary={`${chosenProblems.length} of ${allProblems.length}`}
          onAll={() => pickProblems(allProblems)}
          onNone={() => pickProblems([])}
          disabled={allProblems.length === 0}
        />
        {allProblems.length === 0 && (
          <p className="mt-3 text-[13.5px] text-ink-3">This level has no classwork or homework.</p>
        )}
        {(["classwork", "homework"] as ProblemKind[]).map((kind) =>
          body.problems[kind].length === 0 ? null : (
            <div key={kind} className="mt-3">
              <p className="text-[12px] font-semibold text-ink-3">{kind === "classwork" ? "Classwork" : "Homework"}</p>
              <ul className="mt-1 border-t border-rule">
                {body.problems[kind].map((problem, index) => {
                  const ref = problemRef(tier, kind, index);
                  return (
                    <li key={ref} className="border-b border-rule">
                      <label className="flex cursor-pointer items-start gap-3 py-2.5 text-[13.5px] leading-snug">
                        <input
                          type="checkbox"
                          checked={chosenProblems.includes(ref)}
                          onChange={() => pickProblems(toggle(chosenProblems, ref, allProblems))}
                          className="mt-0.5 accent-[var(--accent)]"
                        />
                        <span className="w-6 shrink-0 tabular-nums text-ink-4">{index + 1}</span>
                        <span className="min-w-0 flex-1 text-ink-2">
                          <Markdown variant="inline">{problem.title}</Markdown>
                        </span>
                      </label>
                    </li>
                  );
                })}
              </ul>
            </div>
          ),
        )}
      </section>
    </div>
  );
}

function ListHeader({
  id,
  title,
  summary,
  onAll,
  onNone,
  disabled = false,
}: {
  id: string;
  title: string;
  summary: string;
  onAll: () => void;
  onNone: () => void;
  disabled?: boolean;
}) {
  return (
    <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
      <h2 id={id} className="font-serif text-[1.2rem] font-semibold text-ink">
        {title}
      </h2>
      <span className="text-[12.5px] tabular-nums text-ink-4">{summary}</span>
      <span className="flex-1" />
      <button type="button" className="btn btn-ghost min-h-7! px-2! text-[12.5px]!" onClick={onAll} disabled={disabled}>
        Select all
      </button>
      <button type="button" className="btn btn-ghost min-h-7! px-2! text-[12.5px]!" onClick={onNone} disabled={disabled}>
        Clear
      </button>
    </div>
  );
}

/* ------------------------------------------------------------------------
   Slides.
   ------------------------------------------------------------------------ */

const SLIDE_KIND: Record<string, string> = {
  lecture: "Lecture",
  custom: "Custom",
};

function Slides({
  derived,
  draft,
  set,
  lessonId,
  dirty,
}: {
  derived: Slide[];
  draft: Draft;
  set: <K extends keyof Draft>(key: K, value: Draft[K]) => void;
  lessonId: number;
  dirty: boolean;
}) {
  const [editing, setEditing] = useState<ExtraSlide | "new" | null>(null);
  const order = deckOrder(derived, draft.hidden_slides, draft.extra_slides);
  const shown = order.filter((entry) => entry.kind === "custom" || !entry.hidden).length;
  let number = 0;

  function toggleHidden(id: string) {
    const hidden = draft.hidden_slides.includes(id)
      ? draft.hidden_slides.filter((entry) => entry !== id)
      : [...draft.hidden_slides, id];
    set("hidden_slides", hidden);
  }

  function saveCustom(slide: ExtraSlide) {
    const exists = draft.extra_slides.some((entry) => entry.id === slide.id);
    set("extra_slides", exists ? draft.extra_slides.map((entry) => (entry.id === slide.id ? slide : entry)) : [...draft.extra_slides, slide]);
    setEditing(null);
  }

  return (
    <div>
      <div className="flex flex-wrap items-center gap-2">
        <p className="min-w-0 flex-1 text-[13px] text-ink-3">
          {plural(shown, "slide")} in this lesson's deck
          {draft.hidden_slides.length > 0 && `, ${draft.hidden_slides.length} hidden`}.{" "}
          {derived.length > 0
            ? "Slides come from this level's lecture; hide the ones you don't need and add your own. A hidden slide's part of the video is skipped for students too."
            : "This level has no lecture yet, so the deck holds only the slides you add."}
        </p>
        <button type="button" className="btn btn-secondary" onClick={() => setEditing("new")} disabled={editing !== null}>
          Add slide
        </button>
        <Link
          to={`/teach/lessons/${lessonId}/present`}
          className="btn btn-ghost"
          title={dirty ? "Presents the saved lesson. Save first to include your changes." : undefined}
        >
          Present
        </Link>
      </div>

      {editing === "new" && (
        <div className="mt-4">
          <CustomSlideForm derived={derived} onSave={saveCustom} onCancel={() => setEditing(null)} />
        </div>
      )}

      <ol className="mt-4 border-t border-rule">
        {order.map((entry) => {
          if (entry.kind === "derived") {
            const { slide, hidden } = entry;
            if (!hidden) number += 1;
            return (
              <li key={slide.id} className={`flex items-center gap-3 border-b border-rule py-2 ${hidden ? "opacity-55" : ""}`}>
                <span className="w-6 shrink-0 text-right text-[12.5px] tabular-nums text-ink-4">{hidden ? "" : number}</span>
                {slide.image && (
                  <img src={slide.image} alt="" loading="lazy" className="aspect-video w-16 shrink-0 rounded bg-sunk object-cover" />
                )}
                <span className="min-w-0 flex-1">
                  <span className={`block text-[13.5px] leading-snug ${hidden ? "text-ink-3 line-through" : "text-ink-2"}`}>
                    <Markdown variant="inline">{slide.title}</Markdown>
                  </span>
                </span>
                <span className="hidden shrink-0 text-[11.5px] text-ink-4 sm:inline">{SLIDE_KIND[slide.kind] ?? slide.kind}</span>
                <button
                  type="button"
                  aria-pressed={hidden}
                  aria-label={`${hidden ? "Show" : "Hide"} slide: ${slide.title}`}
                  onClick={() => toggleHidden(slide.id)}
                  className="btn btn-ghost min-h-8! w-16 px-2!"
                >
                  {hidden ? "Show" : "Hide"}
                </button>
              </li>
            );
          }
          const { slide } = entry;
          number += 1;
          if (editing !== "new" && editing?.id === slide.id) {
            return (
              <li key={slide.id} className="border-b border-rule py-3">
                <CustomSlideForm derived={derived} initial={slide} onSave={saveCustom} onCancel={() => setEditing(null)} />
              </li>
            );
          }
          return (
            <li key={slide.id} className="flex items-center gap-3 border-b border-rule bg-chrome py-2">
              <span className="w-6 shrink-0 text-right text-[12.5px] tabular-nums text-ink-4">{number}</span>
              <span className="min-w-0 flex-1 text-[13.5px] font-medium leading-snug text-ink">
                <Markdown variant="inline">{slide.title || "Untitled slide"}</Markdown>
              </span>
              <span className="shrink-0 rounded-full px-1.5 text-[11px] font-medium text-accent shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--accent)_35%,transparent)]">
                Custom
              </span>
              <button
                type="button"
                className="btn btn-ghost min-h-8! px-2!"
                onClick={() => setEditing(slide)}
                disabled={editing !== null}
                aria-label={`Edit slide: ${slide.title}`}
              >
                Edit
              </button>
              <ConfirmButton
                label="Delete"
                confirm="Delete?"
                className="btn btn-ghost min-h-8! px-2!"
                onConfirm={() => set("extra_slides", draft.extra_slides.filter((entry) => entry.id !== slide.id))}
              />
            </li>
          );
        })}
      </ol>
      <p className="mt-2 text-[12px] text-ink-4">Hidden and custom slides save with the lesson.</p>
    </div>
  );
}

function CustomSlideForm({
  derived,
  initial,
  onSave,
  onCancel,
}: {
  derived: Slide[];
  initial?: ExtraSlide;
  onSave: (slide: ExtraSlide) => void;
  onCancel: () => void;
}) {
  const [title, setTitle] = useState(initial?.title ?? "");
  const [body, setBody] = useState(initial?.body ?? "");
  const [notes, setNotes] = useState(initial?.notes ?? "");
  const [after, setAfter] = useState<string>(initial?.after ?? derived[derived.length - 1]?.id ?? "");
  // The preview runs the full Markdown pipeline, KaTeX included, so it trails
  // the typing rather than holding each keystroke up.
  const preview = useDeferredValue(body);
  const key = initial?.id ?? "new";

  return (
    <div className="rounded-xl border border-rule-strong bg-raise p-4">
      <p className="text-[13.5px] font-semibold text-ink">{initial ? "Edit slide" : "New slide"}</p>
      <div className="mt-3 grid gap-4 lg:grid-cols-2">
        <div className="space-y-3">
          <Field label="Title" htmlFor={`slide-title-${key}`}>
            <input
              id={`slide-title-${key}`}
              autoFocus
              value={title}
              maxLength={200}
              onChange={(event) => setTitle(event.target.value)}
              className="field py-1.5!"
            />
          </Field>
          <Field
            label="Body"
            htmlFor={`slide-body-${key}`}
            hint="Markdown, with $…$ and $$…$$ for mathematics and ```demo blocks for a live demo."
          >
            <textarea
              id={`slide-body-${key}`}
              rows={8}
              value={body}
              maxLength={20000}
              onChange={(event) => setBody(event.target.value)}
              className="field resize-y font-mono text-[13px]!"
            />
          </Field>
          <Field label="Speaker notes" htmlFor={`slide-notes-${key}`}>
            <textarea
              id={`slide-notes-${key}`}
              rows={3}
              value={notes}
              maxLength={20000}
              onChange={(event) => setNotes(event.target.value)}
              className="field resize-y"
            />
          </Field>
          <Field label="Position" htmlFor={`slide-after-${key}`}>
            <select id={`slide-after-${key}`} value={after} onChange={(event) => setAfter(event.target.value)} className="field py-1.5!">
              {derived.map((slide, index) => (
                <option key={slide.id} value={slide.id}>
                  After {index + 1}. {slide.title}
                </option>
              ))}
              <option value="">At the end</option>
            </select>
          </Field>
        </div>

        <div>
          <p className="text-[12.5px] font-medium text-ink-3">Preview</p>
          <div className="slide-stage mt-1">
            <div className="slide-frame">
              <h2 className="slide-title">{title ? <Markdown variant="inline">{title}</Markdown> : <span className="text-ink-4">Untitled slide</span>}</h2>
              <div className="slide-body">{preview.trim() ? <Markdown>{preview}</Markdown> : null}</div>
            </div>
          </div>
        </div>
      </div>
      <div className="mt-4 flex gap-2">
        <button
          type="button"
          className="btn btn-primary"
          disabled={!title.trim() && !body.trim()}
          onClick={() =>
            onSave({
              id: initial?.id ?? `custom-${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`,
              title: title.trim(),
              body,
              notes,
              after: after || null,
            })
          }
        >
          {initial ? "Update slide" : "Add slide"}
        </button>
        <button type="button" className="btn btn-ghost" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </div>
  );
}

function TailoringRow({
  lesson,
  student,
  chapter,
  current,
  onSaved,
}: {
  lesson: Lesson;
  student: Target;
  chapter: Chapter | null;
  current: Tailoring | null;
  onSaved: (next: Tailoring | null) => void;
}) {
  const [note, setNote] = useState(current?.note ?? "");
  const [open, setOpen] = useState(false);
  const [state, setState] = useState<"idle" | "saving" | "saved">("idle");
  const [error, setError] = useState<unknown>(null);
  const name = student.name || student.username;

  const tailored: Tailoring = current ?? { user_id: student.id, tier: null, note: "", skip: false, extra_problems: [] };
  const available = chapter?.available ?? TIERS.slice();
  const chosen = tailored.tier ?? student.tier ?? lesson.tier;
  const effective = available.includes(chosen) ? chosen : lesson.tier;

  async function save(patch: Partial<Omit<Tailoring, "user_id">>) {
    const next = { ...tailored, ...patch };
    setState("saving");
    setError(null);
    try {
      const saved = await api.tailor(lesson.id, student.id, {
        tier: next.tier,
        note: next.note,
        skip: next.skip,
        extra_problems: next.extra_problems,
      });
      onSaved(saved && typeof saved === "object" && "user_id" in saved ? saved : next);
      setState("saved");
      window.setTimeout(() => setState("idle"), 1400);
    } catch (caught) {
      setError(caught);
      setState("idle");
    }
  }

  async function clear() {
    setState("saving");
    setError(null);
    try {
      await api.untailor(lesson.id, student.id);
      onSaved(null);
      setNote("");
      setState("idle");
    } catch (caught) {
      setError(caught);
      setState("idle");
    }
  }

  // Extra problems can come from any level of the chapter, so a student
  // reading below the class can still get the harder set, and the other way.
  const extraGroups: { tier: Tier; kind: ProblemKind; titles: string[] }[] = [];
  if (chapter) {
    for (const tier of chapter.available) {
      for (const kind of ["classwork", "homework"] as ProblemKind[]) {
        const list = chapter.tiers[tier]?.problems[kind] ?? [];
        if (list.length) extraGroups.push({ tier, kind, titles: list.map((problem) => problem.title) });
      }
    }
  }

  return (
    <li className={`border-b border-rule py-3 ${tailored.skip ? "bg-chrome" : ""}`}>
      <div className="flex flex-wrap items-start gap-x-4 gap-y-2">
        <div className="min-w-[9rem] flex-1">
          <p className="text-[14px] font-medium text-ink">{name}</p>
          <p className="mt-0.5 text-[12px] text-ink-3">
            {tailored.skip ? (
              "Won't see this lesson"
            ) : (
              <>
                Sees it at <TierTag tier={effective} />
                {tailored.extra_problems.length > 0 && ` · ${plural(tailored.extra_problems.length, "extra problem")}`}
              </>
            )}
          </p>
        </div>
        <div className="w-52">
          <TierSelect
            label={`Level for ${name}`}
            value={tailored.tier}
            available={available}
            onChange={(tier) => save({ tier })}
            none={student.tier ? `Their default (${TIER_LABEL[student.tier]})` : "Lesson's level"}
          />
        </div>
        <div className="min-w-[12rem] flex-[2]">
          <input
            aria-label={`Note for ${name}`}
            value={note}
            maxLength={2000}
            placeholder="A note only this student sees"
            onChange={(event) => setNote(event.target.value)}
            onBlur={() => {
              if (note !== tailored.note) void save({ note });
            }}
            className="field py-1.5!"
          />
        </div>
        <label className="flex min-h-9 items-center gap-2 text-[13px] text-ink-2">
          <input
            type="checkbox"
            checked={tailored.skip}
            onChange={(event) => save({ skip: event.target.checked })}
            className="accent-[var(--accent)]"
          />
          Skip
        </label>
      </div>

      <div className="mt-2 flex flex-wrap items-center gap-2">
        <button
          type="button"
          className="btn btn-ghost min-h-7! px-2! text-[12.5px]!"
          aria-expanded={open}
          onClick={() => setOpen((v) => !v)}
          disabled={!chapter || extraGroups.length === 0}
        >
          {open ? "Hide extra problems" : "Extra problems"}
        </button>
        {current && (
          <button type="button" className="btn btn-ghost min-h-7! px-2! text-[12.5px]!" onClick={clear}>
            Reset
          </button>
        )}
        <span className="text-[12px] text-ink-4" aria-live="polite">
          {state === "saving" ? "Saving…" : state === "saved" ? "Saved" : ""}
        </span>
      </div>
      {error ? <ErrorLine error={error} /> : null}

      {open && chapter && (
        <div className="mt-2 grid gap-3 rounded-lg bg-chrome p-3 shadow-[inset_0_0_0_1px_var(--rule)] sm:grid-cols-2">
          {extraGroups.map((group) => (
            <div key={`${group.tier}-${group.kind}`} className="min-w-0">
              <p className="flex items-center gap-2 text-[12px] font-semibold text-ink-3">
                <TierTag tier={group.tier} />
                <span>{group.kind === "classwork" ? "Classwork" : "Homework"}</span>
              </p>
              <ul className="mt-1 space-y-1">
                {group.titles.map((title, index) => {
                  const ref = problemRef(group.tier, group.kind, index);
                  const on = tailored.extra_problems.includes(ref);
                  return (
                    <li key={ref}>
                      <label className="flex cursor-pointer items-start gap-2 text-[13px] leading-snug text-ink-2">
                        <input
                          type="checkbox"
                          checked={on}
                          onChange={() =>
                            save({
                              extra_problems: on
                                ? tailored.extra_problems.filter((entry) => entry !== ref)
                                : [...tailored.extra_problems, ref],
                            })
                          }
                          className="mt-0.5 accent-[var(--accent)]"
                        />
                        <span className="w-4 shrink-0 tabular-nums text-ink-4">{index + 1}</span>
                        <span className="min-w-0 flex-1">
                          <Markdown variant="inline">{title}</Markdown>
                        </span>
                      </label>
                    </li>
                  );
                })}
              </ul>
            </div>
          ))}
        </div>
      )}
    </li>
  );
}
