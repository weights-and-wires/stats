import { useMemo, type ReactNode } from "react";
import { Link } from "react-router-dom";

import {
  Flash,
  JoinBox,
  LessonRow,
  SlidesIcon,
  groupLessons,
  homeworkDue,
  homeworkOverdue,
  lessonDay,
  slidesUrl,
} from "../../components/learn/kit";
import { TIER_LABEL, TierDot } from "../../components/TierSwitch";
import { ProgressBar, TierTag, plural } from "../../components/teach/kit";
import { atLevel, type DueItem, type Part, type StudentDashboard as Data, type StudentLesson, type Tier } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import type { ReadMap } from "../../lib/progress";
import { LectureTile } from "../home/Landing";
import { readLine, sectionCounts } from "../../lib/lessons";

/**
 * A student's home page: the lesson to pick up next, what's due, their
 * course, their practice, the lectures of their lessons, a box for joining
 * with a code, and every lesson grouped by where they are with it.
 */
export default function StudentDashboard({
  data,
  reload,
  parts,
  read,
  tier,
}: {
  data: Data;
  reload: () => void;
  parts: Part[];
  read: ReadMap;
  tier: Tier;
}) {
  const { user } = useAuth();
  const groups = useMemo(() => groupLessons(data.lessons), [data.lessons]);
  const first = (user?.name || user?.username || "").trim().split(/\s+/)[0];
  const has = data.lessons.length > 0;

  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className="mx-auto max-w-5xl px-4 pb-16 pt-7 sm:px-8 lg:pt-10">
        <Flash />
        <header className="flex flex-wrap items-end gap-x-6 gap-y-3">
          <div className="min-w-0 flex-[1_1_18rem]">
            <h1 className="font-serif text-[2rem] font-semibold leading-tight tracking-[-0.015em] text-ink">
              {first ? `Hi, ${first}` : "Your dashboard"}
            </h1>
            <p className="mt-1.5 text-[14.5px] leading-snug text-ink-3">
              {has
                ? "Pick up where you left off, see what's due, or read on in the book."
                : "Join a lesson or a class with the code your teacher gave you."}
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            {has && (
              <Link to="/course" className="btn btn-primary">
                My course
              </Link>
            )}
            <Link to="/book" className="btn btn-secondary">
              Open the book
            </Link>
          </div>
        </header>

        {has && <Stats stats={data.stats} />}

        <div className="mt-7 grid gap-x-8 gap-y-8 lg:grid-cols-[minmax(0,1.45fr)_minmax(0,1fr)]">
          <div className="min-w-0 space-y-9">
            {data.continue ? (
              <ContinueCard lesson={data.continue} />
            ) : has ? (
              <div className="rounded-xl bg-chrome px-5 py-5 shadow-[inset_0_0_0_1px_var(--rule)]">
                <p className="text-[15px] font-semibold text-ink">You're all caught up</p>
                <p className="mt-1 text-[14px] leading-snug text-ink-3">
                  Every lesson you have is done. New ones appear here when your teacher sets them.
                </p>
              </div>
            ) : (
              <div className="rounded-xl bg-chrome px-5 py-6 shadow-[inset_0_0_0_1px_var(--rule)]">
                <p className="text-[15px] font-semibold text-ink">You don't have any lessons yet</p>
                <p className="mt-1 text-[14px] leading-snug text-ink-3">
                  Enter the code from your teacher, or open the link they shared with you. The whole book is open to you
                  in the meantime.
                </p>
                <JoinBox className="mt-4" onJoined={reload} />
              </div>
            )}

            {data.due.length > 0 && <Due items={data.due} />}

            <section id="lessons" aria-labelledby="my-lessons" className="scroll-mt-4">
              <Heading
                id="my-lessons"
                title="My lessons"
                action={
                  has ? (
                    <Link to="/learn" className="text-[13px] text-ink-3 hover:text-ink">
                      Filter and search
                    </Link>
                  ) : null
                }
              />
              {!has ? (
                <p className="py-3 text-[14px] text-ink-3">Lessons you join, or that your teacher sets your class, show up here.</p>
              ) : (
                <>
                  <Group title="Up next" lessons={groups.upNext} />
                  <Group title="In progress" lessons={groups.inProgress} />
                  <Group title="Done" lessons={groups.done} />
                </>
              )}
            </section>
          </div>

          <aside className="min-w-0 space-y-4">
            {has && <CourseCard data={data} />}
            {data.practice.required > 0 && <PracticeCard practice={data.practice} />}
            {data.problems && data.problems.touched > 0 && <ProblemsCard tally={data.problems} />}
            <BookCard parts={parts} read={read} tier={studentTier(data, tier)} />
            {has && <JoinBox onJoined={reload} />}
            {data.classes.length > 0 && (
              <section aria-labelledby="my-classes" className="rounded-xl border border-rule bg-raise p-4 sm:p-5">
                <h2 id="my-classes" className="text-[14px] font-semibold text-ink">
                  My classes
                </h2>
                <ul className="mt-2">
                  {data.classes.map((cls) => (
                    <li key={cls.id} className="flex items-baseline gap-3 border-t border-rule py-2.5 first:border-t-0">
                      <span className="min-w-0 flex-1 text-[14px] font-medium text-ink">{cls.name}</span>
                      <span className="shrink-0 text-[12.5px] text-ink-3">{cls.teacher_name}</span>
                    </li>
                  ))}
                </ul>
              </section>
            )}
          </aside>
        </div>

        {data.lectures.length > 0 && (
          <section aria-labelledby="my-lectures" className="mt-12">
            <Heading
              id="my-lectures"
              title="Lectures for your lessons"
              action={
                <Link to="/lectures" className="text-[13px] text-ink-3 hover:text-ink">
                  All lectures
                </Link>
              }
            />
            <ul className="mt-1 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {data.lectures.map((lecture) => (
                <li key={`${lecture.slug}-${lecture.tier}`}>
                  <LectureTile lecture={lecture} note={lecture.lesson_title !== lecture.chapter_title ? lecture.lesson_title : undefined} />
                </li>
              ))}
            </ul>
          </section>
        )}
      </div>
    </div>
  );
}

