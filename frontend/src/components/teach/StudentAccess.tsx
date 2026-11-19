/**
 * The teacher's hold on one student's account, from the student's page:
 * viewing the site as them, and setting their password.
 */

import { useState, type FormEvent } from "react";

import { api } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import { ErrorLine, Field } from "./kit";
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

/**
 * Sets a student's password, to one the teacher types or a random one. Either
 * shows once with the username to sign in with, because the server keeps only
 * its hash. A student who signs in through the identity provider can be given
 * a password too, for when it is down; a first password signs nobody out,
 * while replacing one signs the student out everywhere.
 */
export function SetPassword({
  id,
  name,
  hasPassword,
}: {
  id: number;
  name: string;
  hasPassword: boolean;
}) {
  const [open, setOpen] = useState(false);
  const [chosen, setChosen] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [result, setResult] = useState<{ password: string; username: string; replaced: boolean } | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (chosen && chosen.length < 8) return setError(new Error("A password needs at least 8 characters."));
    if (chosen.length > 128) return setError(new Error("A password can be at most 128 characters."));
    setBusy(true);
    setError(null);
    try {
      const body = await api.resetPassword(id, chosen || undefined);
      setResult({ ...body, replaced: hasPassword });
      setOpen(false);
      setChosen("");
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(false);
    }
  }

  if (result) {
    return (
      <div role="status" className="w-full rounded-xl border border-rule-strong bg-raise p-4 sm:w-auto sm:max-w-md">
        <p className="text-[13px] font-medium text-ink">
          {name} signs in as <span className="font-mono">{result.username}</span> with
        </p>
        <div className="mt-2 flex flex-wrap items-center gap-2">
          <code className="rounded-md bg-sunk px-2.5 py-1.5 font-mono text-[16px] font-semibold tracking-[0.06em] text-ink">
            {result.password}
          </code>
          <CopyAction value={result.password} label="Copy" />
        </div>
        <p className="mt-2 text-[12.5px] leading-snug text-warn">
          Copy it now: you can't see it again.
          {result.replaced && ` ${name} is signed out everywhere.`}
        </p>
        <button type="button" className="btn btn-ghost mt-2 -ml-2" onClick={() => setResult(null)}>
          Done
        </button>
      </div>
    );
  }

  if (!open) {
    return (
      <button type="button" className="btn btn-secondary" onClick={() => setOpen(true)}>
        {hasPassword ? "Reset password" : "Set a password"}
      </button>
    );
  }

  return (
    <form onSubmit={submit} noValidate className="w-full space-y-3 rounded-xl border border-rule-strong bg-raise p-4 sm:w-80">
      <Field
        label={`New password for ${name}`}
        htmlFor={`set-password-${id}`}
        hint="At least 8 characters. Leave it empty for a random one."
      >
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
      {hasPassword && (
        <p className="text-[12.5px] leading-snug text-warn">Their old password stops working, and they're signed out everywhere.</p>
      )}
      <ErrorLine error={error} />
      <div className="flex gap-2">
        <button type="submit" className="btn btn-primary" disabled={busy}>
          {busy ? "Saving…" : chosen ? "Set password" : "Make a random one"}
        </button>
        <button
          type="button"
          className="btn btn-ghost"
          onClick={() => {
            setOpen(false);
            setError(null);
          }}
        >
          Cancel
        </button>
      </div>
    </form>
  );
}
