import { TIERS, type Tier, type TierInfo } from "../lib/api";

export const TIER_LABEL: Record<Tier, string> = {
  school: "School",
  undergrad: "Undergrad",
  postgrad: "Postgrad",
  research: "Research",
};

/** Each tier's own colour, whatever tier the page is on. */
export const TIER_COLOUR: Record<Tier, string> = {
  school: "var(--school)",
  undergrad: "var(--undergrad)",
  postgrad: "var(--postgrad)",
  research: "var(--research)",
};

/** A level's name inside a sentence. */
export const LEVEL_NAME: Record<Tier, string> = {
  school: "school",
  undergrad: "undergraduate",
  postgrad: "postgraduate",
  research: "research",
};

/** Joins words as prose does: "a", "a and b", "a, b, and c". */
function joinWords(words: string[]): string {
  if (words.length <= 2) return words.join(" and ");
  return `${words.slice(0, -1).join(", ")}, and ${words[words.length - 1]}`;
}

/**
 * Who a dedicated topic is written for, as a sentence: "This topic is written
 * for undergraduate and postgraduate readers."
 */
export function writtenFor(levels: readonly Tier[]): string {
  return `This topic is written for ${joinWords(levels.map((tier) => LEVEL_NAME[tier]))} readers.`;
}

/**
 * The tag a dedicated topic carries wherever it is listed, naming its levels:
 * "Postgrad", or "Undergrad · Postgrad". A chapter written at every level
 * carries none.
 */
export function LevelTag({ levels, className = "" }: { levels: readonly Tier[]; className?: string }) {
  if (levels.length === 0 || levels.length >= TIERS.length) return null;
  const names = levels.map((tier) => TIER_LABEL[tier]).join(" · ");
  return (
    <span
      title={writtenFor(levels)}
      className={`inline-flex shrink-0 items-center gap-1 rounded-[5px] px-1.5 py-px text-[10.5px] font-medium leading-[1.45] whitespace-nowrap text-ink-3 shadow-[inset_0_0_0_1px_var(--rule-strong)] ${className}`}
    >
      <span className="flex items-center gap-0.5" aria-hidden>
        {levels.map((tier) => (
          <span key={tier} className="size-1.5 rounded-full" style={{ background: TIER_COLOUR[tier] }} />
        ))}
      </span>
      <span className="sr-only">Written for </span>
      {names}
    </span>
  );
}

/** A small dot in a tier's colour, the one mark every level carries. */
export function TierDot({ tier, dim = false }: { tier: Tier; dim?: boolean }) {
  return (
    <span
      aria-hidden
      className="size-1.5 shrink-0 rounded-full transition-opacity"
      style={{ background: TIER_COLOUR[tier], opacity: dim ? 0.4 : 1 }}
    />
  );
}

/**
 * The altitude control.
 *
 * This is the one piece of interface the site exists for, so it stays in the
 * same place on every page and never collapses into a menu. Each level keeps
 * a small dot in its own colour, which is how a reader tells the levels apart
 * at a glance without the page itself changing colour.
 */
export default function TierSwitch({
  tier,
  onChange,
  info,
  size = "normal",
  available,
  dedicated = false,
}: {
  tier: Tier;
  onChange: (tier: Tier) => void;
  /** The blurbs from the server, used as titles on the buttons. */
  info?: TierInfo[];
  size?: "normal" | "large";
  /** Tiers this chapter has. A missing tier is shown but disabled. */
  available?: Tier[];
  /** True for a topic written at some levels only, whose missing tiers are "not at this level" rather than unwritten. */
  dedicated?: boolean;
}) {
  const blurb = (t: Tier) => info?.find((entry) => entry.tier === t)?.blurb;
  const large = size === "large";

  return (
    <div
      role="radiogroup"
      aria-label="Reading level"
      className="inline-flex max-w-full gap-0.5 rounded-lg bg-chrome p-[3px] shadow-[inset_0_0_0_1px_var(--rule)]"
    >
      {TIERS.map((value) => {
        const active = value === tier;
        const missing = available ? !available.includes(value) : false;
        return (
          <button
            key={value}
            type="button"
            role="radio"
            aria-checked={active}
            disabled={missing}
            title={
              missing
                ? dedicated
                  ? `Not at this level. ${available ? writtenFor(available) : ""}`.trim()
                  : "This chapter has no text at that level yet."
                : blurb(value)
            }
            aria-label={missing && dedicated ? `${TIER_LABEL[value]}, not at this level` : undefined}
            onClick={() => onChange(value)}
            className={`flex items-center gap-1.5 rounded-md font-medium transition-colors ${
              large ? "min-h-9 px-3.5 text-[13.5px]" : "min-h-8 px-2.5 text-[12.5px] lg:min-h-7"
            } ${
              missing
                ? "text-ink-4 opacity-50"
                : active
                  ? "bg-raise text-ink shadow-[inset_0_0_0_1px_var(--rule-strong)]"
                  : "text-ink-3 hover:text-ink"
            }`}
          >
            <TierDot tier={value} dim={!active} />
            {TIER_LABEL[value]}
          </button>
        );
      })}
    </div>
  );
}
