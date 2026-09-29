import { useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";

import { Flash, JoinBox, LessonRow, groupLessons } from "../../components/learn/kit";
import { Empty, Failure, Loading, Page, ProgressBar, RequireRole, plural, useLoad } from "../../components/teach/kit";
import { api, type StudentLesson } from "../../lib/api";

type Filter = "all" | "todo" | "in_progress" | "help" | "done";

const FILTERS: { id: Filter; label: string }[] = [
  { id: "all", label: "All" },
  { id: "todo", label: "Not started" },
  { id: "in_progress", label: "In progress" },
  { id: "help", label: "Needs help" },
  { id: "done", label: "Done" },
];

/**
 * Every lesson a student has, with filters and a search, for when the
 * dashboard's short lists aren't enough. The filter lives in the address, so
 * the back button returns to the same view.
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
  const [params, setParams] = useSearchParams();
  const filter = (FILTERS.some((entry) => entry.id === params.get("show")) ? params.get("show") : "all") as Filter;
  const [query, setQuery] = useState("");

  const list = lessons.data ?? [];
  const groups = useMemo(() => groupLessons(list), [list]);
  const counts: Record<Filter, number> = {
    all: list.length,
    todo: groups.upNext.length,
    in_progress: groups.inProgress.length,
    help: list.filter((lesson) => lesson.progress?.needs_help).length,
    done: groups.done.length,
  };

  const shown = useMemo(() => {
    const pick: Record<Filter, StudentLesson[]> = {
      all: [...groups.inProgress, ...groups.upNext, ...groups.done],
      todo: groups.upNext,
      in_progress: groups.inProgress,
      help: [...groups.inProgress, ...groups.upNext, ...groups.done].filter((lesson) => lesson.progress?.needs_help),
      done: groups.done,
    };
    const words = query.trim().toLowerCase();
    if (!words) return pick[filter];
    return pick[filter].filter((lesson) =>
      [lesson.title, lesson.chapter_title, lesson.teacher_name, lesson.class_name ?? ""].join(" ").toLowerCase().includes(words),
    );
  }, [groups, filter, query]);

  if (lessons.error && !lessons.data) return <Failure error={lessons.error} onRetry={lessons.reload} />;

  const average = list.length ? list.reduce((sum, lesson) => sum + (lesson.done ? 100 : (lesson.progress?.percent ?? 0)), 0) / list.length : 0;

  return (
    <Page>
      <Flash />
      <nav aria-label="Breadcrumb" className="text-[13px] text-ink-3">
        <Link to="/dashboard" className="hover:text-ink">
          Dashboard
        </Link>
        <span className="mx-1.5 text-ink-4">/</span>
        <span className="text-ink-2">My lessons</span>
      </nav>
      <header className="mt-4">
        <h1 className="font-serif text-[2rem] font-semibold leading-tight tracking-[-0.015em] text-ink">My lessons</h1>
        <p className="mt-1.5 text-[14.5px] leading-snug text-ink-3">
          Every lesson your teachers have set you, at the level they chose for you.
        </p>
      </header>

      {!lessons.data ? (
        <Loading label="Loading your lessons…" />
      ) : list.length === 0 ? (
        <>
          <div className="mt-6">
            <Empty title="You don't have any lessons yet">
              Enter the code from your teacher in the next box, or open the link they shared with you.
            </Empty>
          </div>
          <JoinBox className="mt-4" onJoined={lessons.reload} />
        </>
      ) : (
        <>
          <div className="mt-5 max-w-md">
            <p className="text-[13px] text-ink-3">
              {counts.done} of {plural(list.length, "lesson")} done · {Math.round(average)}% on average
            </p>
            <ProgressBar percent={average} bare className="mt-2" />
          </div>

          <div role="tablist" aria-label="Show" className="-mx-4 mt-6 flex gap-1.5 overflow-x-auto px-4 pb-1 [scrollbar-width:none] sm:mx-0 sm:flex-wrap sm:px-0">
            {FILTERS.map((entry) => {
              const active = entry.id === filter;
              return (
                <button
                  key={entry.id}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  onClick={() => {
                    const next = new URLSearchParams(params);
                    if (entry.id === "all") next.delete("show");
                    else next.set("show", entry.id);
                    setParams(next, { replace: true });
                  }}
                  className={`flex min-h-9 shrink-0 items-center gap-1.5 rounded-full px-3 text-[13px] font-medium transition-colors ${
                    active
                      ? "bg-primary text-on-primary"
                      : "text-ink-3 shadow-[inset_0_0_0_1px_var(--rule-strong)] hover:text-ink"
                  }`}
                >
                  {entry.label}
                  <span className={`tabular-nums ${active ? "opacity-70" : "text-ink-4"}`}>{counts[entry.id]}</span>
                </button>
              );
            })}
          </div>

          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search by lesson, chapter, or teacher"
            aria-label="Search your lessons"
            className="field mt-3"
          />

          {shown.length === 0 ? (
            <p className="py-6 text-[14px] text-ink-3">
              {query.trim() ? "No lesson matches that search." : "No lessons here. Pick another filter to see the rest."}
            </p>
          ) : (
            <ol className="mt-2">
              {shown.map((lesson) => (
                <LessonRow key={lesson.id} lesson={lesson} />
              ))}
            </ol>
          )}

          <JoinBox className="mt-10" onJoined={lessons.reload} />
        </>
      )}
    </Page>
  );
}
