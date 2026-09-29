import { useState, type FormEvent } from "react";
import { Link, Navigate } from "react-router-dom";

import { ErrorLine, Field, Loading, Page } from "../components/teach/kit";
import { ApiError, api } from "../lib/api";
import { roleLabel, signInPath, useAuth } from "../lib/auth";
import { PASSWORD_RULE } from "./auth/parts";

/**
 * Who you're signed in as, and a way to change your password.
 *
 * Only an account made on this site has a password here. The teacher signs in
 * through the identity provider, which is where their password lives, so
 * they get a note instead of the form. Local accounts can never be teachers,
 * so the role tells them apart; a 400 from the server covers anyone else,
 * such as a student added to the identity provider.
 */
export default function AccountPage() {
  const { user, loading, signOut } = useAuth();
  const [external, setExternal] = useState(false);

  if (loading) return <Loading />;
  if (!user) return <Navigate to={signInPath("/account")} replace />;

  const local = user.role === "student" && !external;

  return (
    <Page>
      <nav aria-label="Breadcrumb" className="text-[13px] text-ink-3">
        <Link to="/dashboard" className="hover:text-ink">
          Dashboard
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
        {local ? (
          <PasswordForm onExternal={() => setExternal(true)} />
        ) : (
          <p className="mt-2 text-[14px] leading-snug text-ink-3">
            You sign in through auth.ifkash.dev, so you change your password there, not on this site.
          </p>
        )}
      </section>

      <div className="mt-8 flex flex-wrap gap-2">
        <Link to="/dashboard" className="btn btn-secondary">
          Go to your dashboard
        </Link>
        <button type="button" className="btn btn-ghost" onClick={() => void signOut()}>
          Sign out
        </button>
      </div>
    </Page>
  );
}

function PasswordForm({ onExternal }: { onExternal: () => void }) {
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [confirm, setConfirm] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [saved, setSaved] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setSaved(false);
    if (!current) return setError(new Error("Enter your current password."));
    if (next.length < 8) return setError(new Error("Your new password must be at least 8 characters."));
    if (next.length > 128) return setError(new Error("Your new password can be at most 128 characters."));
    if (next !== confirm) return setError(new Error("The new passwords don't match."));
    setBusy(true);
    setError(null);
    try {
      await api.changePassword({ current, new: next });
      setCurrent("");
      setNext("");
      setConfirm("");
      setSaved(true);
    } catch (caught) {
      // A 400 means the account has no password here, unless the server says
      // it was the current password that was wrong.
      if (caught instanceof ApiError && caught.status === 400 && !/current|wrong|incorrect/i.test(caught.message)) {
        onExternal();
        return;
      }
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
      <Field label="New password" htmlFor="pw-new" hint={PASSWORD_RULE}>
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
      <Field label="Confirm new password" htmlFor="pw-confirm">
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
      </div>
      <button type="submit" className="btn btn-primary" disabled={busy}>
        {busy ? "Saving…" : "Change password"}
      </button>
    </form>
  );
}
