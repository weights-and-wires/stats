import { useMemo } from "react";
import { Link } from "react-router-dom";

import { Flash, JoinBox, LessonRow, SlidesIcon, groupLessons, slidesUrl } from "../../components/learn/kit";
import { TIER_LABEL, TierDot } from "../../components/TierSwitch";
import { ProgressBar, TierTag, formatDate, plural, useLoad } from "../../components/teach/kit";
import { api, type StudentDashboard as Data, type StudentLesson } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import { loadRead, loadTier } from "../../lib/progress";

/**
 * A student's command centre: the lesson to pick up next, how they're doing,
 * a box for joining with a code, every lesson grouped by where they are with
 * it, and a way back into the book at their own level.
 */
export default function StudentDashboard({ data, reload }: { data: Data; reload: () => void }) {
  const { user } = useAuth();
  const groups = useMemo(() => groupLessons(data.lessons), [data.lessons]);
  const first = (user?.name || user?.username || "").trim().split(/\s+/)[0];

  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className="mx-auto max-w-3xl px-4 pb-16 pt-7 sm:px-8 lg:pt-10">
        <Flash />
        <header>
          <h1 className="font-serif text-[2rem] font-semibold leading-tight tracking-[-0.015em] text-ink">
            {first ? `Hi, ${first}` : "Your dashboard"}
          </h1>
          <p className="mt-1.5 text-[14.5px] leading-snug text-ink-3">
            {data.lessons.length > 0
              ? "Pick up where you left off, or join another lesson with a code."
              : "Join a lesson or a class with the code your teacher gave you."}
          </p>
        </header>

        {data.continue ? (
          <ContinueCard lesson={data.continue} />
        ) : data.lessons.length === 0 ? (
          <div className="mt-6 rounded-xl bg-chrome px-5 py-6 shadow-[inset_0_0_0_1px_var(--rule)]">
            <p className="text-[15px] font-semibold text-ink">You don't have any lessons yet</p>
            <p className="mt-1 text-[14px] leading-snug text-ink-3">
              Enter the code from your teacher in the next box, or open the link they shared with you. The whole book is
              open to you in the meantime.
            </p>
            <Link to="/" className="btn btn-secondary mt-4">
              Read the book
            </Link>
          </div>
        ) : (
          <div className="mt-6 rounded-xl bg-chrome px-5 py-5 shadow-[inset_0_0_0_1px_var(--rule)]">
            <p className="text-[15px] font-semibold text-ink">You're all caught up</p>
            <p className="mt-1 text-[14px] leading-snug text-ink-3">
              Every lesson you have is done. New ones appear here when your teacher sets them.
            </p>
          </div>
        )}

        <Stats stats={data.stats} />

        <JoinBox className="mt-6" onJoined={reload} />

        <section id="lessons" aria-labelledby="my-lessons" className="mt-10 scroll-mt-4">
          <div className="flex items-baseline gap-3 border-b border-rule-strong pb-2">
            <h2 id="my-lessons" className="min-w-0 flex-1 font-serif text-[1.3rem] font-semibold text-ink">
              My lessons
            </h2>
            {data.lessons.length > 0 && (
              <Link to="/learn" className="text-[13px] text-accent underline decoration-1 underline-offset-[3px]">
                Filter and search
              </Link>
            )}
          </div>
          {data.lessons.length === 0 ? (
            <p className="py-4 text-[14px] text-ink-3">Lessons you join, or that your teacher sets your class, show up here.</p>
          ) : (
            <>
              <Group title="Up next" lessons={groups.upNext} />
              <Group title="In progress" lessons={groups.inProgress} />
              <Group title="Done" lessons={groups.done} />
            </>
          )}
        </section>

        {data.classes.length > 0 && (
          <section aria-labelledby="my-classes" className="mt-10">
            <h2 id="my-classes" className="border-b border-rule-strong pb-2 font-serif text-[1.3rem] font-semibold text-ink">
              My classes
            </h2>
            <ul>
              {data.classes.map((cls) => (
                <li key={cls.id} className="flex items-baseline gap-3 border-b border-rule py-3">
                  <span className="min-w-0 flex-1 text-[14.5px] font-medium text-ink">{cls.name}</span>
                  <span className="shrink-0 text-[12.5px] text-ink-3">{cls.teacher_name}</span>
                </li>
              ))}
            </ul>
          </section>
        )}

        <BookCard />
      </div>
    </div>
  );
}

