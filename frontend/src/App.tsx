import { Suspense, lazy, useCallback, useEffect, useRef, useState } from "react";
import { Link, Navigate, Route, Routes, useLocation } from "react-router-dom";

import Account, { SigninNotice } from "./components/Account";
import DownloadBook from "./components/DownloadBook";
import Mark from "./components/Mark";
import Search from "./components/Search";
import Sidebar from "./components/Sidebar";
import TierSwitch from "./components/TierSwitch";
import ChapterPage from "./pages/ChapterPage";
import Contents from "./pages/Contents";
import { api, type Part, type Tier, type TierInfo } from "./lib/api";
import { useAuth } from "./lib/auth";
import { loadRead, loadTier, saveRead, saveTier, type ReadMap } from "./lib/progress";
import { useTheme, type ThemeMode } from "./lib/theme";

const COLLAPSED_KEY = "stats.sidebar.collapsed";

// The teaching pages load only when someone opens them, so a reader who never
// signs in downloads none of their code.
const TeachHome = lazy(() => import("./pages/teach/TeachHome"));
const ClassPlanner = lazy(() => import("./pages/teach/ClassPlanner"));
const LessonEditor = lazy(() => import("./pages/teach/LessonEditor"));
const LearnHome = lazy(() => import("./pages/learn/LearnHome"));
const LearnLesson = lazy(() => import("./pages/learn/LearnLesson"));
const NewLesson = lazy(() => import("./pages/teach/NewLesson"));
const Students = lazy(() => import("./pages/teach/Students"));
const StudentDetail = lazy(() => import("./pages/teach/StudentDetail"));
const Dashboard = lazy(() => import("./pages/dashboard/Dashboard"));
const SignIn = lazy(() => import("./pages/auth/SignIn"));
const Register = lazy(() => import("./pages/auth/Register"));
const Join = lazy(() => import("./pages/auth/Join"));
const AccountPage = lazy(() => import("./pages/AccountPage"));
const SlidesIndex = lazy(() => import("./pages/SlidesIndex"));

function rememberedCollapse(): boolean {
  try {
    return window.localStorage.getItem(COLLAPSED_KEY) === "1";
  } catch {
    return false;
  }
}

