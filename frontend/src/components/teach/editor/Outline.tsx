/**
 * Everything one tier of a chapter holds, as a tree of checkboxes: the core
 * sections, the "Going deeper" sections, the tier's student and teacher slides, classwork,
 * homework, and the practice pool. The teacher picks what the lesson teaches
 * here, with bulk actions for the common cuts and filters for the problems.
 */

import { useMemo, useState, type ReactNode } from "react";

import Markdown from "../../Markdown";
import { KIND_LABEL } from "../../../lib/outline";
import { tierSlides, type Chapter, type Problem, type ProblemRef, type Slide, type Tier } from "../../../lib/api";
import { resolveRef } from "../../../lib/lessons";
import { PRACTICE_STEP } from "../../Problems";
import { ArrowDownIcon, ArrowUpIcon, Chevron, plural } from "../kit";
import { NO_FILTER, ProblemChips, ProblemFilterBar, filterActive, matches, type ProblemFilter } from "../ProblemChips";
import {
  chosenPractice,
  chosenProblems,
  chosenSections,
  counts,
  movePractice,
  normalPractice,
  normalProblems,
  normalSections,
  slideShown,
  tierParts,
  togglePractice,
  toggleProblem,
  toggleSection,
  toggleSlide,
  type Draft,
} from "./draft";

export type OutlineValue = Pick<Draft, "sections" | "problems" | "practice" | "hidden_slides" | "practice_visible" | "practice_more">;

