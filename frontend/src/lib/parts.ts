/**
 * Part names arrive as "Part 3 — Distributions and limits". The contents and
 * the sidebar show the number and the name separately.
 */
export function splitPart(part: string): { number: string; name: string } {
  const match = /^Part\s+(\d+)\s*[—–:-]\s*(.+)$/.exec(part.trim());
  return match ? { number: match[1], name: match[2] } : { number: "", name: part };
}
