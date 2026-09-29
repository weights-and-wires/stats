import { useState, type FormEvent } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";

import Library from "../../components/teach/Library";
import {
  CopyButton,
  Empty,
  ErrorLine,
  Failure,
  Field,
  Loading,
  Page,
  RequireRole,
  Tabs,
  TierSelect,
  TierTag,
  formatDate,
  plural,
  useLoad,
} from "../../components/teach/kit";
import { api, type ClassSummary, type Tier } from "../../lib/api";
import { useAuth } from "../../lib/auth";

type Tab = "classes" | "library";

/**
 * The teacher's home: their classes, and the library of everything the book
 * can teach, with the counts a teacher plans around.
 */
export default function TeachHome() {
  return (
    <RequireRole role="teacher">
      <Dashboard />
    </RequireRole>
  );
}

function Dashboard() {
  const { user } = useAuth();
  const [params, setParams] = useSearchParams();
  const tab: Tab = params.get("tab") === "library" ? "library" : "classes";
  const classes = useLoad(() => api.classes(), []);

  function show(next: Tab) {
    setParams(next === "classes" ? {} : { tab: next }, { replace: true });
  }

  return (
    <Page wide>
      <header>
        <h1 className="font-serif text-[2rem] font-semibold leading-tight tracking-[-0.015em] text-ink">Teach</h1>
        <p className="mt-1.5 max-w-[40rem] text-[14.5px] leading-snug text-ink-3">
          Plan lessons from the book's chapters, share a join code with your students, and tailor each lesson to
          the students who need it.
        </p>
      </header>

      <div className="mt-6">
        <Tabs
          label="Teaching"
          value={tab}
          onChange={show}
          tabs={[
            { id: "classes", label: "Classes", count: classes.data?.length },
            { id: "library", label: "Library" },
          ]}
        />
      </div>

      <div className="mt-6">
        {tab === "classes" ? (
          <Classes
            classes={classes.data}
            error={classes.error}
            onRetry={classes.reload}
            showTeacher={!!user?.is_admin}
            myId={user?.id}
          />
        ) : (
          <Library classes={classes.data ?? []} onNeedClass={() => show("classes")} />
        )}
      </div>
    </Page>
  );
}

function Classes({
  classes,
  error,
  onRetry,
  showTeacher,
  myId,
}: {
  classes: ClassSummary[] | null;
  error: unknown;
  onRetry: () => void;
  showTeacher: boolean;
  myId?: number;
}) {
  const [creating, setCreating] = useState(false);

  if (error && !classes) return <Failure error={error} onRetry={onRetry} />;
  if (!classes) return <Loading label="Loading your classes…" />;

  return (
    <div>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <p className="text-[13px] text-ink-3">
          {classes.length > 0 && plural(classes.length, "class", "classes")}
        </p>
        {!creating && (
          <button type="button" className="btn btn-primary" onClick={() => setCreating(true)}>
            New class
          </button>
        )}
      </div>

      {creating && (
        <div className="mt-4">
          <NewClass onCancel={() => setCreating(false)} />
        </div>
      )}

      {classes.length === 0 && !creating && (
        <div className="mt-4">
          <Empty title="You have no classes yet">
            Create a class, then add lessons to it from the library. Students join with the class's code.
          </Empty>
        </div>
      )}

      {classes.length > 0 && (
        <ul className="mt-4 grid gap-3 sm:grid-cols-2">
          {classes.map((entry) => (
            <li key={entry.id}>
              <ClassCard entry={entry} showTeacher={showTeacher && entry.teacher.id !== myId} />
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function ClassCard({ entry, showTeacher }: { entry: ClassSummary; showTeacher: boolean }) {
  return (
    <div className="flex h-full flex-col rounded-xl border border-rule bg-raise p-4 transition-colors hover:border-rule-strong sm:p-5">
      <Link to={`/teach/classes/${entry.id}`} className="group block">
        <span className="block font-serif text-[1.2rem] font-semibold leading-snug text-ink group-hover:text-accent">
          {entry.name}
        </span>
        {entry.description && (
          <span className="mt-0.5 line-clamp-2 block text-[13.5px] leading-snug text-ink-3">{entry.description}</span>
        )}
      </Link>

      <p className="mt-3 flex flex-wrap items-center gap-x-2 gap-y-1 text-[12.5px] text-ink-3">
        <span>{plural(entry.students, "student")}</span>
        <span className="text-ink-4">·</span>
        <span>{plural(entry.lessons, "lesson")}</span>
        {entry.default_tier && (
          <>
            <span className="text-ink-4">·</span>
            <TierTag tier={entry.default_tier} />
          </>
        )}
        {showTeacher && (
          <>
            <span className="text-ink-4">·</span>
            <span>{entry.teacher.name}</span>
          </>
        )}
      </p>

      <p className="mt-2 flex-1 text-[13px] leading-snug text-ink-2">
        {entry.next_lesson ? (
          <>
            <span className="text-ink-3">Next: </span>
            {entry.next_lesson.title}
            {entry.next_lesson.scheduled_on && (
              <span className="text-ink-3"> · {formatDate(entry.next_lesson.scheduled_on)}</span>
            )}
          </>
        ) : (
          <span className="text-ink-3">Nothing planned yet.</span>
        )}
      </p>

      <div className="mt-4 flex items-center gap-2 border-t border-rule pt-3">
        {entry.join_code && (
          <>
            <span className="text-[12px] text-ink-3">Join code</span>
            <span className="font-mono text-[13.5px] font-semibold tracking-[0.12em] text-ink">{entry.join_code}</span>
            <CopyButton value={entry.join_code} />
          </>
        )}
        <span className="flex-1" />
        <Link to={`/teach/classes/${entry.id}`} className="btn btn-secondary">
          Open
        </Link>
      </div>
    </div>
  );
}

function NewClass({ onCancel }: { onCancel: () => void }) {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [tier, setTier] = useState<Tier | null>("undergrad");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!name.trim()) return;
    setBusy(true);
    setError(null);
    try {
      const created = await api.createClass({
        name: name.trim(),
        description: description.trim(),
        default_tier: tier,
      });
      navigate(`/teach/classes/${created.id}`);
    } catch (caught) {
      setError(caught);
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="rounded-xl border border-rule-strong bg-raise p-4 sm:p-5">
      <p className="text-[14px] font-semibold text-ink">New class</p>
      <div className="mt-3 grid gap-3 sm:grid-cols-[1fr_12rem]">
        <Field label="Name" htmlFor="class-name">
          <input
            id="class-name"
            autoFocus
            required
            maxLength={120}
            value={name}
            onChange={(event) => setName(event.target.value)}
            placeholder="Year 12 statistics"
            className="field py-1.5!"
          />
        </Field>
        <Field label="Default level" htmlFor="class-tier">
          <TierSelect id="class-tier" value={tier} onChange={setTier} none="No default" />
        </Field>
        <Field label="Description" htmlFor="class-description" className="sm:col-span-2">
          <input
            id="class-description"
            maxLength={500}
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            placeholder="Optional"
            className="field py-1.5!"
          />
        </Field>
      </div>
      <div className="mt-3">
        <ErrorLine error={error} />
      </div>
      <div className="mt-3 flex gap-2">
        <button type="submit" className="btn btn-primary" disabled={busy || !name.trim()}>
          {busy ? "Creating…" : "Create class"}
        </button>
        <button type="button" className="btn btn-ghost" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </form>
  );
}
