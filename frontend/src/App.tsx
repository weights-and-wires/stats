import { Suspense, lazy, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Link, Navigate, Route, Routes, useLocation, useParams } from "react-router-dom";

import Account, { SigninNotice } from "./components/Account";
import DownloadBook from "./components/DownloadBook";
import ImpersonationBanner from "./components/ImpersonationBanner";
import Mark from "./components/Mark";
import Search from "./components/Search";
import Sidebar from "./components/Sidebar";
import TierSwitch from "./components/TierSwitch";
import ChapterPage from "./pages/ChapterPage";
import Contents from "./pages/Contents";
import CourseSidebar from "./pages/course/CourseSidebar";
import { useCourse } from "./pages/course/useCourse";
import { api, type Part, type Tier, type TierInfo } from "./lib/api";
import { isApproved, signInPath, useAuth } from "./lib/auth";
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
const Home = lazy(() => import("./pages/home/Home"));
const CourseHome = lazy(() => import("./pages/course/CourseHome"));
const CourseChapter = lazy(() => import("./pages/course/CourseChapter"));
// The teacher's book view. Its pages live in pages/teach/book/.
const TeachBook = lazy(() => import("./pages/teach/book/TeachBook"));
const Landing = lazy(() => import("./pages/home/Landing"));
const Waiting = lazy(() => import("./pages/home/Waiting"));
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
  const [partsLoaded, setPartsLoaded] = useState(false);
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
  const { user, loading } = useAuth();
  // The book is private: only an approved account gets any of it, and a
  // student gets only the chapters their teacher opened for them.
  const approved = isApproved(user);
  const { course } = useCourse();
  const shared = useMemo(() => new Set((course?.chapters ?? []).map((chapter) => chapter.slug)), [course]);

  useEffect(() => {
    setParts([]);
    setPartsLoaded(false);
    if (!approved) return;
    let live = true;
    api
      .chapters()
      .then((body) => {
        if (!live) return;
        setParts(body.parts);
        setTierInfo(body.tiers);
        setPartsLoaded(true);
      })
      .catch(() => undefined);
    return () => {
      live = false;
    };
  }, [approved, user?.id]);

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

  if (loading) {
    return (
      <div className="flex h-full items-center justify-center bg-canvas text-[13px] text-ink-4" aria-busy="true">
        Loading…
      </div>
    );
  }
  if (!approved) return <Gate />;

  const path = location.pathname;
  // The book and a student's course are the two places with a contents
  // sidebar. Every other page, the home page included, goes without it.
  const inBook = path === "/book" || path.startsWith("/book/");
  const inCourse = path === "/course" || path.startsWith("/course/");
  const withContents = inBook || inCourse;

  return (
    <div className="flex h-full flex-col bg-canvas">
      <ImpersonationBanner />
      <header className="z-40 flex h-12 shrink-0 items-center gap-1 border-b border-rule bg-chrome px-2 lg:h-11">
        {withContents && (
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
          aria-label="Statistics, home"
        >
          <Mark size={20} />
          {/* A phone needs the room for the section menu. */}
          <span className="hidden font-serif text-[15.5px] font-semibold tracking-tight text-ink min-[400px]:inline">
            Statistics
          </span>
        </Link>

        <PrimaryNav pathname={path} search={location.search} role={user?.role ?? null} />

        <div className="flex-1" />

        {path === "/book" && (
          <div className="mr-1.5 hidden xl:block">
            <TierSwitch tier={tier} onChange={setTier} info={tierInfo} />
          </div>
        )}

        <a
          href="https://stat-grind.vercel.app/problems"
          target="_blank"
          rel="noreferrer"
          className="mr-1 hidden min-h-8 items-center rounded-md px-2.5 text-[13px] font-medium text-accent shadow-[inset_0_0_0_1px_var(--rule-strong)] transition-colors hover:bg-raise lg:flex"
        >
          Practice
        </a>

        <button
          type="button"
          onClick={() => setSearchOpen(true)}
          aria-label="Search the book"
          title="Search the book (Cmd or Ctrl with K)"
          className="flex min-h-10 items-center gap-2 rounded-md px-2 text-ink-3 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_6%,transparent)] hover:text-ink lg:min-h-8 lg:min-w-44 lg:bg-raise lg:shadow-[inset_0_0_0_1px_var(--rule-strong)] lg:hover:bg-raise lg:hover:shadow-[inset_0_0_0_1px_var(--ink-4)]"
        >
          <svg width="14" height="14" viewBox="0 0 12 12" aria-hidden>
            <circle cx="5" cy="5" r="3.4" stroke="currentColor" strokeWidth="1.2" fill="none" />
            <path d="M7.6 7.6 10.5 10.5" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" />
          </svg>
          <span className="hidden flex-1 text-left text-[13px] text-ink-4 lg:block">Search</span>
          <span className="kbd hidden lg:inline-flex">⌘K</span>
        </button>

        {user?.role === "teacher" && <DownloadBook tier={tier} />}
        <AppearanceMenu />
        <Account />
      </header>

      <div className="flex min-h-0 flex-1">
        {inBook && (
          <Sidebar
            parts={parts}
            read={read}
            tier={tier}
            open={menuOpen}
            collapsed={collapsed}
            onClose={() => setMenuOpen(false)}
            onCollapse={() => setCollapsed(true)}
            shared={shared}
          />
        )}
        {inCourse && user?.role === "student" && (
          <CourseSidebar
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
                element={<Home parts={parts} tier={tier} onTier={setTier} tierInfo={tierInfo} read={read} />}
              />
              <Route
                path="/book"
                element={
                  <Contents parts={parts} tier={tier} onTier={setTier} tierInfo={tierInfo} read={read} loaded={partsLoaded} />
                }
              />
              <Route
                path="/book/:slug"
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
              {/* The book lived at /chapters, and the dashboard at /dashboard, before /. */}
              <Route path="/chapters" element={<Navigate to="/book" replace />} />
              <Route path="/chapters/:slug" element={<ChapterRedirect />} />
              <Route path="/dashboard" element={<Navigate to="/" replace />} />
              <Route path="/course" element={<CourseHome />} />
              <Route path="/course/:slug" element={<CourseChapter />} />
              <Route path="/teach/book" element={<TeachBook />} />
              <Route path="/teach/book/:slug" element={<TeachBook />} />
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
 * Everything someone without an approved account can reach. Signed out, that
 * is the landing page and the pages for signing in, registering, and joining
 * with a code; any other address asks them to sign in and comes back after.
 * Signed in but waiting, it is the waiting page, their account, and joining.
 */
function Gate() {
  const { user } = useAuth();
  const location = useLocation();
  const next = `${location.pathname}${location.search}${location.hash}`;
  return (
    <div className="flex h-full flex-col bg-canvas">
      <header className="z-40 flex h-12 shrink-0 items-center gap-1 border-b border-rule bg-chrome px-2 lg:h-11">
        <Link
          to="/"
          className="ml-1 flex min-h-10 items-center gap-2 rounded-md px-1.5 transition-opacity hover:opacity-80 lg:min-h-8"
          aria-label="Statistics, home"
        >
          <Mark size={20} />
          <span className="font-serif text-[15.5px] font-semibold tracking-tight text-ink">Statistics</span>
        </Link>
        <div className="flex-1" />
        <AppearanceMenu />
        <Account />
      </header>
      <main className="flex min-h-0 min-w-0 flex-1 flex-col">
        <Suspense
          fallback={
            <div className="flex flex-1 items-center justify-center text-[13px] text-ink-4" aria-busy="true">
              Loading…
            </div>
          }
        >
          {user ? (
            <Routes>
              <Route path="/account" element={<AccountPage />} />
              <Route path="/join/:code" element={<Join />} />
              <Route path="*" element={<Waiting />} />
            </Routes>
          ) : (
            <Routes>
              <Route path="/" element={<Landing />} />
              <Route path="/signin" element={<SignIn />} />
              <Route path="/register" element={<Register />} />
              <Route path="/join/:code" element={<Join />} />
              <Route path="*" element={<Navigate to={signInPath(next)} replace />} />
            </Routes>
          )}
        </Suspense>
      </main>
      <SigninNotice />
    </div>
  );
}

/** An old `/chapters/SLUG` link, sent on to the same chapter under `/book`, query and hash kept. */
function ChapterRedirect() {
  const { slug = "" } = useParams();
  const { search, hash } = useLocation();
  return <Navigate to={`/book/${slug}${search}${hash}`} replace />;
}

type Section = { to: string; label: string; current: (path: string, search: string) => boolean };

const starts = (...prefixes: string[]) => (path: string) =>
  prefixes.some((prefix) => path === prefix || path.startsWith(`${prefix}/`));

/** The header's sections for each role: Home and Book for everyone, then the role's own place. */
function sectionsFor(role: "teacher" | "student" | null): Section[] {
  const home: Section = { to: "/", label: "Home", current: (path) => path === "/" };
  const book: Section = { to: "/book", label: "Book", current: starts("/book") };
  // The advanced lectures are the lectures page filtered to them, so each of
  // the two sections claims the page only with its own filter.
  const advancedOnly = (path: string, search: string) =>
    starts("/lectures")(path) && new URLSearchParams(search).get("tier") === "advanced";
  const lectures: Section = {
    to: "/lectures",
    label: "Lectures",
    current: (path, search) => starts("/lectures")(path) && !advancedOnly(path, search),
  };
  const advanced: Section = { to: "/lectures?tier=advanced", label: "Advanced lectures", current: advancedOnly };
  if (role === "student") {
    return [home, book, { to: "/course", label: "My course", current: starts("/course", "/learn") }, lectures, advanced];
  }
  if (role === "teacher") {
    return [home, book, { to: "/teach", label: "Teach", current: starts("/teach") }, lectures, advanced];
  }
  return [home, book, lectures, advanced];
}

/**
 * The header's primary navigation. A wide screen shows every section side by
 * side; a narrow one shows the current section as a button that opens the
 * rest, so the header never wraps.
 */
function PrimaryNav({ pathname, search, role }: { pathname: string; search: string; role: "teacher" | "student" | null }) {
  const sections = sectionsFor(role);
  const here = sections.find((section) => section.current(pathname, search));
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);

  useEffect(() => setOpen(false), [pathname, search]);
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
    <>
      <nav aria-label="Sections" className="ml-2 hidden items-center gap-0.5 md:flex">
        {sections.map((section) => {
          const current = section.current(pathname, search);
          return (
            <Link
              key={section.to}
              to={section.to}
              aria-current={current ? "page" : undefined}
              className={`rounded-md px-2.5 py-1 text-[13px] font-medium transition-colors ${
                current
                  ? "bg-[color-mix(in_oklab,var(--ink)_7%,transparent)] text-ink"
                  : "text-ink-3 hover:bg-[color-mix(in_oklab,var(--ink)_5%,transparent)] hover:text-ink"
              }`}
            >
              {section.label}
            </Link>
          );
        })}
      </nav>

      <div ref={box} className="relative ml-1 md:hidden">
        <button
          type="button"
          onClick={() => setOpen((v) => !v)}
          aria-expanded={open}
          aria-haspopup="menu"
          aria-label={`Sections${here ? `, now ${here.label}` : ""}`}
          className="flex min-h-9 items-center gap-1 rounded-md px-2.5 text-[13px] font-medium text-ink shadow-[inset_0_0_0_1px_var(--rule-strong)]"
        >
          {here?.label ?? "Menu"}
          <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden className={`text-ink-4 transition-transform ${open ? "rotate-180" : ""}`}>
            <path d="M3 4.5 6 7.5 9 4.5" stroke="currentColor" strokeWidth="1.4" fill="none" strokeLinecap="round" />
          </svg>
        </button>
        {open && (
          <div role="menu" className="menu fade-in absolute left-0 top-[calc(100%+6px)] z-50 w-48">
            {sections.map((section) => (
              <Link
                key={section.to}
                to={section.to}
                role="menuitem"
                aria-current={section.current(pathname, search) ? "page" : undefined}
                className="menu-item"
              >
                <span className="w-3 text-accent" aria-hidden>
                  {section.current(pathname, search) ? "✓" : ""}
                </span>
                {section.label}
              </Link>
            ))}
          </div>
        )}
      </div>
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
