import { Link } from "react-router-dom";

import ReadMark from "../components/ReadMark";
import { TierDot } from "../components/TierSwitch";
import { TIERS, type Part, type Tier, type TierInfo } from "../lib/api";
import { useAuth } from "../lib/auth";
import { splitPart } from "../lib/parts";
import type { ReadMap } from "../lib/progress";

export default function Contents({
  parts,
  tier,
  onTier,
  tierInfo,
  read,
}: {
  parts: Part[];
  tier: Tier;
  onTier: (tier: Tier) => void;
  tierInfo: TierInfo[];
  read: ReadMap;
}) {
  const chapters = parts.flatMap((part) => part.chapters);
  const next = chapters.find((chapter) => !read[chapter.slug]) ?? chapters[0];
  const done = chapters.filter((chapter) => read[chapter.slug]).length;
  const nextNumber = next ? chapters.indexOf(next) + 1 : 0;
  const tierLabel = tierInfo.find((entry) => entry.tier === tier)?.label ?? tier;
  const { user } = useAuth();

  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className="mx-auto max-w-3xl px-5 pb-16 pt-10 sm:px-8 lg:pt-14">
        {user && (
          <Link
            to="/dashboard"
            className="group mb-8 flex items-center gap-3 rounded-lg bg-chrome px-4 py-3 shadow-[inset_0_0_0_1px_var(--rule)] transition-shadow hover:shadow-[inset_0_0_0_1px_var(--rule-strong)]"
          >
            <span className="min-w-0 flex-1">
              <span className="block text-[14px] font-semibold text-ink">
                Welcome back, {(user.name || user.username).trim().split(/\s+/)[0]}
              </span>
              <span className="block text-[13px] leading-snug text-ink-3">
                {user.role === "teacher"
                  ? "Your lessons, your students, and who needs help are on your dashboard."
                  : "Your lessons, your progress, and your slides are on your dashboard."}
              </span>
            </span>
            <span className="btn btn-primary shrink-0">
              Dashboard
              <span aria-hidden className="transition-transform group-hover:translate-x-0.5">
                →
              </span>
            </span>
          </Link>
        )}

        <header>
          <h1 className="font-serif text-[2.1rem] font-semibold leading-[1.15] tracking-[-0.015em] text-ink sm:text-[2.5rem]">
            Statistics, four times over
          </h1>
          <p className="mt-3 max-w-[38rem] font-serif text-[1.08rem] leading-relaxed text-ink-3">
            Twenty-eight chapters that run from a table of numbers to the
            research frontier. Every chapter is written four times: for a
            school student, an undergraduate, a postgraduate, and someone
            choosing a research problem.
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
                  {chapters.length} chapters read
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
            to={`/chapters/${next.slug}`}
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

        <div className="mt-12 space-y-11">
          {parts.map((part) => {
            const { number, name } = splitPart(part.part);
            const partDone = part.chapters.filter((c) => read[c.slug]).length;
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
                    {partDone} of {part.chapters.length}
                  </span>
                </div>
                <ol>
                  {part.chapters.map((chapter) => {
                    const minutes = chapter.minutes[tier];
                    return (
                      <li key={chapter.slug} className="border-b border-rule">
                        <Link
                          to={`/chapters/${chapter.slug}`}
                          className="group -mx-3 flex items-start gap-3 rounded-md px-3 py-3.5 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_4%,transparent)]"
                        >
                          <span className="w-6 shrink-0 pt-0.5 text-[13px] tabular-nums text-ink-4">
                            {chapters.indexOf(chapter) + 1}
                          </span>
                          <span className="min-w-0 flex-1">
                            <span className="block text-[15px] font-medium leading-snug text-ink group-hover:text-accent">
                              {chapter.title}
                            </span>
                            <span className="mt-0.5 block text-[13.5px] leading-snug text-ink-3">
                              {chapter.question}
                            </span>
                          </span>
                          <span className="flex shrink-0 items-center gap-3 pt-0.5">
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
