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
}: {
  tier: Tier;
  onChange: (tier: Tier) => void;
  /** The blurbs from the server, used as titles on the buttons. */
  info?: TierInfo[];
  size?: "normal" | "large";
  /** Tiers this chapter has. A missing tier is shown but disabled. */
  available?: Tier[];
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
            title={missing ? "This chapter has no text at that level yet." : blurb(value)}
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
