import { useCallback, useEffect, useState } from "react";
import { Link, Navigate, Route, Routes, useLocation } from "react-router-dom";

import Mark from "./components/Mark";
import Search from "./components/Search";
import Sidebar from "./components/Sidebar";
import TierSwitch from "./components/TierSwitch";
import ChapterPage from "./pages/ChapterPage";
import Contents from "./pages/Contents";
import { api, type Part, type Tier, type TierInfo } from "./lib/api";
import { loadRead, loadTier, saveRead, saveTier, type ReadMap } from "./lib/progress";

const COLLAPSED_KEY = "stats.sidebar.collapsed";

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

  // The tier is the one piece of reader state worth keeping, and it is also
  // what paints the interface, so it goes on the document element where the
  // CSS variables can see it.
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

  return (
    <div className="flex h-full flex-col">
      <header className="z-40 flex shrink-0 items-center gap-2 border-b border-ink-800 bg-ink-900/85 px-3 py-2 backdrop-blur-md">
        <button
          type="button"
          onClick={() => setMenuOpen((v) => !v)}
          aria-label={menuOpen ? "Hide the contents" : "Show the contents"}
          aria-expanded={menuOpen}
          className="flex size-10 items-center justify-center rounded-md text-ink-400 transition hover:bg-ink-850 hover:text-ink-200 lg:hidden"
        >
          <MenuIcon />
        </button>

        <button
          type="button"
          onClick={() => setCollapsed((v) => !v)}
          aria-label={collapsed ? "Show the contents" : "Hide the contents"}
          aria-expanded={!collapsed}
          title={`${collapsed ? "Show" : "Hide"} the contents (Cmd or Ctrl with B)`}
          className="hidden rounded-md p-1.5 text-ink-400 transition hover:bg-ink-850 hover:text-ink-200 lg:block"
        >
          <PanelIcon open={!collapsed} />
        </button>

        <Link
          to="/"
          className="flex min-h-10 items-center gap-2 rounded-md py-0.5 pr-1.5 transition hover:opacity-85 lg:min-h-0"
        >
          <span className="flex size-6 items-center justify-center rounded-md bg-ink-850 ring-1 ring-ink-800">
            <Mark size={14} />
          </span>
          <span className="text-[13px] font-medium tracking-tight text-ink-100">
            Statistics
          </span>
        </Link>

        <div className="flex-1" />

        <button
          type="button"
          onClick={() => setSearchOpen(true)}
          aria-label="Search the book"
          className="flex items-center gap-2 rounded-md border border-ink-800 bg-ink-850 px-2.5 py-1.5 text-ink-500 transition hover:border-ink-700 hover:text-ink-300"
        >
          <svg width="13" height="13" viewBox="0 0 12 12" aria-hidden>
            <circle cx="5" cy="5" r="3.4" stroke="currentColor" strokeWidth="1.3" fill="none" />
            <path d="M7.6 7.6 10.5 10.5" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" />
          </svg>
          <span className="hidden text-[12px] sm:block">Search</span>
          <kbd className="hidden rounded border border-ink-700 px-1 font-mono text-[9.5px] md:block">
            ⌘K
          </kbd>
        </button>

        <div className="hidden sm:block">
          <TierSwitch tier={tier} onChange={setTier} info={tierInfo} />
        </div>
      </header>

      <div className="flex min-h-0 flex-1">
        <Sidebar
          parts={parts}
          read={read}
          tier={tier}
          open={menuOpen}
          collapsed={collapsed}
          onClose={() => setMenuOpen(false)}
          onCollapse={() => setCollapsed(true)}
        />

        <main className="flex min-h-0 min-w-0 flex-1 flex-col">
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
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>

      <Search
        open={searchOpen}
        onClose={() => setSearchOpen(false)}
        onPick={(_slug, pickedTier) => {
          if (pickedTier) setTier(pickedTier);
        }}
      />
    </div>
  );
}

function MenuIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden>
      <path
        d="M2 4h12M2 8h12M2 12h12"
        stroke="currentColor"
        strokeWidth="1.5"
        strokeLinecap="round"
      />
    </svg>
  );
}

/** A pane outline whose left column fills in when the contents are showing. */
function PanelIcon({ open }: { open: boolean }) {
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden>
      <rect
        x="1.75"
        y="2.75"
        width="12.5"
        height="10.5"
        rx="2"
        stroke="currentColor"
        strokeWidth="1.4"
      />
      <path d="M6.25 3v10" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
      {open && <rect x="2.5" y="3.5" width="3" height="9" rx="1" fill="currentColor" />}
    </svg>
  );
}
