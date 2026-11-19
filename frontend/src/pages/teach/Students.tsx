/**
 * Every student linked to the teacher, whether they joined a class or only a
 * lesson, with how far each has got. The list sorts by who needs help first,
 * because that's the student a teacher opens this page to find.
 *
 * An admin, which the owner is, sees every student, and can create a new
 * student's account here, with the username and password they'll sign in with.
 */

import { useState } from "react";
import { Link } from "react-router-dom";

import { CreateStudent } from "../../components/teach/StudentAccess";
import TeachNav from "../../components/teach/TeachNav";
import {
  Empty,
  Failure,
  Loading,
  Page,
  ProgressBar,
  RequireRole,
  plural,
  relativeTime,
  useLoad,
} from "../../components/teach/kit";
import { lessonsDone } from "../../components/teach/progress";
import { api, type StudentSummary } from "../../lib/api";
import { useAuth } from "../../lib/auth";

type Sort = "attention" | "name" | "progress" | "active";

const SORTS: { id: Sort; label: string }[] = [
  { id: "attention", label: "Needs help first" },
  { id: "name", label: "Name" },
  { id: "progress", label: "Least progress first" },
  { id: "active", label: "Recently active" },
];

function compare(sort: Sort) {
  const name = (s: StudentSummary) => (s.name || s.username).toLowerCase();
  const active = (s: StudentSummary) => (s.last_activity_at ? new Date(s.last_activity_at).getTime() : 0);
  return (a: StudentSummary, b: StudentSummary) => {
    if (sort === "name") return name(a).localeCompare(name(b));
    if (sort === "progress") return a.average_percent - b.average_percent || name(a).localeCompare(name(b));
    if (sort === "active") return active(b) - active(a) || name(a).localeCompare(name(b));
    return b.needs_help - a.needs_help || active(a) - active(b) || name(a).localeCompare(name(b));
  };
}

export default function Students() {
  return (
    <RequireRole role="teacher">
      <List />
    </RequireRole>
  );
}

function List() {
  const { user } = useAuth();
  const students = useLoad(() => api.students(), []);
  const [creating, setCreating] = useState(false);
  const [query, setQuery] = useState("");
  const [sort, setSort] = useState<Sort>("attention");

  const term = query.trim().toLowerCase();
  const shown = (students.data ?? [])
    .filter(
      (student) =>
        !term ||
        `${student.name} ${student.username} ${student.email}`.toLowerCase().includes(term) ||
        student.classes.some((entry) => entry.name.toLowerCase().includes(term)),
    )
    .sort(compare(sort));

  return (
    <Page wide>
      <TeachNav />
      <header className="flex flex-wrap items-end gap-3">
        <div className="min-w-0 flex-[1_1_16rem]">
          <h1 className="font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">Students</h1>
          <p className="mt-1 max-w-[40rem] text-[14px] leading-snug text-ink-3">
            {user?.is_admin ? "Everyone with an account here." : "Everyone who joined one of your classes or lessons."}{" "}
            Open a student to see each section and problem, and the username and password they sign in with.
          </p>
        </div>
        {user?.is_admin && !creating && (
          <button type="button" className="btn btn-primary" onClick={() => setCreating(true)}>
            New student
          </button>
        )}
      </header>

      {creating && <CreateStudent onCancel={() => setCreating(false)} />}

      {students.error && !students.data ? (
        <Failure error={students.error} onRetry={students.reload} />
      ) : !students.data ? (
        <Loading label="Loading your students…" />
      ) : students.data.length === 0 ? (
        <div className="mt-6">
          <Empty title="No students yet">
            Students appear here once they open one of your lesson links or a class invite link.
            <div className="mt-3 flex flex-wrap justify-center gap-2">
              <Link to="/teach/lessons/new" className="btn btn-primary">
                New lesson
              </Link>
              <Link to="/teach?tab=classes" className="btn btn-secondary">
                Invite to a class
              </Link>
            </div>
          </Empty>
        </div>
      ) : (
        <>
          <div className="mt-6 flex flex-wrap items-center gap-2">
            <input
              type="search"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Find a student or class"
              aria-label="Find a student or class"
              className="field min-w-0 flex-[1_1_14rem] py-1.5! sm:max-w-72"
            />
            <select
              aria-label="Sort by"
              value={sort}
              onChange={(event) => setSort(event.target.value as Sort)}
              className="field w-auto! py-1.5!"
            >
              {SORTS.map((entry) => (
                <option key={entry.id} value={entry.id}>
                  {entry.label}
                </option>
              ))}
            </select>
            <span className="text-[12.5px] text-ink-3">{plural(shown.length, "student")}</span>
          </div>

          {shown.length === 0 ? (
            <p className="py-10 text-center text-[13.5px] text-ink-3">No student matches "{query}".</p>
          ) : (
            <ul className="mt-4 border-t border-rule">
              {shown.map((student) => (
                <Row key={student.id} student={student} />
              ))}
            </ul>
          )}
        </>
      )}
    </Page>
  );
}

function Row({ student }: { student: StudentSummary }) {
  const name = student.name || student.username;
  return (
    <li className="grid gap-x-5 gap-y-2 border-b border-rule py-3.5 md:grid-cols-[minmax(0,1fr)_12rem_7rem_auto] md:items-center">
      <div className="min-w-0">
        <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
          <Link to={`/teach/students/${student.id}`} className="text-[15px] font-medium text-ink hover:text-accent">
            {name}
          </Link>
          {student.needs_help > 0 && (
            <span className="inline-flex h-5 items-center rounded-full bg-[color-mix(in_oklab,var(--bad)_10%,transparent)] px-2 text-[11.5px] font-medium text-bad">
              Needs help{student.needs_help > 1 ? ` (${student.needs_help})` : ""}
            </span>
          )}
        </div>
        <p className="mt-0.5 truncate text-[12.5px] text-ink-3">
          {[student.username, ...student.classes.map((entry) => entry.name)].join(" · ")}
        </p>
      </div>
      <div>
        <ProgressBar percent={student.average_percent} />
        <p className="mt-0.5 text-[12px] text-ink-3">{lessonsDone(student.lessons_completed, student.lessons_assigned)}</p>
      </div>
      <p className="text-[12.5px] text-ink-3">
        <span className="md:hidden">Last active </span>
        {relativeTime(student.last_activity_at)}
      </p>
      <div className="flex flex-wrap gap-1.5">
        <Link to={`/teach/students/${student.id}`} className="btn btn-secondary">
          Open
        </Link>
        <Link to={`/teach/lessons/new?student=${student.id}`} className="btn btn-ghost" aria-label={`Create a lesson for ${name}`}>
          Create lesson
        </Link>
      </div>
    </li>
  );
}
