/**
 * The pieces the student's pages share: a lesson row with its progress and
 * quick links, the box for joining with a code, and the one-off notice a page
 * shows after a join or a sign-up sends the student there.
 */

import { useEffect, useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { ErrorLine, ProgressBar, ProgressChip, TierTag, formatDate, today } from "../teach/kit";
import { ApiError, api, type JoinResult, type StudentLesson } from "../../lib/api";

/** The lesson's slides, on the student's own route. */
export function slidesUrl(lesson: StudentLesson): string {
  return lesson.slides_url || `/learn/lessons/${lesson.id}/slides`;
}

/** The lessons split the way a student thinks of them: to start, under way, and finished. */
export function groupLessons(lessons: StudentLesson[]) {
  const byDate = (a: StudentLesson, b: StudentLesson) => {
    // Dated lessons first, soonest first; undated ones keep the teacher's order.
    if (a.scheduled_on && b.scheduled_on) return a.scheduled_on < b.scheduled_on ? -1 : a.scheduled_on > b.scheduled_on ? 1 : 0;
    if (a.scheduled_on) return -1;
    if (b.scheduled_on) return 1;
    return a.position - b.position;
  };
  const state = (lesson: StudentLesson) => (lesson.done ? "completed" : (lesson.progress?.state ?? "not_started"));
  return {
    upNext: lessons.filter((lesson) => state(lesson) === "not_started").sort(byDate),
    inProgress: lessons.filter((lesson) => state(lesson) === "in_progress").sort(byDate),
    done: lessons
      .filter((lesson) => state(lesson) === "completed")
      .sort((a, b) => (b.progress?.completed_at ?? "").localeCompare(a.progress?.completed_at ?? "")),
  };
}

/** The day a lesson is taught: "Class on" for a class lesson, "Lesson on" for one shared with a link. */
export function lessonDay(lesson: StudentLesson): string {
  if (!lesson.scheduled_on) return "";
  return `${lesson.class_id === null ? "Lesson" : "Class"} on ${formatDate(lesson.scheduled_on)}`;
}

/** Whether the lesson's homework due date has passed with the lesson unfinished. */
export function homeworkOverdue(lesson: StudentLesson, done: boolean): boolean {
  return !done && !!lesson.due_on && lesson.due_on < today();
}

/** "Homework due Fri 9 Oct", or "Homework was due" once the date has passed. */
export function homeworkDue(lesson: StudentLesson, done: boolean): string {
  if (!lesson.due_on) return "";
  return `${homeworkOverdue(lesson, done) ? "Homework was due" : "Homework due"} ${formatDate(lesson.due_on)}`;
}

/**
 * A lesson's dates for a meta line: the day it's taught, then its homework
 * due date, in the warning colour once that has passed.
 */
export function LessonDates({ lesson, done }: { lesson: StudentLesson; done: boolean }) {
  return (
    <>
      {lesson.scheduled_on && <span>{lessonDay(lesson)}</span>}
      {lesson.due_on && (
        <span className={homeworkOverdue(lesson, done) ? "font-medium text-warn" : ""}>{homeworkDue(lesson, done)}</span>
      )}
    </>
  );
}

/** One lesson in a list: what it is, who set it, when it's taught and due, how far the student has got. */
export function LessonRow({ lesson, showTeacher = true }: { lesson: StudentLesson; showTeacher?: boolean }) {
  const progress = lesson.progress;
  const completed = lesson.done || progress?.state === "completed";
  const who = [showTeacher ? lesson.teacher_name : "", lesson.class_name ?? ""].filter(Boolean).join(" · ");

  return (
    <li className="border-b border-rule py-4">
      <div className="flex items-start gap-3">
        <div className="min-w-0 flex-1">
          <Link
            to={`/learn/lessons/${lesson.id}`}
            className={`block text-[15.5px] font-medium leading-snug hover:text-accent ${completed ? "text-ink-2" : "text-ink"}`}
          >
            {lesson.title}
          </Link>
          <p className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-0.5 text-[12.5px] text-ink-3">
            <TierTag tier={lesson.tier} />
            {lesson.title !== lesson.chapter_title && <span>{lesson.chapter_title}</span>}
            <LessonDates lesson={lesson} done={completed} />
            {who && <span>{who}</span>}
          </p>
        </div>
        {progress && (progress.needs_help || progress.state !== "not_started") && (
          <ProgressChip state={completed ? "completed" : progress.state} needsHelp={progress.needs_help} />
        )}
      </div>
      {lesson.note && (
        <p className="mt-2 border-l-2 border-[color-mix(in_oklab,var(--accent)_45%,transparent)] pl-2.5 text-[13px] leading-snug text-ink-2">
          {lesson.note}
        </p>
      )}
      <div className="mt-2.5 flex flex-wrap items-center gap-x-3 gap-y-2">
        <ProgressBar
          percent={completed ? 100 : (progress?.percent ?? 0)}
          state={completed ? "completed" : progress?.state}
          className="min-w-40 flex-1"
        />
        <div className="flex gap-2">
          <Link to={`/learn/lessons/${lesson.id}`} className="btn btn-secondary min-h-9! lg:min-h-8!">
            {completed ? "Review" : progress?.state === "in_progress" ? "Continue" : "Open"}
          </Link>
          <Link to={slidesUrl(lesson)} className="btn btn-ghost min-h-9! shadow-[inset_0_0_0_1px_var(--rule-strong)] lg:min-h-8!">
            <SlidesIcon />
            Slides
          </Link>
        </div>
      </div>
    </li>
  );
}

/** A join's refusals, in words a student can act on. */
function joinError(caught: unknown): unknown {
  if (caught instanceof ApiError) {
    if (caught.status === 404) return new Error("No class or lesson has that code. Check it with your teacher.");
    if (caught.status === 403) return new Error(caught.message || "You can't join with that code.");
  }
  return caught;
}

/**
 * Joins a class or a lesson with the code a teacher gave out. A lesson opens
 * straight away; a class, or a lesson that isn't published yet, says so here
 * and tells the page to reload.
 */
export function JoinBox({ onJoined, className = "" }: { onJoined: (result: JoinResult) => void; className?: string }) {
  const navigate = useNavigate();
  const [code, setCode] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [message, setMessage] = useState<string | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    const value = code.toUpperCase().replace(/[\s-]/g, "");
    if (!value) return;
    setBusy(true);
    setError(null);
    setMessage(null);
    try {
      const result = await api.join(value);
      setCode("");
      if (result.kind === "lesson" && result.lesson && !result.pending) {
        navigate(`/learn/lessons/${result.lesson.id}`, {
          state: { notice: `You've joined the lesson ${result.lesson.title}.` },
        });
        return;
      }
      setMessage(
        result.kind === "lesson"
          ? "You've joined the lesson. It appears in your lessons once your teacher publishes it."
          : `You've joined the class ${result.class?.name ?? ""}. Its lessons are in your list.`,
      );
      onJoined(result);
    } catch (caught) {
      setError(joinError(caught));
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className={`rounded-xl border border-rule bg-raise p-4 sm:p-5 ${className}`}>
      <label htmlFor="join-code" className="text-[14px] font-semibold text-ink">
        Join with a code
      </label>
      <p className="mt-0.5 text-[13px] leading-snug text-ink-3">
        Enter the six-character class or lesson code your teacher gave you.
      </p>
      <div className="mt-3 flex gap-2">
        <input
          id="join-code"
          value={code}
          onChange={(event) => setCode(event.target.value.toUpperCase().replace(/\s/g, ""))}
          maxLength={12}
          autoComplete="off"
          autoCapitalize="characters"
          spellCheck={false}
          placeholder="ABC234"
          className="field min-w-0 max-w-48 flex-1 font-mono tracking-[0.18em]"
        />
        <button type="submit" className="btn btn-primary" disabled={busy || !code.trim()}>
          {busy ? "Joining…" : "Join"}
        </button>
      </div>
      <div className="mt-2" aria-live="polite">
        {message && <p className="text-[13px] leading-snug text-good">{message}</p>}
        <ErrorLine error={error} />
      </div>
    </form>
  );
}

/**
 * A notice another page left in the navigation state, such as "You've joined
 * the class". It shows once: the state is cleared so a reload doesn't repeat it.
 */
export function Flash() {
  const location = useLocation();
  const navigate = useNavigate();
  const [notice, setNotice] = useState<string | null>(null);

  useEffect(() => {
    const found = (location.state as { notice?: unknown } | null)?.notice;
    if (typeof found !== "string" || !found) return;
    setNotice(found);
    navigate({ pathname: location.pathname, search: location.search, hash: location.hash }, { replace: true, state: null });
  }, [location, navigate]);

  if (!notice) return null;
  return (
    <div
      role="status"
      className="fade-in mb-5 flex items-start gap-3 rounded-lg border border-[color-mix(in_oklab,var(--good)_35%,transparent)] bg-[color-mix(in_oklab,var(--good)_7%,var(--raise))] px-4 py-3"
    >
      <p className="min-w-0 flex-1 text-[13.5px] leading-snug text-ink">{notice}</p>
      <button type="button" onClick={() => setNotice(null)} aria-label="Dismiss" className="icon-btn -my-1.5 -mr-2 size-8!">
        <svg width="12" height="12" viewBox="0 0 14 14" aria-hidden>
          <path d="M3.5 3.5l7 7M10.5 3.5l-7 7" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
        </svg>
      </button>
    </div>
  );
}

/** A projector screen, the one mark for slides everywhere they're offered. */
export function SlidesIcon({ size = 14 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 16 16" fill="none" aria-hidden>
      <rect x="1.75" y="2.25" width="12.5" height="8.5" rx="1.5" stroke="currentColor" strokeWidth="1.3" />
      <path d="M8 10.75v2.5M5.5 13.75h5" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" />
    </svg>
  );
}
