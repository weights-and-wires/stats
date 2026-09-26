import type { Tier } from "../lib/api";
import { TIER_COLOUR, TIER_LABEL } from "./TierSwitch";

/**
 * A chapter's reading state as a small glyph: a tick on a disc in the colour
 * of the level it was read at, or an empty circle before that. The sidebar
 * and the contents page share it, so the two never disagree.
 */
export default function ReadMark({ readAt, className = "" }: { readAt?: Tier; className?: string }) {
  const label = readAt ? `Read at the ${TIER_LABEL[readAt].toLowerCase()} level` : "Not read";
  return (
    <svg width="14" height="14" viewBox="0 0 14 14" role="img" aria-label={label} className={`shrink-0 ${className}`}>
      <title>{label}</title>
      {readAt ? (
        <>
          <circle cx="7" cy="7" r="6.5" fill={TIER_COLOUR[readAt]} />
          <path d="M4.2 7.2 6.1 9 9.8 5.2" stroke="var(--canvas)" strokeWidth="1.5" fill="none" strokeLinecap="round" strokeLinejoin="round" />
        </>
      ) : (
        <circle cx="7" cy="7" r="5.75" stroke="var(--rule-strong)" strokeWidth="1.3" fill="none" />
      )}
    </svg>
  );
}
