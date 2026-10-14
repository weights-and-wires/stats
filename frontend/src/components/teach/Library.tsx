import { Fragment, useMemo, useState } from "react";
import { Link } from "react-router-dom";

import TierSwitch, { LevelTag, TIER_LABEL, writtenFor } from "../TierSwitch";
import Markdown from "../Markdown";
import { api, nearestTier, type ChapterOverview, type Tier, type TierOverview } from "../../lib/api";
import { splitPart } from "../../lib/parts";
import { Chevron, Failure, Loading, formatDate, loadChapter, plural, useLoad } from "./kit";

/** The counts a row shows, in the order the columns run. */
const COUNTS = [
  { key: "sections", label: "Sections", short: "Sec" },
  { key: "demos", label: "Demos", short: "Demo" },
  { key: "questions", label: "Self-check questions", short: "Qs" },
  { key: "classwork", label: "Classwork problems", short: "CW" },
  { key: "homework", label: "Homework problems", short: "HW" },
  { key: "slides", label: "Slides", short: "Slides" },
] as const;

type CountKey = (typeof COUNTS)[number]["key"];

/** One count for a tier. Sections and demos arrive as lists, the rest as numbers. */
function count(info: TierOverview, key: CountKey | "minutes"): number {
  if (key === "sections") return info.sections.length;
  if (key === "demos") return info.demos.length;
  return info[key] ?? 0;
}

/**
 * Everything the book can teach, one row per chapter at one level: how long it
 * takes, and how many sections, demos, questions, problems, and slides it has.
 * A row opens onto its sections and problems, and onto a button that starts
 * the lesson wizard with the chapter and level already picked.
 */
export default function Library() {
  const overview = useLoad(() => api.overview(), []);
  const [tier, setTier] = useState<Tier>("undergrad");
  const [part, setPart] = useState("");
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState<string | null>(null);

  const chapters = overview.data?.chapters ?? [];
  const partNames = useMemo(() => [...new Set(chapters.map((chapter) => chapter.part))], [chapters]);

  const term = query.trim().toLowerCase();
  const shown = chapters.filter(
    (chapter) =>
      (!part || chapter.part === part) &&
      (!term ||
        chapter.title.toLowerCase().includes(term) ||
        chapter.question.toLowerCase().includes(term) ||
        chapter.summary.toLowerCase().includes(term) ||
        (chapter.tiers[tier]?.sections ?? []).some((section) => section.title.toLowerCase().includes(term))),
  );
  const groups = partNames
    .map((name) => ({ name, chapters: shown.filter((chapter) => chapter.part === name) }))
    .filter((group) => group.chapters.length > 0);

  if (overview.error && !overview.data) return <Failure error={overview.error} onRetry={overview.reload} />;
  if (!overview.data) return <Loading label="Loading the library…" />;

  const totals = overview.data.totals;

  // The tier's own totals, for the filter bar: the overview's totals count
  // every tier together.
  const atTier = (key: CountKey | "minutes") =>
    chapters.reduce((sum, chapter) => {
      const info = chapter.tiers[tier];
      return info ? sum + count(info, key) : sum;
    }, 0);

  return (
    <div>
      <dl className="grid grid-cols-3 gap-px overflow-hidden rounded-lg bg-rule shadow-[inset_0_0_0_1px_var(--rule)] sm:grid-cols-7">
        {[
          ["Chapters", totals.chapters],
          ["Sections", totals.sections],
          ["Demos", totals.demos],
          ["Questions", totals.questions],
          ["Classwork", totals.classwork],
          ["Homework", totals.homework],
          ["Slides", totals.slides],
        ].map(([label, value], index) => (
          // Seven totals don't fill a three-column grid, so on a phone the
          // chapter count takes a row of its own.
          <div key={label} className={`bg-raise px-3 py-2.5 ${index === 0 ? "col-span-3 sm:col-span-1" : ""}`}>
            <dt className="text-[11.5px] text-ink-3">{label}</dt>
            <dd className="mt-0.5 font-serif text-[1.3rem] font-semibold tabular-nums leading-tight text-ink">
              {value}
            </dd>
          </div>
        ))}
      </dl>
      <p className="mt-2 text-[12px] text-ink-4">Totals across every level.</p>

      <div className="mt-5 flex flex-wrap items-center gap-2">
        <div className="max-w-full overflow-x-auto [scrollbar-width:none]">
          <TierSwitch tier={tier} onChange={setTier} />
        </div>
        <select
          aria-label="Part"
          value={part}
          onChange={(event) => setPart(event.target.value)}
          className="field w-auto! max-w-full py-1.5!"
        >
          <option value="">All parts</option>
          {partNames.map((name) => {
            const split = splitPart(name);
            return (
              <option key={name} value={name}>
                {split.number ? `Part ${split.number}: ${split.name}` : split.name}
              </option>
            );
          })}
        </select>
        <input
          type="search"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Find a chapter or section"
          aria-label="Find a chapter or section"
          className="field min-w-0 flex-1 py-1.5! sm:max-w-64"
        />
      </div>
      <p className="mt-2 text-[12.5px] text-ink-3">
        At the {TIER_LABEL[tier].toLowerCase()} level: {atTier("minutes")} min of reading, {atTier("sections")}{" "}
        sections, {atTier("slides")} slides, {atTier("classwork") + atTier("homework")} problems.
      </p>

      {groups.length === 0 && (
        <p className="py-10 text-center text-[13px] text-ink-3">No chapter matches those filters.</p>
      )}

      <div className="mt-4 overflow-x-auto overscroll-x-contain">
        <table className="w-full min-w-0 border-collapse text-left">
          <thead className="sr-only md:not-sr-only">
            <tr className="border-b border-rule-strong text-[11.5px] font-medium text-ink-3">
              <th scope="col" className="w-8 py-2 pr-2 font-medium">
                #
              </th>
              <th scope="col" className="py-2 pr-3 font-medium">
                Chapter
              </th>
              <th scope="col" className="hidden py-2 pr-3 text-right font-medium md:table-cell" title="Minutes of reading">
                Min
              </th>
              {COUNTS.map((count) => (
                <th
                  key={count.key}
                  scope="col"
                  title={count.label}
                  className="hidden py-2 pr-3 text-right font-medium md:table-cell"
                >
                  {count.short}
                </th>
              ))}
              <th scope="col" className="hidden py-2 font-medium md:table-cell">
                <span className="sr-only">Planned</span>
              </th>
            </tr>
          </thead>
          {groups.map((group) => {
            const split = splitPart(group.name);
            return (
              <tbody key={group.name}>
                <tr>
                  <th colSpan={10} scope="colgroup" className="pb-1.5 pt-6 text-left">
                    <span className="font-serif text-[1.05rem] font-semibold text-ink">
                      {split.number && <span className="mr-2 text-ink-4">Part {split.number}</span>}
                      {split.name}
                    </span>
                  </th>
                </tr>
                {group.chapters.map((chapter) => (
                  <Row
                    key={chapter.slug}
                    chapter={chapter}
                    tier={tier}
                    open={open === chapter.slug}
                    onToggle={() => setOpen((current) => (current === chapter.slug ? null : chapter.slug))}
                  />
                ))}
              </tbody>
            );
          })}
        </table>
      </div>
    </div>
  );
}

