/**
 * The pieces every teaching page shares: loading data, the states around it
 * (loading, empty, failed, signed out), and a few small controls. Only the
 * lazily loaded teaching pages import this, so the reader never downloads it.
 */

import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { Link, Navigate, useLocation } from "react-router-dom";

import {
  ApiError,
  TIERS,
  api,
  type Chapter,
  type LessonStatus,
  type ProgressState,
  type Role,
  type Tier,
} from "../../lib/api";
import { homeFor, useAuth } from "../../lib/auth";
import { TIER_LABEL, TierDot } from "../TierSwitch";

/* ------------------------------------------------------------------------
   Data.
   ------------------------------------------------------------------------ */

export type Load<T> = {
  data: T | null;
  error: unknown;
  loading: boolean;
  reload: () => void;
  /** Replaces the loaded value, for a write whose response already says what changed. */
  setData: (update: T | ((current: T) => T)) => void;
};

/**
 * Loads one thing and keeps it. A reload keeps the old value on screen until
 * the new one arrives, so a list does not flash empty after every edit.
 */
export function useLoad<T>(fetcher: () => Promise<T>, deps: unknown[]): Load<T> {
  const [data, setDataState] = useState<T | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [loading, setLoading] = useState(true);
  const [tick, setTick] = useState(0);
  const latest = useRef(fetcher);
  latest.current = fetcher;

  useEffect(() => {
    let live = true;
    setLoading(true);
    setError(null);
    latest
      .current()
      .then((value) => {
        if (live) setDataState(value);
      })
      .catch((caught) => {
        if (live) setError(caught);
      })
      .finally(() => {
        if (live) setLoading(false);
      });
    return () => {
      live = false;
    };
    // The caller names what the fetch depends on, the way useEffect does.
  }, [...deps, tick]);

  const reload = useCallback(() => setTick((n) => n + 1), []);
  const setData = useCallback((update: T | ((current: T) => T)) => {
    setDataState((current) =>
      typeof update === "function" ? (current === null ? current : (update as (c: T) => T)(current)) : update,
    );
  }, []);

  return { data, error, loading, reload, setData };
}

/**
 * Chapter bodies already fetched, kept for the session. A teacher opens the
 * same few chapters over and over while planning, and each is thirty
 * kilobytes.
 */
const chapterCache = new Map<string, Promise<Chapter>>();

export function loadChapter(slug: string): Promise<Chapter> {
  let found = chapterCache.get(slug);
  if (!found) {
    found = api.chapter(slug);
    found.catch(() => chapterCache.delete(slug));
    chapterCache.set(slug, found);
  }
  return found;
}

/** A failure in words a teacher or a student can act on. */
export function errorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 401) return "Sign in to see this. If you were signed in, your session has ended.";
    if (error.status === 403) return "You don't have access to that.";
    if (error.status === 404) return "That isn't here, or you don't have access to it.";
    if (error.status >= 500) return "The server couldn't do that just now. Try again in a moment.";
    return error.message || "That didn't work.";
  }
  if (error instanceof TypeError) return "Couldn't reach the server. Check your connection and try again.";
  return error instanceof Error ? error.message : "That didn't work.";
}

/* ------------------------------------------------------------------------
   Page states.
   ------------------------------------------------------------------------ */

/** The scrolling pane and column every teaching page sits in. */
export function Page({ children, wide = false }: { children: ReactNode; wide?: boolean }) {
  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className={`mx-auto px-4 pb-16 pt-7 sm:px-8 lg:pt-10 ${wide ? "max-w-5xl" : "max-w-3xl"}`}>{children}</div>
    </div>
  );
}

export function Loading({ label = "Loading…" }: { label?: string }) {
  return (
    <div className="flex flex-1 items-center justify-center p-8 text-[13px] text-ink-4" aria-busy="true">
      {label}
    </div>
  );
}