function Heading({ id, title, action }: { id: string; title: string; action?: ReactNode }) {
  return (
    <div className="flex items-baseline gap-3 border-b border-rule-strong pb-2">
      <h2 id={id} className="min-w-0 flex-1 font-serif text-[1.3rem] font-semibold text-ink">
        {title}
      </h2>
      {action}
    </div>
  );
}

/** The one lesson to pick up next, big enough to find on a phone without looking. */
function ContinueCard({ lesson }: { lesson: StudentLesson }) {
  const progress = lesson.progress;
  const started = progress && progress.state !== "not_started";
  const worked = progress ? Object.values(progress.problems).filter((status) => status !== "stuck").length : 0;
  const inCourse = `/course/${lesson.chapter_slug}?lesson=${lesson.id}`;

  return (
    <section
      aria-labelledby="continue-title"
      className="rounded-xl border border-rule-strong bg-raise p-5 shadow-[var(--shadow)] sm:p-6"
      data-tier={lesson.tier}
    >
      <p className="flex flex-wrap items-center gap-x-2 gap-y-1 text-[12.5px] font-medium text-ink-3">
        <span className="text-tier">{started ? "Continue where you left off" : "Up next"}</span>
        <span className="text-ink-4">·</span>
        <TierTag tier={lesson.tier} />
        {lesson.scheduled_on && (
          <>
            <span className="text-ink-4">·</span>
            <span>{lessonDay(lesson)}</span>
          </>
        )}
        {lesson.due_on && (
          <>
            <span className="text-ink-4">·</span>
            <span className={homeworkOverdue(lesson, lesson.done) ? "text-warn" : ""}>{homeworkDue(lesson, lesson.done)}</span>
          </>
        )}
      </p>
      <h2 id="continue-title" className="mt-1.5 font-serif text-[1.5rem] font-semibold leading-snug text-ink text-balance">
        <Link to={inCourse} className="hover:text-accent">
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
            {progress.sections_total > 0 && readLine(sectionCounts(lesson.sections, progress.sections_total, progress.sections_done))}
            {progress.sections_total > 0 && progress.problems_total > 0 && " · "}
            {progress.problems_total > 0 && `${worked} of ${plural(progress.problems_total, "problem")} worked`}
            {progress.needs_help && <span className="font-medium text-bad"> · You asked for help</span>}
          </p>
        </div>
      )}
      <div className="mt-5 grid grid-cols-2 gap-2 sm:flex">
        <Link to={inCourse} className="btn btn-primary">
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

