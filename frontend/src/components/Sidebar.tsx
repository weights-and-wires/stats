import { useEffect, useMemo, useState } from "react";
import { NavLink, useParams } from "react-router-dom";

import type { Part, Tier } from "../lib/api";
import type { ReadMap } from "../lib/progress";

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
}: Props) {
  const { slug } = useParams();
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
  const shown = useMemo(() => {
    if (!query) return parts;
    return parts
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
  }, [parts, query]);

  const totals = useMemo(() => {
    const all = parts.flatMap((part) => part.chapters);
    return { all: all.length, done: all.filter((c) => read[c.slug]).length };
  }, [parts, read]);

  function toggle(part: string) {
    setShutParts((current) => {
      const next = new Set(current);
      if (next.has(part)) next.delete(part);
      else next.add(part);
      return next;
    });
  }

  // A hidden pane keeps its content and loses its width, so the list is
  // clipped on the way out instead of reflowing into a narrower column.
  // `visibility: hidden` also takes the links out of the tab order.
  const drawer = open
    ? "visible translate-x-0 shadow-2xl shadow-ink-950/60"
    : "invisible -translate-x-full";
  const wide = collapsed
    ? "lg:invisible lg:w-0 lg:translate-x-0 lg:border-r-0"
    : "lg:visible lg:w-80 lg:translate-x-0";

  return (
    <>
      {open && (
        <button
          type="button"
          aria-label="Close the contents"
          onClick={onClose}
          className="fixed inset-0 z-40 bg-ink-950/70 backdrop-blur-[2px] lg:hidden"
        />
      )}

      <nav
        aria-label="Contents"
        className={`fixed inset-y-0 left-0 z-50 flex w-80 shrink-0 flex-col overflow-hidden border-r border-ink-800 bg-ink-900 transition-[transform,width,visibility] duration-200 ease-out lg:static ${drawer} ${wide}`}
      >
        <div className="flex min-h-0 w-80 flex-1 flex-col">
          <div className="border-b border-ink-800 px-4 py-3.5">
            <div className="mb-3 flex items-center justify-between gap-2">
              <span className="text-[11px] font-medium uppercase tracking-[0.16em] text-ink-400">
                Contents
              </span>
              <span className="flex items-center gap-1.5">
                <span className="font-mono text-[11px] tabular-nums text-ink-400">
                  {totals.done}/{totals.all}
                </span>
                <button
                  type="button"
                  onClick={onCollapse}
                  aria-label="Hide the contents"
                  title="Hide the contents (Cmd or Ctrl with B)"
                  className="-mr-1 hidden rounded p-1 text-ink-600 transition hover:bg-ink-850 hover:text-ink-300 lg:block"
                >
                  <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden>
                    <path
                      d="M7.5 2 3.5 6l4 4"
                      stroke="currentColor"
                      strokeWidth="1.5"
                      fill="none"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  </svg>
                </button>
                {/* The drawer covers the header, and with it the button that
                    opened the drawer, so it carries its own way out. */}
                <button
                  type="button"
                  onClick={onClose}
                  aria-label="Close the contents"
                  className="-mr-2 flex size-9 items-center justify-center rounded-md text-ink-400 transition hover:bg-ink-850 hover:text-ink-200 lg:hidden"
                >
                  <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden>
                    <path
                      d="M3.5 3.5l7 7M10.5 3.5l-7 7"
                      stroke="currentColor"
                      strokeWidth="1.5"
                      strokeLinecap="round"
                    />
                  </svg>
                </button>
              </span>
            </div>

            <div className="h-1 overflow-hidden rounded-full bg-ink-800">
              <div
                className="h-full rounded-full bg-tier-500 transition-[width] duration-500"
                style={{
                  width: `${totals.all ? (totals.done / totals.all) * 100 : 0}%`,
                }}
              />
            </div>

            <div className="relative mt-3">
              <svg
                width="12"
                height="12"
                viewBox="0 0 12 12"
                aria-hidden
                className="pointer-events-none absolute left-2.5 top-1/2 -translate-y-1/2 text-ink-600"
              >
                <circle
                  cx="5"
                  cy="5"
                  r="3.4"
                  stroke="currentColor"
                  strokeWidth="1.3"
                  fill="none"
                />
                <path
                  d="M7.6 7.6 10.5 10.5"
                  stroke="currentColor"
                  strokeWidth="1.3"
                  strokeLinecap="round"
                />
              </svg>
              <input
                type="search"
                value={filter}
                onChange={(event) => setFilter(event.target.value)}
                placeholder="Filter chapters"
                aria-label="Filter chapters"
                className="w-full rounded-lg border border-ink-800 bg-ink-850 py-2 pl-7 pr-2.5 text-base text-ink-200 transition placeholder:text-ink-600 hover:border-ink-700 focus:border-tier-500/50 focus:bg-ink-900 focus:outline-none lg:py-1.5 lg:text-xs"
              />
            </div>
          </div>

          <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain px-2 py-2">
            {shown.map((part) => {
              const shut = shutParts.has(part.part) && !query;
              const done = part.chapters.filter((c) => read[c.slug]).length;
              const complete = part.chapters.length > 0 && done === part.chapters.length;
              return (
                <section key={part.part} className="mb-1">
                  <button
                    type="button"
                    onClick={() => toggle(part.part)}
                    aria-expanded={!shut}
                    className="flex w-full items-center gap-1.5 rounded-md px-2 py-2.5 text-left text-[11px] font-medium uppercase tracking-[0.1em] text-ink-400 transition hover:bg-ink-850 hover:text-ink-300 lg:py-1.5"
                  >
                    <svg
                      width="10"
                      height="10"
                      viewBox="0 0 10 10"
                      className={`shrink-0 transition-transform duration-200 ${shut ? "" : "rotate-90"}`}
                      aria-hidden
                    >
                      <path
                        d="M3 1.5 7 5 3 8.5"
                        stroke="currentColor"
                        strokeWidth="1.4"
                        fill="none"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                      />
                    </svg>
                    <span className="flex-1 truncate">{part.part}</span>
                    <span
                      className={`font-mono text-[10px] tabular-nums ${complete ? "text-tier-400" : "text-ink-600"}`}
                    >
                      {done}/{part.chapters.length}
                    </span>
                  </button>

                  {!shut && (
                    <ul className="mt-0.5 space-y-px">
                      {part.chapters.map((chapter) => {
                        const readAt = read[chapter.slug];
                        const number = chapter.slug.slice(0, 2);
                        return (
                          <li key={chapter.slug}>
                            <NavLink
                              to={`/chapters/${chapter.slug}`}
                              onClick={onClose}
                              className={({ isActive }) =>
                                `group relative flex items-start gap-2 rounded-md py-2.5 pl-3 pr-2 text-[13px] leading-snug transition lg:py-1.5 ${
                                  isActive || slug === chapter.slug
                                    ? "bg-tier-500/12 text-ink-100 before:absolute before:inset-y-1 before:left-0 before:w-0.5 before:rounded-full before:bg-tier-500"
                                    : "text-ink-300 hover:bg-ink-850 hover:text-ink-200"
                                }`
                              }
                            >
                              <ReadDot readAt={readAt} />
                              <span className="min-w-0 flex-1">
                                <span className="block truncate">{chapter.title}</span>
                              </span>
                              <span className="mt-px shrink-0 font-mono text-[10px] tabular-nums text-ink-600">
                                {chapter.minutes[tier] ? `${chapter.minutes[tier]}m` : number}
                              </span>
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
              <p className="px-3 py-6 text-center text-xs text-ink-600">
                No chapter matches that.
              </p>
            )}
          </div>
        </div>
      </nav>
    </>
  );
}

const DOT: Record<Tier, string> = {
  school: "var(--color-school-500)",
  undergrad: "var(--color-undergrad-500)",
  postgrad: "var(--color-postgrad-500)",
  research: "var(--color-research-500)",
};

/** A filled dot in the colour of the tier the chapter was read at. */
function ReadDot({ readAt }: { readAt?: Tier }) {
  return (
    <span
      className="mt-[7px] size-1.5 shrink-0 rounded-full"
      style={{ background: readAt ? DOT[readAt] : "var(--color-ink-700)" }}
      title={readAt ? `Read at the ${readAt} level` : "Not read"}
      aria-label={readAt ? `Read at the ${readAt} level` : "Not read"}
    />
  );
}