function Row({
  chapter,
  tier,
  open,
  onToggle,
}: {
  chapter: ChapterOverview;
  tier: Tier;
  open: boolean;
  onToggle: () => void;
}) {
  const info = chapter.tiers[tier];
  const planned = chapter.used_in.length;

  return (
    <Fragment>
      <tr className={`border-b border-rule text-[13px] ${open ? "bg-chrome" : ""} ${info ? "" : "text-ink-4"}`}>
        <td className="w-8 py-2.5 pr-2 align-top tabular-nums text-ink-4">{chapter.index}</td>
        <td className="py-1.5 pr-3 align-top">
          <button
            type="button"
            onClick={onToggle}
            aria-expanded={open}
            className="group -mx-1.5 flex w-[calc(100%+0.75rem)] items-start gap-2 rounded-md px-1.5 py-1 text-left"
          >
            <span className="min-w-0 flex-1">
              <span className={`block text-[14px] font-medium leading-snug group-hover:text-accent ${info ? "text-ink" : ""}`}>
                {chapter.title}
                {chapter.dedicated && <LevelTag levels={chapter.levels} className="ml-2 align-[1px]" />}
              </span>
              <span className="mt-0.5 block text-[12.5px] leading-snug text-ink-3 md:hidden">
                {info
                  ? `${info.minutes ?? "?"} min · ${plural(info.sections.length, "section")} · ${plural(info.slides, "slide")} · ${plural(info.classwork + info.homework, "problem")}`
                  : chapter.dedicated
                    ? "Not at this level"
                    : `Not written at the ${TIER_LABEL[tier].toLowerCase()} level`}
                {planned > 0 && ` · planned ${planned}×`}
              </span>
            </span>
            <span className="pt-1">
              <Chevron open={open} />
            </span>
          </button>
        </td>
        <td className="hidden py-2.5 pr-3 text-right align-top tabular-nums text-ink-3 md:table-cell">
          {info?.minutes ?? "—"}
        </td>
        {COUNTS.map((column) => (
          <td key={column.key} className="hidden py-2.5 pr-3 text-right align-top tabular-nums text-ink-2 md:table-cell">
            {info ? count(info, column.key) : "—"}
          </td>
        ))}
        <td className="hidden py-2.5 align-top md:table-cell">
          {planned > 0 && (
            <span
              title={`Planned in ${plural(planned, "lesson")}`}
              className="inline-flex h-5 items-center rounded-full px-1.5 text-[11px] font-medium text-good shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--good)_35%,transparent)]"
            >
              {planned}×
            </span>
          )}
        </td>
      </tr>
      {open && (
        <tr className="border-b border-rule bg-chrome">
          <td colSpan={10} className="px-2 pb-5 pt-1 sm:px-10">
            <Details chapter={chapter} tier={tier} />
          </td>
        </tr>
      )}
    </Fragment>
  );
}

