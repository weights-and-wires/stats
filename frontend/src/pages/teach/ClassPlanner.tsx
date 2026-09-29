import { useEffect, useRef, useState, type DragEvent, type FormEvent } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";

import {
  ArrowDownIcon,
  ArrowUpIcon,
  ConfirmButton,
  CopyButton,
  Empty,
  ErrorLine,
  Failure,
  Field,
  GripIcon,
  Loading,
  MoreIcon,
  Page,
  RequireRole,
  StatusChip,
  Tabs,
  Tick,
  TierSelect,
  TierTag,
  formatDate,
  plural,
  useLoad,
  usePopover,
} from "../../components/teach/kit";
import { api, type ClassSummary, type Lesson, type Part, type Student, type TeacherClass, type Tier } from "../../lib/api";
import { splitPart } from "../../lib/parts";

type Tab = "lessons" | "roster" | "progress";

/**
 * One class: its lesson plan, its students, and who has done what.
 */
export default function ClassPlanner({ parts }: { parts: Part[] }) {
  return (
    <RequireRole role="teacher">
      <Planner parts={parts} />
    </RequireRole>
  );
}

function Planner({ parts }: { parts: Part[] }) {
  const { id = "" } = useParams();
  const [params, setParams] = useSearchParams();
  const raw = params.get("tab");
  const tab: Tab = raw === "roster" || raw === "progress" ? raw : "lessons";
  const cls = useLoad(() => api.teacherClass(id), [id]);
  const [editing, setEditing] = useState(false);

  if (cls.error && !cls.data) return <Failure error={cls.error} onRetry={cls.reload} />;
  if (!cls.data) return <Loading label="Loading the class…" />;
  const data = cls.data;

  return (
    <Page wide>
      <nav aria-label="Breadcrumb" className="text-[13px] text-ink-3">
        <Link to="/teach" className="hover:text-ink">
          Teach
        </Link>
        <span className="mx-1.5 text-ink-4">/</span>
        <span className="text-ink-2">{data.name}</span>
      </nav>

      {editing ? (
        <EditClass cls={data} onDone={() => setEditing(false)} onSaved={(next) => cls.setData(next)} />
      ) : (
        <header className="mt-2 flex flex-wrap items-start gap-3">
          <div className="min-w-0 flex-1">
            <h1 className="font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">{data.name}</h1>
            {data.description && <p className="mt-1 text-[14.5px] leading-snug text-ink-3">{data.description}</p>}
            <p className="mt-2 flex flex-wrap items-center gap-x-2 gap-y-1 text-[12.5px] text-ink-3">
              <span>{plural(data.students.length, "student")}</span>
              <span className="text-ink-4">·</span>
              <span>{plural(data.lessons.length, "lesson")}</span>
              {data.default_tier && (
                <>
                  <span className="text-ink-4">·</span>
                  <TierTag tier={data.default_tier} />
                </>
              )}
              {data.join_code && (
                <>
                  <span className="text-ink-4">·</span>
                  <span>
                    Join code <span className="font-mono font-semibold tracking-[0.12em] text-ink">{data.join_code}</span>
                  </span>
                </>
              )}
            </p>
          </div>
          <button type="button" className="btn btn-secondary" onClick={() => setEditing(true)}>
            Edit class
          </button>
        </header>
      )}

      <div className="mt-6">
        <Tabs
          label="Class"
          value={tab}
          onChange={(next) => setParams(next === "lessons" ? {} : { tab: next }, { replace: true })}
          tabs={[
            { id: "lessons", label: "Lessons", count: data.lessons.length },
            { id: "roster", label: "Roster", count: data.students.length },
            { id: "progress", label: "Progress" },
          ]}
        />
      </div>

      <div className="mt-5">
        {tab === "lessons" && <Lessons cls={data} parts={parts} onChange={cls.setData} reload={cls.reload} />}
        {tab === "roster" && <Roster cls={data} onChange={cls.setData} />}
        {tab === "progress" && <Progress cls={data} />}
      </div>
    </Page>
  );
}

