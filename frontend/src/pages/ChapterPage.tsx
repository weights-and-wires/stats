import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";

import CheckYourself from "../components/CheckYourself";
import Markdown, { outline } from "../components/Markdown";
import TierSwitch from "../components/TierSwitch";
import { api, type Chapter, type Tier, type TierInfo } from "../lib/api";

type Props = {
  tier: Tier;
  onTier: (tier: Tier) => void;
  tierInfo: TierInfo[];
  isRead: (slug: string) => Tier | undefined;
  onRead: (slug: string, tier: Tier | null) => void;
};

export default function ChapterPage({
  tier,
  onTier,
  tierInfo,
  isRead,
  onRead,
}: Props) {
  const { slug = "" } = useParams();
  const [chapter, setChapter] = useState<Chapter | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setChapter(null);
    setError(null);
    api
      .chapter(slug)
      .then(setChapter)
      .catch(() => setError("That chapter is not in the book."));
  }, [slug]);

  // A new chapter starts at the top, and so does a change of altitude: the
  // reader is starting the same argument again from a different height.
  useEffect(() => {
    document.getElementById("chapter-scroll")?.scrollTo({ top: 0 });
  }, [slug, tier]);

  const body = chapter?.tiers[tier];
  const sections = useMemo(() => (body ? outline(body.body) : []), [body]);

  if (error) {
    return (
      <div className="flex min-h-0 flex-1 items-center justify-center">
        <p className="text-sm text-ink-400">{error}</p>
      </div>
    );
  }

  if (!chapter) {
    return (
      <div className="flex min-h-0 flex-1 items-center justify-center">
        <span className="text-xs text-ink-600">…</span>
      </div>
    );
  }

  const readAt = isRead(chapter.slug);

  return (
    <div id="chapter-scroll" className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className="mx-auto flex max-w-6xl gap-10 px-5 py-8 sm:px-8 lg:py-12">
        <article className="min-w-0 max-w-[46rem] flex-1">
          <header>
            <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-[11px] font-medium uppercase tracking-[0.14em] text-ink-500">
              <span>{chapter.part}</span>
              <span className="text-ink-700">/</span>
              <span className="font-mono tabular-nums">
                {chapter.index} of {chapter.count}
              </span>
            </div>

            <h1 className="mt-2 text-[2rem] font-semibold leading-[1.15] tracking-tight text-ink-100 sm:text-[2.4rem]">
              {chapter.title}
            </h1>

            {chapter.question && (
              <p className="mt-3 border-l-2 border-tier-500 pl-3.5 text-[1.05rem] leading-relaxed text-tier-400">
                {chapter.question}
              </p>
            )}
          </header>

          {chapter.builds_on && (
            <Thread direction="back" text={chapter.builds_on} to={chapter.prev} />
          )}

          {chapter.opening && (
            <div className="mt-7">
              <Markdown variant="opening">{chapter.opening}</Markdown>
            </div>
          )}

          <div className="sticky top-0 z-30 -mx-5 mt-8 border-y border-ink-800 bg-ink-950/85 px-5 py-2.5 backdrop-blur-md sm:-mx-8 sm:px-8">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <TierSwitch
                tier={tier}
                onChange={onTier}
                info={tierInfo}
                available={chapter.available}
              />
              {body && (
                <span className="flex items-center gap-3 text-[11.5px] text-ink-500">
                  {body.minutes ? <span>{body.minutes} min</span> : null}
                  <button
                    type="button"
                    onClick={() => onRead(chapter.slug, readAt ? null : tier)}
                    className={`rounded-md border px-2.5 py-1 transition ${
                      readAt
                        ? "border-tier-500/40 bg-tier-500/12 text-ink-200"
                        : "border-ink-800 text-ink-400 hover:border-ink-700 hover:text-ink-200"
                    }`}
                  >
                    {readAt ? "Read" : "Mark read"}
                  </button>
                </span>
              )}
            </div>
          </div>

          {!body && (
            <p className="mt-10 rounded-lg border border-ink-800 bg-ink-900/60 px-4 py-6 text-center text-[13.5px] text-ink-400">
              This chapter has no text at that level yet. Pick another level above.
            </p>
          )}

          {body && (
            <>
              {body.sources.length > 0 && (
                <p className="mt-6 text-[12px] leading-relaxed text-ink-500">
                  <span className="font-medium uppercase tracking-[0.12em]">Follows</span>{" "}
                  {body.sources.join(" · ")}
                </p>
              )}

              <div className="mt-6">
                <Markdown>{body.body}</Markdown>
              </div>

              <CheckYourself questions={body.questions} />
            </>
          )}

          {chapter.leads_to && (
            <Thread direction="forward" text={chapter.leads_to} to={chapter.next} />
          )}

          <nav className="mt-8 grid gap-3 border-t border-ink-800 pt-6 sm:grid-cols-2">
            {chapter.prev ? (
              <Link
                to={`/chapters/${chapter.prev.slug}`}
                className="rounded-lg border border-ink-800 bg-ink-900/60 px-4 py-3 transition hover:border-ink-700 hover:bg-ink-850"
              >
                <span className="text-[10.5px] font-medium uppercase tracking-[0.12em] text-ink-500">
                  Previous
                </span>
                <span className="mt-0.5 block text-[14px] text-ink-200">
                  {chapter.prev.title}
                </span>
              </Link>
            ) : (
              <span />
            )}
            {chapter.next && (
              <Link
                to={`/chapters/${chapter.next.slug}`}
                className="rounded-lg border border-ink-800 bg-ink-900/60 px-4 py-3 text-right transition hover:border-tier-500/40 hover:bg-ink-850 sm:col-start-2"
              >
                <span className="text-[10.5px] font-medium uppercase tracking-[0.12em] text-ink-500">
                  Next
                </span>
                <span className="mt-0.5 block text-[14px] text-ink-200">
                  {chapter.next.title}
                </span>
              </Link>
            )}
          </nav>
        </article>

        {sections.length > 2 && (
          <aside className="sticky top-8 hidden h-fit w-52 shrink-0 xl:block">
            <p className="mb-2 text-[10.5px] font-medium uppercase tracking-[0.14em] text-ink-500">
              On this page
            </p>
            <ul className="space-y-1 border-l border-ink-800">
              {sections.map((section) => (
                <li key={section.id}>
                  <a
                    href={`#${section.id}`}
                    className="-ml-px block border-l border-transparent py-0.5 pl-3 text-[12.5px] leading-snug text-ink-500 transition hover:border-tier-500 hover:text-ink-200"
                  >
                    {section.text}
                  </a>
                </li>
              ))}
            </ul>
          </aside>
        )}
      </div>
    </div>
  );
}

