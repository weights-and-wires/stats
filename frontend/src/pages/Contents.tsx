import { Link } from "react-router-dom";

import Mark from "../components/Mark";
import TierSwitch from "../components/TierSwitch";
import { TIERS, type Part, type Tier, type TierInfo } from "../lib/api";
import type { ReadMap } from "../lib/progress";

const SWATCH: Record<Tier, string> = {
  school: "var(--color-school-500)",
  undergrad: "var(--color-undergrad-500)",
  postgrad: "var(--color-postgrad-500)",
  research: "var(--color-research-500)",
};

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

  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className="mx-auto max-w-5xl px-5 py-10 sm:px-8 lg:py-16">
        <header className="max-w-3xl">
          <div className="flex items-center gap-2">
            <Mark size={18} />
            <p className="text-[11px] font-medium uppercase tracking-[0.18em] text-ink-400">
              Chance and evidence
            </p>
          </div>
          <h1 className="mt-3 text-[2.6rem] font-semibold leading-[1.08] tracking-tight text-ink-100 sm:text-[3.2rem]">
            Statistics, four times over.
          </h1>
          <p className="mt-4 text-[1.05rem] leading-relaxed text-ink-300">
            Twenty-eight chapters that run from a table of numbers to the
            research frontier. Every chapter is written four times: once for a
            school student, once for an undergraduate, once for a postgraduate,
            and once for someone choosing a research problem.
          </p>
          <p className="mt-3 text-[1.05rem] leading-relaxed text-ink-400">
            Read one level straight through and you have read a whole book at
            that level. Stay on one chapter and climb, and you meet the same
            idea four times, each time with the scaffolding the level below had
            to leave out. Nothing on the way up says the level below was wrong.
          </p>
        </header>

        <section className="mt-9">
          <p className="mb-3 text-[11px] font-medium uppercase tracking-[0.14em] text-ink-400">
            Pick your altitude
          </p>
          <TierSwitch tier={tier} onChange={onTier} info={tierInfo} size="large" />
          <div className="mt-4 grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
            {TIERS.map((value) => {
              const info = tierInfo.find((entry) => entry.tier === value);
              const active = value === tier;
              return (
                <button
                  key={value}
                  type="button"
                  onClick={() => onTier(value)}
                  className={`rounded-lg border p-3.5 text-left transition ${
                    active
                      ? "border-tier-500/40 bg-tier-500/8"
                      : "border-ink-800 bg-ink-900/50 hover:border-ink-700"
                  }`}
                >
                  <span className="flex items-center gap-2">
                    <span
                      className="size-2 rounded-full"
                      style={{ background: SWATCH[value], opacity: active ? 1 : 0.5 }}
                    />
                    <span className="text-[13px] font-medium text-ink-100">
                      {info?.label ?? value}
                    </span>
                  </span>
                  <span className="mt-1.5 block text-[12px] leading-snug text-ink-400">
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
            className="group mt-9 flex items-center gap-4 rounded-xl border border-tier-500/30 bg-gradient-to-br from-tier-500/12 to-tier-500/4 p-5 transition hover:border-tier-500/55 hover:from-tier-500/18"
          >
            <span className="min-w-0 flex-1">
              <span className="text-[11px] font-medium uppercase tracking-[0.14em] text-tier-400">
                {done > 0 ? `Carry on — ${done} of ${chapters.length} read` : "Start at the beginning"}
              </span>
              <span className="mt-1.5 block text-lg font-medium text-ink-100">
                {next.title}
              </span>
              <span className="mt-1 block text-[13.5px] leading-snug text-ink-300">
                {next.question}
              </span>
            </span>
            <span className="flex size-8 shrink-0 items-center justify-center rounded-full border border-tier-500/30 text-tier-400 transition group-hover:translate-x-0.5 group-hover:border-tier-500/60 group-hover:bg-tier-500/15">
              <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden>
                <path
                  d="M2 7h9m-3.5-4 4 4-4 4"
                  stroke="currentColor"
                  strokeWidth="1.6"
                  fill="none"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            </span>
          </Link>
        )}

        <div className="mt-12 space-y-10">
          {parts.map((part) => (
            <section key={part.part}>
              <h2 className="mb-4 flex items-baseline gap-3 text-[12px] font-medium uppercase tracking-[0.14em] text-ink-400">
                <span>{part.part}</span>
                <span className="h-px flex-1 bg-ink-800" />
              </h2>
              <ul className="grid gap-2.5 sm:grid-cols-2">
                {part.chapters.map((chapter) => {
                  const readAt = read[chapter.slug];
                  return (
                    <li key={chapter.slug}>
                      <Link
                        to={`/chapters/${chapter.slug}`}
                        className="flex h-full flex-col rounded-lg border border-ink-800 bg-ink-900/60 p-4 transition duration-150 hover:-translate-y-px hover:border-tier-500/35 hover:bg-ink-850"
                      >
                        <span className="mb-1.5 flex items-center gap-2">
                          <span
                            className="size-1.5 shrink-0 rounded-full"
                            style={{
                              background: readAt
                                ? SWATCH[readAt]
                                : "var(--color-ink-700)",
                            }}
                          />
                          <span className="font-mono text-[10.5px] tabular-nums text-ink-600">
                            {chapter.slug.slice(0, 2)}
                          </span>
                          <span className="min-w-0 flex-1 truncate text-[14px] font-medium text-ink-100">
                            {chapter.title}
                          </span>
                          {chapter.minutes[tier] && (
                            <span className="shrink-0 font-mono text-[10.5px] tabular-nums text-ink-600">
                              {chapter.minutes[tier]}m
                            </span>
                          )}
                        </span>
                        <span className="text-[12.5px] leading-snug text-ink-400">
                          {chapter.question}
                        </span>
                      </Link>
                    </li>
                  );
                })}
              </ul>
            </section>
          ))}
        </div>

        <footer className="mt-14 border-t border-ink-800 pt-6 text-[12.5px] leading-relaxed text-ink-500">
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