export default function Outline({
  chapter,
  tier,
  value,
  onChange,
  onFocus,
}: {
  chapter: Chapter;
  tier: Tier;
  value: OutlineValue;
  onChange: (patch: Partial<OutlineValue>) => void;
  /** Called with a section id or problem ref when the teacher wants to see it in the preview. */
  onFocus?: (id: string) => void;
}) {
  const parts = tierParts(chapter, tier);
  const body = chapter.tiers[tier];
  const [filter, setFilter] = useState<ProblemFilter>(NO_FILTER);
  const tally = counts(value, parts);
  const sections = new Set(chosenSections(value, parts));
  const problems = new Set(chosenProblems(value, parts));
  const practice = chosenPractice(value, parts);
  const practiceSet = new Set(practice);

  const problemOf = (ref: ProblemRef): Problem | null => resolveRef(chapter, ref)?.problem ?? null;
  const allProblems = useMemo(
    () => [...parts.classwork, ...parts.homework, ...parts.pool].map((ref) => problemOf(ref)).filter((p): p is Problem => !!p),
    // Problems are fixed for a chapter and tier.
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [chapter, tier],
  );
  const shown = (refs: ProblemRef[]) => refs.filter((ref) => {
    const problem = problemOf(ref);
    return problem ? matches(problem, filter) : false;
  });
  const filtering = filterActive(filter);

  if (!body) return <p className="text-[13.5px] text-ink-3">This chapter isn't written at this level.</p>;

  const bulk: { label: string; hint: string; apply: () => void }[] = [
    {
      label: "Everything",
      hint: "Every section, deep ones included, every problem, the whole pool, and every slide",
      apply: () =>
        onChange({
          sections: normalSections([...parts.core, ...parts.deep].map((s) => s.id), parts),
          problems: null,
          practice: null,
          hidden_slides: [],
        }),
    },
    {
      label: "Core text only",
      hint: "Every core section and none of Going deeper",
      apply: () => onChange({ sections: null }),
    },
    {
      label: "Classwork only",
      hint: "Classwork, and no homework",
      apply: () => onChange({ problems: normalProblems(parts.classwork, parts) }),
    },
    {
      label: "Clear",
      hint: "Nothing picked, to build the lesson up item by item",
      apply: () => onChange({ sections: [], problems: [], practice: [], hidden_slides: [...parts.slides] }),
    },
  ];

  return (
    <div className="space-y-3">
      <div className="rounded-lg bg-chrome p-2.5 shadow-[inset_0_0_0_1px_var(--rule)]">
        <p className="px-0.5 text-[12px] text-ink-3">
          {tally.core[0]}/{tally.core[1]} sections
          {tally.deep[1] > 0 && ` · ${tally.deep[0]}/${tally.deep[1]} deep`}
          {tally.slides[1] > 0 && ` · ${tally.slides[0]}/${tally.slides[1]} student slides`}
          {tally.teacherSlides[1] > 0 && ` · ${tally.teacherSlides[0]}/${tally.teacherSlides[1]} teacher slides`}
          {` · ${tally.problems[0]}/${tally.problems[1]} problems`}
          {tally.practice[1] > 0 && ` · ${tally.practice[0]}/${tally.practice[1]} practice`}
        </p>
        <div className="mt-2 flex flex-wrap gap-1.5" role="group" aria-label="Pick in bulk">
          {bulk.map((action) => (
            <button key={action.label} type="button" title={action.hint} onClick={action.apply} className="btn btn-secondary min-h-7! px-2.5! text-[12.5px]!">
              {action.label}
            </button>
          ))}
        </div>
      </div>

      <Group
        title="Reading"
        count={tally.core}
        onAll={() => onChange({ sections: normalSections([...parts.core.map((s) => s.id), ...parts.deep.filter((s) => sections.has(s.id)).map((s) => s.id)], parts) })}
        onNone={() => onChange({ sections: normalSections(parts.deep.filter((s) => sections.has(s.id)).map((s) => s.id), parts) })}
      >
        {parts.core.map((section, index) => (
          <Row
            key={section.id}
            checked={sections.has(section.id)}
            onToggle={() => onChange({ sections: toggleSection(value, parts, section.id) })}
            number={`§${index + 1}`}
            label={section.title}
            meta={section.kind !== "concept" ? KIND_LABEL[section.kind] : undefined}
            onFocus={onFocus ? () => onFocus(section.id) : undefined}
          />
        ))}
      </Group>

      {parts.deep.length > 0 && (
        <Group
          title="Going deeper"
          count={tally.deep}
          hint={body.deep?.minutes ? `${body.deep.minutes} min of extra reading beyond the core text.` : "Extra reading beyond the core text."}
          onAll={() => onChange({ sections: normalSections([...sections, ...parts.deep.map((s) => s.id)], parts) })}
          onNone={() => onChange({ sections: normalSections([...sections].filter((id) => !id.startsWith("d-")), parts) })}
        >
          {parts.deep.map((section, index) => (
            <Row
              key={section.id}
              checked={sections.has(section.id)}
              onToggle={() => onChange({ sections: toggleSection(value, parts, section.id) })}
              number={`D${index + 1}`}
              label={section.title}
              onFocus={onFocus ? () => onFocus(section.id) : undefined}
            />
          ))}
        </Group>
      )}

      <SlideGroup
        title="Student slides"
        slides={tierSlides(chapter, tier, "student")}
        count={tally.slides}
        hint="The lecture's frames, which students page through. A hidden slide's stretch of the video is skipped for students too."
        empty="This level's lecture isn't ready yet, so it has no student slides."
        value={value}
        onChange={onChange}
      />
      <SlideGroup
        title="Teacher slides"
        slides={tierSlides(chapter, tier, "teacher")}
        count={tally.teacherSlides}
        hint="The authored deck with speaker notes, which only you present. Students never get these."
        empty="This level has no teacher slides yet."
        value={value}
        onChange={onChange}
      />

      {allProblems.length > 0 && (
        <div className="pt-1">
          <ProblemFilterBar problems={allProblems} filter={filter} onChange={setFilter} idPrefix="outline" />
        </div>
      )}

      {(["classwork", "homework"] as const).map((kind) => {
        const refs = parts[kind];
        if (refs.length === 0) return null;
        const visible = shown(refs);
        return (
          <Group
            key={kind}
            title={kind === "classwork" ? "Classwork" : "Homework"}
            count={[refs.filter((ref) => problems.has(ref)).length, refs.length]}
            onAll={() => onChange({ problems: normalProblems([...problems, ...(filtering ? visible : refs)], parts) })}
            onNone={() => {
              const drop = new Set(filtering ? visible : refs);
              onChange({ problems: normalProblems([...problems].filter((ref) => !drop.has(ref)), parts) });
            }}
            allLabel={filtering ? "Add shown" : undefined}
            noneLabel={filtering ? "Remove shown" : undefined}
          >
            {visible.length === 0 && <p className="py-2 text-[13px] text-ink-4">No {kind} matches the filters.</p>}
            {visible.map((ref) => {
              const problem = problemOf(ref)!;
              return (
                <Row
                  key={ref}
                  checked={problems.has(ref)}
                  onToggle={() => onChange({ problems: toggleProblem(value, parts, ref) })}
                  number={String(Number(ref.split(":")[2]) + 1)}
                  label={problem.title}
                  chips={<ProblemChips problem={problem} />}
                  onFocus={onFocus ? () => onFocus(ref) : undefined}
                />
              );
            })}
          </Group>
        );
      })}

      {parts.pool.length > 0 && (
        <Group
          title="Practice pool"
          count={tally.practice}
          onAll={() => onChange({ practice: normalPractice([...practice, ...(filtering ? shown(parts.pool) : parts.pool)], parts) })}
          onNone={() => {
            const drop = new Set(filtering ? shown(parts.pool) : parts.pool);
            onChange({ practice: practice.filter((ref) => !drop.has(ref)) });
          }}
          allLabel={filtering ? "Add shown" : undefined}
          noneLabel={filtering ? "Remove shown" : undefined}
        >
          <PoolSettings value={value} onChange={onChange} chosen={practice.length} />
          {practice.length > 0 && (
            <div className="mb-2 mt-3">
              <p className="text-[12px] font-semibold text-ink-3">In the order students see them</p>
              <ol className="mt-1 space-y-1">
                {practice.map((ref, index) => {
                  const problem = problemOf(ref);
                  const first = index < value.practice_visible;
                  return (
                    <li key={ref} className="flex items-center gap-2 rounded-md bg-chrome py-1 pl-2 pr-1 text-[12.5px] shadow-[inset_0_0_0_1px_var(--rule)]">
                      <span className="w-5 shrink-0 text-right tabular-nums text-ink-4">{index + 1}</span>
                      <span className="min-w-0 flex-1 truncate text-ink-2">
                        <Markdown variant="inline">{problem?.title ?? ref}</Markdown>
                      </span>
                      <span className={`hidden shrink-0 text-[11px] sm:inline ${first ? "text-good" : "text-ink-4"}`}>
                        {first ? "Shown first" : value.practice_more ? "Solve more" : "Not shown"}
                      </span>
                      <button
                        type="button"
                        className="icon-btn size-7! min-h-0! disabled:opacity-30"
                        aria-label={`Move earlier: ${problem?.title ?? ref}`}
                        disabled={index === 0}
                        onClick={() => onChange({ practice: movePractice(value, parts, ref, -1) })}
                      >
                        <ArrowUpIcon />
                      </button>
                      <button
                        type="button"
                        className="icon-btn size-7! min-h-0! disabled:opacity-30"
                        aria-label={`Move later: ${problem?.title ?? ref}`}
                        disabled={index === practice.length - 1}
                        onClick={() => onChange({ practice: movePractice(value, parts, ref, 1) })}
                      >
                        <ArrowDownIcon />
                      </button>
                    </li>
                  );
                })}
              </ol>
            </div>
          )}
          <p className="mt-3 text-[12px] font-semibold text-ink-3">The pool</p>
          {shown(parts.pool).length === 0 && <p className="py-2 text-[13px] text-ink-4">No pool problem matches the filters.</p>}
          {shown(parts.pool).map((ref) => {
            const problem = problemOf(ref)!;
            return (
              <Row
                key={ref}
                checked={practiceSet.has(ref)}
                onToggle={() => onChange({ practice: togglePractice(value, parts, ref) })}
                number={String(Number(ref.split(":")[2]) + 1)}
                label={problem.title}
                chips={<ProblemChips problem={problem} />}
                onFocus={onFocus ? () => onFocus(ref) : undefined}
              />
            );
          })}
        </Group>
      )}
    </div>
  );
}

