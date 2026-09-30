import { useCallback } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";

import { TIER_LABEL, TierDot } from "../../components/TierSwitch";
import { Failure, Loading } from "../../components/teach/kit";
import type { StudentLesson } from "../../lib/api";
import { LessonView } from "../learn/LearnLesson";
import { BookSwitch, NotForYou } from "./CourseHome";
import { chapterLessons, courseLessons, isDone, patchLesson, useCourse } from "./useCourse";

/**
 * One chapter of a student's course: the lesson their teacher built from it,
 * with only the sections, deep sections, lecture parts, and problems the
 * teacher chose, at the student's level. When several lessons cover the
 * chapter, a row of tabs picks between them. A switch opens the same chapter
 * in the full book, where the shared parts are marked.
 */
export default function CourseChapter() {
  const { slug = "" } = useParams();
  const [params, setParams] = useSearchParams();
  const { enabled, authLoading, course, error, loading, reload } = useCourse();
  const update = useCallback((lesson: StudentLesson) => patchLesson(lesson), []);

  if (authLoading) return <Loading />;
  if (!enabled) return <NotForYou />;
  if (error && !course) return <Failure error={error} onRetry={reload} />;
  if (loading || !course) return <Loading label="Loading your course…" />;

  const here = chapterLessons(course, slug);
  if (here.length === 0) {
    return (
      <div className="flex flex-1 items-center justify-center p-8 text-center">
        <div className="max-w-sm">
          <p className="font-serif text-lg text-ink">This chapter isn't in your course.</p>
          <p className="mt-1.5 text-[14px] text-ink-3">Your teachers haven't shared it with you, but the full book has it.</p>
          <div className="mt-4 flex flex-wrap justify-center gap-2">
            <Link to={`/book/${slug}`} className="btn btn-primary">
              Read it in the full book
            </Link>
            <Link to="/course" className="btn btn-ghost">
              My course
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const asked = Number(params.get("lesson"));
  const lesson = here.find((entry) => entry.id === asked) ?? here[0];
  const all = courseLessons(course);
  const at = all.findIndex((entry) => entry.id === lesson.id);
  const prev = at > 0 ? all[at - 1] : null;
  const next = at >= 0 && at < all.length - 1 ? all[at + 1] : null;

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <div className="shrink-0 border-b border-rule bg-chrome">
        <div className="mx-auto flex max-w-[44rem] flex-wrap items-center gap-x-3 gap-y-2 px-3 py-2 sm:px-5">
          <p className="min-w-0 flex-1 truncate text-[12.5px] text-ink-3">
            <span className="font-medium text-ink-2">{lesson.class_name ?? "Shared with you"}</span>
            {lesson.teacher_name && <span> · {lesson.teacher_name}</span>}
            {at >= 0 && (
              <span className="tabular-nums">
                {" "}
                · {at + 1} of {all.length}
              </span>
            )}
          </p>
          <div className="flex items-center gap-1">
            <Step to={prev} label="Previous" />
            <Step to={next} label="Next" />
          </div>
          <BookSwitch slug={slug} tier={lesson.tier} />
        </div>
        {here.length > 1 && (
          <div className="mx-auto max-w-[44rem] px-3 pb-2 sm:px-5">
            <div role="tablist" aria-label="Lessons from this chapter" className="flex gap-1.5 overflow-x-auto">
              {here.map((entry) => {
                const current = entry.id === lesson.id;
                return (
                  <button
                    key={entry.id}
                    type="button"
                    role="tab"
                    aria-selected={current}
                    onClick={() => setParams({ lesson: String(entry.id) })}
                    className={`flex min-h-8 shrink-0 items-center gap-1.5 rounded-full px-3 text-[12.5px] font-medium transition-colors ${
                      current
                        ? "bg-raise text-ink shadow-[inset_0_0_0_1px_var(--ink-4)]"
                        : "text-ink-3 shadow-[inset_0_0_0_1px_var(--rule-strong)] hover:text-ink"
                    }`}
                  >
                    <TierDot tier={entry.tier} />
                    <span className="max-w-56 truncate">{entry.title}</span>
                    <span className="font-normal text-ink-4">
                      {entry.class_name ?? TIER_LABEL[entry.tier]}
                      {isDone(entry) ? " · done" : ""}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>
        )}
      </div>
      <LessonView key={lesson.id} id={lesson.id} context="course" onUpdate={update} />
    </div>
  );
}

function Step({ to, label }: { to: StudentLesson | null; label: "Previous" | "Next" }) {
  const glyph = label === "Previous" ? "←" : "→";
  if (!to) {
    return (
      <span aria-hidden className="icon-btn size-8! cursor-default opacity-30">
        {glyph}
      </span>
    );
  }
  return (
    <Link
      to={`/course/${to.chapter_slug}?lesson=${to.id}`}
      aria-label={`${label}: ${to.chapter_title}`}
      title={`${label}: ${to.chapter_title}`}
      className="icon-btn size-8!"
    >
      {glyph}
    </Link>
  );
}
