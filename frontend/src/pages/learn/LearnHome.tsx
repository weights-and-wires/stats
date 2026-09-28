import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";

import {
  Empty,
  ErrorLine,
  Failure,
  Loading,
  Page,
  RequireRole,
  Tick,
  TierTag,
  formatDate,
  plural,
  today,
  useLoad,
} from "../../components/teach/kit";
import { ApiError, api, type ClassSummary, type StudentLesson } from "../../lib/api";

/**
 * A student's home: the lessons their classes have planned for them, soonest
 * first, and the box for joining another class.
 */
export default function LearnHome() {
  return (
    <RequireRole role="student">
      <Home />
    </RequireRole>
  );
}

function Home() {
  const lessons = useLoad(() => api.myLessons(), []);
  const classes = useLoad(() => api.classes(), []);

  function onJoined() {
    lessons.reload();
    classes.reload();
  }

  const error = lessons.error ?? classes.error;
  if (error && (!lessons.data || !classes.data)) {
    return (
      <Failure
        error={error}
        onRetry={() => {
          lessons.reload();
          classes.reload();
        }}
      />
    );
  }

  return (
    <Page>
      <header>
        <h1 className="font-serif text-[2rem] font-semibold leading-tight tracking-[-0.015em] text-ink">My lessons</h1>
        <p className="mt-1.5 text-[14.5px] leading-snug text-ink-3">
          What your teachers have planned for you, at the level they chose for you.
        </p>
      </header>

      <JoinClass onJoined={onJoined} />

      {!lessons.data || !classes.data ? (
        <Loading label="Loading your lessons…" />
      ) : (
        <Lessons
          lessons={lessons.data}
          classes={classes.data}
          onChange={(next) => lessons.setData((list) => list.map((entry) => (entry.id === next.id ? next : entry)))}
        />
      )}
    </Page>
  );
}

