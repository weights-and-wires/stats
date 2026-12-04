import { useEffect, useMemo, useState, type ReactNode } from "react";
import { Link, NavLink, useLocation } from "react-router-dom";

import { atLevel, chapterNumber, type Part, type Tier } from "../lib/api";
import { levelNumbers, splitPart } from "../lib/parts";
import type { ReadMap } from "../lib/progress";
import ReadMark from "./ReadMark";
import { LEVEL_NAME, LevelTag } from "./TierSwitch";

type Props = {
  parts: Part[];
  read: ReadMap;
  tier: Tier;
  /** Whether the narrow-screen drawer is showing. */
  open: boolean;
  /** Whether the wide-screen reader has hidden the list. */
  collapsed: boolean;
  onClose: () => void;
  onCollapse: () => void;
  /** Chapters a student's teachers shared with them, marked in the list. */
  shared?: Set<string>;
};

const SHUT_PARTS_KEY = "stats.sidebar.parts";

export default function Sidebar({
  parts,
  read,
  tier,
  open,
  collapsed,
  onClose,
  onCollapse,
  shared,
}: Props) {
  // The sidebar sits outside the routes, so the chapter comes from the address.
  const slug = /^\/book\/([^/?#]+)/.exec(useLocation().pathname)?.[1];
  const [shutParts, setShutParts] = useState<Set<string>>(() => {
    try {
      const raw = window.localStorage.getItem(SHUT_PARTS_KEY);
      return new Set<string>(raw ? (JSON.parse(raw) as string[]) : []);
    } catch {
      return new Set<string>();
    }
  });
  const [filter, setFilter] = useState("");

  useEffect(() => {
    try {
      window.localStorage.setItem(SHUT_PARTS_KEY, JSON.stringify([...shutParts]));
    } catch {
      // Storage being off only costs the reader their collapse state.
    }
  }, [shutParts]);

  const query = filter.trim().toLowerCase();
  // The list holds the chapters written at the reader's level, and the
  // chapter open on the page even when it isn't one of them.
  const atTier = useMemo(
    () =>
      parts
        .map((part) => ({
          ...part,
          chapters: part.chapters.filter((chapter) => atLevel(chapter, tier) || chapter.slug === slug),
        }))
        .filter((part) => part.chapters.length > 0),
    [parts, tier, slug],
  );
  const numbers = useMemo(() => levelNumbers(parts, tier), [parts, tier]);
  const shown = useMemo(() => {
    if (!query) return atTier;
    return atTier
      .map((part) => ({
        ...part,
        chapters: part.chapters.filter(
          (chapter) =>
            chapter.title.toLowerCase().includes(query) ||
            chapter.question.toLowerCase().includes(query) ||
            chapter.summary.toLowerCase().includes(query) ||
            chapter.slug.includes(query),
        ),
      }))
      .filter((part) => part.chapters.length > 0);
  }, [atTier, query]);

  // Progress counts the chapters at the reader's level, read at any level.
  const totals = useMemo(() => {
    const all = parts.flatMap((part) => part.chapters);
    const here = all.filter((c) => atLevel(c, tier));
    return { all: here.length, done: here.filter((c) => read[c.slug]).length, elsewhere: all.length - here.length };
  }, [parts, read, tier]);

  function toggle(part: string) {
    setShutParts((current) => {
      const next = new Set(current);
      if (next.has(part)) next.delete(part);
      else next.add(part);
      return next;
    });
  }

  return (
    <SidebarFrame
      label="Contents"
      title="Contents"
      count={`${totals.done} of ${totals.all} read`}
      share={totals.all ? totals.done / totals.all : 0}
      open={open}
      collapsed={collapsed}
      onClose={onClose}
      onCollapse={onCollapse}
      top={
        <>
          {shared && shared.size > 0 && (
            <Link
              to="/course"
              onClick={onClose}
              className="mt-3 flex items-center gap-2 rounded-md bg-raise px-2.5 py-2 text-[12.5px] text-ink-2 shadow-[inset_0_0_0_1px_var(--rule)] transition-shadow hover:shadow-[inset_0_0_0_1px_var(--rule-strong)]"
            >
              <SharedDot />
              <span className="min-w-0 flex-1">
                <span className="font-medium text-ink">My course</span> ·{" "}
                {shared.size === 1 ? "1 chapter" : `${shared.size} chapters`} shared with you
              </span>
              <span aria-hidden className="text-ink-4">
                →
              </span>
            </Link>
          )}
          <div className="relative mt-3">
            <svg
              width="13"
              height="13"
              viewBox="0 0 12 12"
              aria-hidden
              className="pointer-events-none absolute left-2.5 top-1/2 -translate-y-1/2 text-ink-4"
            >
              <circle cx="5" cy="5" r="3.4" stroke="currentColor" strokeWidth="1.2" fill="none" />
              <path d="M7.6 7.6 10.5 10.5" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" />
            </svg>
            <input
              type="search"
              value={filter}
              onChange={(event) => setFilter(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Escape") setFilter("");
              }}
              placeholder="Find a chapter"
              aria-label="Find a chapter"
              className="field py-1.5! pl-8!"
            />
          </div>
        </>
      }
    >
      <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain px-2 pb-4">
        {shown.map((part) => {
          const shut = shutParts.has(part.part) && !query;
          const { number, name } = splitPart(part.part);
          const counted = part.chapters.filter((c) => atLevel(c, tier));
          const done = counted.filter((c) => read[c.slug]).length;
          const complete = counted.length > 0 && done === counted.length;
          return (
            <section key={part.part} className="mt-2">
              <button
                type="button"
                onClick={() => toggle(part.part)}
                aria-expanded={!shut}
                className="group flex w-full items-baseline gap-2 rounded-md px-2 py-2 text-left transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_5%,transparent)] lg:py-1.5"
              >
                <span className="w-5 shrink-0 text-[11.5px] tabular-nums text-ink-4">
                  {number ? `${number}.` : ""}
                </span>
                <span className="min-w-0 flex-1 truncate font-label text-[14px] font-semibold tracking-[0.08em] text-ink-2 [font-variant:all-small-caps]">
                  {name}
                </span>
                <span className={`text-[11.5px] tabular-nums ${complete ? "text-good" : "text-ink-4"}`}>
                  {done}/{counted.length}
                </span>
                <svg
                  width="10"
                  height="10"
                  viewBox="0 0 10 10"
                  className={`shrink-0 self-center text-ink-4 transition-transform duration-150 ${shut ? "-rotate-90" : ""}`}
                  aria-hidden
                >
                  <path d="M2.5 3.75 5 6.25l2.5-2.5" stroke="currentColor" strokeWidth="1.3" fill="none" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </button>

              {!shut && (
                <ul className="mt-px space-y-px">
                  {part.chapters.map((chapter) => {
                    const current = slug === chapter.slug;
                    const minutes = chapter.minutes[tier];
                    const here = atLevel(chapter, tier);
                    return (
                      <li key={chapter.slug}>
                        <NavLink
                          to={`/book/${chapter.slug}`}
                          onClick={onClose}
                          aria-current={current ? "page" : undefined}
                          title={
                            minutes
                              ? `${minutes} min at this level`
                              : here
                                ? undefined
                                : `Not written at the ${LEVEL_NAME[tier]} level`
                          }
                          className={`flex items-start gap-2 rounded-md px-2 py-2 text-[13px] leading-snug transition-colors lg:py-[5px] ${
                            current
                              ? "font-semibold text-ink shadow-[inset_2px_0_0_var(--forest)]"
                              : "text-ink-2 hover:bg-[color-mix(in_oklab,var(--ink)_5%,transparent)] hover:text-ink"
                          }`}
                        >
                          <span className="w-5 shrink-0 pt-px text-[11.5px] tabular-nums text-ink-4">
                            {numbers.get(chapter.slug) ?? chapterNumber(chapter.slug)}
                          </span>
                          <span className="min-w-0 flex-1">
                            {chapter.title}
                            {chapter.dedicated && <LevelTag levels={chapter.levels} className="ml-1.5 align-[1px]" />}
                          </span>
                          {shared?.has(chapter.slug) && <SharedDot />}
                          <ReadMark readAt={read[chapter.slug]} className="mt-[3px]" />
                        </NavLink>
                      </li>
                    );
                  })}
                </ul>
              )}
            </section>
          );
        })}

        {shown.length === 0 && (
          <p className="px-3 py-8 text-center text-[13px] text-ink-3">
            No chapter matches “{filter.trim()}”.
          </p>
        )}

        {totals.elsewhere > 0 && (
          <Link
            to="/book?levels=all"
            onClick={onClose}
            className="mx-2 mt-4 block rounded-md px-2 py-2 text-[12.5px] leading-snug text-ink-3 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_5%,transparent)] hover:text-ink"
          >
            {totals.elsewhere === 1 ? "1 topic is" : `${totals.elsewhere} topics are`} written for other levels.{" "}
            <span className="text-accent">See every chapter</span>
          </Link>
        )}
      </div>
    </SidebarFrame>
  );
}

/** The mark for a chapter a student's teachers shared with them. */
export function SharedDot() {
  return (
    <span
      title="In your course"
      aria-label="In your course"
      role="img"
      className="mt-[5px] size-2 shrink-0 rounded-full bg-accent shadow-[0_0_0_2px_color-mix(in_oklab,var(--accent)_22%,transparent)]"
    />
  );
}

/**
 * The pane the book's contents and a student's course both sit in: a drawer
 * on a narrow screen, and a column the reader can hide on a wide one. It
 * carries a title, a count, a progress bar, whatever goes above the list, and
 * the list itself.
 */
export function SidebarFrame({
  label,
  title,
  count,
  share,
  open,
  collapsed,
  onClose,
  onCollapse,
  top,
  children,
}: {
  label: string;
  title: ReactNode;
  count: string;
  /** How much of the progress bar to fill, from 0 to 1. */
  share: number;
  open: boolean;
  collapsed: boolean;
  onClose: () => void;
  onCollapse: () => void;
  top?: ReactNode;
  children: ReactNode;
}) {
  // A hidden pane keeps its 18rem of content and loses its width, so the list
  // is clipped on the way out instead of reflowing into a narrower column.
  // `visibility: hidden` also takes the links out of the tab order.
  const drawer = open ? "visible translate-x-0 shadow-2xl" : "invisible -translate-x-full";
  const wide = collapsed
    ? "lg:invisible lg:w-0 lg:translate-x-0 lg:border-r-0"
    : "lg:visible lg:w-72 lg:translate-x-0";

  return (
    <>
      {open && (
        <button
          type="button"
          aria-label={`Close ${label.toLowerCase()}`}
          onClick={onClose}
          className="fixed inset-0 z-40 bg-black/30 lg:hidden"
        />
      )}

      <nav
        aria-label={label}
        className={`fixed inset-y-0 left-0 z-50 flex w-72 shrink-0 flex-col overflow-hidden border-r border-rule bg-chrome transition-[transform,width,visibility] duration-200 ease-out lg:static ${drawer} ${wide}`}
      >
        <div className="flex min-h-0 w-72 flex-1 flex-col">
          <div className="px-4 pb-3 pt-3.5">
            <div className="mb-2 flex items-center gap-2">
              <span className="min-w-0 flex-1 truncate text-[13px] font-semibold text-ink">{title}</span>
              <span className="shrink-0 text-[12px] tabular-nums text-ink-3">{count}</span>
              <button
                type="button"
                onClick={onCollapse}
                aria-label={`Hide ${label.toLowerCase()}`}
                title={`Hide ${label.toLowerCase()} (Cmd or Ctrl with B)`}
                className="icon-btn -mr-1.5 hidden size-7! lg:inline-flex"
              >
                <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden>
                  <path d="M7.5 2.5 4 6l3.5 3.5" stroke="currentColor" strokeWidth="1.4" fill="none" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </button>
              {/* The drawer covers the header, and with it the button that
                  opened the drawer, so it carries its own way out. */}
              <button type="button" onClick={onClose} aria-label={`Close ${label.toLowerCase()}`} className="icon-btn -mr-2 lg:hidden">
                <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden>
                  <path d="M3.5 3.5l7 7M10.5 3.5l-7 7" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
                </svg>
              </button>
            </div>
            <div className="h-[3px] overflow-hidden rounded-full bg-rule">
              <div
                className="h-full rounded-full bg-good transition-[width] duration-500"
                style={{ width: `${Math.min(1, Math.max(0, share)) * 100}%` }}
              />
            </div>
            {top}
          </div>
          {children}
        </div>
      </nav>
    </>
  );
}
