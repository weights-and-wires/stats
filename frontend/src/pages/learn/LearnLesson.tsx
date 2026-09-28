import { useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";

import CheckYourself from "../../components/CheckYourself";
import Markdown from "../../components/Markdown";
import Problems from "../../components/Problems";
import { TIER_LABEL } from "../../components/TierSwitch";
import { ErrorLine, Failure, Loading, RequireRole, TierTag, formatDate, loadChapter, useLoad } from "../../components/teach/kit";
import { api, type Chapter, type StudentLesson } from "../../lib/api";
import { pickSections, problemsFor } from "../../lib/lessons";
import { sections as readSections } from "../../lib/outline";

/**
 * One lesson as a student reads it: what it is for, the chapter at the level
 * chosen for them, cut to the sections the teacher picked, and the problems
 * they were set.
 */
export default function LearnLesson() {
  return (
    <RequireRole role="student">
      <Lesson />
    </RequireRole>
  );
}

function Lesson() {
  const { id = "" } = useParams();
  const lesson = useLoad(() => api.studentLesson(id), [id]);
  const slug = lesson.data?.chapter_slug;
  const chapter = useLoad(() => (slug ? loadChapter(slug) : Promise.resolve(null)), [slug]);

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
  return <Body lesson={lesson.data} chapter={chapter.data} onChange={lesson.setData} />;
}

function Body({
  lesson,
  chapter,
  onChange,
}: {
  lesson: StudentLesson;
  chapter: Chapter;
  onChange: (lesson: StudentLesson) => void;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const body = chapter.tiers[lesson.tier];
  const whole = lesson.sections === null;
  const text = useMemo(() => (body ? pickSections(body.body, lesson.sections) : ""), [body, lesson.sections]);
  const total = useMemo(() => (body ? readSections(body.body).length : 0), [body]);
  const problems = useMemo(() => problemsFor(chapter, lesson.tier, lesson.problems), [chapter, lesson.tier, lesson.problems]);
  const level = TIER_LABEL[lesson.tier].toLowerCase();

  async function toggle() {
    setBusy(true);
    setError(null);
    try {
      onChange(await api.markDone(lesson.id, !lesson.done));
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(false);
    }
  }

  const doneButton = (
    <button
      type="button"
      onClick={toggle}
      disabled={busy}
      aria-pressed={lesson.done}
      className={`btn ${lesson.done ? "btn-secondary" : "btn-primary"}`}
    >
      {lesson.done ? "Mark as not done" : "Mark as done"}
    </button>
  );

  return (
    // The lesson's own level colours its markers, whatever level the reader
    // last chose for the book.
    <article className="min-h-0 flex-1 overflow-y-auto overscroll-contain bg-canvas" data-tier={lesson.tier}>
      <div className="mx-auto max-w-[44rem] px-5 pb-16 pt-7 sm:px-8 lg:pt-10">
        <nav aria-label="Breadcrumb" className="text-[13px] text-ink-3">
          <Link to="/learn" className="hover:text-ink">
            My lessons
          </Link>
          <span className="mx-1.5 text-ink-4">/</span>
          <span className="text-ink-2">{lesson.class_name}</span>
        </nav>

        <p className="mt-5 flex flex-wrap items-center gap-x-2 gap-y-1 text-[13px] text-ink-3">
          <TierTag tier={lesson.tier} />
          {lesson.scheduled_on && (
            <>
              <span className="text-ink-4">·</span>
              {formatDate(lesson.scheduled_on)}
            </>
          )}
          {lesson.duration_minutes ? (
            <>
              <span className="text-ink-4">·</span>
              {lesson.duration_minutes} min
            </>
          ) : null}
          {lesson.done && (
            <>
              <span className="text-ink-4">·</span>
              <span className="font-medium text-good">Done</span>
            </>
          )}
        </p>
        <h1 className="mt-2 font-serif text-[2.1rem] font-semibold leading-[1.15] tracking-[-0.015em] text-ink text-balance sm:text-[2.45rem]">
          {lesson.title}
        </h1>
        {lesson.title !== lesson.chapter_title && (
          <p className="mt-1.5 text-[14px] text-ink-3">From the chapter {lesson.chapter_title}</p>
        )}
        {chapter.question && <p className="mt-3 font-serif text-[1.16rem] italic leading-snug text-ink-3">{chapter.question}</p>}

        <div className="mt-5 flex flex-wrap gap-2">
          <Link to={`/learn/lessons/${lesson.id}/slides`} className="btn btn-secondary">
            View slides
          </Link>
          {doneButton}
        </div>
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

        {!body ? (
          <div className="mt-10 rounded-lg bg-chrome px-5 py-6 text-center shadow-[inset_0_0_0_1px_var(--rule)]">
            <p className="text-[14px] text-ink-2">This chapter has no text at the {level} level.</p>
            <Link to={`/chapters/${chapter.slug}`} className="btn btn-secondary mt-3">
              Read the chapter
            </Link>
          </div>
        ) : (
          <>
            <div className="mt-10 flex flex-wrap items-baseline gap-x-3 gap-y-1 border-t border-rule-strong pt-3">
              <span className="text-[13px] font-semibold text-ink">
                {whole
                  ? `The whole chapter, at the ${level} level`
                  : `${lesson.sections!.length} of ${total} sections, at the ${level} level`}
              </span>
              {!whole && (
                <Link
                  to={`/chapters/${chapter.slug}`}
                  className="text-[13px] text-accent underline decoration-1 underline-offset-[3px]"
                >
                  Show the whole chapter
                </Link>
              )}
            </div>

            {whole && chapter.opening && (
              <div className="mt-8">
                <Markdown variant="opening">{chapter.opening}</Markdown>
              </div>
            )}

            {text.trim() ? (
              <div className="mt-8">
                <Markdown>{text}</Markdown>
              </div>
            ) : (
              <p className="mt-8 text-[14px] text-ink-3">This lesson doesn't set any reading. The problems are below.</p>
            )}

            {whole && <CheckYourself questions={body.questions} />}
          </>
        )}

        <Problems problems={problems} />

        <section className="mt-12 flex flex-col gap-4 rounded-xl border border-rule-strong bg-raise p-5 sm:flex-row sm:items-center sm:gap-6">
          <div className="min-w-0 flex-1">
            <p className={`text-[12.5px] font-semibold ${lesson.done ? "text-good" : "text-ink-3"}`}>
              {lesson.done ? "Done" : "Finished the lesson?"}
            </p>
            <p className="mt-1 text-[14px] leading-snug text-ink-3">
              {lesson.done
                ? "Your teacher can see you've finished it."
                : "Mark it as done, and your teacher sees it on their progress grid."}
            </p>
          </div>
          <div className="self-start sm:self-center">{doneButton}</div>
        </section>
      </div>
    </article>
  );
}
