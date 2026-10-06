/**
 * A lesson's editable fields, and the rules for picking what it teaches.
 *
 * The lesson editor, the new-lesson page, and the teaching book all change a
 * lesson through these helpers, so the three agree on what a choice means:
 *
 * - `sections` null is every core section and no deep one. A list names
 *   exactly what's taught, and a deep section, whose id starts `d-`, is
 *   taught only when listed.
 * - `problems` null is every classwork and homework problem of the tier.
 * - `practice` null is the whole pool, in pool order. An empty list is no
 *   pool at all, which is what every lesson made before the pool has.
 * - `hidden_slides` lists the tier's slides left out, in both sets:
 *   `lecture:` ids for student slides and `deck:` ids for teacher slides.
 *
 * Each helper stores null again when a choice comes back to everything, so a
 * lesson keeps following the chapter if its sections or problems change.
 */

import { tierSlides, type Chapter, type ExtraSlide, type LessonFields, type LessonStatus, type ProblemRef, type TeachLesson, type Tier } from "../../../lib/api";
import { problemRef } from "../../../lib/lessons";
import { sections as readSections, type Section } from "../../../lib/outline";

export type Draft = {
  title: string;
  tier: Tier;
  status: LessonStatus;
  scheduled_on: string | null;
  due_on: string | null;
  duration_minutes: number | null;
  objectives: string;
  student_notes: string;
  teacher_notes: string;
  sections: string[] | null;
  problems: ProblemRef[] | null;
  practice: ProblemRef[] | null;
  practice_visible: number;
  practice_more: boolean;
  hidden_slides: string[];
  extra_slides: ExtraSlide[];
};

export type Selection = Pick<Draft, "sections" | "problems" | "practice" | "hidden_slides">;

export const DEFAULT_VISIBLE = 5;

export function draftOf(lesson: TeachLesson): Draft {
  return {
    title: lesson.title,
    tier: lesson.tier,
    status: lesson.status,
    scheduled_on: lesson.scheduled_on,
    due_on: lesson.due_on ?? null,
    duration_minutes: lesson.duration_minutes,
    objectives: lesson.objectives ?? "",
    student_notes: lesson.student_notes ?? "",
    teacher_notes: lesson.teacher_notes ?? "",
    sections: lesson.sections,
    problems: lesson.problems,
    practice: lesson.practice,
    practice_visible: lesson.practice_visible || DEFAULT_VISIBLE,
    practice_more: lesson.practice_more,
    hidden_slides: lesson.hidden_slides ?? [],
    extra_slides: lesson.extra_slides ?? [],
  };
}

/** A new lesson's starting point: the whole tier, pool included. */
export function freshDraft(title: string, tier: Tier, minutes: number | null): Draft {
  return {
    title,
    tier,
    status: "planned",
    scheduled_on: null,
    due_on: null,
    duration_minutes: minutes,
    objectives: "",
    student_notes: "",
    teacher_notes: "",
    sections: null,
    problems: null,
    practice: null,
    practice_visible: DEFAULT_VISIBLE,
    practice_more: true,
    hidden_slides: [],
    extra_slides: [],
  };
}

/** Only the fields that differ, so a save never overwrites what it didn't touch. */
export function changes(base: Draft, draft: Draft): LessonFields {
  const out: Record<string, unknown> = {};
  for (const key of Object.keys(draft) as (keyof Draft)[]) {
    if (JSON.stringify(base[key]) !== JSON.stringify(draft[key])) out[key] = draft[key];
  }
  return out as LessonFields;
}

/* ------------------------------------------------------------------------
   What a tier holds.
   ------------------------------------------------------------------------ */

export type TierParts = {
  core: Section[];
  deep: Section[];
  classwork: ProblemRef[];
  homework: ProblemRef[];
  pool: ProblemRef[];
  /** The tier's student slide ids, `lecture:<section id>`, in order. */
  slides: string[];
  /** The tier's teacher slide ids, `deck:<id>`, in order. Empty unless the chapter came from `loadTeachChapter`. */
  teacherSlides: string[];
};