function EditClass({
  cls,
  onDone,
  onSaved,
}: {
  cls: TeacherClass;
  onDone: () => void;
  onSaved: (next: TeacherClass) => void;
}) {
  const navigate = useNavigate();
  const [name, setName] = useState(cls.name);
  const [description, setDescription] = useState(cls.description);
  const [tier, setTier] = useState<Tier | null>(cls.default_tier);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

  async function save(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      onSaved(await api.updateClass(cls.id, { name: name.trim(), description: description.trim(), default_tier: tier }));
      onDone();
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(false);
    }
  }

  async function remove() {
    setBusy(true);
    setError(null);
    try {
      await api.deleteClass(cls.id);
      navigate("/teach", { replace: true });
    } catch (caught) {
      setError(caught);
      setBusy(false);
    }
  }

  return (
    <form onSubmit={save} className="mt-3 rounded-xl border border-rule-strong bg-raise p-4 sm:p-5">
      <div className="grid gap-3 sm:grid-cols-[1fr_12rem]">
        <Field label="Name" htmlFor="edit-class-name">
          <input
            id="edit-class-name"
            required
            maxLength={120}
            value={name}
            onChange={(event) => setName(event.target.value)}
            className="field py-1.5!"
          />
        </Field>
        <Field label="Default level" htmlFor="edit-class-tier" hint="New lessons start at this level.">
          <TierSelect id="edit-class-tier" value={tier} onChange={setTier} none="No default" />
        </Field>
        <Field label="Description" htmlFor="edit-class-description" className="sm:col-span-2">
          <input
            id="edit-class-description"
            maxLength={500}
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            className="field py-1.5!"
          />
        </Field>
      </div>
      <div className="mt-3">
        <ErrorLine error={error} />
      </div>
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <button type="submit" className="btn btn-primary" disabled={busy || !name.trim()}>
          Save changes
        </button>
        <button type="button" className="btn btn-ghost" onClick={onDone}>
          Cancel
        </button>
        <span className="flex-1" />
        <ConfirmButton
          label="Delete class"
          confirm="Delete the class and all its lessons?"
          onConfirm={remove}
          busy={busy}
        />
      </div>
    </form>
  );
}

/* ------------------------------------------------------------------------
   Lessons.
   ------------------------------------------------------------------------ */

/** Where a dragged lesson would land: before or after the row under the pointer. */
type DropAt = { index: number; after: boolean };

