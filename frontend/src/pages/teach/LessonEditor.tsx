import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";

import Markdown from "../../components/Markdown";
import TeachNav from "../../components/teach/TeachNav";
import AudiencePanel, { useAudience } from "../../components/teach/editor/AudiencePanel";
import DetailsPanel from "../../components/teach/editor/DetailsPanel";
import Outline, { type OutlineValue } from "../../components/teach/editor/Outline";
import PaneTabs, { type Pane } from "../../components/teach/editor/PaneTabs";
import SlidesPanel from "../../components/teach/editor/SlidesPanel";
import StudentPreview, { type PreviewAs } from "../../components/teach/editor/StudentPreview";
import { changes, draftOf, type Draft } from "../../components/teach/editor/draft";
import {
  ConfirmButton,
  Empty,
  ErrorLine,
  Failure,
  errorMessage,
  Loading,
  ProgressBar,
  ProgressChip,
  RequireRole,
  StatusChip,
  Tabs,
  TierTag,
  loadTeachChapter,
  plural,
  relativeTime,
  useLoad,
  usePopover,
} from "../../components/teach/kit";
import { ProblemMark, needHelp } from "../../components/teach/progress";
import { ShareCard, audienceText } from "../../components/teach/share";
import { ApiError, api, teachApi, type Chapter, type LessonFields, type TeachLesson } from "../../lib/api";

type View = "edit" | "progress";

/**
 * One lesson, in a two-pane editor. On the left, what the lesson teaches as
 * an outline of the chapter at the lesson's level, and its details, slides,
 * and students. On the right, the lesson as a student sees it, drawn live
 * from the edits. Every edit saves by itself a moment after it's made, and
 * the header says whether it has.
 *
 * `?tab=progress` opens how each student is doing. The older `?tab=plan`,
 * `?tab=slides`, and `?tab=students` links open the matching pane.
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
  const lesson = useLoad(() => teachApi.lesson(id), [id]);
  const slug = lesson.data?.chapter_slug;
  const chapter = useLoad(() => (slug ? loadTeachChapter(slug) : Promise.resolve(null)), [slug]);
  const error = lesson.error ?? chapter.error;
  if (error && !(lesson.data && chapter.data)) {
    return (
      <Failure
        error={error}
        onRetry={() => {
          lesson.reload();
          chapter.reload();
        }}
      />
    );
  }
  if (!lesson.data || !chapter.data) return <Loading label="Loading the lesson…" />;
  return <EditorBody key={lesson.data.id} lesson={lesson.data} chapter={chapter.data} setLesson={lesson.setData} />;
}

/**
 * Where the autosave is. `error` is a save that failed on the way, such as a
 * dropped connection, and keeps the edit to try again. `rejected` is a save
 * the server refused, such as a due date before the lesson's date: the edit
 * is undone, and the server's reason shows until the next edit.
 */
type SaveState = { kind: "idle" | "pending" | "saving" | "saved" | "error" | "rejected"; at?: number; error?: unknown };

/** A refusal about the edit itself, which sending it again won't fix. */
function refused(error: unknown): boolean {
  return error instanceof ApiError && (error.status === 400 || error.status === 409 || error.status === 422);
}

/**
 * Saves the draft a moment after each edit. Only the fields that differ
 * from what the server has go, and what was sent becomes the new base, so a
 * value the server tidies (a trimmed title, say) never sets off another save.
 *
 * When the server refuses a save, the fields it carried go back to what the
 * server has, unless the teacher has changed them again since, so the
 * preview never shows a value that wasn't saved. Any later edit saves
 * afresh, and a draft that matches the server again clears a failed save.
 */
