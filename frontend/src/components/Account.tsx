import { useEffect, useRef, useState } from "react";
import { Link, useLocation } from "react-router-dom";

import { roleLabel, safeNext, useAuth } from "../lib/auth";

/**
 * The header's account control: a central sign-in link for signed-out
 * readers, or a menu with the ways to their dashboard, lessons, slides, and
 * account.
 */
export default function Account() {
  const { user, loading, available, signOut } = useAuth();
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

  if (loading || (!user && !available)) return null;

  if (!user) {
    const onAuthPage = /^\/signin(\/|$)/.test(location.pathname);
    const next = safeNext(`${location.pathname}${location.search}`, "/");
    // A sign-in comes back to the same page. On the home page, that's the
    // dashboard, which is what someone signing in there came for.
    const target = next;
    return (
      <Link
        to={onAuthPage ? "/signin" : `/signin?next=${encodeURIComponent(target)}`}
        aria-label="Sign in"
        className="flex min-h-10 items-center gap-1.5 rounded-md px-2 text-[13px] font-medium text-ink-3 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_6%,transparent)] hover:text-ink lg:min-h-8"
      >
        <PersonIcon />
        <span className="hidden sm:inline">Sign in</span>
      </Link>
    );
  }

  const initial = (user.name || user.username || "?").trim().charAt(0).toUpperCase();
  const teacher = user.role === "teacher";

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
        <div role="menu" className="menu fade-in absolute right-0 top-[calc(100%+6px)] z-50 w-60 max-w-[calc(100vw-1.5rem)]">
          <div className="px-2.5 pb-2 pt-1.5">
            <p className="truncate text-[13px] font-medium text-ink">{user.name || user.username}</p>
            <p className="truncate text-[12px] text-ink-3">
              {roleLabel(user)}
              {user.email ? ` · ${user.email}` : user.username ? ` · ${user.username}` : ""}
            </p>
          </div>
          <div className="border-t border-rule pt-1">
            <MenuLink to="/" label="Home" onPick={() => setOpen(false)} />
            {teacher ? (
              <>
                <MenuLink to="/teach/book" label="Teaching book" onPick={() => setOpen(false)} />
                <MenuLink to="/teach" label="Lessons" onPick={() => setOpen(false)} />
              </>
            ) : (
              <>
                <MenuLink to="/course" label="My course" onPick={() => setOpen(false)} />
                <MenuLink to="/learn" label="My lessons" onPick={() => setOpen(false)} />
              </>
            )}
            <MenuLink to="/lectures" label="Lectures" onPick={() => setOpen(false)} />
            <MenuLink to="/lectures?tier=advanced" label="Advanced lectures" onPick={() => setOpen(false)} />
            <MenuLink to="/account" label="Account" onPick={() => setOpen(false)} />
          </div>
          <div className="mt-1 border-t border-rule pt-1">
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

function MenuLink({ to, label, onPick }: { to: string; label: string; onPick: () => void }) {
  const location = useLocation();
  const current = location.pathname === to || location.pathname.startsWith(`${to}/`);
  return (
    <Link to={to} role="menuitem" aria-current={current ? "true" : undefined} className="menu-item" onClick={onPick}>
      {label}
    </Link>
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
