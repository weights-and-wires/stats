/**
 * The small pieces of lesson logic the teacher's and the student's pages share:
 * problem refs, a tier body cut down to the sections a lesson teaches, and the
 * order a lesson's slides play in.
 */

import type { Chapter, ExtraSlide, Problem, ProblemRef, Slide, Tier } from "./api";
import { TIERS } from "./api";
import { sectionId } from "./outline";

export type ProblemKind = "classwork" | "homework";

export type ParsedRef = { tier: Tier; kind: ProblemKind; index: number };

export function problemRef(tier: Tier, kind: ProblemKind, index: number): ProblemRef {
  return `${tier}:${kind}:${index}`;
}

export function parseRef(ref: ProblemRef): ParsedRef | null {
  const [tier, kind, index] = ref.split(":");
  if (!(TIERS as readonly string[]).includes(tier)) return null;
  if (kind !== "classwork" && kind !== "homework") return null;
  const n = Number(index);
  if (!Number.isInteger(n) || n < 0) return null;
  return { tier: tier as Tier, kind, index: n };
}

/** Every problem a chapter's tier has, as refs, classwork first. */
export function allRefs(chapter: Chapter, tier: Tier): ProblemRef[] {
  const problems = chapter.tiers[tier]?.problems;
  if (!problems) return [];
  return [
    ...problems.classwork.map((_, i) => problemRef(tier, "classwork", i)),
    ...problems.homework.map((_, i) => problemRef(tier, "homework", i)),
  ];
}

export function resolveRef(chapter: Chapter, ref: ProblemRef): (ParsedRef & { problem: Problem }) | null {
  const parsed = parseRef(ref);
  if (!parsed) return null;
  const problem = chapter.tiers[parsed.tier]?.problems[parsed.kind][parsed.index];
  return problem ? { ...parsed, problem } : null;
}

/**
 * The problems a set of refs names, split back into the classwork and homework
 * the Problems component shows. Null means every problem the tier has.
 */
export function problemsFor(chapter: Chapter, tier: Tier, refs: ProblemRef[] | null) {
  const out: { classwork: Problem[]; homework: Problem[] } = { classwork: [], homework: [] };
  for (const ref of refs ?? allRefs(chapter, tier)) {
    const found = resolveRef(chapter, ref);
    if (found && !out[found.kind].includes(found.problem)) out[found.kind].push(found.problem);
  }
  return out;
}

/**
 * A tier body with only the chosen `##` sections left in. The text before the
 * first section is the tier's introduction, and stays only when the whole tier
 * is being taught. Headings inside code fences are not sections, the same rule
 * lib/outline follows.
 */
export function pickSections(markdown: string, ids: string[] | null): string {
  if (ids === null) return markdown;
  const keep = new Set(ids);
  const out: string[] = [];
  let fenced = false;
  let current: string | null = null;
  for (const line of markdown.split("\n")) {
    if (/^\s*```/.test(line)) fenced = !fenced;
    const match = !fenced ? /^## (.+?)\s*$/.exec(line) : null;
    if (match) current = sectionId(match[1]);
    if (current !== null && keep.has(current)) out.push(line);
  }
  return out.join("\n");
}

export type DeckEntry =
  | { kind: "derived"; slide: Slide; hidden: boolean }
  | { kind: "custom"; slide: ExtraSlide };

/**
 * A lesson's slides in the order they play: each derived slide, then any
 * custom slides placed after it. A custom slide whose anchor has gone, such as
 * after a change of tier, falls to the end, which is what the server does too.
 */
export function deckOrder(derived: Slide[], hidden: string[], extra: ExtraSlide[]): DeckEntry[] {
  const ids = new Set(derived.map((slide) => slide.id));
  const out: DeckEntry[] = [];
  for (const slide of derived) {
    out.push({ kind: "derived", slide, hidden: hidden.includes(slide.id) });
    for (const custom of extra) {
      if (custom.after === slide.id) out.push({ kind: "custom", slide: custom });
    }
  }
  for (const custom of extra) {
    if (!custom.after || !ids.has(custom.after)) out.push({ kind: "custom", slide: custom });
  }
  return out;
}