function PoolSettings({
  value,
  onChange,
  chosen,
}: {
  value: OutlineValue;
  onChange: (patch: Partial<OutlineValue>) => void;
  chosen: number;
}) {
  if (chosen === 0) {
    return (
      <p className="mt-1 rounded-lg bg-chrome p-2.5 text-[12.5px] leading-snug text-ink-3 shadow-[inset_0_0_0_1px_var(--rule)]">
        No practice problems. Include some from the pool to set how many students see first.
      </p>
    );
  }
  return (
    <div className="mt-1 grid gap-2 rounded-lg bg-chrome p-2.5 shadow-[inset_0_0_0_1px_var(--rule)] sm:grid-cols-2">
      <label className="flex items-center gap-2 text-[12.5px] text-ink-2">
        <span className="shrink-0">Show first</span>
        <input
          type="number"
          min={1}
          max={50}
          inputMode="numeric"
          value={value.practice_visible}
          onChange={(event) => {
            const n = Math.round(Number(event.target.value));
            if (Number.isFinite(n) && n >= 1 && n <= 50) onChange({ practice_visible: n });
          }}
          className="field w-16! py-1! text-center"
          aria-label="How many practice problems a student sees first"
        />
        <span className="text-ink-4">of {plural(chosen, "problem")}</span>
      </label>
      <label className="flex min-h-8 cursor-pointer items-center gap-2 text-[12.5px] text-ink-2">
        <input
          type="checkbox"
          checked={value.practice_more}
          onChange={(event) => onChange({ practice_more: event.target.checked })}
          className="size-4 accent-[var(--accent)]"
        />
        Allow Solve more
      </label>
      <p className="text-[11.5px] leading-snug text-ink-4 sm:col-span-2">
        Students see {plural(Math.min(value.practice_visible, chosen), "practice problem")} first, and their progress
        asks for that many.{" "}
        {value.practice_more
          ? `Solve more lets them open the rest, ${PRACTICE_STEP} at a time.`
          : "Turn on Allow Solve more to let them open the rest."}
      </p>
    </div>
  );
}