function Lessons({
  cls,
  parts,
  onChange,
  reload,
}: {
  cls: TeacherClass;
  parts: Part[];
  onChange: (update: TeacherClass | ((current: TeacherClass) => TeacherClass)) => void;
  reload: () => void;
}) {
  const lessons = cls.lessons;
  const [dragging, setDragging] = useState<number | null>(null);
  const [dropAt, setDropAt] = useState<DropAt | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [announce, setAnnounce] = useState("");
  const others = useLoad(() => api.classes(), []);
  // After a keyboard move, focus follows the lesson to its new row.
  const refocus = useRef<string | null>(null);

  useEffect(() => {
    if (!refocus.current) return;
    const target = document.getElementById(refocus.current);
    refocus.current = null;
    target?.focus();
  });

  async function reorder(next: Lesson[], moved: Lesson) {
    const before = lessons;
    setError(null);
    onChange((current) => ({ ...current, lessons: next.map((lesson, position) => ({ ...lesson, position })) }));
    setAnnounce(`Moved ${moved.title} to position ${next.indexOf(moved) + 1} of ${next.length}.`);
    try {
      const saved = await api.reorderLessons(
        cls.id,
        next.map((lesson) => lesson.id),
      );
      onChange((current) => ({ ...current, lessons: saved }));
    } catch (caught) {
      // Put the list back the way the server still has it.
      onChange((current) => ({ ...current, lessons: before }));
      setError(caught);
      setAnnounce("The move didn't save.");
    }
  }

  function move(index: number, by: -1 | 1) {
    const target = index + by;
    if (target < 0 || target >= lessons.length) return;
    const next = [...lessons];
    const [moved] = next.splice(index, 1);
    next.splice(target, 0, moved);
    // At either end the button pressed is disabled, so focus its partner.
    const edge = target === 0 || target === lessons.length - 1;
    const direction = edge ? (by < 0 ? "down" : "up") : by < 0 ? "up" : "down";
    refocus.current = `move-${direction}-${moved.id}`;
    void reorder(next, moved);
  }

  function onDragOver(event: DragEvent, index: number) {
    if (dragging === null) return;
    event.preventDefault();
    event.dataTransfer.dropEffect = "move";
    const box = (event.currentTarget as HTMLElement).getBoundingClientRect();
    const after = event.clientY > box.top + box.height / 2;
    setDropAt((current) => (current?.index === index && current.after === after ? current : { index, after }));
  }

  function onDrop(event: DragEvent) {
    event.preventDefault();
    const from = lessons.findIndex((lesson) => lesson.id === dragging);
    if (from < 0 || !dropAt) return finishDrag();
    let to = dropAt.index + (dropAt.after ? 1 : 0);
    if (from < to) to -= 1;
    finishDrag();
    if (to === from) return;
    const next = [...lessons];
    const [moved] = next.splice(from, 1);
    next.splice(to, 0, moved);
    void reorder(next, moved);
  }

  function finishDrag() {
    setDragging(null);
    setDropAt(null);
  }

  return (
    <div>
      <AddLesson cls={cls} parts={parts} onAdded={(lesson) => onChange((c) => ({ ...c, lessons: [...c.lessons, lesson] }))} />

      <div className="mt-2 min-h-5">
        <ErrorLine error={error} />
      </div>
      <p className="sr-only" aria-live="polite">
        {announce}
      </p>

      {lessons.length === 0 ? (
        <Empty title="No lessons in this class yet">
          Add one above, or open the{" "}
          <Link to="/teach?tab=library" className="text-accent underline decoration-1 underline-offset-[3px]">
            library
          </Link>{" "}
          and add chapters from there.
        </Empty>
      ) : (
        <>
          <p className="mb-2 hidden text-[12px] text-ink-4 sm:block">
            Drag a lesson by its handle to reorder, or use the arrow buttons.
          </p>
          <ol className="border-t border-rule" onDragLeave={(event) => {
            if (!event.currentTarget.contains(event.relatedTarget as Node)) setDropAt(null);
          }}>
            {lessons.map((lesson, index) => (
              <LessonRow
                key={lesson.id}
                lesson={lesson}
                index={index}
                count={lessons.length}
                students={cls.students.length}
                classes={(others.data ?? []).filter((entry) => entry.id !== cls.id)}
                dragging={dragging === lesson.id}
                dropLine={dropAt?.index === index ? (dropAt.after ? "after" : "before") : null}
                onDragStart={(event) => {
                  setDragging(lesson.id);
                  event.dataTransfer.effectAllowed = "move";
                  event.dataTransfer.setData("text/plain", String(lesson.id));
                  const row = (event.currentTarget as HTMLElement).closest("li");
                  if (row) event.dataTransfer.setDragImage(row, 24, 20);
                }}
                onDragEnd={finishDrag}
                onDragOver={(event) => onDragOver(event, index)}
                onDrop={onDrop}
                onMove={(by) => move(index, by)}
                onChanged={reload}
              />
            ))}
          </ol>
        </>
      )}
    </div>
  );
}

