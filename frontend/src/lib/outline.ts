/**
 * Reads the structure a chapter's Markdown already has: its `##` sections.
 * The reader uses them for the section menu and the reading bar, and
 * rehypeChapter uses the same ids and kinds, so the two always agree.
 *
 * `slugify`, `sectionId`, and `sections` have a Python port in
 * backend/app/curriculum.py. Lessons store the ids, so the two must agree
 * character for character, and a test pins the port to this file.
 */

export type SectionKind =
  | "recap"
  | "concept"
  | "example"
  | "pitfalls"
  | "reference"
  | "stepup"
  | "settled"
  | "open"
  | "practice"
  | "reading";

/** A `##` section. `deep` is true for a "Going deeper" section, whose id starts `d-`. */
export type Section = { id: string; title: string; kind: SectionKind; deep?: boolean };

/**
 * A core section's id starts `s-` and a deep section's id starts `d-`, so the
 * same heading in the core file and the deep file never gives one id twice.
 */
export const CORE_PREFIX = "s";
export const DEEP_PREFIX = "d";

export function slugify(text: string): string {
  return text
    .toLowerCase()
    .replace(/[`*_$\\]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

export function sectionId(title: string, prefix: string = CORE_PREFIX): string {
  return `${prefix}-${slugify(title)}`;
}

export function deepSectionId(title: string): string {
  return sectionId(title, DEEP_PREFIX);
}

export function termId(term: string): string {
  return `term-${slugify(term)}`;
}

/** Every tier file uses the same handful of headings, so the kind is keyed off the text. */
export function sectionKind(title: string): SectionKind {
  const t = title.trim().toLowerCase();
  if (t.startsWith("what you already know")) return "recap";
  if (/worked example|by hand/.test(t)) return "example";
  if (
    t.startsWith("common mistakes") ||
    t.startsWith("where the conditions bite") ||
    t.startsWith("assumptions and when they fail")
  ) {
    return "pitfalls";
  }
  if (t.startsWith("the formulas you need")) return "reference";
  if (t.startsWith("stepping up")) return "stepup";
  if (t.startsWith("what is settled")) return "settled";
  if (t.startsWith("open questions")) return "open";
  if (t.startsWith("in modern machine learning")) return "practice";
  if (t.startsWith("where to start reading") || t.startsWith("further reading")) return "reading";
  return "concept";
}

/** The label shown above a section heading, so each kind reads differently. */
export const KIND_LABEL: Record<SectionKind, string> = {
  recap: "Warm-up",
  concept: "Concept",
  example: "Worked example",
  pitfalls: "Pitfalls",
  reference: "Reference",
  stepup: "Next level",
  settled: "Known results",
  open: "Open problems",
  practice: "In practice",
  reading: "Reading list",
};

function withoutCode(markdown: string): string {
  return markdown.replace(/```[\s\S]*?```/g, "");
}

/** Every `##` section, ignoring anything inside a fence. Pass `deep` for a deep file. */
export function sections(markdown: string, deep = false): Section[] {
  const out: Section[] = [];
  const prefix = deep ? DEEP_PREFIX : CORE_PREFIX;
  for (const line of withoutCode(markdown).split("\n")) {
    const match = /^## (.+?)\s*$/.exec(line);
    if (!match) continue;
    out.push({ id: sectionId(match[1], prefix), title: match[1], kind: sectionKind(match[1]), ...(deep ? { deep } : {}) });
  }
  return out;
}

/**
 * A bold run of one to four words, with no code and no closing punctuation, is
 * a term the chapter defines. A bold phrase that ends in a full stop is a
 * run-in heading instead.
 */
export function isTerm(text: string): boolean {
  const trimmed = text.trim();
  if (!trimmed || /[`.:?!]$/.test(trimmed) || trimmed.includes("`")) return false;
  const words = trimmed.split(/\s+/).length;
  return words <= 4 && trimmed.length <= 40;
}
