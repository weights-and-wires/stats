/**
 * The small pieces of lesson logic the teacher's and the student's pages share:
 * problem refs, a tier body cut down to the sections a lesson teaches, and the
 * order a lesson's slides play in.
 */

import type { Chapter, ExtraSlide, Lecture, Problem, ProblemRef, Slide, Tier, TierBody } from "./api";
import { TIERS, isDeckSlide } from "./api";
import { CORE_PREFIX, DEEP_PREFIX, sectionId, sections as readSections } from "./outline";

/** The kinds a lesson's `problems` holds. The pool is `practice`, in its own field. */
export type ProblemKind = "classwork" | "homework";

/** Any kind a ref can name. */
export type AnyProblemKind = ProblemKind | "practice";

export type ParsedRef = { tier: Tier; kind: AnyProblemKind; index: number };

export function problemRef(tier: Tier, kind: AnyProblemKind, index: number): ProblemRef {
  return `${tier}:${kind}:${index}`;
}

export function parseRef(ref: ProblemRef): ParsedRef | null {
  const [tier, kind, index] = ref.split(":");
  if (!(TIERS as readonly string[]).includes(tier)) return null;
  if (kind !== "classwork" && kind !== "homework" && kind !== "practice") return null;
  const n = Number(index);
  if (!Number.isInteger(n) || n < 0) return null;
  return { tier: tier as Tier, kind, index: n };
}

