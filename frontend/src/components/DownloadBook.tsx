import { useEffect, useRef, useState } from "react";

import { TierDot, TIER_LABEL } from "./TierSwitch";
import { api, type BookEdition, type Tier } from "../lib/api";

/** Megabytes to one decimal place, which is all a download size needs. */
function size(bytes: number): string {
  return `${(bytes / 1e6).toFixed(1)} MB`;
}

/**
 * The book as a PDF: the complete edition, or one level read straight through.
 *
 * The PDFs are built at deploy time, so a server without them reports no
 * editions and the button does not appear. Each edition's `url` comes from
 * the server, at `/api/book/FILE`, which leaves `/book` to the web book.
 */
export default function DownloadBook({ tier }: { tier: Tier }) {
  const [editions, setEditions] = useState<BookEdition[]>([]);
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);

  useEffect(() => {
    api
      .book()
      .then((body) => setEditions(body.editions))
      .catch(() => undefined);
  }, []);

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

  if (editions.length === 0) return null;

  const complete = editions.find((entry) => entry.edition === "complete");
  const levels = editions.filter((entry) => entry.edition !== "complete");

  return (
    <div ref={box} className="relative">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
        aria-haspopup="menu"
        aria-label="Download the book as a PDF"
        title="Download the book as a PDF"
        className="flex min-h-10 items-center gap-1.5 rounded-md px-2 text-[13px] font-medium text-ink-3 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_6%,transparent)] hover:text-ink aria-expanded:bg-[color-mix(in_oklab,var(--ink)_7%,transparent)] aria-expanded:text-ink lg:min-h-8"
      >
        <DownloadIcon />
        <span className="hidden sm:inline">PDF</span>
      </button>

      {open && (
        <div role="menu" className="menu fade-in absolute right-0 top-[calc(100%+6px)] z-50 w-[19rem] max-w-[calc(100vw-1.5rem)]">
          <p className="px-2.5 pb-1 pt-1.5 text-[11.5px] font-medium text-ink-3">Download the book as a PDF</p>

          {complete && (
            <a
              href={complete.url}
              download
              role="menuitem"
              onClick={() => setOpen(false)}
              className="menu-item items-start!"
            >
              <BookIcon />
              <span className="min-w-0 flex-1">
                <span className="block font-medium text-ink">The complete book</span>
                <span className="block text-[12px] text-ink-3">
                  All four levels · {complete.pages} pages · {size(complete.bytes)}
                </span>
              </span>
            </a>
          )}

          {levels.length > 0 && (
            <>
              <p className="mt-1 border-t border-rule px-2.5 pb-1 pt-2 text-[11.5px] font-medium text-ink-3">
                One level, straight through
              </p>
              {levels.map((entry) => {
                const level = entry.edition as Tier;
                return (
                  <a
                    key={entry.url}
                    href={entry.url}
                    download
                    role="menuitem"
                    onClick={() => setOpen(false)}
                    className="menu-item"
                  >
                    <span className="flex w-4 justify-center">
                      <TierDot tier={level} />
                    </span>
                    <span className="min-w-0 flex-1">
                      {TIER_LABEL[level]}
                      {level === tier && <span className="ml-1.5 text-[11.5px] text-ink-4">your level</span>}
                    </span>
                    <span className="shrink-0 text-[12px] tabular-nums text-ink-4">
                      {entry.pages} pp · {size(entry.bytes)}
                    </span>
                  </a>
                );
              })}
            </>
          )}

          <p className="mt-1 border-t border-rule px-2.5 pb-1.5 pt-2 text-[11.5px] leading-snug text-ink-4">
            Set for print, with the self-check answers after each level and the demos as still figures.
          </p>
        </div>
      )}
    </div>
  );
}

function DownloadIcon() {
  return (
    <svg width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden>
      <path d="M8 2.5v7.5M4.8 7 8 10.2 11.2 7" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M3 11.5v1.2c0 .5.4.8.8.8h8.4c.4 0 .8-.3.8-.8v-1.2" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" />
    </svg>
  );
}

function BookIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden className="mt-0.5 shrink-0 text-ink-3">
      <path
        d="M2.5 3.2c1.9-.6 3.8-.4 5.5.8 1.7-1.2 3.6-1.4 5.5-.8v9.3c-1.9-.6-3.8-.4-5.5.8-1.7-1.2-3.6-1.4-5.5-.8V3.2Z"
        stroke="currentColor"
        strokeWidth="1.2"
        strokeLinejoin="round"
      />
      <path d="M8 4v9.3" stroke="currentColor" strokeWidth="1.2" />
    </svg>
  );
}
