/**
 * The site mark: "ST" in the display face on an ink tile, the same shape as
 * the favicon in public/favicon.svg.
 */
export default function Mark({ size = 20 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" aria-hidden>
      <rect width="24" height="24" rx="2" fill="var(--ink)" />
      <text
        x="12"
        y="16.4"
        textAnchor="middle"
        fontFamily="var(--font-display)"
        fontSize="12.5"
        fontWeight="600"
        letterSpacing="0.2"
        fill="var(--paper)"
      >
        ST
      </text>
    </svg>
  );
}
