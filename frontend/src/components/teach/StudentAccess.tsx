/**
 * The teacher's hold on one student's account: viewing the site as them,
 * knowing the username and password they sign in with, setting that password,
 * and creating an account for a new student.
 */

import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import { api, type PasswordState, type StudentPassword } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import { ErrorLine, Field, Failure, Loading, useLoad } from "./kit";
import { CopyAction } from "./share";

/**
 * Switches the teacher's session to view the site as this student, read-only,
 * with their own lessons, progress, notes, and highlights. A banner at the top
 * of every page leads back.
 */
export function OpenAsStudent({ id, name }: { id: number; name: string }) {
  const { impersonate } = useAuth();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

  async function open() {
    setBusy(true);
    setError(null);
    try {
      await impersonate(id);
    } catch (caught) {
      setError(caught);
      setBusy(false);
    }
  }

  return (
    <div className="flex flex-col items-start gap-1">
      <button
        type="button"
        onClick={() => void open()}
        disabled={busy}
        title={`See the site exactly as ${name} sees it. Nothing can be changed while you do.`}
        className="btn btn-secondary"
      >
        {busy ? "Opening…" : "Open as this student"}
      </button>
      <ErrorLine error={error} />
    </div>
  );
}

/** What to say in place of a password the teacher can't see. */
const MISSING: Record<Exclude<PasswordState, "kept">, string> = {
  none: "No password set.",
  unkept: "Set before passwords were kept, so it can't be shown. Set a new one.",
  no_key: "The site has no key for keeping passwords (STATS_PASSWORD_KEY), so it can't show one.",
  unreadable: "Kept under a key that has since changed, so it can't be shown. Set a new one.",
};

/**
 * The username and password a student signs in with, as their teacher sees
 * them. The password stays hidden until the teacher asks to see it, and can be
 * copied either way. The teacher sets a new one here, chosen or random.
 */
export function SignInDetails({ id, name }: { id: number; name: string }) {
  const details = useLoad(() => api.studentPassword(id), [id]);
  const [shown, setShown] = useState(false);
  const [editing, setEditing] = useState(false);

  return (
    <section aria-labelledby="sign-in-title" className="mt-5 rounded-xl border border-rule bg-raise p-4 sm:p-5">
      <h2 id="sign-in-title" className="text-[14px] font-semibold text-ink">
        Signing in
      </h2>
      {details.error && !details.data ? (
        <Failure error={details.error} onRetry={details.reload} />
      ) : !details.data ? (
        <Loading label="Loading their sign-in details…" />
      ) : (
        <>
          <Credentials details={details.data} shown={shown} onToggle={() => setShown((v) => !v)} />
          {editing ? (
            <SetPassword
              id={id}
              name={name}
              replacing={details.data.state !== "none"}
              onSaved={(next) => {
                details.setData(next);
                setShown(true);
                setEditing(false);
              }}
              onCancel={() => setEditing(false)}
            />
          ) : (
            <button type="button" className="btn btn-secondary mt-3" onClick={() => setEditing(true)}>
              {details.data.state === "none" ? "Set a password" : "Set a new password"}
            </button>
          )}
        </>
      )}
    </section>
  );
}

function Credentials({ details, shown, onToggle }: { details: StudentPassword; shown: boolean; onToggle: () => void }) {
  const { username, password, state } = details;
  return (
    <dl className="mt-3 grid grid-cols-[auto_1fr] items-center gap-x-6 gap-y-2.5 text-[14px]">
      <dt className="text-ink-3">Username</dt>
      <dd className="flex min-w-0 flex-wrap items-center gap-2">
        {username ? (
          <>
            <code className="break-all font-mono text-[14px] text-ink">{username}</code>
            <CopyAction value={username} label="Copy" className="btn btn-ghost min-h-7! px-2! text-[12.5px]!" />
          </>
        ) : (
          <span className="text-ink-3">None, so they can't sign in with a password.</span>
        )}
      </dd>
      <dt className="text-ink-3">Password</dt>
      <dd className="flex min-w-0 flex-wrap items-center gap-2">
        {password !== null ? (
          <>
            <code className="break-all rounded-md bg-sunk px-2 py-1 font-mono text-[14px] tracking-[0.04em] text-ink">
              {shown ? password : "•".repeat(10)}
            </code>
            <button
              type="button"
              className="btn btn-ghost min-h-7! px-2! text-[12.5px]!"
              aria-pressed={shown}
              onClick={onToggle}
            >
              {shown ? "Hide" : "Show"}
            </button>
            <CopyAction value={password} label="Copy" className="btn btn-ghost min-h-7! px-2! text-[12.5px]!" />
            {state !== "kept" && (
              <span className="w-full text-[12.5px] leading-snug text-warn">
                The site doesn't keep it, so copy it now: you won't see it again.
              </span>
            )}
          </>
        ) : (
          <span className={`text-[13.5px] leading-snug ${state === "none" ? "text-ink-3" : "text-warn"}`}>
            {MISSING[state as Exclude<PasswordState, "kept">]}
          </span>
        )}
      </dd>
    </dl>
  );
}

