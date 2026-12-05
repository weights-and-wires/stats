import { useState, type FormEvent } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";

import { signinErrorMessage } from "../../components/Account";
import { ErrorLine, Field, Loading } from "../../components/teach/kit";
import { ApiError, type Role } from "../../lib/api";
import { safeNext, useAuth } from "../../lib/auth";
import { GoTo, goTo, isOtherApp } from "../../lib/otherApp";
import { AuthCard, AuthPage } from "./parts";

/**
 * The one place to sign in. Students use a username and password on this
 * site; the teacher uses the identity provider, a secondary button here, or
 * a username and password too once they have set one, for when it's down. A
 * failed provider sign-in comes back as `?error=code`, which this explains
 * with a way to try again.
 */
export default function SignIn() {
  const { user, loading, configured, devLogin, registration, signInLocal, signInWithProvider } = useAuth();
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const next = safeNext(params.get("next"));
  const code = params.get("code") ?? "";
  const errorCode = params.get("error");

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

  if (loading) return <Loading />;
  if (user && !errorCode) return <GoTo to={next} />;

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!username.trim() || !password) {
      setError(new Error("Enter your username and password."));
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await signInLocal({ username: username.trim(), password });
      goTo(navigate, next, { replace: true });
    } catch (caught) {
      setError(
        caught instanceof ApiError && caught.status === 401
          ? new Error(caught.message || "Wrong username or password.")
          : caught,
      );
      setBusy(false);
    }
  }

  const registerParams = new URLSearchParams();
  if (params.get("next")) registerParams.set("next", next);
  if (code) registerParams.set("code", code);
  const registerQuery = registerParams.toString();
  const registerLink = `/register${registerQuery ? `?${registerQuery}` : ""}`;

  return (
    <AuthPage>
      <h1 className="font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">Sign in</h1>
      <p className="mt-1.5 text-[14.5px] leading-snug text-ink-3">
        See your lessons, your progress, and the slides your teacher shares with you.
      </p>

      {errorCode && (
        <div role="alert" className="mt-5 rounded-lg border border-[color-mix(in_oklab,var(--bad)_35%,transparent)] bg-[color-mix(in_oklab,var(--bad)_6%,var(--raise))] px-4 py-3">
          <p className="text-[13.5px] font-semibold text-ink">Couldn't sign you in</p>
          <p className="mt-0.5 text-[13.5px] leading-snug text-ink-2">{signinErrorMessage(errorCode)}</p>
          {configured && (
            <button type="button" className="btn btn-secondary mt-3" onClick={() => signInWithProvider(next)}>
              Try again
            </button>
          )}
        </div>
      )}

      {user && (
        <AuthCard className="mt-5">
          <p className="text-[14px] text-ink-2">
            You're signed in as <span className="font-semibold text-ink">{user.name || user.username}</span>.
          </p>
          <Link to={next} reloadDocument={isOtherApp(next)} className="btn btn-primary mt-3 w-full">
            Continue
          </Link>
        </AuthCard>
      )}

      {!user && (
        <>
          <AuthCard className="mt-6">
            <form onSubmit={submit} noValidate className="space-y-4">
              <Field label="Username" htmlFor="signin-username">
                <input
                  id="signin-username"
                  value={username}
                  onChange={(event) => setUsername(event.target.value)}
                  autoComplete="username"
                  autoCapitalize="none"
                  spellCheck={false}
                  autoFocus
                  className="field"
                />
              </Field>
              <Field label="Password" htmlFor="signin-password">
                <input
                  id="signin-password"
                  type="password"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  autoComplete="current-password"
                  className="field"
                />
              </Field>
              <div aria-live="polite">
                <ErrorLine error={error} />
              </div>
              <button type="submit" className="btn btn-primary w-full" disabled={busy}>
                {busy ? "Signing in…" : "Sign in"}
              </button>
            </form>
            <p className="mt-4 text-[13px] leading-snug text-ink-3">
              Forgot your password? Ask your teacher to reset it.
            </p>
          </AuthCard>

          {registration !== "off" && (
            <p className="mt-5 text-center text-[14px] text-ink-3">
              New here?{" "}
              <Link to={registerLink} className="font-medium text-accent underline decoration-1 underline-offset-[3px]">
                Create an account
              </Link>
            </p>
          )}

          {configured && (
            <div className="mt-8 border-t border-rule pt-6">
              <p className="text-center text-[13px] text-ink-3">Teacher?</p>
              <button type="button" className="btn btn-secondary mt-2 w-full" onClick={() => signInWithProvider(next)}>
                Sign in with auth.ifkash.dev
              </button>
              <p className="mt-2 text-center text-[12.5px] leading-snug text-ink-4">
                If it's down, use the form above with your username and the password you set on your Account page.
              </p>
            </div>
          )}

          {devLogin && <DevLoginForm next={next} />}
        </>
      )}
    </AuthPage>
  );
}

/**
 * Local development has no identity provider, so the server lets you pick a
 * name and a role instead. It refuses this outright unless it was started
 * with dev login on.
 */
function DevLoginForm({ next }: { next: string }) {
  const { signInAsDev } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [role, setRole] = useState<Role>("teacher");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    const name = username.trim();
    if (!name) return;
    setBusy(true);
    setError(null);
    try {
      const user = await signInAsDev({ username: name, role });
      if (user) goTo(navigate, next, { replace: true });
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Sign-in failed.");
      setBusy(false);
    }
  }

  return (
    <form
      aria-label="Sign in for local development"
      onSubmit={submit}
      className="mt-8 rounded-xl border border-dashed border-rule-strong p-4"
    >
      <p className="text-[13px] font-semibold text-ink">Local development</p>
      <p className="mt-0.5 text-[12.5px] leading-snug text-ink-3">
        Pick any username and a role. The account is created the first time.
      </p>
      <label className="mt-3 block text-[12.5px] font-medium text-ink-3" htmlFor="dev-username">
        Username
      </label>
      <input
        id="dev-username"
        value={username}
        onChange={(event) => setUsername(event.target.value)}
        autoComplete="off"
        autoCapitalize="none"
        className="field mt-1"
      />
      <fieldset className="mt-3">
        <legend className="text-[12.5px] font-medium text-ink-3">Role</legend>
        <div className="mt-1 flex gap-4 text-[13.5px] text-ink-2">
          {(["teacher", "student"] as Role[]).map((value) => (
            <label key={value} className="flex min-h-9 items-center gap-1.5">
              <input
                type="radio"
                name="dev-role"
                value={value}
                checked={role === value}
                onChange={() => setRole(value)}
                className="accent-[var(--accent)]"
              />
              {value === "teacher" ? "Teacher" : "Student"}
            </label>
          ))}
        </div>
      </fieldset>
      {error && <p className="mt-2 text-[12.5px] text-bad">{error}</p>}
      <button type="submit" disabled={busy || !username.trim()} className="btn btn-secondary mt-3 w-full">
        {busy ? "Signing in…" : "Sign in for local development"}
      </button>
    </form>
  );
}
