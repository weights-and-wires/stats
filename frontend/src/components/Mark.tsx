/**
 * The site mark: a sample, and the curve it is a sample from.
 *
 * The bars are the data you have and the curve is the thing you are reasoning
 * about, which is the whole subject in one picture. The curve takes the live
 * tier colour, so the mark changes altitude with the reader.
 */
export default function Mark({ size = 16 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" aria-hidden>
      <rect x="2.5" y="15" width="3" height="6" rx="0.8" fill="var(--color-ink-600)" />
      <rect x="6.75" y="11" width="3" height="10" rx="0.8" fill="var(--color-ink-500)" />
      <rect x="11" y="7.5" width="3" height="13.5" rx="0.8" fill="var(--color-ink-400)" />
      <rect x="15.25" y="12.5" width="3" height="8.5" rx="0.8" fill="var(--color-ink-500)" />
      <rect x="19.5" y="17" width="2.5" height="4" rx="0.8" fill="var(--color-ink-600)" />
      <path
        d="M1.5 18.5C5 18.5 5.5 4.5 12 4.5s7 14 10.5 14"
        stroke="var(--color-tier-500)"
        strokeWidth="1.6"
        strokeLinecap="round"
        fill="none"
      />
    </svg>
  );
}
