/**
 * The switch between the two sites served from this domain: the statistics
 * book here at `/`, and the Practice app at `/practice/`. They are
 * separate apps, so the other one is a plain link that loads a new page.
 */
export default function AppSwitch() {
  // The pill's radius plus the frame's padding equals the frame's radius, so
  // the corners nest. The serif sits high in its line box, so the label gets
  // a pixel more room above than below.
  const item =
    "flex h-7 items-center rounded-[5px] px-2.5 pt-px text-[12.5px] leading-none font-medium transition-colors";
  return (
    <nav
      aria-label="Switch site"
      className="ml-1 flex shrink-0 items-center gap-[2px] rounded-[8px] p-[3px] shadow-[inset_0_0_0_1px_var(--rule-strong)]"
    >
      <span aria-current="page" className={`${item} bg-raise text-ink shadow-[0_0_0_1px_var(--rule),0_1px_2px_rgb(0_0_0/0.06)]`}>
        Statistics
      </span>
      <a href="/practice/" className={`${item} text-ink-3 hover:text-ink`}>
        Practice
      </a>
    </nav>
  );
}
