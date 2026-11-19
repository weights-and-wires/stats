import { useEffect, useId, useRef, type ReactNode } from "react";
import { createPortal } from "react-dom";

/**
 * "Are you sure?" before a problem's answer or solution opens.
 *
 * "Keep trying" has the focus and is the main button, so Enter or Escape
 * keeps the solution shut, and showing it takes a deliberate click on the
 * secondary one. Tab stays inside the dialog, and the focus goes back to the
 * button that opened it.
 */
export default function RevealDialog({
  title,
  confirmLabel,
  children,
  busy = false,
  onConfirm,
  onCancel,
}: {
  title: string;
  confirmLabel: string;
  children: ReactNode;
  busy?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}) {
  const id = useId();
  const keep = useRef<HTMLButtonElement>(null);
  const box = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const before = document.activeElement as HTMLElement | null;
    keep.current?.focus();
    return () => before?.focus?.();
  }, []);

  function onKeyDown(event: React.KeyboardEvent) {
    if (event.key === "Escape") {
      event.preventDefault();
      onCancel();
      return;
    }
    if (event.key !== "Tab" || !box.current) return;
    const buttons = [...box.current.querySelectorAll<HTMLButtonElement>("button:not(:disabled)")];
    if (buttons.length === 0) return;
    const first = buttons[0];
    const last = buttons[buttons.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  }

  return createPortal(
    <div className="fixed inset-0 z-[60] flex items-center justify-center px-4">
      <div aria-hidden onClick={onCancel} className="fixed inset-0 bg-black/30" />
      <div
        ref={box}
        role="alertdialog"
        aria-modal="true"
        aria-labelledby={`${id}-title`}
        aria-describedby={`${id}-body`}
        onKeyDown={onKeyDown}
        className="menu fade-in relative w-full max-w-md p-5!"
      >
        <h2 id={`${id}-title`} className="font-serif text-[1.2rem] font-semibold leading-snug text-ink">
          {title}
        </h2>
        <div id={`${id}-body`} className="mt-2 space-y-2 text-[14px] leading-relaxed text-ink-2">
          {children}
        </div>
        <div className="mt-5 flex flex-wrap justify-end gap-2">
          <button type="button" onClick={onConfirm} disabled={busy} className="btn btn-secondary">
            {busy ? "Opening…" : confirmLabel}
          </button>
          <button ref={keep} type="button" onClick={onCancel} className="btn btn-primary">
            Keep trying
          </button>
        </div>
      </div>
    </div>,
    document.body,
  );
}
