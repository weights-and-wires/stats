import { useState } from "react";

import { useAuth } from "../lib/auth";

/**
 * Across the top of every page while a teacher views the site as a student:
 * whose eyes the page is seen through, that nothing can be changed, and the
 * way back to the teacher's own account.
 */
export default function ImpersonationBanner() {
  const { user, stopImpersonating } = useAuth();
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState(false);
  if (!user?.impersonator) return null;
  const name = user.name || user.username;

  async function back() {
    setBusy(true);
    setFailed(false);
    try {
      await stopImpersonating();
    } catch {
      setFailed(true);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div
      role="status"
      className="z-50 flex shrink-0 flex-wrap items-center justify-center gap-x-3 gap-y-1 bg-[color-mix(in_oklab,var(--warn)_18%,var(--chrome))] px-4 py-1.5 text-center text-[13px] text-ink shadow-[inset_0_-1px_0_color-mix(in_oklab,var(--warn)_45%,transparent)]"
    >
      <span>
        Viewing as <span className="font-semibold">{name}</span>
        <span className="text-ink-3"> · read-only</span>
      </span>
      <button type="button" onClick={() => void back()} disabled={busy} className="btn btn-secondary h-7 min-h-0! px-2.5! text-[12.5px]!">
        {busy ? "Going back…" : "Back to teacher"}
      </button>
      {failed && <span className="text-bad">Couldn't go back. Try again.</span>}
    </div>
  );
}
