import { TIERS, type Tier, type TierInfo } from "../lib/api";

/** The colour each tier paints the interface, for the swatch on the control. */
const SWATCH: Record<Tier, string> = {
  school: "var(--color-school-500)",
  undergrad: "var(--color-undergrad-500)",
  postgrad: "var(--color-postgrad-500)",
  research: "var(--color-research-500)",
};

const SHORT: Record<Tier, string> = {
  school: "School",
  undergrad: "Undergrad",
  postgrad: "Postgrad",
  research: "Research",
};

/**
 * The altitude control.
 *
 * This is the one piece of interface the site exists for, so it stays in the
 * same place on every page and never collapses into a menu. Each tier carries
 * its own colour, and picking one retints the whole page, which is what tells
 * a reader where they are without reading a label.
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
      className={`inline-flex rounded-xl border border-ink-800 bg-ink-900/80 p-1 ${
        large ? "flex-wrap gap-1" : "gap-0.5"
      }`}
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
            className={`flex items-center gap-1.5 rounded-lg transition ${
              large ? "px-3.5 py-2.5 text-[13.5px]" : "px-2.5 py-1.5 text-[12.5px]"
            } ${
              missing
                ? "cursor-not-allowed text-ink-600"
                : active
                  ? "bg-ink-800 font-medium text-ink-100"
                  : "text-ink-400 hover:bg-ink-850 hover:text-ink-200"
            }`}
          >
            <span
              className="size-1.5 shrink-0 rounded-full transition"
              style={{
                background: SWATCH[value],
                opacity: missing ? 0.25 : active ? 1 : 0.45,
              }}
            />
            {large ? SHORT[value] : SHORT[value]}
          </button>
        );
      })}
    </div>
  );
}
