import { atLevel, type Part, type Tier } from "./api";

/**
 * Part names arrive as "Part 3 — Distributions and limits". The contents and
 * the sidebar show the number and the name separately.
 */
export function splitPart(part: string): { number: string; name: string } {
  const match = /^Part\s+(\d+)\s*[—–:-]\s*(.+)$/.exec(part.trim());
  return match ? { number: match[1], name: match[2] } : { number: "", name: part };
}

/**
 * The parts with only the chapters written at one level, dropping a part
 * left empty. Most chapters are written at every level. A topic dedicated to
 * some levels, such as index numbers at school, shows only at those.
 */
export function partsAtLevel(parts: Part[], tier: Tier): Part[] {
  return parts
    .map((part) => ({ ...part, chapters: part.chapters.filter((chapter) => atLevel(chapter, tier)) }))
    .filter((part) => part.chapters.length > 0);
}

/**
 * Each chapter's number at one level, counting only the chapters written at
 * that level, so it matches "Chapter N of M" on the chapter page. A chapter
 * not at that level has none.
 */
export function levelNumbers(parts: Part[], tier: Tier): Map<string, number> {
  const out = new Map<string, number>();
  for (const chapter of parts.flatMap((part) => part.chapters)) {
    if (atLevel(chapter, tier)) out.set(chapter.slug, out.size + 1);
  }
  return out;
}