function LessonRow({
  lesson,
  index,
  count,
  students,
  classes,
  dragging,
  dropLine,
  onDragStart,
  onDragEnd,
  onDragOver,
  onDrop,
  onMove,
  onChanged,
}: {
  lesson: Lesson;
  index: number;
  count: number;
  students: number;
  classes: ClassSummary[];
  dragging: boolean;
  dropLine: "before" | "after" | null;
  onDragStart: (event: DragEvent) => void;
  onDragEnd: () => void;
  onDragOver: (event: DragEvent) => void;
  onDrop: (event: DragEvent) => void;
  onMove: (by: -1 | 1) => void;
  onChanged: () => void;
}) {
  return (
    <li
      onDragOver={onDragOver}
      onDrop={onDrop}
      className={`relative border-b border-rule transition-opacity ${dragging ? "opacity-40" : ""}`}
    >
      {dropLine && (
        <span
          aria-hidden
          className={`pointer-events-none absolute inset-x-0 h-0.5 rounded-full bg-accent ${dropLine === "before" ? "-top-px" : "-bottom-px"}`}
        />
      )}
      <div className="flex items-start gap-2 py-3 sm:gap-3">
        <span
          draggable
          onDragStart={onDragStart}
          onDragEnd={onDragEnd}
          title="Drag to reorder"
          className="hidden h-8 w-4 shrink-0 cursor-grab items-center justify-center text-ink-4 hover:text-ink-2 active:cursor-grabbing sm:flex"
        >
          <GripIcon />
        </span>
        <span className="w-6 shrink-0 pt-1.5 text-right text-[13px] tabular-nums text-ink-4">{index + 1}</span>

        <div className="min-w-0 flex-1 pt-0.5">
          <Link
            to={`/teach/lessons/${lesson.id}`}
            className="block text-[14.5px] font-medium leading-snug text-ink hover:text-accent"
          >
            {lesson.title}
          </Link>
          <p className="mt-0.5 flex flex-wrap items-center gap-x-2 gap-y-0.5 text-[12.5px] text-ink-3">
            {lesson.chapter_title !== lesson.title && <span className="min-w-0 truncate">{lesson.chapter_title}</span>}
            <TierTag tier={lesson.tier} />
            {lesson.scheduled_on && <span>{formatDate(lesson.scheduled_on)}</span>}
            {lesson.duration_minutes ? <span>{lesson.duration_minutes} min</span> : null}
          </p>
        </div>

        <div className="flex shrink-0 flex-col items-end gap-1 pt-0.5 sm:flex-row sm:items-center sm:gap-3">
          <StatusChip status={lesson.status} />
          {students > 0 && (
            <span className="text-[12px] tabular-nums text-ink-3" title="Students who have marked it done">
              {lesson.done}/{students} done
            </span>
          )}
        </div>

        <div className="flex shrink-0 items-center">
          <button
            id={`move-up-${lesson.id}`}
            type="button"
            onClick={() => onMove(-1)}
            disabled={index === 0}
            aria-label={`Move up: ${lesson.title}`}
            title="Move up"
            className="icon-btn disabled:opacity-30"
          >
            <ArrowUpIcon />
          </button>
          <button
            id={`move-down-${lesson.id}`}
            type="button"
            onClick={() => onMove(1)}
            disabled={index === count - 1}
            aria-label={`Move down: ${lesson.title}`}
            title="Move down"
            className="icon-btn disabled:opacity-30"
          >
            <ArrowDownIcon />
          </button>
          <RowMenu lesson={lesson} classes={classes} onChanged={onChanged} />
        </div>
      </div>
    </li>
  );
}