function useAutosave(
  lessonId: number,
  draft: Draft,
  base: Draft,
  setBase: (update: (current: Draft) => Draft) => void,
  setDraft: (update: (current: Draft) => Draft) => void,
  onSaved: (lesson: TeachLesson) => void,
) {
  const [state, setState] = useState<SaveState>({ kind: "idle" });
  const busy = useRef(false);
  const pending = useMemo(() => {
    const out = changes(base, draft) as Record<string, unknown>;
    // An empty title can't save. It waits until the teacher types one.
    if ("title" in out && !draft.title.trim()) delete out.title;
    return out as LessonFields;
  }, [base, draft]);
  const key = JSON.stringify(pending);
  const dirty = key !== "{}";
  const latest = useRef(pending);
  latest.current = pending;
  const baseRef = useRef(base);
  baseRef.current = base;

  const flush = useCallback(async () => {
    const sent = latest.current;
    if (busy.current || JSON.stringify(sent) === "{}") return;
    busy.current = true;
    setState({ kind: "saving" });
    try {
      const saved = await teachApi.update(lessonId, sent);
      setBase((current) => ({ ...current, ...(sent as Partial<Draft>) }));
      onSaved(saved);
      setState({ kind: "saved", at: Date.now() });
    } catch (caught) {
      if (refused(caught)) {
        const server = baseRef.current as Record<string, unknown>;
        setDraft((current) => {
          const next = { ...current } as Record<string, unknown>;
          for (const [field, value] of Object.entries(sent)) {
            if (JSON.stringify(next[field]) === JSON.stringify(value)) next[field] = server[field];
          }
          return next as Draft;
        });
        setState({ kind: "rejected", error: caught });
      } else {
        setState({ kind: "error", error: caught });
      }
    } finally {
      busy.current = false;
    }
  }, [lessonId, onSaved, setBase, setDraft]);

  useEffect(() => {
    if (!dirty) {
      // The draft matches the server again, so a failed save has nothing left to send.
      setState((current) => (current.kind === "error" || current.kind === "pending" ? { kind: "idle" } : current));
      return;
    }
    // A new edit replaces whatever failed before, and saves in its turn.
    setState((current) => (current.kind === "saving" ? current : { kind: "pending" }));
    const timer = window.setTimeout(() => void flush(), 900);
    return () => window.clearTimeout(timer);
  }, [key, dirty, flush]);

  // A reload or a closed tab would lose an edit that hasn't saved yet.
  useEffect(() => {
    if (!dirty) return;
    function onUnload(event: BeforeUnloadEvent) {
      event.preventDefault();
    }
    window.addEventListener("beforeunload", onUnload);
    return () => window.removeEventListener("beforeunload", onUnload);
  }, [dirty]);

  return { state, dirty, flush };
}

