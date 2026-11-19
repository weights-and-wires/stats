import { Link, useSearchParams } from "react-router-dom";

import ReadMark from "../components/ReadMark";
import { LEVEL_NAME, LevelTag, TierDot } from "../components/TierSwitch";
import { atLevel, TIERS, type Part, type Tier, type TierInfo } from "../lib/api";
import { useAuth } from "../lib/auth";
import { levelNumbers, partsAtLevel, splitPart } from "../lib/parts";
import { SharedDot } from "../components/Sidebar";
import { useCourse } from "./course/useCourse";
import type { ReadMap } from "../lib/progress";

export default function Contents({
  parts,
  tier,
  onTier,
  tierInfo,
  read,
  loaded = true,
}: {
  parts: Part[];
  tier: Tier;
  onTier: (tier: Tier) => void;
  tierInfo: TierInfo[];
  read: ReadMap;
  /** The contents have come back from the server, so an empty list means nothing is open. */
  loaded?: boolean;
}) {
  // The contents list the chapters at the reader's level. `?levels=all` lists
  // every chapter, with the topics written for other levels marked.
  const [params, setParams] = useSearchParams();
  const everyLevel = params.get("levels") === "all";
  const every = parts.flatMap((part) => part.chapters);
  const chapters = every.filter((chapter) => atLevel(chapter, tier));
  const elsewhere = every.length - chapters.length;
  const listed = everyLevel ? parts : partsAtLevel(parts, tier);
  const numbers = levelNumbers(parts, tier);
  const next = chapters.find((chapter) => !read[chapter.slug]) ?? chapters[0];
  const done = chapters.filter((chapter) => read[chapter.slug]).length;
  const nextNumber = next ? (numbers.get(next.slug) ?? 0) : 0;
  function showEveryLevel(on: boolean) {
    const copy = new URLSearchParams(params);
    if (on) copy.set("levels", "all");
    else copy.delete("levels");
    setParams(copy, { replace: true });
  }
  const tierLabel = tierInfo.find((entry) => entry.tier === tier)?.label ?? tier;
  const { user } = useAuth();
  const { course } = useCourse();
  const shared = new Set((course?.chapters ?? []).map((chapter) => chapter.slug));

  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className="mx-auto max-w-3xl px-5 pb-16 pt-10 sm:px-8 lg:pt-14">
        {user?.role === "student" && shared.size > 0 && (
          <Link
            to="/course"
            className="group mb-8 flex items-center gap-3 rounded-lg bg-[color-mix(in_oklab,var(--accent)_6%,var(--chrome))] px-4 py-3 shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--accent)_30%,var(--rule))] transition-shadow hover:shadow-[inset_0_0_0_1px_var(--accent)]"
          >
            <SharedDot />
            <span className="min-w-0 flex-1">
              <span className="block text-[14px] font-semibold text-ink">
                Your teachers shared {shared.size === 1 ? "1 chapter" : `${shared.size} chapters`} with you
              </span>
              <span className="block text-[13px] leading-snug text-ink-3">
                My course has only what they chose. They're marked in the contents below too.
              </span>
            </span>
            <span className="btn btn-primary shrink-0">
              My course
              <span aria-hidden className="transition-transform group-hover:translate-x-0.5">
                →
              </span>
            </span>
          </Link>
        )}
        {user?.role === "teacher" && (
          <Link
            to="/teach/book"
            className="group mb-8 flex items-center gap-3 rounded-lg bg-chrome px-4 py-3 shadow-[inset_0_0_0_1px_var(--rule)] transition-shadow hover:shadow-[inset_0_0_0_1px_var(--rule-strong)]"
          >
            <span className="min-w-0 flex-1">
              <span className="block text-[14px] font-semibold text-ink">Teaching from this book?</span>
              <span className="block text-[13px] leading-snug text-ink-3">
                The teaching book shows it through a class, with what each lesson includes.
              </span>
            </span>
            <span className="btn btn-primary shrink-0">
              Teaching book
              <span aria-hidden className="transition-transform group-hover:translate-x-0.5">
                →
              </span>
            </span>
          </Link>
        )}

        {user?.role === "student" && loaded && every.length === 0 && (
          <div role="status" className="mb-8 rounded-lg bg-chrome px-4 py-3 shadow-[inset_0_0_0_1px_var(--rule)]">
            <p className="text-[14px] font-semibold text-ink">No chapters yet</p>
            <p className="mt-0.5 text-[13px] leading-snug text-ink-3">
              Your teacher hasn't opened any chapters for you. They appear here as soon as they do.
            </p>
          </div>
        )}

        <header>
          <h1 className="font-serif text-[2.1rem] font-semibold leading-[1.15] tracking-[-0.015em] text-ink sm:text-[2.5rem]">
            Statistics, four times over
          </h1>
          <p className="mt-3 max-w-[38rem] font-serif text-[1.08rem] leading-relaxed text-ink-3">
            Chapters that run from a table of numbers to the research
            frontier. Most are written four times: for a school student, an
            undergraduate, a postgraduate, and someone choosing a research
            problem. Some topics are written only for the levels they belong
            to.
          </p>
          <p className="mt-3 max-w-[38rem] font-serif text-[1.08rem] leading-relaxed text-ink-3">
            Read one level straight through and you have read a whole book at
            that level. Stay on one chapter and climb, and you meet the same
            idea again with the scaffolding the level below had to leave out.
          </p>

          {chapters.length > 0 && (
            <div className="mt-7 max-w-md">
              <div className="flex items-baseline justify-between gap-3 text-[13px]">
                <span className="text-ink-2">
                  <span className="font-semibold tabular-nums text-ink">{done}</span> of{" "}
                  {chapters.length} chapters read at the {LEVEL_NAME[tier]} level
                </span>
              </div>
              <div className="mt-2 h-1 overflow-hidden rounded-full bg-rule">
                <div
                  className="h-full rounded-full bg-good transition-[width] duration-500"
                  style={{ width: `${(done / chapters.length) * 100}%` }}
                />
              </div>
            </div>
          )}
        </header>

        <section className="mt-10" aria-labelledby="levels">
          <h2 id="levels" className="border-b border-rule-strong pb-2 font-serif text-[1.2rem] font-semibold text-ink">
            Pick your level
          </h2>
          <div role="radiogroup" aria-labelledby="levels" className="mt-4 grid gap-2.5 sm:grid-cols-2">
            {TIERS.map((value) => {
              const info = tierInfo.find((entry) => entry.tier === value);
              const active = value === tier;
              return (
                <button
                  key={value}
                  type="button"
                  role="radio"
                  aria-checked={active}
                  onClick={() => onTier(value)}
                  className={`rounded-lg px-4 py-3.5 text-left transition-[box-shadow,background-color] ${
                    active
                      ? "bg-raise shadow-[inset_0_0_0_1px_var(--ink-4)]"
                      : "shadow-[inset_0_0_0_1px_var(--rule)] hover:bg-raise hover:shadow-[inset_0_0_0_1px_var(--rule-strong)]"
                  }`}
                >
                  <span className="flex items-center gap-2">
                    <TierDot tier={value} dim={!active} />
                    <span className="flex-1 text-[14px] font-semibold text-ink">
                      {info?.label ?? value}
                    </span>
                    {active && <span className="text-[12px] text-ink-3">Reading</span>}
                  </span>
                  <span className="mt-1 block text-[13px] leading-snug text-ink-3">
                    {info?.blurb}
                  </span>
                </button>
              );
            })}
          </div>
        </section>

        {next && (
          <Link
            to={`/book/${next.slug}`}
            className="group mt-9 flex flex-col gap-4 rounded-xl border border-rule bg-raise p-5 transition-colors hover:border-rule-strong sm:flex-row sm:items-center sm:gap-6"
          >
            <span className="min-w-0 flex-1">
              <span className="block text-[12.5px] font-medium text-ink-3">
                {done > 0 ? "Carry on" : "Start here"} · Chapter {nextNumber} · {tierLabel}
              </span>
              <span className="mt-1 block font-serif text-[1.35rem] font-semibold leading-snug text-ink">
                {next.title}
              </span>
              <span className="mt-1 block text-[14px] leading-snug text-ink-3">{next.question}</span>
            </span>
            <span className="btn btn-primary self-start sm:self-center">
              {done > 0 ? "Continue" : "Start reading"}
              <span aria-hidden className="transition-transform group-hover:translate-x-0.5">
                →
              </span>
            </span>
          </Link>
        )}

        {elsewhere > 0 && (
          <p className="mt-10 flex flex-wrap items-baseline gap-x-2 text-[13px] text-ink-3">
            {everyLevel
              ? `Every chapter, at every level. The ${elsewhere === 1 ? "topic" : `${elsewhere} topics`} not written at the ${LEVEL_NAME[tier]} level ${elsewhere === 1 ? "is" : "are"} dimmed.`
              : `The ${chapters.length} chapters at the ${LEVEL_NAME[tier]} level. ${elsewhere === 1 ? "1 topic is" : `${elsewhere} topics are`} written for other levels.`}
            <button
              type="button"
              onClick={() => showEveryLevel(!everyLevel)}
              className="text-accent underline decoration-1 underline-offset-[3px]"
            >
              {everyLevel ? `Show the ${LEVEL_NAME[tier]} level only` : "Show every chapter"}
            </button>
          </p>
        )}

        <div className={`${elsewhere > 0 ? "mt-6" : "mt-12"} space-y-11`}>
          {listed.map((part) => {
            const { number, name } = splitPart(part.part);
            const counted = part.chapters.filter((c) => atLevel(c, tier));
            const partDone = counted.filter((c) => read[c.slug]).length;
            return (
              <section key={part.part} aria-labelledby={`part-${number || name}`}>
                <div className="flex items-baseline gap-3 border-b border-rule-strong pb-2">
                  <h2
                    id={`part-${number || name}`}
                    className="min-w-0 flex-1 font-serif text-[1.2rem] font-semibold text-ink"
                  >
                    {number && <span className="mr-2 text-ink-4">Part {number}</span>}
                    {name}
                  </h2>
                  <span className="text-[12.5px] tabular-nums text-ink-4">
                    {partDone} of {counted.length}
                  </span>
                </div>
                <ol>
                  {part.chapters.map((chapter) => {
                    const minutes = chapter.minutes[tier];
                    const here = atLevel(chapter, tier);
                    return (
                      <li key={chapter.slug} className="border-b border-rule">
                        <Link
                          to={`/book/${chapter.slug}`}
                          className={`group -mx-3 flex items-start gap-3 rounded-md px-3 py-3.5 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_4%,transparent)] ${here ? "" : "opacity-60 hover:opacity-100"}`}
                        >
                          <span className="w-6 shrink-0 pt-0.5 text-[13px] tabular-nums text-ink-4">
                            {numbers.get(chapter.slug) ?? ""}
                          </span>
                          <span className="min-w-0 flex-1">
                            <span className="block text-[15px] font-medium leading-snug text-ink group-hover:text-accent">
                              {chapter.title}
                              {chapter.dedicated && <LevelTag levels={chapter.levels} className="ml-2 align-[2px]" />}
                            </span>
                            <span className="mt-0.5 block text-[13.5px] leading-snug text-ink-3">
                              {chapter.question}
                            </span>
                          </span>
                          <span className="flex shrink-0 items-center gap-3 pt-0.5">
                            {shared.has(chapter.slug) && (
                              <span className="hidden rounded-full bg-[color-mix(in_oklab,var(--accent)_10%,transparent)] px-2 py-0.5 text-[11.5px] font-medium text-accent sm:inline">
                                In your course
                              </span>
                            )}
                            {minutes ? (
                              <span className="hidden text-[12.5px] tabular-nums text-ink-4 sm:inline">
                                {minutes} min
                              </span>
                            ) : null}
                            <ReadMark readAt={read[chapter.slug]} />
                          </span>
                        </Link>
                      </li>
                    );
                  })}
                </ol>
              </section>
            );
          })}
        </div>

        <footer className="mt-14 border-t border-rule pt-6 text-[13px] leading-relaxed text-ink-3">
          <p>
            The school tier follows a class 12 statistics syllabus. The
            undergraduate tier follows Wackerly, Mendenhall, and Scheaffer, and
            Weiss. The postgraduate tier follows Casella and Berger, and
            Marden's <em>Mathematical Statistics</em>. The research tier follows
            the literature, and every paper it names carries a link.
          </p>
        </footer>
      </div>
    </div>
  );
}