/** A lesson's other actions, behind one button so the row stays quiet. */
function RowMenu({ lesson, classes, onChanged }: { lesson: Lesson; classes: ClassSummary[]; onChanged: () => void }) {
  const { open, setOpen, box } = usePopover();
  const [view, setView] = useState<"menu" | "move" | "delete">("menu");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const navigate = useNavigate();

  async function run(action: () => Promise<unknown>) {
    setBusy(true);
    setError(null);
    try {
      await action();
      setOpen(false);
      onChanged();
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div ref={box} className="relative">
      <button
        type="button"
        aria-haspopup="menu"
        aria-expanded={open}
        aria-label={`More for ${lesson.title}`}
        title="More"
        onClick={() => {
          setView("menu");
          setError(null);
          setOpen((v) => !v);
        }}
        className="icon-btn"
      >
        <MoreIcon />
      </button>
      {open && (
        <div role="menu" className="menu fade-in absolute right-0 top-[calc(100%+4px)] z-30 w-56">
          {view === "menu" && (
            <>
              <button type="button" role="menuitem" className="menu-item" onClick={() => navigate(`/teach/lessons/${lesson.id}`)}>
                Edit
              </button>
              <button
                type="button"
                role="menuitem"
                className="menu-item"
                onClick={() => navigate(`/teach/lessons/${lesson.id}/present`)}
              >
                Present
              </button>
              <button
                type="button"
                role="menuitem"
                className="menu-item"
                disabled={busy}
                onClick={() => run(() => api.duplicateLesson(lesson.id))}
              >
                Duplicate
              </button>
              <button type="button" role="menuitem" className="menu-item" onClick={() => setView("move")}>
                Move to class…
              </button>
              <div className="my-1 border-t border-rule" />
              <button type="button" role="menuitem" className="menu-item text-bad!" onClick={() => setView("delete")}>
                Delete
              </button>
            </>
          )}
          {view === "move" && (
            <>
              <p className="px-2.5 pb-1 pt-1.5 text-[11.5px] font-medium text-ink-3">Move to class</p>
              {classes.length === 0 && (
                <p className="px-2.5 pb-2 text-[12.5px] leading-snug text-ink-3">You have no other class to move it to.</p>
              )}
              {classes.map((entry) => (
                <button
                  key={entry.id}
                  type="button"
                  role="menuitem"
                  className="menu-item"
                  disabled={busy}
                  onClick={() => run(() => api.updateLesson(lesson.id, { class_id: entry.id }))}
                >
                  <span className="min-w-0 flex-1 truncate">{entry.name}</span>
                </button>
              ))}
              <div className="my-1 border-t border-rule" />
              <button type="button" className="menu-item text-ink-3!" onClick={() => setView("menu")}>
                Back
              </button>
            </>
          )}
          {view === "delete" && (
            <div className="p-2">
              <p className="text-[13px] leading-snug text-ink-2">
                Delete <span className="font-semibold text-ink">{lesson.title}</span>? Its tailoring and progress go with it.
              </p>
              <div className="mt-3 flex gap-2">
                <button
                  type="button"
                  className="btn btn-primary bg-bad! text-white!"
                  disabled={busy}
                  onClick={() => run(() => api.deleteLesson(lesson.id))}
                >
                  Delete
                </button>
                <button type="button" className="btn btn-ghost" onClick={() => setView("menu")}>
                  Cancel
                </button>
              </div>
            </div>
          )}
          {error ? (
            <div className="px-2.5 pb-1.5 pt-1">
              <ErrorLine error={error} />
            </div>
          ) : null}
        </div>
      )}
    </div>
  );
}

/** A chapter and a level, added to the end of the plan. */
function AddLesson({ cls, parts, onAdded }: { cls: TeacherClass; parts: Part[]; onAdded: (lesson: Lesson) => void }) {
  // App loads the contents once for the reader; fetch them here only if that
  // has not finished, such as on a direct visit to this page.
  const contents = useLoad(() => (parts.length ? Promise.resolve(parts) : api.chapters().then((body) => body.parts)), [parts]);
  const all = contents.data ?? [];
  const [slug, setSlug] = useState("");
  const [tier, setTier] = useState<Tier | null>(null);
  const [date, setDate] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

  const chapter = all.flatMap((part) => part.chapters).find((entry) => entry.slug === slug);
  const available = chapter?.available ?? [];
  const fallback: Tier | null =
    cls.default_tier && available.includes(cls.default_tier) ? cls.default_tier : (available[0] ?? null);
  const chosenTier = tier && available.includes(tier) ? tier : fallback;

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!chapter || !chosenTier) return;
    setBusy(true);
    setError(null);
    try {
      const lesson = await api.addLesson(cls.id, {
        chapter_slug: chapter.slug,
        tier: chosenTier,
        ...(date ? { scheduled_on: date } : {}),
      });
      onAdded(lesson);
      setSlug("");
      setTier(null);
      setDate("");
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="rounded-xl bg-chrome p-3 shadow-[inset_0_0_0_1px_var(--rule)] sm:p-4">
      <p className="text-[13px] font-semibold text-ink">Add lesson</p>
      <div className="mt-2 grid gap-2 sm:grid-cols-[minmax(0,1fr)_9.5rem_10rem_auto] sm:items-end">
        <Field label="Chapter" htmlFor="add-chapter">
          <select
            id="add-chapter"
            value={slug}
            onChange={(event) => setSlug(event.target.value)}
            className="field py-1.5!"
            disabled={!contents.data}
          >
            <option value="">{contents.data ? "Choose a chapter" : "Loading the chapters…"}</option>
            {all.map((part) => {
              const split = splitPart(part.part);
              return (
                <optgroup key={part.part} label={split.number ? `Part ${split.number}: ${split.name}` : split.name}>
                  {part.chapters.map((entry) => (
                    <option key={entry.slug} value={entry.slug}>
                      {Number(entry.slug.slice(0, 2)) || ""} {entry.title}
                    </option>
                  ))}
                </optgroup>
              );
            })}
          </select>
        </Field>
        <Field label="Level" htmlFor="add-tier">
          <TierSelect
            id="add-tier"
            value={chosenTier}
            onChange={(value) => setTier(value)}
            available={chapter ? available : undefined}
            none={chapter ? undefined : "Pick a chapter"}
            disabled={!chapter}
          />
        </Field>
        <Field label="Date" htmlFor="add-date">
          <input id="add-date" type="date" value={date} onChange={(event) => setDate(event.target.value)} className="field py-1.5!" />
        </Field>
        <button type="submit" className="btn btn-primary" disabled={busy || !chapter || !chosenTier}>
          {busy ? "Adding…" : "Add lesson"}
        </button>
      </div>
      {error ? (
        <div className="mt-2">
          <ErrorLine error={error} />
        </div>
      ) : null}
    </form>
  );
}