/**
 * Sets a student's password, to one the teacher types or a random one. A
 * student who signs in through the identity provider can be given a password
 * too; a first password signs nobody out, while replacing one signs the
 * student out everywhere.
 */
function SetPassword({
  id,
  name,
  replacing,
  onSaved,
  onCancel,
}: {
  id: number;
  name: string;
  replacing: boolean;
  onSaved: (next: StudentPassword) => void;
  onCancel: () => void;
}) {
  const [chosen, setChosen] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

  async function save(password?: string) {
    if (password !== undefined && password.length < 8) return setError(new Error("A password needs at least 8 characters."));
    if (password !== undefined && password.length > 128) return setError(new Error("A password can be at most 128 characters."));
    setBusy(true);
    setError(null);
    try {
      onSaved(await api.resetPassword(id, password));
    } catch (caught) {
      setError(caught);
      setBusy(false);
    }
  }

  function submit(event: FormEvent) {
    event.preventDefault();
    void save(chosen);
  }

  return (
    <form onSubmit={submit} noValidate className="mt-4 max-w-sm space-y-3 border-t border-rule pt-4">
      <Field label={`New password for ${name}`} htmlFor={`set-password-${id}`} hint="At least 8 characters.">
        <input
          id={`set-password-${id}`}
          type="text"
          value={chosen}
          onChange={(event) => setChosen(event.target.value)}
          autoComplete="off"
          autoCapitalize="none"
          spellCheck={false}
          maxLength={128}
          className="field font-mono"
        />
      </Field>
      {replacing && (
        <p className="text-[12.5px] leading-snug text-warn">Their old password stops working, and they're signed out everywhere.</p>
      )}
      <ErrorLine error={error} />
      <div className="flex flex-wrap gap-2">
        <button type="submit" className="btn btn-primary" disabled={busy || !chosen}>
          {busy ? "Saving…" : "Set password"}
        </button>
        <button type="button" className="btn btn-secondary" disabled={busy} onClick={() => void save()}>
          Generate one
        </button>
        <button type="button" className="btn btn-ghost" disabled={busy} onClick={onCancel}>
          Cancel
        </button>
      </div>
    </form>
  );
}

/**
 * Creates a student's account, with a username and a password the teacher
 * chooses or generates, then opens the student's page, where both are shown.
 */
export function CreateStudent({ onCancel }: { onCancel: () => void }) {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!name.trim()) return setError(new Error("Enter the student's name."));
    if (!/^[A-Za-z0-9._-]{3,32}$/.test(username.trim())) {
      return setError(new Error("A username is 3 to 32 letters, digits, dots, dashes, or underscores."));
    }
    if (password && password.length < 8) return setError(new Error("A password needs at least 8 characters."));
    setBusy(true);
    setError(null);
    try {
      const created = await api.createStudent({
        name: name.trim(),
        username: username.trim(),
        ...(password ? { password } : {}),
      });
      navigate(`/teach/students/${created.id}`);
    } catch (caught) {
      setError(caught);
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} noValidate className="mt-6 rounded-xl border border-rule-strong bg-raise p-4 sm:p-5">
      <h2 className="text-[15px] font-semibold text-ink">New student</h2>
      <p className="mt-0.5 text-[13px] leading-snug text-ink-3">
        They sign in with this username and password, and read the whole book straight away.
      </p>
      <div className="mt-3 grid gap-3 sm:grid-cols-3">
        <Field label="Name" htmlFor="new-student-name">
          <input
            id="new-student-name"
            value={name}
            onChange={(event) => setName(event.target.value)}
            autoComplete="off"
            maxLength={120}
            className="field"
          />
        </Field>
        <Field label="Username" htmlFor="new-student-username">
          <input
            id="new-student-username"
            value={username}
            onChange={(event) => setUsername(event.target.value)}
            autoComplete="off"
            autoCapitalize="none"
            spellCheck={false}
            maxLength={32}
            className="field font-mono"
          />
        </Field>
        <Field label="Password" htmlFor="new-student-password" hint="Leave it empty to generate one.">
          <input
            id="new-student-password"
            type="text"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            autoComplete="off"
            autoCapitalize="none"
            spellCheck={false}
            maxLength={128}
            className="field font-mono"
          />
        </Field>
      </div>
      <ErrorLine error={error} />
      <div className="mt-3 flex flex-wrap gap-2">
        <button type="submit" className="btn btn-primary" disabled={busy}>
          {busy ? "Creating…" : "Create account"}
        </button>
        <button type="button" className="btn btn-ghost" disabled={busy} onClick={onCancel}>
          Cancel
        </button>
      </div>
    </form>
  );
}
