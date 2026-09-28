import { useEffect, useRef, useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import type { Role } from "../lib/api";
import { homeFor, roleLabel, useAuth } from "../lib/auth";

/**
 * The header's account control: a Sign in button for a signed-out reader, or
 * a menu with the way to their classes and a way out.
 *
 * A server with neither real sign-in nor the local stand-in shows nothing
 * here, so the public reader looks the way it always has.
 */
export default function Account() {
  const { user, loading, configured, devLogin, signIn, signOut } = useAuth();
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  const location = useLocation();

  useEffect(() => setOpen(false), [location.pathname]);

  useEffect(() => {
    if (!open) return;
    function onPointer(event: PointerEvent) {
      if (!box.current?.contains(event.target as Node)) setOpen(false);
    }
    function onKey(event: KeyboardEvent) {
      if (event.key === "Escape") setOpen(false);
    }
    window.addEventListener("pointerdown", onPointer);
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("pointerdown", onPointer);
      window.removeEventListener("keydown", onKey);
    };
  }, [open]);

  if (loading || (!user && !configured && !devLogin)) return null;

  if (!user) {
    // Real sign-in leaves the page. The local stand-in asks who to be first.
    if (configured) {
      return (
        <button
          type="button"
          onClick={() => signIn()}
          aria-label="Sign in"
          className="flex min-h-10 items-center gap-1.5 rounded-md px-2 text-[13px] font-medium text-ink-3 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_6%,transparent)] hover:text-ink lg:min-h-8"
        >
          <PersonIcon />
          <span className="hidden sm:inline">Sign in</span>
        </button>
      );
    }
    return (
      <div ref={box} className="relative">
        <button
          type="button"
          onClick={() => setOpen((v) => !v)}
          aria-expanded={open}
          aria-haspopup="dialog"
          aria-label="Sign in"
          className="flex min-h-10 items-center gap-1.5 rounded-md px-2 text-[13px] font-medium text-ink-3 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_6%,transparent)] hover:text-ink aria-expanded:bg-[color-mix(in_oklab,var(--ink)_7%,transparent)] aria-expanded:text-ink lg:min-h-8"
        >
          <PersonIcon />
          <span className="hidden sm:inline">Sign in</span>
        </button>
        {open && <DevLoginForm onDone={() => setOpen(false)} />}
      </div>
    );
  }

  const initial = (user.name || user.username || "?").trim().charAt(0).toUpperCase();

  return (
    <div ref={box} className="relative">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
        aria-haspopup="menu"
        aria-label={`Account: ${user.name || user.username}`}
        title={user.name || user.username}
        className="icon-btn"
      >
        <span className="flex size-6 items-center justify-center rounded-full bg-sunk text-[11.5px] font-semibold text-ink-2 shadow-[inset_0_0_0_1px_var(--rule-strong)]">
          {initial}
        </span>
      </button>

      {open && (
        <div role="menu" className="menu fade-in absolute right-0 top-[calc(100%+6px)] z-50 w-60">
          <div className="px-2.5 pb-2 pt-1.5">
            <p className="truncate text-[13px] font-medium text-ink">{user.name || user.username}</p>
            <p className="truncate text-[12px] text-ink-3">
              {roleLabel(user)}
              {user.email ? ` · ${user.email}` : ""}
            </p>
          </div>
          <div className="border-t border-rule pt-1">
            <Link to={homeFor(user)} role="menuitem" className="menu-item" onClick={() => setOpen(false)}>
              {user.role === "teacher" ? "Teach" : "My lessons"}
            </Link>
            <button
              type="button"
              role="menuitem"
              className="menu-item"
              onClick={() => {
                setOpen(false);
                void signOut();
              }}
            >
              Sign out
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

/**
 * Local development has no identity provider, so the server lets you pick a
 * name and a role instead. It refuses this outright unless it was started
 * with dev login on.
 */
function DevLoginForm({ onDone }: { onDone: () => void }) {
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
      onDone();
      if (user) navigate(homeFor(user));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Sign-in failed.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <form
      role="dialog"
      aria-label="Sign in for local development"
      onSubmit={submit}
      className="menu fade-in absolute right-0 top-[calc(100%+6px)] z-50 w-72 max-w-[calc(100vw-1.5rem)] p-3!"
    >
      <p className="text-[13px] font-semibold text-ink">Sign in</p>
      <p className="mt-0.5 text-[12px] leading-snug text-ink-3">
        Local development only. Pick any username; it is created the first time.
      </p>
      <label className="mt-3 block text-[12px] font-medium text-ink-3" htmlFor="dev-username">
        Username
      </label>
      <input
        id="dev-username"
        autoFocus
        value={username}
        onChange={(event) => setUsername(event.target.value)}
        autoComplete="off"
        className="field mt-1 py-1.5!"
      />
      <fieldset className="mt-3">
        <legend className="text-[12px] font-medium text-ink-3">Role</legend>
        <div className="mt-1 flex gap-4 text-[13px] text-ink-2">
          {(["teacher", "student"] as Role[]).map((value) => (
            <label key={value} className="flex items-center gap-1.5">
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
      <button type="submit" disabled={busy || !username.trim()} className="btn btn-primary mt-3 w-full">
        {busy ? "Signing in…" : "Sign in"}
      </button>
    </form>
  );
}

/** Short codes the sign-in callback can send back, in words. */
const SIGNIN_ERRORS: Record<string, string> = {
  denied: "Sign-in was cancelled, or your account isn't allowed to use this site.",
  expired: "The sign-in took too long, or was started in another tab. Try again.",
  invalid_request: "The sign-in link wasn't complete. Try again from the Sign in button.",
  provider: "The sign-in service couldn't be reached. Try again in a moment.",
  token: "The sign-in service didn't confirm who you are. Try again.",
  id_token: "The sign-in service didn't confirm who you are. Try again.",
  userinfo: "The sign-in service didn't send your account details. Try again.",
  not_configured: "Sign-in isn't set up on this server.",
};

/**
 * A failed sign-in comes back as `?signin_error=code` on the home page. This
 * says so once and then takes the code out of the address bar, so a reload
 * doesn't show it again.
 */
export function SigninNotice() {
  const location = useLocation();
  const navigate = useNavigate();
  const [code, setCode] = useState<string | null>(null);

  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const found = params.get("signin_error");
    if (!found) return;
    setCode(found);
    params.delete("signin_error");
    const rest = params.toString();
    navigate({ pathname: location.pathname, search: rest ? `?${rest}` : "" }, { replace: true });
  }, [location.search, location.pathname, navigate]);

  if (!code) return null;

  return (
    <div role="alert" className="fixed inset-x-3 bottom-4 z-[70] flex justify-center">
      <div className="menu fade-in flex max-w-md items-start gap-3 px-4! py-3!">
        <p className="min-w-0 flex-1 text-[13.5px] leading-snug text-ink-2">
          <span className="font-semibold text-ink">Couldn't sign you in. </span>
          {SIGNIN_ERRORS[code] ?? "Try again, and if it keeps happening, tell the site owner."}
        </p>
        <button type="button" onClick={() => setCode(null)} aria-label="Dismiss" className="icon-btn -my-1 -mr-2 size-7!">
          <svg width="12" height="12" viewBox="0 0 14 14" aria-hidden>
            <path d="M3.5 3.5l7 7M10.5 3.5l-7 7" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
          </svg>
        </button>
      </div>
    </div>
  );
}

function PersonIcon() {
  return (
    <svg width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden>
      <circle cx="8" cy="5.6" r="2.6" stroke="currentColor" strokeWidth="1.3" />
      <path d="M3 13.5c.6-2.4 2.6-3.8 5-3.8s4.4 1.4 5 3.8" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" />
    </svg>
  );
}