/* ------------------------------------------------------------------------
   Roster.
   ------------------------------------------------------------------------ */

function Roster({
  cls,
  onChange,
}: {
  cls: TeacherClass;
  onChange: (update: TeacherClass | ((current: TeacherClass) => TeacherClass)) => void;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

  async function rotate() {
    setBusy(true);
    setError(null);
    try {
      onChange(await api.rotateJoinCode(cls.id));
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <section className="flex flex-wrap items-center gap-x-4 gap-y-2 rounded-xl border border-rule bg-raise p-4 sm:p-5">
        <div className="min-w-0 flex-1">
          <p className="text-[12.5px] font-medium text-ink-3">Join code</p>
          <p className="mt-0.5 font-mono text-[1.6rem] font-semibold tracking-[0.2em] text-ink">{cls.join_code ?? "—"}</p>
          <p className="mt-1 text-[12.5px] leading-snug text-ink-3">
            Students sign in, open My lessons, and enter this code to join.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          {cls.join_code && <CopyButton value={cls.join_code} label="Copy code" />}
          <ConfirmButton
            label="New code"
            confirm="Replace the code? The old one stops working."
            onConfirm={rotate}
            busy={busy}
            className="btn btn-ghost"
          />
        </div>
        {error ? (
          <div className="w-full">
            <ErrorLine error={error} />
          </div>
        ) : null}
      </section>

      <div className="mt-6">
        {cls.students.length === 0 ? (
          <Empty title="No students yet">Share the join code above. Students appear here as they join.</Empty>
        ) : (
          <ul className="border-t border-rule">
            {cls.students.map((student) => (
              <StudentRow
                key={student.id}
                cls={cls}
                student={student}
                onSaved={(next) =>
                  onChange((current) => ({
                    ...current,
                    students: current.students.map((s) => (s.id === next.id ? { ...s, ...next } : s)),
                  }))
                }
                onRemoved={() =>
                  onChange((current) => ({ ...current, students: current.students.filter((s) => s.id !== student.id) }))
                }
              />
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

function StudentRow({
  cls,
  student,
  onSaved,
  onRemoved,
}: {
  cls: TeacherClass;
  student: Student;
  onSaved: (next: Partial<Student> & { id: number }) => void;
  onRemoved: () => void;
}) {
  const [note, setNote] = useState(student.note ?? "");
  const [state, setState] = useState<"idle" | "saving" | "saved">("idle");
  const [error, setError] = useState<unknown>(null);

  async function save(body: { tier?: Tier | null; note?: string }) {
    setState("saving");
    setError(null);
    try {
      const next = await api.updateStudent(cls.id, student.id, body);
      // The contract returns the student; fall back to what was sent if not.
      onSaved({ ...(next && typeof next === "object" ? next : {}), ...body, id: student.id });
      setState("saved");
      window.setTimeout(() => setState("idle"), 1400);
    } catch (caught) {
      setError(caught);
      setState("idle");
    }
  }

  async function remove() {
    setError(null);
    try {
      await api.removeStudent(cls.id, student.id);
      onRemoved();
    } catch (caught) {
      setError(caught);
    }
  }

  return (
    <li className="border-b border-rule py-3">
      <div className="flex flex-wrap items-start gap-x-4 gap-y-2">
        <div className="min-w-[10rem] flex-1">
          <p className="text-[14px] font-medium text-ink">{student.name || student.username}</p>
          <p className="text-[12.5px] text-ink-3">
            {[student.username, student.email].filter(Boolean).join(" · ")}
          </p>
          <p className="mt-0.5 text-[12px] text-ink-4">
            {plural(student.done, "lesson")} done
            {student.joined_at ? ` · joined ${formatDate(student.joined_at.slice(0, 10))}` : ""}
          </p>
        </div>
        <div className="w-40">
          <TierSelect
            label={`Default level for ${student.name || student.username}`}
            value={student.tier}
            onChange={(tier) => save({ tier })}
            none={cls.default_tier ? "Class default" : "Lesson's level"}
          />
        </div>
        <div className="min-w-[12rem] flex-[2]">
          <input
            aria-label={`Note about ${student.name || student.username}`}
            value={note}
            maxLength={1000}
            placeholder="Private note"
            onChange={(event) => setNote(event.target.value)}
            onBlur={() => {
              if (note !== (student.note ?? "")) void save({ note });
            }}
            className="field py-1.5!"
          />
        </div>
        <div className="flex items-center gap-2">
          <span className="w-12 text-[12px] text-ink-4" aria-live="polite">
            {state === "saving" ? "Saving…" : state === "saved" ? "Saved" : ""}
          </span>
          <ConfirmButton label="Remove" confirm="Remove from class?" onConfirm={remove} />
        </div>
      </div>
      {error ? (
        <div className="mt-1">
          <ErrorLine error={error} />
        </div>
      ) : null}
    </li>
  );
}

/* ------------------------------------------------------------------------
   Progress.
   ------------------------------------------------------------------------ */

function Progress({ cls }: { cls: TeacherClass }) {
  const grid = useLoad(() => api.progress(cls.id), [cls.id]);

  if (grid.error && !grid.data) return <Failure error={grid.error} onRetry={grid.reload} />;
  if (!grid.data) return <Loading label="Loading progress…" />;
  const { lessons, students, done } = grid.data;

  if (students.length === 0) return <Empty title="No students yet">Progress appears once students join and mark lessons done.</Empty>;
  if (lessons.length === 0) return <Empty title="No lessons yet">Add lessons to see who has done them.</Empty>;

  const has = (lessonId: number, userId: number) => (done[String(lessonId)] ?? []).includes(userId);

  return (
    <div className="overflow-x-auto overscroll-x-contain rounded-lg shadow-[inset_0_0_0_1px_var(--rule)]">
      <table className="border-collapse text-[12.5px]">
        <thead>
          <tr className="border-b border-rule-strong">
            <th scope="col" className="sticky left-0 z-10 bg-raise px-3 py-2 text-left font-medium text-ink-3">
              Student
            </th>
            {lessons.map((lesson, index) => (
              <th key={lesson.id} scope="col" className="w-24 min-w-24 px-2 py-2 text-left align-bottom font-medium text-ink-3">
                <span className="block tabular-nums text-ink-4">{index + 1}</span>
                <span className="line-clamp-3 leading-snug" title={lesson.title}>
                  {lesson.title}
                </span>
              </th>
            ))}
            <th scope="col" className="px-3 py-2 text-right font-medium text-ink-3">
              Done
            </th>
          </tr>
        </thead>
        <tbody>
          {students.map((student) => {
            const count = lessons.filter((lesson) => has(lesson.id, student.id)).length;
            return (
              <tr key={student.id} className="border-b border-rule">
                <th scope="row" className="sticky left-0 z-10 max-w-44 truncate bg-raise px-3 py-2 text-left font-medium text-ink">
                  {student.name}
                </th>
                {lessons.map((lesson) => (
                  <td key={lesson.id} className="px-2 py-2">
                    {has(lesson.id, student.id) ? (
                      <span className="inline-flex size-5 items-center justify-center rounded-full bg-[color-mix(in_oklab,var(--good)_14%,transparent)] text-good">
                        <Tick />
                        <span className="sr-only">Done</span>
                      </span>
                    ) : (
                      <span className="inline-block size-5 rounded-full shadow-[inset_0_0_0_1.3px_var(--rule-strong)]">
                        <span className="sr-only">Not done</span>
                      </span>
                    )}
                  </td>
                ))}
                <td className="px-3 py-2 text-right tabular-nums text-ink-2">
                  {count}/{lessons.length}
                </td>
              </tr>
            );
          })}
        </tbody>
        <tfoot>
          <tr>
            <th scope="row" className="sticky left-0 z-10 bg-raise px-3 py-2 text-left font-medium text-ink-3">
              Done
            </th>
            {lessons.map((lesson) => (
              <td key={lesson.id} className="px-2 py-2 tabular-nums text-ink-3">
                {(done[String(lesson.id)] ?? []).length}/{students.length}
              </td>
            ))}
            <td />
          </tr>
        </tfoot>
      </table>
    </div>
  );
}