const partsCache = new WeakMap<Chapter, Map<Tier, TierParts>>();

export function tierParts(chapter: Chapter, tier: Tier): TierParts {
  let byTier = partsCache.get(chapter);
  if (!byTier) {
    byTier = new Map();
    partsCache.set(chapter, byTier);
  }
  const cached = byTier.get(tier);
  if (cached) return cached;
  const body = chapter.tiers[tier];
  const problems = body?.problems;
  const parts: TierParts = {
    core: body ? readSections(body.body) : [],
    deep: body?.deep ? readSections(body.deep.body, true) : [],
    classwork: (problems?.classwork ?? []).map((_, i) => problemRef(tier, "classwork", i)),
    homework: (problems?.homework ?? []).map((_, i) => problemRef(tier, "homework", i)),
    pool: (problems?.practice ?? []).map((_, i) => problemRef(tier, "practice", i)),
    slides: tierSlides(chapter, tier, "student").map((slide) => slide.id),
    teacherSlides: tierSlides(chapter, tier, "teacher").map((slide) => slide.id),
  };
  byTier.set(tier, parts);
  return parts;
}

/* ------------------------------------------------------------------------
   Reading a selection.
   ------------------------------------------------------------------------ */

export function chosenSections(sel: Selection, parts: TierParts): string[] {
  return sel.sections ?? parts.core.map((s) => s.id);
}

export function chosenProblems(sel: Selection, parts: TierParts): ProblemRef[] {
  return sel.problems ?? [...parts.classwork, ...parts.homework];
}

export function chosenPractice(sel: Selection, parts: TierParts): ProblemRef[] {
  return sel.practice ?? parts.pool;
}

export function slideShown(sel: Selection, id: string): boolean {
  return !sel.hidden_slides.includes(id);
}

/* ------------------------------------------------------------------------
   Changing a selection. Each returns the next value of one field.
   ------------------------------------------------------------------------ */

/** Sections in book order, core then deep, stored as null when that's the whole core and no deep. */
export function normalSections(ids: Iterable<string>, parts: TierParts): string[] | null {
  const wanted = new Set(ids);
  const core = parts.core.map((s) => s.id);
  const deep = parts.deep.map((s) => s.id);
  const known = new Set([...core, ...deep]);
  // An id the tier doesn't have, kept from another tier, stays at the end.
  const ordered = [...core, ...deep].filter((id) => wanted.has(id));
  const strays = [...wanted].filter((id) => !known.has(id));
  const all = core.every((id) => wanted.has(id)) && !deep.some((id) => wanted.has(id)) && strays.length === 0;
  return all ? null : [...ordered, ...strays];
}

export function normalProblems(refs: Iterable<ProblemRef>, parts: TierParts): ProblemRef[] | null {
  const wanted = new Set(refs);
  const own = [...parts.classwork, ...parts.homework];
  const strays = [...wanted].filter((ref) => !own.includes(ref));
  const all = own.every((ref) => wanted.has(ref)) && strays.length === 0;
  return all ? null : [...own.filter((ref) => wanted.has(ref)), ...strays];
}

/** The pool keeps the teacher's order, and is null only when it's the whole pool in pool order. */
export function normalPractice(refs: ProblemRef[], parts: TierParts): ProblemRef[] | null {
  const unique = [...new Set(refs)];
  const whole = unique.length === parts.pool.length && unique.every((ref, i) => ref === parts.pool[i]);
  return whole ? null : unique;
}

export function toggleIn<T>(list: T[], value: T, on?: boolean): T[] {
  const has = list.includes(value);
  const want = on ?? !has;
  if (want === has) return list;
  return want ? [...list, value] : list.filter((entry) => entry !== value);
}

