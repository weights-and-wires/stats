import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";

import { api, type SearchHit, type Tier } from "../lib/api";

const LABEL: Record<Tier, string> = {
  school: "School",
  undergrad: "Undergrad",
  postgrad: "Postgrad",
  research: "Research",
};

const SWATCH: Record<Tier, string> = {
  school: "var(--color-school-500)",
  undergrad: "var(--color-undergrad-500)",
  postgrad: "var(--color-postgrad-500)",
  research: "var(--color-research-500)",
};

/**
 * Search across every chapter, at every tier.
 *
 * Each hit says which tiers the words appear on, which answers the question a
 * reader actually has: not only where a topic lives, but whether the treatment
 * they want is above or below where they are reading.
 */
export default function Search({
  open,
  onClose,
  onPick,
}: {
  open: boolean;
  onClose: () => void;
  /** Called with the tier to switch to when a reader picks a tier badge. */
  onPick: (slug: string, tier?: Tier) => void;
}) {
  const [query, setQuery] = useState("");
  const [hits, setHits] = useState<SearchHit[]>([]);
  const [cursor, setCursor] = useState(0);
  const input = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (open) {
      setCursor(0);
      // The overlay mounts before the browser paints, so focus has to wait a
      // frame or the caret lands nowhere.
      requestAnimationFrame(() => input.current?.focus());
    }
  }, [open]);

  useEffect(() => {
    if (!open) return;
    const term = query.trim();
    if (term.length < 2) {
      setHits([]);
      return;
    }
    // A keystroke fires a request, so wait for the reader to stop typing.
    const timer = window.setTimeout(() => {
      api
        .search(term)
        .then((body) => {
          setHits(body.hits);
          setCursor(0);
        })
        .catch(() => setHits([]));
    }, 140);
    return () => window.clearTimeout(timer);
  }, [query, open]);

  if (!open) return null;

  function go(hit: SearchHit, tier?: Tier) {
    onPick(hit.slug, tier);
    navigate(`/chapters/${hit.slug}`);
    onClose();
  }

  function onKeyDown(event: React.KeyboardEvent) {
    if (event.key === "Escape") {
      onClose();
      return;
    }
    if (event.key === "ArrowDown") {
      event.preventDefault();
      setCursor((c) => Math.min(hits.length - 1, c + 1));
    }
    if (event.key === "ArrowUp") {
      event.preventDefault();
      setCursor((c) => Math.max(0, c - 1));
    }
    if (event.key === "Enter" && hits[cursor]) {
      event.preventDefault();
      go(hits[cursor]);
    }
  }

  return (
    <div className="fixed inset-0 z-[60] flex items-start justify-center px-4 pt-[12vh]">
      <button
        type="button"
        aria-label="Close search"
        onClick={onClose}
        className="fixed inset-0 bg-ink-950/80 backdrop-blur-[3px]"
      />

      <div
        role="dialog"
        aria-modal
        aria-label="Search the book"
        onKeyDown={onKeyDown}
        className="appear relative w-full max-w-2xl overflow-hidden rounded-xl border border-ink-700 bg-ink-900 shadow-2xl shadow-ink-950/70"
      >
        <div className="flex items-center gap-3 border-b border-ink-800 px-4">
          <svg width="15" height="15" viewBox="0 0 12 12" aria-hidden className="text-ink-500">
            <circle cx="5" cy="5" r="3.4" stroke="currentColor" strokeWidth="1.3" fill="none" />
            <path d="M7.6 7.6 10.5 10.5" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" />
          </svg>
          <input
            ref={input}
            type="text"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search every chapter, at every level"
            aria-label="Search every chapter"
            className="flex-1 bg-transparent py-3.5 text-[15px] text-ink-100 placeholder:text-ink-600 focus:outline-none"
          />
          <kbd className="hidden rounded border border-ink-700 px-1.5 py-0.5 font-mono text-[10px] text-ink-500 sm:block">
            esc
          </kbd>
        </div>

        <div className="max-h-[52vh] overflow-y-auto overscroll-contain p-2">
          {query.trim().length < 2 && (
            <p className="px-3 py-8 text-center text-[13px] text-ink-600">
              Type at least two characters.
            </p>
          )}
          {query.trim().length >= 2 && hits.length === 0 && (
            <p className="px-3 py-8 text-center text-[13px] text-ink-600">
              Nothing in the book matches that.
            </p>
          )}
          {hits.map((hit, index) => (
            <div
              key={hit.slug}
              className={`rounded-lg px-3 py-2.5 transition ${
                index === cursor ? "bg-ink-850" : ""
              }`}
              onMouseEnter={() => setCursor(index)}
            >
              <button
                type="button"
                onClick={() => go(hit)}
                className="block w-full text-left"
              >
                <span className="text-[10px] font-medium uppercase tracking-[0.12em] text-ink-500">
                  {hit.part}
                </span>
                <span className="mt-0.5 block text-[14.5px] font-medium text-ink-100">
                  {hit.title}
                </span>
                <span className="mt-0.5 block text-[12.5px] leading-snug text-ink-400">
                  {hit.question || hit.summary}
                </span>
              </button>
              <div className="mt-1.5 flex flex-wrap gap-1">
                {hit.tiers.map((tier) => (
                  <button
                    key={tier}
                    type="button"
                    onClick={() => go(hit, tier)}
                    title={`Open this chapter at the ${LABEL[tier].toLowerCase()} level`}
                    className="flex items-center gap-1 rounded border border-ink-800 px-1.5 py-0.5 text-[10.5px] text-ink-400 transition hover:border-ink-600 hover:text-ink-200"
                  >
                    <span
                      className="size-1 rounded-full"
                      style={{ background: SWATCH[tier] }}
                    />
                    {LABEL[tier]}
                  </button>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