/** Lesson dates and homework due dates, soonest first. */
function Due({ items }: { items: DueItem[] }) {
  const shown = items.slice(0, 6);
  return (
    <section aria-labelledby="due-title">
      <Heading id="due-title" title="Due soon" />
      <ul>
        {shown.map((item) => (
          <li key={`${item.kind}-${item.lesson_id}`} className="border-b border-rule">
            <Link
              to={`/course/${item.chapter_slug}?lesson=${item.lesson_id}`}
              className="group -mx-2 flex items-center gap-3 rounded-md px-2 py-3 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_4%,transparent)]"
            >
              <DateBadge on={item.on} overdue={item.overdue} />
              <span className="min-w-0 flex-1">
                <span className="block truncate text-[14.5px] font-medium text-ink group-hover:text-accent">{item.title}</span>
                <span className="mt-0.5 flex flex-wrap items-center gap-x-2 text-[12.5px] text-ink-3">
                  <span className={item.kind === "homework" ? "font-medium text-ink-2" : ""}>
                    {item.kind === "homework" ? "Homework" : "Lesson"}
                  </span>
                  <span className="inline-flex items-center gap-1">
                    <TierDot tier={item.tier} />
                    {TIER_LABEL[item.tier]}
                  </span>
                  {item.class_name && <span className="truncate">{item.class_name}</span>}
                </span>
              </span>
              <span className={`shrink-0 text-[12.5px] tabular-nums ${item.overdue ? "font-medium text-warn" : "text-ink-3"}`}>
                {item.overdue ? "Overdue" : `${item.percent}%`}
              </span>
            </Link>
          </li>
        ))}
      </ul>
      {items.length > shown.length && (
        <Link to="/learn" className="mt-2 inline-block text-[13px] text-accent">
          {plural(items.length - shown.length, "more date")}
        </Link>
      )}
    </section>
  );
}

function DateBadge({ on, overdue }: { on: string; overdue: boolean }) {
  const date = new Date(`${on}T00:00:00`);
  const month = date.toLocaleDateString(undefined, { month: "short" });
  return (
    <span
      className={`flex w-11 shrink-0 flex-col items-center rounded-md py-1 leading-none shadow-[inset_0_0_0_1px_var(--rule-strong)] ${
        overdue ? "bg-[color-mix(in_oklab,var(--warn)_9%,transparent)] text-warn" : "bg-chrome text-ink-2"
      }`}
      aria-hidden
    >
      <span className="text-[10.5px] font-semibold uppercase tracking-wide">{month}</span>
      <span className="mt-0.5 font-serif text-[1.15rem] font-semibold tabular-nums">{date.getDate()}</span>
    </span>
  );
}

