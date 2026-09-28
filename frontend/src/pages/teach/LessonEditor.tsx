import { useDeferredValue, useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";

import Markdown from "../../components/Markdown";
import { TIER_LABEL } from "../../components/TierSwitch";
import {
  ConfirmButton,
  Empty,
  ErrorLine,
  Failure,
  Field,
  Loading,
  Page,
  RequireRole,
  STATUSES,
  StatusChip,
  Tabs,
  TierSelect,
  TierTag,
  loadChapter,
  plural,
  statusLabel,
  useLoad,
} from "../../components/teach/kit";
import {
  api,
  TIERS,
  type Chapter,
  type ExtraSlide,
  type Lesson,
  type LessonEdit,
  type Slide,
  type Student,
  type Tailoring,
  type Tier,
} from "../../lib/api";
import { deckOrder, problemRef, type ProblemKind } from "../../lib/lessons";
import { KIND_LABEL, sections as readSections } from "../../lib/outline";

type Tab = "details" | "content" | "slides" | "tailoring";

/** The parts of a lesson this page edits and saves together. */
type Draft = Required<Omit<LessonEdit, "class_id">>;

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
 * One lesson, edited: when and at what level, what it teaches, the problems
 * it sets, its slides, and how it differs for particular students.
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
  const tab: Tab = raw === "content" || raw === "slides" || raw === "tailoring" ? raw : "details";

  const [base, setBase] = useState<Draft>(() => draftOf(lesson));
  const [draft, setDraft] = useState<Draft>(base);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [savedAt, setSavedAt] = useState(0);

  const chapter = useLoad(() => loadChapter(lesson.chapter_slug), [lesson.chapter_slug]);
  const cls = useLoad(() => api.teacherClass(lesson.class_id), [lesson.class_id]);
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

  async function remove() {
    try {
      await api.deleteLesson(lesson.id);
      navigate(`/teach/classes/${lesson.class_id}`, { replace: true });
    } catch (caught) {
      setError(caught);
    }
  }

  const available = chapter.data?.available ?? [lesson.tier];
  const body = chapter.data?.tiers[draft.tier];

  return (
    <Page wide>
      <nav aria-label="Breadcrumb" className="flex flex-wrap text-[13px] text-ink-3">
        <Link to="/teach" className="hover:text-ink">
          Teach
        </Link>
        <span className="mx-1.5 text-ink-4">/</span>
        <Link to={`/teach/classes/${lesson.class_id}`} className="hover:text-ink">
          {cls.data?.name ?? "Class"}
        </Link>
        <span className="mx-1.5 text-ink-4">/</span>
        <span className="text-ink-2">Lesson {lesson.position + 1}</span>
      </nav>

      <header className="mt-2 flex flex-wrap items-start gap-3">
        <div className="min-w-0 flex-1">
          <h1 className="font-serif text-[1.8rem] font-semibold leading-tight tracking-[-0.015em] text-ink">
            {draft.title || lesson.chapter_title}
          </h1>
          <p className="mt-1.5 flex flex-wrap items-center gap-x-2 gap-y-1 text-[12.5px] text-ink-3">
            <Link to={`/chapters/${lesson.chapter_slug}`} className="hover:text-ink">
              {lesson.chapter_title}
            </Link>
            <span className="text-ink-4">·</span>
            <TierTag tier={draft.tier} />
            <span className="text-ink-4">·</span>
            <StatusChip status={draft.status} />
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link
            to={`/teach/lessons/${lesson.id}/present`}
            className="btn btn-primary"
            title={dirty ? "Presents the saved lesson. Save first to include your changes." : undefined}
          >
            Present
          </Link>
          <ConfirmButton label="Delete" confirm="Delete this lesson?" onConfirm={remove} />
        </div>
      </header>

      <div className="mt-6">
        <Tabs
          label="Lesson"
          value={tab}
          onChange={(next) => setParams(next === "details" ? {} : { tab: next }, { replace: true })}
          tabs={[
            { id: "details", label: "Details" },
            { id: "content", label: "Content" },
            { id: "slides", label: "Slides" },
            { id: "tailoring", label: "Tailoring", count: lesson.tailoring.length || undefined },
          ]}
        />
      </div>

      <div className="mt-5 pb-20">
        {tab === "details" && (
          <Details
            draft={draft}
            set={set}
            setDraft={setDraft}
            available={available}
            lesson={lesson}
            chapter={chapter.data}
          />
        )}
        {tab === "content" &&
          (chapter.error && !chapter.data ? (
            <Failure error={chapter.error} onRetry={chapter.reload} />
          ) : !chapter.data ? (
            <Loading label="Loading the chapter…" />
          ) : !body ? (
            <Empty title={`This chapter isn't written at the ${TIER_LABEL[draft.tier].toLowerCase()} level`}>
              Pick another level on the Details tab.
            </Empty>
          ) : (
            <Content chapter={chapter.data} tier={draft.tier} draft={draft} set={set} />
          ))}
        {tab === "slides" &&
          (deck.error && !deck.data ? (
            <Failure error={deck.error} onRetry={deck.reload} />
          ) : !deck.data ? (
            <Loading label="Loading the slides…" />
          ) : (
            <Slides derived={deck.data.slides} draft={draft} set={set} lessonId={lesson.id} dirty={dirty} />
          ))}
        {tab === "tailoring" &&
          (cls.error && !cls.data ? (
            <Failure error={cls.error} onRetry={cls.reload} />
          ) : !cls.data ? (
            <Loading label="Loading the students…" />
          ) : (
            <TailoringList
              lesson={lesson}
              students={cls.data.students}
              chapter={chapter.data}
              onChange={(tailoring) => setLesson((current) => ({ ...current, tailoring }))}
            />
          ))}
      </div>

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
  title: "Title",
  "builds-on": "Builds on",
  section: "Section",
  check: "Self-check",
  classwork: "Classwork",
  "leads-to": "Leads to",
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
          {draft.hidden_slides.length > 0 && `, ${draft.hidden_slides.length} hidden`}. Slides come from the chapter at
          this level; hide the ones you don't need and add your own.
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

/* ------------------------------------------------------------------------
   Tailoring.
   ------------------------------------------------------------------------ */

function TailoringList({
  lesson,
  students,
  chapter,
  onChange,
}: {
  lesson: Lesson;
  students: Student[];
  chapter: Chapter | null;
  onChange: (tailoring: Tailoring[]) => void;
}) {
  if (students.length === 0) {
    return <Empty title="No students in this class yet">Once students join, you can change this lesson for any of them.</Empty>;
  }
  return (
    <div>
      <p className="text-[13px] leading-snug text-ink-3">
        Give a student a different level, a note of their own, extra problems, or leave the lesson out for them.
        Changes here save as you make them.
      </p>
      <ul className="mt-4 border-t border-rule">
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

function TailoringRow({
  lesson,
  student,
  chapter,
  current,
  onSaved,
}: {
  lesson: Lesson;
  student: Student;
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