/** A failed load, with the one action that might fix it. */
export function Failure({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const { signIn, configured } = useAuth();
  // Without the identity provider there is no sign-in page to send them to;
  // the header's own Sign in covers local development.
  const signedOut = configured && error instanceof ApiError && error.status === 401;
  return (
    <div className="flex flex-1 items-center justify-center p-8 text-center">
      <div className="max-w-sm">
        <p className="font-serif text-lg text-ink">{errorMessage(error)}</p>
        <div className="mt-4 flex flex-wrap justify-center gap-2">
          {signedOut ? (
            <button type="button" className="btn btn-primary" onClick={() => signIn()}>
              Sign in
            </button>
          ) : (
            onRetry && (
              <button type="button" className="btn btn-secondary" onClick={onRetry}>
                Try again
              </button>
            )
          )}
          <Link to="/" className="btn btn-ghost">
            Back to the book
          </Link>
        </div>
      </div>
    </div>
  );
}

/** An inline failure for a write, shown next to the control that made it. */
export function ErrorLine({ error }: { error: unknown }) {
  if (!error) return null;
  return (
    <p role="alert" className="text-[13px] leading-snug text-bad">
      {errorMessage(error)}
    </p>
  );
}

/** Nothing to show yet, and what to do about it. */
export function Empty({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="rounded-lg bg-chrome px-5 py-8 text-center shadow-[inset_0_0_0_1px_var(--rule)]">
      <p className="text-[14.5px] font-medium text-ink">{title}</p>
      {children && <div className="mt-1.5 text-[13.5px] leading-snug text-ink-3">{children}</div>}
    </div>
  );
}

/**
 * Lets a page through only for the role it was built for. A signed-out visitor
 * is asked to sign in and comes back here after; a signed-in user with the
 * other role goes to their own home.
 */
export function RequireRole({ role, children }: { role: Role; children: ReactNode }) {
  const { user, loading, configured, devLogin, signIn } = useAuth();
  const location = useLocation();

  if (loading) return <Loading />;
  if (user && user.role !== role) return <Navigate to={homeFor(user)} replace />;
  if (user) return <>{children}</>;

  const here = `${location.pathname}${location.search}`;
  return (
    <div className="flex flex-1 items-center justify-center p-8 text-center">
      <div className="max-w-sm">
        <p className="font-serif text-xl font-semibold text-ink">
          {role === "teacher" ? "Sign in to plan your classes" : "Sign in to see your lessons"}
        </p>
        <p className="mt-2 text-[14px] leading-snug text-ink-3">
          {configured
            ? "The book stays open to everyone. Classes and lessons need an account."
            : devLogin
              ? "Use Sign in at the top of the page to pick a local test account."
              : "Sign-in isn't set up on this server, so classes and lessons aren't available here."}
        </p>
        <div className="mt-4 flex flex-wrap justify-center gap-2">
          {configured && (
            <button type="button" className="btn btn-primary" onClick={() => signIn(here)}>
              Sign in
            </button>
          )}
          <Link to="/" className="btn btn-ghost">
            Back to the book
          </Link>
        </div>
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------------
   Controls.
   ------------------------------------------------------------------------ */

const STATUS_LABEL: Record<LessonStatus, string> = { draft: "Draft", planned: "Planned", taught: "Taught" };
const STATUS_COLOUR: Record<LessonStatus, string> = {
  draft: "var(--ink-4)",
  planned: "var(--accent)",
  taught: "var(--good)",
};

export const STATUSES: LessonStatus[] = ["draft", "planned", "taught"];

export function statusLabel(status: LessonStatus): string {
  return STATUS_LABEL[status];
}

export function StatusChip({ status }: { status: LessonStatus }) {
  const colour = STATUS_COLOUR[status];
  return (
    <span
      className="inline-flex h-5 items-center rounded-full px-2 text-[11.5px] font-medium"
      style={{
        color: colour,
        background: `color-mix(in oklab, ${colour} 10%, transparent)`,
        boxShadow: `inset 0 0 0 1px color-mix(in oklab, ${colour} 30%, transparent)`,
      }}
    >
      {STATUS_LABEL[status]}
    </span>
  );
}

/** A tier with its dot, for a list or a table cell. */
export function TierTag({ tier }: { tier: Tier }) {
  return (
    <span className="inline-flex items-center gap-1.5 text-[12.5px] text-ink-3">
      <TierDot tier={tier} />
      {TIER_LABEL[tier]}
    </span>
  );
}

/** A plain select over the four tiers, with an optional "none of them" first. */
export function TierSelect({
  value,
  onChange,
  available,
  none,
  id,
  className = "",
  label,
  disabled = false,
}: {
  value: Tier | null;
  onChange: (tier: Tier | null) => void;
  available?: Tier[];
  /** The label for choosing no tier, such as "Class default". Omit to require one. */
  none?: string;
  id?: string;
  className?: string;
  label?: string;
  disabled?: boolean;
}) {
  return (
    <select
      id={id}
      aria-label={label}
      disabled={disabled}
      value={value ?? ""}
      onChange={(event) => onChange(event.target.value ? (event.target.value as Tier) : null)}
      className={`field py-1.5! ${className}`}
    >
      {none !== undefined && <option value="">{none}</option>}
      {TIERS.map((tier) => (
        <option key={tier} value={tier} disabled={available ? !available.includes(tier) : false}>
          {TIER_LABEL[tier]}
          {available && !available.includes(tier) ? " (not written)" : ""}
        </option>
      ))}
    </select>
  );
}

/** Copies a short value, and says so for a moment. */
export function CopyButton({ value, label = "Copy", className = "" }: { value: string; label?: string; className?: string }) {
  const [copied, setCopied] = useState(false);
  return (
    <button
      type="button"
      className={`btn btn-ghost min-h-8! px-2! ${className}`}
      onClick={() => {
        navigator.clipboard
          ?.writeText(value)
          .then(() => {
            setCopied(true);
            window.setTimeout(() => setCopied(false), 1400);
          })
          .catch(() => undefined);
      }}
    >
      {copied ? "Copied" : label}
    </button>
  );
}

/**
 * A button for something that can't be undone. The first press arms it and
 * the second does it; it disarms itself after a few seconds, so a stray
 * press does nothing.
 */
export function ConfirmButton({
  label,
  confirm,
  onConfirm,
  busy = false,
  className = "btn btn-ghost",
}: {
  label: string;
  confirm: string;
  onConfirm: () => void;
  busy?: boolean;
  className?: string;
}) {
  const [armed, setArmed] = useState(false);
  useEffect(() => {
    if (!armed) return;
    const timer = window.setTimeout(() => setArmed(false), 4000);
    return () => window.clearTimeout(timer);
  }, [armed]);
  return (
    <button
      type="button"
      disabled={busy}
      onClick={() => {
        if (armed) {
          setArmed(false);
          onConfirm();
        } else {
          setArmed(true);
        }
      }}
      className={`${className} ${armed ? "text-bad!" : ""}`}
    >
      {armed ? confirm : label}
    </button>
  );
}

/** Tabs kept in the address, so a reload or a shared link opens the same one. */
export function Tabs<T extends string>({
  tabs,
  value,
  onChange,
  label,
}: {
  tabs: { id: T; label: string; count?: number }[];
  value: T;
  onChange: (id: T) => void;
  label: string;
}) {
  return (
    <div role="tablist" aria-label={label} className="flex gap-1 overflow-x-auto border-b border-rule">
      {tabs.map((tab) => {
        const active = tab.id === value;
        return (
          <button
            key={tab.id}
            type="button"
            role="tab"
            aria-selected={active}
            onClick={() => onChange(tab.id)}
            className={`-mb-px flex min-h-10 shrink-0 items-center gap-1.5 border-b-2 px-3 text-[13.5px] font-medium transition-colors lg:min-h-9 ${
              active ? "border-ink text-ink" : "border-transparent text-ink-3 hover:text-ink"
            }`}
          >
            {tab.label}
            {tab.count !== undefined && <span className="text-[12px] tabular-nums text-ink-4">{tab.count}</span>}
          </button>
        );
      })}
    </div>
  );
}

/** A small popover anchored to its trigger, closed by a click outside or Escape. */
export function usePopover() {
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);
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
  return { open, setOpen, box };
}

/** A labelled field in a form, label above, hint below. */
export function Field({
  label,
  htmlFor,
  hint,
  children,
  className = "",
}: {
  label: string;
  htmlFor?: string;
  hint?: string;
  children: ReactNode;
  className?: string;
}) {
  return (
    <div className={className}>
      <label htmlFor={htmlFor} className="block text-[12.5px] font-medium text-ink-3">
        {label}
      </label>
      <div className="mt-1">{children}</div>
      {hint && <p className="mt-1 text-[12px] leading-snug text-ink-4">{hint}</p>}
    </div>
  );
}

/* ------------------------------------------------------------------------
   Dates.
   ------------------------------------------------------------------------ */

/** Today as `YYYY-MM-DD` in the viewer's own time zone. */
export function today(): string {
  const now = new Date();
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

/** `2026-10-05` as "Mon 5 Oct", with the year only when it isn't this one. */
export function formatDate(iso: string | null): string {
  if (!iso) return "";
  const date = new Date(`${iso}T00:00:00`);
  if (Number.isNaN(date.getTime())) return iso;
  const sameYear = date.getFullYear() === new Date().getFullYear();
  return date.toLocaleDateString(undefined, {
    weekday: "short",
    day: "numeric",
    month: "short",
    ...(sameYear ? {} : { year: "numeric" }),
  });
}

export function plural(n: number, one: string, many = `${one}s`): string {
  return `${n} ${n === 1 ? one : many}`;
}

/** A UTC timestamp from the server as "just now", "5 min ago", "3 days ago", or a date. */
export function relativeTime(iso: string | null): string {
  if (!iso) return "never";
  const then = new Date(iso).getTime();
  if (Number.isNaN(then)) return iso;
  const seconds = Math.max(0, (Date.now() - then) / 1000);
  if (seconds < 60) return "just now";
  if (seconds < 3600) return `${Math.floor(seconds / 60)} min ago`;
  if (seconds < 86400) return plural(Math.floor(seconds / 3600), "hour") + " ago";
  if (seconds < 86400 * 14) return plural(Math.floor(seconds / 86400), "day") + " ago";
  return new Date(iso).toLocaleDateString(undefined, { day: "numeric", month: "short" });
}

/* ------------------------------------------------------------------------
   Progress.
   ------------------------------------------------------------------------ */

const STATE_LABEL: Record<ProgressState, string> = {
  not_started: "Not started",
  in_progress: "In progress",
  completed: "Done",
};
const STATE_COLOUR: Record<ProgressState, string> = {
  not_started: "var(--ink-4)",
  in_progress: "var(--accent)",
  completed: "var(--good)",
};

/** A thin bar for a percentage, with the number beside it unless `bare`. */
export function ProgressBar({
  percent,
  state,
  bare = false,
  className = "",
}: {
  percent: number;
  state?: ProgressState;
  bare?: boolean;
  className?: string;
}) {
  const value = Math.max(0, Math.min(100, Math.round(percent)));
  const colour = STATE_COLOUR[state ?? (value >= 100 ? "completed" : value > 0 ? "in_progress" : "not_started")];
  return (
    <div className={`flex items-center gap-2 ${className}`}>
      <div
        role="progressbar"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={value}
        aria-label={`${value}% done`}
        className="h-1.5 min-w-12 flex-1 overflow-hidden rounded-full bg-sunk shadow-[inset_0_0_0_1px_var(--rule)]"
      >
        <div className="h-full rounded-full transition-[width] duration-300" style={{ width: `${value}%`, background: colour }} />
      </div>
      {!bare && <span className="w-9 shrink-0 text-right text-[12px] tabular-nums text-ink-3">{value}%</span>}
    </div>
  );
}

/** Not started, in progress, or done, with a flag when the student asked for help. */
export function ProgressChip({ state, needsHelp = false }: { state: ProgressState; needsHelp?: boolean }) {
  const colour = needsHelp ? "var(--bad)" : STATE_COLOUR[state];
  return (
    <span
      className="inline-flex h-5 items-center rounded-full px-2 text-[11.5px] font-medium whitespace-nowrap"
      style={{
        color: colour,
        background: `color-mix(in oklab, ${colour} 10%, transparent)`,
        boxShadow: `inset 0 0 0 1px color-mix(in oklab, ${colour} 30%, transparent)`,
      }}
    >
      {needsHelp ? "Needs help" : STATE_LABEL[state]}
    </span>
  );
}

/* ------------------------------------------------------------------------
   Icons.
   ------------------------------------------------------------------------ */

export function ArrowUpIcon() {
  return (
    <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden>
      <path d="M6 9.5v-7M3 5.2 6 2.2l3 3" stroke="currentColor" strokeWidth="1.4" fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export function ArrowDownIcon() {
  return (
    <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden>
      <path d="M6 2.5v7M3 6.8l3 3 3-3" stroke="currentColor" strokeWidth="1.4" fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export function GripIcon() {
  return (
    <svg width="10" height="14" viewBox="0 0 10 14" aria-hidden>
      {[3, 7, 11].map((y) => (
        <g key={y}>
          <circle cx="3" cy={y} r="1.1" fill="currentColor" />
          <circle cx="7" cy={y} r="1.1" fill="currentColor" />
        </g>
      ))}
    </svg>
  );
}

export function MoreIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden>
      <circle cx="3" cy="7" r="1.2" fill="currentColor" />
      <circle cx="7" cy="7" r="1.2" fill="currentColor" />
      <circle cx="11" cy="7" r="1.2" fill="currentColor" />
    </svg>
  );
}

export function Tick({ className = "" }: { className?: string }) {
  return (
    <svg width="11" height="11" viewBox="0 0 10 10" aria-hidden className={className}>
      <path d="M2 5.2 4.1 7.3 8 3" stroke="currentColor" strokeWidth="1.6" fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export function Chevron({ open }: { open: boolean }) {
  return (
    <svg
      width="12"
      height="12"
      viewBox="0 0 12 12"
      aria-hidden
      className={`shrink-0 text-ink-4 transition-transform ${open ? "rotate-180" : ""}`}
    >
      <path d="M3 4.5 6 7.5 9 4.5" stroke="currentColor" strokeWidth="1.4" fill="none" strokeLinecap="round" />
    </svg>
  );
}