function Stats({ stats }: { stats: Data["stats"] }) {
  const tiles = [
    { label: "Assigned", value: String(stats.assigned) },
    { label: "In progress", value: String(stats.in_progress) },
    { label: "Done", value: String(stats.completed) },
    { label: "Average", value: `${Math.round(stats.average_percent)}%` },
  ];
  return (
    <section aria-label="Your progress" className="mt-6">
      <dl className="grid grid-cols-2 gap-px overflow-hidden rounded-lg bg-rule shadow-[inset_0_0_0_1px_var(--rule)] sm:grid-cols-4">
        {tiles.map((tile) => (
          <div key={tile.label} className="bg-raise px-4 py-3">
            <dt className="text-[12px] font-medium text-ink-3">{tile.label}</dt>
            <dd className="mt-0.5 font-serif text-[1.5rem] font-semibold tabular-nums leading-tight text-ink">{tile.value}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

/** The way into My course, with how much of it is done. */
function CourseCard({ data }: { data: Data }) {
  const done = data.stats.completed;
  const total = data.course.lessons;
  return (
    <Link
      to="/course"
      className="group block rounded-xl border border-[color-mix(in_oklab,var(--accent)_35%,var(--rule))] bg-[color-mix(in_oklab,var(--accent)_6%,var(--raise))] p-4 transition-shadow hover:shadow-[var(--shadow)] sm:p-5"
    >
      <p className="text-[12px] font-semibold uppercase tracking-[0.14em] text-accent">My course</p>
      <p className="mt-1 font-serif text-[1.2rem] font-semibold leading-snug text-ink">
        {plural(data.course.chapters, "chapter")} shared with you
      </p>
      <p className="mt-0.5 text-[13px] text-ink-3">
        {done} of {plural(total, "lesson")} done
        {data.classes.length > 0 ? ` · ${plural(data.classes.length, "class", "classes")}` : ""}
      </p>
      <ProgressBar
        percent={data.stats.average_percent}
        state={done === total && total > 0 ? "completed" : data.stats.average_percent > 0 ? "in_progress" : "not_started"}
        className="mt-3"
      />
      <span className="mt-3 inline-flex items-center gap-1 text-[13px] font-medium text-accent">
        Read your course
        <span aria-hidden className="transition-transform group-hover:translate-x-0.5">
          →
        </span>
      </span>
    </Link>
  );
}

function PracticeCard({ practice }: { practice: Data["practice"] }) {
  const percent = practice.required ? Math.round((100 * practice.done) / practice.required) : 0;
  return (
    <section aria-labelledby="practice-title" className="rounded-xl border border-rule bg-raise p-4 sm:p-5">
      <h2 id="practice-title" className="text-[14px] font-semibold text-ink">
        Practice
      </h2>
      <p className="mt-1 flex items-baseline gap-1.5">
        <span className="font-serif text-[1.6rem] font-semibold tabular-nums leading-none text-ink">{practice.done}</span>
        <span className="text-[13px] text-ink-3">of {practice.required} practice problems your lessons ask for</span>
      </p>
      <ProgressBar percent={percent} state={percent >= 100 ? "completed" : percent > 0 ? "in_progress" : "not_started"} className="mt-3" />
      {practice.beyond > 0 && (
        <p className="mt-2 text-[12.5px] text-good">
          And {plural(practice.beyond, "more")} beyond that, with Solve more.
        </p>
      )}
    </section>
  );
}

/** Every problem the student has touched in the book: how many they solved, and how many solutions they looked at. */
function ProblemsCard({ tally }: { tally: NonNullable<Data["problems"]> }) {
  return (
    <section aria-labelledby="problems-title" className="rounded-xl border border-rule bg-raise p-4 sm:p-5">
      <h2 id="problems-title" className="text-[14px] font-semibold text-ink">
        Problems
      </h2>
      <dl className="mt-2 grid grid-cols-3 gap-2">
        {[
          { label: "Solved", value: tally.solved, tone: "text-ink" },
          { label: "First try", value: tally.first_try, tone: "text-good" },
          { label: "Solutions viewed", value: tally.solutions, tone: tally.solutions > 0 ? "text-bad" : "text-ink" },
        ].map((tile) => (
          <div key={tile.label}>
            <dt className="text-[12px] text-ink-3">{tile.label}</dt>
            <dd className={`font-serif text-[1.4rem] font-semibold tabular-nums leading-tight ${tile.tone}`}>{tile.value}</dd>
          </div>
        ))}
      </dl>
      <p className="mt-2 text-[12.5px] leading-snug text-ink-3">
        Try each problem yourself first: the hint opens after one wrong answer, the answer after two, and the solution
        last.
      </p>
    </section>
  );
}

/**
 * The level a student reads at: the level of the lesson they'd continue,
 * which is their own tailored level when the teacher set one, else the level
 * most of their lessons use. A student with no lessons reads at the level
 * last chosen in the book.
 */
function studentTier(data: Data, fallback: Tier): Tier {
  if (data.continue) return data.continue.tier;
  const counts = new Map<Tier, number>();
  for (const lesson of data.lessons) counts.set(lesson.tier, (counts.get(lesson.tier) ?? 0) + 1);
  let best: Tier | null = null;
  for (const [tier, count] of counts) if (best === null || count > (counts.get(best) ?? 0)) best = tier;
  return best ?? fallback;
}

/**
 * The way back into the book. The reader's own place lives in this browser,
 * not on the server, so the next unread chapter comes from local storage.
 */
function BookCard({ parts, read, tier }: { parts: Part[]; read: ReadMap; tier: Tier }) {
  const next = useMemo(() => {
    const all = parts.flatMap((part) => part.chapters);
    // The number counts the chapters at this level, as the chapter page does.
    const shelf = all.filter((chapter) => atLevel(chapter, tier));
    const found = shelf.find((chapter) => !read[chapter.slug]);
    return found ? { chapter: found, number: shelf.indexOf(found) + 1, started: Object.keys(read).length > 0 } : null;
  }, [parts, read, tier]);

  return (
    <section aria-labelledby="the-book" className="rounded-xl border border-rule bg-raise p-4 sm:p-5">
      <h2 id="the-book" className="text-[14px] font-semibold text-ink">
        {next?.started ? "Continue reading" : "The book"}
      </h2>
      {next ? (
        <p className="mt-1 text-[13.5px] leading-snug text-ink-3">
          Chapter {next.number}, <span className="text-ink-2">{next.chapter.title}</span>, at the{" "}
          <span className="inline-flex items-center gap-1 align-baseline">
            <TierDot tier={tier} />
            {TIER_LABEL[tier].toLowerCase()}
          </span>{" "}
          level.
        </p>
      ) : (
        <p className="mt-1 text-[13.5px] leading-snug text-ink-3">Every chapter is open to read, most of them at four levels.</p>
      )}
      <div className="mt-3 flex flex-wrap gap-2">
        {next && (
          <Link to={`/book/${next.chapter.slug}?tier=${tier}`} className="btn btn-secondary">
            {next.started ? "Continue reading" : "Start reading"}
          </Link>
        )}
        <Link to="/lectures" className="btn btn-ghost">
          <SlidesIcon />
          Lectures
        </Link>
      </div>
    </section>
  );
}

/** One group of lessons. An empty group is left out, so the list stays short. */
function Group({ title, lessons }: { title: string; lessons: StudentLesson[] }) {
  if (lessons.length === 0) return null;
  return (
    <div className="mt-5">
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
