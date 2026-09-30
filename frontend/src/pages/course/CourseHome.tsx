import { Link, Navigate } from "react-router-dom";

import { JoinBox } from "../../components/learn/kit";
import { Failure, Loading, ProgressBar, TierTag, formatDate, plural, today } from "../../components/teach/kit";
import type { CourseGroup, StudentLesson } from "../../lib/api";
import { signInPath, useAuth } from "../../lib/auth";
import { courseLessons, isDone, useCourse } from "./useCourse";

/**
 * My course: what a student's teachers shared with them, as a book of its
 * own. Each class is a part, in the class's teaching order, and each lesson
 * is a chapter cut to what the teacher chose. Anonymous visitors go to sign
 * in, and teachers go to their own teaching book.
 */
export default function CourseHome() {
  const { enabled, authLoading, course, error, loading, reload } = useCourse();

  if (authLoading) return <Loading />;
  if (!enabled) return <NotForYou />;
  if (error && !course) return <Failure error={error} onRetry={reload} />;
  if (loading || !course) return <Loading label="Loading your course…" />;

  const lessons = courseLessons(course);
  const done = lessons.filter(isDone).length;
  const next = lessons.find((lesson) => !isDone(lesson));

  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className="mx-auto max-w-3xl px-4 pb-16 pt-7 sm:px-8 lg:pt-10">
        <header className="flex flex-wrap items-end gap-x-6 gap-y-4">
          <div className="min-w-0 flex-[1_1_18rem]">
            <p className="text-[12px] font-semibold uppercase tracking-[0.14em] text-accent">Shared by your teachers</p>
            <h1 className="mt-1 font-serif text-[2.1rem] font-semibold leading-tight tracking-[-0.015em] text-ink">My course</h1>
            <p className="mt-1.5 max-w-xl text-[14.5px] leading-snug text-ink-3">
              The chapters your teachers set, in the order they teach them, with only the sections, lecture parts, and
              problems they chose for you.
            </p>
          </div>
          <BookSwitch />
        </header>

        {lessons.length === 0 ? (
          <div className="mt-8 space-y-4">
            <div className="rounded-xl bg-chrome px-5 py-6 shadow-[inset_0_0_0_1px_var(--rule)]">
              <p className="text-[15px] font-semibold text-ink">Nothing is shared with you yet</p>
              <p className="mt-1 text-[14px] leading-snug text-ink-3">
                When a teacher shares a lesson with you or your class, it appears here as a chapter of your course. The
                whole book is open to you in the meantime.
              </p>
              <Link to="/book" className="btn btn-secondary mt-4">
                Read the full book
              </Link>
            </div>
            <JoinBox onJoined={reload} />
          </div>
        ) : (
          <>
            <section aria-label="Your progress" className="mt-7 rounded-xl border border-rule bg-raise p-4 sm:p-5">
              <div className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
                <p className="text-[14px] font-semibold text-ink">
                  {done} of {plural(lessons.length, "lesson")} done
                </p>
                <p className="text-[13px] text-ink-3">
                  {plural(course.chapters.length, "chapter")} from {plural(course.groups.length, "class", "classes")}
                </p>
                <span className="flex-1" />
                {next && (
                  <Link to={`/course/${next.chapter_slug}?lesson=${next.id}`} className="btn btn-primary">
                    {next.progress?.state === "in_progress" ? "Continue" : "Start"}: {next.chapter_title}
                  </Link>
                )}
              </div>
              <ProgressBar
                percent={lessons.length ? Math.round((100 * done) / lessons.length) : 0}
                state={done === lessons.length ? "completed" : done > 0 ? "in_progress" : "not_started"}
                className="mt-3"
              />
            </section>

            <div className="mt-10 space-y-11">
              {course.groups.map((group) => (
                <Group key={group.class?.id ?? "shared"} group={group} />
              ))}
            </div>

            <JoinBox className="mt-12" onJoined={reload} />
          </>
        )}
      </div>
    </div>
  );
}

/** The switch between the student's course and the whole book. */
export function BookSwitch({ slug, tier }: { slug?: string; tier?: string }) {
  const full = slug ? `/book/${slug}${tier ? `?tier=${tier}` : ""}` : "/book";
  return (
    <div role="group" aria-label="Which book" className="inline-flex shrink-0 rounded-lg bg-sunk p-1 text-[13px] font-medium">
      <span aria-current="page" className="rounded-md bg-raise px-3 py-1.5 text-ink shadow-[inset_0_0_0_1px_var(--rule)]">
        My course
      </span>
      <Link to={full} className="rounded-md px-3 py-1.5 text-ink-3 transition-colors hover:text-ink">
        Full book
      </Link>
    </div>
  );
}

