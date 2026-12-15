import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { Link, useParams } from "react-router-dom";

import CheckYourself from "../../components/CheckYourself";
import LecturePlayer from "../../components/LecturePlayer";
import Markdown from "../../components/Markdown";
import Problems from "../../components/Problems";
import SlateButton from "../../components/SlateButton";
import { TIER_LABEL } from "../../components/TierSwitch";
import { Flash, SlidesIcon, homeworkDue, homeworkOverdue, lessonDay, slidesUrl } from "../../components/learn/kit";
import {
  ErrorLine,
  Failure,
  Loading,
  ProgressBar,
  RequireRole,
  TierTag,
  loadChapter,
  plural,
  useLoad,
} from "../../components/teach/kit";
import {
  api,
  type Chapter,
  type Deck,
  type LessonProgress,
  type Problem,
  type ProblemKind,
  type ProblemRef,
  type ProblemStatus,
  type StudentLesson,
} from "../../lib/api";
import { allRefs, pickSections, readLine, readingLabel, resolveRef, sectionCounts, shownLectureSections } from "../../lib/lessons";
import { useStudyTracker } from "../../lib/study";

/**
 * One lesson as a student reads it: what it is for, the chapter at the level
 * chosen for them, cut to the sections the teacher picked, and the problems
 * they were set.
 *
 * The student records their own progress as they go: each section has a
 * "Mark as read" box, and each problem has a status, including "I need help",
 * which flags it for the teacher. Checking a choice or numerical answer marks
 * the problem too: solved when it's right, attempted when it isn't or when
 * the answer or the solution was open before the check. The server keeps a
 * "solved" mark on a problem whose solution was seen first as attempted. A bar
 * pinned to the top shows how far through they are.
 *
 * The lesson's lecture plays only the sections the teacher kept, and the
 * practice pool shows as many problems as the teacher chose, with "Solve
 * more" when they allowed it. Deep sections appear when the teacher picked
 * them.
 */
export default function LearnLesson() {
  const { id = "" } = useParams();
  return (
    <RequireRole role="student">
      <LessonView id={id} />
    </RequireRole>
  );
}

/**
 * Where a lesson is being read: on its own page under My lessons, or as a
 * chapter of the student's course, which links back to the course instead.
 */
export type LessonContext = "lesson" | "course";

/**
 * One lesson, loaded and opened, as the student reads it. `onUpdate` hears
 * each new state of the lesson, such as its progress after a mark.
 */