function EditorBody({
  lesson,
  chapter,
  setLesson,
}: {
  lesson: TeachLesson;
  chapter: Chapter;
  setLesson: (update: TeachLesson | ((current: TeachLesson) => TeachLesson)) => void;
}) {
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const raw = params.get("tab");
  const view: View = raw === "progress" ? "progress" : "edit";
  const pane: Pane =
    raw === "details" || raw === "plan" ? "details" : raw === "slides" ? "slides" : raw === "students" ? "students" : "content";
  const created = params.get("created") === "1";

  const [base, setBase] = useState<Draft>(() => draftOf(lesson));
  const [draft, setDraft] = useState<Draft>(base);
  const [mobile, setMobile] = useState<"edit" | "preview">("edit");
  const [previewAs, setPreviewAs] = useState<number | null>(null);
  const [actionError, setActionError] = useState<unknown>(null);
  const [rotating, setRotating] = useState(false);
  const preview = useRef<HTMLDivElement>(null);
  const audience = useAudience(lesson);

  const onSaved = useCallback((saved: TeachLesson) => setLesson(saved), [setLesson]);
  const save = useAutosave(lesson.id, draft, base, setBase, setDraft, onSaved);

  const change = useCallback((patch: Partial<Draft>) => setDraft((current) => ({ ...current, ...patch })), []);

  function show(next: { view?: View; pane?: Pane }) {
    const out: Record<string, string> = {};
    const v = next.view ?? view;
    const p = next.pane ?? pane;
    if (v === "progress") out.tab = "progress";
    else if (p !== "content") out.tab = p;
    setParams(out, { replace: true });
  }

  async function present() {
    await save.flush();
    navigate(`/teach/present/${lesson.id}`);
  }

  async function setStatus(status: Draft["status"]) {
    setActionError(null);
    try {
      await save.flush();
      const saved = await teachApi.update(lesson.id, { status });
      setLesson(saved);
      setBase((current) => ({ ...current, status: saved.status }));
      setDraft((current) => ({ ...current, status: saved.status }));
    } catch (caught) {
      setActionError(caught);
    }
  }

  async function rotate() {
    setRotating(true);
    setActionError(null);
    try {
      const saved = await api.rotateShareCode(lesson.id);
      setLesson((current) => ({ ...current, share_code: saved.share_code, share_url: saved.share_url }));
    } catch (caught) {
      setActionError(caught);
    } finally {
      setRotating(false);
    }
  }

  async function remove() {
    try {
      await api.deleteLesson(lesson.id);
      navigate(lesson.class_id === null ? "/teach" : `/teach/classes/${lesson.class_id}`, { replace: true });
    } catch (caught) {
      setActionError(caught);
    }
  }

  const focus = useCallback((id: string) => {
    setMobile("preview");
    // A problem ref scrolls to its set, and a section to its heading.
    const kind = id.split(":")[1];
    const target = kind ? `#${kind}` : `[id="${id}"]`;
    window.requestAnimationFrame(() => {
      preview.current?.querySelector(target)?.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }, []);

  const outlineValue: OutlineValue = {
    sections: draft.sections,
    problems: draft.problems,
    practice: draft.practice,
    hidden_slides: draft.hidden_slides,
    practice_visible: draft.practice_visible,
    practice_more: draft.practice_more,
  };

  const asStudent: PreviewAs | null = useMemo(() => {
    if (previewAs === null) return null;
    const target = audience.targets.find((t) => t.id === previewAs);
    if (!target) return null;
    const tailoring = lesson.tailoring.find((t) => t.user_id === previewAs);
    return {
      name: target.name || target.username,
      tier: tailoring?.tier ?? target.tier ?? null,
      note: tailoring?.note ?? "",
      extra: tailoring?.extra_problems ?? [],
      skip: tailoring?.skip ?? false,
    };
  }, [audience.targets, lesson.tailoring, previewAs]);

  const isDraft = lesson.status === "draft";

  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain" id="lesson-editor-scroll">
      <div className="mx-auto max-w-[88rem] px-4 pb-16 pt-6 sm:px-6 lg:pt-8">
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
          <span className="mx-1.5 text-ink-4">/</span>
          <Link
            to={`/teach/book/${lesson.chapter_slug}${lesson.class_id !== null ? `?class=${lesson.class_id}` : "?class=none"}`}
            className="hover:text-ink"
          >
            Teaching book
          </Link>
        </nav>

        <header className="mt-2 flex flex-wrap items-start gap-3">
          <div className="min-w-0 flex-[1_1_18rem]">
            <h1 className="font-serif text-[1.75rem] font-semibold leading-tight tracking-[-0.015em] text-ink">{draft.title || lesson.chapter_title}</h1>
            <p className="mt-1.5 flex flex-wrap items-center gap-x-2 gap-y-1 text-[12.5px] text-ink-3">
              <StatusChip status={lesson.status} />
              <Link to={`/book/${lesson.chapter_slug}`} className="hover:text-ink">
                {lesson.chapter_title}
              </Link>
              <span className="text-ink-4">·</span>
              <TierTag tier={draft.tier} />
              <span className="text-ink-4">·</span>
              <span>{audienceText(lesson)}</span>
              <span className="text-ink-4">·</span>
              <SaveIndicator state={save.state} dirty={save.dirty} onRetry={() => void save.flush()} />
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <button type="button" className="btn btn-primary" onClick={() => void present()}>
              Present
            </button>
            {isDraft ? (
              <button type="button" className="btn btn-secondary" onClick={() => void setStatus("planned")}>
                Publish
              </button>
            ) : (
              <button type="button" className="btn btn-ghost" onClick={() => void setStatus("draft")} title="Hide the lesson from students again">
                Unpublish
              </button>
            )}
            <DuplicateMenu lesson={lesson} classes={audience.classes.data ?? []} onBeforeCopy={save.flush} />
          </div>
        </header>
        <ErrorLine error={actionError} />

        {created && (
          <div className="fade-in mt-4 rounded-xl bg-[color-mix(in_oklab,var(--good)_8%,var(--raise))] px-4 py-3 shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--good)_30%,transparent)]">
            <p className="text-[13.5px] font-medium text-good">{isDraft ? "Draft saved." : "Lesson created."}</p>
            <p className="mt-0.5 text-[13px] text-ink-2">
              Keep shaping it here: every change saves by itself. {isDraft ? "Publish it when it's ready." : "Send the link below to your students."}
            </p>
          </div>
        )}

        {isDraft && !created && (
          <div className="mt-4 flex flex-wrap items-center gap-3 rounded-xl bg-[color-mix(in_oklab,var(--warn)_9%,var(--raise))] px-4 py-2.5 shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--warn)_30%,transparent)]">
            <p className="min-w-0 flex-1 text-[13px] leading-snug text-ink-2">
              <span className="font-medium text-ink">This lesson is a draft.</span> Students who open the link join it, but they see it only after you
              publish it.
            </p>
          </div>
        )}

        <div className="mt-4">
          <ShareCard url={lesson.share_url} code={lesson.share_code} title={lesson.title} onRotate={rotate} rotating={rotating} />
        </div>

        <div className="mt-5">
          <Tabs
            label="Lesson"
            value={view}
            onChange={(next) => show({ view: next })}
            tabs={[
              { id: "edit", label: "Plan and preview" },
              { id: "progress", label: "Progress", count: lesson.progress_summary.students || undefined },
            ]}
          />
        </div>

        {view === "progress" ? (
          <div className="mt-5">
            <ProgressTab lesson={lesson} onShowStudents={() => show({ view: "edit", pane: "students" })} />
          </div>
        ) : (
          <>
            <div className="mt-3 flex gap-1 rounded-lg bg-chrome p-[3px] shadow-[inset_0_0_0_1px_var(--rule)] lg:hidden" role="tablist" aria-label="Edit or preview">
              {(["edit", "preview"] as const).map((option) => (
                <button
                  key={option}
                  type="button"
                  role="tab"
                  aria-selected={mobile === option}
                  onClick={() => setMobile(option)}
                  className={`min-h-9 flex-1 rounded-md text-[13px] font-medium ${mobile === option ? "bg-raise text-ink shadow-[inset_0_0_0_1px_var(--rule-strong)]" : "text-ink-3"}`}
                >
                  {option === "edit" ? "Edit" : "Student preview"}
                </button>
              ))}
            </div>
            <div className="mt-4 lg:grid lg:grid-cols-[minmax(22rem,30rem)_minmax(0,1fr)] lg:gap-6">
              <aside
                aria-label="Edit the lesson"
                className={`${mobile === "edit" ? "block" : "hidden"} lg:sticky lg:top-3 lg:block lg:max-h-[calc(100dvh-4.5rem)] lg:self-start lg:overflow-y-auto lg:overscroll-contain lg:pr-1`}
              >
                <PaneTabs value={pane} onChange={(next) => show({ pane: next })} />
                <div className="mt-3 pb-4">
                  {pane === "content" && <Outline chapter={chapter} tier={draft.tier} value={outlineValue} onChange={change} onFocus={focus} />}
                  {pane === "details" && (
                    <div className="space-y-6">
                      <DetailsPanel chapter={chapter} draft={draft} onChange={change} placeholderTitle={lesson.chapter_title} />
                      <div className="border-t border-rule pt-4">
                        <ConfirmButton label="Delete lesson" confirm="Delete it, with all its progress?" onConfirm={remove} />
                      </div>
                    </div>
                  )}
                  {pane === "slides" && <SlidesPanel chapter={chapter} draft={draft} onChange={change} />}
                  {pane === "students" && <AudiencePanel lesson={lesson} chapter={chapter} data={audience} setLesson={setLesson} />}
                </div>
              </aside>

              <section aria-label="Student preview" className={`${mobile === "preview" ? "block" : "hidden"} min-w-0 lg:block`}>
                <div className="rounded-xl bg-raise shadow-[inset_0_0_0_1px_var(--rule-strong)]">
                  <div className="flex flex-wrap items-center gap-2 border-b border-rule px-4 py-2">
                    <p className="min-w-0 flex-1 text-[12.5px] font-medium text-ink-3">Student preview · updates as you edit</p>
                    <label className="flex items-center gap-2 text-[12.5px] text-ink-3">
                      Preview as
                      <select
                        value={previewAs ?? ""}
                        onChange={(event) => setPreviewAs(event.target.value ? Number(event.target.value) : null)}
                        className="field w-48! py-1! text-[12.5px]!"
                      >
                        <option value="">Any student</option>
                        {audience.targets.map((target) => (
                          <option key={target.id} value={target.id}>
                            {target.name || target.username}
                            {lesson.tailoring.some((t) => t.user_id === target.id) ? " (tailored)" : ""}
                          </option>
                        ))}
                      </select>
                    </label>
                  </div>
                  <div className="mx-auto max-w-[44rem] px-5 py-6 sm:px-8">
                    <StudentPreview ref={preview} chapter={chapter} draft={draft} context={lesson.class_name ?? "Your lesson"} as={asStudent} />
                  </div>
                </div>
              </section>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

/** A message with a full stop at its end, so another sentence can follow it. */
function asSentence(text: string): string {
  return /[.!?]$/.test(text.trim()) ? text.trim() : `${text.trim()}.`;
}

function SaveIndicator({ state, dirty, onRetry }: { state: SaveState; dirty: boolean; onRetry: () => void }) {
  const [, tick] = useState(0);
  useEffect(() => {
    if (state.kind !== "saved") return;
    const timer = window.setInterval(() => tick((n) => n + 1), 30000);
    return () => window.clearInterval(timer);
  }, [state.kind]);
  if (state.kind === "rejected") {
    return (
      <span className="text-bad" role="alert">
        Not saved: {asSentence(errorMessage(state.error))} The change was undone.
      </span>
    );
  }
  if (state.kind === "error") {
    return (
      <span className="inline-flex flex-wrap items-center gap-1.5 text-bad" role="alert">
        Not saved: {errorMessage(state.error)}
        <button type="button" onClick={onRetry} className="font-medium underline">
          Try again
        </button>
      </span>
    );
  }
  if (state.kind === "saving") return <span aria-live="polite">Saving…</span>;
  if (dirty || state.kind === "pending") return <span aria-live="polite">Unsaved changes</span>;
  if (state.kind === "saved" && state.at) {
    return (
      <span aria-live="polite" className="text-good">
        Saved {relativeTime(new Date(state.at).toISOString())}
      </span>
    );
  }
  return <span className="text-ink-4">All changes saved</span>;
}

function DuplicateMenu({
  lesson,
  classes,
  onBeforeCopy,
}: {
  lesson: TeachLesson;
  classes: { id: number; name: string }[];
  onBeforeCopy: () => Promise<void>;
}) {
  const { open, setOpen, box } = usePopover();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const navigate = useNavigate();

  async function copy(classId: number | null) {
    setBusy(true);
    setError(null);
    try {
      await onBeforeCopy();
      const made = await teachApi.duplicate(lesson.id, classId);
      setOpen(false);
      navigate(`/teach/lessons/${made.id}?created=1`);
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div ref={box} className="relative">
      <button type="button" className="btn btn-ghost" aria-haspopup="menu" aria-expanded={open} onClick={() => setOpen((v) => !v)}>
        Duplicate
      </button>
      {open && (
        <div role="menu" className="menu fade-in absolute right-0 top-[calc(100%+4px)] z-30 w-60">
          <p className="px-2.5 pb-1 pt-1.5 text-[11.5px] font-medium text-ink-3">Copy as a draft into</p>
          <button type="button" role="menuitem" className="menu-item" disabled={busy} onClick={() => void copy(null)}>
            {lesson.class_id === null ? "Another standalone lesson" : `${lesson.class_name ?? "This class"} (this class)`}
          </button>
          {classes
            .filter((entry) => entry.id !== lesson.class_id)
            .map((entry) => (
              <button key={entry.id} type="button" role="menuitem" className="menu-item" disabled={busy} onClick={() => void copy(entry.id)}>
                <span className="min-w-0 flex-1 truncate">{entry.name}</span>
              </button>
            ))}
          <p className="px-2.5 pb-1.5 pt-1 text-[11.5px] leading-snug text-ink-4">The copy keeps the plan and slides, not the students or their progress.</p>
          {error ? (
            <div className="px-2.5 pb-1.5">
              <ErrorLine error={error} />
            </div>
          ) : null}
        </div>
      )}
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
function ProgressTab({ lesson, onShowStudents }: { lesson: TeachLesson; onShowStudents: () => void }) {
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

