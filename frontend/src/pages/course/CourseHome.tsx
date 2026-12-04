import { Link, Navigate } from "react-router-dom";

import { JoinBox, LessonDates } from "../../components/learn/kit";
import { Failure, Loading, ProgressBar, TierTag, plural } from "../../components/teach/kit";
import type { CourseGroup, StudentLesson } from "../../lib/api";
import { signInPath, useAuth } from "../../lib/auth";
import { averagePercent, courseLessons, isDone, useCourse } from "./useCourse";
import { sectionCounts, sectionsLine } from "../../lib/lessons";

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
      <div className="px-4 pb-16 pt-7 sm:px-8 lg:pt-12">
        <div className="contents-page mx-auto">
          <header className="contents-head">
            <span className="kicker">Shared by your teachers</span>
            <h1 className="mt-2 font-serif text-[2.4rem] font-medium leading-[1.08] text-ink sm:text-[3rem]">My course</h1>
            <p className="mt-4 max-w-xl text-[1.1rem] leading-relaxed text-ink-3">
              The chapters your teachers set, in the order they teach them, with only the sections, lecture parts, and
              problems they chose for you.
            </p>
            <div className="mt-5">
              <BookSwitch />
            </div>
          </header>

          {lessons.length === 0 ? (
            <div className="contents-body space-y-4">
              <div className="border border-rule-strong px-5 py-6">
                <p className="text-[16px] font-semibold text-ink">Nothing is shared with you yet</p>
                <p className="mt-1 text-[15px] leading-snug text-ink-3">
                  When a teacher shares a lesson with you or your class, it appears here as a chapter of your course.
                  The whole book is open to you in the meantime.
                </p>
                <Link to="/book" className="btn btn-secondary mt-4">
                  Read the full book
                </Link>
              </div>
              <JoinBox onJoined={reload} />
            </div>
          ) : (
            <>
              <aside className="contents-notes" aria-label="Your progress">
                <p>
                  <strong>
                    {done} of {plural(lessons.length, "lesson")} done.
                  </strong>{" "}
                  {plural(course.chapters.length, "chapter")} from {plural(course.groups.length, "class", "classes")}.
                </p>
                <ProgressBar
                  percent={averagePercent(lessons)}
                  state={done === lessons.length ? "completed" : averagePercent(lessons) > 0 ? "in_progress" : "not_started"}
                />
                {next && (
                  <p>
                    <Link to={`/course/${next.chapter_slug}?lesson=${next.id}`} className="btn btn-primary">
                      {next.progress?.state === "in_progress" ? "Continue" : "Start"}: {next.chapter_title}
                    </Link>
                  </p>
                )}
              </aside>

              <div className="contents-body">
                {course.groups.map((group) => (
                  <Group key={group.class?.id ?? "shared"} group={group} />
                ))}
                <JoinBox className="mt-12" onJoined={reload} />
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

/** The switch between the student's course and the whole book. */
export function BookSwitch({ slug, tier }: { slug?: string; tier?: string }) {
  const full = slug ? `/book/${slug}${tier ? `?tier=${tier}` : ""}` : "/book";
  return (
    <div role="group" aria-label="Which book" className="tier-switch shrink-0">
      <span aria-current="page" className="bg-ink px-3 py-0.5 font-mono text-[12px] font-semibold text-canvas">
        My course
      </span>
      <Link to={full} className="border-l border-rule-strong px-3 py-0.5 font-mono text-[12px] text-ink-3 transition-colors hover:text-ink">
        Full book
      </Link>
    </div>
  );
}

function Group({ group }: { group: CourseGroup }) {
  const done = group.lessons.filter(isDone).length;
  return (
    <section className="contents-part" aria-labelledby={`group-${group.class?.id ?? "shared"}`}>
      <h2 id={`group-${group.class?.id ?? "shared"}`} className="contents-part-title">
        <span>{group.class?.name ?? "Shared with you"}</span>
        <span className="contents-part-count">
          {group.class ? `${group.class.teacher_name} \u00b7 ` : ""}
          {done} of {group.lessons.length}
        </span>
      </h2>
      {!group.class && (
        <p className="mt-2 text-[14px] text-ink-3">Lessons a teacher shared with you by link or code, outside a class.</p>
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
    progress.sections_total > 0 ? sectionsLine(sectionCounts(lesson.sections, progress.sections_total)) : null,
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
  return (
    <li className="border-b border-rule">
      <Link to={`/course/${lesson.chapter_slug}?lesson=${lesson.id}`} className="contents-row" data-tier={lesson.tier}>
        <span className="contents-num">{number}</span>
        <span className="contents-title">
          <span className={`contents-name ${done ? "text-ink-3" : ""}`}>{lesson.chapter_title}</span>
          <span className="contents-dots" aria-hidden />
        </span>
        <span className="contents-meta">
          <TierTag tier={lesson.tier} />
          <span className="contents-min">{done ? "done" : (progress?.percent ?? 0) > 0 ? `${progress?.percent}%` : "open"}</span>
        </span>
        <span className="contents-summary">
          {lesson.title !== lesson.chapter_title && <span className="block">{lesson.title}</span>}
          <span className="flex flex-wrap items-center gap-x-2 gap-y-1">
            <span>{contentsLine(lesson)}</span>
            <LessonDates lesson={lesson} done={done} />
            {progress?.needs_help && <span className="font-medium text-bad">Help asked</span>}
          </span>
          <ProgressBar
            percent={done ? 100 : (progress?.percent ?? 0)}
            state={done ? "completed" : progress?.state}
            className="mt-2 max-w-sm"
          />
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