function Details({ chapter, tier }: { chapter: ChapterOverview; tier: Tier }) {
  const info = chapter.tiers[tier];
  const body = useLoad(() => loadChapter(chapter.slug), [chapter.slug]);
  const problems = body.data?.tiers[tier]?.problems;
  const available = (Object.keys(chapter.tiers) as Tier[]).filter((t) => chapter.tiers[t]);

  return (
    <div className="text-[13px]">
      {chapter.question && <p className="font-serif text-[1rem] italic leading-snug text-ink-3">{chapter.question}</p>}

      {!info && (
        <p className="mt-3 text-ink-3">
          {chapter.dedicated
            ? writtenFor(chapter.levels)
            : `This chapter has no text at the ${TIER_LABEL[tier].toLowerCase()} level. It's written at ${available
                .map((t) => TIER_LABEL[t].toLowerCase())
                .join(", ")}.`}
        </p>
      )}

      {info && (
        <div className="mt-3 grid gap-5 md:grid-cols-2">
          <div>
            <p className="text-[12px] font-semibold text-ink-3">Sections</p>
            <ol className="mt-1.5 space-y-1">
              {info.sections.map((section, index) => (
                <li key={section.id} className="flex gap-2 leading-snug text-ink-2">
                  <span className="w-6 shrink-0 tabular-nums text-ink-4">§{index + 1}</span>
                  <span className="min-w-0 flex-1">
                    <Markdown variant="inline">{section.title}</Markdown>
                  </span>
                </li>
              ))}
            </ol>
            {info.demos.length > 0 && (
              <p className="mt-3 leading-snug text-ink-3">
                <span className="font-semibold">Demos: </span>
                {info.demos.join(", ")}
              </p>
            )}
          </div>

          <div>
            {(["classwork", "homework"] as const).map((kind) => (
              <div key={kind} className="mb-3">
                <p className="text-[12px] font-semibold text-ink-3">
                  {kind === "classwork" ? "Classwork" : "Homework"}{" "}
                  <span className="font-normal tabular-nums text-ink-4">{info[kind]}</span>
                </p>
                {info[kind] === 0 ? (
                  <p className="mt-1 text-ink-4">None at this level.</p>
                ) : problems ? (
                  <ol className="mt-1.5 space-y-1">
                    {problems[kind].map((problem, index) => (
                      <li key={index} className="flex gap-2 leading-snug text-ink-2">
                        <span className="w-6 shrink-0 tabular-nums text-ink-4">{index + 1}</span>
                        <span className="min-w-0 flex-1">
                          <Markdown variant="inline">{problem.title}</Markdown>
                        </span>
                      </li>
                    ))}
                  </ol>
                ) : body.error ? (
                  <p className="mt-1 text-ink-4">Couldn't load the problem titles.</p>
                ) : (
                  <p className="mt-1 text-ink-4">Loading…</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {chapter.used_in.length > 0 && (
        <div className="mt-2">
          <p className="text-[12px] font-semibold text-ink-3">Already planned</p>
          <ul className="mt-1 space-y-0.5">
            {chapter.used_in.map((use) => (
              <li key={use.lesson_id} className="text-ink-2">
                <Link to={`/teach/lessons/${use.lesson_id}`} className="text-accent underline decoration-1 underline-offset-[3px]">
                  {use.class_name || "Lesson without a class"}
                </Link>
                <span className="text-ink-3">
                  {" "}
                  · {TIER_LABEL[use.tier]}
                  {use.scheduled_on ? ` · ${formatDate(use.scheduled_on)}` : ""}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="mt-4 flex flex-wrap gap-2">
        {info && (
          <Link to={`/slides/${chapter.slug}/${tier}`} className="btn btn-secondary">
            Preview slides
          </Link>
        )}
        <Link to={`/book/${chapter.slug}`} className="btn btn-secondary">
          Read
        </Link>
        <Link to={`/teach/book/${chapter.slug}`} className="btn btn-secondary">
          Open in the teaching book
        </Link>
        <Link
          to={`/teach/lessons/new?chapter=${encodeURIComponent(chapter.slug)}&tier=${info ? tier : nearestTier(available, tier)}`}
          className="btn btn-primary"
        >
          Create lesson from this
        </Link>
      </div>
    </div>
  );
}