export function toggleSection(sel: Selection, parts: TierParts, id: string, on?: boolean): string[] | null {
  return normalSections(toggleIn(chosenSections(sel, parts), id, on), parts);
}

export function toggleProblem(sel: Selection, parts: TierParts, ref: ProblemRef, on?: boolean): ProblemRef[] | null {
  return normalProblems(toggleIn(chosenProblems(sel, parts), ref, on), parts);
}

/** A pool problem switched on joins the end of the chosen list. */
export function togglePractice(sel: Selection, parts: TierParts, ref: ProblemRef, on?: boolean): ProblemRef[] | null {
  return normalPractice(toggleIn(chosenPractice(sel, parts), ref, on), parts);
}

export function toggleSlide(sel: Selection, id: string, on?: boolean): string[] {
  const hidden = sel.hidden_slides.includes(id);
  const show = on ?? hidden;
  return show ? sel.hidden_slides.filter((entry) => entry !== id) : hidden ? sel.hidden_slides : [...sel.hidden_slides, id];
}

/** Moves a chosen pool problem one place earlier or later. */
export function movePractice(sel: Selection, parts: TierParts, ref: ProblemRef, by: -1 | 1): ProblemRef[] | null {
  const list = [...chosenPractice(sel, parts)];
  const at = list.indexOf(ref);
  const to = at + by;
  if (at < 0 || to < 0 || to >= list.length) return sel.practice;
  [list[at], list[to]] = [list[to], list[at]];
  return normalPractice(list, parts);
}

/* ------------------------------------------------------------------------
   Counting.
   ------------------------------------------------------------------------ */

export type Counts = {
  core: [number, number];
  deep: [number, number];
  problems: [number, number];
  practice: [number, number];
  /** Student slides shown, of all. */
  slides: [number, number];
  /** Teacher slides shown, of all. */
  teacherSlides: [number, number];
};

export function counts(sel: Selection, parts: TierParts): Counts {
  const sections = new Set(chosenSections(sel, parts));
  const problems = new Set(chosenProblems(sel, parts));
  const practice = new Set(chosenPractice(sel, parts));
  return {
    core: [parts.core.filter((s) => sections.has(s.id)).length, parts.core.length],
    deep: [parts.deep.filter((s) => sections.has(s.id)).length, parts.deep.length],
    problems: [
      [...parts.classwork, ...parts.homework].filter((ref) => problems.has(ref)).length,
      parts.classwork.length + parts.homework.length,
    ],
    practice: [parts.pool.filter((ref) => practice.has(ref)).length, parts.pool.length],
    slides: [parts.slides.filter((id) => slideShown(sel, id)).length, parts.slides.length],
    teacherSlides: [parts.teacherSlides.filter((id) => slideShown(sel, id)).length, parts.teacherSlides.length],
  };
}

/**
 * What a change of tier does to a selection, the same as the server: the
 * shared sections stay, refs picked at the old tier go (back to everything
 * when none is left, though an empty pool stays empty), and hidden slides
 * keep only ids the new tier has, in either set.
 */
export function followTier(sel: Selection, from: Tier, to: Tier, chapter: Chapter): Selection {
  const next = tierParts(chapter, to);
  const known = new Set([...next.core, ...next.deep].map((s) => s.id));
  const kept = sel.sections?.filter((id) => known.has(id)) ?? null;
  const dropOld = (refs: ProblemRef[] | null): ProblemRef[] | null => {
    if (refs === null || refs.length === 0) return refs;
    const rest = refs.filter((ref) => !ref.startsWith(`${from}:`));
    return rest.length ? rest : null;
  };
  const slides = new Set([...next.slides, ...next.teacherSlides]);
  return {
    sections: kept && kept.length ? normalSections(kept, next) : null,
    problems: dropOld(sel.problems),
    practice: dropOld(sel.practice),
    hidden_slides: sel.hidden_slides.filter((id) => slides.has(id)),
  };
}