function Group({ group }: { group: CourseGroup }) {
  const done = group.lessons.filter(isDone).length;
  return (
    <section aria-labelledby={`group-${group.class?.id ?? "shared"}`}>
      <div className="flex items-baseline gap-3 border-b border-rule-strong pb-2">
        <h2 id={`group-${group.class?.id ?? "shared"}`} className="min-w-0 flex-1 font-serif text-[1.3rem] font-semibold text-ink">
          {group.class?.name ?? "Shared with you"}
        </h2>
        <span className="shrink-0 text-[12.5px] text-ink-3">
          {group.class ? `${group.class.teacher_name} · ` : ""}
          <span className="tabular-nums">
            {done} of {group.lessons.length}
          </span>
        </span>
      </div>
      {!group.class && (
        <p className="mt-2 text-[13px] text-ink-3">Lessons a teacher shared with you by link or code, outside a class.</p>
      )}
      <ol>
        {group.lessons.map((lesson, index) => (
          <Row key={lesson.id} lesson={lesson} number={index + 1} />
        ))}
      </ol>
    </section>
  );
}

/** What a lesson holds, in a few words: its sections, problems, and practice. */
export function contentsLine(lesson: StudentLesson): string {
  const progress = lesson.progress;
  if (!progress) return "";
  return [
    progress.sections_total > 0 ? plural(progress.sections_total, "section") : null,
    progress.problems_total > 0 ? plural(progress.problems_total, "problem") : null,
    progress.practice_required > 0 ? `${progress.practice_required} practice` : null,
    progress.slides_total > 0 ? plural(progress.slides_total, "slide") : null,
  ]
    .filter(Boolean)
    .join(" · ");
}

function Row({ lesson, number }: { lesson: StudentLesson; number: number }) {
  const done = isDone(lesson);
  const progress = lesson.progress;
  const overdue = !done && !!lesson.scheduled_on && lesson.scheduled_on < today();
  return (
    <li className="border-b border-rule">
      <Link
        to={`/course/${lesson.chapter_slug}?lesson=${lesson.id}`}
        className="group -mx-3 flex items-start gap-3 rounded-md px-3 py-4 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_4%,transparent)]"
        data-tier={lesson.tier}
      >
        <span className="w-6 shrink-0 pt-0.5 text-[13px] tabular-nums text-ink-4">{number}</span>
        <span className="min-w-0 flex-1">
          <span className={`block text-[15.5px] font-medium leading-snug group-hover:text-accent ${done ? "text-ink-2" : "text-ink"}`}>
            {lesson.chapter_title}
          </span>
          {lesson.title !== lesson.chapter_title && (
            <span className="mt-0.5 block text-[13.5px] leading-snug text-ink-3">{lesson.title}</span>
          )}
          <span className="mt-1.5 flex flex-wrap items-center gap-x-2 gap-y-1 text-[12.5px] text-ink-3">
            <TierTag tier={lesson.tier} />
            <span>{contentsLine(lesson)}</span>
            {lesson.scheduled_on && (
              <span className={overdue ? "font-medium text-warn" : ""}>
                {overdue ? "Was due" : "Due"} {formatDate(lesson.scheduled_on)}
              </span>
            )}
            {progress?.needs_help && <span className="font-medium text-bad">Help asked</span>}
          </span>
          <ProgressBar
            percent={done ? 100 : (progress?.percent ?? 0)}
            state={done ? "completed" : progress?.state}
            className="mt-2.5 max-w-sm"
          />
        </span>
        <span className="btn btn-secondary mt-0.5 hidden shrink-0 sm:inline-flex">
          {done ? "Review" : progress?.state === "in_progress" ? "Continue" : "Open"}
        </span>
      </Link>
    </li>
  );
}

/** Where someone without a course goes: sign in, or for a teacher, the teaching book. */
export function NotForYou() {
  const { user } = useAuth();
  if (user) return <Navigate to="/teach/book" replace />;
  return <Navigate to={signInPath(`${window.location.pathname}${window.location.search}`)} replace />;
}
