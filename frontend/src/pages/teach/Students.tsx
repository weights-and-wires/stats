/**
 * Every student linked to the teacher, whether they joined a class or only a
 * lesson, with how far each has got. The list sorts by who needs help first,
 * because that's the student a teacher opens this page to find.
 *
 * Above it are the accounts waiting for approval. A new account sees nothing
 * until the teacher approves it here, and then only the chapters the teacher
 * opens for it on its own page.
 */

import { useState } from "react";
import { Link } from "react-router-dom";

import TeachNav from "../../components/teach/TeachNav";
import {
  Empty,
  ErrorLine,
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
import { api, type AccountRequest, type AccountStatus, type StudentSummary } from "../../lib/api";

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
  const students = useLoad(() => api.students(), []);
  const requests = useLoad(() => api.approvals(), []);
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
            Everyone who joined one of your classes or lessons, or whom you approved. Open a student to see each
            section and problem, and to choose the chapters they can read.
          </p>
        </div>
      </header>

      {requests.data && requests.data.length > 0 && (
        <Requests
          requests={requests.data}
          onChange={() => {
            requests.reload();
            students.reload();
          }}
        />
      )}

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

/**
 * The accounts waiting for approval, and those turned away, which stay listed
 * so a mistake can be undone. Approving one adds them to the students below.
 */
function Requests({ requests, onChange }: { requests: AccountRequest[]; onChange: () => void }) {
  const pending = requests.filter((entry) => entry.status === "pending");
  const rejected = requests.filter((entry) => entry.status === "rejected");
  return (
    <section aria-labelledby="requests-title" className="mt-6 rounded-xl border border-rule-strong bg-raise p-4 sm:p-5">
      <h2 id="requests-title" className="text-[15px] font-semibold text-ink">
        {pending.length > 0 ? `Waiting for approval (${pending.length})` : "Waiting for approval"}
      </h2>
      <p className="mt-0.5 text-[13px] leading-snug text-ink-3">
        They can sign in but see nothing until you approve them. Open one to choose their chapters, before or after approving.
      </p>
      {pending.length === 0 ? (
        <p className="mt-3 text-[13px] text-ink-4">Nobody is waiting.</p>
      ) : (
        <ul className="mt-3 border-t border-rule">
          {pending.map((entry) => (
            <RequestRow key={entry.id} entry={entry} onChange={onChange} />
          ))}
        </ul>
      )}
      {rejected.length > 0 && (
        <details className="mt-3">
          <summary className="cursor-pointer text-[13px] text-ink-3">Turned away ({rejected.length})</summary>
          <ul className="mt-2 border-t border-rule">
            {rejected.map((entry) => (
              <RequestRow key={entry.id} entry={entry} onChange={onChange} />
            ))}
          </ul>
        </details>
      )}
    </section>
  );
}

function RequestRow({ entry, onChange }: { entry: AccountRequest; onChange: () => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const name = entry.name || entry.username;

  async function review(status: AccountStatus) {
    setBusy(true);
    setError(null);
    try {
      await api.review(entry.id, status);
      onChange();
    } catch (caught) {
      setError(caught);
      setBusy(false);
    }
  }

  return (
    <li className="flex flex-wrap items-center gap-x-4 gap-y-2 border-b border-rule py-3 last:border-b-0">
      <div className="min-w-0 flex-[1_1_14rem]">
        <Link to={`/teach/students/${entry.id}`} className="text-[14.5px] font-medium text-ink hover:text-accent">
          {name}
        </Link>
        <p className="mt-0.5 truncate text-[12.5px] text-ink-3">
          {[entry.username, entry.email, entry.local_account ? "account on this site" : "signs in with the provider"]
            .filter(Boolean)
            .join(" · ")}
          {" · "}
          {entry.status === "rejected" ? `turned away ${relativeTime(entry.reviewed_at)}` : `asked ${relativeTime(entry.created_at)}`}
        </p>
        <ErrorLine error={error} />
      </div>
      <div className="flex flex-wrap gap-1.5">
        <button type="button" className="btn btn-primary" disabled={busy} onClick={() => void review("approved")}>
          Approve
        </button>
        {entry.status !== "rejected" && (
          <button type="button" className="btn btn-ghost" disabled={busy} onClick={() => void review("rejected")}>
            Reject
          </button>
        )}
      </div>
    </li>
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
