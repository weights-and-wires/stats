/**
 * The switch between the two sites served from this domain: the statistics
 * book here at `/`, and the M.Stat entrance prep app at `/mstat/`. They are
 * separate apps, so the other one is a plain link that loads a new page.
 */
export default function AppSwitch() {
  const item = "flex min-h-8 items-center rounded-[5px] px-2 text-[12.5px] font-medium transition-colors";
  return (
    <nav
      aria-label="Switch site"
      className="ml-1 flex shrink-0 items-center gap-0.5 rounded-md p-0.5 shadow-[inset_0_0_0_1px_var(--rule-strong)]"
    >
      <span aria-current="page" className={`${item} bg-raise text-ink shadow-[0_0_0_1px_var(--rule-strong)]`}>
        Statistics
      </span>
      <a href="/mstat/" className={`${item} text-ink-3 hover:text-ink`}>
        M.Stat
      </a>
    </nav>
  );
}