/**
 * One end of the thread running through the book.
 *
 * Every chapter names the question it inherited and the question it hands on.
 * Showing both, in the same place on every chapter and at every tier, is what
 * keeps twenty-eight chapters reading as one argument.
 */
function Thread({
  direction,
  text,
  to,
}: {
  direction: "back" | "forward";
  text: string;
  to: { slug: string; title: string } | null;
}) {
  const back = direction === "back";
  const label = back ? "Where you have come from" : "Where this goes next";
  return (
    <aside
      className={`flex gap-3 rounded-lg border border-ink-800 bg-ink-900/40 px-4 py-3 ${
        back ? "mt-6" : "mt-12"
      }`}
    >
      <span className="mt-0.5 shrink-0 text-ink-600" aria-hidden>
        <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
          <path
            d={back ? "M9 2.5 4.5 7 9 11.5" : "M5 2.5 9.5 7 5 11.5"}
            stroke="currentColor"
            strokeWidth="1.5"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </span>
      <span className="min-w-0">
        <span className="block text-[10.5px] font-medium uppercase tracking-[0.12em] text-ink-500">
          {label}
        </span>
        <span className="mt-0.5 block text-[13.5px] leading-relaxed text-ink-300">
          {text}
        </span>
        {to && (
          <Link
            to={`/chapters/${to.slug}`}
            className="mt-1 inline-block text-[12.5px] text-tier-400 underline underline-offset-2"
          >
            {to.title}
          </Link>
        )}
      </span>
    </aside>
  );
}