function Group({
  title,
  count,
  hint,
  onAll,
  onNone,
  allLabel = "All",
  noneLabel = "None",
  defaultOpen = true,
  children,
}: {
  title: string;
  count: [number, number];
  hint?: string;
  onAll?: () => void;
  onNone?: () => void;
  allLabel?: string;
  noneLabel?: string;
  defaultOpen?: boolean;
  children: ReactNode;
}) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <section className="rounded-lg shadow-[inset_0_0_0_1px_var(--rule)]">
      <div className="flex items-center gap-2 px-2.5 py-1.5">
        <button type="button" aria-expanded={open} onClick={() => setOpen((v) => !v)} className="flex min-h-8 min-w-0 flex-1 items-center gap-2 text-left">
          <Chevron open={open} />
          <span className="text-[13.5px] font-semibold text-ink">{title}</span>
          <span className="text-[12px] tabular-nums text-ink-4">
            {count[0]}/{count[1]}
          </span>
        </button>
        {onAll && (
          <button type="button" className="btn btn-ghost min-h-7! px-2! text-[12px]!" onClick={onAll}>
            {allLabel}
          </button>
        )}
        {onNone && (
          <button type="button" className="btn btn-ghost min-h-7! px-2! text-[12px]!" onClick={onNone}>
            {noneLabel}
          </button>
        )}
      </div>
      {open && (
        <div className="border-t border-rule px-2.5 pb-2 pt-1">
          {hint && <p className="pb-1 pt-1 text-[11.5px] leading-snug text-ink-4">{hint}</p>}
          {children}
        </div>
      )}
    </section>
  );
}

function Row({
  checked,
  onToggle,
  number,
  label,
  meta,
  chips,
  onFocus,
}: {
  checked: boolean;
  onToggle: () => void;
  number: string;
  label: string;
  meta?: string;
  chips?: ReactNode;
  onFocus?: () => void;
}) {
  return (
    <div className="flex items-start gap-2.5 py-1.5">
      <input
        type="checkbox"
        checked={checked}
        onChange={onToggle}
        aria-label={label}
        className="mt-[3px] size-4 shrink-0 cursor-pointer accent-[var(--accent)]"
      />
      <span className="w-7 shrink-0 pt-px text-[12px] tabular-nums text-ink-4">{number}</span>
      <span className="min-w-0 flex-1">
        <button
          type="button"
          onClick={onFocus ?? onToggle}
          title={onFocus ? "Show in the preview" : undefined}
          className={`block text-left text-[13.5px] leading-snug ${checked ? "text-ink" : "text-ink-3"} ${onFocus ? "hover:text-accent" : ""}`}
        >
          <Markdown variant="inline">{label}</Markdown>
        </button>
        {(meta || chips) && (
          <span className="mt-1 flex flex-wrap items-center gap-1.5">
            {meta && <span className="text-[11px] text-ink-4">{meta}</span>}
            {chips}
          </span>
        )}
      </span>
    </div>
  );
}