/** The one lesson to pick up next, big enough to find on a phone without looking. */
function ContinueCard({ lesson }: { lesson: StudentLesson }) {
  const progress = lesson.progress;
  const started = progress && progress.state !== "not_started";
  const read = progress?.sections_done.length ?? 0;
  const worked = progress ? Object.values(progress.problems).filter((status) => status !== "stuck").length : 0;

  return (
    <section
      aria-labelledby="continue-title"
      className="mt-6 rounded-xl border border-rule-strong bg-raise p-5 shadow-[var(--shadow)] sm:p-6"
      data-tier={lesson.tier}
    >
      <p className="flex flex-wrap items-center gap-x-2 gap-y-1 text-[12.5px] font-medium text-ink-3">
        <span className="text-tier">{started ? "Continue" : "Up next"}</span>
        <span className="text-ink-4">·</span>
        <TierTag tier={lesson.tier} />
        {lesson.scheduled_on && (
          <>
            <span className="text-ink-4">·</span>
            <span>Due {formatDate(lesson.scheduled_on)}</span>
          </>
        )}
      </p>
      <h2 id="continue-title" className="mt-1.5 font-serif text-[1.45rem] font-semibold leading-snug text-ink text-balance">
        <Link to={`/learn/lessons/${lesson.id}`} className="hover:text-accent">
          {lesson.title}
        </Link>
      </h2>
      <p className="mt-0.5 text-[13.5px] text-ink-3">
        {[lesson.title !== lesson.chapter_title ? lesson.chapter_title : "", lesson.teacher_name, lesson.class_name ?? ""]
          .filter(Boolean)
          .join(" · ")}
      </p>
      {progress && (
        <div className="mt-4">
          <ProgressBar percent={progress.percent} state={progress.state} />
          <p className="mt-1.5 text-[12.5px] text-ink-3">
            {progress.sections_total > 0 && `${read} of ${plural(progress.sections_total, "section")} read`}
            {progress.sections_total > 0 && progress.problems_total > 0 && " · "}
            {progress.problems_total > 0 && `${worked} of ${plural(progress.problems_total, "problem")} worked`}
            {progress.needs_help && <span className="font-medium text-bad"> · You asked for help</span>}
          </p>
        </div>
      )}
      <div className="mt-5 grid grid-cols-2 gap-2 sm:flex">
        <Link to={`/learn/lessons/${lesson.id}`} className="btn btn-primary">
          {started ? "Continue lesson" : "Open lesson"}
        </Link>
        <Link to={slidesUrl(lesson)} className="btn btn-secondary">
          <SlidesIcon />
          Slides
        </Link>
      </div>
    </section>
  );
}

function Stats({ stats }: { stats: Data["stats"] }) {
  const upNext = Math.max(0, stats.assigned - stats.in_progress - stats.completed);
  const tiles = [
    { label: "Assigned", value: String(stats.assigned) },
    { label: "In progress", value: String(stats.in_progress) },
    { label: "Done", value: String(stats.completed) },
    { label: "Average", value: `${Math.round(stats.average_percent)}%` },
  ];
  return (
    <section aria-label="Your progress" className="mt-6">
      <dl className="grid grid-cols-2 gap-2 sm:grid-cols-4">
        {tiles.map((tile) => (
          <div key={tile.label} className="rounded-lg bg-chrome px-4 py-3 shadow-[inset_0_0_0_1px_var(--rule)]">
            <dt className="text-[12px] font-medium text-ink-3">{tile.label}</dt>
            <dd className="mt-0.5 font-serif text-[1.5rem] font-semibold tabular-nums leading-tight text-ink">{tile.value}</dd>
          </div>
        ))}
      </dl>
      {stats.assigned > 0 && (
        <p className="sr-only">
          {upNext} not started, {stats.in_progress} in progress, and {stats.completed} done.
        </p>
      )}
    </section>
  );
}

/** One group of lessons. An empty group is left out, so the list stays short. */
function Group({ title, lessons }: { title: string; lessons: StudentLesson[] }) {
  if (lessons.length === 0) return null;
  return (
    <div className="mt-6">
      <h3 className="flex items-baseline gap-2 text-[13px] font-semibold text-ink-2">
        {title}
        <span className="font-normal tabular-nums text-ink-4">{lessons.length}</span>
      </h3>
      <ol>
        {lessons.map((lesson) => (
          <LessonRow key={lesson.id} lesson={lesson} />
        ))}
      </ol>
    </div>
  );
}

/**
 * The way back into the book. The reader's own place lives in this browser,
 * not on the server, so the next unread chapter comes from local storage.
 */
function BookCard() {
  const chapters = useLoad(() => api.chapters(), []);
  const tier = loadTier();
  const next = useMemo(() => {
    const read = loadRead();
    const all = (chapters.data?.parts ?? []).flatMap((part) => part.chapters);
    const found = all.find((chapter) => !read[chapter.slug] && chapter.available.includes(tier));
    return found ? { chapter: found, number: all.indexOf(found) + 1, started: Object.keys(read).length > 0 } : null;
  }, [chapters.data, tier]);

  return (
    <section aria-labelledby="the-book" className="mt-10 rounded-xl border border-rule bg-raise p-5">
      <h2 id="the-book" className="text-[14px] font-semibold text-ink">
        The book
      </h2>
      {next ? (
        <p className="mt-1 text-[14px] leading-snug text-ink-3">
          {next.started ? "Carry on reading with" : "Start reading with"} chapter {next.number},{" "}
          <span className="text-ink-2">{next.chapter.title}</span>, at the{" "}
          <span className="inline-flex items-center gap-1 align-baseline">
            <TierDot tier={tier} />
            {TIER_LABEL[tier].toLowerCase()}
          </span>{" "}
          level.
        </p>
      ) : (
        <p className="mt-1 text-[14px] leading-snug text-ink-3">Every chapter is open to read at four levels.</p>
      )}
      <div className="mt-4 flex flex-wrap gap-2">
        {next && (
          <Link to={`/chapters/${next.chapter.slug}`} className="btn btn-primary">
            {next.started ? "Continue reading" : "Start reading"}
          </Link>
        )}
        <Link to="/" className="btn btn-secondary">
          Contents
        </Link>
        <Link to="/slides" className="btn btn-ghost">
          <SlidesIcon />
          All slides
        </Link>
      </div>
    </section>
  );
}
