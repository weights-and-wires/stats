import { Link, useSearchParams } from "react-router-dom";

import ReadMark from "../components/ReadMark";
import TierSwitch, { LEVEL_NAME, LevelTag } from "../components/TierSwitch";
import { atLevel, type Part, type Tier, type TierInfo } from "../lib/api";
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
  const { user } = useAuth();
  const { course } = useCourse();
  const shared = new Set((course?.chapters ?? []).map((chapter) => chapter.slug));

  const blurb = tierInfo.find((entry) => entry.tier === tier)?.blurb;

  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className="px-5 pb-16 pt-10 sm:px-8 lg:pt-14">
        <div className="contents-page mx-auto">
          <header className="contents-head">
            {user?.role === "student" && shared.size > 0 && (
              <Link
                to="/course"
                className="group mb-8 flex items-center gap-3 border border-rule-strong px-4 py-3 transition-colors hover:border-ink-4"
              >
                <SharedDot />
                <span className="min-w-0 flex-1">
                  <span className="block text-[15px] font-semibold text-ink">
                    Your teachers shared {shared.size === 1 ? "1 chapter" : `${shared.size} chapters`} with you
                  </span>
                  <span className="block text-[14px] leading-snug text-ink-3">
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
                className="group mb-8 flex items-center gap-3 border border-rule-strong px-4 py-3 transition-colors hover:border-ink-4"
              >
                <span className="min-w-0 flex-1">
                  <span className="block text-[15px] font-semibold text-ink">Teaching from this book?</span>
                  <span className="block text-[14px] leading-snug text-ink-3">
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
              <div role="status" className="mb-8 border border-rule-strong px-4 py-3">
                <p className="text-[15px] font-semibold text-ink">No chapters yet</p>
                <p className="mt-0.5 text-[14px] leading-snug text-ink-3">
                  Your teacher hasn't opened any chapters for you. They appear here as soon as they do.
                </p>
              </div>
            )}

            <span className="kicker">Contents</span>
            <h1 className="mt-2 font-serif text-[2.4rem] font-medium leading-[1.08] text-ink text-balance sm:text-[3rem]">
              Statistics, four times over
            </h1>
            <p className="mt-4 max-w-[38rem] text-[1.1rem] leading-relaxed text-ink-3">
              Chapters that run from a table of numbers to the research
              frontier. Most are written four times: for a school student, an
              undergraduate, a postgraduate, and someone choosing a research
              problem. Some topics are written only for the levels they belong
              to.
            </p>
            <p className="mt-3 max-w-[38rem] text-[1.1rem] leading-relaxed text-ink-3">
              Read one level straight through and you have read a whole book at
              that level. Stay on one chapter and climb, and you meet the same
              idea again with the scaffolding the level below had to leave out.
            </p>

            <div className="lesson-meta mt-6 max-w-[38rem]">
              <div>
                <span id="levels">reading level:</span>
                <TierSwitch tier={tier} onChange={onTier} info={tierInfo} />
              </div>
              {chapters.length > 0 && (
                <div>
                  <span className="font-semibold text-ink tabular-nums">{done}</span> of {chapters.length} chapters read
                </div>
              )}
            </div>
            {blurb && <p className="mt-2 max-w-[38rem] text-[14.5px] leading-snug text-ink-3">{blurb}</p>}
          </header>

          <aside className="contents-notes" aria-label="Notes on the book">
            <p>
              <strong>A note on order.</strong> The chapters build on each other. Read one level straight through, or
              stay on a chapter and climb.
            </p>
            {chapters.length > 0 && (
              <p>
                <strong>Time.</strong> {chapters.length} chapters at the {LEVEL_NAME[tier]} level, each marked with its
                minutes.
              </p>
            )}
            {next && (
              <p>
                <strong>{done > 0 ? "Carry on" : "Start here"}.</strong> Chapter {nextNumber}, {next.title}.
              </p>
            )}
            {next && (
              <p>
                <Link to={`/book/${next.slug}`} className="btn btn-primary">
                  {done > 0 ? "Continue" : "Start reading"} at {nextNumber} →
                </Link>
              </p>
            )}
            <p>
              <Link to="/lectures" className="underline decoration-1 underline-offset-[3px] hover:text-ink">
                Lectures and slides
              </Link>
            </p>
            {elsewhere > 0 && (
              <p className="text-[14px]">
                {everyLevel
                  ? `Every chapter, at every level. The ${elsewhere === 1 ? "topic" : `${elsewhere} topics`} not written at the ${LEVEL_NAME[tier]} level ${elsewhere === 1 ? "is" : "are"} dimmed.`
                  : `The ${chapters.length} chapters at the ${LEVEL_NAME[tier]} level. ${elsewhere === 1 ? "1 topic is" : `${elsewhere} topics are`} written for other levels.`}{" "}
                <button
                  type="button"
                  onClick={() => showEveryLevel(!everyLevel)}
                  className="text-forest underline decoration-1 underline-offset-[3px]"
                >
                  {everyLevel ? `Show the ${LEVEL_NAME[tier]} level only` : "Show every chapter"}
                </button>
              </p>
            )}
            <p className="text-[13px]">
              The school tier follows a class 12 statistics syllabus. The undergraduate tier follows Wackerly,
              Mendenhall, and Scheaffer, and Weiss. The postgraduate tier follows Casella and Berger, and Marden's{" "}
              <em>Mathematical Statistics</em>. The research tier follows the literature, and every paper it names
              carries a link.
            </p>
          </aside>

          <div className="contents-body">
            {listed.map((part) => {
              const { number, name } = splitPart(part.part);
              const counted = part.chapters.filter((c) => atLevel(c, tier));
              const partDone = counted.filter((c) => read[c.slug]).length;
              return (
                <section key={part.part} className="contents-part" aria-labelledby={`part-${number || name}`}>
                  <h2 id={`part-${number || name}`} className="contents-part-title">
                    <span>
                      {number && <span className="mr-2">Part {number}</span>}
                      {name}
                    </span>
                    <span className="contents-part-count">
                      {partDone} of {counted.length}
                    </span>
                  </h2>
                  <ol>
                    {part.chapters.map((chapter) => {
                      const minutes = chapter.minutes[tier];
                      const here = atLevel(chapter, tier);
                      return (
                        <li key={chapter.slug} className="border-b border-rule">
                          <Link
                            to={`/book/${chapter.slug}`}
                            className={`contents-row ${here ? "" : "opacity-60 hover:opacity-100"}`}
                          >
                            <span className="contents-num">{numbers.get(chapter.slug) ?? ""}</span>
                            <span className="contents-title">
                              <span className="contents-name">{chapter.title}</span>
                              {chapter.dedicated && <LevelTag levels={chapter.levels} className="self-center" />}
                              <span className="contents-dots" aria-hidden />
                            </span>
                            <span className="contents-meta">
                              {shared.has(chapter.slug) && (
                                <span className="hidden text-[11.5px] font-medium text-accent sm:inline">in your course</span>
                              )}
                              {minutes ? <span className="contents-min">{minutes} min</span> : null}
                              <ReadMark readAt={read[chapter.slug]} />
                            </span>
                            <span className="contents-summary">{chapter.question}</span>
                          </Link>
                        </li>
                      );
                    })}
                  </ol>
                </section>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