export function LessonView({
  id,
  context = "lesson",
  onUpdate,
}: {
  id: number | string;
  context?: LessonContext;
  onUpdate?: (lesson: StudentLesson) => void;
}) {
  const lesson = useLoad(() => api.studentLesson(id), [id]);
  const slug = lesson.data?.chapter_slug;
  const chapter = useLoad(() => (slug ? loadChapter(slug) : Promise.resolve(null)), [slug]);
  // The deck says which lecture sections the teacher kept. Without it the
  // lesson still reads, so a failure here only costs the video.
  const deck = useLoad(() => (lesson.data ? api.lessonSlides(lesson.data.id, "student") : Promise.resolve(null)), [lesson.data?.id]);
  const loadedId = lesson.data?.id;
  const { setData } = lesson;

  useEffect(() => {
    if (lesson.data) onUpdate?.(lesson.data);
  }, [lesson.data, onUpdate]);

  // Opening the lesson is progress too: it's what moves it to "In progress"
  // and what the teacher sees as the student's last activity.
  const opened = useRef<number | null>(null);
  useEffect(() => {
    if (loadedId === undefined || opened.current === loadedId) return;
    opened.current = loadedId;
    api
      .openedLesson(loadedId)
      .then((progress) => setData((current) => ({ ...current, progress })))
      .catch(() => undefined);
  }, [loadedId, setData]);

  const error = lesson.error ?? chapter.error;
  if (error && (!lesson.data || !chapter.data)) {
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
  return (
    <Body lesson={lesson.data} chapter={chapter.data} deck={deck.data ?? null} onChange={lesson.setData} context={context} />
  );
}

/**
 * The problems a lesson sets, with the ref each one has, in the order the
 * Problems component shows them. Null refs mean every classwork and homework
 * problem the tier has. The pool comes from the server already in order.
 */
function problemSet(chapter: Chapter, lesson: StudentLesson) {
  const problems: Record<ProblemKind, Problem[]> = { classwork: [], homework: [], practice: [] };
  const refs: Record<ProblemKind, ProblemRef[]> = { classwork: [], homework: [], practice: [] };
  for (const ref of [...(lesson.problems ?? allRefs(chapter, lesson.tier)), ...(lesson.practice ?? [])]) {
    const found = resolveRef(chapter, ref);
    if (!found || problems[found.kind].includes(found.problem)) continue;
    problems[found.kind].push(found.problem);
    refs[found.kind].push(ref);
  }
  return { problems, refs };
}

const WORKED: (ProblemStatus | undefined)[] = ["solved", "attempted"];

/**
 * The server's percentage, worked out locally so a tick shows at once. Pool
 * problems count up to `practice_required`, as they do on the server.
 */
function recount(progress: LessonProgress, pool: Set<ProblemRef>): LessonProgress {
  const entries = Object.entries(progress.problems);
  const core = entries.filter(([ref, status]) => !pool.has(ref) && WORKED.includes(status)).length;
  const practiceDone = entries.filter(([ref, status]) => pool.has(ref) && WORKED.includes(status)).length;
  const counted = progress.sections_done.length + core + Math.min(practiceDone, progress.practice_required);
  const total = progress.sections_total + progress.problems_total + progress.practice_required;
  const percent = progress.completed_at ? 100 : total > 0 ? Math.round((100 * counted) / total) : 0;
  const needsHelp = Object.values(progress.problems).includes("stuck");
  const state = progress.completed_at ? "completed" : "in_progress";
  return { ...progress, percent, practice_done: practiceDone, needs_help: needsHelp, state };
}

function Body({
  lesson,
  chapter,
  deck,
  onChange,
  context,
}: {
  lesson: StudentLesson;
  chapter: Chapter;
  deck: Deck | null;
  onChange: (update: StudentLesson | ((current: StudentLesson) => StudentLesson)) => void;
  context: LessonContext;
}) {
  const inCourse = context === "course";
  // The full chapter opens at the lesson's level, where the book marks what the lesson covers.
  const fullChapter = `/book/${chapter.slug}?tier=${lesson.tier}`;
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [itemError, setItemError] = useState<unknown>(null);
  const body = chapter.tiers[lesson.tier];
  // A student's active time and the parts they see, for their teacher.
  useStudyTracker(chapter.slug, body ? lesson.tier : null);
  const whole = lesson.sections === null;
  const text = useMemo(() => (body ? pickSections(body.body, lesson.sections) : ""), [body, lesson.sections]);
  const deepText = useMemo(
    () => (body?.deep ? pickSections(body.deep.body, lesson.sections, true) : ""),
    [body, lesson.sections],
  );
  const { problems, refs } = useMemo(() => problemSet(chapter, lesson), [chapter, lesson]);
  const pool = useMemo(() => new Set(lesson.practice ?? []), [lesson.practice]);
  // The lecture sections the student's player shows: those whose slides the
  // teacher kept.
  const lecture = deck?.lecture ?? null;
  const kept = useMemo(() => {
    if (!deck) return [];
    const ids = new Set(deck.slides.map((slide) => slide.id));
    return shownLectureSections(deck.lecture, (id) => ids.has(id));
  }, [deck]);
  const level = TIER_LABEL[lesson.tier].toLowerCase();
  const progress = lesson.progress;
  const done = lesson.done || progress?.state === "completed";
  const overdue = homeworkOverdue(lesson, done);

  async function toggleDone() {
    setBusy(true);
    setError(null);
    try {
      onChange(await api.markDone(lesson.id, !done));
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(false);
    }
  }

  const setProgress = useCallback(
    (next: LessonProgress) => onChange((current) => ({ ...current, progress: next })),
    [onChange],
  );

  // Each mark takes a number, and only the newest mark's reply is applied, so
  // a slow reply to an earlier mark can't bring back a status the student has
  // already moved past, such as "Attempted" after a right answer.
  const latest = useRef(0);

  /** Records one item's status, showing it straight away and undoing it if the server refuses. */
  const mark = useCallback(
    async (kind: "section" | "problem", item: string, status: "done" | ProblemStatus | null) => {
      if (!progress) return;
      const before = progress;
      const sectionsDone =
        kind === "section"
          ? status
            ? [...before.sections_done.filter((id) => id !== item), item]
            : before.sections_done.filter((id) => id !== item)
          : before.sections_done;
      const problemMap = { ...before.problems };
      if (kind === "problem") {
        if (status) problemMap[item] = status as ProblemStatus;
        else delete problemMap[item];
      }
      const ticket = ++latest.current;
      setItemError(null);
      setProgress(recount({ ...before, sections_done: sectionsDone, problems: problemMap }, pool));
      try {
        const next = await api.markItem(lesson.id, { kind, item, status });
        if (ticket === latest.current) setProgress(next);
      } catch (caught) {
        if (ticket === latest.current) setProgress(before);
        setItemError(caught);
      }
    },
    [lesson.id, pool, progress, setProgress],
  );

  /**
   * A checked answer marks the problem: solved when it's right, attempted when
   * it isn't, never undoing a solve. A right answer checked after the answer
   * or the working was shown counts as attempted, not solved.
   */
  const onCheck = useCallback(
    (ref: ProblemRef, correct: boolean, revealed: boolean) => {
      const now = progress?.problems[ref];
      if (now === "solved") return;
      if (correct && !revealed) void mark("problem", ref, "solved");
      else if (!now) void mark("problem", ref, "attempted");
    },
    [mark, progress],
  );

  /** Reaching a lecture section counts as seeing its slide, as the presenter counts it. */
  const onSection = useCallback(
    (section: { id: string }) => {
      if (!deck) return;
      const at = deck.slides.findIndex((slide) => slide.id === `lecture:${section.id}`);
      if (at >= 0 && progress && at + 1 > progress.slides_seen) {
        api
          .slidesSeen(lesson.id, at + 1)
          .then(setProgress)
          .catch(() => undefined);
      }
    },
    [deck, lesson.id, progress, setProgress],
  );

  const worked = progress
    ? Object.entries(progress.problems).filter(([ref, status]) => !pool.has(ref) && status !== "stuck").length
    : 0;
  const summary = [
    progress && progress.sections_total > 0 ? readLine(sectionCounts(lesson.sections, progress.sections_total, progress.sections_done)) : null,
    progress && progress.problems_total > 0 ? `${worked} of ${plural(progress.problems_total, "problem")} worked` : null,
    progress && progress.practice_required > 0
      ? `${Math.min(progress.practice_done, progress.practice_required)} of ${progress.practice_required} practice problems`
      : null,
  ]
    .filter(Boolean)
    .join(" · ");

  const doneButton = (
    <button
      type="button"
      onClick={toggleDone}
      disabled={busy}
      aria-pressed={done}
      className={`btn ${done ? "btn-secondary" : "btn-primary"}`}
    >
      {done ? "Mark as not done" : "Mark lesson done"}
    </button>
  );

  return (
    // The lesson's own level colours its markers, whatever level the reader
    // last chose for the book.
    <article className="relative min-h-0 flex-1 overflow-y-auto overscroll-contain bg-canvas" data-tier={lesson.tier}>
      <div className="sticky top-0 z-20 border-b border-rule bg-[color-mix(in_oklab,var(--canvas)_90%,transparent)] backdrop-blur-md">
        <div className="mx-auto flex min-h-12 max-w-[44rem] items-center gap-2 px-3 py-1.5 sm:gap-3 sm:px-5">
          <div className="min-w-0 flex-1">
            <p className="flex items-baseline gap-2 text-[12px] text-ink-3">
              <span className="min-w-0 flex-1 truncate font-medium text-ink-2">{lesson.title}</span>
              {done && <span className="shrink-0 font-medium text-good">Done</span>}
              {!done && progress?.needs_help && <span className="shrink-0 font-medium text-bad">Help asked</span>}
            </p>
            <ProgressBar
              percent={done ? 100 : (progress?.percent ?? 0)}
              state={done ? "completed" : progress?.state}
              className="mt-1"
            />
          </div>
          <Link
            to={slidesUrl(lesson)}
            aria-label="Open the slides"
            title="Slides"
            className="btn btn-ghost min-h-9! px-2.5! shadow-[inset_0_0_0_1px_var(--rule-strong)] lg:min-h-8!"
          >
            <SlidesIcon />
            <span className="hidden sm:inline">Slides</span>
          </Link>
          <button
            type="button"
            onClick={toggleDone}
            disabled={busy}
            aria-pressed={done}
            className={`btn min-h-9! px-2.5! lg:min-h-8! ${done ? "btn-secondary" : "btn-primary"}`}
          >
            {done ? "Done ✓" : "Mark done"}
          </button>
        </div>
      </div>

      <div className="reader-grid reader-grid-bare px-5 pb-16 pt-7 sm:px-8 lg:pt-10">
        <div className="reader-main">
        <Flash />
        <nav aria-label="Breadcrumb" className="text-[13px] text-ink-3">
          <Link to="/" className="hover:text-ink">
            Home
          </Link>
          <span className="mx-1.5 text-ink-4">/</span>
          <Link to={inCourse ? "/course" : "/learn"} className="hover:text-ink">
            {inCourse ? "My course" : "My lessons"}
          </Link>
          {(lesson.class_name || lesson.teacher_name) && (
            <>
              <span className="mx-1.5 text-ink-4">/</span>
              <span className="text-ink-2">{lesson.class_name || lesson.teacher_name}</span>
            </>
          )}
        </nav>

        <p className="kicker mt-5 flex flex-wrap items-center gap-x-2 gap-y-1">
          <TierTag tier={lesson.tier} />
          {lesson.scheduled_on && (
            <>
              <span className="text-ink-4">·</span>
              {lessonDay(lesson)}
            </>
          )}
          {lesson.due_on && (
            <>
              <span className="text-ink-4">·</span>
              <span className={overdue ? "font-medium text-warn" : ""}>{homeworkDue(lesson, done)}</span>
            </>
          )}
          {lesson.duration_minutes ? (
            <>
              <span className="text-ink-4">·</span>
              {lesson.duration_minutes} min
            </>
          ) : null}
          {lesson.teacher_name && (
            <>
              <span className="text-ink-4">·</span>
              {lesson.teacher_name}
            </>
          )}
          {done && (
            <>
              <span className="text-ink-4">·</span>
              <span className="font-medium text-good">Done</span>
            </>
          )}
        </p>
        <h1 className="mt-2 font-serif text-[2.4rem] font-medium leading-[1.08] text-ink text-balance sm:text-[3rem]">
          {lesson.title}
        </h1>
        <SlateButton slug={lesson.chapter_slug} title={lesson.title} />
        {lesson.title !== lesson.chapter_title && (
          <p className="mt-1.5 text-[14px] text-ink-3">From the chapter {lesson.chapter_title}</p>
        )}
        {chapter.question && <p className="mt-3 font-serif text-[1.3rem] italic leading-snug text-ink-3">{chapter.question}</p>}

        {progress && progress.slides_total > 0 && (
          <div className="mt-6 grid gap-2 sm:flex sm:flex-wrap">
            <Link to={slidesUrl(lesson)} className="btn btn-secondary min-h-11! px-5! text-[14px]!">
              <SlidesIcon size={16} />
              Open the slides
              <span className="font-normal opacity-70">
                {progress.slides_seen > 0 ? `${Math.min(progress.slides_seen, progress.slides_total)} of ${progress.slides_total} seen` : `${progress.slides_total} slides`}
              </span>
            </Link>
          </div>
        )}
        {summary && <p className="mt-3 text-[13px] text-ink-3">{summary}</p>}
        <ErrorLine error={error} />

        {(lesson.objectives || lesson.student_notes || lesson.note) && (
          <div className="mt-7 space-y-3">
            {lesson.objectives && (
              <aside className="rounded-lg bg-chrome px-5 py-4 shadow-[inset_0_0_0_1px_var(--rule)]">
                <p className="text-[13px] font-semibold text-ink">What this lesson is for</p>
                <div className="mt-1.5 text-[14.5px] leading-snug text-ink-2">
                  <Markdown variant="plain">{lesson.objectives}</Markdown>
                </div>
              </aside>
            )}
            {lesson.student_notes && (
              <aside className="rounded-lg bg-chrome px-5 py-4 shadow-[inset_0_0_0_1px_var(--rule)]">
                <p className="text-[13px] font-semibold text-ink">From your teacher</p>
                <div className="mt-1.5 text-[14.5px] leading-snug text-ink-2">
                  <Markdown variant="plain">{lesson.student_notes}</Markdown>
                </div>
              </aside>
            )}
            {lesson.note && (
              <aside className="callout callout-key">
                <div className="callout-label">A note for you</div>
                <p className="text-[14.5px] leading-snug text-ink">{lesson.note}</p>
              </aside>
            )}
          </div>
        )}

        {lecture && kept.length > 0 && (
          <section aria-labelledby="lecture-title" className="mt-8">
            <h2 id="lecture-title" className="mb-2 text-[13px] font-semibold text-ink">
              The lecture{kept.length < lecture.sections.length ? `: ${kept.length} of ${lecture.sections.length} sections` : ""}
            </h2>
            <LecturePlayer lecture={lecture} only={kept.length < lecture.sections.length ? kept : null} onSection={onSection} />
          </section>
        )}

        {!body ? (
          <div className="mt-10 rounded-lg bg-chrome px-5 py-6 text-center shadow-[inset_0_0_0_1px_var(--rule)]">
            <p className="text-[14px] text-ink-2">This chapter has no text at the {level} level.</p>
            <Link to={fullChapter} className="btn btn-secondary mt-3">
              Read the chapter
            </Link>
          </div>
        ) : (
          <>
            <div className="mt-10 flex flex-wrap items-baseline gap-x-3 gap-y-1 border-t border-rule-strong pt-3">
              <span className="text-[13px] font-semibold text-ink">
                {readingLabel(body, lesson.sections, level)}
              </span>
              {!whole && (
                <Link to={fullChapter} className="text-[13px] text-accent underline decoration-1 underline-offset-[3px]">
                  Show the whole chapter
                </Link>
              )}
            </div>

            {whole && chapter.opening && (
              <div className="mt-8" data-track="opening">
                <Markdown variant="opening">{chapter.opening}</Markdown>
              </div>
            )}

            {text.trim() ? (
              <SectionsWithMarks
                text={text}
                done={progress?.sections_done ?? []}
                enabled={!!progress}
                onMark={(id, value) => void mark("section", id, value ? "done" : null)}
              />
            ) : deepText.trim() ? null : (
              <p className="mt-8 text-[14px] text-ink-3">This lesson doesn't set any reading. The problems are below.</p>
            )}

            {whole && <CheckYourself questions={body.questions} />}

            {deepText.trim() && (
              <section aria-labelledby="deeper-title" className="mt-14 border-t-2 border-rule-strong pt-8">
                <h2 id="deeper-title" className="font-serif text-[1.6rem] font-semibold leading-tight text-ink">
                  Going deeper
                </h2>
                <p className="mt-1 text-[14px] text-ink-3">Your teacher added these sections from beyond the core text.</p>
                <SectionsWithMarks
                  text={deepText}
                  deep
                  done={progress?.sections_done ?? []}
                  enabled={!!progress}
                  onMark={(id, value) => void mark("section", id, value ? "done" : null)}
                />
              </section>
            )}
          </>
        )}

        <Problems
          problems={problems}
          slug={lesson.chapter_slug}
          refs={refs}
          reloadOn={progress}
          practiceVisible={lesson.practice_visible}
          practiceMore={lesson.practice_more}
          onCheck={progress ? onCheck : undefined}
          homeworkNote={
            lesson.due_on ? (
              <span className={overdue ? "font-medium text-warn" : "font-medium text-ink-2"}>{homeworkDue(lesson, done)}</span>
            ) : null
          }
          footer={
            progress
              ? (kind, index) => {
                  const ref = refs[kind][index];
                  if (!ref) return null;
                  return (
                    <ProblemStatusControl
                      value={progress.problems[ref] ?? null}
                      onChange={(status) => void mark("problem", ref, status)}
                    />
                  );
                }
              : undefined
          }
        />
        <div className="mt-3" aria-live="polite">
          <ErrorLine error={itemError} />
        </div>

        <section className="mt-12 flex flex-col gap-4 rounded-xl border border-rule-strong bg-raise p-5 sm:flex-row sm:items-center sm:gap-6">
          <div className="min-w-0 flex-1">
            <p className={`text-[12.5px] font-semibold ${done ? "text-good" : "text-ink-3"}`}>
              {done ? "Done" : "Finished the lesson?"}
            </p>
            <p className="mt-1 text-[14px] leading-snug text-ink-3">
              {done
                ? "Your teacher can see you've finished it."
                : "Mark it as done, and your teacher sees it in your progress."}
            </p>
          </div>
          <div className="flex flex-wrap gap-2 self-start sm:self-center">
            {doneButton}
            <Link to={inCourse ? "/course" : "/"} className="btn btn-ghost">
              {inCourse ? "Back to My course" : "Back to your dashboard"}
            </Link>
          </div>
        </section>
        </div>
        <div className="reader-margin-spacer" aria-hidden />
      </div>
    </article>
  );
}

/**
 * The lesson's reading, with a "Mark as read" box at the end of each section.
 * The chapter renders as one Markdown document so its sections keep their
 * numbers and shared styling, and the boxes go into each rendered section
 * through a portal.
 */
function SectionsWithMarks({
  text,
  deep = false,
  done,
  enabled,
  onMark,
}: {
  text: string;
  deep?: boolean;
  done: string[];
  enabled: boolean;
  onMark: (id: string, value: boolean) => void;
}) {
  const box = useRef<HTMLDivElement>(null);
  const [hosts, setHosts] = useState<{ id: string; host: HTMLElement }[]>([]);

  useLayoutEffect(() => {
    const root = box.current;
    if (!root) return;
    const made = Array.from(root.querySelectorAll<HTMLElement>("section[data-section]")).map((section) => {
      const host = document.createElement("div");
      host.className = "lesson-mark";
      section.appendChild(host);
      return { id: section.id, host };
    });
    setHosts(made);
    return () => {
      made.forEach(({ host }) => host.remove());
      setHosts([]);
    };
  }, [text]);

  return (
    <div ref={box} className="mt-8">
      <Markdown variant={deep ? "deep" : "chapter"} margin>
        {text}
      </Markdown>
      {hosts.map(({ id, host }) =>
        createPortal(
          <ReadBox checked={done.includes(id)} disabled={!enabled} onChange={(value) => onMark(id, value)} />,
          host,
          id,
        ),
      )}
    </div>
  );
}

function ReadBox({ checked, disabled, onChange }: { checked: boolean; disabled: boolean; onChange: (value: boolean) => void }) {
  return (
    <label
      className={`mt-6 flex min-h-11 cursor-pointer items-center gap-3 rounded-lg px-3.5 py-2 font-sans text-[14px] font-medium transition-colors ${
        checked
          ? "bg-[color-mix(in_oklab,var(--good)_8%,transparent)] text-good shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--good)_35%,transparent)]"
          : "text-ink-2 shadow-[inset_0_0_0_1px_var(--rule-strong)] hover:bg-[color-mix(in_oklab,var(--ink)_4%,transparent)]"
      } ${disabled ? "cursor-default opacity-60" : ""}`}
    >
      <input
        type="checkbox"
        checked={checked}
        disabled={disabled}
        onChange={(event) => onChange(event.target.checked)}
        className="size-5 shrink-0 accent-[var(--good)]"
      />
      {checked ? "Read" : "Mark as read"}
    </label>
  );
}

const PROBLEM_STATES: { value: ProblemStatus; label: string }[] = [
  { value: "attempted", label: "Attempted" },
  { value: "solved", label: "Solved" },
  { value: "stuck", label: "I need help" },
];

/** A student's own status for one problem. Pressing the chosen status again clears it. */
function ProblemStatusControl({
  value,
  onChange,
}: {
  value: ProblemStatus | null;
  onChange: (status: ProblemStatus | null) => void;
}) {
  return (
    <div>
      <div role="group" aria-label="Your status for this problem" className="flex flex-wrap items-center gap-1.5">
        <span className="mr-1 text-[12.5px] font-medium text-ink-3">Your status</span>
        {PROBLEM_STATES.map((option) => {
          const active = value === option.value;
          const colour = option.value === "stuck" ? "var(--bad)" : option.value === "solved" ? "var(--good)" : "var(--accent)";
          return (
            <button
              key={option.value}
              type="button"
              aria-pressed={active}
              onClick={() => onChange(active ? null : option.value)}
              className="flex min-h-9 items-center gap-1.5 rounded-full px-3 text-[13px] font-medium transition-colors lg:min-h-8"
              style={
                active
                  ? {
                      color: colour,
                      background: `color-mix(in oklab, ${colour} 10%, transparent)`,
                      boxShadow: `inset 0 0 0 1.5px color-mix(in oklab, ${colour} 55%, transparent)`,
                    }
                  : { color: "var(--ink-3)", boxShadow: "inset 0 0 0 1px var(--rule-strong)" }
              }
            >
              {active && <span aria-hidden>✓</span>}
              {option.label}
            </button>
          );
        })}
      </div>
      {value === "stuck" && (
        <p className="mt-2 text-[12.5px] leading-snug text-ink-3">Your teacher can see you asked for help with this one.</p>
      )}
    </div>
  );
}