export default function App() {
  const [parts, setParts] = useState<Part[]>([]);
  const [tierInfo, setTierInfo] = useState<TierInfo[]>([]);
  const [tier, setTier] = useState<Tier>(loadTier);
  const [read, setRead] = useState<ReadMap>(loadRead);
  const [menuOpen, setMenuOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  // `menuOpen` drives the drawer on a narrow screen. `collapsed` hides the
  // contents on a wide one, which a reader wants once they are deep in a
  // chapter.
  const [collapsed, setCollapsed] = useState(rememberedCollapse);
  const location = useLocation();
  const { user } = useAuth();

  useEffect(() => {
    api
      .chapters()
      .then((body) => {
        setParts(body.parts);
        setTierInfo(body.tiers);
      })
      .catch(() => undefined);
  }, []);

  useEffect(() => setMenuOpen(false), [location.pathname]);

  // The tier is the one piece of reader state worth keeping. It goes on the
  // document element so the demos and the level markers can draw in it.
  useEffect(() => {
    document.documentElement.setAttribute("data-tier", tier);
    saveTier(tier);
  }, [tier]);

  useEffect(() => {
    try {
      window.localStorage.setItem(COLLAPSED_KEY, collapsed ? "1" : "0");
    } catch {
      // Storage being off only costs the reader their sidebar state.
    }
  }, [collapsed]);

  // Cmd or Ctrl with B shows and hides the contents. Cmd or Ctrl with K opens
  // search, and so does a bare slash when the reader is not in a field.
  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      const target = event.target as HTMLElement | null;
      const typing =
        target?.tagName === "INPUT" ||
        target?.tagName === "TEXTAREA" ||
        target?.isContentEditable;

      if ((event.metaKey || event.ctrlKey) && !event.altKey) {
        if (event.key === "b" || event.key === "B") {
          event.preventDefault();
          setCollapsed((v) => !v);
          setMenuOpen(false);
          return;
        }
        if (event.key === "k" || event.key === "K") {
          event.preventDefault();
          setSearchOpen(true);
          return;
        }
      }
      if (event.key === "/" && !typing) {
        event.preventDefault();
        setSearchOpen(true);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const markRead = useCallback((slug: string, at: Tier | null) => {
    setRead((current) => {
      const next = { ...current };
      if (at) next[slug] = at;
      else delete next[slug];
      saveRead(next);
      return next;
    });
  }, []);

  const isRead = useCallback((slug: string) => read[slug], [read]);

  const onChapter = location.pathname.startsWith("/chapters/");
  // A teacher's or a student's own pages are not part of the book, so they
  // go without the contents and the reading-level switch.
  const workspace = /^\/(teach|learn|dashboard|signin|register|join|account|slides|lectures)(\/|$)/.test(location.pathname);

  return (
    <div className="flex h-full flex-col bg-canvas">
      <header className="z-40 flex h-12 shrink-0 items-center gap-1 border-b border-rule bg-chrome px-2 lg:h-11">
        {!workspace && (
          <>
            <button
              type="button"
              onClick={() => setMenuOpen((v) => !v)}
              aria-label={menuOpen ? "Hide the contents" : "Show the contents"}
              aria-expanded={menuOpen}
              className="icon-btn lg:hidden"
            >
              <MenuIcon />
            </button>

            <button
              type="button"
              onClick={() => setCollapsed((v) => !v)}
              aria-label={collapsed ? "Show the contents" : "Hide the contents"}
              aria-expanded={!collapsed}
              title={`${collapsed ? "Show" : "Hide"} the contents (Cmd or Ctrl with B)`}
              className="icon-btn hidden lg:inline-flex"
            >
              <PanelIcon open={!collapsed} />
            </button>
          </>
        )}

        <Link
          to="/"
          className="ml-1 flex min-h-10 items-center gap-2 rounded-md px-1.5 transition-opacity hover:opacity-80 lg:min-h-8"
          aria-label="Statistics, book contents"
        >
          <Mark size={20} />
          {/* A signed-in phone needs the room for the Dashboard link. */}
          <span
            className={`font-serif text-[15.5px] font-semibold tracking-tight text-ink ${user ? "hidden min-[420px]:inline" : ""}`}
          >
            Statistics
          </span>
        </Link>

        {(onChapter || workspace) && (
          <Link
            to="/"
            className={`ml-1 hidden rounded-md px-2 py-1 text-[13px] text-ink-3 transition-colors hover:text-ink sm:block ${user ? "lg:hidden" : ""}`}
          >
            Contents
          </Link>
        )}

        {user && <SignedInNav pathname={location.pathname} wide={!onChapter && !workspace ? "xl" : "lg"} />}

        <div className="flex-1" />

        {!onChapter && !workspace && (
          <div className="mr-1.5 hidden md:block">
            <TierSwitch tier={tier} onChange={setTier} info={tierInfo} />
          </div>
        )}

        <a
          href="https://stat-grind.vercel.app/problems"
          target="_blank"
          rel="noreferrer"
          className="mr-1 hidden min-h-8 items-center rounded-md px-2.5 text-[13px] font-medium text-accent shadow-[inset_0_0_0_1px_var(--rule-strong)] transition-colors hover:bg-raise sm:flex"
        >
          Practice
        </a>

        <button
          type="button"
          onClick={() => setSearchOpen(true)}
          aria-label="Search the book"
          title="Search the book (Cmd or Ctrl with K)"
          className="flex min-h-10 items-center gap-2 rounded-md px-2 text-ink-3 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_6%,transparent)] hover:text-ink sm:min-w-44 sm:bg-raise sm:shadow-[inset_0_0_0_1px_var(--rule-strong)] sm:hover:bg-raise sm:hover:shadow-[inset_0_0_0_1px_var(--ink-4)] lg:min-h-8"
        >
          <svg width="14" height="14" viewBox="0 0 12 12" aria-hidden>
            <circle cx="5" cy="5" r="3.4" stroke="currentColor" strokeWidth="1.2" fill="none" />
            <path d="M7.6 7.6 10.5 10.5" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" />
          </svg>
          <span className="hidden flex-1 text-left text-[13px] text-ink-4 sm:block">Search</span>
          <span className="kbd hidden md:inline-flex">⌘K</span>
        </button>

        <DownloadBook tier={tier} />
        <AppearanceMenu />
        <Account />
      </header>

      <div className="flex min-h-0 flex-1">
        {!workspace && (
          <Sidebar
            parts={parts}
            read={read}
            tier={tier}
            open={menuOpen}
            collapsed={collapsed}
            onClose={() => setMenuOpen(false)}
            onCollapse={() => setCollapsed(true)}
          />
        )}

        <main className="flex min-h-0 min-w-0 flex-1 flex-col">
          <Suspense
            fallback={
              <div className="flex flex-1 items-center justify-center text-[13px] text-ink-4" aria-busy="true">
                Loading…
              </div>
            }
          >
            <Routes>
              <Route
                path="/"
                element={
                  <Contents
                    parts={parts}
                    tier={tier}
                    onTier={setTier}
                    tierInfo={tierInfo}
                    read={read}
                  />
                }
              />
              <Route
                path="/chapters/:slug"
                element={
                  <ChapterPage
                    tier={tier}
                    onTier={setTier}
                    tierInfo={tierInfo}
                    isRead={isRead}
                    onRead={markRead}
                  />
                }
              />
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/signin" element={<SignIn />} />
              <Route path="/register" element={<Register />} />
              <Route path="/join/:code" element={<Join />} />
              <Route path="/account" element={<AccountPage />} />
              <Route path="/lectures" element={<SlidesIndex parts={parts} />} />
              <Route path="/slides" element={<Navigate to="/lectures" replace />} />
              <Route path="/teach" element={<TeachHome />} />
              <Route path="/teach/lessons/new" element={<NewLesson />} />
              <Route path="/teach/classes/:id" element={<ClassPlanner parts={parts} />} />
              <Route path="/teach/lessons/:id" element={<LessonEditor />} />
              <Route path="/teach/students" element={<Students />} />
              <Route path="/teach/students/:id" element={<StudentDetail />} />
              <Route path="/learn" element={<LearnHome />} />
              <Route path="/learn/lessons/:id" element={<LearnLesson />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </Suspense>
        </main>
      </div>

      <Search
        open={searchOpen}
        onClose={() => setSearchOpen(false)}
        onPick={(_slug, pickedTier) => {
          if (pickedTier) setTier(pickedTier);
        }}
      />

      <SigninNotice />
    </div>
  );
}

/**
 * The signed-in visitor's way around: a Dashboard link that's always in the
 * header, and on a wide screen, Dashboard, Book, and Slides side by side.
 * `wide` is the breakpoint where the full links fit next to the rest of the
 * header, which is later on the contents page because it has the level switch.
 */
function SignedInNav({ pathname, wide }: { pathname: string; wide: "lg" | "xl" }) {
  const links = [
    { to: "/dashboard", label: "Dashboard", current: pathname === "/dashboard" },
    { to: "/", label: "Book", current: pathname === "/" || pathname.startsWith("/chapters/") },
    { to: "/lectures", label: "Lectures", current: pathname === "/lectures" },
  ];
  const compact = wide === "xl" ? "md:hidden" : "lg:hidden";
  const full = wide === "xl" ? "hidden xl:flex" : "hidden lg:flex";
  return (
    <>
      <Link
        to="/dashboard"
        aria-current={pathname === "/dashboard" ? "page" : undefined}
        className={`ml-1 flex min-h-8 items-center rounded-md px-2.5 text-[13px] font-medium text-ink shadow-[inset_0_0_0_1px_var(--rule-strong)] transition-colors hover:bg-raise aria-[current=page]:bg-raise ${compact}`}
      >
        Dashboard
      </Link>
      <nav aria-label="Your pages" className={`ml-1 items-center gap-0.5 ${full}`}>
        {links.map((link) => (
          <Link
            key={link.to}
            to={link.to}
            aria-current={link.current ? "page" : undefined}
            className={`rounded-md px-2.5 py-1 text-[13px] font-medium transition-colors ${
              link.current
                ? "bg-[color-mix(in_oklab,var(--ink)_7%,transparent)] text-ink"
                : "text-ink-3 hover:bg-[color-mix(in_oklab,var(--ink)_5%,transparent)] hover:text-ink"
            }`}
          >
            {link.label}
          </Link>
        ))}
      </nav>
    </>
  );
}

const THEMES: { mode: ThemeMode; label: string }[] = [
  { mode: "system", label: "Match the system" },
  { mode: "light", label: "Light" },
  { mode: "dark", label: "Dark" },
];

/** Light, dark, or the system's choice, behind one small button. */
function AppearanceMenu() {
  const [open, setOpen] = useState(false);
  const { mode, resolved, setMode } = useTheme();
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

  return (
    <div ref={box} className="relative">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
        aria-haspopup="menu"
        aria-label="Appearance"
        title="Appearance"
        className="icon-btn"
      >
        {resolved === "dark" ? <MoonIcon /> : <SunIcon />}
      </button>

      {open && (
        <div role="menu" className="menu fade-in absolute right-0 top-[calc(100%+6px)] z-50 w-52">
          <p className="px-2.5 pb-1 pt-1.5 text-[11.5px] font-medium text-ink-3">Appearance</p>
          {THEMES.map((theme) => (
            <button
              key={theme.mode}
              type="button"
              role="menuitemradio"
              aria-checked={mode === theme.mode}
              onClick={() => {
                setMode(theme.mode);
                setOpen(false);
              }}
              className="menu-item"
            >
              <span className="w-3 text-accent" aria-hidden>
                {mode === theme.mode ? "✓" : ""}
              </span>
              {theme.label}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

function MenuIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden>
      <path d="M2.5 4.5h11M2.5 8h11M2.5 11.5h11" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
    </svg>
  );
}

/** A pane outline whose left column fills in when the contents are showing. */
function PanelIcon({ open }: { open: boolean }) {
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden>
      <rect x="1.75" y="2.75" width="12.5" height="10.5" rx="2" stroke="currentColor" strokeWidth="1.3" />
      <path d="M6.25 3v10" stroke="currentColor" strokeWidth="1.3" />
      {open && <rect x="2.5" y="3.5" width="3.1" height="9" rx="0.8" fill="currentColor" opacity="0.35" />}
    </svg>
  );
}

function SunIcon() {
  return (
    <svg width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden>
      <circle cx="8" cy="8" r="2.9" stroke="currentColor" strokeWidth="1.3" />
      <path
        d="M8 1.5v1.6M8 12.9v1.6M1.5 8h1.6M12.9 8h1.6M3.4 3.4l1.1 1.1M11.5 11.5l1.1 1.1M3.4 12.6l1.1-1.1M11.5 4.5l1.1-1.1"
        stroke="currentColor"
        strokeWidth="1.3"
        strokeLinecap="round"
      />
    </svg>
  );
}

function MoonIcon() {
  return (
    <svg width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden>
      <path
        d="M13.2 9.6A5.6 5.6 0 0 1 6.4 2.8a5.6 5.6 0 1 0 6.8 6.8Z"
        stroke="currentColor"
        strokeWidth="1.3"
        strokeLinejoin="round"
      />
    </svg>
  );
}
