/**
 * What the sign-in, registration, and join pages share: the narrow column
 * they sit in, the account rules the server enforces, and the form that
 * creates an account, which the join page reuses with the code attached.
 */

import { useState, type FormEvent, type ReactNode } from "react";

import { ErrorLine, Field } from "../../components/teach/kit";
import { ApiError, type JoinResult, type User } from "../../lib/api";
import { useAuth } from "../../lib/auth";

/** The scrolling pane and narrow column for a form a visitor fills in on a phone. */
export function AuthPage({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className="mx-auto w-full max-w-[26rem] px-4 pb-16 pt-8 sm:pt-14">{children}</div>
    </div>
  );
}

/** A raised card for the form itself. */
export function AuthCard({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <div className={`rounded-xl border border-rule bg-raise p-5 sm:p-6 ${className}`}>{children}</div>;
}

export const USERNAME_RULE = "3 to 32 characters: letters, numbers, dots, hyphens, and underscores.";
export const PASSWORD_RULE = "At least 8 characters.";

const USERNAME = /^[A-Za-z0-9._-]{3,32}$/;

/** Normalises a class or lesson code the way the server does: no spaces or dashes, upper case. */
export function cleanCode(value: string): string {
  return value.toUpperCase().replace(/[\s-]/g, "");
}

/** The first thing wrong with a new account's details, in words, or null. */
function problemWith(fields: { name: string; username: string; password: string; confirm: string }): string | null {
  if (!fields.name.trim()) return "Enter your name.";
  if (fields.name.trim().length > 120) return "Your name can be at most 120 characters.";
  if (!USERNAME.test(fields.username.trim())) return `Your username must be ${USERNAME_RULE.charAt(0).toLowerCase()}${USERNAME_RULE.slice(1)}`;
  if (fields.password.length < 8) return "Your password must be at least 8 characters.";
  if (fields.password.length > 128) return "Your password can be at most 128 characters.";
  if (fields.password !== fields.confirm) return "The passwords don't match.";
  return null;
}

/** The server's refusals for a registration, in words a new student can act on. */
function registerError(caught: unknown): unknown {
  if (caught instanceof ApiError) {
    if (caught.status === 409) return new Error("That username is taken. Try another one.");
    if (caught.status === 403) return new Error(caught.message || "Registration needs a valid class or lesson code.");
    if (caught.status === 404) return new Error("No class or lesson has that code. Check it with your teacher.");
    if (caught.status === 429) return new Error(caught.message || "Too many attempts. Wait a few minutes and try again.");
  }
  return caught;
}

/**
 * The form that creates a local account. `code` attaches a class or lesson
 * code: `fixedCode` means it came from a join link and isn't editable, and
 * `requireCode` is the invite-only setting.
 */
export function RegisterForm({
  initialCode = "",
  fixedCode = false,
  requireCode = false,
  onStart,
  onDone,
  submitLabel = "Create account",
}: {
  initialCode?: string;
  fixedCode?: boolean;
  requireCode?: boolean;
  /** Called just before the account is created, so a page can hold its signed-in redirect. */
  onStart?: () => void;
  onDone: (result: { user: User | null; joined: JoinResult | null }) => void;
  submitLabel?: string;
}) {
  const { register } = useAuth();
  const [name, setName] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [code, setCode] = useState(cleanCode(initialCode));
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    const problem = problemWith({ name, username, password, confirm });
    if (problem) {
      setError(new Error(problem));
      return;
    }
    if (requireCode && !code) {
      setError(new Error("Enter the code your teacher gave you."));
      return;
    }
    setBusy(true);
    setError(null);
    onStart?.();
    try {
      const result = await register({
        name: name.trim(),
        username: username.trim(),
        password,
        ...(code ? { code } : {}),
      });
      onDone(result);
    } catch (caught) {
      setError(registerError(caught));
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} noValidate className="space-y-4">
      <Field label="Your name" htmlFor="reg-name" hint="Your teacher sees this name.">
        <input
          id="reg-name"
          value={name}
          onChange={(event) => setName(event.target.value)}
          autoComplete="name"
          maxLength={120}
          className="field"
        />
      </Field>
      <Field label="Username" htmlFor="reg-username" hint={USERNAME_RULE}>
        <input
          id="reg-username"
          value={username}
          onChange={(event) => setUsername(event.target.value.replace(/\s/g, ""))}
          autoComplete="username"
          autoCapitalize="none"
          spellCheck={false}
          maxLength={32}
          className="field"
        />
      </Field>
      <Field label="Password" htmlFor="reg-password" hint={`${PASSWORD_RULE} Your teacher can see it, so don't reuse one from elsewhere.`}>
        <input
          id="reg-password"
          type="password"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          autoComplete="new-password"
          maxLength={128}
          className="field"
        />
      </Field>
      <Field label="Confirm password" htmlFor="reg-confirm">
        <input
          id="reg-confirm"
          type="password"
          value={confirm}
          onChange={(event) => setConfirm(event.target.value)}
          autoComplete="new-password"
          maxLength={128}
          className="field"
        />
      </Field>
      {fixedCode ? (
        code && (
          <p className="rounded-md bg-chrome px-3 py-2 text-[13px] text-ink-3 shadow-[inset_0_0_0_1px_var(--rule)]">
            You join with the code <span className="font-mono font-semibold tracking-[0.12em] text-ink">{code}</span> when
            you create your account.
          </p>
        )
      ) : (
        <Field
          label={requireCode ? "Class or lesson code" : "Class or lesson code (optional)"}
          htmlFor="reg-code"
          hint={
            requireCode
              ? "This site needs a code from your teacher to create an account."
              : "If your teacher gave you a code, enter it to join straight away."
          }
        >
          <input
            id="reg-code"
            value={code}
            onChange={(event) => setCode(cleanCode(event.target.value))}
            autoComplete="off"
            autoCapitalize="characters"
            spellCheck={false}
            maxLength={12}
            placeholder="ABC234"
            className="field font-mono tracking-[0.18em]"
          />
        </Field>
      )}
      <div aria-live="polite">
        <ErrorLine error={error} />
      </div>
      <button type="submit" className="btn btn-primary w-full" disabled={busy}>
        {busy ? "Creating your account…" : submitLabel}
      </button>
    </form>
  );
}

/** Where a new account, or a new join, goes next, and what to say when it gets there. */
export function afterJoin(joined: JoinResult | null, fallback = "/"): { to: string; notice: string | null } {
  if (!joined) return { to: fallback, notice: null };
  if (joined.kind === "lesson" && joined.lesson && !joined.pending) {
    return { to: `/learn/lessons/${joined.lesson.id}`, notice: `You've joined the lesson ${joined.lesson.title}.` };
  }
  if (joined.kind === "lesson") {
    return {
      to: "/",
      notice: "You've joined the lesson. It appears in your lessons once your teacher publishes it.",
    };
  }
  return { to: "/", notice: joined.class ? `You've joined the class ${joined.class.name}.` : "You've joined the class." };
}