function JoinClass({ onJoined }: { onJoined: () => void }) {
  const [code, setCode] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [joined, setJoined] = useState<string | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    const value = code.trim().toUpperCase();
    if (!value) return;
    setBusy(true);
    setError(null);
    setJoined(null);
    try {
      const cls = await api.joinClass(value);
      setJoined(cls.name);
      setCode("");
      onJoined();
    } catch (caught) {
      // A wrong code is the usual failure, and the generic "isn't here"
      // wording reads oddly for it.
      setError(caught instanceof ApiError && caught.status === 404 ? new Error("No class has that code. Check it with your teacher.") : caught);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="mt-6 rounded-xl border border-rule bg-raise p-4 sm:p-5">
      <label htmlFor="join-code" className="text-[13.5px] font-semibold text-ink">
        Join a class
      </label>
      <p className="mt-0.5 text-[13px] leading-snug text-ink-3">Enter the six-character code your teacher gave you.</p>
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
          className="field max-w-48 py-1.5! font-mono tracking-[0.18em]"
        />
        <button type="submit" className="btn btn-primary" disabled={busy || !code.trim()}>
          {busy ? "Joining…" : "Join"}
        </button>
      </div>
      <div className="mt-2" aria-live="polite">
        {joined && <p className="text-[13px] text-good">You've joined {joined}.</p>}
        {error ? <ErrorLine error={error} /> : null}
      </div>
    </form>
  );
}

function Lessons({
  lessons,
  classes,
  onChange,
}: {
  lessons: StudentLesson[];
  classes: ClassSummary[];
  onChange: (lesson: StudentLesson) => void;
}) {
  if (classes.length === 0) {
    return (
      <div className="mt-8">
        <Empty title="You haven't joined a class yet">
          Ask your teacher for the class's join code and enter it above. You can read the whole book in the meantime.
        </Empty>
      </div>
    );
  }

  const now = today();
  // Coming up: dated today or later and not done yet, soonest first. The rest
  // keeps the order the teacher planned.
  const upcoming = lessons
    .filter((lesson) => lesson.scheduled_on && lesson.scheduled_on >= now && !lesson.done)
    .sort((a, b) => (a.scheduled_on! < b.scheduled_on! ? -1 : a.scheduled_on! > b.scheduled_on! ? 1 : 0));
  const rest = lessons.filter((lesson) => !upcoming.includes(lesson));
  const done = lessons.filter((lesson) => lesson.done).length;

  return (
    <div className="mt-8">
      {lessons.length === 0 ? (
        <Empty title="No lessons yet">Your teacher hasn't planned any lessons for you yet.</Empty>
      ) : (
        <>
          <p className="text-[13px] text-ink-3">
            {done} of {plural(lessons.length, "lesson")} done
          </p>
          <div className="mt-2 h-1 max-w-md overflow-hidden rounded-full bg-rule">
            <div
              className="h-full rounded-full bg-good transition-[width] duration-500"
              style={{ width: `${lessons.length ? (done / lessons.length) * 100 : 0}%` }}
            />
          </div>

          {upcoming.length > 0 && (
            <LessonGroup title="Coming up" lessons={upcoming} onChange={onChange} showClass={classes.length > 1} />
          )}
          {rest.length > 0 && (
            <LessonGroup
              title={upcoming.length > 0 ? "Everything else" : "Lessons"}
              lessons={rest}
              onChange={onChange}
              showClass={classes.length > 1}
            />
          )}
        </>
      )}

      <section className="mt-12" aria-labelledby="my-classes">
        <h2 id="my-classes" className="border-b border-rule-strong pb-2 font-serif text-[1.2rem] font-semibold text-ink">
          Your classes
        </h2>
        <ul>
          {classes.map((cls) => (
            <li key={cls.id} className="flex items-baseline gap-3 border-b border-rule py-3">
              <span className="min-w-0 flex-1">
                <span className="block text-[14.5px] font-medium text-ink">{cls.name}</span>
                <span className="block text-[12.5px] text-ink-3">
                  {cls.teacher?.name}
                  {cls.description ? ` · ${cls.description}` : ""}
                </span>
              </span>
              {cls.next_lesson?.scheduled_on && (
                <span className="shrink-0 text-[12.5px] text-ink-3">Next {formatDate(cls.next_lesson.scheduled_on)}</span>
              )}
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}

function LessonGroup({
  title,
  lessons,
  onChange,
  showClass,
}: {
  title: string;
  lessons: StudentLesson[];
  onChange: (lesson: StudentLesson) => void;
  showClass: boolean;
}) {
  return (
    <section className="mt-8" aria-label={title}>
      <h2 className="border-b border-rule-strong pb-2 font-serif text-[1.2rem] font-semibold text-ink">{title}</h2>
      <ol>
        {lessons.map((lesson) => (
          <LessonItem key={lesson.id} lesson={lesson} onChange={onChange} showClass={showClass} />
        ))}
      </ol>
    </section>
  );
}

function LessonItem({
  lesson,
  onChange,
  showClass,
}: {
  lesson: StudentLesson;
  onChange: (lesson: StudentLesson) => void;
  showClass: boolean;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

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

  return (
    <li className="border-b border-rule py-3.5">
      <div className="flex items-start gap-3">
        <button
          type="button"
          role="checkbox"
          aria-checked={lesson.done}
          aria-label={`Done: ${lesson.title}`}
          onClick={toggle}
          disabled={busy}
          className={`mt-0.5 flex size-6 shrink-0 items-center justify-center rounded-full transition-colors lg:size-5 ${
            lesson.done
              ? "bg-good text-[var(--canvas)]"
              : "text-transparent shadow-[inset_0_0_0_1.3px_var(--rule-strong)] hover:text-ink-4 hover:shadow-[inset_0_0_0_1.3px_var(--ink-4)]"
          }`}
        >
          <Tick />
        </button>
        <div className="min-w-0 flex-1">
          <Link
            to={`/learn/lessons/${lesson.id}`}
            className={`block text-[15px] font-medium leading-snug hover:text-accent ${lesson.done ? "text-ink-3" : "text-ink"}`}
          >
            {lesson.title}
          </Link>
          <p className="mt-0.5 flex flex-wrap items-center gap-x-2 gap-y-0.5 text-[12.5px] text-ink-3">
            <TierTag tier={lesson.tier} />
            {showClass && <span>{lesson.class_name}</span>}
            {lesson.scheduled_on && <span>{formatDate(lesson.scheduled_on)}</span>}
            {lesson.duration_minutes ? <span>{lesson.duration_minutes} min</span> : null}
          </p>
          {lesson.note && (
            <p className="mt-1.5 border-l-2 border-[color-mix(in_oklab,var(--accent)_45%,transparent)] pl-2.5 text-[13px] leading-snug text-ink-2">
              {lesson.note}
            </p>
          )}
          {error ? <ErrorLine error={error} /> : null}
        </div>
      </div>
    </li>
  );
}