/**
 * One set of the tier's slides as a grid of thumbnails, each a switch that
 * hides or shows it. "All" and "None" change this set's hidden ids and leave
 * the other set's alone.
 */
function SlideGroup({
  title,
  slides,
  count,
  hint,
  empty,
  value,
  onChange,
}: {
  title: string;
  slides: Slide[];
  count: [number, number];
  hint: string;
  empty: string;
  value: OutlineValue;
  onChange: (patch: Partial<OutlineValue>) => void;
}) {
  const ids = new Set(slides.map((slide) => slide.id));
  const others = value.hidden_slides.filter((id) => !ids.has(id));
  return (
    <Group
      title={title}
      count={count}
      hint={slides.length ? hint : undefined}
      onAll={slides.length ? () => onChange({ hidden_slides: others }) : undefined}
      onNone={slides.length ? () => onChange({ hidden_slides: [...others, ...ids] }) : undefined}
      defaultOpen={false}
    >
      {slides.length === 0 ? (
        <p className="py-2 text-[13px] text-ink-3">{empty}</p>
      ) : (
        <ul className="grid grid-cols-2 gap-2 py-1 sm:grid-cols-3">
          {slides.map((slide, index) => {
            const on = slideShown(value, slide.id);
            return (
              <li key={slide.id}>
                <button
                  type="button"
                  aria-pressed={on}
                  onClick={() => onChange({ hidden_slides: toggleSlide(value, slide.id) })}
                  title={on ? "Hide this slide" : "Show this slide"}
                  className={`group relative block w-full overflow-hidden rounded-md text-left transition-opacity ${
                    on ? "shadow-[inset_0_0_0_2px_var(--accent)]" : "opacity-50 shadow-[inset_0_0_0_1px_var(--rule-strong)]"
                  }`}
                >
                  <SlideThumb slide={slide} />
                  <span className="flex items-start gap-1.5 bg-raise px-1.5 py-1 text-[11.5px] leading-snug text-ink-2">
                    <input type="checkbox" readOnly tabIndex={-1} checked={on} className="mt-px size-3 shrink-0 accent-[var(--accent)]" aria-hidden />
                    <span className="line-clamp-2">
                      {index + 1}. {slide.title}
                    </span>
                  </span>
                </button>
              </li>
            );
          })}
        </ul>
      )}
    </Group>
  );
}

const THUMB_KIND: Partial<Record<Slide["kind"], string>> = {
  title: "Title",
  section: "Section",
  custom: "Yours",
};

/**
 * A slide's picture, or a small text card with its title when it has none.
 * A deck slide has no picture, so its card also names its kind: the title
 * slide, a section's divider, or the section a content slide sits in.
 */
export function SlideThumb({ slide }: { slide: Pick<Slide, "image" | "title"> & Partial<Pick<Slide, "kind" | "section">> }) {
  const [failed, setFailed] = useState(false);
  const label = (slide.kind && THUMB_KIND[slide.kind]) ?? (slide.kind === "slide" ? slide.section : null);
  return (
    <span className="relative block aspect-video w-full overflow-hidden bg-sunk">
      {slide.image && !failed ? (
        <img src={slide.image} alt="" loading="lazy" onError={() => setFailed(true)} className="h-full w-full object-cover" draggable={false} />
      ) : (
        <span
          className={`flex h-full w-full flex-col items-center justify-center gap-0.5 p-2 text-center font-serif leading-tight ${
            slide.kind === "title" || slide.kind === "section" ? "text-[12px] font-semibold text-ink-2" : "text-[11px] text-ink-3"
          }`}
        >
          {label && <span className="line-clamp-1 font-sans text-[9px] font-medium text-ink-4">{label}</span>}
          <span className="line-clamp-3">{slide.title}</span>
        </span>
      )}
    </span>
  );
}
