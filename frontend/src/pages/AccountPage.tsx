import { useState, type FormEvent } from "react";
import { Link, Navigate } from "react-router-dom";

import { ErrorLine, Field, Loading, Page } from "../components/teach/kit";
import { ApiError, api } from "../lib/api";
import { roleLabel, signInPath, useAuth } from "../lib/auth";
import { PASSWORD_RULE } from "./auth/parts";

/**
 * Who you're signed in as, and your password.
 *
 * A student's password is their teacher's to set, so a student sees only
 * who to ask. A teacher changes their own here, and a teacher who signs in
 * through the identity provider starts without one and can set one, so that
 * their username and that password still let them in while the provider is
 * down. Setting a first password needs a recent sign-in, and the server says
 * so when the session is too old. A teacher viewing the site as a student
 * sees the student's details and no form: nothing can be changed while
 * viewing.
 */
export default function AccountPage() {
  const { user, loading, signOut } = useAuth();
  const [hasPassword, setHasPassword] = useState<boolean | null>(null);

  if (loading) return <Loading />;
  if (!user) return <Navigate to={signInPath("/account")} replace />;

  // A server from before passwords for everyone sends no `has_password`; there only students have one.
  const local = hasPassword ?? user.has_password ?? user.role === "student";

  return (
    <Page>
      <nav aria-label="Breadcrumb" className="text-[13px] text-ink-3">
        <Link to="/" className="hover:text-ink">
          Home
        </Link>
        <span className="mx-1.5 text-ink-4">/</span>
        <span className="text-ink-2">Account</span>
      </nav>
      <h1 className="mt-4 font-serif text-[2rem] font-semibold leading-tight tracking-[-0.015em] text-ink">Account</h1>

      <section aria-labelledby="account-details" className="mt-6 rounded-xl border border-rule bg-raise p-5">
        <h2 id="account-details" className="text-[14px] font-semibold text-ink">
          Your details
        </h2>
        <dl className="mt-3 grid grid-cols-[auto_1fr] gap-x-6 gap-y-2 text-[14px]">
          <dt className="text-ink-3">Name</dt>
          <dd className="min-w-0 break-words text-ink">{user.name || "Not set"}</dd>
          <dt className="text-ink-3">Username</dt>
          <dd className="min-w-0 break-words font-mono text-[13.5px] text-ink">{user.username || "Not set"}</dd>
          {user.email && (
            <>
              <dt className="text-ink-3">Email</dt>
              <dd className="min-w-0 break-words text-ink">{user.email}</dd>
            </>
          )}
          <dt className="text-ink-3">Role</dt>
          <dd className="text-ink">{roleLabel(user)}</dd>
        </dl>
      </section>

      <section aria-labelledby="account-password" className="mt-6 rounded-xl border border-rule bg-raise p-5">
        <h2 id="account-password" className="text-[14px] font-semibold text-ink">
          Password
        </h2>
        {user.impersonator ? (
          <p className="mt-2 text-[14px] leading-snug text-ink-3">
            You're viewing as {user.name || user.username}, so their password can't be changed here. Set it from their
            page on your Students list.
          </p>
        ) : user.role === "student" ? (
          <p className="mt-2 max-w-prose text-[14px] leading-snug text-ink-3">
            {user.has_password
              ? "Your teacher sets your password and can tell you it if you forget. Ask them if you want a new one."
              : "You don't have a password on this site. Ask your teacher if you'd like one."}
          </p>
        ) : local ? (
          <PasswordForm first={false} onSaved={() => setHasPassword(true)} />
        ) : (
          <>
            <p className="mt-2 max-w-prose text-[14px] leading-snug text-ink-3">
              You sign in through auth.ifkash.dev. Set a password here as well, and if that sign-in is ever down you can
              still sign in with your username,{" "}
              <span className="font-mono text-[13.5px] text-ink">{user.username || "which you don't have yet"}</span>, and
              this password.
            </p>
            <PasswordForm first onSaved={() => setHasPassword(true)} />
          </>
        )}
      </section>

      <div className="mt-8 flex flex-wrap gap-2">
        <Link to="/" className="btn btn-secondary">
          Go to your dashboard
        </Link>
        <button type="button" className="btn btn-ghost" onClick={() => void signOut()}>
          Sign out
        </button>
      </div>
    </Page>
  );
}

/** Change a password, or with `first`, set one for an account that has none. */
function PasswordForm({ first, onSaved }: { first: boolean; onSaved: () => void }) {
  const { configured, signInWithProvider } = useAuth();
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [confirm, setConfirm] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [saved, setSaved] = useState(false);
  const [stale, setStale] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setSaved(false);
    setStale(false);
    if (!first && !current) return setError(new Error("Enter your current password."));
    if (next.length < 8) return setError(new Error("Your new password must be at least 8 characters."));
    if (next.length > 128) return setError(new Error("Your new password can be at most 128 characters."));
    if (next !== confirm) return setError(new Error("The new passwords don't match."));
    setBusy(true);
    setError(null);
    try {
      await api.changePassword(first ? { new: next } : { current, new: next });
      setCurrent("");
      setNext("");
      setConfirm("");
      setSaved(true);
      onSaved();
    } catch (caught) {
      // A first password needs a recent sign-in.
      if (first && caught instanceof ApiError && caught.status === 403) setStale(true);
      setError(
        caught instanceof ApiError && [400, 401, 403].includes(caught.status)
          ? new Error(caught.message || "Your current password isn't right.")
          : caught,
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} noValidate className="mt-3 max-w-sm space-y-4">
      {!first && (
        <Field label="Current password" htmlFor="pw-current">
          <input
            id="pw-current"
            type="password"
            value={current}
            onChange={(event) => setCurrent(event.target.value)}
            autoComplete="current-password"
            className="field"
          />
        </Field>
      )}
      <Field label={first ? "Password" : "New password"} htmlFor="pw-new" hint={PASSWORD_RULE}>
        <input
          id="pw-new"
          type="password"
          value={next}
          onChange={(event) => setNext(event.target.value)}
          autoComplete="new-password"
          maxLength={128}
          className="field"
        />
      </Field>
      <Field label={first ? "Confirm password" : "Confirm new password"} htmlFor="pw-confirm">
        <input
          id="pw-confirm"
          type="password"
          value={confirm}
          onChange={(event) => setConfirm(event.target.value)}
          autoComplete="new-password"
          maxLength={128}
          className="field"
        />
      </Field>
      <div aria-live="polite">
        {saved && <p className="text-[13px] text-good">Your password is changed.</p>}
        <ErrorLine error={error} />
        {stale && configured && (
          <button type="button" className="btn btn-secondary mt-2" onClick={() => signInWithProvider("/account")}>
            Sign in again with auth.ifkash.dev
          </button>
        )}
      </div>
      <button type="submit" className="btn btn-primary" disabled={busy}>
        {busy ? "Saving…" : first ? "Set password" : "Change password"}
      </button>
    </form>
  );
}
