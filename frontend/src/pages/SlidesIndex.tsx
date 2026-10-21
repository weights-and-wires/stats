import { useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";

import { minutes } from "../components/LecturePlayer";
import { SlidesIcon, slidesUrl } from "../components/learn/kit";
import { useTeacherSlideCounts } from "../components/SlideSetSwitch";
import { LevelTag, TIER_LABEL, TierDot } from "../components/TierSwitch";
import { Failure, Loading, ProgressBar, TierTag, useLoad } from "../components/teach/kit";
import {
  api,
  atLevel,
  type ChapterMeta,
  type ExtraListing,
  type LectureListing,
  type Part,
  type SlidesListing,
  type Tier,
} from "../lib/api";
import { useAuth } from "../lib/auth";
import { splitPart } from "../lib/parts";

/** The levels that have lectures. The research level has none. */
const LECTURE_TIERS: Tier[] = ["school", "undergrad", "postgrad"];

/**
 * The page's filters: one per lecture level, then the advanced lectures, the
 * longer videos offered beside the undergraduate and postgraduate ones.
 */
type Filter = Tier | "advanced";
const FILTERS: Filter[] = [...LECTURE_TIERS, "advanced"];

/** Where the advanced lecture plays: its chapter, at the undergraduate level. */
const advancedUrl = (slug: string) => `/book/${slug}?tier=undergrad#advanced-lecture`;

/**
 * Every lecture in the book: each chapter at the school, undergraduate, and
 * postgraduate levels, and its advanced lecture where it has one, with the
 * lecture's poster and length, its student
 * slide count, and links to watch the lecture in the book or present its
 * slides. A lecture that isn't rendered yet shows as such rather than as a
 * broken link. A teacher also sees each level's teacher slides, with a link
 * to present them. The level filter lives in the address,
 * so a shared link opens the same view. A signed-in student also sees the
 * slides of their own lessons first, which are the ones their teacher
 * changed for them.
 *
 * A topic written for some levels only lists the lecture levels it has, and
 * one written for the research level alone, which has no lecture, is left out.
 */
export default function SlidesIndex({ parts }: { parts: Part[] }) {
  const { user } = useAuth();
  const [params, setParams] = useSearchParams();
  const fromUrl = params.get("tier");
  const filter: Filter | null = fromUrl && FILTERS.includes(fromUrl as Filter) ? (fromUrl as Filter) : null;
  const advancedOnly = filter === "advanced";
  const only: Tier | null = filter && filter !== "advanced" ? filter : null;
  const [query, setQuery] = useState("");
  const listing = useLoad(() => api.lectures(), []);
  // The listing counts the student slides. A teacher also gets the teacher
  // slides' counts, and a link to present them.
  const teacherCounts = useTeacherSlideCounts(user?.role === "teacher");

  const byKey = useMemo(() => {
    const map = new Map<string, LectureListing>();
    for (const lecture of listing.data?.lectures ?? []) map.set(`${lecture.slug}|${lecture.tier}`, lecture);
    return map;
  }, [listing.data]);
  const extraBySlug = useMemo(() => {
    const map = new Map<string, ExtraListing>();
    for (const lecture of listing.data?.extras ?? []) if (lecture.tier === "advanced") map.set(lecture.slug, lecture);
    return map;
  }, [listing.data]);
  const slidesByKey = useMemo(() => {
    const map = new Map<string, SlidesListing>();
    for (const entry of listing.data?.slides ?? []) map.set(`${entry.slug}|${entry.tier}`, entry);
    return map;
  }, [listing.data]);

  const chapters = parts.flatMap((part) => part.chapters);
  const words = query.trim().toLowerCase();
  const tiers = only ? [only] : LECTURE_TIERS;
  // The lecture levels each chapter is written at, among the ones on show.
  const levelsOf = (chapter: ChapterMeta) => tiers.filter((tier) => atLevel(chapter, tier));
  const shown = useMemo(
    () =>
      parts
        .map((part) => ({
          part,
          chapters: part.chapters.filter(
            (chapter) =>
              (advancedOnly ? extraBySlug.has(chapter.slug) : tiers.some((tier) => atLevel(chapter, tier))) &&
              (!words || `${chapter.title} ${chapter.question}`.toLowerCase().includes(words)),
          ),
        }))
        .filter((entry) => entry.chapters.length > 0),
    // `tiers` follows `only`.
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [parts, words, only, advancedOnly, extraBySlug],
  );
  const ready = (listing.data?.lectures ?? []).filter((lecture) => tiers.includes(lecture.tier)).length;
  // One lecture for each lecture level each chapter is written at.
  const slots = (levels: Tier[]) => chapters.reduce((sum, chapter) => sum + levels.filter((tier) => atLevel(chapter, tier)).length, 0);

  function pickTier(next: Filter | null) {
    const copy = new URLSearchParams(params);
    if (next) copy.set("tier", next);
    else copy.delete("tier");
    setParams(copy, { replace: true });
  }

  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className="mx-auto max-w-5xl px-4 pb-16 pt-7 sm:px-8 lg:pt-10">
        <header>
          <h1 className="font-serif text-[2rem] font-semibold leading-tight tracking-[-0.015em] text-ink">Lectures</h1>
          <p className="mt-1.5 max-w-2xl text-[14.5px] leading-snug text-ink-3">
            {listing.data && chapters.length > 0 && listing.data.lectures.length >= slots(LECTURE_TIERS)
              ? "Every chapter has a narrated lecture, with captions, at the school, undergraduate, and postgraduate levels."
              : "Lectures are narrated, with captions, at the school, undergraduate, and postgraduate levels. Not every chapter has one yet."}{" "}
            Watch one beside the text, or present a level's slides to a class. Most chapters also have a longer
            advanced lecture, about half an hour, that goes beyond the undergraduate and postgraduate ones.
          </p>
        </header>

        {user?.role === "student" && <LessonDecks />}
        {user?.role === "teacher" && (
          <p className="mt-6 rounded-lg bg-chrome px-4 py-3 text-[13.5px] leading-snug text-ink-3 shadow-[inset_0_0_0_1px_var(--rule)]">
            Each level has student slides, the lecture's frames that everyone sees, and teacher slides with speaker
            notes that only teachers see. The presenter switches between the two. To present a lesson with your own
            slides added, open it from{" "}
            <Link to="/teach" className="text-accent underline decoration-1 underline-offset-[3px]">
              Lessons
            </Link>{" "}
            and choose <span className="font-medium text-ink-2">Present</span>.
          </p>
        )}

        <section aria-labelledby="book-lectures" className="mt-10">
          <h2 id="book-lectures" className="border-b border-rule-strong pb-2 font-serif text-[1.3rem] font-semibold text-ink">
            {user?.role === "student" ? "Every chapter's lectures" : "Lectures by chapter"}
          </h2>
          <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-center">
            <div role="group" aria-label="Level" className="flex flex-wrap gap-1.5">
              {[null, ...FILTERS].map((value) => {
                const active = value === filter;
                return (
                  <button
                    key={value ?? "all"}
                    type="button"
                    aria-pressed={active}
                    onClick={() => pickTier(value)}
                    className={`flex min-h-8 items-center gap-1.5 rounded-full px-3 text-[13px] font-medium transition-colors ${
                      active
                        ? "bg-[color-mix(in_oklab,var(--ink)_8%,transparent)] text-ink shadow-[inset_0_0_0_1px_var(--ink-4)]"
                        : "text-ink-3 shadow-[inset_0_0_0_1px_var(--rule-strong)] hover:text-ink"
                    }`}
                  >
                    {value === "advanced" ? <AdvancedDot /> : value && <TierDot tier={value} />}
                    {value === "advanced" ? "Advanced" : value ? TIER_LABEL[value] : "All levels"}
                  </button>
                );
              })}
            </div>
            <input
              type="search"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Find a chapter"
              aria-label="Find a chapter"
              className="field sm:ml-auto sm:max-w-60"
            />
          </div>
          {listing.data && (
            <p className="mt-3 text-[12.5px] text-ink-4">
              {advancedOnly
                ? `${extraBySlug.size} advanced lectures, each about half an hour.`
                : `${ready} of ${slots(tiers)} lectures ready.`}
            </p>
          )}

          {listing.error && !listing.data ? (
            <Failure error={listing.error} onRetry={listing.reload} />
          ) : chapters.length === 0 || !listing.data ? (
            <Loading label="Loading the lectures…" />
          ) : shown.length === 0 ? (
            <p className="py-6 text-[14px] text-ink-3">No chapter matches that search.</p>
          ) : (
            <div className="mt-4 space-y-10">
              {shown.map(({ part, chapters: list }) => {
                const { number, name } = splitPart(part.part);
                return (
                  <section key={part.part} aria-label={part.part}>
                    <h3 className="text-[12.5px] font-semibold text-ink-3">
                      {number && <span className="mr-1.5 text-ink-4">Part {number}</span>}
                      {name}
                    </h3>
                    <ol className="mt-2 space-y-6">
                      {list.map((chapter) =>
                        advancedOnly ? (
                          <AdvancedChapter
                            key={chapter.slug}
                            chapter={chapter}
                            n={chapters.indexOf(chapter) + 1}
                            lecture={extraBySlug.get(chapter.slug)!}
                          />
                        ) : (
                          <ChapterLectures
                          key={chapter.slug}
                          chapter={chapter}
                          n={chapters.indexOf(chapter) + 1}
                          tiers={levelsOf(chapter)}
                          find={(tier) => byKey.get(`${chapter.slug}|${tier}`) ?? null}
                          slides={(tier) => slidesByKey.get(`${chapter.slug}|${tier}`)?.count ?? 0}
                            teacherSlides={(tier) => teacherCounts.get(`${chapter.slug}|${tier}`) ?? 0}
                            advanced={only === null ? (extraBySlug.get(chapter.slug) ?? null) : null}
                          />
                        ),
                      )}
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

function ChapterLectures({
  chapter,
  n,
  tiers,
  find,
  slides,
  teacherSlides,
  advanced,
}: {
  chapter: ChapterMeta;
  n: number;
  tiers: Tier[];
  find: (tier: Tier) => LectureListing | null;
  /** How many student slides the level has: the lecture's frames. */
  slides: (tier: Tier) => number;
  /** How many teacher slides the level has. Always 0 for anyone but a teacher. */
  teacherSlides: (tier: Tier) => number;
  /** The chapter's advanced lecture, shown under the level cards, or null. */
  advanced: ExtraListing | null;
}) {
  return (
    <li className="border-b border-rule pb-6">
      <p className="flex items-baseline gap-3">
        <span className="w-6 shrink-0 text-[13px] tabular-nums text-ink-4">{n}</span>
        <Link to={`/book/${chapter.slug}`} className="min-w-0 flex-1 text-[15px] font-medium leading-snug text-ink hover:text-accent">
          {chapter.title}
          {chapter.dedicated && <LevelTag levels={chapter.levels} className="ml-2 align-[2px]" />}
        </Link>
      </p>
      <div className={`mt-3 grid items-start gap-3 sm:pl-9 ${tiers.length > 1 ? "sm:grid-cols-3" : "sm:max-w-sm"}`}>
        {tiers.map((tier) => (
          <LectureCard
            key={tier}
            slug={chapter.slug}
            tier={tier}
            lecture={find(tier)}
            slides={slides(tier)}
            teacherSlides={teacherSlides(tier)}
          />
        ))}
      </div>
      {advanced && (
        <div className="mt-3 sm:pl-9">
          <Link
            to={advancedUrl(chapter.slug)}
            className="flex flex-wrap items-center gap-x-2 gap-y-0.5 rounded-lg bg-raise px-3 py-2 text-[12.5px] shadow-[inset_0_0_0_1px_var(--rule)] hover:shadow-[inset_0_0_0_1px_var(--rule-strong)]"
          >
            <AdvancedDot />
            <span className="font-medium text-ink-2">Advanced lecture</span>
            <span className="text-ink-4">· {minutes(advanced.duration)} · beyond the undergraduate and postgraduate lectures</span>
            <span className="ml-auto font-medium text-accent">Watch</span>
          </Link>
        </div>
      )}
    </li>
  );
}

/** The marker of the advanced lectures, beside the level dots. */
function AdvancedDot() {
  return <span aria-hidden className="inline-block size-2 shrink-0 rounded-full bg-[var(--ink-3)]" />;
}

/** A chapter in the advanced filter: its advanced lecture, as one card. */
function AdvancedChapter({ chapter, n, lecture }: { chapter: ChapterMeta; n: number; lecture: ExtraListing }) {
  const watch = advancedUrl(chapter.slug);
  return (
    <li className="border-b border-rule pb-6">
      <p className="flex items-baseline gap-3">
        <span className="w-6 shrink-0 text-[13px] tabular-nums text-ink-4">{n}</span>
        <Link to={`/book/${chapter.slug}`} className="min-w-0 flex-1 text-[15px] font-medium leading-snug text-ink hover:text-accent">
          {chapter.title}
        </Link>
      </p>
      <div className="mt-3 sm:max-w-sm sm:pl-9">
        <div className="overflow-hidden rounded-lg bg-raise shadow-[inset_0_0_0_1px_var(--rule)]">
          <Link to={watch} className="group relative block aspect-video bg-black" aria-label="Watch the advanced lecture">
            {lecture.poster && (
              <img src={lecture.poster} alt="" loading="lazy" className="h-full w-full object-cover opacity-90 transition-opacity group-hover:opacity-100" />
            )}
            <span className="absolute bottom-1.5 right-1.5 rounded bg-black/75 px-1.5 py-0.5 text-[11.5px] font-medium tabular-nums text-white">
              {minutes(lecture.duration)}
            </span>
          </Link>
          <div className="flex items-center gap-2 px-3 py-2">
            <span className="flex min-w-0 flex-1 items-center gap-1.5 text-[12.5px] font-medium text-ink-2">
              <AdvancedDot />
              Advanced
              <span className="font-normal text-ink-4">· undergraduate and postgraduate</span>
            </span>
            <Link to={watch} className="text-[12.5px] font-medium text-accent hover:underline">
              Watch
            </Link>
          </div>
        </div>
      </div>
    </li>
  );
}

function LectureCard({
  slug,
  tier,
  lecture,
  slides,
  teacherSlides,
}: {
  slug: string;
  tier: Tier;
  lecture: LectureListing | null;
  slides: number;
  teacherSlides: number;
}) {
  const watch = `/book/${slug}?tier=${tier}#lecture`;
  return (
    <div className="overflow-hidden rounded-lg bg-raise shadow-[inset_0_0_0_1px_var(--rule)]" data-tier={tier}>
      {lecture ? (
        <Link to={watch} className="group relative block aspect-video bg-black" aria-label={`Watch the ${TIER_LABEL[tier].toLowerCase()} lecture`}>
          {lecture.poster && (
            <img src={lecture.poster} alt="" loading="lazy" className="h-full w-full object-cover opacity-90 transition-opacity group-hover:opacity-100" />
          )}
          <span className="absolute bottom-1.5 right-1.5 rounded bg-black/75 px-1.5 py-0.5 text-[11.5px] font-medium tabular-nums text-white">
            {minutes(lecture.duration)}
          </span>
        </Link>
      ) : (
        <div className="flex h-14 items-center justify-center bg-sunk px-3 text-center text-[12.5px] text-ink-4 sm:aspect-video sm:h-auto">
          Lecture not rendered yet
        </div>
      )}
      <div className="flex items-center gap-2 px-3 py-2">
        <span className="flex min-w-0 flex-1 items-center gap-1.5 text-[12.5px] font-medium text-ink-2">
          <TierDot tier={tier} />
          {TIER_LABEL[tier]}
          {slides > 0 && <span className="font-normal text-ink-4">· {slides} slides</span>}
        </span>
        {lecture && (
          <Link to={watch} className="text-[12.5px] font-medium text-accent hover:underline">
            Watch
          </Link>
        )}
        {slides > 0 && (
          <Link to={`/slides/${slug}/${tier}`} className="flex items-center gap-1 text-[12.5px] font-medium text-accent hover:underline">
            <SlidesIcon />
            Present
          </Link>
        )}
      </div>
      {teacherSlides > 0 && (
        <div className="flex items-center gap-2 border-t border-rule px-3 py-1.5">
          <span className="min-w-0 flex-1 text-[12px] text-ink-4">{teacherSlides} teacher slides</span>
          <Link
            to={`/slides/${slug}/${tier}?set=teacher`}
            title="The authored deck, with speaker notes. Only teachers can open it."
            className="flex items-center gap-1 text-[12.5px] font-medium text-accent hover:underline"
          >
            <SlidesIcon />
            Present as teacher
          </Link>
        </div>
      )}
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
          <Link to="/" className="text-accent underline decoration-1 underline-offset-[3px]">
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
