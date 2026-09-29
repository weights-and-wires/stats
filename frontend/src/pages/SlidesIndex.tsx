import { useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";

import { SlidesIcon, slidesUrl } from "../components/learn/kit";
import TierSwitch, { TIER_LABEL, TierDot } from "../components/TierSwitch";
import { Loading, ProgressBar, TierTag, useLoad } from "../components/teach/kit";
import { TIERS, api, type Part, type Tier } from "../lib/api";
import { useAuth } from "../lib/auth";
import { splitPart } from "../lib/parts";
import { loadTier } from "../lib/progress";

/**
 * Every deck in the book, one per chapter at each level, in one list. The
 * level starts at the reader's own and lives in the address, so a shared
 * link opens the same view. A signed-in student also sees the decks of their
 * own lessons first, which are the ones their teacher changed for them.
 */
export default function SlidesIndex({ parts }: { parts: Part[] }) {
  const { user } = useAuth();
  const [params, setParams] = useSearchParams();
  const fromUrl = params.get("tier");
  const tier: Tier = fromUrl && (TIERS as readonly string[]).includes(fromUrl) ? (fromUrl as Tier) : loadTier();
  const [query, setQuery] = useState("");

  const chapters = parts.flatMap((part) => part.chapters);
  const words = query.trim().toLowerCase();
  const shown = useMemo(
    () =>
      parts
        .map((part) => ({
          part,
          chapters: part.chapters.filter(
            (chapter) => !words || `${chapter.title} ${chapter.question}`.toLowerCase().includes(words),
          ),
        }))
        .filter((entry) => entry.chapters.length > 0),
    [parts, words],
  );

  function pickTier(next: Tier) {
    const copy = new URLSearchParams(params);
    copy.set("tier", next);
    setParams(copy, { replace: true });
  }

  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className="mx-auto max-w-3xl px-4 pb-16 pt-7 sm:px-8 lg:pt-10">
        <header>
          <h1 className="font-serif text-[2rem] font-semibold leading-tight tracking-[-0.015em] text-ink">Slides</h1>
          <p className="mt-1.5 text-[14.5px] leading-snug text-ink-3">
            Every chapter has a deck at each level, made from the chapter itself. Pick a level, then open a deck.
          </p>
        </header>

        {user?.role === "student" && <LessonDecks />}
        {user?.role === "teacher" && (
          <p className="mt-6 rounded-lg bg-chrome px-4 py-3 text-[13.5px] leading-snug text-ink-3 shadow-[inset_0_0_0_1px_var(--rule)]">
            To present a lesson with your own changes and speaker notes, open it from{" "}
            <Link to="/teach" className="text-accent underline decoration-1 underline-offset-[3px]">
              Lessons
            </Link>{" "}
            and choose <span className="font-medium text-ink-2">Present</span>.
          </p>
        )}

        <section aria-labelledby="book-decks" className="mt-10">
          <h2 id="book-decks" className="border-b border-rule-strong pb-2 font-serif text-[1.3rem] font-semibold text-ink">
            {user?.role === "student" ? "Every chapter's slides" : "Decks by chapter"}
          </h2>
          <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-center">
            <TierSwitch tier={tier} onChange={pickTier} />
            <input
              type="search"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Find a chapter"
              aria-label="Find a chapter"
              className="field sm:max-w-60"
            />
          </div>

          {chapters.length === 0 ? (
            <Loading label="Loading the chapters…" />
          ) : shown.length === 0 ? (
            <p className="py-6 text-[14px] text-ink-3">No chapter matches that search.</p>
          ) : (
            <div className="mt-4 space-y-8">
              {shown.map(({ part, chapters: list }) => {
                const { number, name } = splitPart(part.part);
                return (
                  <section key={part.part} aria-label={part.part}>
                    <h3 className="text-[12.5px] font-semibold text-ink-3">
                      {number && <span className="mr-1.5 text-ink-4">Part {number}</span>}
                      {name}
                    </h3>
                    <ol className="mt-1">
                      {list.map((chapter) => {
                        const n = chapters.indexOf(chapter) + 1;
                        const here = chapter.available.includes(tier);
                        return (
                          <li key={chapter.slug} className="border-b border-rule">
                            {here ? (
                              <Link
                                to={`/slides/${chapter.slug}/${tier}`}
                                className="group -mx-3 flex items-center gap-3 rounded-md px-3 py-3 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_4%,transparent)]"
                              >
                                <span className="w-6 shrink-0 text-[13px] tabular-nums text-ink-4">{n}</span>
                                <span className="min-w-0 flex-1">
                                  <span className="block text-[15px] font-medium leading-snug text-ink group-hover:text-accent">
                                    {chapter.title}
                                  </span>
                                  <span className="mt-0.5 hidden text-[13px] leading-snug text-ink-3 sm:block">
                                    {chapter.question}
                                  </span>
                                </span>
                                <span className="btn btn-secondary min-h-9! shrink-0 lg:min-h-8!">
                                  <SlidesIcon />
                                  Open
                                </span>
                              </Link>
                            ) : (
                              <div className="flex items-center gap-3 py-3">
                                <span className="w-6 shrink-0 text-[13px] tabular-nums text-ink-4">{n}</span>
                                <span className="min-w-0 flex-1">
                                  <span className="block text-[15px] font-medium leading-snug text-ink-3">{chapter.title}</span>
                                  <span className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-[12.5px] text-ink-4">
                                    Not written at the {TIER_LABEL[tier].toLowerCase()} level. Open at:
                                    {chapter.available.map((other) => (
                                      <Link
                                        key={other}
                                        to={`/slides/${chapter.slug}/${other}`}
                                        className="inline-flex items-center gap-1 text-accent underline decoration-1 underline-offset-[3px]"
                                      >
                                        <TierDot tier={other} />
                                        {TIER_LABEL[other]}
                                      </Link>
                                    ))}
                                  </span>
                                </span>
                              </div>
                            )}
                          </li>
                        );
                      })}
                    </ol>
                  </section>
                );
              })}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}

/** The student's own lessons' decks, which carry their teacher's changes. */
function LessonDecks() {
  const lessons = useLoad(() => api.myLessons(), []);
  if (lessons.error && !lessons.data) return null;
  const list = lessons.data ?? [];

  return (
    <section aria-labelledby="lesson-decks" className="mt-8">
      <h2 id="lesson-decks" className="border-b border-rule-strong pb-2 font-serif text-[1.3rem] font-semibold text-ink">
        Your lesson slides
      </h2>
      {!lessons.data ? (
        <Loading label="Loading your lessons…" />
      ) : list.length === 0 ? (
        <p className="py-4 text-[14px] leading-snug text-ink-3">
          Slides for the lessons you join show up here. To join one, enter your teacher's code on your{" "}
          <Link to="/dashboard" className="text-accent underline decoration-1 underline-offset-[3px]">
            dashboard
          </Link>
          .
        </p>
      ) : (
        <ul>
          {list.map((lesson) => {
            const progress = lesson.progress;
            const total = progress?.slides_total ?? 0;
            const seen = Math.min(progress?.slides_seen ?? 0, total);
            return (
              <li key={lesson.id} className="border-b border-rule">
                <Link
                  to={slidesUrl(lesson)}
                  className="group -mx-3 flex items-center gap-3 rounded-md px-3 py-3 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_4%,transparent)]"
                >
                  <span className="min-w-0 flex-1">
                    <span className="block text-[15px] font-medium leading-snug text-ink group-hover:text-accent">
                      {lesson.title}
                    </span>
                    <span className="mt-0.5 flex flex-wrap items-center gap-x-2 text-[12.5px] text-ink-3">
                      <TierTag tier={lesson.tier} />
                      {lesson.teacher_name && <span>{lesson.teacher_name}</span>}
                      {total > 0 && <span>{seen > 0 ? `${seen} of ${total} seen` : `${total} slides`}</span>}
                    </span>
                    {total > 0 && seen > 0 && <ProgressBar percent={(100 * seen) / total} bare className="mt-1.5 max-w-48" />}
                  </span>
                  <span className="btn btn-primary min-h-9! shrink-0 lg:min-h-8!">
                    <SlidesIcon />
                    Open
                  </span>
                </Link>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
