/**
 * The site mark: a sample, and the curve it is a sample from, on the same
 * rounded tile the machine learning course uses. The bars are the data you
 * have and the curve is the thing you are reasoning about. The favicon in
 * public/favicon.svg draws the same shape.
 */
export default function Mark({ size = 20 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" aria-hidden>
      <rect width="24" height="24" rx="6" fill="var(--primary)" />
      <g fill="var(--on-primary)" opacity="0.45">
        <rect x="5" y="14" width="2.4" height="5.5" rx="0.6" />
        <rect x="8.6" y="11" width="2.4" height="8.5" rx="0.6" />
        <rect x="12.2" y="8.5" width="2.4" height="11" rx="0.6" />
        <rect x="15.8" y="12" width="2.4" height="7.5" rx="0.6" />
      </g>
      <path
        d="M3.5 17.5C6.5 17.5 7.5 6 12.6 6s6 11.5 8.4 11.5"
        stroke="var(--on-primary)"
        strokeWidth="1.6"
        strokeLinecap="round"
      />
    </svg>
  );
}
