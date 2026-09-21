/**
 * What the reader has read, and the altitude they read it at.
 *
 * The server holds no per-reader state, so this all lives in the browser. Every
 * accessor swallows its errors: a browser with storage switched off loses the
 * reading marks and nothing else.
 */

import { TIERS, type Tier } from "./api";

const READ_KEY = "stats.read";
const TIER_KEY = "stats.tier";

/** Chapters marked read, as `slug` to the tier they were read at. */
export type ReadMap = Record<string, Tier>;

export function loadRead(): ReadMap {
  try {
    const raw = window.localStorage.getItem(READ_KEY);
    if (!raw) return {};
    const parsed = JSON.parse(raw) as Record<string, string>;
    const out: ReadMap = {};
    for (const [slug, tier] of Object.entries(parsed)) {
      if ((TIERS as readonly string[]).includes(tier)) out[slug] = tier as Tier;
    }
    return out;
  } catch {
    return {};
  }
}

export function saveRead(map: ReadMap): void {
  try {
    window.localStorage.setItem(READ_KEY, JSON.stringify(map));
  } catch {
    // Storage being off only costs the reader their reading marks.
  }
}

export function loadTier(): Tier {
  try {
    const raw = window.localStorage.getItem(TIER_KEY);
    if (raw && (TIERS as readonly string[]).includes(raw)) return raw as Tier;
  } catch {
    // Fall through to the default.
  }
  return "undergrad";
}

export function saveTier(tier: Tier): void {
  try {
    window.localStorage.setItem(TIER_KEY, tier);
  } catch {
    // The reader's altitude resets on reload, which is survivable.
  }
}
