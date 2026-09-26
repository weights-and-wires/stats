import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";

import { api, type SearchHit, type Tier } from "../lib/api";
import { TIER_LABEL, TierDot } from "./TierSwitch";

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
        className="fixed inset-0 bg-black/30"
      />

      <div
        role="dialog"
        aria-modal
        aria-label="Search the book"
        onKeyDown={onKeyDown}
        className="menu fade-in relative w-full max-w-2xl overflow-hidden p-0!"
      >
        <div className="flex items-center gap-3 border-b border-rule px-4">
          <svg width="15" height="15" viewBox="0 0 12 12" aria-hidden className="text-ink-4">
            <circle cx="5" cy="5" r="3.4" stroke="currentColor" strokeWidth="1.2" fill="none" />
            <path d="M7.6 7.6 10.5 10.5" stroke="currentColor" strokeWidth="1.2" strokeLinecap="round" />
          </svg>
          <input
            ref={input}
            type="text"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search every chapter, at every level"
            aria-label="Search every chapter"
            className="flex-1 bg-transparent py-3.5 text-[16px] text-ink placeholder:text-ink-4 focus:outline-none sm:text-[15px]"
          />
          <span className="kbd hidden sm:inline-flex">esc</span>
        </div>

        <div className="max-h-[52vh] overflow-y-auto overscroll-contain p-1.5">
          {query.trim().length < 2 && (
            <p className="px-3 py-8 text-center text-[13px] text-ink-4">Type at least two characters.</p>
          )}
          {query.trim().length >= 2 && hits.length === 0 && (
            <p className="px-3 py-8 text-center text-[13px] text-ink-4">Nothing in the book matches that.</p>
          )}
          {hits.map((hit, index) => (
            <div
              key={hit.slug}
              className={`rounded-md px-3 py-2.5 transition-colors ${
                index === cursor ? "bg-[color-mix(in_oklab,var(--ink)_5%,transparent)]" : ""
              }`}
              onMouseEnter={() => setCursor(index)}
            >
              <button type="button" onClick={() => go(hit)} className="block w-full text-left">
                <span className="text-[12px] text-ink-4">{hit.part}</span>
                <span className="mt-0.5 block text-[14.5px] font-medium text-ink">{hit.title}</span>
                <span className="mt-0.5 block text-[13px] leading-snug text-ink-3">
                  {hit.question || hit.summary}
                </span>
              </button>
              <div className="mt-2 flex flex-wrap gap-1">
                {hit.tiers.map((tier) => (
                  <button
                    key={tier}
                    type="button"
                    onClick={() => go(hit, tier)}
                    title={`Open this chapter at the ${TIER_LABEL[tier].toLowerCase()} level`}
                    className="flex min-h-6 items-center gap-1.5 rounded-md px-2 text-[12px] text-ink-3 shadow-[inset_0_0_0_1px_var(--rule-strong)] transition-colors hover:bg-raise hover:text-ink"
                  >
                    <TierDot tier={tier} />
                    {TIER_LABEL[tier]}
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