/** Every problem in a tier's practice pool, as refs. */
export function poolRefs(chapter: Chapter, tier: Tier): ProblemRef[] {
  return (chapter.tiers[tier]?.problems.practice ?? []).map((_, i) => problemRef(tier, "practice", i));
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
  const out: { classwork: Problem[]; homework: Problem[]; practice: Problem[] } = {
    classwork: [],
    homework: [],
    practice: [],
  };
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
 * lib/outline follows. Pass `deep` to cut a deep file, whose ids start `d-`;
 * null then means none of it, because a lesson teaches deep sections only
 * when it names them.
 */
export function pickSections(markdown: string, ids: string[] | null, deep = false): string {
  if (ids === null) return deep ? "" : markdown;
  const prefix = deep ? DEEP_PREFIX : CORE_PREFIX;
  const keep = new Set(ids);
  const out: string[] = [];
  let fenced = false;
  let current: string | null = null;
  for (const line of markdown.split("\n")) {
    if (/^\s*```/.test(line)) fenced = !fenced;
    const match = !fenced ? /^## (.+?)\s*$/.exec(line) : null;
    if (match) current = sectionId(match[1], prefix);
    if (current !== null && keep.has(current)) out.push(line);
  }
  return out.join("\n");
}

/** How many core and deep sections a lesson sets, and how many of each the student has read. */
export type SectionCounts = { core: number; deep: number; coreRead: number; deepRead: number };

function isDeep(id: string): boolean {
  return id.startsWith(`${DEEP_PREFIX}-`);
}

/**
 * Splits a lesson's section total into core and deep sections from its
 * progress alone, for a page that hasn't loaded the chapter. `ids` is the
 * lesson's pick, null for the whole core text. `total` is the server's
 * `sections_total`, which counts both.
 */
export function sectionCounts(ids: string[] | null, total: number, done: string[] = []): SectionCounts {
  const deep = ids ? ids.filter(isDeep).length : 0;
  return {
    core: Math.max(0, total - deep),
    deep,
    coreRead: done.filter((id) => !isDeep(id)).length,
    deepRead: done.filter(isDeep).length,
  };
}

/** The sections a lesson sets, such as "4 sections + 2 deeper parts". */
export function sectionsLine(counts: SectionCounts): string {
  const core = counts.core > 0 || counts.deep === 0 ? `${counts.core} ${counts.core === 1 ? "section" : "sections"}` : "";
  const deep = counts.deep > 0 ? `${counts.deep} deeper ${counts.deep === 1 ? "part" : "parts"}` : "";
  return [core, deep].filter(Boolean).join(" + ");
}

/** What the student has read, such as "1 of 4 sections + 0 of 2 deeper parts read". */
export function readLine(counts: SectionCounts): string {
  const core = counts.core > 0 ? `${counts.coreRead} of ${counts.core} ${counts.core === 1 ? "section" : "sections"}` : "";
  const deep = counts.deep > 0 ? `${counts.deepRead} of ${counts.deep} deeper ${counts.deep === 1 ? "part" : "parts"}` : "";
  return `${[core, deep].filter(Boolean).join(" + ")} read`;
}

/**
 * The line above a lesson's reading, such as "4 of 5 sections + 2 deeper
 * parts, at the school level". Core sections count against the core total,
 * and the deep sections a lesson adds are counted on their own, so the count
 * never runs past the total. The student's page and the teacher's preview
 * both use it, so the two agree, and it counts the way `sectionsLine` does.
 */
export function readingLabel(body: TierBody, ids: string[] | null, level: string): string {
  if (ids === null) return `The whole chapter, at the ${level} level`;
  const picked = new Set(ids);
  const core = readSections(body.body);
  const deep = body.deep ? readSections(body.deep.body, true) : [];
  const coreCount = core.filter((section) => picked.has(section.id)).length;
  const deepCount = deep.filter((section) => picked.has(section.id)).length;
  const extra = deepCount > 0 ? ` + ${deepCount} deeper ${deepCount === 1 ? "part" : "parts"}` : "";
  return `${coreCount} of ${core.length} ${core.length === 1 ? "section" : "sections"}${extra}, at the ${level} level`;
}

/**
 * The lecture sections a student's player shows, by id. The student slides
 * are the lecture's frames, so a hidden slide hides its stretch of the video
 * too: only the sections whose `lecture:` slides are `kept` show.
 */
export function shownLectureSections(lecture: Lecture | null, kept: (id: string) => boolean): string[] {
  if (!lecture) return [];
  return lecture.sections.map((section) => section.id).filter((id) => kept(`lecture:${id}`));
}

export type DeckEntry =
  | { kind: "lecture"; slide: Slide; hidden: boolean }
  | { kind: "custom"; slide: ExtraSlide };

/**
 * Where a custom slide anchored `after` an id goes: the index of the slide it
 * follows in `slides`, or -1 for the end. The server does the same.
 *
 * An anchor in the set's own ids is used as it is. An anchor in the other
 * set's ids is read through `other`, that set's slides, because a deck slide
 * and a lecture section are linked by the deck slide's `video`:
 *
 * - `deck:<id>`, in the student set, follows the lecture section that slide
 *   plays, or the one the nearest earlier deck slide plays.
 * - `lecture:<section>`, in the teacher set, follows the last deck slide that
 *   plays that section, or failing that an earlier section, nearest first.
 */
export function anchorIndex(
  slides: Pick<Slide, "id" | "kind" | "video">[],
  after: string | null,
  other: Slide[] = [],
): number {
  if (!after) return -1;
  const direct = slides.findIndex((slide) => slide.id === after);
  if (direct >= 0) return direct;
  const at = other.findIndex((slide) => slide.id === after);
  if (after.startsWith("deck:")) {
    for (let k = at; k >= 0; k--) {
      const video = other[k].video;
      if (video) return slides.findIndex((slide) => slide.id === `lecture:${video}`);
    }
    return -1;
  }
  if (after.startsWith("lecture:")) {
    const sections =
      at >= 0
        ? other.slice(0, at + 1).map((slide) => slide.id.slice("lecture:".length)).reverse()
        : [after.slice("lecture:".length)];
    for (const section of sections) {
      for (let k = slides.length - 1; k >= 0; k--) {
        if (isDeckSlide(slides[k]) && slides[k].video === section) return k;
      }
    }
  }
  return -1;
}

/**
 * A lesson's slides in the order they play: one set's slides with the custom
 * slides placed among them. `other` is the other set's slides, for reading
 * an anchor from that set (see `anchorIndex`). Entries of kind `lecture` are
 * the set's own slides, whichever set it is.
 *
 * The order is the server's (`lesson_deck`): each custom slide in turn goes
 * right after its anchor in the order built so far, so a later custom slide
 * with the same anchor goes before an earlier one, and a custom slide can
 * follow another. One whose anchor has gone, such as after a change of tier,
 * falls to the end.
 */
export function deckOrder(slides: Slide[], hidden: string[], extra: ExtraSlide[], other: Slide[] = []): DeckEntry[] {
  const out: DeckEntry[] = slides.map((slide) => ({ kind: "lecture", slide, hidden: hidden.includes(slide.id) }));
  for (const custom of extra) {
    const placed = out.map((entry) =>
      entry.kind === "lecture" ? entry.slide : { id: entry.slide.id, kind: "custom" as const, video: null },
    );
    const index = anchorIndex(placed, custom.after, other);
    const entry: DeckEntry = { kind: "custom", slide: custom };
    if (index < 0) out.push(entry);
    else out.splice(index + 1, 0, entry);
  }
  return out;
}
